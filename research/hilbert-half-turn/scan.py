# Which weight-2 Hilbert Eisenstein series vanish on which curves z2 = M(z1)?  numpy, double precision.
import numpy as np, math, sys, json, itertools
from sympy import factorint
def ring(D):
    d=D if D%4==1 else 4*D; one=D%4==1; sD=math.sqrt(D)
    w=(1+sD)/2 if one else sD; wb=(1-sD)/2 if one else -sD; d0=sD if one else 2*sD
    zk=sum(sum(x for x in range(1,(d-b*b)//4+1) if ((d-b*b)//4)%x==0) for b in range(-int(math.isqrt(d)),int(math.isqrt(d))+1) if (b-d)%2==0 and b*b<d)/60
    def N(a,b): return round((a+b*w)*(a+b*wb))
    def mul(a,b,c,e):
        if one: q=(D-1)//4; return a*c+b*e*q, a*e+b*c+b*e
        return a*c+b*e*D, a*e+b*c
    def conj(a,b): return (a+b,-b) if one else (a,-b)
    def div(p,x):
        n=N(*p);ca,cb=conj(*p);ra,rb=mul(x[0],x[1],ca,cb)
        return (ra%n==0 and rb%n==0),((ra//n,rb//n) if n else None)
    cache={}
    def find(p):
        if p in cache:return cache[p]
        r=None
        for b in range(0,80):
            for a in range(-400,401):
                if abs(N(a,b))==p: r=(a,b);break
            if r:break
        cache[p]=r;return r
    def val(pi,x):
        k=0
        while True:
            ok,q=div(pi,x)
            if not ok:return k
            x=q;k+=1
    def s1(a,b):
        n=abs(N(a,b));s=1
        for p,e in factorint(n).items():
            pi=find(p)
            if pi is None: s*=sum((p*p)**k for k in range(e//2+1));continue
            pc=conj(*pi)
            if div(pi,pc)[0] and div(pc,pi)[0]: s*=sum(p**k for k in range(e+1))
            else: s*=sum(p**k for k in range(val(pi,(a,b))+1))*sum(p**k for k in range(val(pc,(a,b))+1))
        return s
    T=[]
    for b in range(1,16):
        for a in range(-600,600):
            x=a+b*w;xb=a+b*wb
            if x>0 and xb<0: T.append((x/d0,xb/(-d0),4/zk*s1(a,b)))
    T=np.array(T)
    def F(z1,z2): return 1+np.sum(T[:,2]*np.exp(2j*np.pi*(T[:,0]*z1+T[:,1]*z2)))
    return F,zk
def E4(z):
    q=np.exp(2j*np.pi*z);return 1+240*sum(sum(d**3 for d in range(1,k+1) if k%d==0)*q**k for k in range(1,30))
Ds=[int(x) for x in sys.argv[1:]]
mats=[]
for a,b,c,e in itertools.product(range(-4,5),repeat=4):
    n=a*e-b*c
    if 1<=n<=12 and c!=0 and math.gcd(math.gcd(a,b),math.gcd(c,e))==1: mats.append((a,b,c,e,n))
out={}
for D in Ds:
    F,zk=ring(D)
    z=0.13+1.07j;cal=abs(F(z,z)-E4(z));z1,z2=0.2+1.3j,-0.1+1.1j;sc=abs(F(-1/z1,-1/z2)-z1**2*z2**2*F(z1,z2))
    hits={}
    for a,b,c,e,n in mats:
        M=lambda z:(a*z+b)/(c*z+e);vals=[]
        for z in (0.31+1.21j,0.07+1.43j,0.44+1.02j):
            w=M(z)
            if w.imag<0.45 or z.imag<0.45: continue
            vals.append(abs(F(z,w)))
        if len(vals)>=2 and max(vals)<1e-9:
            hits.setdefault((a+e,n),[]).append((a,b,c,e))
    out[D]=dict(zeta=zk,cal=cal,scheck=sc,hits={f"trace {k[0]} det {k[1]}":v[:3] for k,v in sorted(hits.items())})
    print(f"Q(sqrt{D}): zeta_K(-1)={zk:.6f} calib {cal:.1e} S-check {sc:.1e} | vanishing curves: {[f'tr {k[0]} det {k[1]} ({len(v)} matrices)' for k,v in sorted(hits.items())]}",flush=True)
json.dump(out,open(f"scan_{'_'.join(map(str,Ds))}.json","w"),indent=1)
