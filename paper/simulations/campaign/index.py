"""Index of the runs of the test campaign still on disk: writes runs.csv next to this script.

The runs come from the three batches ("pacotes") of the third phase of the test campaign
(pacote-30s, pacote-hill1, pacote-inv10) and keep their names there, so that the analysis scripts
of the campaign (in scripts/) find them; the column "script" names the script that measured each run. For each folder of
runs/<package>/ it reads the manifest that ReMoto saved with the run and checks that the config.json
kept there, when there is one, is the scenario the manifest names (its SHA-256). Standard library
only.

Use: python -I index.py
"""
import csv
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent

# the engine of each package. The jar of pacote-30s was built before the version string was set
# right, and its manifests say remoto-legacy-2b5-rng1-syn1 (pacote-30s/LEIA-ME.md, ACHADOS section 0).
ENGINES = {
    "pacote-30s": ("remoto-legacy-2b5-rng1-syn1", "remoto-legacy-2b5-rng1-syn2-int1-strict1"),
    "pacote-hill1": ("remoto-legacy-2b5-rng1-syn2-int1-strict1-nrv1-hill1",) * 2,
    "pacote-inv10": ("remoto-legacy-2b5-rng1-syn2-int1-strict1-nrv1",) * 2,
}

# where each run enters the paper: (package, pattern of the run folder) -> (what, script)
PAPER = [
    ("pacote-30s", r"c[\d.]+-o\d-s\d", "Sec. 3.6: the peak of force variability at 75% of the MVC that the stable muscle undid", "mede30.py"),
    ("pacote-hill1", r"saida-c[\d.]+-o\d-s\d", "Table 7, scaling of force variability: k = 0.48; 0.64 with 2 s to 0.49 with 28 s", "mede30.py"),
    ("pacote-hill1", r"saida-cvm-s\d-sem\d", "Table 7, conduction block: MVC ratios 1.00 and 0.43; 585 of 900 units blocked", "aidp.py"),
    ("pacote-hill1", r"saida-pic8-g[\d.]+", "Table 7, bistability: 3% of the excursion kept; the 52% and 12% of Sec. 3.6", "pic.py par"),
    ("pacote-inv10", r"saida-(cvm|dez)-s\d-sem\d+", "Table 7, conduction block: the CV of the force raised 1.5 times; control CV 0.6 of the published", "aidp.py"),
]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seconds(a, b):
    f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    return round((f(b) - f(a)).total_seconds())


def paper(package, run):
    for p, pattern, what, script in PAPER:
        if p == package and re.fullmatch(pattern, run):
            return what, script
    raise SystemExit(f"{package}/{run}: not a run of the paper")


if __name__ == "__main__":
    rows = []
    for package, (label, engine) in ENGINES.items():
        for run in sorted(p for p in (HERE / "runs" / package).iterdir() if p.is_dir()):
            man = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
            if man["engineVersion"] != label:
                raise SystemExit(f"{package}/{run.name}: engine {man['engineVersion']}")
            scenario = HERE / "scenarios" / package / f"{run.name.removeprefix('saida-')}.json"
            if (run / "config.json").is_file():
                if sha256(run / "config.json") != man["scenarioSha256"]:
                    raise SystemExit(f"{package}/{run.name}: config.json is not the scenario of the manifest")
                duration, checked = json.loads((run / "config.json").read_text(encoding="utf-8")).get("durationMs"), "yes"
            else:
                duration, checked = json.loads(scenario.read_text(encoding="utf-8")).get("durationMs"), "no config.json"
            what, script = paper(package, run.name)
            rows.append({
                "package": package, "run": run.name, "in_the_paper": what, "script": f"scripts/{script}",
                "scenario_file": f"scenarios/{package}/{scenario.name}", "scenario_file_sha256": sha256(scenario),
                "config_sha256": man["scenarioSha256"], "config_checked": checked,
                "scenario_name": man["scenarioName"], "engine_in_manifest": label, "engine": engine,
                "seed": man["seed"], "duration_ms": duration,
                "outputs": sum(1 for line in (run / "outputs.sha256").read_text().splitlines() if line.strip()),
                "results_kept": sum(1 for _ in (run / "results").glob("*.csv.gz")) if (run / "results").is_dir() else 0,
                "started_at": man["startedAt"], "run_s": seconds(man["startedAt"], man["finishedAt"]),
            })
    with open(HERE / "runs.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"runs.csv: {len(rows)} runs, every config.json there is matches its manifest "
          f"({sum(r['config_checked'] != 'yes' for r in rows)} runs have none)")
