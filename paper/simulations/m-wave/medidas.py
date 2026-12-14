"""Recomputes each measure of sweep.csv from the outputs kept in runs/, and compares the two.

The definitions are those of ReMoto (remoto-core, Measure): a window over a series goes from FROM
to TO, inclusive; over spikes, from after FROM up to TO; the evoked response has its baseline at the
mean before the stimulus, its onset where the distance from the baseline reaches 5 % of the largest
distance in the window, its end at the first crossing of the baseline after that (both instants
linearly interpolated), its amplitude from the baseline to the peak of the first phase and the area
of that phase by trapezoids. With no spike file (no spike), units gives 0. sweep.csv has six
significant digits; the check accepts half a unit of the sixth.

Standard library only. Usage: python -I medidas.py
"""
import csv
import gzip
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
STIMULUS = 5.0
FRACTION = 0.05


def series(run, output):
    rows = gzip.decompress((run / "results" / output).read_bytes()).decode("ascii").splitlines()[1:]
    pairs = [line.split(",") for line in rows]
    return [float(a) for a, _ in pairs], [float(b) for _, b in pairs]


def spikes(run, output):
    path = run / "results" / output
    if not path.exists():
        return []
    rows = gzip.decompress(path.read_bytes()).decode("ascii").splitlines()[1:]
    return [(float(a), int(b)) for a, b in (line.split(",") for line in rows)]


def p2p(sig, a, b):
    vals = [v for t, v in zip(*sig) if a <= t <= b]
    return max(vals) - min(vals)


def units(spk, a, b):
    return len({u for t, u in spk if a < t <= b})


def response(sig, a, b, stimulus=STIMULUS):
    """latency, duration, amp, area of the first phase in the window; nan where Measure gives NaN."""
    t, v = sig
    nan = (math.nan,) * 4
    before = [x for tt, x in zip(t, v) if tt < stimulus]
    inside = [i for i, tt in enumerate(t) if a <= tt <= b]
    if not inside:
        return nan
    base = sum(before) / len(before) if before else v[inside[0]]
    largest = max(abs(v[i] - base) for i in inside)
    thr = FRACTION * largest
    if not largest > 0 or abs(v[inside[0]] - base) >= thr:
        return nan
    up = inside[0] + 1
    while abs(v[up] - base) < thr:
        up += 1
    below, above = abs(v[up - 1] - base), abs(v[up] - base)
    onset = t[up - 1] + (thr - below) / (above - below) * (t[up] - t[up - 1])
    sign = math.copysign(1, v[up] - base)
    peak, area = above, (thr + above) / 2 * (t[up] - onset)
    for j in range(up + 1, inside[-1] + 1):
        now, then = sign * (v[j] - base), sign * (v[j - 1] - base)
        if now <= 0:
            end = t[j - 1] + then / (then - now) * (t[j] - t[j - 1])
            area += then / 2 * (end - t[j - 1])
            return onset - stimulus, end - onset, peak, area
        peak = max(peak, now)
        area += (then + now) / 2 * (t[j] - t[j - 1])
    return onset - stimulus, math.nan, math.nan, math.nan


def measures(run):
    emg, raw = series(run, "emg-SOL.csv.gz"), series(run, "emg-bruto-SOL.csv.gz")
    mns, ia = spikes(run, "disparos-SOL.csv.gz"), spikes(run, "disparos-SOL-Ia.csv.gz")
    m, h = response(raw, 5, 25), response(raw, 25, 55)
    return {
        "M_p2p": p2p(emg, 7, 25), "H_p2p": p2p(emg, 25, 55),
        "M_units": units(mns, 7, 25), "H_units": units(mns, 25, 55), "Ia_SOL": units(ia, 5, 50),
        "M_p2p_bruto": p2p(raw, 7, 25), "H_p2p_bruto": p2p(raw, 25, 55),
        "M_amp": m[2], "M_area": m[3], "M_lat": m[0], "M_dur": m[1],
        "H_amp": h[2], "H_area": h[3], "H_lat": h[0], "H_dur": h[1],
    }


def same(text, value):
    if text == "" or text.lower() == "nan":
        return math.isnan(value)
    x = float(text)
    if x == 0:
        return value == 0
    digits = 6 - 1 - math.floor(math.log10(abs(x)))
    return abs(value - x) <= 0.5 * 10 ** -digits * (1 + 1e-9)


if __name__ == "__main__":
    with open(HERE / "sweep.csv", encoding="utf-8", newline="") as fh:
        table = list(csv.DictReader(fh))
    checked = 0
    for line in table:
        peak, seed = float(line["NERVE:CD_NERVE=PTN:PEAK"]), int(line["seed"])
        name = f"s{seed}-{peak:05.2f}mA"
        for key, value in measures(HERE / "runs" / name).items():
            if not same(line[key], value):
                raise SystemExit(f"{name}: {key} is {line[key]} in sweep.csv and {value!r} in the outputs")
            checked += 1
    print(f"{checked} measures from {len(table)} runs: sweep.csv is what the kept outputs give")
