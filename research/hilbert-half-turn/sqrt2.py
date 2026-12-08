import sys; sys.argv=['x','2']
exec(open('rings.py').read().split("z=mp.mpc(0.13,1.07)")[0])
rho=mp.mpc(0.5,mp.sqrt(3)/2)
def zeropair(d,iters=60):
    m=rho+(-1j/(4*mp.sqrt(3)))*d*d
    for _ in range(iters):
        f=F(m-d/2,m+d/2);h=mp.mpf('1e-18');m=m-f/((F(m+h-d/2,m+h+d/2)-f)/h)
    return m, abs(F(m-d/2,m+d/2))
def hdist(a,b): return mp.acosh(1+abs(a-b)**2/(2*a.imag*b.imag))
for dd in ['0.1','0.3','0.6','0.9']:
    d=mp.mpf(dd);m,res=zeropair(d);z1,z2=m-d/2,m+d/2
    cx=(z1.real+z2.real)/2;R=abs(z1-cx);hm=mp.mpc(cx,R)
    print(f"delta {dd}: z1 = {mp.nstr(z1,18)} | residual {mp.nstr(res,3)} | hyperbolic midpoint {mp.nstr(hm,22)} | distance to rho {mp.nstr(hdist(hm,rho),3)}")
# is z2 the half-turn of z1 about rho? half-turn about rho in the hyperbolic plane maps z1 to the point on the geodesic through rho at equal distance
