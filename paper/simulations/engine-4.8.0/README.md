# The runs of the software article with release 4.8.0

The software article cites release 4.8.0 (tag `v4.8.0`, engine
`remoto-legacy-2b5-rng1-syn2-int1-strict1-nrv1-hill1-gam1-ap1-trc1-gnp1-rate1-fw1-fat1-srs1-jnt1-pls1-fsc1-flt1-spm1-xtk1-tsw2-mfo1-fdp1-tsd1-sqo2-nsw1`),
and its runs were made with engines of different versions. This folder holds what was run with
release 4.8.0 on 22 December 2026 to learn what it changes in each result, and the measurements of
the section "Dependence on the integration step and on the seed" and of Fig. 7, which are its own.

## What release 4.8.0 changes in each result of the article

| Result | Engine of the measurement | With release 4.8.0 |
|---|---|---|
| Default scenario and the synapses of 2016 (Table 1, Figs. 3 and 4) | releases 4.0.0 and 4.1.0, on purpose: the table compares engines | The same run (configuration 17, 5 s, seed 17) gives the 48 outputs of release 4.1.0, byte for byte (`raw/default-scenario-hash.txt`) |
| Hill-type muscle (Fig. 5) | the commit of the correction and its parent, on purpose | Not rerun: the figure compares two programs |
| Coincident events on the H reflex (Fig. 6) | the commit of the correction and its parent, on purpose | Not rerun, for the same reason |
| Convergence with the step, fixed realization (Fig. 7a) | test campaign, 30 November 2026 | Rerun: the same differences between steps (`fixed-realization.csv`) |
| Dispersion between ten seeds (Fig. 7b) | `...-gam1-ap1`, 8 December 2026 | Rerun: the same mean, standard deviation and range; the 30-s reference of the scenario is the same line from release 4.3.0 to 4.8.0 |
| Half the step with the input redrawn (Fig. 7b) | test campaign (four seeds, the engine that followed the correction of coincident events): −1.71 ± 1.20% | Measured on the ten seeds: −0.87 ± 1.33%, 95% CI −1.82 to 0.08% (see below) |
| Force variability (Fig. 8) | `...-hill1-gam1`, the engine that preceded release 4.2.0 | Four runs repeated (gamma and Poisson commands of 2013, at 10 and 70% of the MVC, seed 1): the same measures (see below) |
| Computing times (Fig. 9) | 4.8.0 | Measured with it (`../timing/`) |
| Measurements of the test campaign with no figure in the article | the engine of the campaign | Not run again |

## The fixed-realization ladder

`scenarios/fixed-realization.json` is a variant of the default scenario made to separate the
discretization error from the change of realization: the descending tract draws Gaussian intervals
once per spike, not once per step, and the afferents are off. It is not a physiological scenario.
One simulated second, three seeds (17, 11 and 22), five steps from 0.05 to 0.003125 ms:

```
remoto converge scenarios/fixed-realization.json --refinements 5 --seed <s> --seeds 1 --window-ms 0: --threads 4
```

The output of each seed is in `raw/fixa-s<seed>.txt` (in Portuguese, as the tool printed it), and
`fixed-realization.csv` has the mean force of the soleus and the spikes at each step, with the
change from the coarser step as the tool computes it, without rounding. The order of convergence is
1.02 over the nine ratios between successive changes. The error that remains at the default step
depends on how the remainder beyond the finest step is extrapolated: 0.14 to 0.16% with a
first-order remainder; 0.14, 0.16 and 0.22% with the last ratio of each seed, which is
ill-conditioned when that ratio is near 1 (1.12 for seed 22). The first halving of the step moves
the force by -0.075 ± 0.008%. `converge` exits with code 3 for seed 22 because the first spike
moves by more than one step between the two finest steps: that is its verdict, not a failure, and
the ladder is complete.

## The ten seeds of the stretch-reflex scenario

`remoto-24-isb-2013-stretch-reflex`, the public scenario, 5 s, seeds 24 to 33, mean force of the
soleus over the whole run:

```
remoto sweep scenarios/remoto-24-isb-2013-stretch-reflex.json --param durationMs --values 5000 --seeds 10 --measure "sol_force=mean(forca-SOL)" --threads 4
```

`raw/s24-passo-0.05/sweep.csv` has the force of each seed, and `seeds-and-step.csv` gathers them:
mean 314.0 N, standard deviation 15.1 N (4.8% of the mean; the 95% interval of the standard
deviation itself goes from 3.3 to 8.8%), from 291.9 to 334.7 N. With that standard deviation,
telling apart two conditions that differ by 5% takes 16 seeds each (two-sided t test at 5%, power
of 80%).

`scenarios/remoto-24-step-0.025.json` is the same scenario with a step of 0.025 ms and nothing else
changed. The same ten seeds were run with it, in two batches (`raw/s24-passo-0.025-s24a27/` and
`raw/s24-passo-0.025-s28a33/`, the second with `--seed 28 --seeds 6`), and `collect.py` gathers them
in `seeds-and-step.csv`:

| seed | 0.05 ms (N) | 0.025 ms (N) | change |
|---|---|---|---|
| 24 | 321.696 | 311.147 | −3.28% |
| 25 | 293.571 | 292.476 | −0.37% |
| 26 | 334.747 | 333.062 | −0.50% |
| 27 | 313.525 | 311.359 | −0.69% |
| 28 | 326.126 | 319.344 | −2.08% |
| 29 | 313.235 | 317.758 | +1.44% |
| 30 | 291.939 | 293.644 | +0.58% |
| 31 | 301.032 | 298.460 | −0.85% |
| 32 | 311.839 | 306.630 | −1.67% |
| 33 | 332.529 | 328.270 | −1.28% |

Paired by seed, the force changes by −0.87 ± 1.33% (mean and standard deviation), and the 95%
interval of the mean change goes from −1.82 to 0.08% (Student's t, 9 degrees of freedom; p = 0.07).
Ten seeds do not tell the mean change from zero, and do not exclude one of up to 1.8%. A change of
step also changes the draws of the input, so a pair shares the seed and not the input; the forces
at the two steps correlate at 0.96. At half the step the ten forces are 311.2 ± 13.8 N (4.4%).
What these runs do not say: how much of the change comes from the step and how much from the
redrawn input. That would take this scenario with a fixed realization, which was not run.

## The four runs of the force variability

Run with `python/examples/force_variability.py` of the ReMoto repository and the command-line runner
of release 4.8.0 (`--groups gamma2013,poisson2013 --levels 10,70 --seeds 1`), and compared with the
records kept in `../variability/` by `python -I ../variability/index.py --compare <folder>
complement`. The result is in `raw/variability-compare.txt`, and the four new records in
`raw/variability-records/`: they differ from the kept ones only in the name of the engine and in the
SHA-256 of the scenario as the engine writes it; the measures of the torque, of the muscles and of
the tract are the same. The SHA-256 changes because the older engine wrote `config.json` with
Windows line endings (CR LF) and release 4.8.0 writes LF: running 5 ms of `gamma2013-10` with both
engines, the two files have the same content, field by field, and differ by 92 bytes, one per line.

## Files

| | |
|---|---|
| `collect.py` | reads `raw/` and writes `fixed-realization.csv` and `seeds-and-step.csv` (standard library only) |
| `raw/fixa-s*.txt` | the output of `remoto converge`, one per seed |
| `raw/s24-passo-*/sweep.csv` | the output of `remoto sweep` ("passo" is the step) |
| `raw/default-scenario-hash.txt` | the comparison of the default scenario with the hashes of release 4.1.0 (`paper/scripts/hash-run.js`) |
| `raw/variability-compare.txt` | the comparison of the runs of the force variability |
| `scenarios/` | the two scenarios that are not public ones |

`node paper/scripts/figs-ni.js <folder> step`, from the root of the repository, draws the figure
and prints the numbers that the text cites.
