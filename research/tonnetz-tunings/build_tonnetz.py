"""Regenerate the Tonnetz page's embedded data and share figure.

Run from any directory with Python 3.11+ and Matplotlib.
"""
import contextlib
from fractions import Fraction
import io
import json
import math
from pathlib import Path
import re
import runpy
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OMEGA = complex(0.5, math.sqrt(3) / 2)
PRESETS = (12, 19, 31, 53, 61, 65)


def position(pair):
    return pair[0] + pair[1] * OMEGA


def oriented_basis(v1, v2):
    # Put the more horizontal period first and orient the cell counterclockwise.
    first, second = sorted((v1, v2), key=lambda v: abs(position(v).real) / abs(position(v)), reverse=True)
    if position(first).real < 0:
        first = tuple(-c for c in first)
    if first[0]*second[1] - first[1]*second[0] < 0:
        second = tuple(-c for c in second)
    return first, second


def tuning_data():
    # Both reference scripts run their original scans at import; edo.py writes its output in the cwd.
    with tempfile.TemporaryDirectory() as work, contextlib.chdir(work), contextlib.redirect_stdout(io.StringIO()):
        edo = runpy.run_path(str(HERE / "edo.py"))
        commas = runpy.run_path(str(HERE / "commas.py"))
    records = json.loads((HERE / "edo.json").read_text())
    dots = []
    presets = []
    for row in records:
        n = row["n"]
        # Show the mirror convention of the original 12-tone page.
        tau = [-row["tau"][0], row["tau"][1]]
        dots.append([n, *tau])
        if n not in PRESETS:
            continue
        f, t = row["fifth"], row["third"]
        v1, v2 = oriented_basis(*edo["lattice_basis"](n, f, t))
        assert v1[0]*v2[1]-v1[1]*v2[0] == n
        periods = []
        for a, b in (v1, v2):
            steps = a*f + b*t
            assert steps % n == 0
            ratio = commas["comma"](a,b)
            periods.append(dict(v=[a,b], octaves=steps//n, ratio=str(ratio), cents=commas["cents"](ratio)))
        folded = complex(abs(tau[0]), tau[1])
        distance = 0 if row["hexagonal"] else commas["hd"](folded, OMEGA)
        presets.append(dict(n=n, f=f, t=t, tau=tau, periods=periods, distance=distance))
    assert [r["n"] for r in presets] == list(PRESETS)
    return dict(presets=presets, dots=dots)


def share_figure(data):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.patches import Polygon

    bg, ink, muted = "#10131c", "#f3f1e9", "#b9bdce"
    gold, teal, shade = "#ffd070", "#75dac7", "#26303c"
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": ink, "axes.facecolor": bg})
    fig = plt.figure(figsize=(15, 8), facecolor=bg)
    fig.text(.045,.925,"How a tuning shapes the Tonnetz",fontsize=32,weight="bold")
    fig.text(.047,.866,"Walk by fifths and major thirds. The smallest repeating cell changes with the tuning.",fontsize=16,color=muted)
    for col, n in enumerate((12, 61)):
        row = next(r for r in data["presets"] if r["n"] == n)
        ax = fig.add_axes([.045 + .314*col,.29,.294,.48], aspect="equal")
        u,v = (position(p["v"]) for p in row["periods"])
        vertices = [0j,u,u+v,v]
        cell = Polygon([(z.real,z.imag) for z in vertices], closed=True, facecolor="#393828",
                       edgecolor=gold, linewidth=2.3, zorder=2)
        ax.add_patch(cell)
        xs,ys=[z.real for z in vertices],[z.imag for z in vertices]
        pad=.72
        ax.set(xlim=(min(xs)-pad,max(xs)+pad),ylim=(min(ys)-pad,max(ys)+pad))
        names="C C♯ D E♭ E F F♯ G A♭ A B♭ B".split()
        for a in range(-17,18):
            for b in range(-17,18):
                z=position((a,b))
                if not (min(xs)-2 < z.real < max(xs)+2 and min(ys)-2 < z.imag < max(ys)+2):
                    continue
                for dz in (1,OMEGA,OMEGA-1):
                    ax.plot((z.real,z.real+dz.real),(z.imag,z.imag+dz.imag),color="#515462",lw=.65,zorder=3)
                if not(min(xs)-pad+.14<z.real<max(xs)+pad-.14 and min(ys)-pad+.14<z.imag<max(ys)+pad-.14):
                    continue
                pitch=(a*row["f"]+b*row["t"])%n
                if n==12 or pitch==0:
                    ax.scatter(z.real,z.imag,s=200 if n==12 else 82,facecolor=gold if pitch==0 else shade,
                               edgecolor=gold if pitch==0 else "#737789",lw=.7,zorder=4)
                    if n==12:
                        ax.text(z.real,z.imag,names[pitch],ha="center",va="center",fontsize=8,
                                color=bg if pitch==0 else ink,zorder=5)
                else:
                    ax.scatter(z.real,z.imag,s=9,color="#949aa8",zorder=4)
        ax.axis("off")
        fig.text(.046+.314*col,.785,f"{n} equal divisions",fontsize=20,weight="bold")
        fig.text(.046+.314*col,.227,f"Fifth {row['f']} steps   ·   Third {row['t']} steps",fontsize=15,color=ink)
        fig.text(.046+.314*col,.176,
                 "A stretched repeat cell" if n==12 else "A regular triangular period lattice",
                 fontsize=13,color=muted)
    ax=fig.add_axes([.687,.29,.265,.47],aspect="equal")
    t=np.linspace(math.pi/3,2*math.pi/3,160)
    ax.plot(np.cos(t),np.sin(t),color=muted,lw=1.2)
    for edge in (-.5,0,.5):
        ax.plot([edge,edge],[math.sqrt(1-edge**2),2.3],color=muted,lw=1,alpha=.8)
    ax.fill_between(np.linspace(-.5,.5),np.sqrt(1-np.linspace(-.5,.5)**2),2.3,color="#1a2b31")
    for n,x,y in data["dots"]:
        ax.scatter(x,y,s=17,color="#b2a9bd",alpha=.65,zorder=2)
    for row in data["presets"]:
        n=row["n"];x,y=row["tau"];col=teal if n==61 else gold if n==12 else "#eda5a9"
        ax.scatter(x,y,s=57,color=col,zorder=4)
        ax.annotate(f"{n}"+(" = ρ" if n==61 else ""),xy=(x,y),xytext=(8,1),textcoords="offset points",
                    fontsize=10,weight="bold",color=col,zorder=5)
    ax.set(xlim=(-.61,.77),ylim=(.79,2.25));ax.axis("off")
    fig.text(.677,.785,"On the map of tori",fontsize=20,weight="bold")
    fig.text(.677,.227,"61 lands at the hexagonal point.",fontsize=15)
    fig.text(.677,.176,"Gold and rose mark other tunings.",fontsize=13,color=muted)
    fig.add_artist(plt.Line2D([.045,.955],[.114,.114],transform=fig.transFigure,color="#394050"))
    fig.text(.047,.065,"FibonacciAi  /  Enter the Tesseract",fontsize=12,color=muted)
    fig.text(.954,.065,"fibonacciai.github.io/enter-the-tesseract/tonnetz.html",ha="right",fontsize=12,color=teal)
    fig.savefig(ROOT/"tonnetz.png",dpi=100,facecolor=bg)
    plt.close(fig)


if __name__ == "__main__":
    data = tuning_data()
    page = ROOT / "tonnetz.html"
    text, count = re.subn(r'(<script id="tuning-data" type="application/json">).*?(</script>)',
                          lambda m: m[1]+json.dumps(data,separators=(",",":"))+m[2],
                          page.read_text(), flags=re.S)
    if count != 1:
        raise RuntimeError("Expected one embedded Tonnetz data block")
    page.write_text(text)
    share_figure(data)
