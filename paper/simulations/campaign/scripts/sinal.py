# -*- coding: utf-8 -*-
"""Torque preprocessing as in the dissertation of Oliveira (2021), section 3.5:
4th-order zero-phase low-pass Butterworth at 20 Hz, discarding the first and the last second,
linear detrend before the standard deviation, and Welch spectrum with a Hamming window and 50%
overlap. No numpy: everything in pure Python."""
import cmath
import gzip
import math


def biquad_lp(fc, fs, q):
    """Second-order low-pass section by bilinear transform with frequency prewarping."""
    w = math.tan(math.pi * fc / fs)
    w2 = w * w
    d = 1 + w / q + w2
    return ([w2 / d, 2 * w2 / d, w2 / d], [1.0, 2 * (w2 - 1) / d, (1 - w / q + w2) / d])


def lfilter(b, a, x):
    y = [0.0] * len(x)
    x1 = x2 = y1 = y2 = 0.0
    for i, xi in enumerate(x):
        yi = b[0] * xi + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2
        y[i] = yi
        x2, x1 = x1, xi
        y2, y1 = y1, yi
    return y


def butter4_zerophase(x, fc, fs):
    """4th order = two sections with the Butterworth Q values; zero phase = forward and backward."""
    secoes = [biquad_lp(fc, fs, 0.54119610), biquad_lp(fc, fs, 1.30656296)]
    y = list(x)
    for b, a in secoes:
        y = lfilter(b, a, y)
        y = lfilter(b, a, y[::-1])[::-1]
    return y


def detrend(x):
    n = len(x)
    if n < 2:
        return list(x)
    sx = (n - 1) / 2.0
    sxx = sum((i - sx) ** 2 for i in range(n))
    my = sum(x) / n
    sxy = sum((i - sx) * (xi - my) for i, xi in enumerate(x))
    m = sxy / sxx if sxx else 0.0
    return [xi - my - m * (i - sx) for i, xi in enumerate(x)]


def mean_sd(x):
    n = len(x)
    m = sum(x) / n
    v = sum((xi - m) ** 2 for xi in x) / (n - 1)
    return m, math.sqrt(v)


def fft(a):
    n = len(a)
    if n == 1:
        return list(a)
    if n & (n - 1):
        raise ValueError('length must be a power of 2')
    par = fft(a[0::2])
    imp = fft(a[1::2])
    out = [0j] * n
    for k in range(n // 2):
        t = cmath.exp(-2j * math.pi * k / n) * imp[k]
        out[k] = par[k] + t
        out[k + n // 2] = par[k] - t
    return out


def welch_peak(x, fs, nseg=None):
    """Peak of the Welch spectrum (Hamming, 50% overlap). Returns (freq, psd)."""
    n = len(x)
    if nseg is None:
        nseg = 1 << int(math.floor(math.log2(max(8, n // 2))))
    if nseg > n:
        nseg = 1 << int(math.floor(math.log2(n)))
    passo = nseg // 2
    jan = [0.54 - 0.46 * math.cos(2 * math.pi * i / (nseg - 1)) for i in range(nseg)]
    u = sum(w * w for w in jan) / nseg
    acum = [0.0] * (nseg // 2 + 1)
    nsegs = 0
    i = 0
    while i + nseg <= n:
        seg = x[i:i + nseg]
        m = sum(seg) / nseg
        esp = fft([(seg[j] - m) * jan[j] for j in range(nseg)])
        for k in range(len(acum)):
            acum[k] += abs(esp[k]) ** 2
        nsegs += 1
        i += passo
    if not nsegs:
        return None, None
    psd = [v / (nsegs * fs * nseg * u) for v in acum]
    freqs = [k * fs / nseg for k in range(len(psd))]
    # skip the DC component
    kmax = max(range(1, len(psd)), key=lambda k: psd[k])
    return freqs[kmax], psd[kmax]


def le_serie(caminho):
    """Reads a ReMoto CSV.gz and returns (times, values) of the first data column."""
    abre = gzip.open if caminho.endswith('.gz') else open
    with abre(caminho, 'rb') as fh:
        linhas = fh.read().decode('utf-8').splitlines()
    t, v = [], []
    cabecalho_visto = False
    for ln in linhas:
        if not ln or ln.startswith('#'):
            continue
        campos = ln.split(',')
        try:
            a = float(campos[0])
            b = float(campos[1])
        except (ValueError, IndexError):
            cabecalho_visto = True
            continue
        t.append(a)
        v.append(b)
    del cabecalho_visto
    return t, v


def janela(t, v, a, b):
    return [vi for ti, vi in zip(t, v) if a <= ti <= b]
