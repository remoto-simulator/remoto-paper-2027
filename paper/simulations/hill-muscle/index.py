"""Index of the two runs of the Hill-type muscle at a maximal command: writes runs.csv next to this
script, and checks that

- the config.json kept with each run is the scenario its manifest names (SHA-256);
- the two runs have the same scenario and seed, and differ in the engine;
- every output kept in results/ is the one outputs.sha256 lists.
Standard library only.

Use: python -I index.py
"""
import csv
import gzip
import hashlib
import json
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = {"before": "802c5f20 (parent of 7741b26c)", "after": "7741b26c"}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def seconds(a, b):
    f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")[:26] + "+00:00")
    return round((f(b) - f(a)).total_seconds(), 2)


if __name__ == "__main__":
    rows = []
    for name, commit in RUNS.items():
        run = HERE / "runs" / name
        man = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
        raw = (run / "config.json").read_bytes()
        if sha256(raw) != man["scenarioSha256"]:
            raise SystemExit(f"{name}: config.json is not the scenario of the manifest")
        cfg = json.loads(raw.decode("utf-8"))
        listed = dict(reversed(line.split("  ", 1)) for line in (run / "outputs.sha256").read_text().splitlines())
        kept = sorted(p.name for p in (run / "results").iterdir())
        for f in kept:
            if sha256(gzip.decompress((run / "results" / f).read_bytes())) != listed[f]:
                raise SystemExit(f"{name}: results/{f} is not the output of outputs.sha256")
        rows.append({
            "run": name, "commit": commit, "config_sha256": man["scenarioSha256"],
            "scenario_name": man["scenarioName"], "engine": man["engineVersion"], "seed": man["seed"],
            "status": man["status"], "duration_ms": cfg["durationMs"], "step_ms": cfg["stepMs"],
            "outputs": len(listed), "kept": " ".join(kept),
            "started_at": man["startedAt"], "run_s": seconds(man["startedAt"], man["finishedAt"]),
        })
    a, b = rows
    if (a["config_sha256"], a["seed"]) != (b["config_sha256"], b["seed"]) or a["engine"] == b["engine"]:
        raise SystemExit("the two runs should have the same scenario and seed, and different engines")
    with open(HERE / "runs.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"runs.csv: {len(rows)} runs; same scenario ({a['config_sha256'][:12]}) and seed {a['seed']};"
          f" engines {a['engine']} and {b['engine']}; every kept output matches outputs.sha256")
