# -*- coding: utf-8 -*-
"""Invariant 9 on the 30 s runs: mean and standard deviation of the torque per run, the log-log
slope over the levels, and the window test that the short runs did not allow.

WHY 30 s. The 6 s measurement left a 4 s analysis window, and the torque spectrum has 53 to 68% of
its energy below 1 Hz: fewer than four cycles of the slowest fluctuation fit in 4 s, so the
measured standard deviation was a matter of chance. The symptom was the spread between seeds, 15
to 22% even at the low levels, and a twelvefold peak at 75% of the MVC that could come from the
model or from chance.

WHAT THE 28 s NUMBER IS NOT. It is not "the same standard deviation, better measured". The
standard deviation of a signal with energy below 1/T GROWS with the window, because the longer
window captures cycles that the short one did not see; expecting it to fall would be a mistake.
What the long window delivers is (a) an estimator with much less variance, visible in the spread
between seeds, and (b) the ratio between levels measured under the same window, which is what
decides whether the peak at 75% comes from the model.

HENCE THE WINDOW TEST. For each run, the script measures the standard deviation in the long window
[1,29] s and also in each of the seven 4 s sub-windows that fit inside it. The sub-windows are
what the 6 s measurement did, but SEVEN TIMES, in the same run: the spread among them shows,
directly and without contamination by the seed, how far chance could move the short measurement.

Published preprocessing (Oliveira 2021, section 3.5): 4th-order zero-phase Butterworth at 20 Hz
over the whole record, the first and the last second discarded, linear detrend ONLY for the
standard deviation, normalization by the MVC torque.

Torques are given in %CVM, percent of the torque of the maximum voluntary contraction (CVM is the
Portuguese acronym for MVC). The TSV keeps its Portuguese column names: ordem is the gamma order,
semente the seed, media_pct_cvm the mean torque in %CVM, desvio_28s the standard deviation in the
28 s window, sub4_* the standard deviations in the 4 s sub-windows, amostras the number of samples
in the 28 s window and fs_hz the sampling rate.
"""
import glob
import math
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sinal  # noqa: E402

BASE = os.path.dirname(os.path.abspath(__file__))
# The defaults built from BASE point to the layout of the authors' working records. In this
# repository, set the environment variables:
#   REMOTO_FASE3_RES    the folder that holds the output folders of the runs of one package
#                       (pacote-30s or pacote-hill1), each with results/torque.csv.gz;
#   REMOTO_FASE3_TSV    the TSV file to write;
#   REMOTO_FASE3_MOTOR  the engine recorded in the TSV header. The default is the engine of the
#                       pacote-30s runs; for the pacote-hill1 runs, REMOTO_FASE3_MOTOR=
#                       remoto-legacy-2b5-rng1-syn2-int1-strict1-nrv1-hill1.
# The first two also allow the script to be exercised on synthetic data without touching the
# folder where a real run is writing.
RES = os.environ.get('REMOTO_FASE3_RES') or os.path.join(BASE, 'pacote-30s', 'resultados')
DESTINO = os.environ.get('REMOTO_FASE3_TSV') or os.path.join(BASE,
                                                             'invariante-9-torque-30s.tsv')
MOTOR_30S = 'remoto-legacy-2b5-rng1-syn2-int1-strict1'
MOTOR = os.environ.get('REMOTO_FASE3_MOTOR') or MOTOR_30S
CORTE_HZ = 20.0
LONGA = (1000.0, 29000.0)
CURTA = 4000.0   # the window that the 6 s measurement used
# windows, in seconds, in which the standard deviation is measured again to see the restricted
# slope change with them. The 28 s one is the long window itself and is not included here.
JANELAS_S = (2, 4, 7, 14)

# The MVC is the SAME constant as in the 6 s runs, and it has to be: it is the denominator that
# makes the two sets comparable. Measured on the plateau [4,6] s of the MVC scenario (Poisson,
# ISI 4 ms, seed 1) with this same engine, and recorded in the header of
# invariante-9-torque-por-corrida.tsv, the per-run table of the 6 s runs in the authors' working
# records. The MVC scenario is not part of the 30 s package because renormalizing would change
# every number without changing any conclusion.
CVM = -103.2081

# ISI -> (gamma order, level label). The orders are those of Watanabe et al. (2013) per force
# level; the ISIs were calibrated against the force-versus-ISI curve measured in ReMoto itself.
NIVEIS = [
    ('c12.59-o7', 12.59, 7, '9% CVM'),
    ('c10.48-o5', 10.48, 5, '18% CVM'),
    ('c8.11-o4', 8.11, 4, '39% CVM'),
    ('c6.51-o3', 6.51, 3, '75% CVM'),
    ('c5.71-o2', 5.71, 2, '82% CVM'),
]


def amostragem(t):
    difs = sorted(t[i + 1] - t[i] for i in range(len(t) - 1))
    return 1000.0 / difs[len(difs) // 2]


def mede(caminho):
    """Returns (mean, standard deviation in the long window, [standard deviations in the 4 s
    sub-windows], n, fs, {T: mean standard deviation in blocks of T seconds}).

    The series has 600 thousand samples (20 kHz for 30 s) and the sub-windows are sliced by index,
    not by comparing times: sweeping the series seven times would cost four million comparisons
    per run, and the sampling is uniform, so the index is enough.
    """
    t, v = sinal.le_serie(caminho)
    fs = amostragem(t)
    y = sinal.butter4_zerophase(v, CORTE_HZ, fs)
    pct = [yi / CVM * 100.0 for ti, yi in zip(t, y) if LONGA[0] <= ti <= LONGA[1]]
    media = sum(pct) / len(pct)
    desvio = sinal.mean_sd(sinal.detrend(pct))[1]
    passo = int(round(CURTA * fs / 1000.0))   # samples in a 4 s sub-window
    subs = []
    for i in range(0, len(pct) - passo + 1, passo):
        bloco = pct[i:i + passo]
        if len(bloco) > 2:
            subs.append(sinal.mean_sd(sinal.detrend(bloco))[1])
    # the mean standard deviation in blocks of T seconds, for each T in JANELAS_S. It exists
    # because the slope restricted to the low range DEPENDS on the window: the standard deviation
    # grows with T when there is energy below 1/T, and grows more at low force, so the long
    # window flattens the slope.
    por_janela = {}
    for T in JANELAS_S:
        p = int(round(T * fs))
        sds = [sinal.mean_sd(sinal.detrend(pct[i:i + p]))[1]
               for i in range(0, len(pct) - p + 1, p)]
        if sds:
            por_janela[T] = sum(sds) / len(sds)
    return media, desvio, subs, len(pct), fs, por_janela


def reta(xs, ys):
    """Least squares: (slope, standard error of the slope, r2)."""
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    res = [y - (a + b * x) for x, y in zip(xs, ys)]
    if n <= 2:
        return b, float('nan'), 1.0
    s2 = sum(r * r for r in res) / (n - 2)
    syy = sum((y - my) ** 2 for y in ys)
    return b, math.sqrt(s2 / sxx), (1 - sum(r * r for r in res) / syy if syy else 1.0)


if __name__ == '__main__':
    print('Reference CVM (inherited from the 6 s runs): %.4f N.m' % CVM)
    print('Long window [%.0f, %.0f] ms; sub-windows of %.0f ms' % (LONGA[0], LONGA[1], CURTA))
    print()

    linhas = []
    pontos = []
    janelas_nivel = {}   # label -> {T: mean standard deviation over the seeds}
    print('%-9s %-6s %-4s %12s %12s %22s' % ('level', 'order', 'seed', 'mean %CVM',
                                             'SD 28 s', 'SD in 4 s (7 sub)'))
    for prefixo, isi, ordem, rotulo in NIVEIS:
        medias, desvios, espalh = [], [], []
        jan = {T: [] for T in JANELAS_S}
        # the pacote-30s runs name their folders <level>-s<seed>; the pacote-hill1 runs,
        # saida-<level>-s<seed>
        for d in sorted(glob.glob(os.path.join(RES, prefixo + '-s*'))
                        + glob.glob(os.path.join(RES, 'saida-' + prefixo + '-s*'))):
            p = os.path.join(d, 'results', 'torque.csv.gz')
            if not os.path.isfile(p):
                continue
            semente = int(os.path.basename(d).split('-s')[-1])
            m, dp, subs, n, fs, pj = mede(p)
            for T, sd in pj.items():
                jan[T].append(sd)
            medias.append(m)
            desvios.append(dp)
            sm = statistics.mean(subs) if subs else float('nan')
            ss = statistics.stdev(subs) if len(subs) > 1 else 0.0
            espalh.append((sm, ss, min(subs), max(subs), subs) if subs else None)
            print('%-9s %-6d %-4d %12.4f %12.5f %10.5f +- %-9.5f'
                  % (rotulo, ordem, semente, m, dp, sm, ss))
            linhas.append((isi, ordem, semente, m, dp, sm, ss,
                           min(subs) if subs else float('nan'),
                           max(subs) if subs else float('nan'), n, fs))
        if not medias:
            print('%-9s %-6d  NO DATA' % (rotulo, ordem))
            continue
        mm = statistics.mean(medias)
        dm = statistics.mean(desvios)
        sd_m = statistics.stdev(medias) if len(medias) > 1 else 0.0
        sd_d = statistics.stdev(desvios) if len(desvios) > 1 else 0.0
        disp = 100.0 * sd_d / dm if dm else float('nan')
        print('   -> %s: mean %.3f +- %.3f, SD %.4f +- %.4f  (spread %.1f%%)'
              % (rotulo, mm, sd_m, dm, sd_d, disp))
        validos = [e for e in espalh if e]
        if validos:
            qmin = min(e[2] for e in validos)
            qmax = max(e[3] for e in validos)
            # min and max over ALL sub-windows of ALL seeds of this level: the range in which a
            # 6 s measurement, which takes one seed and one 4 s window, could fall.
            print('      spread by chance in the 4 s window (%d sub-windows x %d seeds):'
                  ' from %.4f to %.4f, or %.1fx'
                  % (len(validos[0][4]), len(validos), qmin, qmax,
                     qmax / qmin if qmin else float('nan')))
        print()
        pontos.append((mm, dm, isi, ordem, rotulo))
        janelas_nivel[rotulo] = {T: statistics.mean(v) for T, v in jan.items() if v}

    if len(pontos) >= 2:
        xs = [math.log10(m) for m, d, _, _, _ in pontos]
        ys = [math.log10(d) for m, d, _, _, _ in pontos]
        b, se, r2 = reta(xs, ys)
        print('log-log FIT over the %d measured levels, 28 s window:' % len(pontos))
        print('   slope k = %.3f +- %.3f   (r2 = %.4f)' % (b, se, r2))
        print('   gamma target = 0,74   95% CI 0,62 to 0,80')
        print('   Poisson      = 0,45   95% CI 0,16 to 0,64')
        print('   inside the gamma CI? %s' % ('YES' if 0.62 <= b <= 0.80 else 'NO'))
        print()
        print('   Warning: a high r2 over few points does not justify the slope. If the relation')
        print('   is not monotonic, the line is an artifact -- check the SD column.')
        print()
        print('   Ratio of SDs between consecutive levels (what decides the peak), and the')
        print('   LOCAL EXPONENT of each pair, which is the slope seen only there:')
        for i in range(1, len(pontos)):
            m1, d1 = pontos[i - 1][0], pontos[i - 1][1]
            m2, d2 = pontos[i][0], pontos[i][1]
            raz = d2 / d1
            # local exponent: if the relation were SD = a x mean^k, k between these two points
            # would be this. A power law has the same k in every pair; these do not.
            kloc = math.log(raz) / math.log(m2 / m1) if raz > 0 and m2 != m1 else float('nan')
            print('      %-9s -> %-9s : %6.2fx   local k = %+.2f'
                  % (pontos[i - 1][4], pontos[i][4], raz, kloc))

        # ------------------------------------------------------------------ the restricted fit
        # The line over all levels would only mean something if the relation were a power law,
        # and the peak at 75% of the MVC says it is not. What is left is to ask whether IT HOLDS
        # IN THE LOW RANGE, which is where the local exponents above are of the order of the
        # 0.74 of Watanabe and not of the order of 3.
        #
        # The cut at 50% of the MVC is a CHOICE, not an automatic criterion, and that is why the
        # local exponents are printed above: so that the reader can judge the choice. The obvious
        # rule -- "take the longest rising stretch" -- is not used because it would be wrong:
        # from 39% to 75% of the MVC the standard deviation RISES tenfold, so that stretch is
        # monotonic and would swallow the rising edge of the peak, inflating the exponent. What
        # sets the low range apart is not rising or falling; it is the local exponent being of
        # the order of 1 instead of 3.
        baixos = [p for p in pontos if p[0] < 50.0]
        if len(baixos) >= 3:
            xs2 = [math.log10(m) for m, d, _, _, _ in baixos]
            ys2 = [math.log10(d) for m, d, _, _, _ in baixos]
            b2, se2, r22 = reta(xs2, ys2)
            print()
            print('FIT RESTRICTED to the range below 50%% of the CVM (%s):'
                  % ' -> '.join(p[4] for p in baixos))
            print('   slope k = %.3f +- %.3f   (r2 = %.4f)' % (b2, se2, r22))
            print('   inside the gamma CI (0,62 to 0,80)?     %s'
                  % ('YES' if 0.62 <= b2 <= 0.80 else 'NO'))
            print('   inside the Poisson CI (0,16 to 0,64)?   %s'
                  % ('YES' if 0.16 <= b2 <= 0.64 else 'NO'))
            print()
            print('   These are %d points. A slope over three points is not a result by itself:'
                  % len(baixos))
            print('   three points almost always fall close to a line, and two always do. What')
            print('   counts here is the error bar, and it is honest only because each point')
            print('   has three seeds.')

            # The error bar above measures the spread between seeds, NOT the dependence on the
            # window. And the restricted slope depends on the window: the standard deviation
            # grows with T when there is energy below 1/T, and grows more at low force, so the
            # long window flattens the slope. Without this table, the 28 s k would look like the
            # answer, and it is the answer for ONE window. The comparison with Watanabe needs the
            # window that they used.
            print()
            print('   The SAME restricted slope, with the analysis window varying:')
            print('   %8s %8s %8s %8s   %s' % ('window', 'k', '+-', 'r2', 'inside the CI of'))
            for T in tuple(JANELAS_S) + (28,):
                if T == 28:
                    ds = [p[1] for p in baixos]
                else:
                    ds = [janelas_nivel.get(p[4], {}).get(T) for p in baixos]
                if any(d is None for d in ds):
                    continue
                xs3 = [math.log10(p[0]) for p in baixos]
                ys3 = [math.log10(d) for d in ds]
                b3, se3, r23 = reta(xs3, ys3)
                gama = 0.62 <= b3 <= 0.80
                poi = 0.16 <= b3 <= 0.64
                ic = ('gamma and Poisson' if gama and poi else 'gamma' if gama
                      else 'Poisson' if poi else 'none')
                print('   %6d s %8.3f %8.3f %8.4f   %s' % (T, b3, se3, r23, ic))
            print()
            print('   Window bias per level, SD(28 s) / SD(4 s):')
            for p in baixos:
                d4 = janelas_nivel.get(p[4], {}).get(4)
                if d4:
                    print('      %-9s %.2fx' % (p[4], p[1] / d4))
            print('   If the bias falls with force, the long window flattens the slope; the table')
            print("   above measures it. The gamma/Poisson verdict depends on Watanabe's window.")
        elif len(pontos) >= 3:
            print()
            print('   (No restricted fit: there are only %d level(s) below 50%% of the CVM, and a'
                  % len(baixos))
            print('   fit needs three. Run the low-force levels.)')

    if linhas:
        with open(DESTINO, 'w', encoding='utf-8', newline='\n') as fh:
            fh.write('# Invariant 9, 30 s runs: torque mean and standard deviation (SD) per\n')
            if MOTOR == MOTOR_30S:
                fh.write('# run. Engine remoto-legacy-2b5-rng1-syn2-int1-strict1 (the manifest says\n')
                fh.write('# syn1, which is wrong). Reference CVM\n')
            else:
                fh.write('# run. Engine %s. Reference CVM\n' % MOTOR)
            fh.write('# %.4f N.m, inherited from the 6 s runs so that the two sets are\n'
                     % CVM)
            fh.write('# comparable. Preprocessing (Oliveira 2021 section 3.5): 4th-order\n')
            fh.write('# zero-phase Butterworth at 20 Hz, linear detrend ONLY for the SD,\n')
            fh.write('# normalized by the CVM.\n')
            fh.write('#\n')
            fh.write('# desvio_28s: window [1,29] s, which is the good measurement.\n')
            fh.write('# sub4_media, sub4_desvio, sub4_min, sub4_max: the SD in each of the seven\n')
            fh.write('# 4 s sub-windows inside the same run -- that is, the 6 s measurement\n')
            fh.write('# repeated seven times without changing the seed. The distance between\n')
            fh.write('# sub4_min and sub4_max is how far chance could move the short measurement.\n')
            fh.write('isi_ms\tordem\tsemente\tmedia_pct_cvm\tdesvio_28s\tsub4_media\t'
                     'sub4_desvio\tsub4_min\tsub4_max\tamostras\tfs_hz\n')
            for r in sorted(linhas):
                fh.write('%.2f\t%d\t%d\t%.4f\t%.5f\t%.5f\t%.5f\t%.5f\t%.5f\t%d\t%.1f\n' % r)
        print()
        print('%d runs written to %s' % (len(linhas), DESTINO))
