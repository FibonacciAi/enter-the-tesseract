import numpy as np, itertools, math
from fractions import Fraction
X={5:15,8:0,12:240,13:-5,17:390,21:1110,24:0,28:3520,29:1425,33:4050,37:2615,41:11160,44:5520,56:30720,76:83920,88:112640,92:150720,124:311680,152:706560}
Dof={5:5,8:2,12:3,13:13,17:17,21:21,24:6,28:7,29:29,33:33,37:37,41:41,44:11,56:14,76:19,88:22,92:23,124:31,152:38}
def s1(n): return sum(k for k in range(1,n+1) if n%k==0)
def sqf(n):
    s=1;m=n;p=2
    while p*p<=m:
        while m%(p*p)==0: m//=p*p
        p+=1
    return m
def disc(D): return D if D%4==1 else 4*D
def A(d):   # 60*zeta_K(-1) (Siegel), d a fundamental discriminant
    return sum(s1((d-b*b)//4) for b in range(-int(math.isqrt(d)),int(math.isqrt(d))+1) if b*b<d and (b-d)%2==0)
rows=[]
for d,x in sorted(X.items()):
    D=Dof[d];P=sqf(3*D);dp=disc(P) if P>1 else None
    a=A(d);ap=A(dp) if dp else None
    rows.append((d,x,a,dp,ap))
    print(f"d={d:3d} X={x:7d} | 60zeta_K(-1)={a:5d} | partner Q(sqrt{P}) disc {dp} 60zeta={ap}")
# fit X = alpha * d^p * a + beta * d^q * ap  (skip d=12, partner trivial)
best=[]
R=[r for r in rows if r[3]]
for p in range(0,3):
    for q in range(0,3):
        M_=np.array([[r[0]**p*r[2], r[0]**q*r[4]] for r in R],float);y=np.array([r[1] for r in R],float)
        c=np.linalg.lstsq(M_,y,rcond=None)[0];err=np.abs(M_@c-y).max();best.append((err,p,q,c))
best.sort(key=lambda t:t[0])
for b in best[:5]: print(f"max err {b[0]:.4g}: X = {b[3][0]:.6f} d^{b[1]} A(d) + {b[3][1]:.6f} d^{b[2]} A(partner)")
