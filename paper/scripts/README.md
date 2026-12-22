# Scripts for the figures and the run checks of the paper

*Section, table and figure numbers in this README are those of the single manuscript of
2026-12-14, before it was split into a software paper and a JCNS paper; the root README maps
them to the two papers.*

The `.js` scripts run with Node, with no dependencies. The simulations need JDK 25 (in the commands
below, `java` stands for the JDK 25 executable; give its full path if the `java` on your PATH is an
older version), and `pdf.js` needs Chrome or Edge.

**Two repositories.** These scripts and the hash files live in this repository,
https://github.com/remoto-simulator/remoto-paper-2027. The simulations and the patch run in the
public ReMoto repository (https://github.com/remoto-simulator/remoto), in a copy of it at tag
`v4.0.0` (Section 1). The `node` commands below run from the root of **this** repository; the
`java` and `mvnw` commands, from the root of that copy. Since the runs are passed by absolute path,
nothing else changes. The commands are written for PowerShell on Windows, where the runs of the
paper were made.

| File | What it does |
|---|---|
| `figs.js` (with `svg.js` and `lib.js`) | Generates `Fig3` to `Fig6` in SVG and HTML from the runs |
| `figs-ni.js` (with `svg.js`) | Generates the other figures of the software paper as adapted on 2026-12-22 (`Fig-hill`, `Fig-hreflex`, `Fig-step`, `Fig-forcevar`, `Fig-timing`) from the data kept in this repository, and prints the numbers that the text cites (Section 3) |
| `timing-tex.py` | Writes the rows of the table of computing times of the supplement from `paper/simulations/timing/timings.csv` |
| `pdf.js` | Prints each `Fig*.html` to a vector PDF |
| `stats.js` | Computes the numbers of Section 3.2 and Table 4 for one run |
| `hash-run.js` | SHA-256 of each output of a run (decompressed CSV); compares them with a file of hashes |
| `s17-full.sha256`, `s17-frozen-2016.sha256` | Hashes of the 49 outputs of the two runs used in the paper, with the engine of release 4.0.0 |
| `synapse-2016-switch.patch` | A switch that turns the 2016 synapse defect back on; applies only to tag `v4.0.0` (Section 1) |

## 1. Runs

The runs of the paper (Sections 3.2 and 3.3, Figs. 5 and 6, Table 4) use the engine of release
4.0.0, `remoto-legacy-2b5-rng1-syn1`, and only with it do the hashes at the end of this section
match. Run them in a copy of the ReMoto repository at tag `v4.0.0`, not in your working copy of it.
From the root of the ReMoto repository:

```powershell
git worktree add ..\remoto-v400 v4.0.0
```

The next commands run from the root of that copy (`..\remoto-v400`). At v4.0.0 the jar is named
`remoto-cli-4.0.0-SNAPSHOT.jar`, because the tag was cut before the version number was set.

```powershell
.\mvnw.cmd -pl remoto-cli -am package -DskipTests
```

The two folders must be named `s17-full` and `s17-frozen`, inside the same runs folder.

```powershell
java -jar remoto-cli\target\remoto-cli-4.0.0-SNAPSHOT.jar run scenarios\remoto-17-default-soleus-contraction.json --threads 4 -o <runs folder>\s17-full
```

With the 2016 defect: apply the patch to the same copy at tag `v4.0.0` (or to a second copy at the
same tag, `git worktree add ..\remoto-v400-2016 v4.0.0`, to keep the first one clean), build the
CLI again and run with the property set. Without the property, the patched program gives exactly
the outputs of the original. The patch applies only to that tag: at v4.1.0, v4.2.0, v4.2.1 and on
`master`, `git apply` fails at `SynapseGroup.java:116` (checked on 2026-12-08). The patch lives in
this repository, so `git apply` runs in the ReMoto copy and points here:

```powershell
git apply <path to this repository>\paper\scripts\synapse-2016-switch.patch
```

```powershell
.\mvnw.cmd -pl remoto-cli -am package -DskipTests
```

```powershell
java "-Dremoto.frozenStep=0.05" -jar remoto-cli\target\remoto-cli-4.0.0-SNAPSHOT.jar run scenarios\remoto-17-default-soleus-contraction.json --threads 4 -o <runs folder>\s17-frozen
```

Check that the runs are those of the paper. At tag `v4.0.0` the answer is `2 difference(s)`: the
tag writes 48 outputs, 47 with the hashes of these files, the catalogue different and without
`otg-ib-SOL` (a NaN series that the tag no longer writes). Only the program of 2026-11-22, commit
`f855a62`, answers `identical: 49 outputs`. The runs redone on 2026-12-14, and the reason for this,
are in `paper/simulations/default-scenario/`:

```powershell
node paper\scripts\hash-run.js <runs folder>\s17-full paper\scripts\s17-full.sha256
```

```powershell
node paper\scripts\hash-run.js <runs folder>\s17-frozen paper\scripts\s17-frozen-2016.sha256
```

The hashes hold for the engine `remoto-legacy-2b5-rng1-syn1`, that of release 4.0.0, and were
generated on Windows 11 with Oracle Java 25.0.2. With another engine they do not match. The paper
refers to the engine of 4.0.0 for these runs, so go back to tag `v4.0.0` instead of generating the
hashes again. The last column of Table 4 is another run, with the engine of release 4.1.0 (the
4.1.1 build, which has the same engine), and has no hashes here.

## 2. Figures and numbers

```powershell
node paper\scripts\figs.js <runs folder> <figures folder>
```

```powershell
node paper\scripts\pdf.js <figures folder>
```

The `Fig*.pdf` and `Fig*.svg` files are the figures of the manuscript. Figs. 3 and 4 are diagrams
and do not depend on the runs; Fig. 5 uses `s17-full`; Fig. 6 uses both. Figs. 1 and 2 are the
diagrams of the ReMoto site and are not made by these scripts.

```powershell
node paper\scripts\stats.js <runs folder>\s17-full
```

The outputs kept in `paper/simulations/default-scenario/runs/s17-full` and `.../s17-frozen` are the
ones that `figs.js` and `stats.js` read, so these commands also run on that folder, without new
simulations: `paper\simulations\default-scenario\runs` as `<runs folder>`.

## 3. The other figures of the software paper

The software paper was adapted on 2026-12-22 and describes release 4.8.0 of ReMoto. Its Figs. 1 to
4 are those of Section 2 (`Fig3` to `Fig6` of `figs.js`). Figs. 5 to 9 are made by `figs-ni.js`,
which reads only data kept in this repository, so no simulation is needed. From the root of this
repository:

```powershell
node paper\scripts\figs-ni.js <figures folder>
```

```powershell
node paper\scripts\pdf.js <figures folder>
```

| Figure of the paper | Name | Data |
|---|---|---|
| Fig. 5, the Hill-type muscle before and after its correction | `hill` | `paper/simulations/hill-muscle/` |
| Fig. 6, the recruitment curve of the H reflex before and after the correction of coincident events | `hreflex` | `paper/simulations/coincident-h-reflex/` |
| Fig. 7, the integration step and the seeds with release 4.8.0 | `step` | `paper/simulations/engine-4.8.0/` |
| Fig. 8, force variability | `forcevar` | `paper/simulations/variability/results/complement/records` and `results/cal30/records` |
| Fig. 9, computing times | `timing` | `paper/simulations/timing/timings.csv` |

A name after the folder makes only that figure (`node paper\scripts\figs-ni.js <figures folder> step`).
The script prints, for each figure, numbers that the text of the paper gives: the paired
differences and their confidence intervals, the order of convergence, the dispersion between seeds
and the ratios between computing times. The README of each data folder says how its runs were made
and where the other numbers of its section come from (for the H reflex, `analyze.py` of its folder).

The table of computing times of the supplement comes from the same file as Fig. 9:

```powershell
python -I paper\scripts\timing-tex.py paper\simulations\timing\timings.csv
```
