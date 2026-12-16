# Material for the paper: the common input to the motor units (ReMoto issue #95)

*Section, table and figure numbers in this README are those of the single manuscript of
2026-12-14, before it was split into a software paper and a JCNS paper; the root README maps
them to the two papers.*

The analysis behind the coherence results of the paper: Sections 2.10.1 "Coherence of motor-unit
discharges", 3.10.2 "Common input to the motor units", 4.6 "Limitations" and 4.7 "Outlook", Fig. 7
and the coherence table. Everything here was measured on 2026-12-14. The study is ReMoto issue #95
(https://github.com/remoto-simulator/remoto/issues/95).

| File | What it is |
|---|---|
| `coherence_data.py` | Generates `coherence.json`, with all the numbers of the text, the table and the figure, from the runs and from the data of Hug et al. |
| `coherence.json` | The output of the script, which the text cites: `human` and `human_between` (the people), `model` (one tract, by depth) and `model_per_muscle` (one tract per muscle: `split`, `own`, `same`) |
| `seeds_data.py` | Measures the 20 runs of the five main conditions (one tract at 0, 2 and 5%; a signal of its own per muscle at 2 and 5%; seeds 1 to 4) at the group sizes of the people stored in `coherence.json`, and summarizes each measure across the seeds (mean, SD, minimum, maximum) |
| `coherence_seeds.json` | The output of `seeds_data.py`: `runs` (the measures of each run, by condition and seed) and `summary` (across the seeds) |
| `tables.py` | Writes, from `coherence.json`, `table_coherence.tex` and `results_coherence.csv`; with `coherence_seeds.json` in the same folder, the table gives the mean across the seeds where there are four, and it also writes `results_coherence_seeds.csv` (standard library only) |
| `results_coherence_seeds.csv` | One row per run of the five conditions with four seeds |
| `results_coherence.csv` | One row per condition (the people and the nine runs of seed 1), with more columns than the table: coherence with all the units, rates, coefficients of variation, number of cases, engine, seed and hash of each run |
| `fig_coherence.js` | Generates `Fig7` (SVG and HTML) from `coherence.json`, with the library `../scripts/svg.js` of the other figures; with `coherence_seeds.json` as a third argument, panels e and f give the mean across the seeds and panel e also shows each seed |
| `levels_data.py` | Measures the people by level of force (the raw files of Hug et al. at 10, 30 and 50% MVC in isometric plantar flexion, 17 subjects), the 12 `level*-one-tract-d00*` runs (the published scenario with the 2013 command of the level, seeds 1 to 4) and the 24 `level*-per-muscle-own-*` runs (the same with one tract per muscle, each with a slow input of its own of 2 or 5%) with the same measure, and writes `coherence_levels.json` |
| `coherence_levels.json` | The output of `levels_data.py`: `human` (each contraction: window, force, units, coherence within and between muscles, spectrum from 0 to 60 Hz), `human_summary` (medians by level), `model` (each run) and `model_summary` (the mean and range of the four seeds), and `model_own` and `model_own_summary`, the same for the runs with an input of each muscle's own, by depth (`d02`, `d05`) and level |
| `levels_tables.py` | Writes, from `coherence_levels.json`, `results_coherence_levels.csv` (by level and muscle), `results_coherence_levels_between.csv` (by level and pair of muscles), `results_coherence_levels_own.csv` and `results_coherence_levels_own_between.csv` (the same for the runs with an input of each muscle's own, by depth) and a LaTeX table (standard library only) |
| `results_coherence_levels.csv`, `results_coherence_levels_between.csv`, `results_coherence_levels_own.csv`, `results_coherence_levels_own_between.csv` | The outputs of `levels_tables.py` |

The figure is 174 x 120.5 mm (116 mm without the seeds), like the other double-width figures of the paper. In the paper it is
drawn into `paper/figures`, which is not part of this repository: regenerate it into a folder of
your choice (see below). The manuscript text, its bibliography and the LaTeX table that `tables.py`
writes (`table_coherence.tex`) are not part of this repository.

The 60 runs (the nine conditions with seed 1, five of them also with seeds 2, 3 and 4, and the
three levels of force with seeds 1 to 4, without a slow input and with an input of each muscle's
own at 2 and 5%; scenarios, manifests, hashes of all the outputs and the
outputs that the analysis reads) are in `../simulations/coherence/`, with the `README.md` there.

## What the material shows

Where there are four seeds (one tract at 0, 2 and 5%; a signal of its own at 2 and 5%), the numbers
are the mean across them; the SD across the seeds was at most 0.06 for the coherence at the group
sizes of the people and at most 0.18% of the MVC for the SD of the torque. The other conditions are
seed 1.

- With the number of units that an experiment decomposes (median of 3, 7 and 4 per group in the
  soleus and in the medial and lateral gastrocnemii), the coherence of the force-variability
  scenario from 1 to 5 Hz stays near chance (0.12 to 0.15), and that of the people does not
  (medians of 0.23, 0.61 and 0.56).
- A common slow modulation of the rate of the tract (below 5 Hz, with a standard deviation of 1 to
  10% of the mean rate) brings the coherence to the human values between 2 and 5% (in the soleus,
  between 1 and 2%), but the standard deviation of the torque goes to 0.99% and 2.44% of the MVC,
  against 0.46% (SD 0.18) in Watanabe et al. (2013). At 1%, the torque stays within the experiment
  and the coherence of the gastrocnemii below half of the human one.
- Between muscles, in the people, the coherence from 1 to 5 Hz stays near chance (medians of 0.13
  to 0.15 in the three pairs) and below that within the two muscles in 32 of 33 cases, with the
  same number of units in every group (half of those of the smaller muscle). In the model, it is
  equal to the coherence within muscles at every depth, because a single tract feeds the three
  muscles (panel f of Fig. 7), and below both within values in only 13 of 36 cases of a pair, a
  depth and a seed.
- With one tract per muscle, each one with its own slow signal, the coherence within muscles stays
  like that of the common signal (0.36, 0.54 and 0.41 at 2%; 0.67, 0.79 and 0.71 at 5%) and the
  coherence between muscles stays at 0.09 to 0.10 on average (0.06 to 0.13 across the runs), below
  both within values in all 24 cases, as in the people. The torque fluctuates about one quarter
  less (0.76% and 1.79% of the MVC, against 0.99% and 2.44%, with no overlap between the seeds of
  the two forms), still above the experiment on average (at 2%, the seed with the lowest torque,
  0.61%, falls within the spread of the subjects). The control with the same signal in the three tracts gives the same as the single
  tract (2.61%), so the difference comes from the independence of the signals, not from the split.
- The units of the model discharge at 20/s with a coefficient of variation of the intervals of
  0.04; those of the people, at 8 to 10/s with 0.14 to 0.21. This difference was not tested as a
  cause.

### By level of force (measured on 2026-12-14)

The raw files of Hug et al. (2021) at 10, 30 and 50% MVC in isometric plantar flexion, 17 subjects,
three contractions per file, with `fsamp` 2048 Hz in every file. People: per contraction, the 10 s
centred on the plateau (the force low-passed at 1 Hz above rest plus half its height for 10 s or
more); the units that discharge in each of those ten seconds; the force low-passed at 25 Hz and
detrended, its SD in % MVC taking the mean of the window above rest as the level of the file (the
force is not calibrated); each subject the mean of its contractions, then the median over subjects.
Model: the published scenario without modulation and with the 2013 gamma command of the level,
seeds 1 to 4, from 6 to 16 s; the mean of the seeds.

- The torque SD of the model, with no slow input, is within the spread of the people at 10 and 30%
  (0.16 and 0.31% MVC, against medians of 0.15 [0.13, 0.17] and 0.37 [0.30, 0.43]) and below it at
  50% (0.37 against 0.62 [0.48, 0.70]). The 2013 command gives more torque than the level at all
  three (13.6, 35.3 and 59.3% MVC).
- The coherence from 1 to 5 Hz at the people's group sizes is 0.29 to 0.65 in the people at every
  level, and 0.10 to 0.16 in the model, at chance. With all its units the model gives 0.32 to 0.86.
- Between muscles, with half the units of the smaller muscle per group (medians of 1 to 3), the
  people are at 0.14 to 0.21 (0.12 in the two pairs of one subject at 10%), below both within values in 149 of 176 contractions; the model is at
  chance both between and within (0.10 to 0.12).
- The units of the model discharge at 14, 18 and 21/s with a coefficient of variation of 0.06 to
  0.04, against 7 to 13/s and 0.10 to 0.18.

### By level of force, with a slow input of each muscle's own (measured on 2026-12-16)

The scenarios above with one tract per muscle, each with the rate of the level modulated by a slow
signal of its own (seeds 95, 96 and 97 plus 10(k − 1) for seed k), at depths of 2 and 5%; seeds 1
to 4; the mean of the seeds.

- At 2% the torque SD is 0.39, 0.62 and 0.86% MVC, 2.6, 1.7 and 1.4 times the people's medians and
  above their third quartile with every seed at every level; at 5%, 0.92, 1.49 and 1.90 (3.1 to
  6.1 times).
- The coherence at the people's group sizes is 0.19 to 0.54 at 2%, below the people's medians in
  every muscle and level and inside their interquartile range in 5 of the 8 muscles and levels
  with more than one subject; at 5%, 0.44 to 0.80, above their third quartile in all 8.
- Between muscles the model is at chance (0.09 to 0.11) and below both within values with every
  seed and pair.
- So the coherence and the fluctuation of the force rise together with the depth, and at 2%, with
  the coherence still below the people's, the torque already fluctuates more than theirs at every
  level. Not tested: depths between 0 and 2%, an input shared in part between the muscles, and
  slower and less regular units.

## How to rerun

The full commands, from the runs to the numbers, are in `../simulations/coherence/README.md`. In
short:

1. The data of Hug et al. (2021): `IntraCoH.zip` and the three `Inter_COH_*.zip` of figshare
   12126627 (https://doi.org/10.6084/m9.figshare.12126627.v1; 6.2 and 6.7 MB, CC BY 4.0). They are
   not redistributed here: download them from figshare. Extract each zip into a folder with its own
   name (the same file name appears in more than one zip); the record of the dataset is in
   `datasets/hug2021jap.md` of the public ReMoto repository
   (https://github.com/remoto-simulator/remoto).
2. The runs need not be rerun to recompute the numbers: the outputs that the analysis reads are in
   `../simulations/coherence/runs/`. To rerun them, the scenarios are in
   `../simulations/coherence/scenarios/`, each one runs with the `remoto-cli.jar` of version 4.5.0
   (10.2 to 19.1 min on the laptop used for the paper, with `-Xmx8g`), and the `outputs.sha256` of
   each run checks the result with `../scripts/hash-run.js`.
3. `coherence_data.py` on the nine stored runs of seed 1 (about 2 min), `seeds_data.py` on the 20
   runs of the five main conditions, then `tables.py`.
4. `node paper/coherence/fig_coherence.js paper/coherence/coherence.json out paper/coherence/coherence_seeds.json` and
   `node paper/scripts/pdf.js out`, where `out` is any folder of your choice. `pdf.js` prints every
   `Fig*.html` in the folder.
5. By level of force: the three `Raw_*.zip` of the same figshare record (20.1 GB), each extracted
   to a folder with its own name; then `levels_data.py <folder with the Raw_* folders>
   coherence_levels.json ../simulations/coherence/runs` (about 1 min with the 36 runs by level) and `levels_tables.py`.

## Caveats

- **The sampling frequency of the data of Hug et al.** is not in the coherence files; the analysis
  assumes 2048 Hz, the `fsamp` read in each of the 122 raw files of the three levels of force (17
  subjects). The coherence files go from S1 to S18, without S2.
- **The condition is not the same** in the comparison above: the people perform a standing heel
  raise, and the model an isometric plantar flexion with the 40% command of Watanabe et al. (2013),
  which gives 47% of the MVC. The comparison by level of force puts the coherence and the force in
  one task and one set of people; there the force of the people is not calibrated, and the command
  of each level gives more torque than the level named.
- **Four seeds at most**, and only in the five main conditions; 1 and 10%, the split tract without
  modulation and the control with the same signal are one run each (seed 1). The spread across the
  four seeds changes none of the conclusions above.
- **The common noise is a choice of this test**, not a model: Gaussian, below 5 Hz, the same for the
  400 axons and the three muscles. What form to give the common drive (the band, the fraction,
  whether it enters through the rate of the tract or through trains with a common source, such as
  those of ReMoto issue #106, already in the `master` branch of ReMoto) is a modelling decision. The
  data between muscles point to a slow input of each muscle's own; one tract per muscle reproduces
  it, but the torque still fluctuates more than in the experiment. A fraction common to the three
  muscles was not tested.
