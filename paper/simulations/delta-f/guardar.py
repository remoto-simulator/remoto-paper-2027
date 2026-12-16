"""Copies the runs of a `remoto sweep --design ... --keep-runs` into runs/ of this study.

For each run-k/ of the batch: the manifest.json and the config.json as ReMoto wrote them, the
outputs.sha256 of all the outputs (SHA-256 of the decompressed CSV, in the format of
paper/scripts/hash-run.js) and, in results/, only the outputs that the analysis reads. The name of
the run is s<seed>. It first checks that row k of the plan is the seed in the config.json and in the
manifest of run-k, that the run is DONE and that config.json is the one in the manifest; it copies
the sweep.csv of the batch as ReMoto wrote it.

Standard library only. Usage: python -I guardar.py <batch folder>
"""
import csv
import gzip
import hashlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# what medidas.py reads: the spikes of the motoneurons of the tibialis anterior and the torque; and
# the catalog, without which Run of pyremoto does not open the run
KEEP = ("catalogo.csv.gz", "disparos-TA.csv.gz", "torque.csv.gz")


def plan(path):
    rows = [line for line in path.read_text(encoding="utf-8").splitlines() if line and not line.startswith("#")]
    if rows[0] != "seed":
        raise SystemExit(f"the plan has the column seed only, not {rows[0]}")
    return [int(r) for r in rows[1:]]


def hashes(results):
    lines = []
    for f in sorted(p.name for p in results.iterdir() if p.name.endswith(".csv.gz")):
        lines.append(hashlib.sha256(gzip.decompress((results / f).read_bytes())).hexdigest() + "  " + f)
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    batch = Path(sys.argv[1]).resolve()
    seeds = plan(HERE / "scenarios" / "plano.csv")
    with open(batch / "sweep.csv", encoding="utf-8", newline="") as fh:
        table = list(csv.DictReader(fh))
    if len(table) != len(seeds):
        raise SystemExit(f"sweep.csv has {len(table)} rows and the plan {len(seeds)}")
    out = HERE / "runs"
    out.mkdir(exist_ok=True)
    for k, (seed, line) in enumerate(zip(seeds, table), start=1):
        run = batch / f"run-{k}"
        man = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
        cfg = json.loads((run / "config.json").read_text(encoding="utf-8"))
        if (cfg["seed"], man["seed"], man["status"]) != (seed, seed, "DONE"):
            raise SystemExit(f"run-{k} is not row {k} of the plan (seed {seed})")
        if int(line["seed"]) != seed:
            raise SystemExit(f"row {k} of sweep.csv is not the one in the plan")
        if hashlib.sha256((run / "config.json").read_bytes()).hexdigest() != man["scenarioSha256"]:
            raise SystemExit(f"run-{k}: config.json is not the one in the manifest")
        dest = out / f"s{seed}"
        if dest.exists():
            shutil.rmtree(dest)
        (dest / "results").mkdir(parents=True)
        shutil.copy2(run / "manifest.json", dest / "manifest.json")
        shutil.copy2(run / "config.json", dest / "config.json")
        (dest / "outputs.sha256").write_bytes(hashes(run / "results").encode("ascii"))
        for f in KEEP:
            shutil.copy2(run / "results" / f, dest / "results" / f)
    shutil.copy2(batch / "sweep.csv", HERE / "sweep.csv")
    print(f"{len(seeds)} runs in runs/, and the sweep.csv of the batch")
