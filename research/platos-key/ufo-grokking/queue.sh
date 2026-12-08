#!/bin/bash
# Four lanes on four cores. Plain training (wd 0.03) needs ~100k steps; UFO runs a few thousand to ~20k.
cd "$(dirname "$0")"
(python3 run.py 1 baseline > log_base1.txt 2>&1) &
(python3 run.py 2 baseline > log_base2.txt 2>&1) &
(python3 run.py 4 baseline > log_base4.txt 2>&1) &
(for s in 1 3 4 6; do python3 run.py $s scheduled intracomponent attention > log_intra$s.txt 2>&1; done
 for s in 1 2 4; do python3 run.py $s scheduled intercomponent attention > log_inter$s.txt 2>&1; done) &
wait; echo QUEUE DONE
