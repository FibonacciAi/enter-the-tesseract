# For each ring, test whether the weight-2 Eisenstein series vanishes on the graph of the half-turn about rho,
# and on the graph of the half-turn about i (z -> -1/z), as a check of what is special.
import sys
D=int(sys.argv[1]); sys.argv=['x',str(D)]
exec(open('rings.py').read().split("z=mp.mpc(0.13,1.07)")[0])
maps={"half-turn about rho (z-2)/(2z-1)":lambda z:(z-2)/(2*z-1),"half-turn about i  -1/z":lambda z:-1/z}
pts=[mp.mpc(0.3,1.2),mp.mpc(0.45,1.05),mp.mpc(0.6,0.95)]
for name,M in maps.items():
    vals=[abs(F(z,M(z))) for z in pts]
    print(f"Q(sqrt{D}) {name}: max |E| on the curve = {mp.nstr(max(vals),3)}")
