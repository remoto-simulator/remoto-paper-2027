# ReMoto 4 papers: simulations and analyses

This repository holds the simulations behind two papers on ReMoto 4, together with the scripts
that turn them into the numbers, tables and figures of the papers: a software paper on the simulator
and how it was tested (first written for PLOS Computational Biology and, since 2026-12-22, adapted
for Neuroinformatics) and a paper that compares the model with open
human data and calibrates it (for the Journal of Computational Neuroscience). Both are in
preparation. ReMoto, the simulator, is at https://github.com/remoto-simulator/remoto.

**Status.** The repository is being assembled. The version that accompanies each submitted
paper will be archived on Zenodo with a DOI; until then files may be added or changed. The table
below gives the sections of the drafts of the two papers; the READMEs of the folders cite the
numbers of the single manuscript that preceded them, which the section "From the manuscript to the
two papers" maps.

## Contents

| Folder | In the papers | What it holds |
|---|---|---|
| `paper/simulations/default-scenario/` | Software paper, Sections 3.1 and 3.2: equivalence and repeatability, the default scenario (Fig. 3) and the synaptic conductances that did not decay (Fig. 4 and Table 1) | 8 runs |
| `paper/simulations/campaign/` | Software paper, Sections 3.2 to 3.4 (S1 Text, Sections S26 to S30): the measurements of the test campaign | the records of 80 runs, with the outputs of 11, and the analysis scripts that measured them |
| `paper/simulations/variability/` | Software paper, Section 3.5, and JCNS paper, Section 3.1.1: force variability across contraction levels | the records of 366 runs and the build of the engine that ran them |
| `paper/simulations/coherence/` | JCNS paper, Section 3.1.2: common input to the motor units (Fig. 3 and Table 1) | the runs with seed 1 |
| `paper/simulations/m-wave/` | Software paper, Section 3.6, and JCNS paper, Section 3.1.4: the H reflex and the M wave of the public scenario, among the inherited behaviors | the runs and the measurements |
| `paper/coherence/` | JCNS paper, Section 3.1.2 | the analysis that turns the coherence runs and the human data into the numbers, the table and Fig. 7 |
| `paper/scripts/` | Software paper, Figs. 3 and 4, and the checks of Section 3.1 | the figure scripts, the hashing tool and the reference hashes |
| `paper/simulations/corticomuscular/` | JCNS paper, Section `sec:cmc`: the descending command against corticomuscular coherence and pyramidal tract neurons (issue 101) | 46 runs, the measures of the people and of the pyramidal tract neurons, and the report |
| `paper/simulations/hill-muscle/` | Software paper as adapted on 2026-12-22, Fig. 5: the Hill-type muscle before and after its correction | 2 runs |
| `paper/simulations/coincident-h-reflex/` | Software paper as adapted on 2026-12-22, Fig. 6: the recruitment curve of the H reflex before and after the correction of coincident synaptic events | 40 sweeps |
| `paper/simulations/engine-4.8.0/` | Software paper as adapted on 2026-12-22, Fig. 7: the integration step and the seeds with release 4.8.0, and the checks of the earlier results with that release | the measures and the output of each batch |
| `paper/simulations/timing/` | Software paper as adapted on 2026-12-22, Fig. 9: computing times against the version of ReMoto in Fortran and against MyoGen | 22 runs and the scripts of the measurement |

`paper/simulations/README.md` describes the common layout of a study folder, and each folder has
a README of its own.

Still to come: the runs and the analysis of Section 3.10.3 (the H reflex and the M wave across
pulse widths, compared with the data of Krenn et al., 2026), and the coherence runs with further
seeds.

## The software paper as adapted on 2026-12-22

On 2026-12-22 the software paper was adapted for Neuroinformatics and came to describe release
4.8.0 of ReMoto. Its figures and tables read these folders:

| In the paper | Script | Data |
|---|---|---|
| Figs. 1 and 2, architecture and parallel update | `paper/scripts/figs.js` (`Fig3`, `Fig4`) | diagrams, no data |
| Figs. 3 and 4 and Table 1, the default scenario and the synapses of 2016 | `figs.js` (`Fig5`, `Fig6`), `stats.js` | `paper/simulations/default-scenario/` |
| Fig. 5, the Hill-type muscle | `paper/scripts/figs-ni.js hill` | `paper/simulations/hill-muscle/` |
| Fig. 6, coincident events on the H reflex | `figs-ni.js hreflex` | `paper/simulations/coincident-h-reflex/` |
| Fig. 7, the integration step and the seeds | `figs-ni.js step` | `paper/simulations/engine-4.8.0/` |
| Fig. 8, force variability | `figs-ni.js forcevar` | `paper/simulations/variability/` |
| Fig. 9 and the table of computing times of the supplement | `figs-ni.js timing`, `timing-tex.py` | `paper/simulations/timing/` |

Table 2 (the four defects and since when each was in the code) and Table 3 (the scope of ReMoto
and of other packages) were made by hand from the public sources that the paper cites. The section
and figure numbers of the table of contents above, and of the mapping at the end of this README,
are those of the draft of 2026-12-14.

## What a run records

Each stored run has the scenario as the engine wrote it (`config.json`), the manifest that ReMoto
writes with every run (engine version, seed, SHA-256 of the scenario, start and end times), the
SHA-256 of every output of the run (`outputs.sha256`), and only the outputs that the analysis reads
(`results/*.csv.gz`). The full outputs are not stored: a single run can write hundreds of
megabytes. They can be regenerated by running the scenario with the same seed on the same engine
version, and `paper/scripts/hash-run.js` checks the regenerated outputs byte for byte against
`outputs.sha256`:

```powershell
node paper/scripts/hash-run.js <rerun folder> paper/simulations/<study>/runs/<run>/outputs.sha256
```

The engine version recorded in each manifest names the release of ReMoto that reproduces the run.

## Human data

The human data used in the comparisons are not redistributed here. They are available from their
sources:

- Hug F, Del Vecchio A, Avrillon S, Farina D, Tucker K (2020). Muscles from the same muscle group
  do not necessarily share common drive: evidence from the human triceps surae (data). figshare,
  https://doi.org/10.6084/m9.figshare.12126627.v1, CC BY 4.0. The article is
  https://doi.org/10.1152/japplphysiol.00635.2020.
- Krenn M, Gordineer E, Stokic D (2026). Dataset. figshare,
  https://doi.org/10.6084/m9.figshare.31946604, CC BY 4.0. The article is
  https://doi.org/10.1152/jn.00147.2026.
- Zicher B, McGeady C, Farina D, Murks N, Divjak M (2025). EEG + high-density surface EMG
  recordings of right tibialis anterior muscle during isometric ankle dorsiflexion (HybridNeuro
  project). Digital Library of the University of Maribor, version 1.0.0,
  https://dk.um.si/IzpisGradiva.php?lang=eng&id=96397 (handle 20.500.12556/DKUM-96397), CC BY 4.0.
- Turner R, Pasquereau B, DeLong MR (2026). Pyramidal tract and corticostriatal neuron recordings
  in MPTP-treated macaque performing visuomotor tasks. DANDI Archive, dataset 001636, version
  0.261124.1906, https://doi.org/10.48324/dandi.001636/0.261124.1906, CC BY 4.0 (recordings of
  monkeys).

The measurements derived from them that are stored here, such as the coherence of the human motor
units in `paper/coherence/coherence.json`, are shared under the same license, with attribution to
those sources.

## Licenses

- Scripts: MIT (`LICENSE`).
- Data, that is, scenarios, manifests, outputs, hashes, tables and measurements: Creative Commons
  Attribution 4.0 International (`LICENSE-data`).
- `paper/simulations/variability/engine/remoto-cli-gam1.jar` is a build of ReMoto, which is under
  the MIT license.

## From the manuscript to the two papers

Until 2026-12-14 the work was one manuscript. It was then split in two: a software paper on the
simulator and how it was tested, for PLOS Computational Biology, and a paper that compares the
model with open human data and calibrates it, for the Journal of Computational Neuroscience (JCNS).
The READMEs of the folders still cite the numbers of the single manuscript; this table gives where
each item is in the drafts of the two papers of 2026-12-14. The numbers will change as the papers
are revised.

| Single manuscript | Software paper (PLOS Comput Biol) | JCNS paper |
|---|---|---|
| Section 1, Introduction | Section 1 (in full: S1 Text, Section S13) | Section 1 |
| Section 2.9, simulations reported here | Section 2.8 (S22) | Section 2.3 |
| Section 2.10, comparisons with human data | - | Section 2.4 |
| Section 3.1, equivalence and repeatability | Section 3.1 (S23) | - |
| Section 3.2, the default scenario; Fig. 5 | Section 3.2, Fig. 3 (S24) | - |
| Section 3.3, the synapse defect; Fig. 6 and Table 4 | Section 3.2, Fig. 4 and Table 1 (S25) | Online Resource 1, Section S3 and Table S3 |
| Sections 3.4 to 3.6, gamma order, coincident events, Hill muscle; Table 5 | Section 3.2 (S26 to S28, Table S8) | Online Resource 1, Section S3 and Table S4 |
| Section 3.7, smaller corrections | Section 3.2 (S7) | Online Resource 1, Section S3 |
| Section 3.8, the integration step; Table 6 | Section 3.3 (S29, Table S9) | Online Resource 1, Section S2 and Table S2 |
| Section 3.9, physiological invariants; Table 7 | Section 3.4 (S30, Table S10) | Section 3.1, in summary |
| Section 3.10.1, force variability | Section 3.5 (S31) | Section 3.1.1 |
| Section 3.10.2, coherence; Fig. 7 and Table 8 | - | Section 3.1.2, Fig. 3 and Table 1 |
| Section 3.10.3, H reflex and M wave; Table 9 | - | Section 3.1.3 and Table 2 |
| Section 3.11, inherited behavior | Section 3.6 (S32) | Section 3.1.4 (Online Resource 1, Section S5) |
| Table 2, engine suffixes | Table S6 | Online Resource 1, Table S1 |
| Figs. 1 and 2, the model | Figs. S1 and S2 | Figs. 1 and 2 |
| Figs. 3 and 4, architecture and parallel update | Figs. 1 and 2 | - |
| Supplement, Sections S1 to S11 | S1 Text, Sections S1 to S11 | parts in Online Resource 1, Sections S1 to S5 |

In the software paper, "S1 Text" is its supporting information; in the JCNS paper, "Online
Resource 1" is its electronic supplementary material.

## Citation

Please cite the papers once they are published. To cite this repository, use `CITATION.cff`, and the
DOI of the archived version once there is one. ReMoto itself is archived at
https://doi.org/10.5281/zenodo.24488862 (concept DOI, always the latest version).
