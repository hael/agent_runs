#!/bin/bash
# Phase 5b exit: fresh Debug and Release trees from scratch, then the two timed shift-map invocations on the Release install.
S=/Users/elmlundho/agent_work/arun/mlxf_m1/scratch
$S/build_p5b.sh
grep -q "debug rc=0" $S/logs/p5b_builds.rc && grep -q "release rc=0" $S/logs/p5b_builds.rc || { echo "BUILD_FAILED"; exit 1; }
$S/run_p5b_shiftmap.sh
