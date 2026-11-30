#!/bin/sh
# Run quad, seed, pack and eval on the edge case and on generated arrays.
set -e
T=$(mktemp -d)
python3 run.py quad tests_own/edge.fp > $T/edge.pts
python3 run.py seed tests_own/edge.fp $T/edge.pts
for spec in "2 2 --pads split" "4 4 --pads lanes --blockage" "8 8 --pads random --fixed"; do
    python3 experiments/gen_fp.py $spec > $T/g.fp
    python3 run.py quad $T/g.fp > $T/g.pts
    python3 run.py seed $T/g.fp $T/g.pts > $T/g.sp
    python3 run.py pack $T/g.fp $T/g.sp > $T/g.pl
    echo "$spec: $(wc -l < $T/g.pts) movable macros, $(python3 run.py eval $T/g.fp $T/g.pl | head -1)"
done