exec(open('cconst.py').read().split("for d in [mp.mpf('1e-3')")[0])
def hdist(a,b): return mp.acosh(1+abs(a-b)**2/(2*a.imag*b.imag))
def zeropair(d):
    m=zeromid(d);return m-d/2,m+d/2
for dd in ['0.05','0.1','0.2','0.4']:
    d=mp.mpf(dd);z1,z2=zeropair(d)
    # hyperbolic midpoint: point on the geodesic z1-z2 equidistant from both; measure its distance to rho
    lo,hi=mp.mpf(0),mp.mpf(1)
    # parametrise geodesic via Mobius map sending z1->i,  find midpoint by bisection on distance
    best=None
    # geodesic through two points at equal height: circle centred on real axis at Re mid
    cx=(z1.real+z2.real)/2; R=abs(z1-cx); mid=mp.mpc(cx,R)
    print(f"delta {dd}: distance from rho to the hyperbolic midpoint = {mp.nstr(hdist(mid,rho),6)}   ratio to delta^4: {mp.nstr(hdist(mid,rho)/d**4,6)}")
