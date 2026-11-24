#!/bin/bash
S=/Users/elmlundho/agent_work/arun/mlxf_m1/scratch
$S/build_base.sh /Users/elmlundho/agent_work/arun/mlxf_m1/repo $S/p5b_debug Debug > $S/logs/p5b_debug.log 2>&1; echo "debug rc=$?" >> $S/logs/p5b_builds.rc
$S/build_base.sh /Users/elmlundho/agent_work/arun/mlxf_m1/repo $S/p5b_release Release > $S/logs/p5b_release.log 2>&1; echo "release rc=$?" >> $S/logs/p5b_builds.rc
