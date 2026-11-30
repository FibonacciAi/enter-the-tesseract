import numpy as np, sys, math
from fractions import Fraction
exec(open('scan.py').read().split("Ds=[int(x)")[0])
M=lambda z:(z-2)/(2*z-1)
zs=[0.6+0.95j,0.44+1.02j,0.52+0.99j]       # points where both copies stay well above the real line
def disc(D): return D if D%4==1 else 4*D
F5,_=ring(5);b=np.array([F5(z,M(z)) for z in zs])
for D in [int(x) for x in sys.argv[1:]]:
    F,zk=ring(D);g=np.array([F(z,M(z)) for z in zs]);r=(g/b).real;d=disc(D)
    val=r.mean();spread=r.max()-r.min()
    print(f"D={D:3d} d={d:3d} zeta_K(-1)={Fraction(zk).limit_denominator(1000)}  lambda/lambda5 = {val:.9f} (spread {spread:.1e})  x 3d^2 = {val*3*d*d:.4f}",flush=True)
