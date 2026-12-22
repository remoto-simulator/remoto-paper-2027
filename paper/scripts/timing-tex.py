"""Writes, in LaTeX, the table of the measured computing times of Section S35 of the supplement.

Reads paper/simulations/timing/timings.csv (one row per run, written by collect.py of that folder)
and prints the rows of the table, in the order in which the runs were made. Standard library only.

Use: python -I paper/scripts/timing-tex.py paper/simulations/timing/timings.csv > <file.tex>
"""
import csv
import io
import sys

CASE = {"hm": "H reflex", "pool": "Pool of 100"}


def tex(s):
    for a, b in (("&", "\\&"), ("%", "\\%"), ("_", "\\_")):
        s = s.replace(a, b)
    return s


if __name__ == "__main__":
    with io.open(sys.argv[1], encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    last = None
    for r in rows:
        if last is not None and r["case"] != last:
            print("\\midrule")
        last = r["case"]
        program = r["program"].replace("ReMoto in Fortran (projectFR 695f370)", "Fortran").replace(" (NEURON 8.2.7)", "")
        cpu = float(r["cpu_user_s"]) + float(r["cpu_system_s"])
        per = r["wall_per_simulation_s"] if r["case"] == "hm" else r["wall_per_simulated_s"]
        cells = [CASE[r["case"]], tex(program + ", " + r["condition"].replace(";", ",")), r["start"], f"{float(r['wall_s']):.0f}",
                 f"{cpu:.0f}", r["peak_rss_MB"], r.get("windows_cpu_percent", "") or "--", per]
        print(" & ".join(cells) + " \\\\")
    print(f"% {len(rows)} runs", file=sys.stderr)
