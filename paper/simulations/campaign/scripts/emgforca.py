# -*- coding: utf-8 -*-
"""EMG-force relation of the soleus, item 8 of the third phase of the test campaign.

Criterion of the test campaign (with no published number at hand): the RMS of the EMG must GROW
MONOTONICALLY with the force of the muscle as the descending drive rises. The shape of the curve
(linear, convex) is recorded, not judged: the reference that the criterion cites, Fuglevand et al.
(1992), is not among the sources of the campaign.

The protocol: aidp-force-task-s0 with the protocol of the dissertation of Oliveira (2021) -- Ia->MN
at 100 nS, fusimotor drive at 25 Hz --, with the descending drive as a ramp: 40 Hz from 0 to 2 s
(rest, as in the dissertation) and then from 40 to 250 Hz up to 12 s (250 Hz is the 4 ms ISI of the
MVC). Poisson process (order 1), the one of the MVC. A single run gives the whole curve, measured
in 250 ms windows.

    python -I emgforca.py monta <folder> <seed>...
    (run cenario-rampa-s<N>.json with the jar, output in <folder>/saida-rampa-s<N>)
    python -I emgforca.py mede <folder> <seed>...

`monta` reads aidp-force-task-s0 from a checkout of the public ReMoto repository, given by the
environment variable REMOTO_RAIZ (the same as in monta10.py).
"""
import csv
import gzip
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monta10  # noqa: E402

JANELA_MS = 250.0
INICIO_MS, FIM_MS = 2000.0, 12000.0
TAXA_REPOUSO, TAXA_CVM = 40.0, 250.0


def monta(pasta, sementes):
    os.makedirs(pasta, exist_ok=True)
    base = monta10.le_publico(monta10.BASE % 's0')
    for s in sementes:
        d = json.loads(json.dumps(base))
        st = d['legacy']['settings']
        st['tractSeries'] = {'DT:CM_ext': [[0.0, TAXA_REPOUSO], [INICIO_MS, TAXA_REPOUSO],
                                           [FIM_MS, TAXA_CVM]]}
        st['tractStd'] = {'DT:CM_ext': 1}
        n_ia = 0
        for r in d['legacy']['tables']['CONDUCTANCE_TYPE']['rows']:
            if str(r[0]).startswith('AF Ia-MN'):
                r[4] = monta10.GMAX_IA_MN
                n_ia += 1
        assert n_ia > 0
        d['seed'] = s
        d['durationMs'] = FIM_MS
        d['name'] = 'EMG-forca: rampa do comando de %g a %g Hz, Ia->MN %d nS' % (
            TAXA_REPOUSO, TAXA_CVM, monta10.GMAX_IA_MN)
        d['description'] = ('Derivado de aidp-force-task-s0 (S0): comando descendente em rampa de '
                            '2 a 12 s, Poisson, Ia->MN 0,1 uS como na dissertacao de Oliveira (2021).')
        # proof by difference: only what is declared may change
        a, b = monta10.achata(base), monta10.achata(d)
        dif = [k for k in set(a) | set(b) if a.get(k) != b.get(k)]
        permitido = ('/name', '/description', '/seed', '/durationMs', '/legacy/settings/tractSeries',
                     '/legacy/settings/tractStd', '/legacy/tables/CONDUCTANCE_TYPE/rows')
        estranho = [k for k in dif if not k.startswith(permitido)]
        estranho += [k for k in dif if k.startswith('/legacy/tables/CONDUCTANCE_TYPE/rows')
                     and not (str(base['legacy']['tables']['CONDUCTANCE_TYPE']['rows'][
                         int(k.split('rows[')[1].split(']')[0])][0]).startswith('AF Ia-MN')
                         and k.endswith('[4]'))]
        if estranho:
            raise SystemExit('changed more than declared: %s' % estranho)
        json.dump(d, open(os.path.join(pasta, 'cenario-rampa-s%d.json' % s), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print('cenario-rampa-s%d.json: %d fields changed, nothing beyond what is declared'
              % (s, len(dif)))


def serie(res, nome, coluna=1):
    t, v = [], []
    with gzip.open(os.path.join(res, nome), 'rt') as f:
        rd = csv.reader(f)
        next(rd)
        for r in rd:
            t.append(float(r[0]))
            v.append(float(r[coluna]))
    return t, v


def janelas(t, v, fn):
    """fn applied to each window of JANELA_MS between INICIO_MS and FIM_MS."""
    fora = []
    i = 0
    n = int((FIM_MS - INICIO_MS) / JANELA_MS)
    for k in range(n):
        a = INICIO_MS + k * JANELA_MS
        b = a + JANELA_MS
        while i < len(t) and t[i] < a:
            i += 1
        j = i
        while j < len(t) and t[j] < b:
            j += 1
        fora.append(fn(v[i:j]) if j > i else float('nan'))
        i = j
    return fora


def rms_sem_media(x):
    m = sum(x) / len(x)
    return math.sqrt(sum((y - m) ** 2 for y in x) / len(x))


def media(x):
    return sum(x) / len(x)


def spearman(a, b):
    def postos(x):
        o = sorted(range(len(x)), key=lambda i: x[i])
        p = [0.0] * len(x)
        for r, i in enumerate(o):
            p[i] = r
        return p
    pa, pb = postos(a), postos(b)
    ma, mb = media(pa), media(pb)
    return (sum((x - ma) * (y - mb) for x, y in zip(pa, pb))
            / math.sqrt(sum((x - ma) ** 2 for x in pa) * sum((y - mb) ** 2 for y in pb)))


def inclinacao_loglog(x, y):
    pts = [(math.log(a), math.log(b)) for a, b in zip(x, y) if a > 0 and b > 0]
    mx = media([p[0] for p in pts])
    my = media([p[1] for p in pts])
    sxx = sum((p[0] - mx) ** 2 for p in pts)
    sxy = sum((p[0] - mx) * (p[1] - my) for p in pts)
    syy = sum((p[1] - my) ** 2 for p in pts)
    k = sxy / sxx
    return k, sxy * sxy / (sxx * syy)


def mede(pasta, sementes):
    for s in sementes:
        res = os.path.join(pasta, 'saida-rampa-s%d' % s, 'results')
        man = os.path.join(pasta, 'saida-rampa-s%d' % s, 'manifest.json')
        if '"DONE"' not in open(man, encoding='utf-8').read():
            raise SystemExit('the run of seed %d has not finished' % s)
        motor = json.load(open(man, encoding='utf-8'))['engineVersion']
        tf, f = serie(res, 'forca-SOL.csv.gz')
        f_j = janelas(tf, f, media)
        fmax = max(f_j)
        saidas = {}
        for nome in ('emg-bruto-SOL', 'emg-SOL', 'emg-bruto-sem-atenuacao-SOL'):
            te, e = serie(res, nome + '.csv.gz')
            saidas[nome] = janelas(te, e, rms_sem_media)
        # active units per window, from the spikes at the terminal
        td, ud = serie(res, 'disparos-SOL.csv.gz')
        ativas = []
        for k in range(len(f_j)):
            a = INICIO_MS + k * JANELA_MS
            ativas.append(len({u for t, u in zip(td, ud) if a <= t < a + JANELA_MS}))

        print('seed %d (%s): soleus force from %.1f to %.1f N in %d windows of %.0f ms'
              % (s, motor, min(f_j), fmax, len(f_j), JANELA_MS))
        print('   %%Fmax | units | RMS emg-bruto  emg  emg-sem-atenuacao (mV)')
        for k in range(0, len(f_j), 4):
            print('   %5.1f | %4d | %8.4f  %8.4f  %8.4f' % (
                100 * f_j[k] / fmax, ativas[k], saidas['emg-bruto-SOL'][k], saidas['emg-SOL'][k],
                saidas['emg-bruto-sem-atenuacao-SOL'][k]))
        for nome, r in saidas.items():
            rho = spearman(f_j, r)
            # monotonicity by bands of 10% of the maximum force: does the mean of each band rise?
            faixas = []
            for lo in range(0, 100, 10):
                xs = [rr for ff, rr in zip(f_j, r) if lo <= 100 * ff / fmax < lo + 10]
                if xs:
                    faixas.append((lo, media(xs)))
            quedas = [(faixas[i][0], faixas[i + 1][0]) for i in range(len(faixas) - 1)
                      if faixas[i + 1][1] < faixas[i][1]]
            sel = [(ff, rr) for ff, rr in zip(f_j, r) if 0.1 * fmax <= ff <= 0.9 * fmax]
            k, r2 = inclinacao_loglog([a for a, _ in sel], [b for _, b in sel])
            print('   %-28s Spearman %.3f | 10%% bands: %d, drops %s | RMS ~ F^%.2f (r2 %.3f, 10-90%%)'
                  % (nome, rho, len(faixas), quedas or 'none', k, r2))


if __name__ == '__main__':
    if len(sys.argv) >= 4 and sys.argv[1] in ('monta', 'mede'):
        sem = [int(x) for x in sys.argv[3:]]
        (monta if sys.argv[1] == 'monta' else mede)(sys.argv[2], sem)
    else:
        raise SystemExit(__doc__)
