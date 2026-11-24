#!/bin/bash
# After run_simple_all.sh: rerun every case without DONE (flagged REPEAT or failed), at most 3 passes. The block_prod
# cases keep their run number: a repeat replaces the flagged run (whose directory is kept as .prev_<time>).
S=/Users/elmlundho/agent_work/arun/mlxf_m1/scratch
C=$S/run_simple_case.sh
while kill -0 20785 2>/dev/null; do sleep 20; done
for pass in 1 2 3; do
  echo "repeat pass $pass $(date '+%F %T')"
  for rep in 1 2; do for ns in 1000 2500; do for nst in 1 4; do
    $C block_prod_s${ns}_n${nst}_t24_r${rep} 24 suite=block_prod nspace=$ns nstates=$nst nptcls=2000
  done; done; done
  for ns in 1000 2500; do for nst in 1 4; do
    $C block_prod_s${ns}_n${nst}_t16_r1 16 suite=block_prod nspace=$ns nstates=$nst nptcls=2000
  done; done
  $C check_t24 24 suite=check
  $C fills_t24 24 suite=fills
  $C neigh_t24_r1 24 suite=neigh
  $C neigh_t24_r2 24 suite=neigh
  $C shiftmap_t24_r1 24 suite=shiftmap
  $C shiftmap_t24_r2 24 suite=shiftmap
  $C shiftmap_t16_r1 16 suite=shiftmap
done
echo "REPEATS_DONE $(date '+%F %T')"
