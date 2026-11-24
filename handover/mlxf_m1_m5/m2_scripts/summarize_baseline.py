#!/usr/bin/env python3
"""Summarize Phase 0's SIMPLE polar_matching_bench runs at the pin (run mlxf_m1).

usage: summarize_baseline.py <simple_baseline dir> [--polar-case FILE] [--shiftmap-grid FILE]

block_prod: reads <dir>/block_prod_s<nspace>_n<nstates>_t<nthr>_r<rep>/polar_matching_bench.tsv. Per case,
invocation team argument and team it takes the fastest row (the full team sweeps B at R=32; the other teams
time the best B) and prints them per run, then the spread (max - min) / min of pairs per second between runs.
shiftmap: reads <dir>/shiftmap_t<nthr>_r<rep>/polar_shiftmap_bench.tsv, prints each map's rows per run and the
spread of maps_per_s, and the team-identity lines of run.log.
With --polar-case and --shiftmap-grid it writes the key = value files Phases 4, 5 and 5b read. Standard library.
"""
import csv
import glob
import os
import re
import sys
from collections import defaultdict


def read_tsv(path):
    with open(path) as fh:
        rows = list(csv.DictReader(fh, delimiter='\t'))
    out = []
    for i, r in enumerate(rows):
        r = {k.strip(): v.strip() for k, v in r.items()}
        r['_row'] = i + 2  # line number in the file (header is line 1)
        out.append(r)
    return out


def spread(vals):
    return (max(vals) - min(vals)) / min(vals) if len(vals) > 1 else float('nan')


def block_prod(root):
    pat = re.compile(r'block_prod_s(\d+)_n(\d+)_t(\d+)_r(\d+)$')
    data = defaultdict(dict)  # (nspace, nstates, targ, team) -> rep -> row
    allrows = defaultdict(dict)  # (nspace, nstates, targ) -> rep -> (path, rows)
    for d in sorted(glob.glob(os.path.join(root, 'block_prod_*'))):
        m = pat.match(os.path.basename(d))
        tsv = os.path.join(d, 'polar_matching_bench.tsv')
        if not m or not os.path.exists(tsv) or not os.path.exists(os.path.join(d, 'DONE')):
            continue
        ns, nst, targ, rep = (int(x) for x in m.groups())
        rows = read_tsv(tsv)
        allrows[(ns, nst, targ)][rep] = (tsv, rows)
        best = {}
        for r in rows:
            team = int(r['nthr'])
            if team not in best or float(r['wall_s']) < float(best[team]['wall_s']):
                best[team] = r
        for team, r in best.items():
            r['_tsv'] = os.path.relpath(tsv, root)
            data[(ns, nst, targ, team)][rep] = r
    hdr = ['nspace', 'nstates', 'nrefs', 'nthr_arg', 'team', 'nptcls', 'B', 'rep', 'load1', 'wall_s', 'wall_rep1',
           'wall_rep2', 'wall_rep3', 'pairs_per_s', 'us_pair_thread', 'source']
    print('## block_prod: fastest row per case, invocation and team')
    print('\t'.join(hdr))
    for key in sorted(data, key=lambda k: (k[0], k[1], -k[2], -k[3])):
        for rep in sorted(data[key]):
            r = data[key][rep]
            print('\t'.join(str(x) for x in [key[0], key[1], r['nrefs'], key[2], key[3], r['nptcls'], r['B'], rep,
                                             r['load1'], r['wall_s'], r['wall_rep1'], r['wall_rep2'], r['wall_rep3'],
                                             r['pairs_per_s'], r['us_pair_thread'],
                                             '%s:%d' % (r['_tsv'], r['_row'])]))
    print()
    print('## block_prod: spread of pairs_per_s between runs, and B per run')
    print('nspace\tnstates\tnthr_arg\tteam\tmin_pps\tmax_pps\tspread\tB_per_run')
    for key in sorted(data, key=lambda k: (k[0], k[1], -k[2], -k[3])):
        reps = data[key]
        pps = [float(reps[r]['pairs_per_s']) for r in sorted(reps)]
        print('%d\t%d\t%d\t%d\t%.5e\t%.5e\t%.4f\t%s' % (key + (min(pps), max(pps), spread(pps),
                                                             ','.join(reps[r]['B'] for r in sorted(reps)))))
    print()
    print('## block_prod: every B of the full team (full team sweep)')
    print('nspace\tnstates\tnthr_arg\trep\tB\twall_s\tpairs_per_s')
    for key in sorted(allrows):
        for rep in sorted(allrows[key]):
            for r in allrows[key][rep][1]:
                if int(r['nthr']) == key[2]:
                    print('%d\t%d\t%d\t%d\t%s\t%s\t%s' % (key + (rep, r['B'], r['wall_s'], r['pairs_per_s'])))
    print()
    return data


def polar_case(data, root, path):
    cases = sorted({(k[0], k[1]) for k in data})
    with open(path, 'w') as fh:
        fh.write('# Phase 0 (run mlxf_m1, M2 Ultra): the polar case of SIMPLE polar_matching_bench suite=block_prod at\n')
        fh.write('# the SIMPLE pin 3a595f42f, one block per dense case. Source rows: <tsv under\n')
        fh.write('# scratch/keep/simple_baseline>:<line>. B is the fastest block at the full team (nthr=24) per run.\n')
        fh.write('# Halves: particle i is in the even half iff mod(i,2) == 1 (simple_polar_matching_bench.f90:382-387).\n')
        fh.write('# memo_GB = (2*nrefs + nptcls) * 2*(pftsz+1)*nk*8 B / 1e9 (references: both halves, ft_ref and\n')
        fh.write('# ft_ref2; particles one copy); ref_GB = 2 * nrefs * 2*(pftsz+1)*nk*8 B / 1e9 (lines 1331-1342).\n')
        fh.write('# ref_bins_GB: the block kernel\'s bin-major copy ft_ref_bins (2nk, nrefs, pftsz+1, parity) complex64\n')
        fh.write('# (simple_polarft_calc.f90:145-147); ref_resident_GB = ref_GB + ref_bins_GB (derived, not measured).\n')
        for ns, nst in cases:
            reps = data.get((ns, nst, 24, 24), {})
            if not reps:
                continue
            r = reps[min(reps)]
            pftsz, nrots, kfrom, kto = int(r['pftsz']), int(r['nrots']), int(r['kfrom']), int(r['kto'])
            nk = kto - kfrom + 1
            nrefs, nptcls = int(r['nrefs']), int(r['nptcls'])
            ref_gb = 2.0 * nrefs * 2.0 * (pftsz + 1) * nk * 8.0 / 1e9
            fh.write('\n[case %d_%d]\n' % (ns, nst))
            for k, v in [('nspace', ns), ('nstates', nst), ('nrefs', nrefs), ('nptcls', nptcls),
                         ('nptcls_even', (nptcls + 1) // 2), ('nptcls_odd', nptcls // 2),
                         ('pftsz', pftsz), ('nrots', nrots), ('kfrom', kfrom), ('kto', kto), ('nk', nk),
                         ('memo_GB', r['memo_GB']), ('ref_GB', '%.3f' % ref_gb),
                         ('ref_bytes_per_pair', int(2 * (pftsz + 1) * nk * 8)),
                         ('B_r1', r['B']), ('B_all_runs', ','.join(reps[x]['B'] for x in sorted(reps))),
                         ('ref_bins_GB', '%.3f' % (2.0 * nk * nrefs * (pftsz + 1) * 2.0 * 8.0 / 1e9)),
                         ('ref_resident_GB', '%.3f' % (ref_gb + 2.0 * nk * nrefs * (pftsz + 1) * 2.0 * 8.0 / 1e9)),
                         ('R', r['R']),
                         ('dtype_memo', 'complex64 (c_float_complex): ft_ref, ft_ref2 (pftsz+1, nk, nrefs, 2), '
                                        'ft_ref_bins (2nk, nrefs, pftsz+1, 2); real32 shell weights sigma2_wk (the block kernel reads sigma2_wk, real(sp)); real64 wsq; real32 temperatures; real64 keyed u'),
                         ('pairs_per_s_t24', ','.join(reps[x]['pairs_per_s'] for x in sorted(reps))),
                         ('source', ' '.join('%s:%d' % (reps[x]['_tsv'], reps[x]['_row']) for x in sorted(reps)))]:
                fh.write('%s = %s\n' % (k, v))


def neigh(root, path=None):
    """The neigh suite's rows by path (a_reps, b_members, c_cone kept apart); with path, the shared-representative
    cases (path a_reps) are appended to the polar-case file."""
    pat = re.compile(r'neigh_t(\d+)_r(\d+)$')
    hdr = re.compile(r'POLAR_NEIGH_BENCH case pgrp=(\w+) nspace=(\d+) nstates=(\d+) nsubs=(\d+) nptcls=(\d+) '
                     r'pftsz=(\d+) k=(\d+)\.\.(\d+)')
    data = defaultdict(dict)  # (path, pgrp, nstates, team, rep_in_run) -> run -> row
    checks = defaultdict(dict)
    geom = {}
    for d in sorted(glob.glob(os.path.join(root, 'neigh_*'))):
        m = pat.match(os.path.basename(d))
        if not m or not os.path.exists(os.path.join(d, 'DONE')):
            continue
        run = int(m.group(2))
        tsv = os.path.join(d, 'polar_neigh_bench.tsv')
        for r in read_tsv(tsv):
            r['_tsv'] = os.path.relpath(tsv, root)
            data[(r['path'], r['pgrp'], int(r['nstates']), int(r['nthr']), int(r['rep']))][run] = r
        ctsv = os.path.join(d, 'polar_neigh_check.tsv')
        for r in read_tsv(ctsv):
            r['_tsv'] = os.path.relpath(ctsv, root)
            checks[(r['path'], r['pgrp'], int(r['nstates']))][run] = r
        with open(os.path.join(d, 'run.log')) as fh:
            for line in fh:
                h = hdr.search(line)
                if h:
                    geom[(h.group(1), int(h.group(3)))] = h.groups()
    if not data:
        return
    print('## neigh: rows by path (block and per-pair wall per call set; the full team)')
    print('path\tpgrp\tnstates\tteam\trep\trun\tneeded_pairs\tscored_pairs\twasted_pairs\tper_pair_wall\tblock_wall\t'
          'ratio_wall\tsource')
    for key in sorted(data):
        for run in sorted(data[key]):
            r = data[key][run]
            print('%s\t%s\t%d\t%d\t%d\t%d\t%s\t%s\t%s\t%s\t%s\t%s\t%s:%d' % (key + (run, r['needed_pairs'],
                  r['scored_pairs'], r['wasted_pairs'], r['per_pair_wall'], r['block_wall'], r['ratio_wall'],
                  r['_tsv'], r['_row'])))
    print()
    print('## neigh: spread of block_wall between runs (same path, pgrp, nstates, team, rep)')
    for key in sorted(data):
        v = [float(data[key][r]['block_wall']) for r in sorted(data[key])]
        if len(v) > 1:
            print('%s\t%s\t%d\t%d\t%d\t%.4f' % (key + (spread(v),)))
    print()
    print('## neigh: checks')
    for key in sorted(checks):
        for run in sorted(checks[key]):
            r = checks[key][run]
            print('%s\t%s\t%d\trun%d\tpairs=%s best_rot_diff=%s/%s best_max_rel=%s drawn_rot_diff=%s team4=%s '
                  'within=%s identical=%s' % (key + (run, r['pairs'], r['best_rot_diff'], r['allowed'],
                                                     r['best_max_rel'], r['drawn_rot_diff'],
                                                     r['team4_diff_vs_first'], r['within_tolerance'],
                                                     r['identical'])))
    print()
    if path:
        with open(path, 'a') as fh:
            fh.write('\n# The shared-representative cases: suite=neigh path a_reps (a block of particles against every\n')
            fh.write('# state\'s representatives), bgal stage-8 geometry; nptcls = nthr * BATCHTHRSZ (50). Halves as\n')
            fh.write('# above (simple_polar_matching_bench.f90:1823); the same references in both halves (:1788-1789).\n')
            for (pgrp, nst), g in sorted(geom.items()):
                rows = {k: v for k, v in data.items() if k[0] == 'a_reps' and k[1] == pgrp and k[2] == nst
                        and k[3] == 24}
                if not rows:
                    continue
                k0 = sorted(rows)[0]
                r = rows[k0][min(rows[k0])]
                pftsz, kfrom, kto = int(g[5]), int(g[6]), int(g[7])
                nptcls = int(r['nptcls'])
                fh.write('\n[case neigh_reps_%s_%d]\n' % (pgrp, nst))
                for k, v in [('path', 'a_reps'), ('pgrp', pgrp), ('nspace', g[1]), ('nstates', nst),
                             ('nsubs', g[3]), ('nrefs', int(g[3]) * nst), ('nptcls', nptcls),
                             ('nptcls_even', (nptcls + 1) // 2), ('nptcls_odd', nptcls // 2),
                             ('pftsz', pftsz), ('nrots', 2 * pftsz), ('kfrom', kfrom), ('kto', kto),
                             ('nk', kto - kfrom + 1), ('B_even', r['B_even']), ('B_odd', r['B_odd']),
                             ('needed_pairs', r['needed_pairs']),
                             ('block_wall_s', ','.join(rows[k][x]['block_wall'] for k in sorted(rows)
                                                       for x in sorted(rows[k]))),
                             ('source', ' '.join('%s:%d' % (rows[k][x]['_tsv'], rows[k][x]['_row'])
                                                 for k in sorted(rows) for x in sorted(rows[k])))]:
                    fh.write('%s = %s\n' % (k, v))


def shiftmap(root, grid_path=None):
    pat = re.compile(r'shiftmap_t(\d+)_r(\d+)$')
    data = defaultdict(dict)  # (targ, map, team) -> rep -> row
    ident = []
    for d in sorted(glob.glob(os.path.join(root, 'shiftmap_*'))):
        m = pat.match(os.path.basename(d))
        tsv = os.path.join(d, 'polar_shiftmap_bench.tsv')
        if not m or not os.path.exists(tsv) or not os.path.exists(os.path.join(d, 'DONE')):
            continue
        targ, rep = int(m.group(1)), int(m.group(2))
        for r in read_tsv(tsv):
            r['_tsv'] = os.path.relpath(tsv, root)
            data[(targ, r['map'], int(r['nthr']))][rep] = r
        with open(os.path.join(d, 'run.log')) as fh:
            for line in fh:
                if 'team identity' in line:
                    ident.append('%s: %s' % (os.path.basename(d), line.strip()))
    if not data:
        return
    cols = ['map', 'nthr', 'nptcls', 'ncand', 'load1', 'wall_s', 'wall_rep1', 'wall_rep2', 'wall_rep3',
            'us_map_thread', 'maps_per_s', 'us_construct', 'us_select', 'us_reduce', 'fftw_plans']
    print('## shiftmap rows')
    print('nthr_arg\trep\t' + '\t'.join(cols) + '\tsource')
    for key in sorted(data, key=lambda k: (-k[0], k[1], -k[2])):
        for rep in sorted(data[key]):
            r = data[key][rep]
            print('%d\t%d\t' % (key[0], rep) + '\t'.join(r[c] for c in cols) + '\t%s:%d' % (r['_tsv'], r['_row']))
    print()
    print('## shiftmap: spread of maps_per_s between runs')
    print('nthr_arg\tmap\tteam\tmin\tmax\tspread')
    for key in sorted(data, key=lambda k: (-k[0], k[1], -k[2])):
        v = [float(data[key][r]['maps_per_s']) for r in sorted(data[key])]
        print('%d\t%s\t%d\t%.5e\t%.5e\t%.4f' % (key + (min(v), max(v), spread(v))))
    print()
    print('## shiftmap team identity')
    for line in ident:
        print(line)
    print()
    gcols = ['map', 'pftsz', 'nrots', 'kfrom', 'kscreen', 'nrho', 'nalpha', 'norder', 'rho_max_px', 'prior_w',
             'nrefs', 'nptcls', 'ncand', 'nspace', 'nstates']
    print('## shiftmap grid (full team, every run)')
    print('nthr_arg\trep\t' + '\t'.join(gcols))
    for key in sorted(data, key=lambda k: (-k[0], k[1], -k[2])):
        if key[2] != key[0]:
            continue
        for rep in sorted(data[key]):
            print('%d\t%d\t' % (key[0], rep) + '\t'.join(data[key][rep][c] for c in gcols))
    print()
    if grid_path:
        with open(grid_path, 'w') as fh:
            fh.write('# Phase 0 (run mlxf_m1, M2 Ultra): the shift-map grid of SIMPLE polar_matching_bench\n')
            fh.write('# suite=shiftmap at the SIMPLE pin 3a595f42f, full team nthr=24, one block per map. Source\n')
            fh.write('# rows: <tsv under scratch/keep/simple_baseline>:<line>. Radii (i-1)*rho_max_px/(nrho-1).\n')
            for mapname in ('window', 'screen'):
                reps = data.get((24, mapname, 24), {})
                if not reps:
                    continue
                r = reps[min(reps)]
                fh.write('\n[map %s]\n' % mapname)
                for c in gcols:
                    fh.write('%s = %s\n' % (c, r[c]))
                fh.write('maps_per_s_t24 = %s\n' % ','.join(reps[x]['maps_per_s'] for x in sorted(reps)))
                fh.write('fftw_plans = %s\n' % r['fftw_plans'])
                fh.write('source = %s\n' % ' '.join('%s:%d' % (reps[x]['_tsv'], reps[x]['_row'])
                                                     for x in sorted(reps)))


def main():
    args = sys.argv[1:]
    root = args[0]
    pc = args[args.index('--polar-case') + 1] if '--polar-case' in args else None
    sg = args[args.index('--shiftmap-grid') + 1] if '--shiftmap-grid' in args else None
    data = block_prod(root)
    if pc:
        polar_case(data, root, pc)
    neigh(root, pc)
    shiftmap(root, sg)


if __name__ == '__main__':
    main()
