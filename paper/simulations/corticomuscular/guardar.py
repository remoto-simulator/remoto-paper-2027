"""Copies into this study what corticomuscular_coherence.py of ReMoto wrote in its folder.

From the folder of `corticomuscular_coherence.py run --keep catalogo,disparos-TA,torque` (and of
`people` and `report` in the same folder): records/ (one JSON of measures per run), people/ (one JSON
of measures per contraction of the people; the spike times, in the .npz beside them, are not
copied), report.md and summary.json. For each run in records/ it copies, from runs/<run>/, the
manifest.json and the config.json as ReMoto wrote them and the outputs.sha256 of all the outputs
(SHA-256 of the decompressed CSV, in the format of paper/scripts/hash-run.js); the outputs kept in
results/ are copied only for the runs named with --outputs. It first checks that each run is DONE,
that its config.json is the one in the manifest, and that its seed is that of its record.

With --ptn, it also copies ptn.json and ptn.md, written by pyramidal_tract_isi.py of ReMoto.

Standard library only. Usage:
    python -I guardar.py <results folder> [--ptn <folder>] [--outputs run1,run2,...]
"""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("--ptn")
    ap.add_argument("--outputs", default="")
    a = ap.parse_args()
    src = Path(a.results).resolve()
    keep = {n for n in a.outputs.split(",") if n}
    for sub in ("records", "people", "runs"):
        if (HERE / sub).exists():
            shutil.rmtree(HERE / sub)
    (HERE / "records").mkdir()
    (HERE / "people").mkdir()
    for f in sorted((src / "people").glob("*.json")):
        shutil.copy2(f, HERE / "people" / f.name)
    n = 0
    for f in sorted((src / "records").glob("*.json")):
        rec = json.loads(f.read_text(encoding="utf-8"))
        run = src / "runs" / rec["name"]
        man = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
        cfg = (run / "config.json").read_bytes()
        if man["status"] != "DONE" or man["seed"] != rec["seed"]:
            raise SystemExit(f"{rec['name']}: not DONE, or not the seed of its record")
        if hashlib.sha256(cfg).hexdigest() != man["scenarioSha256"]:
            raise SystemExit(f"{rec['name']}: config.json is not the one in the manifest")
        dest = HERE / "runs" / rec["name"]
        dest.mkdir(parents=True)
        for name in ("manifest.json", "config.json", "outputs.sha256"):
            shutil.copy2(run / name, dest / name)
        if rec["name"] in keep:
            shutil.copytree(run / "results", dest / "results")
            keep.discard(rec["name"])
        shutil.copy2(f, HERE / "records" / f.name)
        n += 1
    if keep:
        raise SystemExit(f"no run named {sorted(keep)}")
    for name in ("report.md", "summary.json"):
        shutil.copy2(src / name, HERE / name)
    if a.ptn:
        for name in ("ptn.json", "ptn.md"):
            shutil.copy2(Path(a.ptn) / name, HERE / name)
    print(f"{n} runs in runs/ and records/, {len(list((HERE / 'people').glob('*.json')))} contractions in people/")
