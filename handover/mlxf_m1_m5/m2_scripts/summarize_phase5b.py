#!/usr/bin/env python3
"""Summarize Phase 5b's bench_polar_table suite=shiftmap rows (run mlxf_m1). Standard library.

usage: summarize_phase5b.py <keep/phase5b/bench> [prefix, default shiftmap2]
Reads <dir>/<prefix>_r<run>/bench_polar_table_shiftmap.tsv of every directory with DONE. Prints per map and tile:
both runs' maps_per_s, spread (max - min) / min, stage microseconds per map, prep, copy-out, MLX peak, and the
context ratio min(GPU runs) / max(SIMPLE runs); then the best tile per map.
"""
import csv, glob, os, sys
from collections import defaultdict

root = sys.argv[1]
prefix = sys.argv[2] if len(sys.argv) > 2 else 'shiftmap2'
pruned = []
data = defaultdict(dict)
for d in sorted(glob.glob(os.path.join(root, prefix + '_r[0-9]'))):
    tsv = os.path.join(d, 'bench_polar_table_shiftmap.tsv')
    if not (os.path.exists(os.path.join(d, 'DONE')) and os.path.exists(tsv)):
        continue
    run = int(d.rsplit('_r', 1)[1])
    with open(tsv) as fh:
        for r in csv.DictReader(fh, delimiter='\t'):
            r = {k.strip(): v.strip() for k, v in r.items()}
            if r.get('status', 'timed') != 'timed':
                pruned.append((r['map'], r['ptile'], r['est_bytes'], r['status']))
                continue
            data[(r['map'], int(r['ptile']))][run] = r
print('map\tptile\trun1_maps_s\trun2_maps_s\tspread\tus_construct\tus_select\tus_reduce\tus_host\tcopyout_s\t'
      'prep_refs_s\tprep_maps_s\tpeak_GB\tnorder\tnorder_used\tdevice\tprecision\tload1\tcpu_maps_s\tratio_min_max')
best = {}
for key in sorted(data):
    runs = data[key]
    rates = [float(runs[k]['maps_per_s']) for k in sorted(runs)]
    sp = (max(rates) - min(rates)) / min(rates) if len(rates) > 1 else float('nan')
    r1 = runs[min(runs)]
    cpu = float(r1['cpu_maps_per_s'])
    mx = lambda c: max(float(runs[k][c]) for k in runs)
    print('%s\t%d\t%s\t%.4f\t%.1f\t%.2f\t%.2f\t%.2f\t%.4f\t%.3f\t%.3f\t%.2f\t%s\t%s\t%s\t%s\t%s\t%.4e\t%.3f' % (
        key[0], key[1], '\t'.join('%.4e' % x for x in rates) + ('' if len(rates) > 1 else '\t'), sp,
        float(r1['us_construct']), float(r1['us_select']), float(r1['us_reduce']), float(r1['us_host']),
        mx('copyout_s'), float(r1['prep_refs_s']), float(r1['prep_maps_s']), mx('mlx_peak_bytes') / 1e9, r1['norder'],
        r1['norder_used'], r1['device'], r1['precision'], ','.join(runs[k]['load1'] for k in sorted(runs)), cpu,
        min(rates) / cpu))
    if key[0] not in best or min(rates) > best[key[0]][1]:
        best[key[0]] = (key[1], min(rates), max(rates), sp, min(rates) / cpu)
print('\nbest tile per map (by the slower run): map, ptile, min and max maps/s, spread, context ratio')
for m in sorted(best):
    print('%s\t%d\t%.4e\t%.4e\t%.4f\t%.3f' % ((m,) + best[m]))
print('\npruned (map, ptile, estimate, status):')
for p in sorted(set(pruned)):
    print('\t'.join(p))
