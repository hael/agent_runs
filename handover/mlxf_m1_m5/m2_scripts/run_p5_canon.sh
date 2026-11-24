#!/bin/bash
S=/Users/elmlundho/agent_work/arun/mlxf_m1/scratch
for pass in 1 2 3; do for RUN in 1 2; do for FC in b0 a0 c1; do
  F=${FC:0:1}; C=${FC:1:1}
  $S/run_bench_case.sh form_2500_4_${F}${C}_b64_r250_r${RUN} suite=time case=2500_4 form=$F compiled=$C bt=64 rt=250
done; done; done
echo "CANON_DONE $(date '+%F %T')"
