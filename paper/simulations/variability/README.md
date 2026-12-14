# Simulations of force variability across contraction levels (ReMoto issue #25)

*Section, table and figure numbers in this README are those of the single manuscript of
2026-12-14, before it was split into a software paper and a JCNS paper; the root README maps
them to the two papers.*

The runs of Section 3.10.1 of the paper, "Force variability across contraction levels": the eight
commands of Watanabe et al. (2013) in the public triceps surae scenario of ReMoto
(`projectfr-force-variability`: the soleus and the two gastrocnemii, 400 descending axons,
isometric ankle), 5 s simulated and the last 3 s analysed, with the engine
`remoto-legacy-2b5-rng1-syn2-int1-strict1-nrv1-hill1-gam1`, which preceded 4.2.0 by one suffix. The
jar of this engine is in `engine/remoto-cli-gam1.jar`, a byte-for-byte copy of the jar kept with
the runs in the authors' working records. Run from 2026-12-06 to 2026-12-07 (Brasilia time) with `python/examples/force_variability.py`
of the public ReMoto repository (https://github.com/remoto-simulator/remoto), first on one machine
and then on another (the authors' working records say which machine ran what). The study is ReMoto
issue #25 (https://github.com/remoto-simulator/remoto/issues/25).

## The runs

| Set | Group | Runs | What it is |
|---|---|---|---|
| `complement` | `mvc` | 10 | The MVC of the model: Poisson at 250 spikes/s, seeds 1 to 10. The 100 % of everything else |
| `complement` | `gamma2013` | 80 | The gamma commands of 2013, 95 to 200 spikes/s with orders 7, 5, 4, 4, 4, 3, 2 and 2, from 10 to 80 % of the MVC, seeds 1 to 10 |
| `complement` | `poisson2013` | 80 | The same rates as Poisson processes, seeds 1 to 10 |
| `complement` | `orders` | 36 | The rates of 10, 40 and 80 % with orders 1, 2, 4 and 7, seeds 1 to 3 |
| `complement` | `calibrated` | 80 | The command calibrated on the torque with 15 trials per level, seeds 1 to 10 |
| `cal30` | `calibrated` | 80 | The calibrated command with 30 trials per level, seeds 1 to 10 |

There are 366 runs. `complement` holds the 286 runs of the complement of 2026-12-07, which already
contain, unchanged, the 142 runs of the closing batch of 2026-12-06 (same `run_id` and same
measures). `cal30` holds the runs calibrated with 30 trials; its 10 MVC runs are copies of those in
`complement` (the calibration needs them) and are therefore not listed again in `runs.csv`. Both
sets are copies of the original results folders, which are kept with the authors' working records
and are not archived here.

## The format, different from that of the other folders

`force_variability.py` measures each run and deletes its folder: no `manifest.json`, `config.json`
or outputs were left, and there is no `outputs.sha256`. What is left of each run is its JSON record
(`results/<set>/records/<condition>/seed-<n>.json`), which stands in for the manifest: it has the
`run_id`, the engine, the seed, the duration, the times and the SHA-256 of the scenario as the
engine saved it (`scenario_sha256`, that of `config.json`, which carries the seed and the
duration), as well as the measures the analysis reads. The calibrations are in
`results/<set>/calibration/level-NN.json`, with the rate found and all the trials, and each set has
the `report.json`, the `report.md`, the `table.csv` and the figures that the `report` stage wrote.

`scenarios/` has the 45 scenarios of the conditions (`cal30-` in front of those calibrated with 30
trials), rebuilt by `cenarios.py` with the generator and the public scenario of commit `733f89b5`
of the public ReMoto repository (2026-12-07, the `master` of the runs). The public scenario changed
after that (on 2026-12-08, only the descriptions), and so did the generator (on 2026-12-14): with
those of the `master` of 2026-12-14 (commit `6adc040d`), the scenarios of `gamma2013-10` and of
`mvc` come out different from these.

**Checked on 2026-12-14:** `cenarios.py --check` started the engine in `engine/` on each of the 45
scenarios with the seed and the duration of each record, stopped each run as soon as the engine had
saved `config.json` (it saves it before the first step) and compared its SHA-256 with that of the
record. The result, run by run, is in `config-check.tsv`: in all 366 runs the `config.json` that
the engine saves is the one of the record, byte for byte. The scenarios in `scenarios/` are,
therefore, the ones that ran, and `index.py` does not pass without this check.

`runs.csv` has, per run, the condition, the rate, the order, the seed, the scenario file and its
SHA-256, the SHA-256 of `config.json`, the `run_id`, the engine, the window, the mean torque and its
standard deviation (in N m, before normalization by the MVC) and the run time.

## Rerunning

Replace the placeholders in angle brackets: `<this repository>` is the full path of your clone of
this repository (remoto-paper-2027), `<rerun folder>` a new, empty folder for the rerun, and
`<java>` the path to a Java 25 executable (the original commands used JDK 25.0.2).

You need a checkout of the public ReMoto repository at commit `733f89b5`, a Python with numpy,
scipy and matplotlib (`optuna` only for the calibration), and the jar in this folder. Run one
simulation at a time: each one already uses all the cores. From the root of a clone of the ReMoto
repository:

```powershell
git worktree add --detach ..\remoto-i25 733f89b5
```

The commands below assume that the ReMoto clone and this repository sit in the same parent folder,
so that the checkout is `..\remoto-i25` from the root of either.

The scenarios and the check, from the root of this repository:

```powershell
python -P paper/simulations/variability/cenarios.py ..\remoto-i25 --check --java "<java>"
```

One run, from the root of the checkout `..\remoto-i25`, and the comparison with the stored record,
from the root of this repository (the script skips a run that already has a record, so the output
folder must be new):

```powershell
python python/examples/force_variability.py run --out <rerun folder> --jar <this repository>\paper\simulations\variability\engine\remoto-cli-gam1.jar --groups gamma2013 --levels 10 --seeds 1
```

```powershell
python -I paper/simulations/variability/index.py --compare <rerun folder> complement
```

The comparison requires the same scenario and the same measures to the last digit; only the
`run_id`, the times and the run time may change. Done on 2026-12-14 with this run, `gamma2013-10`
seed 1, on the laptop used for the paper (333 s): the new record is identical to the stored one,
with a torque of -25.08 N m and a standard deviation of 0.233 N m.

All the runs of a group, the calibration and the calibrated group use the same script, with
`--out` in a new folder and `--jar` pointing to `engine/remoto-cli-gam1.jar`; the exact command
lines used are kept with the authors' working records and are not archived here (the stages and
options of the script are described in its docstring and its `--help`). A whole group takes hours:
on the second machine, about 1 min per run; on the laptop used for the paper, 2 to 10 min.

## From the files to the paper

The `report` stage reads only the records and the calibrations. From the root of the checkout
`..\remoto-i25`:

```powershell
python python/examples/force_variability.py report --out <this repository>\paper\simulations\variability\results\complement
```

```powershell
python python/examples/force_variability.py report --out <this repository>\paper\simulations\variability\results\cal30
```

They rewrite the `table.csv`, the `report.md`, the `report.json` and the figures of each set. The
subset up to 75 % of the MVC with the 2013 commands (the 0.62 and 0.38 of the text) comes from a
sensitivity script kept with the authors' working records (not archived here), which reads the same
records as `complement`. The slopes of the command calibrated with 30 trials without the highest or
without the lowest level (0.73 and 0.41) are documented in the authors' working records, also not
archived here.
