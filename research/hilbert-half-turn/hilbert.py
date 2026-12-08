# Weight-2 Hilbert Eisenstein series for Q(sqrt5): E(z1,z2) = 1 + 120 * sum_{nu in d^-1, nu >> 0} sigma1((nu) d) e^{2 pi i (nu z1 + nu' z2)}
# nu = (m + n*phi)/sqrt5 ; trace(nu) = n. sigma1 over ideals of Z[phi] (class number 1).
import math, json, cmath
from sympy import factorint
phi=(1+5**0.5)/2; phib=(1-5**0.5)/2
def norm(m,n): return m*m+m*n-n*n          # N(m+n*phi)
def split_primes(p):
    # find a+b*phi with norm +-p
    for b in range(1,4*p):
        for a in range(-4*p,4*p):
            if abs(norm(a,b))==p: return (a,b)
def divides(a,b,m,n):   # does (a+b phi) divide (m+n phi)?  compute (m+n phi)/(a+b phi) in Q(phi)
    # (m+n phi)(a+b phib)/N(a+b phi); a+b phib = (a+b) - b phi
    c,d=a+b,-b; N=norm(a,b)
    # (m+n phi)(c+d phi) = mc + (md+nc) phi + nd phi^2, phi^2=phi+1
    re=m*c+n*d; im=m*d+n*c+n*d
    return re%N==0 and im%N==0
def sigma1(m,n):
    N=abs(norm(m,n)); s=1
    for p,e in factorint(N).items():
        if p==5: s*= sum(5**k for k in range(e+1))          # ramified prime (sqrt5), norm 5
        elif p%5 in (1,4):
            a,b=split_primes(p); a2,b2=a+b,-b                # the two conjugate primes
            # exponent of each prime in (m+n phi)
            def val(a,b):
                k=0; mm,nn=m,n
                while divides(a,b,mm,nn):
                    c,d=a+b,-b; P=norm(a,b); re=mm*c+nn*d; im=mm*d+nn*c+nn*d; mm,nn=re//P,im//P; k+=1
                return k
            e1=val(a,b);e2=val(a2,b2); s*=sum(p**k for k in range(e1+1))*sum(p**k for k in range(e2+1))
        else:                                                 # inert: prime ideal (p), norm p^2, e even
            s*=sum((p*p)**k for k in range(e//2+1))
    return s
NMAX=14; coef=[]
for n in range(1,NMAX+1):
    for m in range(math.floor(-n*phi)+1, math.ceil(-n*phib)):
        if m+n*phi>0 and m+n*phib<0:
            nu=(m+n*phi)/5**0.5; nub=(m+n*phib)/(-5**0.5)
            coef.append([nu,nub,120*sigma1(m,n)])
print(len(coef),"coefficients; first",coef[:4])
def E(z1,z2):
    return 1+sum(c*cmath.exp(2j*math.pi*(a*z1+b*z2)) for a,b,c in coef)
def E4(z):
    q=cmath.exp(2j*math.pi*z);s=1
    for k in range(1,40): s+=240*sum(d**3 for d in range(1,k+1) if k%d==0)*q**k
    return s
for z in [0.1+1.1j,0.37+0.9j,-0.2+1.5j,0.5+3**0.5/2*1j]:
    print("z =",z,"  E(z,z) =",E(z,z),"  E4(z) =",E4(z))
json.dump(coef,open('coef.json','w'))
