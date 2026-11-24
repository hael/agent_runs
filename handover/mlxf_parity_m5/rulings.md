# Maintainer rulings for mlxf_parity_m5

Decisions taken for the run. They override the plan where they differ. The first time a session applies a
ruling, it records it in the plan where it belongs (Progress, or a decision), so the reviewed diff carries it.

To add a ruling, write it here, then run `~/src/agent_runs/arun rulings mlxf_parity_m5` while the run runs, or
`~/src/agent_runs/arun resume mlxf_parity_m5` after a stop.

- **R1 (2026-11-23, the move to the M5 Ultra): the launch facts.**
  - *Scope* (decision 25; Hans, 2026-11-23: the project moves to the M5 Ultra at home, and the M5's milestone
    measurements run first). Run `mlxf_parity` on the M2 Ultra completed Phase 1 and stopped under its R5
    (handover). This run carries out Phases 2 and 3 on the M5 and ends at Phase 3's hold. Record this as a
    Progress note at the start of Phase 2; the plan's decisions are unchanged.
  - *Base.* Hans's commit of run `mlxf_parity`'s Phase 1 diff on main (after `9fff9e8`), pulled onto the M5.
    Its Progress has the `### Phase 1, ... - complete` entry, and the ledger has no `pending 1` line.
  - *Machine.* The M5 Ultra, `HOST=local`. Phase 2 opens with base measurements here (prompt.md); the M2's
    Phase 1 numbers are context, not bounds.
  - *Builds.* Hand-configured trees with the plan's options (prompt.md), recorded once in Phase 2's Progress.

The rulings of run `mlxf_parity` that still apply, unchanged:

- **R3 (2026-11-23, Hans: "re-run the timings in the end"): the base timings are re-measured at the end.**
  Phase 1's base measurements ran while another job loaded this Mac (a SIMPLE build and timing run through
  the build bridge, from 15:50). Record them as measured, with the load, and proceed. At the end of Phase 3,
  before the interim report:
  - re-run the base Release clean build (twice) and the base gate's per-area times on an idle machine;
  - re-run the same timings on Phase 3's tree, interleaved with the base, `uptime` before and after each;
  - judge section 6's build and gate bounds on these final pairs. The Phase 1 numbers are context only.

  If the machine is not idle (load above 4, or other processes above 400 % of a core), wait, up to 2 hours
  in total, re-checking every 10 minutes. After that, run anyway and record the load beside the numbers.

- **R4 (2026-11-23, Hans, on the Phase 1 stop): calibrate per plan section 6, and keep GPU `expm1`
  with its defect documented.**
  - *The stop's cause* was the spec, not the run. phases.md said 1a calibrates on the CPU device only, but
    the plan's section 6 says seed 1 on both devices. phases.md is corrected (2a follows the same rule).
  - *GPU `erf`:* freeze its tolerance per section 6 from seed 1 on both devices, `max(2 × observed, 4 eps)`
    over the two devices: GPU 6.331 eps32 gives 12.66 eps32. Record in Phase 1a's entry, with this ruling and
    the time, that the GPU seed-1 value was observed before this ruling and that seeds 2 and 3 were already
    seen. This follows the plan's rule; it is not a relaxation. Check the other functions the same way: any
    whose frozen value would change under section 6 is re-frozen and listed in the same entry, and seeds 2
    and 3 are re-judged.
  - *GPU `mlx_expm1` (168 eps32, an MLX defect):* it stays `public`, with no exclusion and no workaround.
    The binding policy states the GPU defect next to the float64 exceptions. Its GPU test holds a separate,
    named bound of 2 × the observed seed-1 GPU maximum (from 1a's log), recorded in Progress. The CPU keeps
    its section 6 bound. Add a numbered entry to `doc/collaboration/apple_questions.md` with the C probe (copy
    it beside `scripts/probes/` as `scripts/probes/expm1_gpu_probe.c` if the table allows; otherwise keep it in
    scratch and quote it) and the error-versus-x table.
  - *Later phases:* a GPU or CPU accuracy defect of MLX above the ceiling gets the same treatment (kept,
    documented, separate named bound, Apple entry), and the phase goes on. More than three in one phase is
    still a stop (decision 22).


On the M5, R3's "Phase 1's base measurements" are Phase 2's (this machine's), and R4's calibration rule
applies to 2a. R4's Phase 1 specifics (erf, expm1) are already in the base.
