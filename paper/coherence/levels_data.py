"""The coherence of the motor units of the triceps surae at 10, 30 and 50% MVC (issue #95), people against
ReMoto, in one JSON file.

Use: python levels_data.py RAW_FOLDER OUT.json RUNS_FOLDER
  RAW_FOLDER: a folder with the three Raw_*.zip of Hug et al. (2021), figshare 12126627 (CC BY 4.0),
    each extracted to a folder of its name (Raw_S1_to_S6/S1/...), the subject folders holding
    <code>_<level>_<muscle>.mat: the decompositions of the
    isometric plantar flexions at 10, 30 and 50% MVC, with MUPulses (the discharges of each unit, in
    samples counted from 1), fsamp and ref_signal (the force, not calibrated, the same in the three
    files of one level). <code> is a code of the subject in the names; it is not written out. The
    files of the standing heel raise (ToeNeutral, ToeIn) are not read.
  RUNS_FOLDER: paper/simulations/coherence/runs, with the runs level<LL>-one-tract-d00 (seed 1) and
    level<LL>-one-tract-d00-s<k> (seed k): projectfr-force-variability with the gamma command of
    Watanabe et al. (2013) for the level, one tract for the three muscles, no modulation; and, where
    they exist, level<LL>-per-muscle-own-d<XX>[-s<k>]: the same command in one tract per muscle, the
    rate of each tract modulated by a slow signal of its own (below 5 Hz) with an SD of XX% of the
    rate. The first go to "model" and "model_summary"; the others to "model_own" and
    "model_own_summary", by depth ("d02", "d05") and level.

The measure is that of coherence_data.py: cumulative_coherence of pyremoto, bins of 1 ms, Hann windows
of 1 s without overlap, 100 draws, seed 1; the mean coherence from 1 to 5 Hz (and 15-30 and 100-250 Hz),
and the spectrum from 0 to 60 Hz (one value per Hz) within each muscle.

People, per contraction (each file holds three; one force of S6 at 30% MVC holds four):
  - the contractions: the force low-passed at 1 Hz (4th order, zero phase) is above rest plus half its
    height for 10 s or more, rest being the median of the whole force and the height its 99th
    percentile minus rest; the window is the 10 s centred on the middle of each contraction, inside the
    plateau at the three levels (the rises take about 5 s and the plateaus 15 to 20 s);
  - the units: those of the window that discharge at least once in each of its ten seconds;
  - within a muscle: all those units, half in each group; between two muscles recorded together:
    half the units of the smaller muscle in each group, and within each muscle at that same number;
  - the force: low-passed at 25 Hz, detrended, its SD in % MVC taking the mean of the window above
    rest as the level of the file name (the force is not calibrated);
  - the median rate and the median CV of the intervals of the units (discharge_statistics).
  A subject's value is the mean over its contractions; the summary is the median over subjects.
ReMoto, per run, from 6 to 16 s as in coherence_data.py: all the units, and the median number of units
per group of the people in that muscle and level; the torque in % of the MVC of the model.
Needs pyremoto 0.5.0 (PYTHONPATH=remoto/python/src) and SciPy.
"""
import glob
import json
import os
import re
import sys

import numpy as np
from scipy import signal
from scipy.io import loadmat

from pyremoto import Run, cumulative_coherence, discharge_statistics, steady

LEVELS = (10, 30, 50)
MUSCLES = {"SOL": "SOL", "GM": "MG", "GL": "LG"}     # name in the files of the people -> name in ReMoto
PAIRS = (("SOL", "GM"), ("SOL", "GL"), ("GM", "GL"))
BANDS = {"1-5": (1, 5), "15-30": (15, 30), "100-250": (100, 250)}
DRAWS, SEED = 100, 1
WINDOW_S = 10.0
MODEL_WINDOW = (6000.0, 16000.0)
MVC_NM = 180.40            # the MVC torque of the model, as in coherence_data.py
SEEDS = (1, 2, 3, 4)
SPECTRUM_HZ = 60
OWN_DEPTHS = ("d02", "d05")


def bands(c):
    return {k: round(c.mean(*b), 4) for k, b in BANDS.items()}


def spectrum(c):
    return [round(float(v), 4) for v in c.coherence[:SPECTRUM_HZ + 1]]


def units_of(mupulses):
    """The trains of a MUPulses read with squeeze_me: a file of one unit gives that unit's vector."""
    if mupulses.dtype != object:
        return [np.atleast_1d(mupulses).astype(float)]
    return [np.atleast_1d(u).astype(float) for u in mupulses]


def contractions(force, fs):
    """(start, end) in s of each contraction, rest and height of the force (see the docstring)."""
    b, a = signal.butter(4, 1.0 / (fs / 2.0))
    f = signal.filtfilt(b, a, force)
    rest = float(np.median(f))
    height = float(np.percentile(f, 99)) - rest
    edges = np.flatnonzero(np.diff(np.r_[0, (f > rest + height / 2).astype(int), 0]))
    found = [(s / fs, e / fs) for s, e in zip(edges[::2], edges[1::2]) if (e - s) / fs >= WINDOW_S]
    return found, rest


def continuous(trains, a_ms, b_ms):
    """The trains, cut to the window, of the units with a discharge in each second of it."""
    out = []
    for t in trains:
        t = t[(t >= a_ms) & (t < b_ms)]
        if t.size and np.all(np.bincount(((t - a_ms) // 1000).astype(int), minlength=int(WINDOW_S)) > 0):
            out.append(t)
    return out


def human(root):
    records, fsamps = [], set()
    files = sorted(glob.glob(os.path.join(root, "Raw_*", "S*", "*.mat")))
    by_level = {}
    for f in files:
        m = re.match(r"(.+)_(\d+)_(SOL|GM|GLl|GL)\.mat$", os.path.basename(f))
        if not m or int(m.group(2)) not in LEVELS:
            continue
        subject = int(os.path.basename(os.path.dirname(f))[1:])
        by_level.setdefault((subject, int(m.group(2))), {})[m.group(3).replace("GLl", "GL")] = f
    for (subject, level), muscles in sorted(by_level.items()):
        data, force, fs = {}, None, None
        for muscle, f in muscles.items():
            d = loadmat(f, variable_names=["MUPulses", "fsamp", "ref_signal"], squeeze_me=True)
            fs = float(d["fsamp"])
            fsamps.add(fs)
            r = np.asarray(d["ref_signal"], dtype=float).ravel()
            if force is not None and not np.array_equal(r, force):
                raise SystemExit(f"S{subject} at {level}%: the force differs between the muscles")
            force = r
            data[muscle] = [(u - 1.0) / fs * 1000.0 for u in units_of(d["MUPulses"])]
        found, rest = contractions(force, fs)
        times = np.arange(force.size) / fs * 1000.0
        for k, (s, e) in enumerate(found, start=1):
            a = ((s + e) / 2 - WINDOW_S / 2) * 1000.0
            b = a + WINDOW_S * 1000.0
            fl = steady((times, force), a, b)          # 25 Hz, detrended, as the torque of the model
            rec = {"subject": subject, "level": level, "contraction": k,
                   "window_s": [round(a / 1000, 3), round(b / 1000, 3)],
                   "force_sd_pct_mvc": round(fl.sd / (fl.mean - rest) * level, 4), "muscles": {}, "between": {}}
            kept = {m: continuous(t, a, b) for m, t in data.items()}
            for muscle, trains in kept.items():
                part = {"units_in_file": len(data[muscle]), "units": len(trains)}
                if len(trains) >= 1:
                    st = discharge_statistics(trains, a, b).summary()
                    part.update(median_rate_hz=round(st["rate_hz_median"], 3), isi_cv_median=round(st["isi_cv_median"], 4))
                if len(trains) >= 2:
                    c = cumulative_coherence(trains, a, b, draws=DRAWS, seed=SEED)
                    part.update(units_per_group=c.units, **bands(c), spectrum_0_60=spectrum(c))
                rec["muscles"][muscle] = part
            for x, y in PAIRS:
                if x in kept and y in kept:
                    n = min(len(kept[x]), len(kept[y])) // 2
                    if n >= 1:
                        rec["between"][f"{x}-{y}"] = {
                            "units_per_group": n,
                            "between": bands(cumulative_coherence(kept[x], a, b, other=kept[y], units=n, draws=DRAWS, seed=SEED)),
                            "within_" + x: bands(cumulative_coherence(kept[x], a, b, units=n, draws=DRAWS, seed=SEED)),
                            "within_" + y: bands(cumulative_coherence(kept[y], a, b, units=n, draws=DRAWS, seed=SEED))}
            records.append(rec)
    return records, sorted(fsamps)


def per_subject(records, level, get):
    """The mean over the contractions of each subject of the values get(record) that exist."""
    out = {}
    for r in records:
        if r["level"] != level:
            continue
        v = get(r)
        if v is not None:
            out.setdefault(r["subject"], []).append(v)
    return {s: float(np.mean(v)) for s, v in out.items()}


def median_spectrum(records, level, m):
    """Per Hz, the median over subjects of each subject's mean spectrum over its contractions."""
    out = {}
    for r in records:
        s = r["muscles"].get(m, {}).get("spectrum_0_60") if r["level"] == level else None
        if s is not None:
            out.setdefault(r["subject"], []).append(s)
    if not out:
        return None
    return [round(float(v), 4) for v in np.median([np.mean(v, axis=0) for v in out.values()], axis=0)]


def summary(records):
    out = {}
    for level in LEVELS:
        lv = {"muscles": {}, "between": {}}
        for m in MUSCLES:
            n = per_subject(records, level, lambda r: r["muscles"].get(m, {}).get("units_per_group"))
            c = per_subject(records, level, lambda r: r["muscles"].get(m, {}).get("1-5"))
            rate = per_subject(records, level, lambda r: r["muscles"].get(m, {}).get("median_rate_hz"))
            cv = per_subject(records, level, lambda r: r["muscles"].get(m, {}).get("isi_cv_median"))
            lv["muscles"][m] = {
                "subjects": len(c), "contractions": sum(1 for r in records if r["level"] == level and "1-5" in r["muscles"].get(m, {})),
                "units_per_group_median": int(np.median(list(n.values()))) if n else None,
                "units_per_group_range": [int(min(n.values())), int(max(n.values()))] if n else None,
                "coherence_1_5_median": round(float(np.median(list(c.values()))), 4) if c else None,
                "coherence_1_5_quartiles": [round(float(q), 4) for q in np.percentile(list(c.values()), [25, 75])] if c else None,
                "median_rate_hz": round(float(np.median(list(rate.values()))), 2) if rate else None,
                "isi_cv_median": round(float(np.median(list(cv.values()))), 4) if cv else None,
                "spectrum_0_60_median": median_spectrum(records, level, m)}
        for x, y in PAIRS:
            key = f"{x}-{y}"
            n = per_subject(records, level, lambda r: r["between"].get(key, {}).get("units_per_group"))
            got = {}
            for part in ("between", "within_" + x, "within_" + y):
                v = per_subject(records, level, lambda r: r["between"].get(key, {}).get(part, {}).get("1-5"))
                got[part] = round(float(np.median(list(v.values()))), 4) if v else None
            lv["between"][key] = {"subjects": len(n), "units_per_group_median": int(np.median(list(n.values()))) if n else None,
                                  "coherence_1_5_median": got}
        f = per_subject(records, level, lambda r: r["force_sd_pct_mvc"])
        lv["force_sd_pct_mvc_median"] = round(float(np.median(list(f.values()))), 4) if f else None
        lv["force_subjects"] = len(f)
        out[str(level)] = lv
    return out


def model(path, level_summary):
    run = Run(path)
    a, b = MODEL_WINDOW
    torque = steady(run.series("torque"), a, b)
    rec = {"run": os.path.basename(os.path.normpath(path)), "engine": run.manifest.get("engineVersion"),
           "seed": run.manifest.get("seed"), "scenario_sha256": run.manifest.get("scenarioSha256"),
           "torque": {"mean_pct_mvc": round(abs(torque.mean) / MVC_NM * 100, 3), "sd_pct_mvc": round(torque.sd / MVC_NM * 100, 4)},
           "muscles": {}, "between": {}}
    spikes = {m: run.spikes(f"disparos-{name}") for m, name in MUSCLES.items()}
    for m in MUSCLES:
        st = discharge_statistics(spikes[m], a, b).summary()
        allu = cumulative_coherence(spikes[m], a, b, draws=DRAWS, seed=SEED)
        part = {"active": int(st["active"]), "median_rate_hz": round(st["rate_hz_median"], 2),
                "isi_cv_median": round(st["isi_cv_median"], 4),
                "all_units": {"units_per_group": allu.units, **bands(allu), "spectrum_0_60": spectrum(allu)}}
        n = level_summary["muscles"][m]["units_per_group_median"]
        if n:
            c = cumulative_coherence(spikes[m], a, b, units=n, draws=DRAWS, seed=SEED)
            part["at_human_n"] = {"units_per_group": c.units, **bands(c), "spectrum_0_60": spectrum(c)}
        rec["muscles"][m] = part
    for x, y in PAIRS:
        key = f"{x}-{y}"
        n = level_summary["between"][key]["units_per_group_median"]
        if n:
            rec["between"][key] = {
                "units_per_group": n,
                "between": bands(cumulative_coherence(spikes[x], a, b, other=spikes[y], units=n, draws=DRAWS, seed=SEED)),
                "within_" + x: bands(cumulative_coherence(spikes[x], a, b, units=n, draws=DRAWS, seed=SEED)),
                "within_" + y: bands(cumulative_coherence(spikes[y], a, b, units=n, draws=DRAWS, seed=SEED))}
    return rec


def spread(values):
    v = [x for x in values if x is not None]
    return {"mean": round(float(np.mean(v)), 4), "min": round(float(min(v)), 4), "max": round(float(max(v)), 4), "n": len(v)} if v else None


def found_runs(runs, stem):
    """The run folders of a condition, seed 1 (no suffix) to seed 4 (-s4), that exist."""
    paths = [os.path.join(runs, stem + ("" if s == 1 else f"-s{s}")) for s in SEEDS]
    return [p for p in paths if os.path.isdir(p)]


def model_summary(recs):
    """The mean and the range over the seeds of each measure of model()."""
    summ = {"seeds": len(recs),
            "torque_mean_pct_mvc": spread([r["torque"]["mean_pct_mvc"] for r in recs]),
            "torque_sd_pct_mvc": spread([r["torque"]["sd_pct_mvc"] for r in recs]), "muscles": {}, "between": {}}
    for m in MUSCLES:
        summ["muscles"][m] = {
            "median_rate_hz": spread([r["muscles"][m]["median_rate_hz"] for r in recs]),
            "isi_cv_median": spread([r["muscles"][m]["isi_cv_median"] for r in recs]),
            "all_units_1_5": spread([r["muscles"][m]["all_units"]["1-5"] for r in recs]),
            "at_human_n_1_5": spread([r["muscles"][m].get("at_human_n", {}).get("1-5") for r in recs])}
    for x, y in PAIRS:
        key = f"{x}-{y}"
        summ["between"][key] = {part: spread([r["between"].get(key, {}).get(part, {}).get("1-5") for r in recs])
                                for part in ("between", "within_" + x, "within_" + y)}
    return summ


if __name__ == "__main__":
    raw, out, runs = sys.argv[1], sys.argv[2], sys.argv[3]
    records, fsamps = human(raw)
    people = summary(records)
    data = {"conditions": {"hug_sampling_hz_read": fsamps, "levels_pct_mvc": LEVELS, "window_s": WINDOW_S,
                           "model_window_ms": MODEL_WINDOW, "mvc_nm": MVC_NM, "draws": DRAWS, "seed": SEED,
                           "window": "1 s, Hann, no overlap", "bands_hz": BANDS, "spectrum_hz": [0, SPECTRUM_HZ],
                           "commands_2013": {"10": [95.0, 7], "30": [125.0, 4], "50": [155.0, 4]}},
            "human": records, "human_summary": people, "model": {}, "model_summary": {}}
    for level in LEVELS:
        recs = [model(p, people[str(level)]) for p in found_runs(runs, f"level{level:02d}-one-tract-d00")]
        data["model"][str(level)] = recs
        data["model_summary"][str(level)] = model_summary(recs)
    for depth in OWN_DEPTHS:
        for level in LEVELS:
            recs = [model(p, people[str(level)]) for p in found_runs(runs, f"level{level:02d}-per-muscle-own-{depth}")]
            if recs:
                data.setdefault("model_own", {}).setdefault(depth, {})[str(level)] = recs
                data.setdefault("model_own_summary", {}).setdefault(depth, {})[str(level)] = model_summary(recs)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    print("written", out, "| fsamp read:", fsamps, "| contractions:", len(records))
