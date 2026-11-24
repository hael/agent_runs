#!/bin/bash
# One timed invocation of mlxf_test_exec test=bench_polar_table in its own directory under scratch/keep/phase5b/bench/ (Phase 5b exit binary).
# usage: run_bench_case.sh <case_name> <bench args...>
# Waits until the 1-minute load is at most 4 and other processes take at most 250 % (at most 15 min), records uptime
# before and after, samples every 5 s the CPU of every process other than mlxf_test_exec (other_cpu, % of one core),
# and flags REPEAT when the wait timed out or other_cpu exceeded 400 at any sample. A directory with DONE is skipped.
R=/Users/elmlundho/agent_work/arun/mlxf_m1
X=$R/scratch/p5b_release/bin/mlxf_test_exec
[ -x "$X" ] || { echo "no p5b_release binary"; exit 1; }
OUT=$R/scratch/keep/phase5b/bench
CASE=$1; shift
export MLX_ENABLE_TF32=0
load1() { sysctl -n vm.loadavg | awk '{print $2}'; }
other() { ps -A -o %cpu=,comm= | awk '$2 !~ /mlxf_test_exec/ {s+=$1} END {printf "%.0f", s}'; }
D=$OUT/$CASE
mkdir -p $OUT
if [ -f $D/DONE ]; then echo "skip $CASE (done)"; exit 0; fi
if [ -d $D ]; then mv $D $D.prev_$(date +%H%M%S); fi
mkdir -p $D; cd $D
cp $R/scratch/keep/polar_case.txt $R/scratch/keep/shiftmap_grid.txt .
waited=0
# OWN_LOAD=1: the run's own CPU memory-streaming load (a stream process) is running by design; the load wait would
# wait on it, so only other processes' CPU is waited for (the stream is an mlxf_test_exec, excluded from other_cpu)
if [ "${OWN_LOAD:-0}" = 1 ]; then load1() { echo 0; }; fi
while { awk -v l=$(load1) 'BEGIN{exit !(l > 4)}' || [ "$(other)" -gt 250 ]; } && [ $waited -lt 900 ]; do sleep 15; waited=$((waited+15)); done
echo "$(date '+%F %T') before: $(uptime) waited=${waited}s" > uptime.txt
echo "$X test=bench_polar_table cases=polar_case.txt $* (MLX_ENABLE_TF32=0)" > cmd.txt
( while true; do
    o=$(other)
    echo "$(date +%T) other_cpu $o load $(load1)"
    if [ "$o" -gt 250 ]; then ps -A -o %cpu=,comm= | awk '$2 !~ /mlxf_test_exec/' | sort -rn | head -4 | sed 's/^/    top /'; fi
    sleep 5
  done ) > sampler.txt 2>&1 &
SP=$!
t0=$(date +%s)
/usr/bin/time -l $X test=bench_polar_table cases=polar_case.txt "$@" > run.log 2>&1
rc=$?
t1=$(date +%s)
kill $SP 2>/dev/null; wait $SP 2>/dev/null
echo "$(date '+%F %T') after: $(uptime) rc=$rc elapsed=$((t1-t0))s" >> uptime.txt
maxo=$(awk '$2 == "other_cpu" {v=$3+0; if (v > m) m = v} END{print m+0}' sampler.txt)
flag=ok
if [ $waited -ge 900 ] || [ "$maxo" -gt 400 ]; then flag=REPEAT; fi
echo "$(date '+%F %T') $CASE rc=$rc elapsed=$((t1-t0))s waited=${waited}s max_other_cpu=$maxo $flag" | tee -a $OUT/summary.txt
[ $rc -eq 0 ] && [ $flag = ok ] && touch DONE
exit 0
