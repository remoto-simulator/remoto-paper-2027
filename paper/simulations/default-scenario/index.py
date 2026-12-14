"""Index of the runs of the default scenario (configuration 17, seed 17): writes runs.csv next to this script.

For each folder of runs/ it reads the manifest that ReMoto saved with the run and checks that the
config.json kept there is the scenario the manifest names (its SHA-256), and that the run has the
engine, the seed and the duration it should. Standard library only.

Use: python -I index.py
"""
import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
V400 = "remoto-legacy-2b5-rng1-syn1"
V410 = "remoto-legacy-2b5-rng1-syn2-int1-strict1-nrv1-hill1"

# what each run is: where it enters the paper, the build it ran on, the engine, threads, duration (ms)
RUNS = {
    "s17-full": ("Sections 3.2 and 3.3, Figs. 5 and 6b, Table 4 (release 4.0.0)",
                 "tag v4.0.0", V400, 4, 5000),
    "s17-frozen": ("Section 3.3, Fig. 6b, Table 4 (2016 behavior)",
                   "tag v4.0.0 + paper/scripts/synapse-2016-switch.patch, -Dremoto.frozenStep=0.05", V400, 4, 5000),
    "s17-v410": ("Table 4 (release 4.1.0)", "tag v4.1.1 (engine of release 4.1.0)", V410, 4, 5000),
    "s17-full-f855a62": ("the hashes of paper/scripts/s17-full.sha256 (49 outputs)",
                         "commit f855a62 (22/11/2026), the build of the paper's runs", V400, 4, 5000),
    "s17-1s-t4": ("Section 3.1, check (ii) and (iii)", "tag v4.0.0", V400, 4, 1000),
    "s17-1s-t2": ("Section 3.1, check (ii)", "tag v4.0.0", V400, 2, 1000),
    "s17-200ms-t4": ("Section 3.1, check (i)", "tag v4.0.0", V400, 4, 200),
    "s17-200ms-t1": ("Section 3.1, check (i)", "tag v4.0.0 + patch, switch off (a second build)", V400, 1, 200),
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seconds(a, b):
    f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    return round((f(b) - f(a)).total_seconds())


if __name__ == "__main__":
    rows = []
    for name, (paper, build, engine, threads, duration) in RUNS.items():
        run = HERE / "runs" / name
        if not run.exists():
            print(f"{name}: not here yet")
            continue
        man = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
        cfg = json.loads((run / "config.json").read_text(encoding="utf-8"))
        if sha256(run / "config.json") != man["scenarioSha256"]:
            raise SystemExit(f"{name}: config.json is not the scenario of the manifest")
        if man["engineVersion"] != engine or man["seed"] != 17 or cfg.get("durationMs") != duration:
            raise SystemExit(f"{name}: engine {man['engineVersion']}, seed {man['seed']}, {cfg.get('durationMs')} ms")
        rows.append({
            "run": name, "in_the_paper": paper, "build": build, "threads": threads,
            "scenario_file": f"scenarios/{name}.json", "scenario_file_sha256": sha256(HERE / "scenarios" / f"{name}.json"),
            "config_sha256": man["scenarioSha256"], "scenario_name": man["scenarioName"],
            "engine": man["engineVersion"], "seed": man["seed"], "duration_ms": cfg.get("durationMs"),
            "outputs": sum(1 for line in (run / "outputs.sha256").read_text().splitlines() if line.strip()),
            "results_kept": sum(1 for _ in (run / "results").glob("*.csv.gz")) if (run / "results").is_dir() else 0,
            "started_at": man["startedAt"], "run_s": seconds(man["startedAt"], man["finishedAt"]),
        })
    with open(HERE / "runs.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"runs.csv: {len(rows)} runs, every config.json matches its manifest")
