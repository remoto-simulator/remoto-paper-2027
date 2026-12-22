"""Index of the runs of the corticomuscular study: writes runs.csv next to this script.

For each run in runs/ it checks that:
- the config.json kept there is the scenario the manifest names (its SHA-256);
- the run is DONE, with the seed and the engine of its record in records/;
- every output kept in results/ is the one outputs.sha256 lists.
It does not check how the scenario was made from the public scenario A11: that is the function
`scenario` of corticomuscular_coherence.py of ReMoto (see README.md). Standard library only.

Use: python -I index.py
"""
import csv
import gzip
import hashlib
import json
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def seconds(a, b):
    f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")[:26] + "+00:00")
    return round((f(b) - f(a)).total_seconds(), 2)


if __name__ == "__main__":
    rows = []
    for run in sorted(p for p in (HERE / "runs").iterdir() if p.is_dir()):
        rec = json.loads((HERE / "records" / f"{run.name}.json").read_text(encoding="utf-8"))
        man = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
        raw = (run / "config.json").read_bytes()
        if sha256(raw) != man["scenarioSha256"]:
            raise SystemExit(f"{run.name}: config.json is not the scenario of the manifest")
        cfg = json.loads(raw.decode("utf-8"))
        if (cfg["seed"], man["seed"], man["status"], man["engineVersion"]) != \
                (rec["seed"], rec["seed"], "DONE", rec["engine"]):
            raise SystemExit(f"{run.name}: seed, status or engine differs from its record")
        listed = dict(reversed(line.split("  ", 1)) for line in (run / "outputs.sha256").read_text().splitlines())
        kept = sorted(p.name for p in (run / "results").iterdir()) if (run / "results").exists() else []
        for f in kept:
            if sha256(gzip.decompress((run / "results" / f).read_bytes())) != listed[f]:
                raise SystemExit(f"{run.name}: results/{f} is not the output of outputs.sha256")
        rows.append({
            "run": run.name, "level_pct": rec["level"], "d": rec["d"], "b": rec["b"], "order": rec["order"],
            "seed": rec["seed"], "tract_rate": round(rec["tract_rate"], 4), "config_sha256": man["scenarioSha256"],
            "engine": man["engineVersion"], "duration_ms": cfg["durationMs"], "outputs": len(listed),
            "kept": " ".join(kept), "started_at": man["startedAt"], "run_s": seconds(man["startedAt"], man["finishedAt"]),
        })
    with open(HERE / "runs.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"runs.csv: {len(rows)} runs; every config.json matches its manifest, seed and engine match the records,"
          f" and every kept output matches outputs.sha256")
