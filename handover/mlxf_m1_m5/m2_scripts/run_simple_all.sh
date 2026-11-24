#!/bin/bash
# Phase 0 steps 4, 5 and 7 at the SIMPLE pin, one invocation at a time.
S=/Users/elmlundho/agent_work/arun/mlxf_m1/scratch
C=$S/run_simple_case.sh
for rep in 1 2; do
  for ns in 1000 2500; do for nst in 1 4; do
    $C block_prod_s${ns}_n${nst}_t24_r${rep} 24 suite=block_prod nspace=$ns nstates=$nst nptcls=2000
  done; done
done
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
echo "ALL_DONE $(date '+%F %T')"
