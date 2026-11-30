# Every equal temperament's Tonnetz (fifths x major thirds on the triangular grid) is a torus: where does it sit on the map?
import math, cmath, json
w=complex(0.5,math.sqrt(3)/2)
def lattice_basis(n,f,t):
    # kernel of (a,b) -> a f + b t mod n, as a 2D integer lattice; Hermite-style basis
    vs=[(a,b) for a in range(-n,n+1) for b in range(-n,n+1) if (a*f+b*t)%n==0 and (a,b)!=(0,0)]
    vs.sort(key=lambda v:abs(v[0]+v[1]*w))
    v1=vs[0]
    for v in vs[1:]:
        if v1[0]*v[1]-v1[1]*v[0]!=0: return v1,v
def reduce(tau):
    if tau.imag<0: tau=tau.conjugate()
    for _ in range(200):
        tau=complex(tau.real-round(tau.real),tau.imag)
        if abs(tau)<1-1e-12: tau=-1/tau
        else: break
    return tau
def form(v1,v2):
    # quadratic form |x v1 + y v2|^2 in the Eisenstein metric, scaled to integers: N(a+b w)=a^2+ab+b^2
    def ip(u,v):  # 2*Re(u * conj(v)) for u=a+bw
        a,b=u;c,d=v; return 2*a*c+a*d+b*c+2*b*d
    A=ip(v1,v1);B=ip(v1,v2);C=ip(v2,v2)   # form A x^2 + 2B' ... with doubled entries
    a,b,c=A//2 if A%2==0 else A, B, C//2 if C%2==0 else C
    # discriminant of the primitive form a x^2 + b x y + c y^2 with a=N(v1), b=ip(v1,v2), c=N(v2)
    a=(v1[0]**2+v1[0]*v1[1]+v1[1]**2); c=(v2[0]**2+v2[0]*v2[1]+v2[1]**2); b=ip(v1,v2)
    g=math.gcd(math.gcd(a,abs(b)),c); return a//g,b//g,c//g
rows=[]
for n in range(5,73):
    f=round(n*math.log2(1.5)); t=round(n*math.log2(1.25))
    if math.gcd(math.gcd(f,t),n)!=1: continue
    v1,v2=lattice_basis(n,f,t)
    z1=v1[0]+v1[1]*w; z2=v2[0]+v2[1]*w; tau=reduce(z2/z1)
    a,b,c=form(v1,v2); D=b*b-4*a*c; cond=round(math.sqrt(-D/3)) if (-D)%3==0 else None
    hexa=abs(tau-complex(0.5,math.sqrt(3)/2))<1e-9 or abs(tau-complex(-0.5,math.sqrt(3)/2))<1e-9
    rows.append(dict(n=n,fifth=f,third=t,tau=[round(tau.real,6),round(tau.imag,6)],disc=D,conductor=cond,hexagonal=hexa))
    print(f"{n:3d}-tone: fifth {f:2d} steps, third {t:2d} | tau = {tau.real:+.4f} + {tau.imag:.4f} i | disc {D:6d}"+(f" = -3*{cond}^2" if cond else "")+("   <== exactly hexagonal (rho)" if hexa else ""))
json.dump(rows,open('edo.json','w'))
