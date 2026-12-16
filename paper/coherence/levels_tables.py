"""Table and CSV of the coherence by level of isometric force (issue #95), from coherence_levels.json
(made by levels_data.py).

Writes, next to this script:
  table_coherence_levels.tex   a booktabs table* with \\label{tab:coherence-levels}, ready if the
                               authors want it in the manuscript (where, and whether, is theirs to say)
  results_coherence_levels.csv one row per level and muscle, with more columns than the table
  results_coherence_levels_between.csv  one row per level and pair of muscles: the coherence between
                               them and within each, at half the units of the smaller muscle per group
  results_coherence_levels_own.csv and results_coherence_levels_own_between.csv  the same rows for
                               the runs with a slow input of each muscle's own (model_own_summary, by
                               depth of the input), written only when coherence_levels.json has them

People: medians over subjects (a subject's value is the mean over its contractions). Model: the mean
over the seeds, and the range in the CSV. Standard library only.

Use: python -I levels_tables.py [coherence_levels.json]
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MUSCLES = ("SOL", "GM", "GL")
PAIRS = ("SOL-GM", "SOL-GL", "GM-GL")


def f(v, nd=2):
    return "--" if v is None else f"{v:.{nd}f}"


def mean(s):
    return None if s is None else s["mean"]


def rows(data):
    out = []
    for level in map(str, data["conditions"]["levels_pct_mvc"]):
        hp, ms = data["human_summary"][level], data["model_summary"][level]
        for m in MUSCLES:
            h, mm = hp["muscles"][m], ms["muscles"][m]
            out.append({
                "level_pct_mvc": int(level), "muscle": m,
                "people_subjects": h["subjects"], "people_contractions": h["contractions"],
                "people_units_per_group_median": h["units_per_group_median"],
                "people_units_per_group_range": "" if h["units_per_group_range"] is None else "-".join(map(str, h["units_per_group_range"])),
                "people_coherence_1_5_median": h["coherence_1_5_median"],
                "people_coherence_1_5_q1": None if h["coherence_1_5_quartiles"] is None else h["coherence_1_5_quartiles"][0],
                "people_coherence_1_5_q3": None if h["coherence_1_5_quartiles"] is None else h["coherence_1_5_quartiles"][1],
                "people_rate_hz": h["median_rate_hz"], "people_isi_cv": h["isi_cv_median"],
                "people_force_sd_pct_mvc": hp["force_sd_pct_mvc_median"], "people_force_subjects": hp["force_subjects"],
                "model_seeds": ms["seeds"],
                "model_torque_mean_pct_mvc": mean(ms["torque_mean_pct_mvc"]),
                "model_torque_sd_pct_mvc": mean(ms["torque_sd_pct_mvc"]),
                "model_torque_sd_min": None if ms["torque_sd_pct_mvc"] is None else ms["torque_sd_pct_mvc"]["min"],
                "model_torque_sd_max": None if ms["torque_sd_pct_mvc"] is None else ms["torque_sd_pct_mvc"]["max"],
                "model_coherence_at_people_n": mean(mm["at_human_n_1_5"]),
                "model_coherence_at_people_n_min": None if mm["at_human_n_1_5"] is None else mm["at_human_n_1_5"]["min"],
                "model_coherence_at_people_n_max": None if mm["at_human_n_1_5"] is None else mm["at_human_n_1_5"]["max"],
                "model_coherence_all_units": mean(mm["all_units_1_5"]),
                "model_rate_hz": mean(mm["median_rate_hz"]), "model_isi_cv": mean(mm["isi_cv_median"]),
            })
    return out


def between_rows(data):
    out = []
    for level in map(str, data["conditions"]["levels_pct_mvc"]):
        for p in PAIRS:
            a, b = p.split("-")
            h, mm = data["human_summary"][level]["between"][p], data["model_summary"][level]["between"][p]
            hc = h["coherence_1_5_median"]
            out.append({"level_pct_mvc": int(level), "pair": p, "muscle_a": a, "muscle_b": b,
                        "people_subjects": h["subjects"], "units_per_group_median": h["units_per_group_median"],
                        "people_between": hc["between"], "people_within_a": hc["within_" + a],
                        "people_within_b": hc["within_" + b],
                        "model_between": mean(mm["between"]), "model_within_a": mean(mm["within_" + a]),
                        "model_within_b": mean(mm["within_" + b])})
    return out


def span(s, key):
    return None if s is None else s[key]


def own_rows(data):
    """One row per depth of the own slow input, level and muscle: the mean and the range over the seeds."""
    out = []
    for depth, by_level in data.get("model_own_summary", {}).items():
        for level, ms in by_level.items():
            for m in MUSCLES:
                mm = ms["muscles"][m]
                out.append({
                    "depth": depth, "level_pct_mvc": int(level), "muscle": m, "model_seeds": ms["seeds"],
                    "model_torque_sd_pct_mvc": mean(ms["torque_sd_pct_mvc"]),
                    "model_torque_sd_min": span(ms["torque_sd_pct_mvc"], "min"),
                    "model_torque_sd_max": span(ms["torque_sd_pct_mvc"], "max"),
                    "model_coherence_at_people_n": mean(mm["at_human_n_1_5"]),
                    "model_coherence_at_people_n_min": span(mm["at_human_n_1_5"], "min"),
                    "model_coherence_at_people_n_max": span(mm["at_human_n_1_5"], "max"),
                    "model_coherence_all_units": mean(mm["all_units_1_5"]),
                    "model_rate_hz": mean(mm["median_rate_hz"]), "model_isi_cv": mean(mm["isi_cv_median"])})
    return out


def own_between_rows(data):
    out = []
    for depth, by_level in data.get("model_own_summary", {}).items():
        for level, ms in by_level.items():
            for p in PAIRS:
                a, b = p.split("-")
                mm = ms["between"][p]
                out.append({"depth": depth, "level_pct_mvc": int(level), "pair": p, "muscle_a": a, "muscle_b": b,
                            "model_seeds": ms["seeds"],
                            "model_between": mean(mm["between"]),
                            "model_between_min": span(mm["between"], "min"),
                            "model_between_max": span(mm["between"], "max"),
                            "model_within_a": mean(mm["within_" + a]), "model_within_b": mean(mm["within_" + b])})
    return out


def write_csv(name, rs):
    with open(HERE / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rs[0]))
        w.writeheader()
        w.writerows(rs)


def table(data, rs):
    lines = [
        "% Written by levels_tables.py from coherence_levels.json: do not edit by hand.",
        "\\begin{table*}[t]",
        "\\caption{Coherence of the discharges of motor units and fluctuation of the force at three levels of "
        "isometric plantar flexion, in people and in the scenario of force variability with the command of each "
        "level. Coherence: mean from 1 to 5\\,Hz between the cumulative spike trains of two groups of units of one "
        "muscle; people, all the units that discharge in each second of the 10\\,s window, half in each group "
        "(median units per group in parentheses); model, that same number of units per group, and all the units "
        "of the muscle. People: medians over the subjects of \\citet{Hug2021} with at least two such units, "
        "each subject the mean over its contractions; force SD with the force taken as the level of the file name "
        "(the force is not calibrated). Model: 16\\,s runs, 6 to 16\\,s analyzed, the gamma command of "
        "\\citet{Watanabe2013} for the level, one tract for the three muscles and no slow input; the mean over "
        "four seeds. Coherence of independent trains: 0.10 on average}\\label{tab:coherence-levels}",
        "\\small",
        "\\begin{tabular}{@{}rlrrrrrrrr@{}}",
        "\\toprule",
        " & & \\multicolumn{2}{c}{Force SD (\\% MVC)} & \\multicolumn{3}{c}{Coherence, 1--5\\,Hz} & "
        "\\multicolumn{2}{c}{Rate (Hz)} & \\\\",
        "\\cmidrule(lr){3-4}\\cmidrule(lr){5-7}\\cmidrule(lr){8-9}",
        "Level & Muscle & People & Model & People & Model & Model, all & People & Model & Subjects \\\\",
        "\\midrule",
    ]
    for i, r in enumerate(rs):
        first = r["muscle"] == MUSCLES[0]
        if first and i:
            lines.append("\\addlinespace")
        n = r["people_units_per_group_median"]
        lines.append(" & ".join([
            f"{r['level_pct_mvc']}\\%" if first else "",
            r["muscle"],
            f(r["people_force_sd_pct_mvc"]) if first else "",
            f(r["model_torque_sd_pct_mvc"]) if first else "",
            "--" if r["people_coherence_1_5_median"] is None else f"{f(r['people_coherence_1_5_median'])} ({n})",
            f(r["model_coherence_at_people_n"]),
            f(r["model_coherence_all_units"]),
            f(r["people_rate_hz"], 1), f(r["model_rate_hz"], 1),
            str(r["people_subjects"])]) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table*}", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "coherence_levels.json"
    data = json.loads(src.read_text(encoding="utf-8"))
    rs = rows(data)
    with open(HERE / "results_coherence_levels.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rs[0]))
        w.writeheader()
        w.writerows(rs)
    bs = between_rows(data)
    with open(HERE / "results_coherence_levels_between.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(bs[0]))
        w.writeheader()
        w.writerows(bs)
    (HERE / "table_coherence_levels.tex").write_text(table(data, rs), encoding="utf-8")
    print("written table_coherence_levels.tex, results_coherence_levels.csv, results_coherence_levels_between.csv")
    os_, ob = own_rows(data), own_between_rows(data)
    if os_:
        write_csv("results_coherence_levels_own.csv", os_)
        write_csv("results_coherence_levels_own_between.csv", ob)
        print("written results_coherence_levels_own.csv, results_coherence_levels_own_between.csv")
