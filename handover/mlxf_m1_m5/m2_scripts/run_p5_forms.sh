#!/bin/bash
# Phase 5: formulations A, B, C with and without the compiled tail on the verdict case 2500_4 at tiles 64x64 and
# 250x1000, run $1; then up to two repeat passes over flagged ones.
S=/Users/elmlundho/agent_work/arun/mlxf_m1/scratch
RUN=$1
for pass in 1 2 3; do
  for t in 64:64 250:1000; do
    B=${t%%:*}; R=${t##*:}
    for F in a b c; do for C in 0 1; do
      $S/run_bench_case.sh form_2500_4_${F}${C}_b${B}_r${R}_r${RUN} suite=time case=2500_4 form=$F compiled=$C bt=$B rt=$R
    done; done
  done
done
echo "FORMS_DONE $RUN $(date '+%F %T')"
