# Coincident synaptic events on the recruitment curve of the H reflex

The forty sweeps of the section on coincident events and of Fig. 6 of the software article: the
recruitment curve of the H reflex and of the M wave of the soleus, with the program of the commit
that corrected synaptic events falling in the same integration step and with that of its parent.

## The runs

| | |
|---|---|
| Protocol | Cisi and Kohn (2008, Fig. 14): pulses of 1 ms on the posterior tibial nerve, from 10 to 20 mA in steps of 0.5 mA |
| Configuration | configuration 18 of the original database (`scenarios/remoto-18-neuroscience-meeting-2012.json`, of 10 August 2012), identical in the two commits: 900 soleus motoneurons and 400 Ia afferents. It is not the configuration of the article of 2008 |
| `before` | commit `6f64652c` of the public repository, the parent of the correction |
| `after` | commit `889a890a` (29 November 2026), the correction; first released in 4.1.0 |
| Seeds | 1 to 10, with each program and at each step |
| Steps | 0.05 ms (`sweeps/step-0.05`) and 0.025 ms (`sweeps/step-0.025`, with `scenarios/remoto-18-step-0.025.json`, which differs from configuration 18 in the step only) |
| When and where | 21 December 2026, the laptop of the article (i5-10210U, 20 GB, Windows 11, Java 25.0.2), 4 threads |

The command of each sweep, with the command-line runner built at each commit:

```
java -Xmx2g -jar remoto-cli.jar sweep <scenario> --protocol hm --range 10:20:0.5 --nerve PTN --muscle SOL --seed <seed> --threads 4 -o <folder>
```

Each `sweep.csv` has one line per intensity: the intensity (mA), the peak-to-peak amplitude of the
M wave and of the H reflex in the EMG of the soleus (mV) and the number of motoneurons in each
response. The column names are those the program wrote, in Portuguese (`motoneuronios`,
motoneurons).

## What the figure and the text use

`node paper/scripts/figs-ni.js <folder> hreflex`, from the root of the repository, draws the figure
from `sweeps/step-0.05` and prints the mean maximal H reflex with the two programs (4.569 and
5.074 mV) and the paired difference (0.504 ± 0.108 mV, 95% confidence interval).

The other numbers of the section (the ratio to the largest M wave, the motoneurons added on the
ascending branch, the intensity of half height, the step of 0.025 ms) come from `analyze.py`, which
reads the forty sweeps and needs only the standard library of Python. From this folder:

```
python -I analyze.py sweeps 0.05 0.025 > result.md
```

`result.md` is its output: for each step, the mean curve with the paired difference at each
intensity, the measures of each curve and the values seed by seed; and, for each program, the
paired difference between the two steps.
