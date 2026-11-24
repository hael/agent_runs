#!/bin/bash
S=/Users/elmlundho/agent_work/arun/mlxf_m1/scratch
$S/run_p5_sweep.sh b 1 1
$S/run_p5_sweep.sh b 1 2
echo "SWEEPS_B1_DONE $(date '+%F %T')"
