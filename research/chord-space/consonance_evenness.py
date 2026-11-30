# Are consonant chords near-even? Just-intonation triads x:y:z (three different notes, no octave doubling),
# simplicity = Tenney height log2(xyz), evenness = distance (semitones) from the augmented triad (4,4,4).
import math, random
from scipy.stats import spearmanr
tri=[]
for x in range(2,25):
    for y in range(x+1,2*x):
        for z in range(y+1,2*x):
            if math.gcd(math.gcd(x,y),z)!=1: continue
            a=math.log2(y/x)*12;b=math.log2(z/y)*12;c=12-a-b
            tri.append((math.log2(x*y*z),math.sqrt((a-4)**2+(b-4)**2+(c-4)**2),f"{x}:{y}:{z}"))
tri.sort()
for N in (20,50,200):
    r=spearmanr([t[0] for t in tri[:N]],[t[1] for t in tri[:N]]); print(N,"simplest: Spearman",round(r.statistic,3),"p",round(r.pvalue,4))
random.seed(1);R=sorted(math.sqrt((p[0]-4)**2+(p[1]-p[0]-4)**2+(12-p[1]-4)**2) for p in (sorted(random.uniform(0,12) for _ in range(2)) for _ in range(100000)))
d=[t[1] for t in tri if t[2]=="4:5:6"][0]; print("4:5:6 distance",round(d,2),"random fraction at least as even",sum(r<=d for r in R)/len(R))
