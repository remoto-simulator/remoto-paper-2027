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

## Twenty more seeds, 34 to 53

With ten seeds the interval of the mean change included zero. To find out whether the fall is
real, seeds 34 to 53 were run on 2026-12-22 at both steps, in four batches of ten
(`raw/s24-passo-0.05-s34a43/`, `raw/s24-passo-0.025-s34a43/`, `raw/s24-passo-0.05-s44a53/` and
`raw/s24-passo-0.025-s44a53/`, with `--seed 34 --seeds 10` and `--seed 44 --seeds 10`), and
`collect.py` adds them to the first ten in `seeds-and-step.csv`:

| seed | 0.05 ms (N) | 0.025 ms (N) | change |
|---|---|---|---|
| 34 | 305.551 | 314.960 | +3.08% |
| 35 | 320.800 | 319.809 | −0.31% |
| 36 | 318.550 | 314.910 | −1.14% |
| 37 | 309.608 | 305.060 | −1.47% |
| 38 | 304.564 | 293.925 | −3.49% |
| 39 | 325.398 | 314.151 | −3.46% |
| 40 | 295.259 | 291.593 | −1.24% |
| 41 | 309.724 | 305.254 | −1.44% |
| 42 | 310.925 | 303.546 | −2.37% |
| 43 | 311.707 | 306.300 | −1.73% |
| 44 | 300.000 | 300.421 | +0.14% |
| 45 | 312.380 | 305.813 | −2.10% |
| 46 | 318.610 | 310.890 | −2.42% |
| 47 | 306.497 | 305.992 | −0.16% |
| 48 | 325.877 | 321.883 | −1.23% |
| 49 | 301.315 | 294.437 | −2.28% |
| 50 | 323.469 | 320.352 | −0.96% |
| 51 | 314.154 | 307.867 | −2.00% |
| 52 | 317.687 | 306.759 | −3.44% |
| 53 | 317.201 | 306.292 | −3.44% |

With the thirty seeds, 24 to 53:

- **The fall is real.** Paired by seed, the force changes by −1.34 ± 1.49% (mean and standard
  deviation), from −3.49% to +3.08%, downward in 26 of the 30. The 95% interval of the mean change
  goes from −1.90 to −0.78% (Student's t, 29 degrees of freedom; p = 3 × 10⁻⁵; sign test,
  p = 6 × 10⁻⁵).
- **The three blocks agree:** −0.87% (24 to 33), −1.36% (34 to 43) and −1.79% (44 to 53); they do
  not differ beyond chance (analysis of variance, p = 0.40).
- **The dispersion between seeds is 3.5%**, not the 4.8% of the first ten: at the default step,
  313.0 ± 11.0 N (the 95% interval of the standard deviation itself goes from 2.8 to 4.7%); at half
  the step, 308.8 ± 10.5 N (3.4%). The two steps correlate at 0.91. With 3.5%, telling apart two
  conditions that differ by 5% takes 9 seeds each, and 2% takes 50 (two-sided t test at 5%, power
  of 80%).

What these runs do not say. A pair shares the seed and not the input, because the tracts draw once
per step. A mean different from zero shows that the step shifts the force of this scenario, but not
by what route: the integration, or the draws made once per step. With the input fixed, on the other
scenario and without afferents, the first halving changed the force by −0.075%, eighteen times
less. Nor do they say whether halving the step again continues the fall: were it of first order,
the error at the default step would be about twice the change, which was not measured.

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
