# Cross-tradition scales (approximate standard cents values; real instruments vary).
import numpy as np, itertools, random
S={
 "Western major (12-TET)":[0,200,400,500,700,900,1100],
 "Western harmonic minor":[0,200,300,500,700,800,1100],
 "Chinese pentatonic (Pythagorean)":[0,204,408,702,906],
 "Japanese yo":[0,200,500,700,900],
 "Japanese in / miyako-bushi":[0,100,500,700,800],
 "Javanese slendro (typical)":[0,231,474,717,955],
 "Javanese pelog (typical)":[0,120,258,539,675,785,943],
 "Thai classical (7 equal)":[0,171,343,514,686,857,1029],
 "Arabic maqam Rast":[0,200,350,500,700,900,1050],
 "Arabic maqam Bayati":[0,150,300,500,700,800,1000],
 "Arabic maqam Hijaz":[0,100,400,500,700,800,1000],
 "Indian raga Bhairav (just)":[0,112,386,498,702,814,1088],
 "Indian raga Yaman (just)":[0,204,386,590,702,884,1088],
 "Ethiopian tizita (approx)":[0,200,400,700,900],
}
def evenness(x):     # |mean of exp(2 pi i n x / 1200)|: 1 = perfectly evenly spaced, near 0 = clumped
    n=len(x);return abs(np.mean(np.exp(2j*np.pi*n*np.array(x)/1200)))
def has_fifth(x,tol=20): return any(abs(((b-a)%1200)-702)<tol for a in x for b in x)
rng=np.random.default_rng(0)
print(f"{'scale':36s} n  evenness  random scales at least this even   has a fifth")
for k,x in S.items():
    n=len(x);R=[evenness([0]+sorted(rng.uniform(0,1200,n-1))) for _ in range(20000)]
    e=evenness(x);print(f"{k:36s} {n}  {e:.3f}     {np.mean(np.array(R)>=e):.4f}                          {has_fifth(x)}")
# Plato's key in music: best rotation (mode) + transposition aligning two same-size scales; compare with random pairs
def align(a,b):
    a=np.array(a);best=1e9
    for r in range(len(b)):
        bb=np.array(sorted(((np.array(b)-b[r])%1200)))
        best=min(best,np.sqrt(np.mean(((a-bb+600)%1200-600)**2)))
    return best
print("\nalignment of 5-note scales (rms cents after the best mode/rotation):")
five={k:v for k,v in S.items() if len(v)==5}
for (k1,a),(k2,b) in itertools.combinations(five.items(),2):
    print(f"   {k1:34s} ~ {k2:34s} {align(a,b):6.1f}")
rand=[align([0]+sorted(rng.uniform(0,1200,4)),[0]+sorted(rng.uniform(0,1200,4))) for _ in range(5000)]
print("   random 5-note pairs: median",round(float(np.median(rand)),1),"| 5th percentile",round(float(np.percentile(rand,5)),1))
