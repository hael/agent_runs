This run carries out Phases 6 and 7 of @PLAN@ (milestone 1) on the M5 Ultra (decision 6):

- Phase 6, the M5 Ultra: the machine, the gates in Debug and Release, SIMPLE's baseline at the pin, the
  benchmarks in full precision and then in accelerated mode, and the verdicts of decisions 14 and 18.
- Phase 7, the interim summary for the hold, the report, and the plan's move to `completed/`. Hold.

Phases 0 to 5c are done: Phases 0 to 5b by run `mlxf_m1` on the M2 Ultra, the review fixes and decisions 23 to
26 interactively, and Phase 5c by Codex. Read their Progress entries; the M2 Ultra's numbers are context,
never the verdict.

## The plan and the house rules

- The plan is written to `doc/how2s/how2write_agent_plans.md`; read it once at the start of the run.
- Read these sections of the plan:
  - Section 2: the contract.
  - Section 3: decisions 1 to 27. All are fixed: Hans's rulings, and the defaults listed after decision 27.
    Do not reopen them. Decision 27 sets the SIMPLE baseline for Phase 6; decisions 14 and 18 the verdicts.
  - Section 6: the acceptance rules. Section 7: the common rules, the stops and the gates no ruling waives.
  - Section 8: Phases 6 and 7, their exits and the file table.
  - Progress: every entry, Phase 5c's last. Phase 5c validated its alternatives (active-radius real-weight
    contraction, Hermitian direction transform, width cutoff) but left them untimed; the weighted-particle /
    complex-FFT control stays the default. Phase 6 times both (R2).
- The house rules: `doc/architecture_principles.md`, `CLAUDE.md` and `AGENTS.md`, the skills
  `mlxf-modern-fortran` (with `references/testing.md`) and `mlxf-binding`, and `doc/policies/`. The binding
  contract policy is the truth for the contract. Read them before the first edit.
- **This run edits no source file.** Phase 6 measures; Phase 7 writes documents. A defect found in source is
  a stop with its evidence, never a fix here.
- Before a phase is DONE: `scripts/check_tree.sh` passes, Debug and Release show zero compiler warnings.
- Read only: SIMPLE (`~/src/SIMPLE`), MLX and mlx-c if present, XEMA. Export into scratch what you need.
- Other plans in `doc/implementation_notes/planned/` (`mlxf_mlxc_parity.md`, `mlxf_scientific_examples.md`,
  `mlxf_fusing_note.md`, `mlxf_m1_codex.md`) are not this run's plans. Edit only the rows the file table
  gives Phase 7.
- Record each phase in the plan's Progress section as the base prompt says: date, machine, base, files
  changed; each exit item with its evidence and log paths under @ROOT@; decisions taken under delegation;
  "what it means, in short". Record owner decisions you apply and batches you deliver in
  `doc/history/2026-11.md`, or in `2026-12.md` from December 1.
- `doc/implementation_notes/planned/mlxf_milestone1_report.md` is run `mlxf_m1`'s interim report. It stays
  where it is; Phase 7's report (`@REPORT@`) cites it.

## Base and pins

- **Base:** HEAD of the copy, Hans's commit after Phase 5c (R1 gives the hash). Record the full hash in
  Phase 6. Run `git --no-optional-locks status --short` at the start of every phase and keep the output in
  the journal. A change the run did not make is a stop.
- **The SIMPLE pin** is the one Phase 5c measured against (decision 27; R1 gives the hash, which Phase 5c's
  Progress entry must name). Export it:
  `git -C ~/src/SIMPLE archive <pin> | tar -x -C @ROOT@/scratch/keep/simple_src`. Never build `~/src/SIMPLE`
  in place or read results from it. A pin missing from the M5's clone is a stop.
- **Phase 0's reference files** from the M2 Ultra, `polar_case.txt` and `shiftmap_grid.txt` (and Phase 5c's
  case files if it added any), are in `~/src/agent_runs/handover/mlxf_m1_m5/m2_keep/` (read only; copy them to `@ROOT@/scratch/m2_keep/` first). They are
  the comparison for Phase 6 step 3, not inputs: Phase 6 writes its own `scratch/keep/polar_case.txt` and
  `shiftmap_grid.txt` from its own SIMPLE runs, and the benchmarks read those. A difference in a polar
  dimension, half count or grid column is a stop.

## Building, testing and running on this machine

- **What you may run.** You are explicitly authorized, all inside @ROOT@, to compile, link and run CMake
  builds of mlx-fortran and of the SIMPLE export, and to run their fast gates, CTest, `mlxf_test_exec` and
  `simple_test_exec`.
- **The machine** is @HOST@, the M5 Ultra. Its core counts, memory, GPU, macOS and toolchain were not known
  when this spec was written: record them in Phase 6 step 1 (`sysctl hw.ncpu hw.perflevel0.physicalcpu
  hw.perflevel1.physicalcpu hw.memsize`, `sw_vers`, `gfortran --version`, `cmake --version`, `xcrun --find
  metal` and `xcodebuild -version` if present). R1 records what Hans installed.
  - The dependencies are installed by Hans as `doc/how2s/how2set_up_dev.md`, section 6 says: MLX 0.32.4
    and mlx-c 0.8.0. Record `brew list --versions mlx mlx-c gcc cmake fftw libtiff`, `otool -L` of
    `libmlxc.dylib` and `python3 --version`. Do not install, upgrade or unlink anything. A missing
    dependency, or a different MLX pair, is a stop.
  - `CMAKE_BUILD_PARALLEL_LEVEL` is exported as half the logical cores; use it for every make and install.
  - `CLAUDE_CLI=/usr/bin/false` and `MLX_ENABLE_TF32=0` are exported; leave them set. Only the accelerated
    rows set `MLX_ENABLE_TF32=1`, on that one command line, and every such row says so.
- **Builds.** Build trees live in @ROOT@/scratch. Never use the copy's `compile_*.sh` or `recompile.sh`.
  Configure each tree yourself:

      cmake -S <src> -B <tree> -DCMAKE_BUILD_TYPE=<Debug|Release> -DBUILD_TESTS=ON -DFORTLS=OFF \
            -DMLXF_WERROR=ON -DCMAKE_INSTALL_PREFIX=<tree>
      cmake --build <tree> && <src>/scripts/run_fast_gate.sh <tree> && cmake --build <tree> --target install

  "From scratch" means a new, empty tree. Run the test executable from `<tree>/test/`, or from `<tree>/bin`
  after the install, never from a stale tree.
- **The GPU.** Before any device test, check from inside this session that `mlxf_test_exec test=unit_core`
  reports one GPU device and prints its name and architecture. 0 is a stop (a headless session may not see
  the GPU: say so in the stop).
- **SIMPLE.** Run `mlxf_m1`'s scripts are the model: `~/agent_work/arun/mlxf_m1/scratch/` on the M2 Ultra.
  Copies are in `~/src/agent_runs/handover/mlxf_m1_m5/m2_scripts/`: adapt copies in scratch; otherwise write your own from
  Phase 0's Progress entry. Configure SIMPLE with `-DFORTLS=OFF`. Its CMake fetches OpenBLAS at configure
  time, so the first configure needs the network; a failed fetch is a stop.
- **Timed runs** (section 7's rule):
  - Release, nothing else of yours running, `uptime` recorded before and after.
  - A run during which other processes took more than 400 % of a core, or the background load rose above 4,
    is repeated.
  - Two invocations, the spread reported, and the precision mode in every row.
  - Start each in the background with nohup, its log in `scratch/logs`, and build nothing heavy while it
    runs.
- **Memory.** The benchmarks' budget is a quarter of the GPU's `memory_size` at run time (the review's
  rule). Record the value. Prune configurations before allocation, never by paging.

## Under delegation

- The order of the timed runs, the scripts and the layout of scratch are yours.
- These are stops (section 7), not deviations:
  - a frozen number that would have to move, or a gate that fails on the M5 that passed on the M2;
  - a SIMPLE suite missing from `suite=list`, or a map differing between teams;
  - a source edit that seems needed;
  - a file outside the table.
