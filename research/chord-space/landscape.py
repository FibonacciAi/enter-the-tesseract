# Sensory roughness (Sethares / Plomp-Levelt) of every three-note chord in a continuous octave.
import numpy as np
def pair_d(f1,f2,a1,a2):
    s=0.24/(0.0207*np.minimum(f1,f2)+18.96);x=np.abs(f2-f1)
    return a1*a2*(np.exp(-3.51*s*x)-np.exp(-5.75*s*x))
K=6;amps=0.88**np.arange(K)
def rough(pitches,f0=261.63):
    F=[];A=[]
    for p in pitches:
        for k in range(K): F.append(f0*2**(p/12)*(k+1));A.append(amps[k])
    F=np.array(F);A=np.array(A);d=0
    for i in range(len(F)):
        d+=np.sum(pair_d(F[i],F[i+1:],A[i],A[i+1:]))
    return d
step=0.1
G=np.arange(0,12+1e-9,step);res={}
for a in G:
    for b in G:
        c=12-a-b
        if c<-1e-9: continue
        res[(round(a,1),round(b,1))]=rough([0,a,a+b])
# local minima on the grid (8-neighbour), excluding the boundary (unisons/doubled notes are trivial valleys)
mins=[]
for (a,b),v in res.items():
    c=12-a-b
    if min(a,b,c)<0.8: continue
    nb=[res.get((round(a+da,1),round(b+db,1))) for da in (-step,0,step) for db in (-step,0,step) if (da,db)!=(0,0)]
    if all(n is not None and v<=n for n in nb): mins.append((v,a,b,round(c,1)))
mins.sort()
print("interior valleys of roughness (lowest first): gaps a, b, c in semitones, and distance from the augmented triad (4,4,4)")
for v,a,b,c in mins[:14]:
    d=np.sqrt((a-4)**2+(b-4)**2+(c-4)**2)
    print(f"   gaps {a:4.1f} {b:4.1f} {c:4.1f}  roughness {v:.3f}  distance {d:.2f}")
print("augmented triad roughness:",round(res[(4.0,4.0)],3)," major (4,3,5):",round(res[(4.0,3.0)],3)," minor (3,4,5):",round(res[(3.0,4.0)],3))
