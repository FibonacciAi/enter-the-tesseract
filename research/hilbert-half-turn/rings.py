# Weight-2 Hilbert Eisenstein series over Q(sqrt D), class number 1. Calibrate (diagonal = E4), then track the zero at rho.
import mpmath as mp, math, sys
from sympy import factorint
mp.mp.dps=30
D=int(sys.argv[1]); ZK={5:mp.mpf(1)/30,2:mp.mpf(1)/12,3:mp.mpf(1)/6,13:mp.mpf(1)/6}[D]
one_mod4=(D%4==1); sD=mp.sqrt(D); w=(1+sD)/2 if one_mod4 else sD; wb=(1-sD)/2 if one_mod4 else -sD
d0=sD if one_mod4 else 2*sD
def N(a,b): return int(mp.nint((a+b*w)*(a+b*wb)))
def mul(a,b,c,d):   # (a+b w)(c+d w)
    if one_mod4: q=(D-1)//4; return a*c+b*d*q, a*d+b*c+b*d       # w^2 = w + (D-1)/4
    return a*c+b*d*D, a*d+b*c                                     # w^2 = D
def conj(a,b): return (a+b, -b) if one_mod4 else (a,-b)
def divides(p,x):
    pa,pb=p; n=N(pa,pb); ca,cb=conj(pa,pb); ra,rb=mul(x[0],x[1],ca,cb)
    return ra%n==0 and rb%n==0, (ra//n, rb//n) if n else None
def find(p):
    for b in range(0,60):
        for a in range(-200,201):
            if abs(N(a,b))==p: return (a,b)
def val(pi,x):
    k=0
    while True:
        ok,q=divides(pi,x)
        if not ok: return k
        x=q;k+=1
def sigma1(a,b):
    n=abs(N(a,b));s=1
    for p,e in factorint(n).items():
        pi=find(p)
        if pi is None: s*=sum((p*p)**k for k in range(e//2+1)); continue      # inert
        pc=conj(*pi)
        if divides(pi,pc)[0] and divides(pc,pi)[0]:                             # ramified (pi ~ conjugate)
            s*=sum(p**k for k in range(e+1))
        else:
            e1=val(pi,(a,b));e2=val(pc,(a,b));s*=sum(p**k for k in range(e1+1))*sum(p**k for k in range(e2+1))
    return s
T=[]
for b in range(1,19):
    for a in range(-400,400):
        x=a+b*w;xb=a+b*wb
        if x>0 and xb<0: T.append((x/d0, xb/(-d0), 4/ZK*sigma1(a,b)))
def F(z1,z2): return 1+mp.fsum(c*mp.exp(2j*mp.pi*(p*z1+q*z2)) for p,q,c in T)
def E4(z):
    q=mp.exp(2j*mp.pi*z); return 1+240*mp.fsum(sum(d**3 for d in range(1,k+1) if k%d==0)*q**k for k in range(1,40))
z=mp.mpc(0.13,1.07);print(f"Q(sqrt{D}): {len(T)} terms | calibration E(z,z)-E4(z) = {mp.nstr(abs(F(z,z)-E4(z)),3)}",flush=True)
rho=mp.mpc(0.5,mp.sqrt(3)/2)
def zeromid(d):
    m=rho
    for _ in range(30):
        f=F(m-d/2,m+d/2);h=mp.mpf('1e-18');m=m-f/((F(m+h-d/2,m+h+d/2)-f)/h)
    return m
c1=(zeromid(mp.mpf('1e-3'))-rho)/mp.mpf('1e-6');c2=(zeromid(mp.mpf('2e-3'))-rho)/mp.mpf('4e-6');c=(4*c1-c2)/3
print(f"   c = {mp.nstr(c,14)}   (geometry predicts -i/(8 Im rho) = {mp.nstr(-1/(4*mp.sqrt(3)),14)} i)",flush=True)
def hdist(a,b): return mp.acosh(1+abs(a-b)**2/(2*a.imag*b.imag))
for dd in ['0.1','0.2']:
    d=mp.mpf(dd);m=zeromid(d);z1,z2=m-d/2,m+d/2;cx=(z1.real+z2.real)/2;R=abs(z1-cx)
    print(f"   delta {dd}: hyperbolic midpoint drift / delta^4 = {mp.nstr(hdist(mp.mpc(cx,R),rho)/d**4,6)}",flush=True)
