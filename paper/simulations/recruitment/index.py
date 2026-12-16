"""Index of the runs of the recruitment study (issue #94): writes runs.csv next to this script.

For each row of scenarios/plano-<group>.csv it reads the run that guardar.py kept and checks that:
- the config.json kept there is the scenario the manifest names (its SHA-256);
- that scenario is the public one in scenarios/, with only the trapezoid of the tract (AMP, WIDTH,
  TFIN), the duration (durationMs) and the seed of the row changed;
- every output kept in results/ is the one outputs.sha256 lists.
Standard library only.

Use: python -I index.py
"""
import copy
import csv
import gzip
import hashlib
import json
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
GROUPS = {"ta": ("recruitment-ta-trapezoid", "CM_flex"), "triceps": ("recruitment-triceps-trapezoid", "CM_ext"),
          "ta-alto": ("recruitment-ta-trapezoid", "CM_flex")}
PREFIX = {"ta": "ta", "triceps": "triceps", "ta-alto": "ta"}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def seconds(a, b):
    f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")[:26] + "+00:00")
    return round((f(b) - f(a)).total_seconds(), 1)


def cell(config, table, where, column):
    t = config["legacy"]["tables"][table]
    cols = t["columns"]
    for r in t["rows"]:
        if all(r[cols.index(k)] == v for k, v in where.items()):
            return r, cols.index(column)
    raise KeyError(f"{table} {where}")


def normalised(config, base, tract):
    """The config with the cells the design changes set back to those of the public scenario."""
    c = copy.deepcopy(config)
    for col in ("AMP", "WIDTH", "TFIN"):
        r, i = cell(c, "DESCENDING_COMMANDS", {"CD_NUCLEUS": "DT", "CD_NEURON_TYPE": tract}, col)
        b, j = cell(base, "DESCENDING_COMMANDS", {"CD_NUCLEUS": "DT", "CD_NEURON_TYPE": tract}, col)
        r[i] = b[j]
    c["durationMs"], c["seed"] = base["durationMs"], base["seed"]
    return c


if __name__ == "__main__":
    rows = []
    for group, (scenario, tract) in GROUPS.items():
        plan = HERE / "scenarios" / f"plano-{group}.csv"
        if not plan.exists():
            print(f"{group}: not here yet")
            continue
        base = json.loads((HERE / "scenarios" / f"{scenario}.json").read_text(encoding="utf-8"))
        lote = json.loads((HERE / f"lote-{group}.json").read_text(encoding="utf-8"))
        with open(plan, encoding="utf-8", newline="") as fh:
            design = list(csv.DictReader(fh))
        names = [(lv, s) for lv in lote["niveis"] for s in lote["sementes"]]
        for (level, seed), row in zip(names, design):
            name = f"{PREFIX[group]}-{int(level):02d}pct-s{seed}"
            run = HERE / "runs" / name
            man = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
            raw = (run / "config.json").read_bytes()
            if sha256(raw) != man["scenarioSha256"]:
                raise SystemExit(f"{name}: config.json is not the scenario of the manifest")
            cfg = json.loads(raw.decode("utf-8"))
            if normalised(cfg, base, tract) != base:
                raise SystemExit(f"{name}: differs from scenarios/{scenario}.json beyond the row of the design")
            listed = dict(line.split("  ")[::-1] for line in (run / "outputs.sha256").read_text().splitlines()
                          if line.strip())
            kept = sorted(p.name for p in (run / "results").iterdir())
            for f in kept:
                if sha256(gzip.decompress((run / "results" / f).read_bytes())) != listed.get(f):
                    raise SystemExit(f"{name}: results/{f} is not the output of outputs.sha256")
            amp = cell(cfg, "DESCENDING_COMMANDS", {"CD_NUCLEUS": "DT", "CD_NEURON_TYPE": tract}, "AMP")
            width = cell(cfg, "DESCENDING_COMMANDS", {"CD_NUCLEUS": "DT", "CD_NEURON_TYPE": tract}, "WIDTH")
            rows.append({
                "run": name, "scenario": scenario, "level_pct": level, "tract": tract,
                "amp_hz": amp[0][amp[1]], "width_ms": width[0][width[1]], "seed": man["seed"],
                "config_sha256": man["scenarioSha256"], "scenario_name": man["scenarioName"],
                "engine": man["engineVersion"], "status": man["status"], "duration_ms": cfg["durationMs"],
                "outputs": len(listed), "kept": " ".join(kept), "started_at": man["startedAt"],
                "run_s": seconds(man["startedAt"], man["finishedAt"]),
            })
    with open(HERE / "runs.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"runs.csv: {len(rows)} runs, each config.json the public scenario with its row of the design")
