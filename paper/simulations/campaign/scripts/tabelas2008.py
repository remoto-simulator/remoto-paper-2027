# -*- coding: utf-8 -*-
"""The soleus motoneurons against Tables 2 and 5 of Cisi and Kohn (2008).

Table 2 of the article gives the geometry, the specific resistances and the RHEOBASE of each type;
Table 5, the properties that the model exhibits: input resistance, time constant, AHP and the f x I
slope. The soma threshold, in the article and in the thesis of Cisi (2007, eq. 8-9), is the product
of the rheobase and the input resistance. The ReMoto database stores the threshold directly, in mV.

Four runs, all from public scenarios:

  c17       scenario 17 for 20 ms, only for tabela-motoneuronios-SOL (threshold, Rn, rheobase)
  rampa     (ramp) demo-2 with the soleus in place of the MG: ramp from 0 to 45 nA in 4.5 s at
            the soma of the 900 units, with no network -- the current at the first spike is the
            MEASURED rheobase; and the f x I
  degrau    (step) 1 nA from 100 to 1100 ms: measured Rn and the slow time constant (that of
            Zengel)
  pulsos    (pulses) 400 nA for 0.5 ms every 500 ms: the AHP from rest

    python -I tabelas2008.py monta <folder> <public-scenarios-dir>
    (run each cenario-*.json of the folder with the jar, output in <folder>/saida-<name>)
    python -I tabelas2008.py mede <folder>
"""
import csv
import gzip
import json
import math
import os
import sys
from collections import defaultdict

TABELA2_REOBASE = {'S': (3.5, 6.5), 'FR': (6.5, 17.5), 'FF': (17.5, 25.1)}
TABELA5 = {'Rn': (1.6, 0.9, 0.6), 'tau': (10.4, 8.0, 5.9), 'AHP_amp': (4.9, 4.3, 3.0),
           'AHP_dur': (160, 87, 67), 'fI_1': (2.7, 2.5, 3.6)}
TIPOS = ('S', 'FR', 'FF')
RAMPA_NA, RAMPA_MS = 45.0, 4500.0


def monta(pasta, publicos):
    os.makedirs(pasta, exist_ok=True)
    c17 = json.load(open(os.path.join(publicos, 'remoto-17-default-soleus-contraction.json'),
                         encoding='utf-8'))
    c17['durationMs'] = 20.0
    json.dump(c17, open(os.path.join(pasta, 'cenario-c17.json'), 'w', encoding='utf-8'),
              ensure_ascii=False)

    base = json.load(open(os.path.join(publicos, 'demo-2-ramp-mg.json'), encoding='utf-8'))
    sol17 = {r[0]: r[5:30] for r in c17['legacy']['tables']['NEURON_TYPE']['rows']
             if r[2] == 'SOL' and r[4] == 'MN'}

    def variante(nome, forma, amp, freq, largura, tini, dur):
        d = json.loads(json.dumps(base))
        t = d['legacy']['tables']
        for r in t['NEURON_TYPE']['rows']:
            if r[4] == 'MN' and r[2] in ('MG', 'SOL'):
                r[31] = 1 if r[2] == 'SOL' else 0
                if r[2] == 'SOL':
                    assert r[5:30] == sol17[r[0]], 'the soleus of demo-2 differs from scenario 17'
        for r in t['INJECTED_CURRENT']['rows']:
            if r[1] == 'MG':
                r[5], r[11] = None, 0
            if r[1] == 'SOL':
                r[5], r[6], r[7], r[8], r[9], r[10], r[11] = forma, tini, dur, amp, freq, largura, 1
        d['durationMs'] = dur
        t['CONFIGURATION']['rows'][0][5] = dur
        d['name'] = 'tabelas 2008: %s no soma do soleo, sem rede (derivado do demo-2)' % nome
        json.dump(d, open(os.path.join(pasta, 'cenario-%s.json' % nome), 'w', encoding='utf-8'),
                  ensure_ascii=False)

    variante('rampa', 'ramp', RAMPA_NA, 0, RAMPA_MS, 0.0, 5000.0)
    variante('degrau', 'square', 1.0, 0.5, 1000.0, 100.0, 1200.0)
    variante('pulsos', 'square', 400.0, 2.0, 0.5, 0.0, 1200.0)
    print('four scenarios in %s' % pasta)


def tabela(saida):
    return {int(r['unidade']): r for r in csv.DictReader(
        gzip.open(os.path.join(saida, 'results', 'tabela-motoneuronios-SOL.csv.gz'), 'rt'))}


def disparos(saida):
    sp = defaultdict(list)
    rd = csv.reader(gzip.open(os.path.join(saida, 'results', 'disparos-soma-SOL.csv.gz'), 'rt'))
    next(rd)
    for r in rd:
        sp[int(float(r[1]))].append(float(r[0]))
    return sp


def sinal(saida, arq):
    t, v = [], []
    for r in csv.DictReader(gzip.open(os.path.join(saida, 'results', arq), 'rt')):
        t.append(float(r['t_ms']))
        v.append(float(r['Vs[mV]']))
    return t, v


def inclinacao(pts):
    if len(pts) < 3:
        return None
    mx = sum(a for a, _ in pts) / len(pts)
    my = sum(b for _, b in pts) / len(pts)
    sxx = sum((a - mx) ** 2 for a, _ in pts)
    return sum((a - mx) * (b - my) for a, b in pts) / sxx if sxx else None


def mede(pasta):
    s = lambda n: os.path.join(pasta, 'saida-' + n)
    tab = tabela(s('c17'))
    por = defaultdict(list)
    for u, r in sorted(tab.items()):
        por[r['tipo']].append(r)

    print('1. THE DATABASE AGAINST TABLE 2 (scenario 17, tabela-motoneuronios-SOL)')
    for tp in TIPOS:
        rs = por[tp]
        n = len(rs)
        lo, hi = TABELA2_REOBASE[tp]
        t2 = [lo + (hi - lo) * i / (n - 1) for i in range(n)]
        reo = [float(r['reobase[nA]']) for r in rs]
        rn = [float(r['resistencia_entrada[MOhm]']) for r in rs]
        lim = [float(r['limiar[mV]']) for r in rs]
        vth = [a * b for a, b in zip(t2, rn)]
        print('   %-2s n=%3d  mean Rn %.2f MOhm (Table 5: %.1f) | rheobase %.2f to %.2f, mean %.2f nA '
              '(Table 2: %.1f to %.1f, mean %.2f) | database threshold %.2f to %.2f mV; what Table 2 '
              'would give: %.2f to %.2f mV'
              % (tp, n, sum(rn) / n, TABELA5['Rn'][TIPOS.index(tp)], min(reo), max(reo), sum(reo) / n,
                 lo, hi, sum(t2) / n, min(lim), max(lim), min(vth), max(vth)))

    print('2. THE MEASURED RHEOBASE (ramp of %.0f nA in %.1f s): current at the 1st spike minus '
          'the reobase column' % (RAMPA_NA, RAMPA_MS / 1000))
    tr = tabela(s('rampa'))
    sp = disparos(s('rampa'))
    corrente = lambda t: RAMPA_NA * t / RAMPA_MS
    fi = defaultdict(list)
    for tp in TIPOS:
        d = []
        for u, r in tr.items():
            if r['tipo'] != tp or not sp.get(u):
                continue
            ts = sorted(sp[u])
            rh = float(r['reobase[nA]'])
            d.append(corrente(ts[0]) - rh)
            pts = [((corrente(a) + corrente(b)) / 2 - rh, 1000.0 / (b - a)) for a, b in zip(ts, ts[1:])]
            k = inclinacao([(x, y) for x, y in pts if 0 <= x < 5])
            if k is not None:
                fi[tp].append(k)
        n = sum(1 for r in tr.values() if r['tipo'] == tp)
        print('   %-2s %3d of %3d recruited, difference %+.3f to %+.3f nA'
              % (tp, len(d), n, min(d), max(d)))

    print('3. THE OTHER ROWS OF TABLE 5 (units with stored signals)')
    print('   f x I in the first 5 nA above the rheobase: %s  (Table 5: %s pps/nA)'
          % (' '.join('%s %.2f' % (tp, sum(fi[tp]) / len(fi[tp])) for tp in TIPOS),
             '/'.join('%.1f' % x for x in TABELA5['fI_1'])))
    for arq in sorted(os.listdir(os.path.join(s('degrau'), 'results'))):
        if not arq.startswith('sinais-SOL'):
            continue
        tp, u = arq.split('-')[2], arq.split('-')[-1].split('.')[0]
        t, v = sinal(s('degrau'), arq)
        fim = [y for x, y in zip(t, v) if 1090 <= x <= 1100]
        vss = sum(fim) / len(fim)
        k = inclinacao([(x, math.log(vss - y)) for x, y in zip(t, v)
                        if 120 <= x <= 180 and vss - y > 1e-9])
        t63 = next(x for x, y in zip(t, v) if x > 100 and y >= vss * (1 - 1 / math.e)) - 100
        tp_, vp = sinal(s('pulsos'), arq)
        jan = [(x, y) for x, y in zip(tp_, vp) if 500 <= x <= 990]
        tsp = next(x for x, y in jan if y > 30)
        pos = [(x, y) for x, y in jan if x > tsp + 1]
        xm, vm = min(pos, key=lambda p: p[1])
        d10 = next(x for x, y in pos if x > xm and y >= 0.1 * vm) - tsp
        d01 = next(x for x, y in pos if x > xm and y >= 0.01 * vm) - tsp
        i = TIPOS.index(tp)
        print('   %-2s %4s  Rn %.2f MOhm | slow tau %5.2f ms (63%%: %.2f) [%.1f] | AHP %.2f mV [%.1f], '
              'back to 10%% in %.0f ms, to 1%% in %.0f ms [%d]'
              % (tp, u, vss / 1.0, -1 / k, t63, TABELA5['tau'][i], -vm, TABELA5['AHP_amp'][i],
                 d10, d01, TABELA5['AHP_dur'][i]))
    print('   [in brackets, the 2008 model in Table 5]')


if __name__ == '__main__':
    if len(sys.argv) >= 4 and sys.argv[1] == 'monta':
        monta(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 3 and sys.argv[1] == 'mede':
        mede(sys.argv[2])
    else:
        raise SystemExit(__doc__)
