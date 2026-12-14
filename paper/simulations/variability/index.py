"""Index of the force-variability runs (issue 25): writes runs.csv next to this script.

The runs kept no folder (force_variability.py deletes each run once it has measured it), so the
record of each run stands for its manifest: it has the run id, the engine, the seed, the SHA-256 of
the scenario as the engine saved it (config.json) and the times. This script reads every record,
checks that the scenario file of its condition is in scenarios/ and that config-check.tsv (written by
cenarios.py --check) found the engine saving, from that file, the config.json the record names.
Standard library only.

Use: python -I index.py
     python -I index.py --compare <out of a new run> <set>   compares a rerun with the records kept

The comparison takes every record under <out>/records and requires the record of the same
condition and seed in results/<set>/records to have the same scenario (config.json) and the same
measures, to the last digit; only the run id, the times and the engine's wall time may differ.
"""
import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
SETS = {"complement": "", "cal30": "cal30-"}  # results/<set>/records, and the prefix of its scenario files
ENGINE = "remoto-legacy-2b5-rng1-syn2-int1-strict1-nrv1-hill1-gam1"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seconds(a, b):
    f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    return round((f(b) - f(a)).total_seconds())


VARIES = {"run_id", "started_at", "finished_at", "wall_s"}


def compare(out, set_name):
    files = sorted((Path(out) / "records").glob("*/seed-*.json"))
    if not files:
        raise SystemExit(f"no record in {Path(out) / 'records'}")
    bad = 0
    for file in files:
        new = json.loads(file.read_text(encoding="utf-8"))
        kept = HERE / "results" / set_name / "records" / file.parent.name / file.name
        old = json.loads(kept.read_text(encoding="utf-8"))
        differ = sorted(k for k in set(new) | set(old) if k not in VARIES and new.get(k) != old.get(k))
        print(f"{file.parent.name}/{file.name}: " + (f"differs in {differ}" if differ else "identical"))
        bad += bool(differ)
    print(f"{len(files) - bad} of {len(files)} records identical")
    return bad


if __name__ == "__main__":
    import sys
    if len(sys.argv) == 4 and sys.argv[1] == "--compare":
        raise SystemExit(1 if compare(sys.argv[2], sys.argv[3]) else 0)
    checked = {}
    with open(HERE / "config-check.tsv", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            checked[row["run_id"]] = row
    mvc = {}
    rows, scenario_sha = [], {}
    for set_name, prefix in SETS.items():
        for file in sorted((HERE / "results" / set_name / "records").glob("*/seed-*.json")):
            r = json.loads(file.read_text(encoding="utf-8"))
            where = f"{set_name}/{r['name']}/seed-{r['seed']}"
            if r["group"] == "mvc":
                if set_name == "cal30":
                    # the calibration needs the MVC: cal30 starts from a copy of the records of complement
                    if mvc.get(r["seed"]) != r["run_id"]:
                        raise SystemExit(f"{where}: not the MVC run of complement")
                    continue
                mvc[r["seed"]] = r["run_id"]
            if r["engine_version"] != ENGINE:
                raise SystemExit(f"{where}: engine {r['engine_version']}")
            scenario = HERE / "scenarios" / f"{prefix}{r['name']}.json"
            if scenario not in scenario_sha:
                scenario_sha[scenario] = sha256(scenario)
            c = checked.get(r["run_id"])
            if c is None or c["record_sha256"] != r["scenario_sha256"] or c["config_sha256"] != r["scenario_sha256"]:
                raise SystemExit(f"{where}: config.json not checked against the engine (run cenarios.py --check)")
            rows.append({
                "run": where, "group": r["group"], "level_pct": r["level"], "rate_hz": r["rate_hz"],
                "order": r["order"] if r["order"] is not None else "poisson", "seed": r["seed"],
                "scenario_file": f"scenarios/{scenario.name}", "scenario_file_sha256": scenario_sha[scenario],
                "config_sha256": r["scenario_sha256"], "config_checked": "yes", "run_id": r["run_id"],
                "engine": r["engine_version"], "duration_ms": r["duration_ms"], "step_ms": r["step_ms"],
                "window_ms": "-".join(f"{v:g}" for v in r["window_ms"]),
                "torque_mean_nm": r["torque"]["mean"], "torque_sd_nm": r["torque"]["sd"],
                "started_at": r["started_at"], "run_s": seconds(r["started_at"], r["finished_at"]),
            })
    with open(HERE / "runs.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"runs.csv: {len(rows)} runs from {len(scenario_sha)} scenarios, every config.json checked against its record")
