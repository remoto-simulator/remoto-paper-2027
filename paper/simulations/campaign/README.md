# Simulations of the test campaign (2026-11-28 to 2026-12-01)

*Section, table and figure numbers in this README are those of the single manuscript of
2026-12-14, before it was split into a software paper and a JCNS paper; the root README maps
them to the two papers.*

The measurements of Sections 3.5 to 3.9 of the paper and of Section S7 of the supplement:

- Section 3.5 "Third defect: coincident synaptic events lost charge";
- Section 3.6 "Fourth defect: an unstable Hill-type muscle";
- Section 3.7 "Smaller corrections";
- Section 3.8 "Dependence on the integration step";
- Section 3.9 "Physiological invariants".

Almost none of them has a kept run: most are a component computed on its own, a simulation run
inside a test of the public repository (https://github.com/remoto-simulator/remoto), or a run whose
outputs were not kept. The runs that still exist are 80, from the three batches of phase 3 of the
campaign (`pacote-30s`, `pacote-hill1` and `pacote-inv10`), and they enter five numbers of the
paper. This folder keeps their record; the table at the end says, number by number, where each of
the other numbers comes from and why it has no run here.

Folder and file names are kept in Portuguese: `pacote` is a package, a batch of runs (the `package`
column of `runs.csv`); `conferencias` means checks; in the run names, `saida` means output, `cvm` is
the maximum voluntary contraction (MVC), `dez` (ten) is the 10% MVC task and `sem` is the seed. In
the tables, "A" followed by a number (for example A 2.13) is an item of the internal findings report
of the campaign, which is not published.

## The kept runs

| Batch | Runs | Engine | Where it enters | Script |
|---|---|---|---|---|
| `pacote-30s` | `c<interval>-o<order>-s<seed>`: 5 commands (intervals from 12.59 to 5.71 ms, orders 7 to 2) x seeds 1 to 3, 30 s | `remoto-legacy-2b5-rng1-syn2-int1-strict1` | 3.6: the peak of force variability at 75% MVC, which the stable muscle removed (A 2.13) | `mede30.py` |
| `pacote-hill1` | `saida-c...`: the same 15 scenarios | `...-nrv1-hill1` | Table 7, scaling of the variability: k = 0.48; 0.64 with a 2 s window to 0.49 with 28 s (A 2.13) | `mede30.py` |
| `pacote-hill1` | `saida-cvm-s<0,1,2>-sem<1,2,3>`: the MVC of S0, S1 and S2, 12 s | `...-nrv1-hill1` | Table 7, conduction block: MVC ratios 1.00 and 0.43; 585 of 900 units blocked (A 1.12) | `aidp.py` |
| `pacote-hill1` | `saida-pic8-g0.00` and `saida-pic8-g0.60`: the 8 s triangle, passive and active dendrite | `...-nrv1-hill1` | Table 7, bistability: retains 3% of the excursion (A 1.11) | `pic.py par` |
| `pacote-inv10` | `saida-cvm-...` (9) and `saida-dez-s<0,1,2>-sem<1..10>` (30): the MVC and the 10% MVC task | `...-strict1-nrv1` | Table 7, conduction block: the force CV rises 1.5 times; the CV of the control is 0.6 of the published value (A 1.12) | `aidp.py` |

The folder names are those of the batches, so that the campaign scripts find the runs here
(`runs/<batch>/<run>`); the scenarios are in `scenarios/<batch>/`, byte-for-byte copies of the
version-controlled scenario files of each batch. The batches ran on a second machine, from
2026-11-30 to 2026-12-01, with the jars kept in each batch (`remoto-medida.jar`,
`remoto-hill1.jar`; the one of `pacote-inv10` is checked by the SHA-256 in its notes). The notes of
each batch say how to run and check it. Neither the jars nor these notes are published in this
repository.

**Two caveats in the records.** The manifests of `pacote-30s` say
`remoto-legacy-2b5-rng1-syn1`, and the label is wrong: the jar was built with `syn2`, `int1` and
`strict1` before the commit that fixed the label (the notes of `pacote-30s`; A, section 0).
`runs.csv` has both columns, the label in the manifest and the engine. And four runs of
`pacote-30s` (`c10.48-o5-s1` to `-s3` and `c12.59-o7-s3`) have no `config.json`: the SHA-256 of the
scenario is in the manifest, but there is no way to check it against the file.

## What is kept

For each run, in `runs/<batch>/<run>/`: the `manifest.json`, the `config.json` (when it exists) and
the `outputs.sha256` of the outputs that were on disk on 2026-12-14. The runs of `pacote-30s` were
pruned at the time to the catalogue, the soleus spikes and the torque, and their `outputs.sha256`
lists those three; the runs of the other batches are complete.

In `results/`, only the outputs that the analysis reads, and only for two groups of runs, so that
the folder stays at a reasonable size:

- `pacote-hill1/saida-pic8-*`: torque, spikes of the soleus and of the tract (7.4 MB);
- `pacote-hill1/saida-cvm-*`: torque, soleus spikes at the terminal and at the soma (48 MB).

The outputs of the other 69 runs were left out of this repository, so those runs have no
`results/`. Their outputs are kept outside version control, on a single machine, and the
`outputs.sha256` here checks a rerun. What the scripts read from them: the torque of the 15 runs of
30 s of each engine (90 MB per engine) and the torque and the spikes of the 39 runs of
`pacote-inv10` (135 MB; only the torques of the 10% task, 70 MB), about 300 MB in all. The largest
of these files is a little over 6 MB, far from GitHub's limit of 100 MB per file, so they would fit
there, but they are not indispensable: the scenarios and the jars are under version control, the
engine gives the same output for the same seed, and what the analysis takes from them is here, in
`conferencias/` (below). Losing that machine would cost rerunning the runs, not the numbers.

## Checked on 2026-12-14

- `aidp.py` on the `saida-cvm-*` here (those of `pacote-hill1`) gives 585 soleus units that fire at
  the soma and never reach the terminal in S2, in the three seeds (indices 1 to 585), and, on the
  plateau from 4 to 10 s, S1/S0 = 0.999 and S2/S0 = 0.433: the 1.00 and 0.43 of Table 7.
- `mede30.py` on the `saida-c*` of `pacote-hill1` (the outputs not archived here) gives
  k = 0.484 +/- 0.047 over the five levels and, below 50% MVC, 0.643 with a 2 s window and 0.487
  with 28 s; the per-run table it writes is, in its data, the table
  `invariante-9-torque-30s-hill1.tsv` kept with the campaign scripts.
- `pic.py par` on the `saida-pic8-*` here does **not** give the 3%. With the input back at
  baseline, in the last half second, the active network stays at 51.69% MVC against 52.13% before
  the triangle (-0.43 point, with 670 units against 662), and the passive one at 9.97% against
  12.11%. A 1.11 says that the active network "returns to 53.13%" from a peak of 86.62% and retains
  3% of the torque and 6% of the units; the 6% of the units are those of `pic.py` (8 of 141), but
  the 53.13% and the 86.62% do not come out of it, nor out of neighboring windows (in the half
  second right after the triangle, 54.12%), and the change that recorded them in A does not say how
  they were measured. The conclusion does not change: there is no bistability.
- `aidp.py` on the outputs of `pacote-inv10` (not archived here) gives, in the 10% MVC task, an
  S2/S0 ratio of the torque CV of 1.49 +/- 0.11 in the window from 4 to 8 s and of 1.46 +/- 0.09 in
  the window from 4 to 10 s (the "1.5 times" of Table 7), with the CV of the control at 1.00 and
  1.04% against 1.67% published (the "0.6").
- `mede30.py` on the outputs of `pacote-30s` (not archived here) gives the peak of the old engine:
  the standard deviation of the torque rises 10.1 times from 39% to 75% MVC (2.81% MVC at 74.72%)
  and falls to 0.17 times from 75% to 82%; the per-run table it writes is, in its data, the table
  `invariante-9-torque-30s.tsv` kept with the campaign scripts.

`mede30.py` writes the per-run table over the version-controlled one, unless `REMOTO_FASE3_TSV`
names another destination; the checks above wrote outside the repository. `aidp.py` and `pic.py`
only print.

What each check printed is in `conferencias/`, one file per script and batch, without the final line
that said where the table was written. `aidp-pacote-inv10.txt` is the only record, apart from the
raw outputs, of the CV per seed in the 10% task (the 30 runs of S0, S1 and S2); the two `mede30-*`
files repeat, in summary, the tables `invariante-9-torque-30s*.tsv` kept with the authors' working records, which are not
published here; `mede30.py` writes them again from regenerated outputs. The files in
`conferencias/` were printed by the original versions of the scripts, whose messages were in
Portuguese; the versions in `scripts/` print the same numbers with English labels (checked on
2026-12-14 on the same outputs: identical numbers and identical tables).

## Rerun and check

Each batch has its scenarios, its jar and the command in its own notes, which are not published
here; the scenarios are also in `scenarios/`. To check a rerun, from the root of this repository:

```powershell
node paper/scripts/hash-run.js <rerun folder> paper/simulations/campaign/runs/pacote-hill1/saida-pic8-g0.60/outputs.sha256
```

## From the files to the paper

From the root of this repository, with a Python that has numpy and scipy. The analysis scripts
are in `scripts/`: `pic.py` (bistability by persistent inward currents, Table 7), `aidp.py`
(conduction block, Table 7) and `mede30.py` (scaling of force variability in the 30-s runs,
Section 3.6 and Table 7), with the helpers `ondaF.py` (spike and F-wave readers) and `sinal.py`
(signal processing). They were translated into English for this repository; only comments,
docstrings and messages changed. The two below run on the outputs kept here.

```powershell
python -I paper/simulations/campaign/scripts/pic.py par paper/simulations/campaign/scenarios/pacote-hill1/pic8-g0.00.json paper/simulations/campaign/runs/pacote-hill1/saida-pic8-g0.00 paper/simulations/campaign/scenarios/pacote-hill1/pic8-g0.60.json paper/simulations/campaign/runs/pacote-hill1/saida-pic8-g0.60
```

```powershell
python -I paper/simulations/campaign/scripts/aidp.py paper/simulations/campaign/runs/pacote-hill1 1 2 3
```

The ones that read outputs not archived here, with `<outputs of ...>` standing for the folder that
holds the regenerated outputs of that batch. Without `REMOTO_FASE3_MOTOR`, `mede30.py` records the
engine of `pacote-30s`:

```powershell
$env:REMOTO_FASE3_RES = "<outputs of pacote-30s>"; $env:REMOTO_FASE3_TSV = "<output folder>\inv9-30s.tsv"; python -I paper/simulations/campaign/scripts/mede30.py
```

```powershell
$env:REMOTO_FASE3_RES = "<outputs of pacote-hill1>"; $env:REMOTO_FASE3_TSV = "<output folder>\inv9-hill1.tsv"; $env:REMOTO_FASE3_MOTOR = "remoto-legacy-2b5-rng1-syn2-int1-strict1-nrv1-hill1"; python -I paper/simulations/campaign/scripts/mede30.py
```

```powershell
python -I paper/simulations/campaign/scripts/aidp.py <outputs of pacote-inv10> 1,2,3 1,2,3,4,5,6,7,8,9,10
```

### Scripts that build scenarios or measure runs not kept here

The other four scripts in `scripts/` were translated in the same way, and the scenarios they write
are byte-identical to those written by the originals (checked on 2026-12-14). Their runs are not
kept here. They read the public scenarios from a checkout of the ReMoto repository, named by the
environment variable `REMOTO_RAIZ`:

- `monta10.py` builds the scenarios of invariant 10, the conduction block (Table 7), from the three
  public `aidp-force-task` scenarios: the MVC (`cvm`) and the 10% MVC task (`dez`) of S0 to S2 for
  each seed, and the position task;
- `emgforca.py` builds a descending ramp on `aidp-force-task-s0` and measures the EMG-force
  relation of the soleus (`monta`, then `mede` on the outputs);
- `tabelas2008.py` builds four runs from public scenarios and measures the soleus motoneurons
  against Tables 2 and 5 of Cisi and Kohn (2008): threshold, input resistance, rheobase, AHP and
  f-I slope;
- `estiramento.py` measures the latencies of the stretch reflex (invariant 13) on the outputs of
  `cited/cenario-estiramento-rapido.json`.

```powershell
$env:REMOTO_RAIZ = "<remoto checkout>"
python -I paper/simulations/campaign/scripts/monta10.py <output folder> 1 2 3
python -I paper/simulations/campaign/scripts/emgforca.py monta <output folder> 1 2
python -I paper/simulations/campaign/scripts/tabelas2008.py monta <output folder> <remoto checkout>/scenarios
```

`cited/` holds three files that the table below cites:

- `converge-publicos.txt`, the text printed by the step-convergence check of phase 2 (in
  Portuguese, as the runner of the campaign printed it);
- `convergencia-realizacao-fixa.json`, the variant of scenario 17 with Gaussian tract intervals and
  no afferents used for Table 6 (its description is in Portuguese);
- `cenario-estiramento-rapido.json`, the stretch-reflex scenario with the 10 ms ramp.

## Where each number of Sections 3.5 to 3.9 comes from

Surveyed on 2026-12-14 in the internal findings report of the campaign (A), in the campaign scripts
of phases 1 to 3 and in the tests of the public repository. A is not published. The scripts named in
the table are in `scripts/` and the files in `cited/`; other files named without a path belong to
the campaign and are not published. "Test"
means a simulation run inside an automated test of the public repository, which runs on every change
and keeps no output; "isolated", a component computed on its own, without a scenario; "not kept", a
run whose outputs are not kept anywhere (they were pruned or the run used temporary folders).

| Number in the paper | Section | Source | Run |
|---|---|---|---|
| Table 5 (0.03834 to 0.30671; -6.53 to -11.42%); 5.2%, 0.24%, <= 0.015% | 3.5 | A 4.3b; `SynapseCoincidenceTest` | isolated |
| +17.3% in the soleus force, four seeds | 3.5 | A 4.3b, 4.5, 4.7; `remoto converge`, scenario 24 | not kept |
| 37 of the 45 references changed | 3.5 | A 4.3b; regeneration of the references | test |
| H reflex from absent to present | 3.5 | A 4.3b | not kept |
| Limit at ~43% activation | 3.6 | A 2.20, a calculation with the parameters | not a run |
| Force alternating 53%; 1040 m/s^2 | 3.6 | A 2.20, 3.7; `HillMuscleStabilityTest`, code before `hill1` | test |
| 0.002 m/s^2 with a step of 0.025 ms | 3.6 | A 2.20 ("The deciding test": a step at 180 Hz, not the MVC command) | not kept |
| Ia bursts up to 450 Hz | 3.6 | A 2.20, 1.14; the ramp of `emgforca.py` on the `nrv1` engine | not kept (the `saida-rampa-*` runs of `pacote-hill1`, not archived here, are from the new engine) |
| The spindle alone reproduces the run; no acceleration, no bursts | 3.6 | A 2.20 | not kept |
| Retained 84% of the excursion | 3.6 | A 3.7 (commit 828967a of the public repository); `PersistentInwardCurrentBistabilityTest`, `nrv1` engine, 1 s triangle | test |
| Retains 10%; 52% and 662 units against 12% and 285; amplifies four times | 3.6, Table 7 | A 1.11; `PersistentInwardCurrentBistabilityTest`, `hill1` engine | test |
| Retains 3% | Table 7 | A 1.11; `pic.py par`, which on these runs gives -0.43 point of MVC (see above) | **`pacote-hill1/saida-pic8-*`, with outputs** |
| Peak of the variability at 75% MVC | 3.6 | A 2.13; `mede30.py` | **`pacote-30s/*`, record only** |
| Spindle: 23, 20 and 3 Hz | 3.6, Table 7 | A 2.3; `SpindleResponseTest` | test |
| CV2 of 0.20 and 0.81 | 3.6 | A 2.7; `NerveAndAfferentOptionsTest` | test |
| Ceiling of 198 Hz against 200 Hz | 3.7, S7 | A 4.2a, 4.3c, 1.5; `RefractoryCeilingTest` | test |
| Latency error ~20 times smaller | 3.7, S7 | A 4.3c | isolated |
| One scenario affected by the modulation of the stimulus | 3.7, S7 | A 2.15; `NerveModulationTest` | not kept |
| +3.7% and +3.5% (scenario 24); -0.4% and -3.2% (scenario 17) | 3.8 | A 4.1; `cited/converge-publicos.txt` (phase 2) | text output only |
| -1.71 +/- 1.20% and -1.65 +/- 1.51%; SD of 4.25% and range of 10.4%; 3.82% | 3.8 | A 4.3, 4.3b, 4.5; `remoto converge` | not kept |
| Table 6; order 1.01; 0.14 to 0.26%; -0.076 +/- 0.008% | 3.8 | A 4.6; the scenario is `cited/convergencia-realizacao-fixa.json` (phase 2) | not kept |
| One motoneuron: -2.7 to -0.04%; -6.0 to +4.6%; -0.41 to +0.49% | 3.8 | A 4.8; `MotoneuronStepSurveyTest` (optional), `ap1` engine | test |
| Continuous membrane: 0.46% and 0.11% against 1.13%; 0.35% against 0.09% | 3.8 | A 3.17; `remoto converge`, `ap1` engine | not kept |
| 377 of 600 units; no inverted pair in 70,876 | Table 7 | A 1.4; `RecruitmentOrderTest` | test |
| Minimum interval of 23 ms against 5 ms | Table 7 | A 1.5 (measured only in `demo-2-ramp-mg`); `RefractoryCeilingTest` | test |
| 14 mA: all FF and FR, 246 of 800 S; rheobase doubled | Table 7 | A 1.6; `ReverseRecruitmentTest` | test |
| Rank correlation -0.99; crossings below 1 Hz | Table 7 | A 1.4b; `RecruitmentOrderTest` | test |
| H reflex at 16% with 5 Hz | Table 7 | A 2.2; `HReflexDepressionTest` | test |
| Reciprocal inhibition: +1 ms, 98% at 30 ms, M wave equal in the 36 intervals | Table 7 | A 1.8; `ReciprocalInhibitionTest` | test |
| Eccentric force 1.45 to 1.58 times the isometric | Table 7 | A 1.7; `MuscleMechanicsTest` | isolated |
| k = 0.48; 0.64 with 2 s to 0.49 with 28 s | Table 7 | A 2.13; `mede30.py` | **`pacote-hill1/saida-c*`, record only** |
| 585 of 900 blocked; MVC ratios 1.00 and 0.43 | Table 7 | A 1.12; `aidp.py` | **`pacote-hill1/saida-cvm-*`, with outputs** |
| CV 1.5 times larger; control at 0.6 of the published value | Table 7 | A 1.12; `aidp.py`, `nrv1` engine | **`pacote-inv10/*`, record only** |
| F wave: one spike at the terminal per unit | Table 7 | A 2.14; `ondaF.py`; `FWaveAbsenceTest` | not kept; test |
| Latency of 41.8 ms with a 10 ms ramp | Table 7 | A 1.10; `estiramento.py` on `cited/cenario-estiramento-rapido.json` (phase 3); `StretchReflexLatencyTest` | not kept; test |
| Input resistance 1.63, 0.92 and 0.61 MOhm; AHP of 111 to 135 ms | after Table 7 | A 1.13; `tabelas2008.py` | not kept |

The test names are classes in `remoto-core/src/test/java` of the public repository.
