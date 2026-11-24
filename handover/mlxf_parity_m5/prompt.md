This run carries out Phases 2 and 3 of @PLAN@ (parity with mlx-c) on the M5 Ultra, in that order
(decision 25; R1):

- Phase 2, reductions, scans, sorting and shape: it opens with the base measurements on this machine.
- Phase 3, indexing and data types. **The run ends at Phase 3's hold**: Hans reads the API before Phase 4.

Phases 0 and 1 are done. Phase 0 was interactive (decision 23). Phase 1 was run `mlxf_parity` on the M2 Ultra,
stopped by R5 at the move to the M5. Read their Progress entries, and the rulings R3 and R4 below, which still
apply.

## The plan and the house rules

- The plan is written to `doc/how2s/how2write_agent_plans.md`; read it once at the start of the run.
- Read the whole plan. All decisions (1 to 25) and the defaults after them are fixed: Hans's rulings. Do not
  reopen them. These bind most here:
  - decision 6: the names table, which you may not deviate from;
  - decision 7: axes, `dim`/`dims`, `keepdims`, `ddof`;
  - decision 8: one-based indices and positions;
  - decision 13: data types;
  - decision 20: tests, table-driven per family;
  - section 6: tolerances, measured on seed 1, frozen, then judged on seeds 2 and 3;
  - section 7: the common rules, the stops and the gates no ruling waives.
- The house rules are these. Read all of them before the first edit:
  - `doc/architecture_principles.md`: the register;
  - `CLAUDE.md` and `AGENTS.md`;
  - the skills `mlxf-binding` (the procedure for every wrapper) and `mlxf-modern-fortran` (with
    `references/testing.md`);
  - `doc/policies/`. The binding contract policy is the truth for the contract; each phase updates it for its
    conventions.
- Before a phase is DONE:
  - `scripts/check_tree.sh` passes;
  - every touched Fortran file goes through `scripts/restyle_fortran.py` and `scripts/format_use_blocks.py`;
  - Debug and Release show zero compiler warnings with `-DMLXF_WERROR=ON`.
- **The ledger moves with the code.** A wrapper's change turns its lines of `scripts/mlxc_parity.txt` from
  `pending N <name>` to `public <name>`, or to `plumbing -` if the function serves only as a helper.
  `PARITY_PENDING` in `scripts/check_rules.py` is lowered to the new count in the same change. Rule
  `parity` fails while they disagree.
  - Rule `parity` treats a phase as closed when its Progress heading reads
    `### Phase N, <title>: <date> (run mlxf_parity) - complete`. Write exactly that form, and only when the
    phase's pending lines are zero.
- These are read only: MLX (`~/src/mlx`), mlx-c (`~/src/mlx-c`), SIMPLE and XEMA. Export into scratch what you
  need. To re-check MLX behaviour in C, `scripts/probes/mlx_behaviour_probe.c` is the model; write new probes in
  scratch.
- Record each phase in the plan's Progress section as the base prompt says:
  - date, machine, base, files changed;
  - each exit item with its evidence and log paths under @ROOT@;
  - frozen tolerances, with the timestamp of their sub-phase *a* entry;
  - decisions taken under delegation;
  - "what it means, in short".

  Record delivered batches in `doc/history/2026-11.md`, or in `2026-12.md` from December 1.
- The plan stays in `planned/`. The report the last phase writes (`@REPORT@`) is the **interim** report for
  Hans's hold after Phase 3. Phase 9 replaces it later.

## Base

- **Base:** HEAD of the copy, Hans's commit of run `mlxf_parity`'s Phase 1 diff (R1). Record the hash in
  Phase 2. Run
  `git --no-optional-locks status --short` at the start of every phase and keep the output in the journal. A
  change the run did not make is a stop.
- Run `mlxf_m1_m5` (milestone 1's Phases 6 and 7) ran on this machine before you, on base `4706ecb`. Its
  documents may or may not be in your base; leave them alone. Do not edit `mlxf_milestone1.md`, `mlxf_fusing_note.md` or the kernels and
  benchmarks in `src/test/` (except the registry and the test utilities and defs your table names).

## Building and testing on this machine

- **What you may run.** You are explicitly authorized, all inside @ROOT@, to compile, link and run CMake
  builds of mlx-fortran, its fast gate, CTest and `mlxf_test_exec`, and C probes against Homebrew's mlx-c.
- **The machine** is @HOST@: the M5 Ultra. Record its cores, memory, GPU, macOS and toolchain in Phase 2
  (`sysctl hw.ncpu hw.perflevel0.physicalcpu hw.memsize`, `sw_vers`, `gfortran --version`, `cmake --version`,
  `brew list --versions mlx mlx-c`). Homebrew's `mlx` 0.32.4 and `mlx-c` 0.8.0 are expected. Do not
  install, upgrade or unlink anything with Homebrew or pip. A missing dependency or a different MLX pair
  is a stop.
  - `CMAKE_BUILD_PARALLEL_LEVEL` is exported as half the logical cores; use it for every make and install.
  - `CLAUDE_CLI=/usr/bin/false` and `MLX_ENABLE_TF32=0` are exported; leave them set.
  - `du` and `ps` are the BSD ones; check for GNU `timeout` before relying on it.
- **Builds.** Build trees live in @ROOT@/scratch. Never use the copy's `compile_*.sh` or `recompile.sh`.
  Configure each tree yourself:

      cmake -S <src> -B <tree> -DCMAKE_BUILD_TYPE=<Debug|Release> -DBUILD_TESTS=ON -DFORTLS=OFF \
            -DMLXF_WERROR=ON -DCMAKE_INSTALL_PREFIX=<tree>
      cmake --build <tree> && <src>/scripts/run_fast_gate.sh <tree> && cmake --build <tree> --target install

  - "From scratch" means a new, empty tree.
  - Run the test executable from `<tree>/test/`, or from `<tree>/bin` after the install.
  - The fast gate keeps per-entry times in `<tree>/test_runs/ctest_fast.log.timing.txt`.
- **The GPU.** Every device test needs the Metal device. Before the first test, check from inside this
  session that `mlxf_test_exec test=unit_core` reports one GPU device. 0 is a stop.
- **The base measurements** (Phase 2 opens with them, on this machine; Phase 1's were the M2's). Export the base with `git archive HEAD` to
  `scratch/keep/base_src`, and build Debug and Release from scratch twice each. Record the Release clean build
  wall time of both, the gate's per-area times and total, and the assertion counts of every area on both
  devices. These are section 6's baseline: the build-time bound (≤ 2× the base) and the gate bound (≤ base
  + 30 s) are computed from them and frozen in Phase 2's first Progress entry. Time builds with nothing
  else of yours running, with `uptime` before and after.

## Under delegation

- Helper structure, submodule layout inside `src/core/ops/` and `src/core/array/`, tester layout and the
  order of families within a phase are yours, within the house rules and the decisions.
- A new signature helper goes beside the existing ones in `mlxf_array_operations` (interface in
  `mlxf_array`), enters `ENTRY_HELPERS` of `check_rules.py`, and serves every wrapper of its class
  (skill `mlxf-binding`, section 3).
- These are stops (section 7), not deviations:
  - a frozen tolerance that would have to move, or one above the ceiling for more than three functions of a
    family;
  - an existing assertion count or result that changes;
  - an edit of the handle model (registry, `mlxf_array_lifetime`, `mlx_array`'s assignment and `final`);
  - a name that decision 6 fixes and the code cannot keep (for example a generic clash with an intrinsic);
  - more than three upstream-defect lines in one phase (decision 22);
  - the budget or a build-time bound exceeded;
  - a file outside the table.
