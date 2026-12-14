# -*- coding: utf-8 -*-
"""Invariant 11 of the third phase of the test campaign: bistability by PIC (persistent inward
current), measured as torque hysteresis.

Criterion of Elias, Chaud and Kohn (2012): under triangular modulation of the input, the network
with an active dendrite (`gammaCa = 0.60`) produces marked hysteresis in the torque, and the
passive network (`gammaCa = 0`) produces no evident hysteresis.

The measurement is direct: the input passes through each rate twice, rising and falling. For each
rate band, the mean torque on the rise is compared with the mean torque on the fall. Without
hysteresis the two coincide; with hysteresis the one on the fall is larger, because the units
recruited on the rise keep firing below the rate that recruited them.

The REQUESTED rate is rebuilt from the scenario file itself: the base from the MEAN column of the
tract (mean interval in ms; the generator adds 1000/MEAN to the modulation) and the triangle from
the CM_ext row of DESCENDING_COMMANDS. The DELIVERED rate is counted from the tract spikes, and the
two are always printed side by side: an invalid distribution code leaves the tract silent, and a
run that was meant to be a ramp then holds only the response to a single volley. If the delivered
rate does not follow the requested one, this script says so, and the hysteresis number is not
valid.

Torques are given in %CVM, percent of the torque of the maximum voluntary contraction (CVM is the
Portuguese acronym for MVC).

   python -I pic.py calibra <scenario> <run>
   python -I pic.py par <scenario-g0> <run-g0> <scenario-g060> <run-g060>

<scenario> is the scenario JSON file and <run> the output folder of the run (manifest.json and
results/). `calibra` prints the torque and the delivered rate per window, to choose the base and
the peak of the pair; `par` compares the passive run (gammaCa = 0) with the active one
(gammaCa = 0.60).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ondaF  # noqa: E402
import sinal  # noqa: E402

CVM = -103.2081  # N.m, MVC torque: the same reference as the other measurements of the phase
FAIXAS = 12      # rate bands in which the rise and the fall are compared
TOLERA = 0.25    # accepted relative deviation between delivered and requested rate


def parametros(caminho):
    """(tini, tfin, amp, width, base) of the command, in ms and Hz, taken from the file."""
    d = json.load(open(caminho, encoding='utf-8'))
    t = d['legacy']['tables']
    tri = None
    for r in t['DESCENDING_COMMANDS']['rows']:
        if r[2] == 'CM_ext' and str(r[3]).lower() == 'triangle':
            tri = float(r[5]), float(r[6]), float(r[7]), float(r[9])
    if tri is None:
        raise SystemExit('no triangular modulation found in CM_ext')
    tini, tfin, amp, width = tri
    if abs((tfin - tini) - 2 * width) > 1e-9:
        raise SystemExit('tfin - tini != 2 x width: the triangle does not close at zero')
    base = 0.0
    for r in t['NEURON_TYPE']['rows']:
        if r[4] == 'TR' and r[0] == 'CM_ext':
            if str(r[26]) not in ('P', 'Gm', 'G'):
                raise SystemExit('invalid tract distribution %r: the tract does not fire' % r[26])
            base = 1000.0 / float(r[28]) if float(r[28] or 0) > 0 else 0.0
    return tini, tfin, amp, width, base


def taxa(t, p):
    tini, tfin, amp, width, base = p
    if t < tini or t > tfin:
        return base
    x = t - tini
    return base + (amp * x / width if x <= width else amp * (2.0 - x / width))


def torque(res):
    t, v = sinal.le_serie(os.path.join(res, 'torque.csv.gz'))
    difs = sorted(t[i + 1] - t[i] for i in range(len(t) - 1))
    fs = 1000.0 / difs[len(difs) // 2]
    y = sinal.butter4_zerophase(v, 20.0, fs)
    return t, [yi / CVM * 100.0 for yi in y]


def trato(res):
    """The tract spikes (all spike times, sorted; number of fibers), or None if the file does not
    exist.

    ABSENCE IS NOT ZERO. A run folder read while the run is still writing can already hold the
    torque but not yet the tract spikes; an empty list there would be read by the check as
    "delivered 0 Hz" -- a false number in place of "there is no way to check".
    """
    if not os.path.isfile(os.path.join(res, 'disparos-DT-CM_ext.csv.gz')):
        return None
    d = ondaF.le_disparos(res, 'disparos-DT-CM_ext.csv.gz')
    return sorted(x for v in d.values() for x in v), max(len(d), 1)


def exige_pronta(saida):
    """Refuses to measure a run that has not finished: DONE manifest and tract spikes on disk."""
    man = os.path.join(saida, 'manifest.json')
    if not os.path.isfile(man) or '"DONE"' not in open(man, encoding='utf-8').read():
        raise SystemExit('the run in %s has not finished (manifest without DONE): not measuring'
                         % saida)
    if trato(os.path.join(saida, 'results')) is None:
        raise SystemExit('NOT VERIFIABLE: the run in %s has no tract spikes, so the delivered '
                         'rate cannot be checked' % saida)


def entregue(ts, nf, a, b):
    return len([x for x in ts if a <= x < b]) / (nf * (b - a) / 1000.0)


def calibra(cenario, saida):
    """Torque and delivered rate per window, to choose the base and the peak of the pair."""
    exige_pronta(saida)
    p = parametros(cenario)
    res = os.path.join(saida, 'results')
    t, pct = torque(res)
    ts, nf = trato(res)
    fim = max(t)
    print('%8s %10s %10s %10s' % ('window', 'req. Hz', 'delivered', 'torque %CVM'))
    a = 500.0  # the first half second is the start-up transient
    ruins = 0
    while a + 250 <= fim:
        b = a + 250.0
        ped = taxa((a + b) / 2, p)
        ent = entregue(ts, nf, a, b)
        bl = [x for ti, x in zip(t, pct) if a <= ti < b]
        aviso = ''
        if ped > 0 and abs(ent - ped) / ped > TOLERA:
            aviso = '  <-- DELIVERED DOES NOT FOLLOW'
            ruins += 1
        print('%5.0f ms %10.1f %10.1f %10.2f%s' % (a, ped, ent, sum(bl) / len(bl), aviso))
        a = b
    if ruins:
        print('\n%d windows with the delivered rate outside %d%% of the requested one: the '
              'calibration is not valid.' % (ruins, int(TOLERA * 100)))


def mede(cenario, saida):
    exige_pronta(saida)
    p = parametros(cenario)
    tini, tfin, amp, width, base = p
    res = os.path.join(saida, 'results')
    t, pct = torque(res)
    ts, nf = trato(res)

    subindo, descendo = {}, {}
    for ti, x in zip(t, pct):
        if ti < tini or ti > tfin:
            continue
        fase = (ti - tini) / width if ti - tini <= width else 2.0 - (ti - tini) / width
        faixa = min(FAIXAS - 1, int(fase * FAIXAS))
        (subindo if ti - tini <= width else descendo).setdefault(faixa, []).append(x)

    # the delivered rate per band, in both halves: the check that catches a silent tract
    ent_sub, ent_desc = {}, {}
    for f in range(FAIXAS):
        a1 = tini + width * f / FAIXAS
        b1 = tini + width * (f + 1) / FAIXAS
        ent_sub[f] = entregue(ts, nf, a1, b1)
        a2 = tfin - width * (f + 1) / FAIXAS
        b2 = tfin - width * f / FAIXAS
        ent_desc[f] = entregue(ts, nf, a2, b2)

    disp = ondaF.le_disparos(res, 'disparos-SOL.csv.gz')
    meio = tini + width
    a_sub = len([u for u, xs in disp.items() if any(tini <= x <= meio for x in xs)])
    a_desc = len([u for u, xs in disp.items() if any(meio < x <= tfin for x in xs)])
    return p, subindo, descendo, ent_sub, ent_desc, a_sub, a_desc


def relatorio(rot, cenario, saida):
    p, sub, desc, es, ed, a_sub, a_desc = mede(cenario, saida)
    tini, tfin, amp, width, base = p
    print(rot)
    print('   soleus units that fire: %d on the rise, %d on the fall' % (a_sub, a_desc))
    print('   %-17s %9s %9s  %9s %9s %9s' % ('requested rate', 'deliv.up', 'deliv.dn',
                                             'rising', 'falling', 'down - up'))
    difs, ups, ruins = [], [], 0
    for f in range(FAIXAS):
        a, b = sub.get(f), desc.get(f)
        if not a or not b:
            continue
        ma, mb = sum(a) / len(a), sum(b) / len(b)
        lo = base + amp * f / FAIXAS
        hi = base + amp * (f + 1) / FAIXAS
        meio = (lo + hi) / 2
        aviso = ''
        for e in (es[f], ed[f]):
            if meio > 0 and abs(e - meio) / meio > TOLERA:
                aviso = '  <-- delivered off'
                ruins += 1
                break
        difs.append(mb - ma)
        ups.append(ma)
        print('   %5.1f to %5.1f Hz %9.1f %9.1f  %9.3f %9.3f %+9.3f%s'
              % (lo, hi, es[f], ed[f], ma, mb, mb - ma, aviso))
    media = sum(difs) / len(difs) if difs else 0.0
    faixa = (max(ups) - min(ups)) if ups else 0.0
    indice = media / faixa if faixa > 1e-9 else 0.0
    print('   -> mean hysteresis %+.3f %%CVM; torque range on the rise %.3f %%CVM; '
          'index %+.3f' % (media, faixa, indice))
    if ruins:
        print('   WARNING: %d bands with the delivered rate outside %d%% of the requested one '
              '-- NOT VALID.' % (ruins, int(TOLERA * 100)))
    return media, indice, ruins


def biestavel(cenario, saida):
    """The direct test of bistability: the SAME baseline rate before and after the triangle.

    The rise-fall difference during the triangle mixes hysteresis with effects that depend on the
    rate of change (force lag, slow processes), and it saturates at the top. What defines a stored
    state is something else: with the input back at baseline, do the torque and the active units
    return to the level they had before? Measures half a second of baseline before the triangle
    (the first half second is start-up) and the last half second of the run, already settled.
    """
    exige_pronta(saida)
    p = parametros(cenario)
    tini, tfin = p[0], p[1]
    res = os.path.join(saida, 'results')
    t, pct = torque(res)
    ts, nf = trato(res)
    disp = ondaF.le_disparos(res, 'disparos-SOL.csv.gz')
    fim = max(t)

    def janela(a, b):
        bl = [x for ti, x in zip(t, pct) if a <= ti < b]
        ativas = len([u for u, xs in disp.items() if any(a <= x < b for x in xs)])
        return sum(bl) / len(bl), ativas, entregue(ts, nf, a, b)

    pre = janela(max(0.0, tini - 500.0), tini)
    pos = janela(fim - 500.0, fim)
    return pre, pos


if __name__ == '__main__':
    if len(sys.argv) >= 4 and sys.argv[1] == 'calibra':
        calibra(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 6 and sys.argv[1] == 'par':
        h0, i0, r0 = relatorio('PASSIVE dendrite (gammaCa = 0)', sys.argv[2], sys.argv[3])
        print()
        h1, i1, r1 = relatorio('ACTIVE dendrite (gammaCa = 0,60)', sys.argv[4], sys.argv[5])
        print()
        print('CRITERION: marked hysteresis with 0,60 and none evident with 0.')
        print('   passive: %+.3f %%CVM (index %+.3f)' % (h0, i0))
        print('   active:  %+.3f %%CVM (index %+.3f)' % (h1, i1))
        if r0 or r1:
            print('   THE DELIVERED RATE DID NOT FOLLOW THE REQUESTED ONE: the comparison is '
                  'not valid.')
        print()
        print('BISTABILITY: the same baseline rate before and after the triangle.')
        for rot, cen, sai in (('passive', sys.argv[2], sys.argv[3]),
                              ('active ', sys.argv[4], sys.argv[5])):
            pre, pos = biestavel(cen, sai)
            print('   %s: before %6.2f %%CVM, %4d units (%5.1f Hz) | after %6.2f %%CVM, %4d '
                  'units (%5.1f Hz) | %+6.2f %%CVM, %+d units'
                  % (rot, pre[0], pre[1], pre[2], pos[0], pos[1], pos[2],
                     pos[0] - pre[0], pos[1] - pre[1]))
    else:
        raise SystemExit(__doc__)
