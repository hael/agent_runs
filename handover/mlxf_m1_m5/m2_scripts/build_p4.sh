#!/bin/bash
S=/Users/elmlundho/agent_work/arun/mlxf_m1/scratch
$S/build_base.sh /Users/elmlundho/agent_work/arun/mlxf_m1/repo $S/p4_debug Debug > $S/logs/p4_debug.log 2>&1; echo "debug rc=$?" >> $S/logs/p4_builds.rc
$S/build_base.sh /Users/elmlundho/agent_work/arun/mlxf_m1/repo $S/p4_release Release > $S/logs/p4_release.log 2>&1; echo "release rc=$?" >> $S/logs/p4_builds.rc
