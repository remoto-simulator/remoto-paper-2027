# The descending command against corticomuscular coherence and pyramidal tract neurons (issue 101)

The descending command of ReMoto treated as a latent input, against two open datasets: the
intervals of the pyramidal tract neurons of two monkeys (Turner, Pasquereau and DeLong,
DANDI:001636, version 0.261124.1906, https://doi.org/10.48324/dandi.001636/0.261124.1906, CC BY 4.0)
and the EEG with the high-density EMG of the tibialis anterior of seven people at 15 to 30% of the
MVC (Zicher, McGeady, Farina, Murks and Divjak, Digital Library of the University of Maribor,
https://dk.um.si/IzpisGradiva.php?lang=eng&id=96397, CC BY 4.0). The comparison is in section 26 of
`MODEL-NOTES.md` of ReMoto ([issue #101](https://github.com/remoto-simulator/remoto/issues/101)),
and in the paper in Section `sec:cmc`. The data of the people and of the monkeys are not here: they
are cited, and recorded in `datasets/zicher2025.md` and `datasets/turner2026.md` of ReMoto. What is
here are the measures derived from them, under the same licence, and the runs of ReMoto.

Run on 2026-12-16 and 17 with the `remoto-cli` jar of commit `e9264f17` of ReMoto (`master`),
engine `remoto-legacy-2b5-rng1-syn2-int1-strict1-nrv1-hill1-gam1-ap1-trc1-gnp1-rate1-fw1`, step
0.05 ms, Java 25.0.5, on an AMD Ryzen 5 7500X3D with 12 threads under Windows 11, one run at a time.

## What was run

The two scripts are examples of the Python package of ReMoto: `python/examples/pyramidal_tract_isi.py`
and `python/examples/corticomuscular_coherence.py` (their docstrings give the methods in full).

- **The pyramidal tract neurons** (`ptn.json`, `ptn.md`): the 164 units of the 439 files whose
  projection type starts with `pyramidal_tract`, their intervals in the hold before each movement,
  the coefficient of variation (CV) and the local variation (LV) of the intervals, and the orders of
  the gamma processes with the same CV and LV.
- **The people** (`people/<subject>-<level>-<repetition>.json`, 56 contractions): the motor units
  decomposed from the HD-EMG (the dataset has none), their median rate and CoV, the coefficient of
  variation of the force, the coherence between the cumulative spike trains (CSTs) of two groups of
  units, and the coherence of the EEG (the Laplacian of Cz) with the CST. The spike times of the
  decomposed units are not here; the decomposition is redone by the script from the downloaded files.
- **ReMoto** (`runs/`, `records/`): the public scenario A11 (`recruitment-ta-trapezoid`), the rate
  of its tract `CM_flex` a series `r · (1 + d · s(t) + b · β(t))` (`MEAN` 0), with `r` the rate that
  gives the level, `s` noise below 5 Hz and `β` noise from 15 to 30 Hz, each of unit SD and drawn
  from the seed:
  - the grid, at 20% with seed 1: `d` of 0, 1, 2 and 5% by `b` of 0, 2.5, 5 and 10% at gamma order 4,
    and orders 1 and 10 at `d` of 0 and 2% and `b` of 0 and 5% (`grid-*`, 24 runs);
  - the command as published (`d` = `b` = 0, order 4) at 15, 20, 25 and 30% with seeds 1 to 3, and
    the one command of the grid within the range of the people at 20% with seed 1, `d` = 1%, `b` =
    2.5%, order 4, the same (`level*`; the run at 20% with seed 1 of each is its `grid-*` run).

  The rate of a run with a modulation or another order comes from short runs of 6 s, recorded in
  the `probe` field of its record.
- **The report** (`report.md`, `summary.json`): the tables of the people and of each run against
  the people of the level nearest its torque.

Some names here are in Portuguese and are kept as they are: `guardar.py` ("store"); among the ReMoto
outputs, `disparos-TA` (the spike times of the motoneurons of the tibialis anterior) and
`catalogo.csv` (the catalogue of the outputs of a run).

## What is in each run

`runs/<run>/` holds `manifest.json` and `config.json` as ReMoto wrote them and `outputs.sha256`,
the SHA-256 of each output that the analysis reads (`catalogo`, `disparos-TA`, `torque`, as
decompressed CSV); the run kept only those. `results/` holds them for the two runs at 20% with seed
1 of the published command (`grid-d0-b0-k4`) and of that one (`grid-d0.01-b0.025-k4`); the
others are regenerated from their `config.json` and checked against their `outputs.sha256`.
`index.py` checks every run (the SHA-256 of `config.json` against the manifest, the seed, the
status and the engine against the record, and the kept outputs against `outputs.sha256`) and writes
`runs.csv`.

## How to redo it

From a checkout of ReMoto at `e9264f17` or later, with numpy and scipy, and the datasets
downloaded (the DANDI files read through the LINDI indexes of Neurosift, since the script needs no
HDF5 library):

```
python python/examples/pyramidal_tract_isi.py --dandi <NWB folder> --lindi <LINDI folder> --out <folder>
python python/examples/corticomuscular_coherence.py people --out <folder> --zicher <folder of S1.zip ... S7.zip>
python python/examples/corticomuscular_coherence.py run --out <folder> --jar remoto-cli.jar --keep catalogo,disparos-TA,torque
python python/examples/corticomuscular_coherence.py run --out <folder> --jar remoto-cli.jar --keep catalogo,disparos-TA,torque --command 0.01,0.025,4
python python/examples/corticomuscular_coherence.py report --out <folder>
```

`people` takes about 40 min for the 56 contractions; the runs, about 3 min each with the short runs.
`python -I guardar.py <folder> --ptn <folder> --outputs grid-d0-b0-k4,grid-d0.01-b0.025-k4` copies
the result here, and `python -I index.py` checks it.

## Licence

The measures in `people/`, `ptn.json`, `ptn.md`, `report.md` and `summary.json` derive from the two
datasets above, both CC BY 4.0, and are distributed under the same licence with that attribution.
The runs of ReMoto are CC BY 4.0, as the rest of the data of this repository.
