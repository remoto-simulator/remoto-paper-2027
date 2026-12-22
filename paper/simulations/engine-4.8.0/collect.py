"""Tidy tables of the runs of release 4.8.0 on the step and on the seed, from the raw outputs in raw/.

Reads
- raw/fixa-s<seed>.txt: the output of `remoto converge` on the fixed-realization variant of the
  default scenario (five steps, from 0.05 to 0.003125 ms), one file per seed;
- raw/s24-passo-0.05/sweep.csv and raw/s24-passo-0.025*/sweep.csv: the output of `remoto sweep` on
  the stretch-reflex scenario, 5 s, one run per seed, with the default step and with half of it;
and writes fixed-realization.csv (seed, step, mean soleus force, soleus spikes, and the change from the
coarser step in %, as the tool prints it from the unrounded forces) and
seeds-and-step.csv (seed, step, mean soleus force). Standard library only.

Use: python -I collect.py
"""
import csv
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"


def number(s):
    return float(s.replace(".", "").replace(",", ".")) if "," in s else float(s)


def ladder(path):
    """The (step, force, spikes) of each step of one converge output."""
    text = path.read_text(encoding="utf-8", errors="replace")
    seed = int(re.search(r"seed (\d+)", text).group(1))
    rows = {}
    for coarse, fine, body in re.findall(r"^(\S+) -> (\S+)\n.*\n\s*SOL\s+(.*)$", text, flags=re.M):
        f1, f2, change, s1, _, s2 = body.split()
        f1, f2 = number(f1), number(f2)
        # the tool prints the modulus of the relative change, from the unrounded forces; the sign is that of f2 - f1
        change = number(change.strip("+%")) * (-1 if f2 < f1 else 1)
        rows.setdefault(float(coarse), (f1, int(s1), ""))
        rows[float(fine)] = (f2, int(s2), change)
    return seed, sorted(rows.items(), reverse=True)


def write(name, header, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows")


if __name__ == "__main__":
    rows = []
    for path in sorted(RAW.glob("fixa-s*.txt"), key=lambda p: int(re.search(r"s(\d+)", p.name).group(1))):
        seed, steps = ladder(path)
        rows += [(seed, step, force, spikes, change) for step, (force, spikes, change) in steps]
    if rows:
        write("fixed-realization.csv", ["seed", "step_ms", "sol_force_N", "sol_spikes", "change_from_coarser_step_percent"], rows)
    rows = []
    for folder in sorted(RAW.glob("s24-passo-*")):
        step = float(re.search(r"passo-([0-9.]+)", folder.name).group(1))
        with open(folder / "sweep.csv", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                rows.append((int(r["seed"]), step, float(r["sol_force"])))
    if rows:
        write("seeds-and-step.csv", ["seed", "step_ms", "sol_force_N"], sorted(rows, key=lambda r: (-r[1], r[0])))
