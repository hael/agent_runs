#!/usr/bin/env python3
"""Summarize SIMPLE polar_matching_bench suite=check (Phase 0 step 5, run mlxf_m1).

usage: summarize_check.py <check dir> [...]

Per case (nspace, nstates): from polar_block_check.tsv, per temperature scale, the largest drawn-rotation
difference against the per-pair route with its allowance, the largest relative loss difference, invalid
mismatches, entries differing from the first one-thread block run (thread and block-size identity) and the
within_tolerance verdicts; from polar_matching_check.tsv, per layout, rows differing from the layout's own
one-thread run, per-pair rows differing from production, and argmin differences and relative differences
against the replica. Gated (SIMPLE's ruling R7 in prob_table_matrix_scoring.md): the argmin (scale 1e25), the
losses (max_rel <= 1e-6), invalid 0 and identity; the draw at the particles' temperatures is reported.
"""
import csv
import sys
from collections import defaultdict


def rows(path):
    with open(path) as fh:
        return [{k.strip(): v.strip() for k, v in r.items()} for r in csv.DictReader(fh, delimiter='\t')]


def main():
    for d in sys.argv[1:]:
        print('# %s' % d)
        blk = defaultdict(list)
        for r in rows(d + '/polar_block_check.tsv'):
            blk[(int(r['nspace']), int(r['nstates']), r['temp_scale'])].append(r)
        print('nspace\tnstates\ttemp_scale\tnrows\tpairs\tmax_rot_diff\tallowed\tmax_rel\tinvalid\tentries_diff_1thr\tverdicts')
        for k in sorted(blk, key=lambda k: (k[0], k[1], float(k[2]))):
            rs = blk[k]
            verd = defaultdict(int)
            for r in rs:
                verd[r['within_tolerance']] += 1
            print('%d\t%d\t%s\t%d\t%s\t%d\t%s\t%.3e\t%d\t%d\t%s' % (
                k[0], k[1], k[2], len(rs), rs[0]['pairs'], max(int(r['rot_diff_vs_per_pair']) for r in rs),
                rs[0]['rot_diff_allowed'], max(float(r['max_rel_diff_vs_per_pair']) for r in rs),
                max(int(r['invalid_mismatch']) for r in rs), max(int(r['entries_diff_vs_first_1thr']) for r in rs),
                ','.join('%s:%d' % kv for kv in sorted(verd.items()))))
        mat = defaultdict(list)
        for r in rows(d + '/polar_matching_check.tsv'):
            mat[(int(r['nspace']), int(r['nstates']), r['layout'])].append(r)
        print()
        print('nspace\tnstates\tlayout\tnrows\tmax_diff_vs_own_1thr\tmax_vec_diff_vs_prod\tmax_argmin_diff_vs_replica\tmax_rel_vs_replica\tmax_abs_vs_prod')
        for k in sorted(mat):
            rs = mat[k]
            own = [int(r['vec_diff_vs_own_1thr']) for r in rs if int(r['vec_diff_vs_own_1thr']) >= 0]
            print('%d\t%d\t%s\t%d\t%s\t%d\t%d\t%.3e\t%.3e' % (
                k[0], k[1], k[2], len(rs), max(own) if own else '-', max(int(r['vec_diff_vs_prod']) for r in rs),
                max(int(r['argmin_diff_vs_replica']) for r in rs), max(float(r['max_rel_diff']) for r in rs),
                max(float(r['max_abs_diff_vs_prod']) for r in rs)))
        print()


if __name__ == '__main__':
    main()
