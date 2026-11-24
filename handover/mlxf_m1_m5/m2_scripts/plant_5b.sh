#!/bin/bash
# Plant each negative control of Phase 5b, build, run the shift-map tests on the CPU, restore.
S=/Users/elmlundho/agent_work/arun/mlxf_m1/scratch
R=/Users/elmlundho/agent_work/arun/mlxf_m1/repo/src/test
mkdir -p $S/keep/phase5b/negative_controls $S/patch/backup
cp $R/mlxf_kernel_polar_table_shiftmap.f90 $R/mlxf_kernel_polar_table_shiftmap_tester.f90 $S/patch/backup/
for p in nyquist sign halves area tempered; do
  f=$(python3 $S/patch/plant_5b.py $p) || { echo "plant $p failed to apply"; exit 1; }
  L=$S/keep/phase5b/negative_controls/plant_$p.log
  echo "== $(date '+%F %T') plant $p in $f" > $L
  (cd $R/../.. && diff -u $S/patch/backup/$f src/test/$f) >> $L
  cmake --build $S/p5_dev_release -j 12 > $S/logs/p5b_plant_$p.build.log 2>&1 || echo "build failed" >> $L
  (cd $S/runs/p5b && $S/p5_dev_release/test/mlxf_test_exec test=unit_kernels suite=polar_shiftmap device=cpu) >> $L 2>&1
  echo "rc=$?" >> $L
  cp $S/patch/backup/mlxf_kernel_polar_table_shiftmap.f90 $S/patch/backup/mlxf_kernel_polar_table_shiftmap_tester.f90 $R/
done
cmake --build $S/p5_dev_release -j 12 > $S/logs/p5b_plant_restore.build.log 2>&1; echo "restore build rc=$?"
