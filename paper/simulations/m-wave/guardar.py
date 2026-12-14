"""Copies the runs of a `remoto sweep --design ... --keep-runs` into runs/ of this study.

For each run-k/ of the batch: the manifest.json and the config.json as ReMoto wrote them, the
outputs.sha256 of all the outputs (SHA-256 of the decompressed CSV, in the format of
paper/scripts/hash-run.js) and, in results/, only the outputs that the analysis reads. The name of
the run comes from config.json: s<seed>-<mA>mA. It first checks that row k of the plan is the one in
the config.json of run-k and that the sweep.csv of the batch has one row per run, in the same order;
it copies sweep.csv as ReMoto wrote it.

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
# what medidas.py reads: the EMG with and without noise, and the spikes of the motoneurons and of
# the Ia afferents of the soleus
KEEP = ("emg-SOL.csv.gz", "emg-bruto-SOL.csv.gz", "disparos-SOL.csv.gz", "disparos-SOL-Ia.csv.gz")


def plan(path):
    rows = [line for line in path.read_text(encoding="utf-8").splitlines() if line and not line.startswith("#")]
    return [(float(a), int(b)) for a, b in (r.split(",") for r in rows[1:])]


def ptn_peak(config):
    table = config["legacy"]["tables"]["NERVE"]
    cols = table["columns"]
    row = next(r for r in table["rows"] if r[cols.index("CD_NERVE")] == "PTN")
    return float(row[cols.index("PEAK")])


def name(peak, seed):
    return f"s{seed}-{peak:05.2f}mA"


def hashes(results):
    lines = []
    for f in sorted(p.name for p in results.iterdir() if p.name.endswith(".csv.gz")):
        lines.append(hashlib.sha256(gzip.decompress((results / f).read_bytes())).hexdigest() + "  " + f)
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    batch = Path(sys.argv[1]).resolve()
    rows = plan(HERE / "scenarios" / "plano.csv")
    with open(batch / "sweep.csv", encoding="utf-8", newline="") as fh:
        table = list(csv.DictReader(fh))
    if len(table) != len(rows):
        raise SystemExit(f"sweep.csv has {len(table)} rows and the plan {len(rows)}")
    out = HERE / "runs"
    out.mkdir(exist_ok=True)
    for k, ((peak, seed), line) in enumerate(zip(rows, table), start=1):
        run = batch / f"run-{k}"
        man = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
        cfg = json.loads((run / "config.json").read_text(encoding="utf-8"))
        if (ptn_peak(cfg), cfg["seed"], man["seed"], man["status"]) != (peak, seed, seed, "DONE"):
            raise SystemExit(f"run-{k} is not row {k} of the plan ({peak} mA, seed {seed})")
        if (float(line["NERVE:CD_NERVE=PTN:PEAK"]), int(line["seed"])) != (peak, seed):
            raise SystemExit(f"row {k} of sweep.csv is not the one in the plan")
        if hashlib.sha256((run / "config.json").read_bytes()).hexdigest() != man["scenarioSha256"]:
            raise SystemExit(f"run-{k}: config.json is not the one in the manifest")
        dest = out / name(peak, seed)
        if dest.exists():
            shutil.rmtree(dest)
        (dest / "results").mkdir(parents=True)
        shutil.copy2(run / "manifest.json", dest / "manifest.json")
        shutil.copy2(run / "config.json", dest / "config.json")
        (dest / "outputs.sha256").write_bytes(hashes(run / "results").encode("ascii"))
        for f in KEEP:
            if (run / "results" / f).exists():   # with no spike, ReMoto does not write the file
                shutil.copy2(run / "results" / f, dest / "results" / f)
    shutil.copy2(batch / "sweep.csv", HERE / "sweep.csv")
    print(f"{len(rows)} runs in runs/, and the sweep.csv of the batch")
