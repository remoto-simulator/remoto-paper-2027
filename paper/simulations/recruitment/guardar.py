"""Copies the runs of a batch of lote.py (issue #94) into runs/ of this study.

A batch is a `remoto sweep --design ... --keep-runs` of one public scenario of the trapezoid, one
row per level and seed, written by the batch script lote.py (kept with the rest of the work of the
issue, outside this folder) with its design.csv, sweep.csv and lote.json. For each run-k/ of the
batch: the manifest.json and the config.json as ReMoto wrote them, the outputs.sha256 of all the
outputs (SHA-256 of the decompressed CSV, in the format of paper/scripts/hash-run.js) and, in
results/, only the outputs that the analysis reads: the catalogue, the torque and the spikes of the
motoneurons of each pool.

The name of the run is <prefix>-<level>pct-s<seed>, the prefix ta for the groups ta and ta-alto. It
first checks that row k of the design is the one in the config.json of run-k (the amplitude, the
width and the end of the trapezoid, the duration and the seed) and in row k of sweep.csv, and that
the run finished; it copies the design.csv, the sweep.csv and the lote.json of the batch to
scenarios/plano-<group>.csv, sweep-<group>.csv and lote-<group>.json.

Standard library only. Usage: python -I guardar.py <group> <batch folder>, group ta, triceps or
ta-alto (the second batch of the tibialis anterior, 70 and 80%).
"""
import csv
import gzip
import hashlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCENARIO = {"ta": "recruitment-ta-trapezoid", "triceps": "recruitment-triceps-trapezoid",
            "ta-alto": "recruitment-ta-trapezoid"}
POOLS = {"ta": ("TA",), "triceps": ("SOL", "MG", "LG"), "ta-alto": ("TA",)}
PREFIX = {"ta": "ta", "triceps": "triceps", "ta-alto": "ta"}


def tract_row(config, tract):
    table = config["legacy"]["tables"]["DESCENDING_COMMANDS"]
    cols = table["columns"]
    row = next(r for r in table["rows"] if r[cols.index("CD_NUCLEUS")] == "DT"
               and r[cols.index("CD_NEURON_TYPE")] == tract)
    return {c: row[cols.index(c)] for c in ("AMP", "WIDTH", "TFIN")}


def hashes(results):
    lines = []
    for f in sorted(p.name for p in results.iterdir() if p.name.endswith(".csv.gz")):
        lines.append(hashlib.sha256(gzip.decompress((results / f).read_bytes())).hexdigest() + "  " + f)
    return "\n".join(lines) + "\n"


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


if __name__ == "__main__":
    group, batch = sys.argv[1], Path(sys.argv[2]).resolve()
    lote = json.loads((batch / "lote.json").read_text(encoding="utf-8"))
    if lote["cenario"] != SCENARIO[group] + ".json":
        raise SystemExit(f"the batch is of {lote['cenario']}, not of {SCENARIO[group]}")
    tract = lote["trato"]
    design, sweep = read_csv(batch / "design.csv"), read_csv(batch / "sweep.csv")
    names = [(lv, s) for lv in lote["niveis"] for s in lote["sementes"]]
    if not (len(design) == len(sweep) == len(names)):
        raise SystemExit(f"design {len(design)}, sweep {len(sweep)} and plan {len(names)} rows")
    cell = f"DESCENDING_COMMANDS:CD_NUCLEUS=DT,CD_NEURON_TYPE={tract}:"
    out = HERE / "runs"
    out.mkdir(exist_ok=True)
    for k, ((level, seed), row, line) in enumerate(zip(names, design, sweep), start=1):
        run = batch / f"run-{k}"
        man = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
        raw = (run / "config.json").read_bytes()
        cfg = json.loads(raw.decode("utf-8"))
        got = tract_row(cfg, tract)
        want = {c: float(row[cell + c]) for c in ("AMP", "WIDTH", "TFIN")}
        if {c: float(v) for c, v in got.items()} != want:
            raise SystemExit(f"run-{k}: the trapezoid {got} is not row {k} of the design {want}")
        if (float(cfg["durationMs"]), int(cfg["seed"]), int(man["seed"])) != (
                float(row["durationMs"]), int(row["seed"]), seed) or int(row["seed"]) != seed:
            raise SystemExit(f"run-{k}: not the duration and the seed of row {k}")
        if man.get("status") != "DONE":
            raise SystemExit(f"run-{k}: {man.get('status')}")
        if float(line[cell + "AMP"]) != want["AMP"] or int(line["seed"]) != seed:
            raise SystemExit(f"row {k} of sweep.csv is not row {k} of the design")
        if hashlib.sha256(raw).hexdigest() != man["scenarioSha256"]:
            raise SystemExit(f"run-{k}: config.json is not the one in the manifest")
        dest = out / f"{PREFIX[group]}-{int(level):02d}pct-s{seed}"
        if dest.exists():
            shutil.rmtree(dest)
        (dest / "results").mkdir(parents=True)
        shutil.copy2(run / "manifest.json", dest / "manifest.json")
        shutil.copy2(run / "config.json", dest / "config.json")
        (dest / "outputs.sha256").write_bytes(hashes(run / "results").encode("ascii"))
        for f in ["catalogo.csv.gz", "torque.csv.gz"] + [f"disparos-{p}.csv.gz" for p in POOLS[group]]:
            shutil.copy2(run / "results" / f, dest / "results" / f)
    (HERE / "scenarios").mkdir(exist_ok=True)
    shutil.copy2(batch / "design.csv", HERE / "scenarios" / f"plano-{group}.csv")
    shutil.copy2(batch / "sweep.csv", HERE / f"sweep-{group}.csv")
    shutil.copy2(batch / "lote.json", HERE / f"lote-{group}.json")
    print(f"{len(names)} runs of {group} in runs/")
