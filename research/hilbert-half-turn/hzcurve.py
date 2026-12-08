import sys
D=int(sys.argv[1]); sys.argv=['x',str(D)]
exec(open('rings.py').read().split("z=mp.mpc(0.13,1.07)")[0])
M=lambda z:(z-2)/(2*z-1)
pts=[mp.mpc(0.3,1.2),mp.mpc(-0.2,0.9),mp.mpc(0.1,1.6),mp.mpc(0.45,1.05),mp.mpc(0.7,1.3)]
for z in pts:
    w=M(z)
    if w.imag<=0.5: continue
    v=F(z,w);ref=abs(F(z,z+0.2j))
    print(f"Q(sqrt{D}) z1={mp.nstr(z,4)} z2={mp.nstr(w,6)}  |E(z1,z2)| = {mp.nstr(abs(v),3)}   (a nearby generic point: {mp.nstr(ref,3)})")
