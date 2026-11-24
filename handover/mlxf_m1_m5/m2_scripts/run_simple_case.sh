#!/bin/bash
# One SIMPLE polar_matching_bench invocation at the pin, in its own directory under scratch/keep/simple_baseline/.
# usage: run_simple_case.sh <case_name> <nthr> <bench args...>
# Waits until the 1-minute load is at most 4 and other processes take at most 250 % (at most 15 min), records uptime before and after, samples every 5 s
# the CPU share of every process other than simple_test_exec (other_cpu, % of one core). Flags REPEAT when the load
# stayed above 4 or other_cpu exceeded 400 at any sample. A case directory with DONE is skipped.
R=/Users/elmlundho/agent_work/arun/mlxf_m1
T=$R/scratch/keep/simple_release
OUT=$R/scratch/keep/simple_baseline
CASE=$1; NTHR=$2; shift 2
export SIMPLE_QSYS=local SIMPLE_EMAIL=agent@localhost SIMPLE_PATH=$T GFORTRAN_UNBUFFERED_ALL=y
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=$NTHR MLX_ENABLE_TF32=0
export PATH=$T/bin:$T/scripts:$PATH
load1() { sysctl -n vm.loadavg | awk '{print $2}'; }
D=$OUT/$CASE
if [ -f $D/DONE ]; then echo "skip $CASE (done)"; exit 0; fi
if [ -d $D ]; then mv $D $D.prev_$(date +%H%M%S); fi
mkdir -p $D; cd $D
waited=0
other() { ps -A -o %cpu=,comm= | awk '$2 !~ /simple_test_exec/ {s+=$1} END {printf "%.0f", s}'; }
while { awk -v l=$(load1) 'BEGIN{exit !(l > 4)}' || [ "$(other)" -gt 250 ]; } && [ $waited -lt 900 ]; do sleep 15; waited=$((waited+15)); done
echo "$(date '+%F %T') before: $(uptime) waited=${waited}s" > uptime.txt
echo "simple_test_exec test=polar_matching_bench $* nthr=$NTHR (OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=$NTHR)" > cmd.txt
( while true; do
    o=$(ps -A -o %cpu=,comm= | awk '$2 !~ /simple_test_exec/ {s+=$1} END {printf "%.0f", s}')
    echo "$(date +%T) other_cpu $o load $(load1)"
    if [ "$o" -gt 250 ]; then ps -A -o %cpu=,comm= | awk '$2 !~ /simple_test_exec/' | sort -rn | head -4 | sed 's/^/    top /'; fi
    sleep 5
  done ) > sampler.txt 2>&1 &
SP=$!
t0=$(date +%s)
simple_test_exec test=polar_matching_bench "$@" nthr=$NTHR > run.log 2>&1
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
