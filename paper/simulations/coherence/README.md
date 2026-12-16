# Simulations of motor-unit coherence (ReMoto issue #95)

*Section, table and figure numbers in this README are those of the single manuscript of
2026-12-14, before it was split into a software paper and a JCNS paper; the root README maps
them to the two papers.*

The runs of Section 3.10.2 of the paper, "Common input to the motor units", of Fig. 7 and of the
coherence table. All of them start from the public ReMoto scenario
`scenarios/projectfr-force-variability.json` (the one of Section 3.10.1, "Force variability across
contraction levels", with the command for 40% of the MVC): 16 s, time step 0.05 ms, analysed from
6 to 16 s. There are 60 runs: the nine conditions with seed 1, and five of them also with seeds 2,
3 and 4; and, for the comparison by level of isometric force, the 36 `level*` runs described
below. The first 24 were run on 2026-12-14 on the laptop used for the paper (i5-10210U, 20 GB), with `-Xmx8g`, 10.2
to 19.1 min each, except `one-tract-d00-s2` (41 min), which ran while other simulations used the
laptop; the outputs do not depend on that, only the run time does. The study is ReMoto issue #95
(https://github.com/remoto-simulator/remoto/issues/95).

## The runs

| Run | Descending command | Slow input | Depth |
|---|---|---|---|
| `one-tract-d00` | One tract (`CM_ext`, 400 gamma axons of order 4 at 140/s) for the three muscles, as published | none | 0 |
| `one-tract-d01`, `-d02`, `-d05`, `-d10` | The same tract, with its rate modulated by a slow signal | common to the three muscles | 1, 2, 5 and 10% |
| `per-muscle-split-d00` | One tract per muscle, each one equal to `CM_ext` and connected only to its own muscle | none | 0 |
| `per-muscle-own-d02`, `-d05` | The three tracts, each one with its own slow signal, independent of one another | each muscle's own | 2 and 5% |
| `per-muscle-same-d05` | The three tracts with the same slow signal | common, through three tracts | 5% |
| `one-tract-d00-sK`, `-d02-sK`, `-d05-sK`, `per-muscle-own-d02-sK`, `-d05-sK` (K = 2, 3, 4) | The five main conditions again, with another seed | as above | 0, 2 and 5% |
| `level10-one-tract-d00`, `level30-…`, `level50-…`, and the same with `-sK` (K = 2, 3, 4) | The single tract as published, with the gamma command of the 2013 study for the level: 10% at 95/s of order 7, 30% at 125/s and 50% at 155/s, of order 4 (`COMMANDS_2013` of `python/examples/force_variability.py` of ReMoto) | none | 0 |
| `level10-per-muscle-own-d02`, `-d05`, `level30-…`, `level50-…`, and the same with `-sK` (K = 2, 3, 4) | One tract per muscle, as above, with the rate and the gamma order of the level | of each muscle's own | 2 and 5% |

**Slow signal.** Gaussian noise filtered below 5 Hz (4th-order Butterworth, forward and backward),
with standard deviation 1, one point every 10 ms; the rate of the tract is 140*(1 + d*s(t)), and d,
the depth, is the standard deviation of the rate as a fraction of the mean. Seeds of the signal: 95
for the single tract and for the SOL tract; 96 for the MG tract and 97 for the LG tract (only in
`own`). From 6 to 16 s, the correlations between the three independent signals are 0.08 (SOL-MG),
-0.04 (SOL-LG) and 0.01 (MG-LG).

**Seeds.** A run without a suffix is seed 1. With seed k, the run takes seed k and the slow signals
take the seeds of seed 1 plus 10(k-1) (the common signal and that of the SOL 95 + 10(k-1), the MG
96 + 10(k-1), the LG 97 + 10(k-1)), so each seed changes the random numbers of the run and the
signals. From 6 to 16 s, the correlations between the three independent signals are -0.17 to 0.20
across the four seeds.

**One tract per muscle.** `CM_ext` stays with the SOL only; the two inactive extensor tracts of the
scenario, `RBE_ext` and `RBI_ext`, become copies of it (400 gamma axons of order 4 at 140/s, the
same conductances, 30% connectivity, on the dendrite) that reach only the MG and only the LG, with
no connection to the interneurons. The names are only labels. Each motoneuron receives the same
input as before, but no axon reaches two muscles. Checked over 1.5 s: the rate of each tract
follows its own series (correlation of 0.99 to 1.00 in 100 ms windows).

`runs.csv` has, per run, the scenario file and its SHA-256, the SHA-256 of `config.json` (the one
in the manifest), the engine, the seed, the duration, the number of outputs and the run time. The
engine of all of them is `remoto-legacy-2b5-rng1-syn2-int1-strict1-nrv1-hill1-gam1-ap1-trc1-gnp1-rate1`
(the `remoto-cli.jar` of version 4.5.0,
https://github.com/remoto-simulator/remoto/releases/tag/v4.5.0). The `made_with` column of
`runs.csv` names the scripts that generated the scenarios (`sentido.py`, `por_musculo.py`, and `sementes.py`
for seeds 2 to 4); they are
kept with the authors' working records and are not archived here, but the scenarios they generated
are in `scenarios/`, one per run and named after it.

**By level of force.** The published scenario, without modulation, with only the rate and the gamma
order of `CM_ext` changed to those of the level (`set_descending_command` of `pyremoto`) and the
seed. Run on 2026-12-14 and 15 (UTC) on a desktop (Ryzen 5 7500X3D, Windows 11), one at a time, with
`-Xmx8g` and a `remoto-cli.jar` built from ReMoto commit `fcb589e3` (4.6.0-SNAPSHOT, the same
engine as 4.5.0), 2.4 to 4.1 min each. The `made_with` column of `runs.csv` names `niveis.py`,
kept with the authors' working records; the scenarios are in `scenarios/`. The 24
`level*-per-muscle-own-*` runs are these scenarios with one tract per muscle and a slow signal of
each muscle's own at 2 and 5% (the rate of each tract is that of the level times 1 + d·s(t)); run
on 2026-12-16 (UTC) on the same desktop with the same jar, 2.5 to 3.3 min each. Their `made_with`
names `niveis_proprio.py`, also kept with the authors' working records.

**A correction of `runs.csv`.** In the first version of `runs.csv`, nine runs of seed 1 had the
SHA-256 of a copy of their scenario file with CRLF line ends, while the files stored are LF. The
current `runs.csv` gives the SHA-256 of the stored bytes; nothing else in those rows changed.

## What is stored

Per run, in `runs/<run>/`: the `manifest.json`, the `config.json`, the `outputs.sha256` (all of the
121 to 125 outputs) and, in `results/`, the outputs that the analysis reads: the catalogue, the
discharges of the SOL, MG and LG motoneurons and the torque (`catalogo.csv.gz`,
`disparos-SOL.csv.gz`, `disparos-MG.csv.gz`, `disparos-LG.csv.gz`, `torque.csv.gz`), about 4.6 MB
per run. The analysis of these copies gives the same numbers as that of the complete runs (checked
on `one-tract-d05`); only the `force_cv_pct` column of `coherence.json` stays empty, because the
forces of each muscle are not included.

## Rerunning

Replace the placeholders in angle brackets: `<this repository>` is the full path of your clone of
this repository (remoto-paper-2027), `<remoto clone>` the full path of your clone of the ReMoto
repository, `<rerun folder>` a new, empty folder for the reruns, `<java>` the path to a Java 25
executable (the original command used JDK 25.0.2) and `<Hug data>` the folder with the human data
(see the last section).

From the root of this repository, with a Python that has numpy and scipy, and with `pyremoto` from
the public ReMoto repository on the `PYTHONPATH` (with `-P`, the folder of the script does not
enter the path by itself; `coherence_data.py` states in its header the pyremoto version it needs):

```powershell
$env:PYTHONPATH = "<remoto clone>\python\src"
```

The scenarios are in `scenarios/` (see above). Each run, from the root of the ReMoto repository
(one at a time; each one takes up to 8 GB), with the `remoto-cli.jar` of version 4.5.0 in
`remoto-cli\target\`:

```powershell
& "<java>" -Xmx8g -jar remoto-cli\target\remoto-cli.jar run <this repository>\paper\simulations\coherence\scenarios\per-muscle-own-d02.json -o <rerun folder>\per-muscle-own-d02
```

And the check, again from the root of this repository:

```powershell
node paper/scripts/hash-run.js <rerun folder>\per-muscle-own-d02 paper/simulations/coherence/runs/per-muscle-own-d02/outputs.sha256
```

Checked on 2026-12-14 with this run: rerun from the scenario stored in `scenarios/`, on the same
laptop and with the same jar, it gave all 125 outputs identical (`identical: 125 outputs`). And on
2026-12-15 with `level10-one-tract-d00`, on the desktop with its jar: `identical: 121 outputs`. And
on 2026-12-16 with `level30-per-muscle-own-d05-s3`, on the same desktop and jar: `identical: 125
outputs`. The other 57 runs were not rerun. A fresh clone of the authors' working repository with
`core.autocrlf=true` passed `index.py`: the `.gitattributes` in `paper/simulations/`, included
here, keeps the files byte for byte.

## From the files to the paper

```powershell
python -P paper/coherence/coherence_data.py <Hug data>\IntraCoH paper/coherence/coherence.json paper/simulations/coherence/runs/one-tract-d00 0.01=paper/simulations/coherence/runs/one-tract-d01 0.02=paper/simulations/coherence/runs/one-tract-d02 0.05=paper/simulations/coherence/runs/one-tract-d05 0.10=paper/simulations/coherence/runs/one-tract-d10 split:0=paper/simulations/coherence/runs/per-muscle-split-d00 own:0.02=paper/simulations/coherence/runs/per-muscle-own-d02 own:0.05=paper/simulations/coherence/runs/per-muscle-own-d05 same:0.05=paper/simulations/coherence/runs/per-muscle-same-d05 --inter <Hug data>
```

```powershell
python -P paper/coherence/seeds_data.py paper/simulations/coherence/runs paper/coherence/coherence.json paper/coherence/coherence_seeds.json
```

```powershell
python -I paper/coherence/tables.py
```

```powershell
node paper/coherence/fig_coherence.js paper/coherence/coherence.json out paper/coherence/coherence_seeds.json
```

`coherence.json` holds all the numbers; `tables.py` writes from it the coherence table of the paper
(`paper/coherence/table_coherence.tex`, which, like the rest of the manuscript, is not part of this
repository) and `results_coherence.csv`, with one row per condition and more columns than the
table. `seeds_data.py` measures the 20 runs of the five main conditions (seeds 1 to 4) at the
group sizes of the people and summarizes each measure across the seeds in `coherence_seeds.json`;
with that file next to `coherence.json`, the table and panels e and f of the figure give the mean
across the seeds. `fig_coherence.js` writes Fig. 7 to the folder given as its last argument (`out` here, any
folder will do); in the paper the figure is drawn into `paper/figures`, which is not part of this
repository. The human data (Hug et al. 2021) are not redistributed here; `paper/coherence/README.md`
says how to download them.

## By level of force

The people are the raw files of Hug et al. (2021): the three `Raw_*.zip` of figshare 12126627
(https://doi.org/10.6084/m9.figshare.12126627, 20.1 GB, CC BY 4.0), each extracted to a folder with
its own name, of which only the files of the isometric plantar flexions at 10, 30 and 50% MVC
(`S<n>/<code>_<10|30|50>_<muscle>.mat`) are read; the record of the dataset is
`datasets/hug2021jap.md` of the public ReMoto repository. Then:

```powershell
python -P paper/coherence/levels_data.py <Hug raw folder> paper/coherence/coherence_levels.json paper/simulations/coherence/runs
```

```powershell
python -I paper/coherence/levels_tables.py
```
