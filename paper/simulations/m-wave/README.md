# M wave and H reflex of the inherited scenario (issue #120)

The recruitment curve of the public scenario `projectfr-h-reflex-m-wave` (configuration 24: a 1 ms
pulse on the PTN, the posterior tibial nerve, at 5 ms; 50 ms runs; step of 0.05 ms), with the
current engine, at 52 intensities and five seeds: 260 runs, made on 2026-12-14. With kept runs, it
supports the numbers of Section 3.11 "Inherited behavior, preserved and documented" of the paper
(the M wave of 1.62 mV and the H reflex of 0.60 mV at 12 mA, the largest H/M of 41%), which earlier
came from engine 4.1.2 and from a batch that was not kept. It also adds the measures of clinical
reports that [issue #120](https://github.com/remoto-simulator/remoto/issues/120) put into ReMoto:
the amplitude from the baseline to the peak of the first phase, and the area of that phase.

The numbers quoted in the paper were taken from the `sweep.csv` and `runs.csv` of this folder by a
short script that is not part of this repository.

Some names here are in Portuguese and are kept as they are: `guardar.py` ("store"), `medidas.py`
("measures") and `scenarios/plano.csv` ("plan"). Among the ReMoto outputs, `disparos` means spike
times and `emg-bruto` the raw EMG. The commands below run from this folder,
`paper/simulations/m-wave/`.

## What was run

- **Scenario:** `scenarios/projectfr-h-reflex-m-wave.json`, the one in the public ReMoto repository
  (https://github.com/remoto-simulator/remoto) at commit `29cec6dd` (branch
  `feature/120-amp-area`), byte for byte as Git stores it. The scenario has not changed since
  `master` `a9959db4`.
- **Plan:** `scenarios/plano.csv`, one row per run: the intensity of the PTN pulse
  (`NERVE:CD_NERVE=PTN:PEAK`) from 8 to 20 mA in steps of 0.25, plus 22, 25 and 30 mA, at seeds 1
  to 5. Nothing else changes: `index.py` checks that each `config.json` is the public scenario with
  only those two cells changed.
- **Engine:** `remoto-legacy-2b5-rng1-syn2-int1-strict1-nrv1-hill1-gam1-ap1-trc1-gnp1-rate1`, the
  `remoto-cli` jar of that commit. Issue #120 only adds measures: the outputs are those of `master`.
- **Command** (Java 25.0.5, AMD Ryzen 5 7500X3D, Windows 11; 2 min 27 s for the 260, with another
  Java process running at the same time):

```
java -jar remoto-cli.jar sweep scenarios/projectfr-h-reflex-m-wave.json --design scenarios/plano.csv --keep-runs \
  --measure "M_p2p=p2p(emg-SOL,7,25)" --measure "H_p2p=p2p(emg-SOL,25,55)" \
  --measure "M_units=units(disparos-SOL,7,25)" --measure "H_units=units(disparos-SOL,25,55)" \
  --measure "Ia_SOL=units(disparos-SOL-Ia,5,50)" \
  --measure "M_p2p_bruto=p2p(emg-bruto-SOL,7,25)" --measure "H_p2p_bruto=p2p(emg-bruto-SOL,25,55)" \
  --measure "M_amp=amp(emg-bruto-SOL,5,25,5)" --measure "M_area=area(emg-bruto-SOL,5,25,5)" \
  --measure "M_lat=latency(emg-bruto-SOL,5,25,5)" --measure "M_dur=duration(emg-bruto-SOL,5,25,5)" \
  --measure "H_amp=amp(emg-bruto-SOL,25,55,5)" --measure "H_area=area(emg-bruto-SOL,25,55,5)" \
  --measure "H_lat=latency(emg-bruto-SOL,25,55,5)" --measure "H_dur=duration(emg-bruto-SOL,25,55,5)" \
  -o <batch folder>
python -I guardar.py <batch folder>
python -I index.py
python -I medidas.py
```

The peak-to-peak measures use the windows of `remoto sweep --protocol hm` (M from 2 to 20 ms after
the pulse, H from 20 to 50 ms), on `emg-SOL`, as in the paper. The run ends at 50 ms, so the H
window in fact goes only up to 50 ms. The clinical-report measures use `emg-bruto-SOL`, without the
50 to 1000 Hz filter, with the baseline at the mean before the pulse (zero) and the onset of the
response at 5% of the largest distance from the baseline in the window.

## The files

| File | What it is |
|---|---|
| `scenarios/projectfr-h-reflex-m-wave.json` | The public scenario |
| `scenarios/plano.csv` | The plan given to `--design`: intensity and seed of each run |
| `sweep.csv` | The table that ReMoto wrote: intensity, seed, engine and the 15 measures, six significant digits |
| `runs/s<seed>-<mA>mA/` | Each run: `manifest.json`, `config.json`, `outputs.sha256` (its 56 or 57 outputs) and, in `results/`, `emg-SOL`, `emg-bruto-SOL` and the spikes of the motoneurons and of the Ia afferents of the soleus, when there were spikes |
| `runs.csv` | One row per run (`index.py`) |
| `guardar.py` | Copies the runs of the batch into `runs/` and writes the `outputs.sha256` of each one |
| `index.py` | Writes `runs.csv` and checks scenario, manifest and kept outputs |
| `medidas.py` | Recomputes the 3900 measures of `sweep.csv` from the kept outputs, in Python, with the definitions of ReMoto, and compares them |

One difference from the layout described in `../README.md`: there is no `scenarios/<run>.json` per
run. The scenario of each run is its `config.json`, which `index.py` checks against the manifest and
against the public scenario plus the row of the plan. Repeating 260 copies of 138 kB would add
nothing.

## How to check

- `python -I index.py` and `python -I medidas.py`, with the standard library only. On 2026-12-14
  they printed "260 runs; every config.json matches its manifest and is the public scenario ...
  every kept output matches outputs.sha256" and "3900 measures from 260 runs: sweep.csv is what the
  kept outputs give". (At the time, `medidas.py` printed its message in Portuguese; it is quoted
  here as the script now prints it.)
- To redo one run and compare all its outputs, with the jar of that commit:
  `java -jar remoto-cli.jar run runs/s1-12.00mA/config.json -o <folder>` and
  `node ../../scripts/hash-run.js <folder> runs/s1-12.00mA/outputs.sha256`. Redone this way,
  `s3-14.00mA` gave "identical: 57 outputs"; the folders of the batch, checked against
  `outputs.sha256`, gave "identical" for `s1-09.00mA` (56 outputs) and for `s5-30.00mA` (57).
- ReMoto checks, by test, that each row of `--design` comes out identical to the same run made
  alone (`SweepDesignTest`, [issue #121](https://github.com/remoto-simulator/remoto/issues/121)),
  and that `amp` and `area` give the same in Java and in pyremoto (`test_engine.py`, issue #120).

## What these runs do not say

One scenario only, the inherited one, with its own pulse shape (1 ms, without the model of threshold
by charge). The H/M curve at other pulse widths, compared with people, belongs to
[issue #98](https://github.com/remoto-simulator/remoto/issues/98) (Section 3.10.3 "H reflex and
M wave across pulse widths"), whose work is kept outside this repository.
