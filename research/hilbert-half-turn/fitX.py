import numpy as np, itertools, math
from fractions import Fraction
X={5:15,8:0,12:240,13:-5,17:390,21:1110,24:0,28:3520,29:1425,33:4050,37:2615,41:11160,44:5520,56:30720,76:83920,88:112640,92:150720,124:311680,152:706560}
zk={5:Fraction(1,30),8:Fraction(1,12),12:Fraction(1,6),13:Fraction(1,6),17:Fraction(1,3),21:Fraction(1,3),24:Fraction(1,2),28:Fraction(2,3),29:Fraction(1,2),33:Fraction(1),37:Fraction(5,6),41:Fraction(4,3),44:Fraction(7,6),56:Fraction(5,3),76:Fraction(19,6),88:Fraction(23,6),92:Fraction(10,3),124:Fraction(20,3),152:Fraction(41,6)}
def s1(n): return sum(k for k in range(1,n+1) if n%k==0) if n>0 else 0
def chi3(b): return [0,1,-1][b%3]
def S(N,f=lambda b:1,mod=None):   # sum over b with b^2<N, b = N mod 2 of f(b) sigma1((N-b^2)/4)
    t=0
    for b in range(-int(math.isqrt(N))-1,int(math.isqrt(N))+2):
        if b*b<N and (b-N)%2==0 and (N-b*b)%4==0: t+=f(b)*s1((N-b*b)//4)
    return t
feat={}
for d in X:
    feat[d]={'A=S(d)':S(d),'B=S(3d)':S(3*d),'C=S(9d)':S(9*d),'Ab=S(d,chi3)':S(d,chi3),'Bb=S(3d,chi3)':S(3*d,chi3),
             'S3(3d)':S(3*d,lambda b:1 if b%3==0 else 0),'Sn3(3d)':S(3*d,lambda b:0 if b%3==0 else 1),'S(d/3)':S(d//3) if d%3==0 else 0}
for d in X: print(d,X[d],feat[d])
# search: X(d) * k = a1*F1(d)*d^p + a2*F2(d)*d^p, small integer combos, for p in 0..2
names=list(feat[5].keys());ds=sorted(X)
best=[]
for p in (0,1,2):
    for n1,n2 in itertools.combinations(names,2):
        A=np.array([[feat[d][n1]*d**p,feat[d][n2]*d**p] for d in ds],float);y=np.array([X[d] for d in ds],float)
        c,res,_,_=np.linalg.lstsq(A,y,rcond=None);err=np.abs(A@c-y).max()
        best.append((err,p,n1,n2,c))
    for n1 in names:
        A=np.array([[feat[d][n1]*d**p] for d in ds],float);y=np.array([X[d] for d in ds],float)
        c,res,_,_=np.linalg.lstsq(A,y,rcond=None);err=np.abs(A@c-y).max();best.append((err,p,n1,'',c))
best.sort(key=lambda r:r[0])
for r in best[:8]: print(f"max error {r[0]:.3g}  d^{r[1]} * ({r[2]}, {r[3]})  coefficients {np.round(r[4],5)}")
