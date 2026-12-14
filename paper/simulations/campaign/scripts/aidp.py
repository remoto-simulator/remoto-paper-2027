# -*- coding: utf-8 -*-
"""Invariant 10 of the third phase of the test campaign: conduction block, measured the way the
article measures it.

Three measures, all from the dissertation of Oliveira (2021) and from the article by Cardoso de
Oliveira, Watanabe and Kohn (2022), "the article" below:

1. THE BLOCK EXISTS AS DECLARED. Before any torque computation: in S2, the fraction of the soleus
   units that fire at the SOMA but never reach the TERMINAL. The scenario declares 65%. This checks
   the product, not the parameter.
2. MVC (maximum voluntary contraction): the mean torque on the plateau. Claim: S1 ~ S0, S2 < S0.
3. 10% MVC TASK: the CV (coefficient of variation) of the torque, with the preprocessing of the
   dissertation -- 20 Hz low-pass, 4th-order zero-phase Butterworth, standard deviation after
   removing the linear trend.
   Claim: S0 1.67%, S1 about the same (1.57 to 1.70%), S2 about double (3.2 to 3.5%).

TWO WINDOWS, on purpose: the dissertation uses 4 to 8 s, the article uses 4 to 10 s. In invariant 9
the choice of window moved the measured exponent from one confidence interval to another, so here
the two windows are reported side by side.

    python -I aidp.py <runs-folder> <seed>...                 the same seeds in both parts
    python -I aidp.py <folder> 1,2,3 1,2,3,4,5,6,7,8,9,10     MVC on some seeds, 10% task on others

With no run of the 10% task in the folder (saida-dez-*), part 3 is skipped and the report says so:
this is the case of the public scenarios after issue #85 of ReMoto, in which the force task of the
program is the MVC and the 10% task is still an open question.

The comparison between scenarios is reported with the standard error, the ratio with propagated
error, Welch's test, and a count that assumes no distribution: how many (S2, S0) pairs have S2
above.
"""
import math
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ondaF  # noqa: E402
import sinal  # noqa: E402

JANELAS = ((4000.0, 8000.0), (4000.0, 10000.0))
PLATO_CVM = (4000.0, 10000.0)
CENARIOS = ('s0', 's1', 's2')
ALVO_CV = {'s0': (1.67, 1.67), 's1': (1.57, 1.70), 's2': (3.2, 3.5)}


def exige_pronta(saida):
    """An unfinished run is not measured: manifest DONE and the three files on disk."""
    man = os.path.join(saida, 'manifest.json')
    if not os.path.isfile(man) or '"DONE"' not in open(man, encoding='utf-8').read():
        raise SystemExit('the run in %s has not finished: not measuring it' % saida)
    for a in ('torque.csv.gz', 'disparos-SOL.csv.gz', 'disparos-soma-SOL.csv.gz'):
        if not os.path.isfile(os.path.join(saida, 'results', a)):
            raise SystemExit('NOT VERIFIABLE: %s has no %s' % (saida, a))


def motor(saida):
    return json.load(open(os.path.join(saida, 'manifest.json'), encoding='utf-8')).get(
        'engineVersion', '?')


def bloqueio(saida):
    """(units with a spike at the soma, how many of them never reach the terminal, and the lowest
    and highest index among the latter)."""
    res = os.path.join(saida, 'results')
    soma = ondaF.le_disparos(res, 'disparos-soma-SOL.csv.gz')
    term = ondaF.le_disparos(res, 'disparos-SOL.csv.gz')
    ativas = [u for u, xs in soma.items() if xs]
    mudas = [u for u in ativas if not term.get(u)]
    return len(ativas), len(mudas), (min(mudas) if mudas else None), (max(mudas) if mudas else None)


def torque(saida):
    t, v = sinal.le_serie(os.path.join(saida, 'results', 'torque.csv.gz'))
    difs = sorted(t[i + 1] - t[i] for i in range(len(t) - 1))
    fs = 1000.0 / difs[len(difs) // 2]
    return t, sinal.butter4_zerophase(v, 20.0, fs)


def media_plato(saida):
    t, y = torque(saida)
    bl = [yi for ti, yi in zip(t, y) if PLATO_CVM[0] <= ti <= PLATO_CVM[1]]
    return sum(bl) / len(bl)


def pico(saida):
    """The torque of largest absolute value over the whole run, filtered at 20 Hz, with its sign:
    the MVC measure of the 2022 article (section 3.2), which takes the maximum of three runs."""
    _, y = torque(saida)
    return max(y, key=abs)


def taxa_plato(saida):
    """(soleus units that fire at the soma on the plateau, their mean rate in spikes/s). The article
    states that the MVC drives the soleus motoneurons to about 30 spikes/s."""
    soma = ondaF.le_disparos(os.path.join(saida, 'results'), 'disparos-soma-SOL.csv.gz')
    dur = (PLATO_CVM[1] - PLATO_CVM[0]) / 1000.0
    n = [sum(1 for x in xs if PLATO_CVM[0] <= x <= PLATO_CVM[1]) for xs in soma.values()]
    n = [k for k in n if k]
    return len(n), (sum(n) / len(n) / dur if n else 0.0)


def cv(saida, janela):
    """(mean, detrended standard deviation, CV in %) of the torque in the window, in N.m."""
    t, y = torque(saida)
    bl = [yi for ti, yi in zip(t, y) if janela[0] <= ti <= janela[1]]
    m = sum(bl) / len(bl)
    sd = sinal.mean_sd(sinal.detrend(bl))[1]
    return m, sd, abs(sd / m) * 100.0


def estat(x):
    n = len(x)
    m = sum(x) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1)) if n > 1 else 0.0
    return m, sd, sd / math.sqrt(n) if n else 0.0


def welch(a, b):
    ma, sa, _ = estat(a)
    mb, sb, _ = estat(b)
    se2 = sa * sa / len(a) + sb * sb / len(b)
    if se2 <= 0:
        return float('nan'), float('nan')
    gl = se2 ** 2 / ((sa * sa / len(a)) ** 2 / (len(a) - 1) + (sb * sb / len(b)) ** 2 / (len(b) - 1))
    return (mb - ma) / math.sqrt(se2), gl


def ic_razao(a, b, n=20000, semente=1):
    """95% percentile bootstrap CI for mean(b)/mean(a), resampling the seeds of each scenario
    separately. Generator with a fixed seed: the same interval on every execution."""
    import random
    g = random.Random(semente)
    rs = []
    for _ in range(n):
        ra = [g.choice(a) for _ in a]
        rb = [g.choice(b) for _ in b]
        rs.append((sum(rb) / len(rb)) / (sum(ra) / len(ra)))
    rs.sort()
    return rs[int(0.025 * n)], rs[int(0.975 * n) - 1]


def relatorio(pasta, sementes, sementes_dez=None):
    sementes_dez = sementes_dez or sementes
    print('provenance: %s' % ', '.join(sorted(set(
        motor(os.path.join(pasta, 'saida-%s-%s-sem%d' % (p, c, s)))
        for p, ss in (('cvm', sementes), ('dez', sementes_dez)) for c in CENARIOS for s in ss
        if os.path.isdir(os.path.join(pasta, 'saida-%s-%s-sem%d' % (p, c, s)))))))
    print('seeds: MVC %s; 10%% task %s' % (sementes, sementes_dez))
    print()

    print('1. THE BLOCK, COUNTED IN THE UNITS (MVC; not all are recruited, FF units stay silent):')
    for c in CENARIOS:
        for s in sementes:
            sai = os.path.join(pasta, 'saida-cvm-%s-sem%d' % (c, s))
            exige_pronta(sai)
            n, mudas, lo, hi = bloqueio(sai)
            faixa = ' (indices %d to %d)' % (lo, hi) if mudas else ''
            print('   %s seed %d: %4d units fire at the soma, %4d never reach the terminal = %5.1f%%%s'
                  % (c.upper(), s, n, mudas, 100.0 * mudas / n if n else 0, faixa))
    print('   declared in S2: 65% of the motor axons, those with the lowest indices')
    print()

    print('2. MVC, mean torque on the plateau [%.0f, %.0f] ms:' % PLATO_CVM)
    ref = {}
    for c in CENARIOS:
        vals = [media_plato(os.path.join(pasta, 'saida-cvm-%s-sem%d' % (c, s))) for s in sementes]
        ref[c] = sum(vals) / len(vals)
        print('   %s: %9.3f N.m   (%s)' % (c.upper(), ref[c], ', '.join('%.3f' % v for v in vals)))
    for c in ('s1', 's2'):
        print('   %s / S0 = %.3f' % (c.upper(), ref[c] / ref['s0']))
    print('   claim: S1 ~ S0, S2 < S0')
    print('   the torque maximum (filtered at 20 Hz), the MVC measure of Cardoso de Oliveira et al.:')
    print('   largest absolute value in each run, then the largest of seeds 1 to 3 (their three runs)')
    picos = {}
    for c in CENARIOS:
        vals = [pico(os.path.join(pasta, 'saida-cvm-%s-sem%d' % (c, s))) for s in sementes]
        tres = [v for s, v in zip(sementes, vals) if s <= 3] or vals
        picos[c] = max(tres, key=abs)
        print('   %s: %9.3f N.m   (%s)' % (c.upper(), picos[c], ', '.join('%.3f' % v for v in vals)))
    for c in ('s1', 's2'):
        print('   %s / S0 = %.3f' % (c.upper(), picos[c] / picos['s0']))
    print('   Cardoso de Oliveira et al.: S0 118,83, S1 118,56, S2 57,76 N.m; '
          'S1/S0 = 0,998, S2/S0 = 0,486')
    print('   rate of the soleus motoneurons that fire on the plateau '
          '(Cardoso de Oliveira et al.: about 30/s):')
    for c in CENARIOS:
        tx = [taxa_plato(os.path.join(pasta, 'saida-cvm-%s-sem%d' % (c, s))) for s in sementes]
        print('   %s: %s' % (c.upper(), ', '.join('%d at %.1f/s' % x for x in tx)))
    print()

    if not any(os.path.isdir(os.path.join(pasta, 'saida-dez-%s-sem%d' % (c, s)))
               for c in CENARIOS for s in sementes_dez):
        print('3. 10% MVC TASK: no saida-dez-* run for the requested seeds. Skipped.')
        return
    print('3. 10%% MVC TASK (reference MVC: that of S0, %.3f N.m):' % ref['s0'])
    for jan in JANELAS:
        print('   window [%.0f, %.0f] ms%s' % (jan[0], jan[1],
              " (the dissertation's)" if jan[1] == 8000 else " (the article's)"))
        cvs = {}
        todos = {}
        for c in CENARIOS:
            linhas = []
            for s in sementes_dez:
                sai = os.path.join(pasta, 'saida-dez-%s-sem%d' % (c, s))
                exige_pronta(sai)
                m, sd, v = cv(sai, jan)
                linhas.append((m / ref['s0'] * 100.0, v))
            ms = [a for a, _ in linhas]
            vs = [b for _, b in linhas]
            cvs[c] = sum(vs) / len(vs)
            todos[c] = vs
            m, sd, ep = estat(vs)
            print('      %s: torque %5.2f %%MVC | CV %5.3f%% +- %.3f (SE), SD %.3f | target %s'
                  % (c.upper(), sum(ms) / len(ms), m, ep, sd,
                     '%.2f' % ALVO_CV[c][0] if ALVO_CV[c][0] == ALVO_CV[c][1]
                     else '%.2f to %.2f' % ALVO_CV[c]))
            print('          per seed: %s' % ', '.join('%.2f' % x for x in vs))
        m0, _, e0 = estat(todos['s0'])
        for c, alvo in (('s1', '~1'), ('s2', '~2')):
            m, _, e = estat(todos[c])
            r = m / m0
            er = r * math.sqrt((e / m) ** 2 + (e0 / m0) ** 2)
            t, gl = welch(todos['s0'], todos[c])
            pares = sum(1 for x in todos[c] for y in todos['s0'] if x > y)
            lo, hi = ic_razao(todos['s0'], todos[c])
            print('      %s/S0 = %.2f +- %.2f  bootstrap 95%% CI [%.2f, %.2f]  (claim %s)   '
                  'Welch t = %.2f, df %.1f   pairs %s>S0: %d of %d'
                  % (c.upper(), r, er, lo, hi, alvo, t, gl, c.upper(), pares,
                     len(todos[c]) * len(todos['s0'])))


if __name__ == '__main__':
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    if len(sys.argv) == 4 and ',' in sys.argv[2] + sys.argv[3]:
        relatorio(sys.argv[1], [int(x) for x in sys.argv[2].split(',')],
                  [int(x) for x in sys.argv[3].split(',')])
    else:
        relatorio(sys.argv[1], [int(x) for x in sys.argv[2:]])
