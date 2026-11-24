#!/bin/bash
# Phase 5b: bench_polar_table suite=shiftmap, two invocations (each up to 4 attempts when flagged), GPU, full precision.
S=/Users/elmlundho/agent_work/arun/mlxf_m1/scratch
for RUN in 1 2; do
  for attempt in 1 2 3 4; do
    [ -f $S/keep/phase5b/bench/shiftmap3_r$RUN/DONE ] && break
    $S/run_bench_case_5b.sh shiftmap3_r$RUN suite=shiftmap grid=shiftmap_grid.txt maps=window,screen ptiles=64,256,1024 device=gpu
  done
done
echo "SHIFTMAP_DONE $(date '+%F %T')"
