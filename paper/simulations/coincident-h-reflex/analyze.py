# Coincident synaptic events: the effect of the correction on the recruitment curve of the H reflex.
#
# Reads the sweeps of this folder (sweeps/step-<step>/<before|after>/s<seed>/sweep.csv) and
# compares, seed by seed, the program of the commit before the correction ("before") with that of
# the correction ("after"). Standard library only.
#
# Use, from this folder:  python -I analyze.py sweeps [step ...]
# With two steps given (for example 0.05 0.025) it also prints, for each program, the paired
# difference between the two steps.
import csv
import math
import os
import statistics as st
import sys

# The output is meant for a file (> result.md): UTF-8 and LF line endings on any system.
sys.stdout.reconfigure(encoding='utf-8', newline='\n')

# 97.5% quantile of Student's t distribution, by degrees of freedom.
T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262,
        10: 2.228, 11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 19: 2.093}


def read(path):
    """One sweep: intensity (mA) -> (M peak to peak, H peak to peak, MNs in the M wave, MNs in the H)."""
    out = {}
    with open(path, encoding='utf-8') as f:
        rows = list(csv.reader(f))
    # the column names are those the program wrote, in Portuguese
    assert rows[0][1:] == ['M_p2p[mV]', 'H_p2p[mV]', 'M_motoneuronios', 'H_motoneuronios'], rows[0]
    for r in rows[1:]:
        out[float(r[0])] = (float(r[1]), float(r[2]), int(r[3]), int(r[4]))
    return out


def measures(c):
    """The measures of one curve."""
    ints = sorted(c)
    h = [c[i][1] for i in ints]
    m = [c[i][0] for i in ints]
    hmax = max(h)
    k = h.index(hmax)
    mmax = max(m)
    area = sum((h[j] + h[j + 1]) / 2 * (ints[j + 1] - ints[j]) for j in range(len(ints) - 1))
    # Threshold of the reflex: the lowest intensity at which the H reflex reaches 0.5 mV.
    thr = next((i for i in ints if c[i][1] >= 0.5), float('nan'))
    # Intensity at which the ascending branch crosses half the Hmax of the curve itself (interpolated).
    half = float('nan')
    for j in range(k):
        if h[j] < hmax / 2 <= h[j + 1]:
            half = ints[j] + (hmax / 2 - h[j]) / (h[j + 1] - h[j]) * (ints[j + 1] - ints[j])
            break
    return {'Hmax [mV]': hmax, 'intensity of the Hmax [mA]': ints[k], 'largest M in the range [mV]': mmax,
            'Hmax / largest M': hmax / mmax, 'MNs at the Hmax': max(c[i][3] for i in ints),
            'area under the H curve [mV.mA]': area, 'threshold of the H (0.5 mV) [mA]': thr,
            'half height of the ascending branch [mA]': half}


def summary(d):
    """Mean, standard deviation and 95% interval (Student's t) of a list of paired differences."""
    n = len(d)
    m = st.mean(d)
    s = st.stdev(d) if n > 1 else float('nan')
    e = T975[n - 1] * s / math.sqrt(n) if n > 1 else float('nan')
    return m, s, m - e, m + e


def fmt(x, places=3):
    return ('%.' + str(places) + 'f') % x


def main():
    base = sys.argv[1]
    steps = sys.argv[2:] or sorted(p[5:] for p in os.listdir(base) if p.startswith('step-'))
    for step in steps:
        root = os.path.join(base, 'step-' + step)
        seeds = sorted((int(s[1:]) for s in os.listdir(os.path.join(root, 'before'))
                        if os.path.exists(os.path.join(root, 'before', s, 'sweep.csv'))
                        and os.path.exists(os.path.join(root, 'after', s, 'sweep.csv'))))
        B = {s: read(os.path.join(root, 'before', 's%d' % s, 'sweep.csv')) for s in seeds}
        A = {s: read(os.path.join(root, 'after', 's%d' % s, 'sweep.csv')) for s in seeds}
        ints = sorted(B[seeds[0]])
        for s in seeds:
            assert sorted(B[s]) == ints and sorted(A[s]) == ints, s
        n = len(seeds)
        print('\n## Step of %s ms: %d seeds (%s), %d intensities from %g to %g mA\n'
              % (step, n, ', '.join(map(str, seeds)), len(ints), ints[0], ints[-1]))

        print('### The curve: mean over the seeds at each intensity, and the paired difference (after - before)\n')
        print('| I [mA] | H before [mV] | H after [mV] | difference of the H [mV] (95% CI) | MNs in the H before | MNs in the H after '
              '| difference of MNs (95% CI) | M before [mV] | M after [mV] | largest \\|difference of the M\\| [mV] | MNs in the M (before = after?) |')
        print('|---|---|---|---|---|---|---|---|---|---|---|')
        for i in ints:
            hb = [B[s][i][1] for s in seeds]
            ha = [A[s][i][1] for s in seeds]
            nb = [B[s][i][3] for s in seeds]
            na = [A[s][i][3] for s in seeds]
            mb = [B[s][i][0] for s in seeds]
            ma = [A[s][i][0] for s in seeds]
            m, _, lo, hi = summary([y - x for x, y in zip(hb, ha)])
            mn, _, lon, hin = summary([y - x for x, y in zip(nb, na)])
            same = all(B[s][i][2] == A[s][i][2] for s in seeds)
            print('| %g | %s | %s | %+.3f (%+.3f to %+.3f) | %.1f | %.1f | %+.1f (%+.1f to %+.1f) | %s | %s | %.4f | %s |'
                  % (i, fmt(st.mean(hb)), fmt(st.mean(ha)), m, lo, hi, st.mean(nb), st.mean(na), mn, lon, hin,
                     fmt(st.mean(mb)), fmt(st.mean(ma)), max(abs(y - x) for x, y in zip(mb, ma)),
                     'yes' if same else 'no: %.1f and %.1f' % (st.mean(B[s][i][2] for s in seeds), st.mean(A[s][i][2] for s in seeds))))

        print('\n### The measures of each curve: mean over the seeds, and the paired difference\n')
        MB = {s: measures(B[s]) for s in seeds}
        MA = {s: measures(A[s]) for s in seeds}
        print('| Measure | before: mean (standard deviation) | after: mean (standard deviation) | difference: mean (95% CI) | mean relative difference (95% CI) | seeds in which it rose |')
        print('|---|---|---|---|---|---|')
        for k in MB[seeds[0]]:
            b = [MB[s][k] for s in seeds]
            a = [MA[s][k] for s in seeds]
            if any(math.isnan(x) for x in b + a):
                print('| %s | no value in some seed | | | | |' % k)
                continue
            dif = [y - x for x, y in zip(b, a)]
            m, _, lo, hi = summary(dif)
            if all(x != 0 for x in b):
                rm, _, rlo, rhi = summary([100 * (y - x) / x for x, y in zip(b, a)])
                rel = '%+.1f%% (%+.1f%% to %+.1f%%)' % (rm, rlo, rhi)
            else:
                rel = ''
            print('| %s | %s (%s) | %s (%s) | %+.3f (%+.3f to %+.3f) | %s | %d of %d |'
                  % (k, fmt(st.mean(b)), fmt(st.stdev(b)), fmt(st.mean(a)), fmt(st.stdev(a)), m, lo, hi, rel,
                     sum(1 for x in dif if x > 0), n))

        print('\n### Seed by seed\n')
        print('| Seed | Hmax before [mV] | Hmax after [mV] | at [mA] before | at [mA] after | MNs at the Hmax before | after | Hmax/M before | after |')
        print('|---|---|---|---|---|---|---|---|---|')
        for s in seeds:
            b, a = MB[s], MA[s]
            print('| %d | %s | %s | %g | %g | %d | %d | %s | %s |'
                  % (s, fmt(b['Hmax [mV]']), fmt(a['Hmax [mV]']), b['intensity of the Hmax [mA]'],
                     a['intensity of the Hmax [mA]'], b['MNs at the Hmax'], a['MNs at the Hmax'],
                     fmt(b['Hmax / largest M']), fmt(a['Hmax / largest M'])))


def step_against_step(base, coarse, fine):
    """The dependence on the step with each program: the paired difference (fine step - coarse step)."""
    print('\n## The step with each program: %s ms minus %s ms, seed by seed\n' % (fine, coarse))
    print('| I [mA] | before: difference of MNs in the H (95% CI) | before: difference of the H [mV] (95% CI) '
          '| after: difference of MNs in the H (95% CI) | after: difference of the H [mV] (95% CI) |')
    print('|---|---|---|---|---|')
    seeds = sorted(int(s[1:]) for s in os.listdir(os.path.join(base, 'step-' + coarse, 'before')))
    C = {(p, v, s): read(os.path.join(base, 'step-' + p, v, 's%d' % s, 'sweep.csv'))
         for p in (coarse, fine) for v in ('before', 'after') for s in seeds}
    ints = sorted(C[(coarse, 'before', seeds[0])])
    for i in ints:
        cell = []
        for v in ('before', 'after'):
            mn = summary([C[(fine, v, s)][i][3] - C[(coarse, v, s)][i][3] for s in seeds])
            h = summary([C[(fine, v, s)][i][1] - C[(coarse, v, s)][i][1] for s in seeds])
            cell.append('%+.1f (%+.1f to %+.1f) | %+.3f (%+.3f to %+.3f)' % (mn[0], mn[2], mn[3], h[0], h[2], h[3]))
        print('| %g | %s | %s |' % (i, cell[0], cell[1]))
    for v in ('before', 'after'):
        tot = summary([sum(C[(fine, v, s)][i][3] - C[(coarse, v, s)][i][3] for i in ints if 11.5 <= i <= 14) / 6 for s in seeds])
        hm = summary([max(C[(fine, v, s)][i][1] for i in ints) - max(C[(coarse, v, s)][i][1] for i in ints) for s in seeds])
        print('\n%s: from 11.5 to 14 mA, a mean of %+.2f motoneurons per intensity (95%% CI %+.2f to %+.2f); Hmax %+.3f mV (95%% CI %+.3f to %+.3f).'
              % (v, tot[0], tot[2], tot[3], hm[0], hm[2], hm[3]))


if __name__ == '__main__':
    main()
    ps = sys.argv[2:]
    if len(ps) == 2:
        step_against_step(sys.argv[1], ps[0], ps[1])
