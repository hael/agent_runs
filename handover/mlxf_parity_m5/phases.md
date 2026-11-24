# Phase notes for mlxf_parity_m5

The driver adds the section of the current phase to the prompt.

## Phase 2

- **First, the base measurements** on the M5 (prompt.md). Write them as Progress entry "Phase 2, the
  base measurements on the M5 Ultra" with a timestamp, before any source edit.
- **Axes (decision 7)** first: one translation helper for `dim`/`dims` to MLX axes, used by every
  `_axis`/`_axes` family. The existing `sum`, `minval`, `minloc`, `mlx_logsumexp` and `mlx_cumsum` move onto
  it without changing their results (their tests stay as they are, and pass).
- **Reductions** keep Fortran's intrinsic names and semantics where decision 6 says so: `maxval`, `minval`,
  `product`, `all`, `any`, `count` (`dim` optional; absent means all dimensions, a rank-0 result), and
  `maxloc`/`minloc` (1-based int32, first extremum).
- **The softmax** of decision 7 acts on Fortran dimension 1 when `dim` is absent. The binding policy states
  this before the wrapper is written.
- **Sorting.** `mlx_sort`, `mlx_argsort` (1-based int32), `mlx_partition`, `mlx_argpartition` (`kth`
  1-based), and `mlx_topk` (values; its order is MLX's, documented). Stability is asserted on a
  4,096-element tie test on both devices (Phase 0 probe), and claimed in the policy only at the sizes tested.
- **Shape.** `cshift(a, shift, dim)` has Fortran's sign (`roll` by -shift). `mlx_movedim` and
  `mlx_swapdims` are the ledger's names for `moveaxis` and `swapaxes`. `mlx_split` and `mlx_unstack` return
  arrays of handles through an allocatable `intent(out)` dummy (subroutine form), never an allocatable
  function result of handles (the gfortran defect in `doc/compiler_issues/`). Window functions and `linspace`
  default to float32.
- **Shape tests are exact** (byte comparison against a Fortran reshaping of the same data).
- **2a / 2b**: seed 1 on both devices (plan section 6; R4), frozen in `mlxf_test_defs` and a timestamped
  Progress entry, then seeds 2 and 3 judged; for the floating-point reductions and scans (bound per section 6 in Σ|terms|).
- **Exit.** No `pending 2` line; `unit_ops` passes on both devices in both builds; the existing results
  unchanged.

## Phase 3

- **Indices (decision 8).** Index arguments are 1-based and shifted inside the graph. `mlx_take` already
  exists; extend nothing about it. `mlx_gather`/`mlx_scatter*` take a list of index arrays (an array of
  handles) and the dimensions they index (Fortran numbering). More than five inputs means a spec record in
  `mlxf_defs`.
  - `mlx_searchsorted(a, v[, right])` returns positions 1 to n+1 (Phase 0 probe plus one).
  - `mlx_unique` returns a rank-1 array.
- **Data types (decision 13).** `mlx_from`, `mlx_to`, `mlx_to_alloc`, `mlx_view` and `mlx_alloc` gain
  `integer(int8)`, `integer(int16)` and `logical(c_bool)`, in `mlxf_array_transfer` beside the existing
  kinds. `mlx_item` is a rank-0 getter per transfer kind (a subroutine with an `intent(out)` scalar if a
  generic function cannot resolve on the result kind). The device-only dtypes (uint8–64, float16, bfloat16)
  enter `MLX_DTYPES` and `mlx_astype` only.
- **The leak gate.** It is in `mlxf_array_tester` and must cover the new kinds: add them to its existing
  loops. Do not add a new loop shape. Its iteration count and the exactness of the gate are unchanged.
- **Tests.** Index and data-movement results are exact. Scatter-add with duplicate indices is checked
  against a Fortran loop; float32 accumulation order may differ, so it is judged by section 6's
  reduction bound.
- **Exit.** No `pending 3` line; `unit_ops` and `unit_array` pass on both devices in both builds; the leak
  gate is exact with the new kinds; R3's final timings are done on this machine against Phase 2's base measurements.
- **Then, before the status file:**
  - the interim report (`@REPORT@`): the ledger's counts before and after, the names added per phase, the
    frozen tolerances, findings and upstream questions, the build and gate times against the base, and what
    Hans should read at the hold (the binding policy's new sections, `mlxf.f90`'s public block, the README's
    API table);
  - then the status file. Hold: the run ends here.
