cd "$(dirname "$0")"
for s in 1 2 3; do python3 plato.py add $s & done
python3 plato.py mu 1 & wait
python3 plato.py mu 2 & python3 plato.py mod3 1 & python3 plato.py mod3 2 & wait
echo ALLDONE
