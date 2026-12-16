"""The measures of the ΔF study, from the outputs kept in runs/: writes medidas.json.

For each run (one per seed of scenarios/plano.csv), from results/disparos-TA.csv.gz and
results/torque.csv.gz:
- the torque: its peak and the largest distance of its means over 500 ms from the triangle of the
  protocol (0 to 20 % of the maximal torque in 10 s from 1 s, and back in 10 s), in % of the maximal
  torque of the model, 18.9717 N·m (the calibration of recruitment-ta-trapezoid, issue #94);
- the units: how many fired, how many have 10 spikes or more, and how many a ΔF;
- for each unit with 10 spikes or more, as OSF 3maut gives them for every unit: its recruitment
  and derecruitment thresholds (the torque at its first and at its last spike, in % of the maximal
  one) and its rates at recruitment, at derecruitment and at the peak, on the polynomial of degree
  5 of delta_f.py; and its ΔF, when it has one, by delta_f.py (the same recipe as delta_f of
  pyremoto, with its defaults: that polynomial and the criteria of Orssatto et al. 2021).
Then, over all the runs: the quartiles of ΔF over the units that have one and of the thresholds and
rates over the units with 10 spikes or more, the mean and SD of the median ΔF of each seed, and
Pearson's r of ΔF against the recruitment threshold.
Standard library only.

Use: python -I medidas.py
"""
import bisect
import csv
import gzip
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))   # python -I leaves the folder of the script out of the path
import delta_f as DF  # noqa: E402
MAXIMAL_TORQUE_NM = 18.9717


def plan():
    lines = (HERE / "scenarios" / "plano.csv").read_text(encoding="utf-8").splitlines()
    rows = [line for line in lines if line and not line.startswith("#")]
    return [int(r) for r in rows[1:]]


def read_csv(path):
    with gzip.open(path, "rt", encoding="utf-8", newline="") as fh:
        r = csv.reader(fh)
        header = next(r)
        return header, list(r)


def quartiles(v):
    v = sorted(v)
    if len(v) < 4:
        return [round(x, 4) for x in v]
    return [round(x, 4) for x in statistics.quantiles(v, n=4, method="inclusive")]


def target(t_ms):
    t = t_ms / 1000
    if t < 1 or t > 21:
        return 0.0
    return 2 * (t - 1) if t <= 11 else 2 * (21 - t)


def pearson(xs, ys):
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    return sxy / (sxx * syy) ** 0.5


def measure(seed):
    return measure_results(HERE / "runs" / f"s{seed}" / "results", seed)


def measure_results(res, seed):
    """The measures of one run from its results/ folder (also used on the batches of the variant)."""
    _, rows = read_csv(res / "torque.csv.gz")
    t = [float(a) for a, _ in rows]
    y = [100 * float(b) / MAXIMAL_TORQUE_NM for _, b in rows]
    acc = [0.0]
    for v in y:
        acc.append(acc[-1] + v)

    def mean(a, b):
        i, j = bisect.bisect_left(t, a), bisect.bisect_left(t, b)
        return (acc[j] - acc[i]) / (j - i)

    up = [mean(k * 100 - 250, k * 100 + 250) - target(k * 100) for k in range(15, 111)]
    down = [mean(k * 100 - 250, k * 100 + 250) - target(k * 100) for k in range(111, 206)]
    peak = max(range(len(y)), key=lambda i: y[i])

    def torque_at(ms):
        i = bisect.bisect_left(t, ms)
        return y[min(i, len(y) - 1)]

    _, spikes = read_csv(res / "disparos-TA.csv.gz")
    by_unit = {}
    for ms, unit in spikes:
        by_unit.setdefault(int(unit), []).append(float(ms))
    ids = sorted(by_unit)
    trains = [sorted(by_unit[i]) for i in ids]
    found = {r["indice"]: r for r in DF.delta_f(trains)}
    units = []
    for i, train in enumerate(trains):
        if len(train) < 10:
            continue
        s = DF.Suave(train)
        points = DF.pontos(s.inicio, s.fim, 10.0)
        r = found.get(i)
        units.append({"unit": ids[i], "delta_f": None if r is None else round(r["delta_f"], 6),
                      "pairs": 0 if r is None else len(r["pares"]),
                      "threshold_pct": round(torque_at(s.inicio), 4),
                      "derecruitment_threshold_pct": round(torque_at(s.fim), 4),
                      "rate_recruitment": round(s(s.inicio), 4), "rate_derecruitment": round(s(s.fim), 4),
                      "rate_peak": round(max(s(x) for x in points), 4)})
    with_df = [u["delta_f"] for u in units if u["delta_f"] is not None]
    return {
        "seed": seed,
        "torque_peak_pct": round(y[peak], 4), "torque_peak_ms": t[peak],
        "torque_from_triangle_up_pct": [round(min(up), 3), round(max(up), 3)],
        "torque_from_triangle_down_pct": [round(min(down), 3), round(max(down), 3)],
        "units_fired": len(trains), "units_10_spikes": len(units),
        "units_delta_f": len(with_df),
        "delta_f_median": round(statistics.median(with_df), 4) if with_df else None,
        "units": units,
    }


if __name__ == "__main__":
    runs = [measure(seed) for seed in plan()]
    pooled = [u for r in runs for u in r["units"]]
    paired = [u for u in pooled if u["delta_f"] is not None]
    medians = [r["delta_f_median"] for r in runs if r["delta_f_median"] is not None]
    out = {
        "scenario": "delta-f-ta-triangle", "method": "delta_f.py, defaults (polynomial of degree 5,"
        " lag 1000 ms, r >= 0.7, modulation > 0.5 spikes/s)",
        "all": {
            "units_10_spikes": len(pooled), "units_delta_f": len(paired),
            "delta_f_quartiles": quartiles([u["delta_f"] for u in paired]),
            "delta_f_mean": round(statistics.fmean(u["delta_f"] for u in paired), 4),
            "delta_f_sd": round(statistics.stdev(u["delta_f"] for u in paired), 4),
            "median_of_seed_medians": round(statistics.median(medians), 4),
            "mean_of_seed_medians": round(statistics.fmean(medians), 4),
            "sd_of_seed_medians": round(statistics.stdev(medians), 4) if len(medians) > 1 else None,
            "threshold_quartiles_pct": quartiles([u["threshold_pct"] for u in pooled]),
            "derecruitment_threshold_quartiles_pct": quartiles([u["derecruitment_threshold_pct"] for u in pooled]),
            "rate_recruitment_quartiles": quartiles([u["rate_recruitment"] for u in pooled]),
            "rate_derecruitment_quartiles": quartiles([u["rate_derecruitment"] for u in pooled]),
            "rate_peak_quartiles": quartiles([u["rate_peak"] for u in pooled]),
            "r_delta_f_threshold": round(pearson([u["threshold_pct"] for u in paired],
                                                 [u["delta_f"] for u in paired]), 4),
        },
        "runs": runs,
    }
    with open(HERE / "medidas.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    a = out["all"]
    print(f"{len(runs)} runs, {a['units_delta_f']} units with ΔF; ΔF quartiles {a['delta_f_quartiles']} spikes/s;"
          f" median of the seed medians {a['median_of_seed_medians']}; r(ΔF, threshold) {a['r_delta_f_threshold']}")
    for r in runs:
        print(f"  seed {r['seed']}: peak {r['torque_peak_pct']}% at {r['torque_peak_ms']} ms, up {r['torque_from_triangle_up_pct']},"
              f" down {r['torque_from_triangle_down_pct']}; {r['units_fired']} fired, {r['units_delta_f']} with ΔF,"
              f" median {r['delta_f_median']}")
