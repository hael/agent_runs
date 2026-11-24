# Maintainer rulings for mlxf_m1_m5

Decisions taken for the run. They override the plan where they differ. The first time a session applies a
ruling, it records it in the plan where it belongs (Progress, or a decision), so the reviewed diff carries it.

To add a ruling, write it here, then run `~/src/agent_runs/arun rulings mlxf_m1_m5` while the run runs, or
`~/src/agent_runs/arun resume mlxf_m1_m5` after a stop.

- **R1 (launch, 2026-11-23): the launch facts. Nothing here changes a decision.**
  - *Base.* `4706ecb2b8e1a4f77c8e9b67753a66e62b3c3b47` ("Phase 5c shift-map models, Copilot review fixes,
    parity Phase 0, release gate"), the measurement base. The copy comes from `~/src/mlx-fortran-4706ecb`, a
    clone checked out there (handover/README.md). Later commits (parity Phase 1, Codex's M5 preparation
    plan) are not in it. Phase 7's documents are merged onto main by Hans.
  - *SIMPLE pin* (decision 27). `0a8b0903eee151700305399e8e3ff53c2c21caae`, the commit Phase 5c built and
    checked against. It must be present in the M5's `~/src/SIMPLE` clone; a missing pin is a stop.
  - *The machine.* The M5 Ultra at Hans's home, `HOST=local`, launched from a Terminal there. Hans installs
    the dependencies per `doc/how2s/how2set_up_dev.md`, section 6, before launch. The run records the
    machine, versions and Xcode presence itself (prompt.md); a different MLX pair is a stop.
  - *From the M2 Ultra:* `~/src/agent_runs/handover/mlxf_m1_m5/m2_keep/` holds Phase 0's `polar_case.txt` and
    `shiftmap_grid.txt`; `m2_scripts/` holds run `mlxf_m1`'s SIMPLE build and benchmark scripts and
    summarizers. Read only; copy into scratch.
  - *Decision 5.* No BENCH output at or after `7ec7e2972` is named: s and f stay unmeasured, and the
    projection is reported as a formula.
  - *Production profiles for decision 18's width share.* None: the production-equivalent CPU cost is
    reported as unmeasured, never a stop.
  - *Builds.* The plan's `compile_debug.sh` and `compile_clean.sh` are replaced by hand-configured trees
    with the same options (prompt.md). Record this once in Phase 6's Progress, not as a deviation.
  - *NAX.* Recorded as unproven without a capture (phases.md). Hans may make a capture afterwards; its
    result goes into the report's open items, not into a gate.

- **R2 (2026-11-23, Hans: "Default + 5c experiments"): what Phase 6 times.**
  - The verdicts of decisions 14 and 18 are given on the default formulation (the weighted-particle /
    complex-FFT control), as Phase 5c left it.
  - Phase 6 then times Phase 5c's validated alternatives on the M5 as context (phases.md) and applies the
    30 % rule per map. The run reports the winner; it changes no default and no code.
