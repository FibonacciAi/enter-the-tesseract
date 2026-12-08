import mpmath as mp
exec(open('hilbert.py').read().split("NMAX=14")[0])
mp.mp.dps=40
PHI=(1+mp.sqrt(5))/2;PHIB=(1-mp.sqrt(5))/2;S5=mp.sqrt(5)
T=[]
for n in range(1,22):
    for m in range(math.floor(-n*phi)+1, math.ceil(-n*phib)):
        if m+n*phi>0 and m+n*phib<0: T.append(((m+n*PHI)/S5,(m+n*PHIB)/(-S5),120*sigma1(m,n)))
def F(z1,z2): return 1+mp.fsum(c*mp.exp(2j*mp.pi*(a*z1+b*z2)) for a,b,c in T)
rho=mp.mpc(0.5,mp.sqrt(3)/2)
def zeromid(d):
    m=rho
    for _ in range(40):
        f=F(m-d/2,m+d/2);h=mp.mpf('1e-20');df=(F(m+h-d/2,m+h+d/2)-f)/h;m=m-f/df
    return m
for d in [mp.mpf('1e-3'),mp.mpf('2e-3')]:
    print("delta",d," (mid-rho)/delta^2 =",mp.nstr((zeromid(d)-rho)/d**2,20))
d1,d2=mp.mpf('1e-3'),mp.mpf('2e-3');c1=(zeromid(d1)-rho)/d1**2;c2=(zeromid(d2)-rho)/d2**2
c=(4*c1-c2)/3                                   # Richardson: remove the delta^2 correction
print("c =",mp.nstr(c,25))
im=c.imag
for name,v in [("1/(4 sqrt3)",1/(4*mp.sqrt(3))),("sqrt3/12",mp.sqrt(3)/12)]: print(name,mp.nstr(v,20))
rel=mp.pslq([im,1,mp.sqrt(3),1/mp.pi,mp.sqrt(3)/mp.pi,1/mp.pi**2,mp.sqrt(3)/mp.pi**2,mp.sqrt(5),mp.sqrt(15)],maxcoeff=2000,maxsteps=10**6)
print("relation for Im c:",rel)
