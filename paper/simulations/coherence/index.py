"""Index of the runs of the coherence section: writes runs.csv next to this script.

For each folder of runs/ it reads the manifest that ReMoto saved with the run and checks that the
config.json kept there is the scenario the manifest names (its SHA-256). Standard library only.

Use: python -I index.py
"""
import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent

# what each run is: command form, depth of the slow signal (SD as a % of the mean rate), how it was made
RUNS = {
    "one-tract-d00": ("one tract", "none", 0, "public scenario projectfr-force-variability, unchanged"),
    "one-tract-d01": ("one tract", "common", 1, "sentido.py, depth 0.01"),
    "one-tract-d02": ("one tract", "common", 2, "sentido.py, depth 0.02"),
    "one-tract-d05": ("one tract", "common", 5, "sentido.py, depth 0.05"),
    "one-tract-d10": ("one tract", "common", 10, "sentido.py, depth 0.10"),
    "per-muscle-split-d00": ("one tract per muscle", "none", 0, "por_musculo.py split:0"),
    "per-muscle-own-d02": ("one tract per muscle", "own", 2, "por_musculo.py own:0.02"),
    "per-muscle-own-d05": ("one tract per muscle", "own", 5, "por_musculo.py own:0.05"),
    "per-muscle-same-d05": ("one tract per muscle", "same", 5, "por_musculo.py same:0.05"),
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seconds(a, b):
    f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    return round((f(b) - f(a)).total_seconds())


if __name__ == "__main__":
    rows = []
    for name, (command, slow, depth, made) in RUNS.items():
        run = HERE / "runs" / name
        if not run.exists():
            print(f"{name}: not here yet")
            continue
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
