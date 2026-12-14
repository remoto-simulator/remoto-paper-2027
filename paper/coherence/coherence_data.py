"""The numbers of the coherence material of the paper (issue #95), in one JSON file.

Use: python coherence_data.py INTRACOH_FOLDER OUT.json BASE_RUN [DEPTH=RUN ...] [--inter HUG_FOLDER]
  INTRACOH_FOLDER: the .mat files of IntraCoH.zip of Hug et al. (2021), figshare 12126627.
  HUG_FOLDER: the folder with Inter_COH_GM-SOL, Inter_COH_GM-GL and Inter_COH_GL-SOL, each with the
    .mat files of the zip of that name, for the coherence between muscles.
  BASE_RUN: the run of projectfr-force-variability as published (constant command, depth 0).
  DEPTH=RUN: a run with one depth of the slow modulation of the tract (its scenario is in
    paper/simulations/coherence/scenarios), e.g. 0.10=folder.
  VARIANT:DEPTH=RUN: a run with one tract per muscle (likewise), VARIANT being
    split (no modulation), own (a slow signal of its own for each muscle) or same (one signal for
    the three), e.g. own:0.05=folder; they go to "model_per_muscle".
Needs pyremoto 0.5.0 (PYTHONPATH=remoto/python/src) and SciPy.
"""
import glob, json, os, re, sys
import numpy as np
from scipy.io import loadmat
from pyremoto import Run, cumulative_coherence, discharge_statistics, steady

FS_HUG = 2048.0            # assumed: the coherence files of the record do not give it
WINDOW = (6000.0, 16000.0) # the run: the last 10 s of 16
MVC_NM = 180.40            # the MVC torque of the model, issue #25 (Poisson axons at 250/s, 10 seeds)
BANDS = {"1-5": (1, 5), "15-30": (15, 30), "100-250": (100, 250)}
GRID = [2, 3, 4, 5, 6, 8, 10, 12, 16, 24, 32, 64, 128]
MUSCLES = {"SOL": "SOL", "GM": "MG", "GL": "LG"}   # name in the paper -> name in ReMoto
DRAWS, SEED = 100, 1


def bands(c):
    return {k: round(c.mean(*b), 4) for k, b in BANDS.items()}


def human(folder):
    out = []
    for f in sorted(glob.glob(os.path.join(folder, "*.mat"))):
        subject, muscle = os.path.basename(f).split("_cleaned")[0].split("_")
        b = loadmat(f)["firings_new"]
        trains = [np.nonzero(r)[0] / FS_HUG * 1000.0 for r in b]
        duration = b.shape[1] / FS_HUG * 1000.0
        plateau = cumulative_coherence(trains, 0, duration, draws=DRAWS, seed=SEED)
        first = cumulative_coherence(trains, 0, 10000, draws=DRAWS, seed=SEED)
        isi = np.concatenate([np.diff(t) for t in trains if t.size > 1])
        regularity = discharge_statistics(trains, 0, 10000).summary()
        out.append({"muscle": muscle, "subject": int(subject[1:]), "units": int(b.shape[0]),
                    "isi_cv_median_10s": round(regularity["isi_cv_median"], 4),
                    "units_per_group": plateau.units, "duration_s": round(duration / 1000, 2),
                    "median_rate_hz": round(1000.0 / float(np.median(isi)), 2),
                    "plateau": {"segments": plateau.segments, **bands(plateau)},
                    "first_10s": {"segments": first.segments, **bands(first)},
                    "spectrum_10s": [round(float(v), 4) for v in first.coherence[:61]]})
    return out


PAIRS = ("GM-SOL", "GM-GL", "GL-SOL")   # the files of Hug et al.: Inter_COH_<A>-<B>


def human_between(root):
    """Per pair and subject: the coherence between the two muscles and within each, first 10 s and
    whole recording. 'matched' uses the same n in all three (half the units of the smaller muscle),
    so that within and between compare at one size; 'min' takes all the units of the smaller muscle
    and as many from the other, the default between two sets."""
    out = []
    for pair in PAIRS:
        a_name, b_name = pair.split("-")
        folder = os.path.join(root, f"Inter_COH_{pair}")
        subjects = sorted({f.split("_")[0] for f in os.listdir(folder) if f.endswith(".mat")}, key=lambda s: int(s[1:]))
        for s in subjects:
            def load(m):
                b = loadmat(os.path.join(folder, f"{s}_{m}_cleaned_ToeNeutral.mat"))["firings_new"]
                return [np.nonzero(r)[0] / FS_HUG * 1000.0 for r in b], b.shape[1] / FS_HUG * 1000.0
            A, duration = load(a_name)
            B, _ = load(b_name)
            rec = {"pair": pair, "subject": int(s[1:]), "units": [len(A), len(B)], "duration_s": round(duration / 1000, 2)}
            n = min(len(A), len(B)) // 2
            for label, end in (("first_10s", 10000.0), ("whole", duration)):
                c = cumulative_coherence(A, 0, end, other=B, draws=DRAWS, seed=SEED)
                part = {"segments": c.segments, "min": {"units_per_group": c.units, **bands(c)}}
                if n >= 1:
                    part["matched"] = {"units_per_group": n,
                        "between": bands(cumulative_coherence(A, 0, end, other=B, units=n, draws=DRAWS, seed=SEED)),
                        "within_" + a_name: bands(cumulative_coherence(A, 0, end, units=n, draws=DRAWS, seed=SEED)),
                        "within_" + b_name: bands(cumulative_coherence(B, 0, end, units=n, draws=DRAWS, seed=SEED))}
                rec[label] = part
            out.append(rec)
    return out


def _has(run, name):
    return os.path.exists(os.path.join(run.path, "results", name + ".csv.gz")) or \
        os.path.exists(os.path.join(run.path, "results", name + ".csv"))


def model(path, human_n, pair_n=None):
    """human_n: the median number of units per group of the people, by muscle (paper name);
    pair_n: by pair, the median 'matched' and 'min' numbers of units of the people."""
    run = Run(path)
    a, b = WINDOW
    torque = steady(run.series("torque"), a, b)
    rec = {"run": os.path.basename(os.path.normpath(path)), "engine": run.manifest.get("engineVersion"),
           "seed": run.manifest.get("seed"), "scenario_sha256": run.manifest.get("scenarioSha256"),
           "torque": {"mean_nm": round(torque.mean, 3), "sd_nm": round(torque.sd, 4),
                      "mean_pct_mvc": round(abs(torque.mean) / MVC_NM * 100, 3),
                      "sd_pct_mvc": round(torque.sd / MVC_NM * 100, 4),
                      "cv_pct": round(torque.sd / abs(torque.mean) * 100, 3)},
           "muscles": {}, "between": {}}
    spikes = {}
    for paper, name in MUSCLES.items():
        spikes[paper] = run.spikes(f"disparos-{name}")
        stats = discharge_statistics(spikes[paper], a, b).summary()
        # the copies in paper/simulations keep only the spikes and the torque of each run
        force = steady(run.series(f"forca-{name}"), a, b) if _has(run, f"forca-{name}") else None
        allu = cumulative_coherence(spikes[paper], a, b, draws=DRAWS, seed=SEED)
        curve = []
        for n in [g for g in GRID if g <= allu.units] + [allu.units]:
            c = cumulative_coherence(spikes[paper], a, b, units=n, draws=DRAWS, seed=SEED)
            curve.append({"units_per_group": n, **bands(c)})
        at_n = cumulative_coherence(spikes[paper], a, b, units=human_n[paper], draws=DRAWS, seed=SEED)
        rec["muscles"][paper] = {"active": int(stats["active"]), "median_rate_hz": round(stats["rate_hz_median"], 2),
                                 "isi_cv_median": round(stats["isi_cv_median"], 4),
                                 "force_cv_pct": round(force.sd / abs(force.mean) * 100, 3) if force else None,
                                 "all_units": {"units_per_group": allu.units, "segments": allu.segments,
                                               "confidence_level": round(allu.confidence_level, 4), **bands(allu),
                                               "spectrum": [round(float(v), 4) for v in allu.coherence[:301]]},
                                 "curve": curve,
                                 "at_human_n": {"units_per_group": at_n.units, **bands(at_n),
                                                "spectrum": [round(float(v), 4) for v in at_n.coherence[:61]]}}
    for x, y in (("SOL", "GM"), ("SOL", "GL"), ("GM", "GL")):
        c = cumulative_coherence(spikes[x], a, b, other=spikes[y], draws=DRAWS, seed=SEED)
        rec["between"][f"{x}-{y}"] = {"units_per_group": c.units, **bands(c)}
        few = cumulative_coherence(spikes[x], a, b, other=spikes[y], units=4, draws=DRAWS, seed=SEED)
        rec["between"][f"{x}-{y}"]["4_units"] = bands(few)
    if pair_n:
        rec["pairs_at_human_n"] = {}
        for pair, ns in pair_n.items():
            x, y = pair.split("-")
            m = ns["matched"]
            rec["pairs_at_human_n"][pair] = {
                "matched": {"units_per_group": m,
                            "between": bands(cumulative_coherence(spikes[x], a, b, other=spikes[y], units=m, draws=DRAWS, seed=SEED)),
                            "within_" + x: bands(cumulative_coherence(spikes[x], a, b, units=m, draws=DRAWS, seed=SEED)),
                            "within_" + y: bands(cumulative_coherence(spikes[y], a, b, units=m, draws=DRAWS, seed=SEED))},
                "min": {"units_per_group": ns["min"],
                        **bands(cumulative_coherence(spikes[x], a, b, other=spikes[y], units=ns["min"], draws=DRAWS, seed=SEED))}}
    return rec


if __name__ == "__main__":
    args = sys.argv[1:]
    inter = None
    if "--inter" in args:
        i = args.index("--inter")
        inter = args[i + 1]
        del args[i:i + 2]
    folder, out, base = args[0], args[1], args[2]
    runs = {"0": base}
    per_muscle = {}
    for arg in args[3:]:
        d, p = arg.split("=", 1)
        if ":" in d:
            variant, depth = d.split(":")
            per_muscle.setdefault(variant, {})[str(float(depth))] = p
        else:
            runs[str(float(d))] = p
    data = {"conditions": {"hug_sampling_hz_assumed": FS_HUG, "window_ms": WINDOW, "mvc_nm": MVC_NM,
                           "draws": DRAWS, "seed": SEED, "window": "1 s, Hann, no overlap", "bands_hz": BANDS},
            "human": human(folder)}
    human_n = {m: int(np.median([h["units_per_group"] for h in data["human"] if h["muscle"] == m])) for m in MUSCLES}
    data["human_median_units_per_group"] = human_n
    pair_n = None
    if inter:
        data["human_between"] = human_between(inter)
        pair_n = {}
        for pair in PAIRS:
            rows = [h for h in data["human_between"] if h["pair"] == pair]
            pair_n[pair] = {"matched": int(np.median([h["first_10s"]["matched"]["units_per_group"] for h in rows if "matched" in h["first_10s"]])),
                            "min": int(np.median([h["first_10s"]["min"]["units_per_group"] for h in rows]))}
        data["human_between_median_units"] = pair_n
    data["model"] = {d: model(p, human_n, pair_n) for d, p in runs.items()}
    if per_muscle:
        data["model_per_muscle"] = {v: {d: model(p, human_n, pair_n) for d, p in runs_v.items()}
                                    for v, runs_v in per_muscle.items()}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    print("written", out)
