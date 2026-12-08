import numpy as np, sys
exec(open('scan.py').read().split("Ds=[int(x)")[0])
M=lambda z:(z-2)/(2*z-1)
zs=[0.31+1.21j,0.07+1.43j,0.44+1.02j,0.6+0.95j,0.25+1.6j]
ref=None;rows={}
for D in [int(x) for x in sys.argv[1:]]:
    F,zk=ring(D);g=np.array([F(z,M(z)) for z in zs]);rows[D]=(g,zk)
    print(D,"zeta_K(-1)=",round(zk,6),"restriction at 5 points:",np.round(g,6),flush=True)
base=rows[5][0]
for D,(g,zk) in rows.items():
    print(f"D={D}: ratio to D=5 at the 5 points:",np.round(g/base,8))
