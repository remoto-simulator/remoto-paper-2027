"""Index of the runs of the coherence section: writes runs.csv next to this script.

For each folder of runs/ it reads the manifest that ReMoto saved with the run and checks that the
config.json kept there is the scenario the manifest names (its SHA-256). Standard library only.

Use: python -I index.py
"""
import csv
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent

# what each run is, read from its name: [level<LL>-]<form>-d<depth>[-s<seed>]; without a level, the
# command is the published one (140 spikes/s, order 4: the 40% MVC command of 2013)
FORMS = {
    "one-tract": ("one tract", "common"),
    "per-muscle-split": ("one tract per muscle", "none"),
    "per-muscle-own": ("one tract per muscle", "own"),
    "per-muscle-same": ("one tract per muscle", "same"),
}
NAME = re.compile(r"^(?:level(?P<level>\d\d)-)?(?P<form>[a-z-]+)-d(?P<depth>\d\d)(?:-s(?P<seed>\d+))?$")
# the gamma commands of 2013 of the levels (COMMANDS_2013 of python/examples/force_variability.py)
LEVELS = {"10": "95 spikes/s, order 7", "30": "125 spikes/s, order 4", "50": "155 spikes/s, order 4"}


def describe(name):
    m = NAME.match(name)
    if not m or m["form"] not in FORMS:
        raise SystemExit(f"{name}: not a run name of this study")
    command, slow = FORMS[m["form"]]
    depth = int(m["depth"])
    if depth == 0:
        slow = "none"
    seed = int(m["seed"] or 1)
    if m["level"]:
        if m["level"] not in LEVELS:
            raise SystemExit(f"{name}: not a run name of this study")
        if m["form"] == "one-tract" and depth == 0:
            made = f"niveis.py, level {m['level']}, seed {seed}"
        elif m["form"] == "per-muscle-own" and depth in (2, 5):
            made = f"niveis_proprio.py, level {m['level']}, depth {depth / 100:.2f}, seed {seed}"
        else:
            raise SystemExit(f"{name}: not a run name of this study")
        command = f"{command}, {m['level']}% MVC command of 2013 ({LEVELS[m['level']]})"
    elif m["seed"]:
        made = f"sementes.py, seed {seed}"
    elif m["form"] == "one-tract":
        made = "public scenario projectfr-force-variability, unchanged" if depth == 0 else f"sentido.py, depth {depth / 100:.2f}"
    else:
        made = f"por_musculo.py {m['form'].split('-')[-1]}:{depth / 100:g}"
    return command, slow, depth, made


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seconds(a, b):
    f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    return round((f(b) - f(a)).total_seconds())


if __name__ == "__main__":
    rows = []
    for run in sorted(p for p in (HERE / "runs").iterdir() if p.is_dir()):
        name = run.name
        command, slow, depth, made = describe(name)
        man = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
        cfg = json.loads((run / "config.json").read_text(encoding="utf-8"))
        ok = sha256(run / "config.json") == man["scenarioSha256"]
        if not ok:
            raise SystemExit(f"{name}: config.json is not the scenario of the manifest")
        rows.append({
            "run": name, "command": command, "slow_input": slow, "depth_pct": depth, "made_with": made,
            "scenario_file": f"scenarios/{name}.json", "scenario_file_sha256": sha256(HERE / "scenarios" / f"{name}.json"),
            "config_sha256": man["scenarioSha256"], "scenario_name": man["scenarioName"],
            "engine": man["engineVersion"], "seed": man["seed"], "duration_ms": cfg.get("durationMs"),
            "outputs": sum(1 for line in (run / "outputs.sha256").read_text().splitlines() if line.strip()),
            "started_at": man["startedAt"], "run_s": seconds(man["startedAt"], man["finishedAt"]),
        })
    with open(HERE / "runs.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"runs.csv: {len(rows)} runs, every config.json matches its manifest")
