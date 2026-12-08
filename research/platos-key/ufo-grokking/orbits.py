# How many genuinely different frequency choices can a division-mod-97 grokker make?
# A choice = a set of 4 frequencies of the multiplicative group (Z/96, f identified with -f) that generates the group
# (needed to tell all 96 quotients apart). Two choices are the same up to symmetry if a unit u of Z/96 maps one onto the
# other (relabelling n -> n^u). We count the classes and the chance that two random choices land in the same class.
import itertools, numpy as np
from math import gcd
from functools import reduce
from collections import Counter
classes = range(1, 49)                                   # f and 96 - f merged; f = 48 is its own partner
units = [u for u in range(1, 96) if gcd(u, 96) == 1]
canon = lambda f: min(f % 96, (-f) % 96)
order = lambda f: 96 // gcd(f, 96)
for size in (1, 2, 3, 4):
    sets = [S for S in itertools.combinations(classes, size) if reduce(gcd, S + (96,)) == 1]
    orbit = {}
    for S in sets:
        if S in orbit: continue
        orb = {tuple(sorted({canon(u * f) for f in S})) for u in units}
        orb = {o for o in orb if len(o) == size}
        for o in orb: orbit[o] = min(orb)
    sizes = Counter(orbit.values()); n = len(sets)
    same = sum((c / n) ** 2 for c in sizes.values())
    ordsets = Counter(tuple(sorted(order(f) for f in S)) for S in sets)
    print(f"{size} frequencies: {n} generating sets, {len(sizes)} classes up to relabelling; chance two random sets are one relabelling apart = {same:.4f}; {len(ordsets)} distinct order patterns")
first = (23, 38, 45, 48)
print("first UFO network's set", first, "orders", sorted(order(f) for f in first))
S = tuple(sorted(first)); orb = {tuple(sorted({canon(u * f) for f in S})) for u in units}
print("  its class has", len(orb), "members; any seed whose set is in this class is one relabelling away from it")
