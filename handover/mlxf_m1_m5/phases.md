# Phase notes for mlxf_m1_m5

The driver adds the section of the current phase to the prompt.

## Phase 6

- **No source file is edited.** Only the plan's Progress and the history change.
- **The machine (step 1).** Record everything prompt.md lists, the GPU's `architecture` and `device_name`
  as `unit_core` prints them, `max_buffer_length` and `memory_size`, and the macOS version against the NAX
  preconditions of `doc/how2s/how2set_up_dev.md`, section 6.
  - NAX use is stated only from a Metal capture of the workload. This unattended run has no way to make
    one through the library (the capture calls are not wrapped yet), so record NAX as **unproven**, with
    the architecture generation and macOS version as preconditions met or not. Write in Progress the
    commands Hans would run for a capture afterwards (`MTL_CAPTURE_ENABLED=1`, Xcode). Reported, not gated.
- **The base (step 2).**
  - Export with `git archive HEAD | tar -x -C @ROOT@/scratch/keep/base_src`; build
    `scratch/keep/base_debug` and `scratch/keep/base_release` from it and run the fast gate on both. Count
    compiler warnings from the logs (0 expected).
  - Record the per-entry times from `test_runs/ctest_fast.log.timing.txt` beside the M2 Ultra's.
  - `recovery_half` once on both devices (decision 3 is ruled yes); it allocates half the GPU's maximum
    buffer.
  - `unit_kernels suite=polar_table` and `suite=polar_shiftmap`, both devices, both builds. The expected
    assertion counts are Phase 5c's; a different count is a stop.
  - `bench_polar_table suite=accuracy` against the frozen pairs of Phases 4a, 5a and 5b-a, with the case
    file this phase writes in step 3 (run it after step 3's `block_prod`).
- **SIMPLE (step 3).**
  - Export the pin and build it in `scratch/keep/simple_release`. Run its fast gate and record failures per
    case. Record the BLAS and FFTW it links (`otool -L`).
  - `suite=list` must list `block_prod`, `check`, `fills`, `neigh` and `shiftmap`.
  - "All cores" is `nthr=hw.ncpu`; the performance-core run is `nthr=hw.perflevel0.physicalcpu`. Record
    both values.
  - `block_prod`: four dense cases twice, all of run 1 before run 2, `OPENBLAS_NUM_THREADS=1`, measured FFTW
    plans; then one run at the performance-core count. The fastest measured CPU block size per case is the
    verdict's denominator (decision 14).
  - `check`, `fills`, `neigh` as Phase 0 did; `neigh`'s representative, member and cone rows apart.
  - `shiftmap` twice at all cores, then once at the performance-core count, with measured plans; keep the
    TSVs, identity `.bin` files and team-identity lines. A map differing between teams is a stop.
  - Write `scratch/keep/polar_case.txt` and `scratch/keep/shiftmap_grid.txt` in Phase 0's format and diff
    them against `scratch/m2_keep/` (prompt.md). Only timing columns may differ.
- **Full precision (steps 4 and 6).** `bench_polar_table` `time`, `accuracy`, `profile`, `overlap`, then
  `suite=shiftmap`, with the default formulation (R2). Then the Phase 5c experiments (R2). Best of 3 after a warm-up, two
  invocations per case. Prune from the memory budget before allocation and record what was pruned.
- **The Phase 5c experiments (R2).** After the default's full-precision rows: each alternative and their
  combination, in the tile search grid Phase 5c names, pruned from the memory budget before allocation.
  Each is judged against the frozen gates before its timings count. Interleave candidate and default, two
  invocations each. Record every row; apply the 30 % rule and name the winner per map, or a negative
  result. A winner is a finding for Hans, not a code change here: this run edits no source.
- **Accelerated mode.** `MLX_ENABLE_TF32=1` on the command line: `time` and `accuracy`, then
  `suite=shiftmap` with its accuracy check. It counts only if it passes the same frozen gates; report pass
  or fail per gate, and the rows either way.
- **Memory (step 5).** Reconcile as section 6 requires: MLX peak, process peak, budget, and the largest
  configuration timed.
- **The verdicts.**
  - Scoring (decision 14): GPU pairs per second over `block_prod` at all cores and its fastest block size,
    same case, full precision. ≥ 2.0 go, 1.0 to 2.0 lead, < 1.0 negative. Its branch as the plan states.
    The projection of decision 5 as a function of s and f (unmeasured unless R1 names a BENCH output).
  - Shift maps (decision 18), per map (window and screen), against step 3's all-core `shiftmap` rows, with
    the caveats decision 18 lists. If no production profile with `fill map widths` and `fill map
    selections` is named in R1, say the production-equivalent CPU cost is unmeasured.
  - The M2 Ultra's numbers beside them, labelled with their pins, never as the verdict.
- **Exit.** Every item of the plan's Phase 6 exit. A case whose two invocations differ by more than 5 % is
  repeated once, then both spreads are recorded.

## Phase 7

- **The interim summary** (step 1) goes into Progress, as the plan lists it.
- **The report** `@REPORT@` in the order of section 8 of `doc/how2s/how2write_agent_plans.md`. It cites
  every Progress entry of the plan, run `mlxf_m1`'s interim report, and lists every file changed outside the
  table across the milestone.
- **The move.** `git mv` is not available to you: create
  `doc/implementation_notes/completed/mlxf_milestone1.md` with the plan's content, delete the planned copy,
  and fix the links to it in the files the table lets Phase 7 edit (README's status line,
  `mlxf_scientific_examples.md`'s Progress). Report links you could not fix (other files) for Hans.
- **README.** Its status line says milestone 1 is complete, with the two verdicts in one sentence.
- **Then the status file.** Hold: the run ends here.
