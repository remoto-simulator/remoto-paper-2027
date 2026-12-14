"""The main conditions of the coherence section across seeds: writes coherence_seeds.json.

Reads the runs of paper/simulations/coherence/runs (seed 1 is the run without suffix, seed k the run
with -sK), measures each with model() of coherence_data.py, at the group sizes of the people stored
in coherence.json, and summarizes each measure across the seeds (mean, SD, minimum, maximum).

Use: python -P seeds_data.py RUNS_FOLDER coherence.json OUT.json
     (PYTHONPATH with remoto/python/src)
"""
import json
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from coherence_data import model  # noqa: E402

CONDITIONS = ("one-tract-d00", "one-tract-d02", "one-tract-d05", "per-muscle-own-d02", "per-muscle-own-d05")
MUSCLES = ("SOL", "GM", "GL")
PAIRS = ("GM-SOL", "GM-GL", "GL-SOL")


def measures(rec):
    """The numbers of one run that the text and the tables use."""
    out = {"torque_mean_pct_mvc": rec["torque"]["mean_pct_mvc"], "torque_sd_pct_mvc": rec["torque"]["sd_pct_mvc"]}
    for m in MUSCLES:
        mu = rec["muscles"][m]
        out[f"within_{m}"] = mu["at_human_n"]["1-5"]
        out[f"within_all_{m}"] = mu["all_units"]["1-5"]
        out[f"units_per_group_all_{m}"] = mu["all_units"]["units_per_group"]
        out[f"isi_cv_{m}"] = mu["isi_cv_median"]
        out[f"rate_{m}"] = mu["median_rate_hz"]
    for p in PAIRS:
        v = rec["pairs_at_human_n"][p]["matched"]
        a, b = p.split("-")
        out[f"between_{p}"] = v["between"]["1-5"]
        out[f"within_matched_{p}"] = (v["within_" + a]["1-5"] + v["within_" + b]["1-5"]) / 2
        # the lower of the two within values: the between value is below both if it is below this
        out[f"within_matched_min_{p}"] = min(v["within_" + a]["1-5"], v["within_" + b]["1-5"])
    for p, v in rec["between"].items():
        out[f"between_all_{p}"] = v["1-5"]
        out[f"units_per_group_between_all_{p}"] = v["units_per_group"]
    return out


def summary(values):
    return {"mean": round(statistics.mean(values), 4),
            "sd": round(statistics.stdev(values), 4) if len(values) > 1 else None,
            "min": round(min(values), 4), "max": round(max(values), 4), "n": len(values)}


if __name__ == "__main__":
    runs, base, out = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")), Path(sys.argv[3])
    human_n = base["human_median_units_per_group"]
    pair_n = base["human_between_median_units"]
    data = {"conditions": {**base["conditions"],
                           "seeds": "seed k: run seed k; slow signals with the seeds of seed 1 plus 10(k-1)",
                           "human_n": human_n, "pair_n": pair_n},
            "runs": {}, "summary": {}}
    for cond in CONDITIONS:
        found = sorted(p for p in runs.iterdir() if re.fullmatch(re.escape(cond) + r"(-s\d+)?", p.name))
        per_seed = {}
        for p in found:
            rec = model(str(p), human_n, pair_n)
            per_seed[str(rec["seed"])] = {"run": p.name, "engine": rec["engine"],
                                          "scenario_sha256": rec["scenario_sha256"], **measures(rec)}
            print(cond, "seed", rec["seed"], "torque SD", rec["torque"]["sd_pct_mvc"])
        data["runs"][cond] = dict(sorted(per_seed.items(), key=lambda kv: int(kv[0])))
        keys = [k for k in next(iter(per_seed.values())) if k not in ("run", "engine", "scenario_sha256")]
        data["summary"][cond] = {k: summary([r[k] for r in per_seed.values()]) for k in keys}
    out.write_text(json.dumps(data, indent=1), encoding="utf-8")
    print("written", out)
