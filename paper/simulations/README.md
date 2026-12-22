# Simulations of the paper

*Section, table and figure numbers in this README are those of the single manuscript of
2026-12-14, before it was split into a software paper and a JCNS paper; the root README maps
them to the two papers.*

One folder per study of the paper. Each one holds the scenarios, the record of each run and the
outputs that the analysis reads, so that the numbers of the text, the tables and the figures can be
recomputed without running the simulator again, and the runs can be redone and checked byte for
byte.

The simulator is ReMoto, https://github.com/remoto-simulator/remoto; "issue N" below refers to
https://github.com/remoto-simulator/remoto/issues/N.

## How each study is organized

```
simulations/<study>/
  README.md            what was run, what for, how to redo it and check it
  index.py             writes runs.csv from the manifests (standard library only)
  runs.csv             one row per run: scenario, hashes, engine, seed, duration, run time
  scenarios/<run>.json
  runs/<run>/
    manifest.json      the manifest that ReMoto writes: engine, seed, SHA-256 of the scenario, timestamps
    config.json        the scenario as the engine wrote it; its SHA-256 is the one in the manifest
    outputs.sha256     SHA-256 of every output of the run (decompressed CSV), from paper/scripts/hash-run.js
    results/           only the outputs that the analysis reads, as ReMoto wrote them (.csv.gz)
```

The complete outputs are not in this repository: a 16 s run of the force-variability scenario
writes about 350 MB (mostly the membrane signals of a few motoneurons and the EMG). They can be
regenerated from the scenario, the same engine and the same seed, and `outputs.sha256` checks the
result:

```
node paper/scripts/hash-run.js <rerun folder> paper/simulations/<study>/runs/<run>/outputs.sha256
```

Some folder and file names are in Portuguese and are kept as they are: `conferencias/` ("checks"),
`pacote-*` ("package", a batch of runs), `saida-*` ("output"), `guardar.py` ("store"),
`medidas.py` ("measures"), `cenarios.py` ("scenarios") and `plano.csv` ("plan"). The output files
keep the names ReMoto gives them, for example `disparos-*` (spike times), `forca-*` (force),
`emg-bruto-*` (raw EMG) and `catalogo.csv` (the catalogue of the outputs of a run).

## Studies

| Study | Where it enters the paper | Folder | Status |
|---|---|---|---|
| Coherence of the motor units (issue 95) | Section 3.10.2 "Common input to the motor units", Fig. 7, Table 8 | `coherence/` | Complete: 60 runs (the nine conditions with seed 1; five of them also with seeds 2, 3 and 4; the three levels of isometric force, 10, 30 and 50% MVC, with seeds 1 to 4, without a slow input and with an input of each muscle's own at 2 and 5%) |
| Default scenario and the synapse defect (configuration 17, seed 17, engine of release 4.0.0) | Sections 3.2 "Example: the default scenario" and 3.3 "First defect: synaptic conductances that did not decay", Figs. 5 and 6, Table 4; the checks of Section 3.1 "Equivalence and repeatability" | `default-scenario/` | Complete: 8 runs, redone on 2026-12-14; tag `v4.0.0` writes 48 of the 49 outputs in the hash files of `paper/scripts/`, and commit `f855a62` all 49 (see its README) |
| Measures of the test campaign (2026-11-28 to 2026-12-01) | Sections 3.5 "Third defect: coincident synaptic events lost charge" to 3.9 "Physiological invariants" | `campaign/` | Partial: the record of the 80 runs that still exist, with the outputs of 11. The outputs of the other 69 (about 300 MB of what the analysis reads) are not in this repository; what the analysis took from them is in `campaign/conferencias/`. The other numbers come from tests of the public ReMoto repository or from runs that were not kept; the README says which is which, number by number |
| Force variability at several levels (issue 25, engine `...-hill1-gam1`) | Section 3.10.1 "Force variability across contraction levels" | `variability/` | Complete in its records: 366 runs. The script deleted each run, so in place of the manifest and the outputs there is the record of each run, and the scenarios checked against the engine; the originals are kept outside this repository |
| M wave and H reflex of the inherited scenario (issue 120, engine `...-gnp1-rate1`) | Section 3.11 "Inherited behavior, preserved and documented" (the item *H reflex and M wave*) | `m-wave/` | Complete: 260 runs (52 intensities x 5 seeds), with the outputs that the analysis reads; the scenario of each run is its `config.json`, with no `scenarios/<run>.json` (see its README) |
| ΔF of the persistent inward currents in a triangular contraction of the tibialis anterior (issue 96, engine `...-gnp1-rate1`) | Section 16 of `MODEL-NOTES.md` of ReMoto; whether and where it enters the paper is for the authors | `delta-f/` | Complete: 5 runs (public scenario A13 `delta-f-ta-triangle`, seeds 1 to 5), with the catalogue, the spikes of the TA and the torque; the scenario of each run is its `config.json` (see its README) |
| Recruitment and rate coding against decomposed motor units (issue 94, engine `...-gnp1-rate1`) | Section 15 of `MODEL-NOTES.md` of ReMoto; planned for the paper, its section not chosen yet | `recruitment/` | Complete: 40 runs (public scenarios A11 and A12 at 10, 30 and 50% of the maximal torque x 5 seeds, and A11 also at 70 and 80%), with the catalogue, the torque and the spikes of the motoneurons; the scenario of each run is its `config.json` (see its README) |
| The descending command against corticomuscular coherence and pyramidal tract neurons (issue 101, engine `...-rate1-fw1`) | Section 26 of `MODEL-NOTES.md` of ReMoto; JCNS paper, Section `sec:cmc` | `corticomuscular/` | Complete: 46 runs (the grid of 24 commands at 20% with seed 1, the published command and the best one of the grid at 15 to 30% with seeds 1 to 3), with the outputs of two; the measures of the 56 contractions of the people and of the 160 pyramidal tract neurons; the scenario of each run is its `config.json` |
| The Hill-type muscle at a maximal command, before and after its correction (the commit of the correction and its parent) | Software paper as adapted on 2026-12-22, the fourth defect and Fig. 5 | `hill-muscle/` | Complete: 2 runs, with the outputs that the figure reads |
| Coincident synaptic events on the recruitment curve of the H reflex (the commit of the correction and its parent; protocol of Cisi and Kohn, 2008, on configuration 18 of the original database) | Software paper as adapted on 2026-12-22, the section on coincident events and Fig. 6 | `coincident-h-reflex/` | Complete: 40 sweeps (two programs, two steps, ten seeds), as the summary of each sweep; layout of its own |
| The integration step and the seeds with release 4.8.0 (the fixed-realization ladder, ten seeds of the stretch-reflex scenario at the default step and at half of it, and the checks of the default scenario and of the force variability) | Software paper as adapted on 2026-12-22, the section on the integration step and Fig. 7 | `engine-4.8.0/` | Complete; layout of its own |
| Computing times against the version of ReMoto in Fortran and against MyoGen, measured on 2026-12-22 on a machine that was in use | Software paper as adapted on 2026-12-22, the comparison with other packages and Fig. 9 | `timing/` | Complete: 22 runs, with the scripts of the measurement; to be measured again on an idle machine; layout of its own |

The `variability/` folder has a layout of its own, which its README explains: no `runs/`, with the
records in `results/`. In `campaign/`, the runs are in `runs/<package>/<run>`, under the names they
had in the campaign, whose scripts are not part of this repository.
