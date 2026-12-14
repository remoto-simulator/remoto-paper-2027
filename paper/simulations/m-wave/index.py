"""Index of the runs of the M wave and H reflex study: writes runs.csv next to this script.

For each row of scenarios/plano.csv it reads the run that guardar.py kept and checks that:
- the config.json kept there is the scenario the manifest names (its SHA-256);
- that scenario is the public one in scenarios/, with only the intensity of the PTN pulse and the
  seed of the row changed;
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
SCENARIO = HERE / "scenarios" / "projectfr-h-reflex-m-wave.json"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def seconds(a, b):
    f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")[:26] + "+00:00")
    return round((f(b) - f(a)).total_seconds(), 2)


def ptn_row(config):
    table = config["legacy"]["tables"]["NERVE"]
    cols = table["columns"]
    return next(r for r in table["rows"] if r[cols.index("CD_NERVE")] == "PTN"), cols.index("PEAK")


def plan():
    lines = (HERE / "scenarios" / "plano.csv").read_text(encoding="utf-8").splitlines()
    rows = [line for line in lines if line and not line.startswith("#")]
    return [(float(a), int(b)) for a, b in (r.split(",") for r in rows[1:])]


if __name__ == "__main__":
    base = json.loads(SCENARIO.read_text(encoding="utf-8"))
    base_peak = ptn_row(base)[0][ptn_row(base)[1]]
    rows = []
    for peak, seed in plan():
        name = f"s{seed}-{peak:05.2f}mA"
        run = HERE / "runs" / name
        man = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
        raw = (run / "config.json").read_bytes()
        if sha256(raw) != man["scenarioSha256"]:
            raise SystemExit(f"{name}: config.json is not the scenario of the manifest")
        cfg = json.loads(raw.decode("utf-8"))
        row, at = ptn_row(cfg)
        if (row[at], cfg["seed"], man["seed"]) != (peak, seed, seed):
            raise SystemExit(f"{name}: not {peak} mA and seed {seed}")
        row[at], cfg["seed"] = base_peak, base["seed"]
        if cfg != base:
            raise SystemExit(f"{name}: differs from the public scenario in more than the intensity and the seed")
        listed = dict(reversed(line.split("  ", 1)) for line in (run / "outputs.sha256").read_text().splitlines())
        kept = sorted(p.name for p in (run / "results").iterdir())
        for f in kept:
            if sha256(gzip.decompress((run / "results" / f).read_bytes())) != listed[f]:
                raise SystemExit(f"{name}: results/{f} is not the output of outputs.sha256")
        rows.append({
            "run": name, "ptn_peak_mA": peak, "seed": seed, "config_sha256": man["scenarioSha256"],
            "scenario_name": man["scenarioName"], "engine": man["engineVersion"], "status": man["status"],
            "duration_ms": cfg["durationMs"], "outputs": len(listed), "kept": " ".join(kept),
            "started_at": man["startedAt"], "run_s": seconds(man["startedAt"], man["finishedAt"]),
        })
    with open(HERE / "runs.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"runs.csv: {len(rows)} runs; every config.json matches its manifest and is the public scenario"
          f" ({sha256(SCENARIO.read_bytes())[:12]}) with its intensity and seed; every kept output matches"
          " outputs.sha256")
