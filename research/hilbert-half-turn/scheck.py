import sys
D=int(sys.argv[1]); sys.argv=['x',str(D)]
exec(open('rings.py').read().split("z=mp.mpc(0.13,1.07)")[0])
for z1,z2 in [(mp.mpc(0.2,1.3),mp.mpc(-0.1,1.1)),(mp.mpc(0.4,1.05),mp.mpc(0.3,1.6))]:
    lhs=F(-1/z1,-1/z2); rhs=z1**2*z2**2*F(z1,z2)
    print(f"Q(sqrt{D}) S-check at ({mp.nstr(z1,3)},{mp.nstr(z2,3)}): |E(-1/z1,-1/z2) - z1^2 z2^2 E(z1,z2)| = {mp.nstr(abs(lhs-rhs),3)}  (size {mp.nstr(abs(rhs),3)})")
