#!/usr/bin/env python3
"""Summarize Phase 5's bench_polar_table timing rows (run mlxf_m1).

usage: summarize_phase5.py <keep/phase5/bench> [--polar-case keep/polar_case.txt]

Reads <dir>/<name>_r<run>/bench_polar_table.tsv of every directory with DONE. Prints, per case and formulation:
every timed configuration per run, the fastest configuration per run, the spread (max - min) / min of pairs per
second between runs at each configuration, and the context ratio against Phase 0's block_prod (the full team's
pairs_per_s of polar_case.txt, both runs). Pruned configurations are listed with their reason. Standard library.
"""
import csv
import glob
import os
import re
import sys
from collections import defaultdict


def rows(path):
    with open(path) as fh:
        return [{k.strip(): v.strip() for k, v in r.items()} for r in csv.DictReader(fh, delimiter='\t')]


def cpu_rates(path):
    rates, cur = {}, None
    if not path or not os.path.exists(path):
        return rates
    with open(path) as fh:
        for line in fh:
            m = re.match(r'\[case (\S+)\]', line.strip())
            if m:
                cur = m.group(1)
            elif cur and line.startswith('pairs_per_s_t24'):
                rates[cur] = [float(x) for x in line.split('=')[1].split(',')]
            elif cur and line.startswith('block_wall_s'):
                rates.setdefault(cur + '_wall', [float(x) for x in line.split('=')[1].split(',')])
            elif cur and line.startswith('needed_pairs'):
                rates[cur + '_pairs'] = float(line.split('=')[1])
    return rates


def main():
    root = sys.argv[1]
    pc = sys.argv[sys.argv.index('--polar-case') + 1] if '--polar-case' in sys.argv else None
    cpu = cpu_rates(pc)
    for k in list(cpu):
        if k.endswith('_wall') and k[:-5] + '_pairs' in cpu:
            base = k[:-5]
            cpu[base] = [cpu[base + '_pairs'] / w for w in cpu[k]]
    data = defaultdict(dict)  # (prefix, case, form, B, R) -> run -> row
    pruned = set()
    for d in sorted(glob.glob(os.path.join(root, '*_r[0-9]'))):
        if not os.path.exists(os.path.join(d, 'DONE')) or not os.path.exists(os.path.join(d, 'bench_polar_table.tsv')):
            continue
        name = os.path.basename(d)
        prefix, run = name.split('_')[0], int(name.rsplit('_r', 1)[1])
        for r in rows(os.path.join(d, 'bench_polar_table.tsv')):
            key = (prefix, r['case'], r['formulation'], int(r['B']), int(r['R']))
            if r['status'] != 'timed':
                pruned.add((r['case'], int(r['B']), int(r['R']), r['status']))
                continue
            r['_src'] = os.path.relpath(os.path.join(d, 'bench_polar_table.tsv'), root)
            data[key][run] = r
    print('prefix\tcase\tformulation\tB\tR\trun1_pps\trun2_pps\tspread\tmin_wall_s\tmlx_peak_GB\test_GB\tcpu_ratio')
    best = {}
    for key in sorted(data):
        runs = data[key]
        pps = [float(runs[r]['pairs_per_s']) for r in sorted(runs)]
        sp = (max(pps) - min(pps)) / min(pps) if len(pps) > 1 else float('nan')
        peak = max(float(runs[r]['mlx_peak_bytes']) for r in runs) / 1e9
        est = float(runs[min(runs)]['est_bytes']) / 1e9
        c = cpu.get(key[1])
        ratio = min(pps) / max(c) if c else float('nan')
        cols = ['%.4e' % p for p in pps] + ([''] if len(pps) == 1 else [])
        print('%s\t%s\t%s\t%d\t%d\t%s\t%s\t%.4f\t%.4f\t%.2f\t%.2f\t%.3f' % (key + tuple(cols[:2]) + (sp, min(
            float(runs[r]['wall_s']) for r in runs), peak, est, ratio)))
        bk = key[:3]
        if bk not in best or max(pps) > best[bk][1]:
            best[bk] = (key, max(pps), sp)
    print()
    print('fastest configuration per (prefix, case, formulation): key, best pairs/s, spread at it, context ratio')
    for bk in sorted(best):
        key, p, sp = best[bk]
        c = cpu.get(key[1])
        print('%s\t%s\t%s\tB=%d R=%d\t%.4e\t%.4f\t%s' % (key[0], key[1], key[2], key[3], key[4], p, sp,
                                                       '%.3f' % (p / max(c)) if c else '-'))
    print()
    print('pruned configurations')
    for p in sorted(pruned):
        print('%s\tB=%d\tR=%d\t%s' % p)
    print()
    print('Phase 0 CPU pairs/s (block_prod full team, or neigh a_reps block_wall): %s' % {k: v for k, v in cpu.items()
                                                                                          if not k.endswith(
                                                                                              ('_wall', '_pairs'))})


if __name__ == '__main__':
    main()
