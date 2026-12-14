# -*- coding: utf-8 -*-
"""Invariant 12 of the third phase of the test campaign: the F wave.

Measures, in the public antidromic stimulation scenario, whether the recurrent discharge travels
back down the axon.

The F wave exists when the action potential that the antidromic invasion generates at the soma
travels back down the axon and produces a second muscle response, after the M wave. The latencies
follow from the geometry of the scenario itself -- 0.6 m from the stimulation point to the spinal
cord, 0.2 m from it to the motor endplate -- and from the conduction velocity of each unit, which
ReMoto exports in `tabela-motoneuronios-SOL`:

    M wave   = stimulus + L_endplate
    invasion = stimulus + L_cord                    (spike at the SOMA)
    F wave   = stimulus + 2 x L_cord + L_endplate   (spike at the TERMINAL)

where L_cord and L_endplate are the conduction times from the stimulation point to the spinal cord
and to the endplate.

Two measures, and the first is the one that does not depend on separating responses in time:

1. COUNT. Each stimulus produces one M wave and one invasion. If the recurrent discharge came back,
   the terminal would have close to TWICE the spikes of the soma. In the public scenario the train
   runs at 80 Hz and the responses overlap, so only the count is readable there.
2. LATENCY, in a derived SINGLE-PULSE scenario -- only the STOP column of the nerve row changes,
   from 300 to 100.5 ms. With a single pulse the F-wave window is free of any other response.

   python -I ondaF.py <results-folder>

Typical use, with the CLI jar and the public scenario:

   java -jar remoto-cli.jar run scenarios/projectfr-antidromic-stimulation.json -o out
   python -I ondaF.py out
"""
import gzip
import json
import os
import sys

# both distances are in the nerve row of the scenario, in meters
D_MEDULA, D_PLACA = 0.6, 0.2
CENARIO = 'projectfr-antidromic-stimulation.json'


def le_disparos(res, nome):
    """{unit index: [spike times in ms]}"""
    fora = {}
    caminho = os.path.join(res, nome)
    if not os.path.isfile(caminho):
        return fora
    with gzip.open(caminho, 'rt', encoding='utf-8', errors='replace') as f:
        next(f, '')
        for ln in f:
            p = ln.strip().split(',')
            if len(p) >= 2:
                try:
                    fora.setdefault(int(float(p[1])), []).append(float(p[0]))
                except ValueError:
                    pass
    return fora


def velocidades(res, nucleo='SOL'):
    """{index: axon conduction velocity, m/s}"""
    fora = {}
    with gzip.open(os.path.join(res, 'tabela-motoneuronios-%s.csv.gz' % nucleo), 'rt',
                   encoding='utf-8', errors='replace') as f:
        cab = next(f).strip().split(',')
        iv = cab.index('velocidade_axonio[m/s]')
        for ln in f:
            p = ln.strip().split(',')
            if len(p) > iv:
                try:
                    fora[int(float(p[0]))] = float(p[iv])
                except ValueError:
                    pass
    return fora


def um_pulso(origem, destino, parar=100.5):
    """Derives the single-pulse scenario, changing ONLY the STOP column, and proves it by diffing."""
    def achata(o, pref=''):
        fora = {}
        if isinstance(o, dict):
            for k, v in o.items():
                fora.update(achata(v, pref + '/' + k))
        elif isinstance(o, list):
            for i, v in enumerate(o):
                fora.update(achata(v, pref + '[%d]' % i))
        else:
            fora[pref] = o
        return fora

    d = json.load(open(origem, encoding='utf-8'))
    antes = achata(d)
    t = d['legacy']['tables']['NERVE']
    cols = t['columns']
    for r in t['rows']:
        if r[cols.index('ACTIVE')]:
            r[cols.index('STOP')] = parar
    with open(destino, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    dif = [k for k, v in achata(json.load(open(destino, encoding='utf-8'))).items()
           if antes.get(k) != v]
    if len(dif) != 1:
        raise SystemExit('expected only the STOP column to change; changed: %s' % dif)
    return dif[0]


def mede(res, t_estimulo=None):
    term = le_disparos(res, 'disparos-SOL.csv.gz')
    soma = le_disparos(res, 'disparos-soma-SOL.csv.gz')
    rc = le_disparos(res, 'disparos-IN_ext-RC.csv.gz')
    vel = velocidades(res)

    nt = sum(len(v) for v in term.values())
    ns = sum(len(v) for v in soma.values())
    print('spikes at the SOMA (antidromic invasion): %d' % ns)
    print('spikes at the TERMINAL (what reaches the muscle): %d' % nt)
    print('terminal/soma ratio: %.2f   -- would be close to 2 if the recurrent discharge came back'
          % (float(nt) / ns if ns else 0.0))
    print('Renshaw cell spikes: %d   -- the invasion reaches them, through the synapses' % sum(
        len(v) for v in rc.values()))
    print()
    print('%-6s %8s %12s %12s %16s  %s'
          % ('unit', 'vel m/s', 'M wave', 'invasion', 'predicted F wave', 'spikes at the terminal'))
    for u in sorted(soma):
        if u not in vel:
            continue
        lp, lm = D_PLACA / vel[u] * 1000.0, D_MEDULA / vel[u] * 1000.0
        m = min(term[u]) if u in term else None
        est = t_estimulo if t_estimulo is not None else (m - lp if m else 0.0)
        print('%-6d %8.1f %12s %12s %16.2f  %s'
              % (u, vel[u],
                 '%.2f' % m if m else '-',
                 '%.2f' % min(soma[u]),
                 est + 2 * lm + lp,
                 ' '.join('%.2f' % x for x in sorted(term.get(u, []))) or 'NONE'))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    mede(os.path.join(sys.argv[1], 'results') if os.path.isdir(
        os.path.join(sys.argv[1], 'results')) else sys.argv[1],
        float(sys.argv[2]) if len(sys.argv) > 2 else None)
