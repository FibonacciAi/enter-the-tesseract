# Voice-leading distance (minimal total semitone motion, any pairing of notes) from every 3- and 4-note chord
# in 12-tone equal temperament to the nearest still point (augmented triad; diminished seventh).
import itertools
from collections import Counter
def vl(a,b):
    return min(sum(min((x-y)%12,(y-x)%12) for x,y in zip(a,p)) for p in itertools.permutations(b))
TYPES={(0,4,7):"major",(0,3,7):"minor",(0,3,6):"diminished",(0,4,8):"augmented",(0,4,7,10):"dominant 7th",
       (0,3,6,10):"half-diminished 7th",(0,3,7,10):"minor 7th",(0,4,7,11):"major 7th",(0,3,6,9):"diminished 7th"}
def kind(ch):
    for r in range(12):
        t=tuple(sorted((x-r)%12 for x in ch))
        if t in TYPES: return TYPES[t]
    return "other"
for n,center in [(3,(0,4,8)),(4,(0,3,6,9))]:
    centers={tuple(sorted((x+r)%12 for x in center)) for r in range(12)}
    c=Counter((min(vl(ch,z) for z in centers),kind(ch)) for ch in itertools.combinations(range(12),n))
    for (d,k),m in sorted(c.items()):
        if d<=2: print(n,"notes  distance",d,":",m,k)
