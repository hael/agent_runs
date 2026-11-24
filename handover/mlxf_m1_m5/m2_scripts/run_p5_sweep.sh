#!/bin/bash
# Phase 5 timed sweep: decision 13's grid, formulation $1 (a|b|c), compiled $2 (0|1), run $3, over the four dense
# cases and the shared-representative case; then a repeat pass over every case without DONE (at most 2 passes).
S=/Users/elmlundho/agent_work/arun/mlxf_m1/scratch
F=$1; C=$2; RUN=$3
for pass in 1 2 3; do
  for cs in 1000_1 1000_4 2500_1 2500_4 neigh_reps_c1_1; do
    $S/run_bench_case.sh time_${cs}_${F}${C}_r${RUN} suite=time case=$cs form=$F compiled=$C
  done
done
echo "SWEEP_DONE $F $C $RUN $(date '+%F %T')"
