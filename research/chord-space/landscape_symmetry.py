"""Reproduce the middle-C landscape and the blind six-voicing register test.

    python landscape_symmetry.py
    python landscape_symmetry.py --figure chord-valleys.png

Requires NumPy and SciPy. The optional figure also uses Matplotlib.
Place beside landscape.py from enter-the-tesseract revision 0a7e592.
"""
import argparse
import contextlib
import io
import itertools
from pathlib import Path
import runpy

import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.spatial.distance import cdist

with contextlib.redirect_stdout(io.StringIO()):
    SOURCE = runpy.run_path(str(Path(__file__).with_name("landscape.py")))

MIDDLE_C = 261.63
HARMONICS = np.arange(1, SOURCE["K"] + 1)
AMPLITUDES = np.tile(SOURCE["amps"], 3)
I, J = np.triu_indices(len(AMPLITUDES), 1)
# Orthonormal axes of the a+b+c=12 plane. Distances here equal gap-triple distances.
BASIS = np.array([[1, -1, 0], [1, 1, -2]]) / np.sqrt([[2], [6]])
CENTER = np.array([4., 4., 4.])
MAJOR = 12 * np.log2([5/4, 6/5, 4/3])
MINOR = MAJOR[[1, 0, 2]]
LANDMARKS = np.array([np.roll(g, -i) for g in (MAJOR, MINOR) for i in range(3)])
LABELS = ("major root", "major first", "major second",
          "minor root", "minor first", "minor second")
PERMUTATIONS = np.array(list(itertools.permutations(range(6))))


def fixed(gaps, bass=MIDDLE_C):
    """Batched form of the source's partial sum, calling its own pair kernel."""
    triples = np.asarray(gaps)
    flat = triples.reshape(-1, 3)
    values = np.empty(len(flat))
    for start in range(0, len(flat), 384):
        chunk = flat[start:start+384]
        notes = np.column_stack((np.zeros(len(chunk)), chunk[:, 0], chunk[:, :2].sum(1)))
        partials = (bass * 2**(notes[:, :, None]/12) * HARMONICS).reshape(len(chunk), -1)
        values[start:start+len(chunk)] = SOURCE["pair_d"](
            partials[:, I], partials[:, J], AMPLITUDES[I], AMPLITUDES[J]).sum(axis=1)
    return values.reshape(triples.shape[:-1])


def cyclic_mean(gaps, bass=MIDDLE_C):
    return sum(fixed(np.roll(gaps, shift, axis=-1), bass) for shift in range(3)) / 3


def directions(count):
    angles = 2*np.pi * np.arange(count)/count
    return np.column_stack((np.cos(angles), np.sin(angles)))


def torus_energy(xy):
    """tori.html Force energy, using its eta product near the hexagonal point."""
    z = .5 + .5j*np.sqrt(3) + xy[..., 0] + 1j*xy[..., 1]
    powers = np.exp(2j*np.pi*z[..., None]*np.arange(1, 13))
    return -.5*np.log(z.imag) + np.pi*z.imag/6 - 2*np.log(np.abs(1-powers)).sum(axis=-1)


def derivatives(field, h):
    x, y = h*np.eye(2)
    center = field(np.zeros(2))
    plus = np.array([field(x), field(y)])
    minus = np.array([field(-x), field(-y)])
    mixed = (field(x+y) - field(x-y) - field(-x+y) + field(-x-y))/(4*h*h)
    hessian = np.diag((plus + minus - 2*center)/h**2)
    hessian[0, 1] = hessian[1, 0] = mixed
    return (plus-minus)/(2*h), np.linalg.eigvalsh(hessian)


def symmetry_check():
    rng = np.random.default_rng(741)
    sample = np.vstack((CENTER, LANDMARKS, rng.dirichlet(np.ones(3), 40)*12))
    for bass in (MIDDLE_C/2, MIDDLE_C, MIDDLE_C*2):
        reference = [SOURCE["rough"]([0, a, a+b], bass) for a, b, _ in sample]
        np.testing.assert_allclose(fixed(sample, bass), reference, rtol=2e-14, atol=2e-14)
    print("Source parity passed for 47 shapes in each of three registers.")
    fields = {"fixed": lambda xy: fixed(CENTER+xy@BASIS),
              "averaged": lambda xy: cyclic_mean(CENTER+xy@BASIS),
              "torus": torus_energy}
    for name, field in fields.items():
        for h in (.001, .0001):
            slope, curvature = derivatives(field, h)
            print(f"{name:8} h={h:g} gradient={slope.round(8)} eigenvalues={curvature.round(7)}")
    rays = directions(360)
    radii = np.linspace(0, .40, 401)
    radial = fields["averaged"](rays[:, None, :]*radii[None, :, None])
    dips = (radial[:, 1:-1] < radial[:, :-2]) & (radial[:, 1:-1] <= radial[:, 2:])
    assert dips.any(axis=1).all()
    indices = dips.argmax(axis=1)+1
    # Polish the extrema of the scan; report their angular and radial resolution.
    for name, choose in (("smallest", min), ("largest", max)):
        k = choose(indices)
        # A coarse grid can round several nearby ray minima to the same radial bin.
        candidates = []
        for i in np.flatnonzero(indices == k):
            direction = rays[i]
            candidates.append(minimize_scalar(lambda r: fields["averaged"](r*direction),
                                              bounds=(radii[k-1], radii[k+1]), method="bounded",
                                              options={"xatol": 1e-11}))
        trough = choose(candidates, key=lambda item: item.x)
        print(f"{name} first radial trough: r={trough.x:.7f}, R={trough.fun:.7f}")
    gap_motion = 4-MAJOR[0]
    print(f"First coincidence: adjacent major third narrows by {100*gap_motion:.5f} cents.")
    print(f"Nearest point on that line: {gap_motion*np.sqrt(1.5):.7f} gap semitones.")
    print(f"Center {cyclic_mean(CENTER):.7f}; fixed/averaged ring minima and slopes:")
    probes = directions(720)@BASIS
    for label, g in zip(LABELS, LANDMARKS):
        # Two independent local checks: fine directional probes and off-center starts.
        rises = (cyclic_mean(g+1e-5*probes)-cyclic_mean(g))/1e-5
        assert rises.min() > 0
        xy = (g-CENTER)@BASIS.T
        opt = minimize(fields["averaged"], xy+np.array([.013, -.017]), method="Nelder-Mead",
                       options={"xatol": 1e-11, "fatol": 1e-13})
        assert opt.success and np.linalg.norm(opt.x-xy) < 1e-7
        print(f"{label:14} r={np.linalg.norm(xy):.6f} fixed={fixed(g):.6f} "
              f"mean={cyclic_mean(g):.6f} smallest outward slope={rises.min():.5f}")
    stacked = np.array([MAJOR[0], MAJOR[0], 12-2*MAJOR[0]])
    for shift in range(3):
        g = np.roll(stacked, shift)
        assert np.min(cyclic_mean(g+1e-5*probes)-cyclic_mean(g)) > 0
    print(f"Three inner averaged troughs r={np.linalg.norm(stacked-CENTER):.6f}, "
          f"R={cyclic_mean(stacked):.6f}.")
    for angle in (-30, 90, 210):
        start = .58 * np.array([np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))])
        opt = minimize(lambda q: -fields["averaged"](q), start, method="Nelder-Mead",
                       options={"xatol": 1e-9})
        assert opt.success
        _, curvature = derivatives(lambda q: fields["averaged"](opt.x+q), .0001)
        assert max(curvature) < 0
        print(f"Prominent lobe near {angle:4} degrees: r={np.linalg.norm(opt.x):.6f}, R={-opt.fun:.6f}")


def score_transfer():
    """Repeat the score-only baseline with all six test neighborhoods held out."""
    candidates = np.array([(a, b, 12-a-b) for a in np.arange(1, 11, .5)
                           for b in np.arange(1, 12-a, .5)])
    grid = candidates[cdist(candidates, LANDMARKS).min(axis=1) >= 1]
    source_grid = fixed(grid)
    source_test = fixed(LANDMARKS)
    for register, bass in (("C3", MIDDLE_C/2), ("C5", MIDDLE_C*2)):
        slope, intercept = np.polyfit(source_grid, fixed(grid, bass), 1)
        predictions = slope*source_test + intercept
        actual = fixed(LANDMARKS, bass)
        error = predictions - actual
        rank_preserved = np.array_equal(predictions.argsort(), actual.argsort())
        print(f"{register}: {len(grid)} training chords, rank preserved={rank_preserved}, "
              f"RMSE={np.sqrt(np.mean(error**2)):.6f}, signed errors "
              f"{error.min():.6f} to {error.max():.6f}")


def fingerprints(score, bass, radius):
    """24 roughness changes; exclude center height, absolute pitch and chord labels."""
    probes = LANDMARKS[:, None, :] + radius*(directions(24)@BASIS)
    delta = score(probes, bass) - score(LANDMARKS, bass)[:, None]
    return delta / np.linalg.norm(delta, axis=1, keepdims=True)


def blind_match():
    # No fitting. The matcher gets only source and shuffled target fingerprints.
    # A uniform random pairing has one correct label in expectation.
    order = np.random.default_rng(741).permutation(6)
    rows = np.arange(6)
    for radius in (.05, .10, .20):
        for voicing, score in (("fixed", fixed), ("mean", cyclic_mean)):
            source = fingerprints(score, MIDDLE_C, radius)
            for register, bass in (("C3", MIDDLE_C/2), ("C5", MIDDLE_C*2)):
                target = fingerprints(score, bass, radius)[order]
                for compass in ("shared", "unknown"):
                    costs = cdist(source, target)
                    if compass == "unknown":
                        # Circular shifts remove absolute direction but preserve angular shape.
                        for k in range(1, 24):
                            costs = np.minimum(costs, cdist(source, np.roll(target, k, axis=1)))
                    # Report every tied optimum; no arbitrary label gets credit for a tie.
                    near = np.isclose(costs, costs.min(axis=1, keepdims=True), rtol=0, atol=1e-9)
                    unique_hits = (near.sum(axis=1)==1) & near[rows, np.argsort(order)]
                    totals = costs[rows, PERMUTATIONS].sum(axis=1)
                    opt = PERMUTATIONS[np.isclose(totals, totals.min(), rtol=0, atol=1e-9)]
                    accuracy = (order[opt] == rows).sum(axis=1)
                    if voicing == "mean" and compass == "unknown":
                        assert len(opt) == 36
                        assert (order[opt]//3 == rows//3).all()
                    print(f"{radius:.2f} {voicing:5} {register} {compass:7} "
                          f"individual={unique_hits.sum()}/6  assignments={len(opt):3}  "
                          f"matched={accuracy.min()}..{accuracy.max()}/6")


def make_figure(destination):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.lines import Line2D

    plt.rcParams.update({"font.family":"DejaVu Sans", "axes.spines.right":False,
                         "axes.spines.top":False, "font.size":10})
    fig = plt.figure(figsize=(10.1, 9.2), facecolor="#faf9f6", layout="constrained")
    layout = fig.add_gridspec(4, 2, height_ratios=[.32, 2.9, .35, 1.4])
    title = fig.add_subplot(layout[0, :])
    title.axis("off")
    title.text(0, .8, "Where does the chord sound smooth?", fontsize=22,
               weight="bold", transform=title.transAxes)
    title.text(0, .12, "Predicted beating for three notes with six harmonics each",
               color="#46515b", fontsize=12, transform=title.transAxes)
    ramp = LinearSegmentedColormap.from_list("roughness", ["#312148", "#266f82", "#49a89d", "#ffdb69"])
    extent = 1.53
    axis = np.linspace(-extent, extent, 301)
    xx, yy = np.meshgrid(axis, axis)
    grid = CENTER + np.stack((xx, yy), axis=-1) @ BASIS
    outer = (LANDMARKS-CENTER)@BASIS.T
    inner = np.array([MAJOR[0], MAJOR[0], 12-2*MAJOR[0]])
    for col, (score, label) in enumerate(((fixed, "Middle C held in the bass"), (cyclic_mean, "Average of three bass voicings"))):
        ax = fig.add_subplot(layout[1, col])
        field = score(grid)
        im = ax.imshow(field, origin="lower", extent=(-extent, extent, -extent, extent),
                       cmap=ramp, vmin=.55, vmax=.89)
        ax.contour(xx, yy, field, levels=np.arange(.58,.9,.03), colors="white", linewidths=.45, alpha=.32)
        ax.scatter(*outer.T, marker="o", s=48, facecolor="none", edgecolor="white", linewidth=1.4)
        dips = np.array([np.roll(inner,k) for k in range(1 if col==0 else 3)])
        ax.scatter(*((dips-CENTER)@BASIS.T).T, marker="v", s=39, color="#ffac91", edgecolor="#452738", linewidth=.6)
        ax.plot(0,0,"+",color="white",ms=14,mew=2)
        ax.set(title=label, xticks=[], yticks=[])
        for spine in ax.spines.values():
            spine.set_visible(False)
    legend = fig.add_subplot(layout[2, :])
    legend.axis("off")
    handles = [Line2D([],[],color="#283843",ls="",marker="+",ms=11,mew=2,label="Augmented"),
               Line2D([],[],color="#283843",ls="",marker="o",mfc="none",ms=8,label="Just major and minor"),
               Line2D([],[],color="#713e46",ls="",marker="v",mfc="#ffac91",ms=7,label="Inner dips")]
    legend.legend(handles=handles,loc="center left",ncol=3,frameon=False,columnspacing=1.1)
    bar = fig.colorbar(im,cax=legend.inset_axes([.60,.55,.39,.21]),orientation="horizontal",
                       ticks=[.55,.72,.89])
    bar.ax.set_xticklabels(["0.55 · smoother","0.72","0.89 · rougher"],fontsize=8)
    bar.outline.set_visible(False)
    xs = np.linspace(-.43, .43, 401)
    ax = fig.add_subplot(layout[3, 0],facecolor="#faf9f6")
    ax.plot(xs, cyclic_mean(CENTER+xs[:,None]*BASIS[1]),color="#126c70",lw=2.5)
    ax.plot(0,cyclic_mean(CENTER),"o",color="#126c70")
    ax.axvline(0,color="#b4bfc0",ls=":",zorder=0)
    ax.set(title="A bump at the augmented chord", xlabel="Signed distance along one chord-map axis (semitones)",ylabel="Averaged roughness")
    ax = fig.add_subplot(layout[3, 1],facecolor="#faf9f6")
    xs = np.linspace(-.12,.12,301)
    ax.plot(xs,torus_energy(np.column_stack((xs,0*xs))),color="#8f4c3c",lw=2.5)
    ax.plot(0,torus_energy(np.zeros(2)),"o",color="#8f4c3c")
    ax.axvline(0,color="#b4bfc0",ls=":",zorder=0)
    ax.set(title="A bowl at the hexagonal torus", xlabel="Horizontal displacement from ρ in the torus map",ylabel="Lattice energy")
    ax.ticklabel_format(axis="y",useOffset=False)
    fig.savefig(destination,dpi=150,facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figure", type=Path)
    args = parser.parse_args()
    symmetry_check()
    print("\nHeld-out score transfer")
    score_transfer()
    print("\nBlind matching of the six voicings (24 angular probes)")
    blind_match()
    if args.figure:
        make_figure(args.figure)
