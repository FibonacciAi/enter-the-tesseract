import numpy as np
exec(open('scan.py').read().split("Ds=[int(x)")[0])
M=lambda z:(z-2)/(2*z-1)
for D in (5,13,3):
    F,_=ring(D)
    f=lambda z:F(z,M(z))/(2*z-1)**2
    for z in (0.55+0.95j,0.42+1.0j,0.6+1.05j,0.5+1.2j):
        w=M(z)
        if w.imag<0.5: continue
        r=9*f(w)/((2*z-1)**4*f(z))
        print(f"Q(sqrt{D}) z={z}: (f|M)(z)/f(z) = {r.real:+.10f} {r.imag:+.1e}i")
