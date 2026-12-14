"""Scenarios of the force-variability runs (issue 25), and the check that they are the ones that ran.

The runs of issue 25 kept no folder: force_variability.py measures each run and deletes it, and what
is left of a run is its JSON record, with the SHA-256 of the scenario as the engine saved it
(config.json, which carries the seed and the duration). This script rebuilds, for each condition of
the records, the scenario that force_variability.py passed to the engine, with the generator and the
public scenario of the commit that ran them, and writes it to scenarios/.

With --check it also starts the engine of the runs on each scenario with the seed and the duration
of each record, waits until the engine has saved config.json (it does so before the first step),
stops the run, and compares the SHA-256 of that config.json with the record. The result goes to
config-check.tsv, which index.py reads.

Use, from the root of the repository that holds paper/simulations, with a checkout of the public repository at commit 733f89b5
(07/12/2026, the master of the runs) and Python with numpy (the generator imports pyremoto):

    python -P paper/simulations/variability/cenarios.py <checkout at 733f89b5>
    python -P paper/simulations/variability/cenarios.py <checkout at 733f89b5> --check --java <java 25>
"""
import argparse
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SETS = {"complement": "", "cal30": "cal30-"}  # results/<set>/records, and the prefix of its scenario files
JAR = HERE / "engine" / "remoto-cli-gam1.jar"


def records():
    """Every record of the study: (set, record), the copies of the MVC in cal30 left out."""
    found = []
    for name, prefix in SETS.items():
        for file in sorted((HERE / "results" / name / "records").glob("*/seed-*.json")):
            r = json.loads(file.read_text(encoding="utf-8"))
            if name == "cal30" and r["group"] == "mvc":
                continue  # copied from complement before the calibration, same run_id
            found.append((name, r))
    return found


def scenario_file(set_name, record):
    return HERE / "scenarios" / f"{SETS[set_name]}{record['name']}.json"


def build(checkout):
    spec = importlib.util.spec_from_file_location("force_variability", checkout / "python" / "examples" / "force_variability.py")
    fv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fv)
    base = fv.Scenario.load(checkout / "scenarios" / "projectfr-force-variability.json")
    (HERE / "scenarios").mkdir(exist_ok=True)
    done = {}
    for set_name, r in records():
        out = scenario_file(set_name, r)
        condition = {k: r[k] for k in ("name", "group", "level", "rate_hz", "order")}
        if out in done:
            if done[out] != condition:
                raise SystemExit(f"{out.name}: two conditions with the same name differ")
            continue
        fv.command(base, r["tract"], condition).save(out)
        done[out] = condition
    print(f"scenarios/: {len(done)} scenarios")


def config_of(java, scenario, seed, duration_ms):
    """Starts the engine on the scenario, stops it once config.json is saved, returns its SHA-256."""
    folder = Path(tempfile.mkdtemp(prefix="remoto-i25-"))
    run = folder / "run"
    cmd = [java, "-jar", str(JAR), "run", str(scenario), "-o", str(run), f"--duration-ms={duration_ms}",
           f"--seed={seed}", "--threads=1"]
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        cfg = run / "config.json"
        deadline = time.time() + 120
        while time.time() < deadline:
            # the engine writes config.json and then the results folder, before the first step
            if cfg.is_file() and (run / "results").is_dir():
                time.sleep(0.3)
                return hashlib.sha256(cfg.read_bytes()).hexdigest()
            if proc.poll() is not None:
                break
            time.sleep(0.1)
        raise SystemExit(f"{scenario.name} seed {seed}: no config.json")
    finally:
        proc.kill()
        proc.wait()
        shutil.rmtree(folder, ignore_errors=True)


def check(java):
    rows = []
    for set_name, r in records():
        got = config_of(java, scenario_file(set_name, r), r["seed"], r["duration_ms"])
        ok = got == r["scenario_sha256"]
        rows.append((set_name, r["name"], r["seed"], r["run_id"], r["scenario_sha256"], got, "yes" if ok else "NO"))
        print(f"{set_name} {r['name']} seed {r['seed']}: {'ok' if ok else 'DIFFERS'}", flush=True)
    with open(HERE / "config-check.tsv", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("set\tcondition\tseed\trun_id\trecord_sha256\tconfig_sha256\tmatches\n")
        for row in rows:
            fh.write("\t".join(str(v) for v in row) + "\n")
    bad = sum(1 for row in rows if row[-1] != "yes")
    print(f"config-check.tsv: {len(rows)} runs, {bad} differ")
    return bad


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("checkout", type=Path, help="the public repository at commit 733f89b5")
    p.add_argument("--check", action="store_true", help="also check config.json against each record")
    p.add_argument("--java", default="java", help="Java 25 or newer")
    a = p.parse_args()
    build(a.checkout.resolve())
    if a.check:
        sys.exit(1 if check(a.java) else 0)
