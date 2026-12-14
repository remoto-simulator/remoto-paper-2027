# -*- coding: utf-8 -*-
"""Invariant 13 of the third phase of the test campaign: the latencies of the stretch reflex.

Measures, in the `estiramento-tornozelo` scenario, the full chain that follows a perturbation of
the muscle:

    angle ramp  ->  spindle output  ->  Ia afferent spike  ->  MN soma  ->  terminal

The short latency (M1) is the interval from the onset of the movement to the spike that reaches the
muscle. The public scenario uses a 100 ms ramp, and with it the spindle only reaches threshold
~37 ms after the onset: that time is dominated by the ramp and not by the conductions and synapses
that the latency should measure. To measure latency use the fast ramp
(`cenario-estiramento-rapido.json`), which changes the ramp width from 100 to 10 ms **and** the
signal window from [700, 1000] to [700, 730].

The window has to change too, and this is not a detail: the trapezoid of `Modulation` is only a
trapezoid when `tfin - tini = 3 x width`. Its third segment, the descent, has no floor --
`-amp * (t - tini)/width + 3 * amp` --, so that with a width of 10 ms in a 300 ms window the ankle
angle goes down to -135 degrees, anatomically impossible, with no warning at all. LOOK AT THE ANGLE
SERIES before trusting a latency.

   python -I estiramento.py <results-folder>

What the invariant asks for and what the model can give:

- **M1, short latency, monosynaptic Ia->MN**: it exists, and it is what this script measures;
- **M2, medium latency**: the pathway exists in the tables (`AF II-IN gII` switched on, group II
  onto the IN_ext interneurons), but it cannot be separated in this arrangement: the second
  response comes after a second Ia AFFERENT volley, so it is mediated by Ia and not by group II.
  Separating it would require switching off one of the two pathways, which changes the model;
- **M3, long latency**: it is transcortical, and the model has no supraspinal structure. It cannot
  exist by construction, and no measurement will find it.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ondaF  # noqa: E402  -- reuses the spike reader
import sinal  # noqa: E402


def marcos(res, nucleo='SOL'):
    """The instants of the chain, in ms. Returns a dictionary for the caller to print or check."""
    fora = {}

    t, ang = sinal.le_serie(os.path.join(res, 'articulacao-angulo.csv.gz'))
    faixa = max(ang) - min(ang)
    fora['rampa_inicio'] = next(ti for ti, a in zip(t, ang) if abs(a - ang[0]) > 0.01 * faixa)
    # 95% and not 99%: the series is decimated, and the last percent of the ramp can fall between
    # samples
    fora['rampa_fim'] = next((ti for ti, a in zip(t, ang) if abs(a - ang[0]) > 0.95 * faixa),
                             fora['rampa_inicio'])

    t, ia = sinal.le_serie(os.path.join(res, 'fuso-ia-%s.csv.gz' % nucleo))
    fora['fuso_ia'] = next((ti for ti, v in zip(t, ia)
                            if ti > fora['rampa_inicio'] and v > 0.5), None)

    # the first instant at which the number of spikes in one ms exceeds ten times the background
    for arq, chave in (('disparos-%s-Ia.csv.gz' % nucleo, 'aferente_ia'),
                       ('disparos-soma-%s.csv.gz' % nucleo, 'mn_soma'),
                       ('disparos-%s.csv.gz' % nucleo, 'mn_terminal')):
        d = ondaF.le_disparos(res, arq)
        ts = sorted(x for v in d.values() for x in v)
        if not ts:
            fora[chave] = None
            continue
        ini = fora['rampa_inicio']
        fundo = len([x for x in ts if ini - 300 <= x < ini]) / 300.0
        lim = max(10.0 * fundo, 5.0)
        fora[chave] = next((a for a in range(int(ini), int(ini) + 200)
                            if len([x for x in ts if a <= x < a + 1]) > lim), None)
    return fora


def imprime(m):
    print('angle ramp:        %.2f to %.2f ms' % (m['rampa_inicio'], m['rampa_fim']))
    for chave, rot in (('fuso_ia', 'spindle Ia output leaves zero'),
                       ('aferente_ia', 'first Ia afferent volley'),
                       ('mn_soma', 'response at the MN somas'),
                       ('mn_terminal', 'response at the terminal (muscle)')):
        v = m.get(chave)
        if v is None:
            print('   %-32s not detected' % rot)
        else:
            print('   %-32s %7.1f ms   (%+.1f ms from the ramp onset)'
                  % (rot, v, v - m['rampa_inicio']))
    if m.get('mn_terminal'):
        print()
        print('M1, short latency to the muscle: %.1f ms' % (m['mn_terminal'] - m['rampa_inicio']))
    if m.get('mn_soma') and m.get('mn_terminal'):
        print('soma -> terminal: %.1f ms  (model motor conduction: 0,8 m at ~47 m/s = ~17 ms)'
              % (m['mn_terminal'] - m['mn_soma']))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    base = sys.argv[1]
    imprime(marcos(os.path.join(base, 'results') if os.path.isdir(
        os.path.join(base, 'results')) else base))
