# Recruitment and rate coding in a trapezoidal contraction (issue #94)

The motor units of ReMoto in a contraction whose force rises, holds and falls, the protocol in which
decompositions of high-density EMG record the motor units of people. The runs use the two public
scenarios of that contraction: A11 (`recruitment-ta-trapezoid`, the tibialis anterior) and A12
(`recruitment-triceps-trapezoid`, the soleus and the medial and lateral gastrocnemius). Each one ran
at 10, 30 and 50% of the maximal torque of the model, and A11 also at 70 and 80%, at seeds 1 to 5:
40 runs, made on 2026-12-14.

From each run, the measures of `recruitment` of pyremoto (for each unit: the force at its first
spike on the rise, its rate at recruitment and on the plateau, and the slope of its rate against the
force) are compared with those of decomposed motor units from three public datasets: Caillet et al.
(2023), Avrillon et al. (2024) and Hug et al. (2021). The comparison is in section 15 of
`MODEL-NOTES.md` of ReMoto ([issue #94](https://github.com/remoto-simulator/remoto/issues/94)). It is
planned for the paper; its section is not chosen yet. The measures and the comparison were computed
by scripts that are not part of this repository, and the data of the people are not here either:
they are cited, with the records of the datasets in `datasets/` of ReMoto.

Some names here are in Portuguese and are kept as they are: `guardar.py` ("store"),
`scenarios/plano-*.csv` ("plan"), `lote-*.json` ("batch") and the group `ta-alto` ("TA, high": the
second batch of the tibialis anterior, at 70 and 80%). The keys of `lote-*.json` are Portuguese too:
`cenario` (scenario), `calibracao` (calibration), `trato` (tract), `taxa_base_hz` (base rate),
`niveis` (levels), `sementes` (seeds), `largura` (width), `taxa_por_nivel_hz` (rate per level),
`motor` (engine), `linhas` (rows), `segundos` (seconds) and `maquina` (machine). Among the ReMoto
outputs, `disparos` means spike times and `catalogo.csv` is the catalogue of the outputs of a run.
The commands below run from this folder, `paper/simulations/recruitment/`.

## What was run

- **Scenarios:** `scenarios/recruitment-ta-trapezoid.json` and
  `scenarios/recruitment-triceps-trapezoid.json`, the ones in the public ReMoto repository
  (https://github.com/remoto-simulator/remoto) at commit `bbe805fc` (branch
  `feature/94-recrutamento`, merged into `master` in `f041b920`), byte for byte as Git stores them.
  Each is configuration 24 with one pool on (the TA; or the SOL, the MG and the LG) and its tract
  (`CM_flex` or `CM_ext`, 400 axons, a gamma process of order 4), whose rate follows the
  `trapezoid` shape above a base rate at which the pool is silent: 62.5 spikes/s in the tibialis
  anterior and 40 in the triceps surae. The afferents are off.
- **Plans:** `scenarios/plano-ta.csv`, `scenarios/plano-ta-alto.csv` (70 and 80%) and
  `scenarios/plano-triceps.csv`, one row per level and seed. Only these change: the amplitude of the
  trapezoid (`AMP`, the rate of the level minus the base), the width of each phase (`WIDTH`), its end
  (`TFIN` = 1000 + 3 × `WIDTH`), the duration (`TFIN` + 1000 ms) and the seed.
  - The rate of each level comes from a calibration with a constant command: 5 s runs, the mean
    torque from 2 to 5 s, seeds 1 to 3, interpolated on a grid of rates. The maximal torque is that
    of the tract in a Poisson process at 250 spikes/s: 18.97 N·m in the tibialis anterior and
    180.7 N·m in the triceps surae. Tibialis anterior: 121.894, 159.768, 193.493, 222.497 and
    236.747 spikes/s at 10, 30, 50, 70 and 80%; triceps surae: 86.43, 117.864 and 143.808 spikes/s.
  - The width: in the tibialis anterior, ramps of 5% of the maximal torque per second, as read from
    the force of Caillet et al. (2023) and Avrillon et al. (2024): 2, 6, 10, 14 and 16 s; in the
    triceps surae, 5 s at every level, as in Hug et al. (2021). The plateau is as long as the ramp.
- **Engine:** `remoto-legacy-2b5-rng1-syn2-int1-strict1-nrv1-hill1-gam1-ap1-trc1-gnp1-rate1`, step of
  0.05 ms, the `remoto-cli` jar of commit `bbe805fc`, which only adds scenarios and tests to the
  engine of `master` `a9959db4`.
- **Command** (Java 25.0.5, AMD Ryzen 5 7500X3D, 12 engine threads, Windows 11), one batch at a
  time: `remoto sweep <scenario> --design <plan> --keep-runs`, called through `sweep_local` of
  pyremoto, with one measure per pool, its number of spikes (`count(disparos-<pool>)`); in
  `sweep-*.csv` the measures are the columns `m0` to `m3`, in the order TA, SOL, MG and LG. Then:

```
python -I guardar.py ta <batch folder of the TA>
python -I guardar.py triceps <batch folder of the triceps surae>
python -I guardar.py ta-alto <batch folder of the TA at 70 and 80%>
python -I index.py
```

- **Times** (from `lote-*.json` and from the manifests, in the column `run_s` of `runs.csv`): the
  batch of the tibialis anterior took 1229 s for its 15 runs (27.9 to 28.1 s each at 10%, 72.6 to
  79.0 s at 30% and 132.9 to 147.6 s at 50%, for 8, 20 and 32 s simulated); that of the triceps
  surae 2647 s (159.6 to 197.5 s each, for 17 s simulated); that of the tibialis anterior at 70 and
  80%, 2032 s (193.5 to 209.9 s each, for 44 and 50 s simulated). Some runs shared the machine with
  other work and are slower: for about 2 min of the first batch, another run of the tibialis
  anterior; during `triceps-10pct-s1` (222.1 s), the analysis of the first batch; during
  `ta-70pct-s1` and `ta-70pct-s2` (216.9 and 227.7 s) and the first 35 s of `ta-70pct-s3`, another
  search with the simulator. A run writes 53 MB (tibialis anterior at 10%) to 370 MB (at 80%); the
  complete batches, 2.1, 5.1 and 3.4 GB, are not in this repository.

## The files

| File | What it is |
|---|---|
| `scenarios/recruitment-*-trapezoid.json` | The two public scenarios |
| `scenarios/plano-ta.csv`, `plano-ta-alto.csv`, `plano-triceps.csv` | The plans given to `--design` |
| `sweep-ta.csv`, `sweep-ta-alto.csv`, `sweep-triceps.csv` | The tables that ReMoto wrote: the columns of the plan, the seed, the engine and the measures |
| `lote-ta.json`, `lote-ta-alto.json`, `lote-triceps.json` | What the batch script recorded: scenario, calibration, tract, base rate, levels, seeds, width, rates, engine, time and machine |
| `runs/<ta or triceps>-<level>pct-s<seed>/` | Each run: `manifest.json`, `config.json`, `outputs.sha256` (all its outputs) and, in `results/`, the catalogue, the torque and the spikes of the motoneurons of each pool (`disparos-TA`, or `disparos-SOL`, `-MG` and `-LG`) |
| `runs.csv` | One row per run (`index.py`) |
| `guardar.py` | Copies the runs of a batch into `runs/` and writes the `outputs.sha256` of each one |
| `index.py` | Writes `runs.csv` and checks scenario, manifest and kept outputs |

One difference from the layout described in `../README.md`: there is no `scenarios/<run>.json` per
run. The scenario of each run is its `config.json`, which `index.py` checks against the manifest and
against the public scenario plus the row of the plan.

The torque is almost all the weight of what is kept: in the tibialis anterior from 1.5 MB per run at
10% to 11 MB at 80%, 3.5 MB per run of the triceps surae, and 0.1 to 0.5 MB of spikes; 199 MB in
all. The analysis reads the torque at each spike, so it is kept as ReMoto wrote it.

## How to check

- `python -I index.py`, with the standard library only. On 2026-12-14, with the 40 runs, it printed
  "runs.csv: 40 runs, each config.json the public scenario with its row of the design", after
  checking each kept output against `outputs.sha256`.
- To redo one run and compare all its outputs, with the jar of that commit:
  `java -jar remoto-cli.jar run runs/ta-30pct-s1/config.json -o <folder>` and
  `node ../../scripts/hash-run.js <folder> runs/ta-30pct-s1/outputs.sha256`. Redone this way, on the
  same machine and with the same jar, `ta-10pct-s1` gave "identical: 45 outputs".
- ReMoto checks, by test, that each row of `--design` comes out identical to the same run made
  alone (`SweepDesignTest`, [issue #121](https://github.com/remoto-simulator/remoto/issues/121)),
  and the hashes of the two scenarios at 40 ms and over their whole duration are in
  `public-scenarios.properties` and `full-duration-scenarios.properties` of ReMoto.

## What these runs do not say

- The plateau of the model is as long as the ramp: up to 50% it is shorter than the 15 to 20 s of
  the people, at 70 and 80% longer than their 10 s. The rate on the plateau is the mean over all of it.
- The command of each level comes from a calibration with a constant command; on the ramp the torque
  follows the rate with a delay and not in proportion (in the runs of the tibialis anterior at 30%
  the plateau reached 27.9 to 32.4% of the maximal torque). The thresholds are read from the torque
  of each run, over the maximal torque of the model, and not from the nominal level.
- The model gives every unit that fires; a decomposition, a sample. The comparison of the
  thresholds depends on which units the decomposition finds.
- The afferents are off: there is no reflex, which the people have.
