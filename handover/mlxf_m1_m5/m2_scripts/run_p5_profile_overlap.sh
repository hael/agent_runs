#!/bin/bash
# Phase 5: profile (two invocations), overlap without load (two), overlap under the run's own CPU memory-streaming
# load (two: a stream process of 16 threads started just before), all at the canonical plan on 2500_4.
S=/Users/elmlundho/agent_work/arun/mlxf_m1/scratch
X=$S/p4_release/test/mlxf_test_exec
for pass in 1 2 3; do
  for RUN in 1 2; do
    :
    $S/run_bench_case.sh overlap2_2500_4_none_r${RUN} suite=overlap case=2500_4 load=none
    D=$S/keep/phase5/bench/overlap2_2500_4_stream_r${RUN}
    if [ ! -f $D/DONE ]; then
      mkdir -p $S/keep/phase5/bench/stream_logs
      $X test=bench_polar_table suite=stream seconds=150 nthr=16 > $S/keep/phase5/bench/stream_logs/stream_r${RUN}_p${pass}.log 2>&1 &
      SPID=$!
      sleep 5
      OWN_LOAD=1 $S/run_bench_case.sh overlap2_2500_4_stream_r${RUN} suite=overlap case=2500_4 load=stream16
      wait $SPID
    fi
  done
done
echo "PROFILE_OVERLAP_DONE $(date '+%F %T')"
