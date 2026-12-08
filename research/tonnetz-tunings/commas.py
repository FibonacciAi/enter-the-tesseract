import math, json
from fractions import Fraction
w=complex(0.5,math.sqrt(3)/2); rho=complex(0.5,math.sqrt(3)/2)
def comma(a,b):
    # a fifths + b major thirds, brought back to the octave nearest 1: 3^a 5^b / 2^k as a ratio
    r=Fraction(3,2)**a*Fraction(5,4)**b
    while r>Fraction(4,3)**0*Fraction(3,2)**0*2**0.5: r/=2
    while r<2**-0.5: r*=2
    if r<1: r=1/r
    return r
def cents(r): return 1200*math.log2(float(r))
def reduce(t):
    if t.imag<0:t=t.conjugate()
    for _ in range(300):
        t=complex(t.real-round(t.real),t.imag)
        if abs(t)<1-1e-12:t=-1/t
        else:break
    return t
def hd(a,b): return math.acosh(1+abs(a-b)**2/(2*a.imag*b.imag))
out=[]
for n in range(5,73):
    f=round(n*math.log2(1.5)); t=round(n*math.log2(1.25))
    if math.gcd(math.gcd(f,t),n)!=1: continue
    vs=sorted([(a,b) for a in range(-n,n+1) for b in range(-n,n+1) if (a*f+b*t)%n==0 and (a,b)!=(0,0)],key=lambda v:abs(v[0]+v[1]*w))
    v1=vs[0];v2=next(v for v in vs[1:] if v1[0]*v[1]-v1[1]*v[0]!=0)
    tau=reduce((v2[0]+v2[1]*w)/(v1[0]+v1[1]*w));tau=complex(abs(tau.real),tau.imag)
    c1,c2=comma(*v1),comma(*v2)
    out.append((hd(tau,rho),n,v1,v2,c1,c2))
for d,n,v1,v2,c1,c2 in sorted(out)[:8]:
    print(f"{n:3d}-tone  distance to rho {d:.4f} | commas {c1} ({cents(c1):.1f} c) and {c2} ({cents(c2):.1f} c)")
for d,n,v1,v2,c1,c2 in out:
    if n in (12,19,31,53,61): print(f"{n:3d}-tone: erases {c1} ({cents(c1):.1f} cents) and {c2} ({cents(c2):.1f} cents)")
# chance: for each n, the fraction of (fifth, third) step pairs giving a hexagonal torus
exp=0
for n in range(5,1001):
    good=sum(1 for u in range(n) if (u*u-u+1)%n==0)
    exp+=good/n
print(f"expected number of hexagonal tunings up to 1000 if the third were a random multiple of the fifth: {exp:.2f}  (found 1)")
