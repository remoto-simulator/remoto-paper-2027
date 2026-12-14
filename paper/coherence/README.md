# Material for the paper: the common input to the motor units (ReMoto issue #95)

The analysis behind the coherence results of the paper: Sections 2.10.1 "Coherence of motor-unit
discharges", 3.10.2 "Common input to the motor units", 4.6 "Limitations" and 4.7 "Outlook", Fig. 7
and the coherence table. Everything here was measured on 2026-12-14. The study is ReMoto issue #95
(https://github.com/remoto-simulator/remoto/issues/95).

| File | What it is |
|---|---|
| `coherence_data.py` | Generates `coherence.json`, with all the numbers of the text, the table and the figure, from the runs and from the data of Hug et al. |
| `coherence.json` | The output of the script, which the text cites: `human` and `human_between` (the people), `model` (one tract, by depth) and `model_per_muscle` (one tract per muscle: `split`, `own`, `same`) |
| `tables.py` | Writes, from `coherence.json`, `table_coherence.tex` and `results_coherence.csv` (standard library only) |
| `results_coherence.csv` | One row per condition (the people and the nine runs), with more columns than the table: coherence with all the units, rates, coefficients of variation, number of cases, engine, seed and hash of each run |
| `fig_coherence.js` | Generates `Fig7` (SVG and HTML) from `coherence.json`, with the library `../scripts/svg.js` of the other figures |

The figure is 174 x 116 mm, like the other double-width figures of the paper. In the paper it is
drawn into `paper/figures`, which is not part of this repository: regenerate it into a folder of
your choice (see below). The manuscript text, its bibliography and the LaTeX table that `tables.py`
writes (`table_coherence.tex`) are not part of this repository.

The nine runs (scenarios, manifests, hashes of all the outputs and the outputs that the analysis
reads) are in `../simulations/coherence/`, with the `README.md` there.

## What the material shows

- With the number of units that an experiment decomposes (median of 3, 7 and 4 per group in the
  soleus and in the medial and lateral gastrocnemii), the coherence of the force-variability
  scenario from 1 to 5 Hz stays near chance (0.13 to 0.15), and that of the people does not
  (medians of 0.23, 0.61 and 0.56).
- A common slow modulation of the rate of the tract (below 5 Hz, with a standard deviation of 1 to
  10% of the mean rate) brings the coherence to the human values between 2 and 5% (in the soleus,
  between 1 and 2%), but the standard deviation of the torque goes to 1.04% and 2.65% of the MVC,
  against 0.46% (SD 0.18) in Watanabe et al. (2013). At 1%, the torque stays within the experiment
  and the coherence of the gastrocnemii below half of the human one.
- Between muscles, in the people, the coherence from 1 to 5 Hz stays near chance (medians of 0.13
  to 0.15 in the three pairs) and below that within the two muscles in 32 of 33 cases, with the
  same number of units in every group (half of those of the smaller muscle). In the model, it is
  equal to the coherence within muscles at every depth, because a single tract feeds the three
  muscles (panel f of Fig. 7).
- With one tract per muscle, each one with its own slow signal, the coherence within muscles stays
  like that of the common signal (0.35, 0.51 and 0.37 at 2%; 0.65, 0.76 and 0.72 at 5%) and the
  coherence between muscles stays at 0.06 to 0.13, as in the people. The torque fluctuates one
  fifth to one quarter less (0.83% and 1.92% of the MVC, against 1.04% and 2.65%), still above the
  experiment. The control with the same signal in the three tracts gives the same as the single
  tract (2.61%), so the difference comes from the independence of the signals, not from the split.
- The units of the model discharge at 20/s with a coefficient of variation of the intervals of
  0.04; those of the people, at 8 to 10/s with 0.14 to 0.21. This difference was not tested as a
  cause.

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
   (12.8 to 16.3 min on the laptop used for the paper, with `-Xmx8g`), and the `outputs.sha256` of
   each run checks the result with `../scripts/hash-run.js`.
3. `coherence_data.py` on the nine stored runs (about 2 min), then `tables.py`.
4. `node paper/coherence/fig_coherence.js paper/coherence/coherence.json out` and
   `node paper/scripts/pdf.js out`, where `out` is any folder of your choice. `pdf.js` prints every
   `Fig*.html` in the folder.

## Caveats

- **The sampling frequency of the data of Hug et al.** is not in the coherence files; the analysis
  assumes 2048 Hz. It changes the scale of the frequencies and of the rates, and with it the 1 to
  5 Hz band of the people; it does not change the coefficient of variation of the intervals. The
  files go from S1 to S18, without S2.
- **The condition is not the same**: the people perform a standing heel raise, and the model an
  isometric plantar flexion with the 40% command of Watanabe et al. (2013), which gives 47% of the
  MVC. A comparison by force level needs the raw recordings of Hug et al. (20 GB), which were not
  downloaded.
- **One seed, one realization of the common noise** at each depth. The test shows the direction and
  the order of magnitude; the dispersion across seeds was not measured. Runs with further seeds
  will be added in a later version of this repository.
- **The common noise is a choice of this test**, not a model: Gaussian, below 5 Hz, the same for the
  400 axons and the three muscles. What form to give the common drive (the band, the fraction,
  whether it enters through the rate of the tract or through trains with a common source, such as
  those of ReMoto issue #106, already in the `master` branch of ReMoto) is a modelling decision. The
  data between muscles point to a slow input of each muscle's own; one tract per muscle reproduces
  it, but the torque still fluctuates more than in the experiment. A fraction common to the three
  muscles was not tested.
