# Moving the mlx-fortran runs to the M5 Ultra (2026-11-23)

Two arun runs continue on the M5 Ultra at home, in this order (Hans, 2026-11-23: the M5 measurements first):

1. `mlxf_m1_m5`: milestone 1's Phases 6 and 7 at base `4706ecb`. These are the M5 verdicts of decisions 14
   and 18, then Phase 5c's alternatives timed as context. It edits no source. Its timings need an idle
   machine, so run nothing heavy beside it.
2. `mlxf_parity_m5`: parity Phases 2 and 3 on top of your commit of run `mlxf_parity`'s Phase 1. It ends
   at the hold after Phase 3.

Both specs are complete; each has its rulings. Copy them into `runs/` and launch.

## A. On the M2 Ultra, before you leave

1. Run `mlxf_parity` finishes Phase 1, then stops by itself at the start of Phase 2 (its ruling R5). Check
   it with `~/src/agent_runs/arun status mlxf_parity`; the phases should read `1 DONE`,
   `2 STOPPED: handover`.
2. Claude applies the Phase 1 diff to `~/src/mlx-fortran`, builds and gates it there through the bridge.
   Then you commit and push it.
3. Commit and push `~/src/agent_runs`, including `handover/`.

## B. On the M5 Ultra

1. **Dependencies.** Follow `~/src/mlx-fortran/doc/how2s/how2set_up_dev.md`, section 6: Command Line Tools,
   Homebrew, then `brew install gcc cmake fftw libtiff mlx-c`. Check that
   `brew list --versions mlx mlx-c` shows **0.32.4 and 0.8.0**. If Homebrew now ships a newer pair, stop and
   tell Claude; the plan's source build is the fallback.
2. **Code.**

   ```bash
   mkdir -p ~/src && cd ~/src
   git clone https://github.com/hael/mlx-fortran.git
   git clone https://github.com/hael/agent_runs.git
   git clone https://github.com/hael/SIMPLE.git   # must contain 0a8b0903e
   git -C SIMPLE cat-file -e 0a8b0903eee151700305399e8e3ff53c2c21caae && echo pin ok
   git clone ~/src/mlx-fortran ~/src/mlx-fortran-4706ecb
   git -C ~/src/mlx-fortran-4706ecb checkout --detach 4706ecb2b8e1a4f77c8e9b67753a66e62b3c3b47
   ```

3. **A first build, in a Terminal** (it needs the GPU):

   ```bash
   cd ~/src/mlx-fortran && ./compile_clean.sh && build/bin/mlxf_test_exec test=unit_core
   ```

   It must report one GPU device and print its architecture.
4. **arun.**

   ```bash
   cd ~/src/agent_runs
   cp arun.conf.example arun.conf     # then set: HOST=local  LOCAL_REPO=~/src/mlx-fortran
   mkdir -p runs && cp -R handover/mlxf_m1_m5 handover/mlxf_parity_m5 runs/
   ```

   Claude Code must be logged in for unattended use; the preflight checks it and says what is missing (see
   `SETUP.md`, step 5, for the login).
5. **Launch run 1 from a Terminal on the M5:** `~/src/agent_runs/arun launch mlxf_m1_m5`. The preflight
   must pass. Optionally run `~/src/agent_runs/arun mirror install` once, so Claude can read the status.
6. **Run 2**, after run 1 ends (Phase 7 holds): `~/src/agent_runs/arun launch mlxf_parity_m5`. If you want
   run 1's documents in run 2's base, commit them first.

## C. Working with Claude at home

- Start the build bridge in a Terminal on the M5 with `nohup bash ~/src/agent_runs/bridge/serve.sh &`.
  Connect `~/src/agent_runs`, `~/src/mlx-fortran` and `~/src/mlx-c` (if cloned) to the Claude app. Claude
  can then check and resume runs and fetch diffs, as on the M2.
- A run that stops waits silently. Ask Claude for its status, or run `arun status <run>` yourself.
