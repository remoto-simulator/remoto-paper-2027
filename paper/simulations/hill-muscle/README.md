# Hill-type muscle at a maximal command, before and after its correction

The two runs of the figure `Fig-hill` of the software paper and of the numbers its text gives for
the fourth defect: the Hill-type muscle advanced by the first stage of its Runge-Kutta step only,
which at the default step of 0.05 ms is unstable above about 43% of activation.

The scenario is the one of the test `HillMuscleStabilityTest` of the public repository
(https://github.com/remoto-simulator/remoto): the public scenario `aidp-force-task-s0` (triceps
surae, force task) with the descending command at 40 spikes/s until 100 ms and at 250 spikes/s,
that of the maximal voluntary contraction, from then to 800 ms; seed 1, step of 0.05 ms. It is in
`scenarios/aidp-force-task-s0-mvc.json`.

| Run | Build | Engine |
|---|---|---|
| `before` | commit `802c5f20`, the parent of the one that made the correction | `remoto-legacy-2b5-rng1-syn2-int1-strict1-nrv1` |
| `after` | commit `7741b26c` (2026-12-01), the correction | `remoto-legacy-2b5-rng1-syn2-int1-strict1-nrv1-hill1` |

The two builds differ in that commit alone, and the scenario and the seed are the same (the
`config.json` of the two runs has the same SHA-256). Run on 2026-12-22 on the laptop of the paper
(Intel i5-10210U, 20 GB, Windows 11, Java 25.0.2), with `-Xmx4g` and 4 threads, from two working
copies of the public repository, one at each commit, with the command-line runner built in each
(`mvnw -pl remoto-cli -am package`). The machine was running other tasks: the run time in
`runs.csv` is not a measure of performance.

The output files keep the names the simulator gives them, in Portuguese: `forca` (force),
`musculo-aceleracao` (muscle acceleration), `musculo-ativacao-s` (activation of the slow units),
`tendao-forca` (tendon force), `fuso-ia` (Ia rate of the spindle), `disparos` (spikes).

## What the figure and the text use

`node paper/scripts/figs-ni.js <folder> hill`, from the root of the repository, draws the figure
and prints the measures, which are those of the test, over the window from 600 to 800 ms:

| Measure | Before | After |
|---|---|---|
| Mean change of the soleus force from one sample to the next, in % of the mean | 52.9 | 0.00008 |
| Largest acceleration of the muscle (m/s^2) | 1040 | 0.002 |
| Activation of the slow units | 0.629 | 0.626 |
| Mean soleus force (N) | 2516 | 2287 |
| Largest Ia rate of the soleus spindle after 200 ms (Hz) | 1835 | 2 |

Before the correction the force of the muscle alternates between two values with a period of two
steps, from 249.55 ms on (the activation of the slow units passes 0.43 at 143 ms); the force of
the tendon and the torque, which integrate that of the muscle, hardly show the alternation (0.01%
between samples).

## Files

- `scenarios/aidp-force-task-s0-mvc.json`: the scenario that ran.
- `runs/<run>/`: `manifest.json`, `config.json`, `outputs.sha256` (the 151 outputs) and, in
  `results/`, the seven that the figure and the measures read.
- `index.py` writes `runs.csv` and checks the scenario, the seed, the engines and the hashes
  (`python -I index.py`).

To redo a run, build the public repository at each of the two commits and run

```
java -Xmx4g -jar remoto-cli/target/remoto-cli.jar run aidp-force-task-s0-mvc.json --threads 4 -o out
node paper/scripts/hash-run.js out paper/simulations/hill-muscle/runs/before/outputs.sha256
```
