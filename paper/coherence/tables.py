"""Tables of the coherence section, written from coherence.json (made by coherence_data.py).

Writes, next to this script:
  table_coherence.tex   the table of the manuscript (booktabs, table*), \\label{tab:coherence}
  results_coherence.csv one row per condition, with more columns than the table

Every number of the table comes from coherence.json: rerun this after coherence_data.py.
Standard library only.

Use: python -I tables.py [coherence.json]
"""
import csv
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAIRS = ("GM-SOL", "GM-GL", "GL-SOL")
MUSCLES = ("SOL", "GM", "GL")
# Watanabe et al. (2013), the level whose mean torque (46.6% MVC) is closest to the model's
WATANABE = {"mean_pct_mvc": 46.6, "sd_pct_mvc": 0.46, "sd_sd_pct_mvc": 0.18, "subjects": 11}


def median(values):
    return statistics.median(values) if values else None


def within_mean(m, pair):
    a, b = pair.split("-")
    return (m["within_" + a]["1-5"] + m["within_" + b]["1-5"]) / 2


def people(data):
    row = {"group": "people", "condition": "People", "depth_pct": None,
           "torque_mean_pct_mvc": WATANABE["mean_pct_mvc"], "torque_sd_pct_mvc": WATANABE["sd_pct_mvc"],
           "torque_sd_sd_pct_mvc": WATANABE["sd_sd_pct_mvc"]}
    for m in MUSCLES:
        recs = [h for h in data["human"] if h["muscle"] == m]
        row[f"within_{m}_n"] = data["human_median_units_per_group"][m]
        row[f"within_{m}"] = median([h["first_10s"]["1-5"] for h in recs])
        row[f"within_{m}_min"] = min(h["first_10s"]["1-5"] for h in recs)
        row[f"within_{m}_max"] = max(h["first_10s"]["1-5"] for h in recs)
        row[f"isi_cv_{m}"] = median([h["isi_cv_median_10s"] for h in recs])
        row[f"rate_{m}"] = median([h["median_rate_hz"] for h in recs])
        row[f"subjects_{m}"] = len(recs)
    for p in PAIRS:
        cases = [h["first_10s"]["matched"] for h in data["human_between"]
                 if h["pair"] == p and h["first_10s"].get("matched")]
        row[f"between_{p}_n"] = data["human_between_median_units"][p]["matched"]
        row[f"between_{p}"] = median([c["between"]["1-5"] for c in cases])
        row[f"within_matched_{p}"] = median([within_mean(c, p) for c in cases])
        row[f"cases_{p}"] = len(cases)
    cases = [(h["pair"], h["first_10s"]["matched"]) for h in data["human_between"] if h["first_10s"].get("matched")]
    row["between_below_both_within"] = sum(
        1 for p, c in cases
        if c["between"]["1-5"] < min(c["within_" + p.split("-")[0]]["1-5"], c["within_" + p.split("-")[1]]["1-5"]))
    row["between_cases"] = len(cases)
    return row


def model_row(rec, group, condition, depth):
    t = rec["torque"]
    row = {"group": group, "condition": condition, "depth_pct": depth,
           "torque_mean_pct_mvc": t["mean_pct_mvc"], "torque_sd_pct_mvc": t["sd_pct_mvc"], "run": rec["run"],
           "engine": rec["engine"], "seed": rec["seed"], "scenario_sha256": rec["scenario_sha256"]}
    for m in MUSCLES:
        mu = rec["muscles"][m]
        row[f"within_{m}_n"] = mu["at_human_n"]["units_per_group"]
        row[f"within_{m}"] = mu["at_human_n"]["1-5"]
        row[f"within_{m}_all_n"] = mu["all_units"]["units_per_group"]
        row[f"within_{m}_all"] = mu["all_units"]["1-5"]
        row[f"isi_cv_{m}"] = mu["isi_cv_median"]
        row[f"rate_{m}"] = mu["median_rate_hz"]
        row[f"active_{m}"] = mu["active"]
    for p, v in rec["pairs_at_human_n"].items():
        row[f"between_{p}_n"] = v["matched"]["units_per_group"]
        row[f"between_{p}"] = v["matched"]["between"]["1-5"]
        row[f"within_matched_{p}"] = within_mean(v["matched"], p)
    for p, v in rec["between"].items():
        row[f"between_all_{p}_n"] = v["units_per_group"]
        row[f"between_all_{p}"] = v["1-5"]
    return row


def rows(data):
    out = [people(data)]
    for d in sorted(data["model"], key=float):
        cond = "One tract, as published" if float(d) == 0 else "One tract, common slow input"
        out.append(model_row(data["model"][d], "one_tract", cond, round(float(d) * 100)))
    pm = data.get("model_per_muscle", {})
    labels = {"split": "One tract per muscle, no slow input", "own": "One tract per muscle, own slow input",
              "same": "One tract per muscle, same slow input"}
    for variant in ("split", "own", "same"):
        for d in sorted(pm.get(variant, {}), key=float):
            out.append(model_row(pm[variant][d], f"per_muscle_{variant}", labels[variant], round(float(d) * 100)))
    return out


def f2(x):
    return "--" if x is None else f"{x:.2f}"


def tex(table, data):
    n = data["human_median_units_per_group"]
    pn = {p: data["human_between_median_units"][p]["matched"] for p in PAIRS}
    lines = [
        "% Written by tables.py from coherence.json: do not edit by hand.",
        "\\begin{table*}[t]",
        "\\caption{Coherence of the discharges of motor units and fluctuation of the torque, in people and in the"
        " scenario of force variability (Section~\\ref{sec:variability}) with its descending command in four forms."
        " Coherence: mean from 1 to 5\\,Hz of the coherence between the cumulative spike trains of two groups of units,"
        " each group with the median number of units of the people (in parentheses). Within: two groups of one muscle."
        " Between: one group of each muscle of the pair, with as many units as half those of the smaller muscle, and"
        " in parentheses the mean coherence within the two muscles at that size. People: medians of the first 10\\,s of"
        " the subjects of \\citet{Hug2021} (standing heel raise); torque, mean and SD across 11 subjects of"
        " \\citet{Watanabe2013} at the level whose mean torque was closest to the model's. Model: one run each"
        " (16\\,s, seed 1, the last 10\\,s analyzed); depth, the standard deviation of the slow signal as a"
        " percentage of the mean rate of the tract. Coherence of independent trains: 0.10 on average}"
        "\\label{tab:coherence}",
        "\\small",
        "\\begin{tabular}{@{}lrrrrrrrrr@{}}",
        "\\toprule",
        " & & \\multicolumn{2}{c}{Torque (\\% MVC)} & \\multicolumn{3}{c}{Within} & \\multicolumn{3}{c}{Between} \\\\",
        "\\cmidrule(lr){3-4}\\cmidrule(lr){5-7}\\cmidrule(l){8-10}",
        f"Command & Depth & Mean & SD & SOL ({n['SOL']}) & GM ({n['GM']}) & GL ({n['GL']})"
        f" & GM--SOL ({pn['GM-SOL']}) & GM--GL ({pn['GM-GL']}) & GL--SOL ({pn['GL-SOL']}) \\\\",
        "\\midrule",
    ]
    group = None
    heads = {"one_tract": "One tract for the three muscles", "per_muscle_split": "One tract per muscle",
             "per_muscle_own": None, "per_muscle_same": None}
    sub = {"one_tract": lambda r: "As published" if r["depth_pct"] == 0 else "Common slow input",
           "per_muscle_split": lambda r: "No slow input", "per_muscle_own": lambda r: "Own slow input",
           "per_muscle_same": lambda r: "Same slow input"}
    for r in table:
        if r["group"] == "people":
            sd = f"{r['torque_sd_pct_mvc']:.2f} $\\pm$ {r['torque_sd_sd_pct_mvc']:.2f}"
            cells = ["People", "--", f"{r['torque_mean_pct_mvc']:.1f}", sd]
        else:
            if r["group"] != group and heads.get(r["group"]):
                lines.append("\\addlinespace")
                lines.append(f"\\multicolumn{{10}}{{@{{}}l}}{{\\emph{{{heads[r['group']]}}}}} \\\\")
            group = r["group"]
            cells = [f"\\quad {sub[r['group']](r)}", f"{r['depth_pct']}\\%",
                     f"{r['torque_mean_pct_mvc']:.1f}", f"{r['torque_sd_pct_mvc']:.2f}"]
        cells += [f2(r[f"within_{m}"]) for m in MUSCLES]
        cells += [f"{f2(r[f'between_{p}'])} ({f2(r[f'within_matched_{p}'])})" for p in PAIRS]
        lines.append(" & ".join(cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table*}", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "coherence.json"
    data = json.loads(src.read_text(encoding="utf-8"))
    table = rows(data)
    (HERE / "table_coherence.tex").write_text(tex(table, data), encoding="utf-8", newline="\n")
    cols = []
    for r in table:
        cols += [k for k in r if k not in cols]
    with open(HERE / "results_coherence.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in table:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    print(f"table_coherence.tex and results_coherence.csv: {len(table)} rows")
