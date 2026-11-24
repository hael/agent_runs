#!/bin/bash
K=/Users/elmlundho/agent_work/arun/mlxf_m1/scratch/keep
L=/Users/elmlundho/agent_work/arun/mlxf_m1/scratch/logs
/Users/elmlundho/agent_work/arun/mlxf_m1/scratch/build_base.sh $K/base_src $K/base_debug Debug > $L/base_debug.log 2>&1; echo "debug rc=$?" >> $L/base_builds.rc
/Users/elmlundho/agent_work/arun/mlxf_m1/scratch/build_base.sh $K/base_src $K/base_release Release > $L/base_release.log 2>&1; echo "release rc=$?" >> $L/base_builds.rc
