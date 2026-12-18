#!/usr/bin/env bash
# arun engine: what a machine is doing, for `arun hosts` and the busy check of `arun launch`
# and `arun resume`. Fed over ssh like remote.sh:  ssh <host> bash -s < engine/host_probe.sh
# Prints key=value lines: load (1-minute), cpus, free_gb (where ~/agent_runs lives), claude
# (Claude Code version), arun_env (~/.config/arun/env exists), drivers (the runs whose
# engine/driver.sh runs, any engine version, under any run root).
set -u
load="$(uptime | sed 's/.*load average[s]*: *//' | awk '{print $1}' | tr -d ',')"
cpus="$(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo '?')"
d="$HOME/agent_runs"; [ -e "$d" ] || d="$HOME"
free_gb="$(df -Pk "$d/" 2>/dev/null | awk 'NR == 2 {printf "%.0f", $4 / 1048576}')"
c="$(command -v claude 2>/dev/null || echo "$HOME/.local/bin/claude")"
claude="$("$c" --version 2>/dev/null | awk 'NR == 1 {print $1}')"
arun_env=no; [ -f "$HOME/.config/arun/env" ] && arun_env=yes
drivers="$(ps -u "$(id -un)" -o args= 2>/dev/null | sed -n 's#^bash \(.*\)/engine/driver\.sh *$#\1#p' |
    sort -u | while read -r r; do basename "$r"; done | tr '\n' ' ' | sed 's/ *$//')"
echo "load=$load"
echo "cpus=$cpus"
echo "free_gb=${free_gb:-?}"
echo "claude=${claude:-none}"
echo "arun_env=$arun_env"
echo "drivers=$drivers"
