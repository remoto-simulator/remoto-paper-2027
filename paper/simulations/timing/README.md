# Computing times against the version in Fortran and against MyoGen

The times of the section "Comparison with other packages" and of Fig. 9 of the software article,
and of the table of times of its Online Resource 1 (Section S35). Measured on 22 December 2026.
What is compared is **cost, not agreement**: the programs were not compared output by output.

## Where and how

- **Machine:** the laptop of the article (Intel Core i5-10210U, 4 cores and 8 logical processors,
  20 GB, Windows 11). Everything ran inside one Linux environment: Ubuntu 24.04 under the Windows
  Subsystem for Linux 2, with 8 logical processors and 9 GB.
- **Versions:** OpenJDK 25.0.5; gfortran 13.3.0 and Intel MKL 2020.4 (Ubuntu packages); Python
  3.12.3 with MyoGen 0.13.0 and NEURON 8.2.7 (`pip install myogen==0.13.0`).
- **The machine was not idle.** Other simulations ran on the host during the measurements. The
  programs of each case therefore ran one after the other, alternating, and what the article states
  are ratios between neighboring runs, not the absolute times. The columns `carga_antes` and
  `carga_depois` of `tempos.csv` are the load average of the Linux environment, which **does not
  see** what the host runs; from 14:01 on, `raw/cpu-windows.csv` holds the total processor use of
  the host every 10 s, and the column `windows_cpu_percent` of `timings.csv` its mean over each run.
- **The time is that of the whole command** (`/usr/bin/time`), from the start of the program to its
  end, with the building of the network and the writing of the outputs.

## Case 1: the recruitment curve of the H reflex, against the version in Fortran

The example `H-ReflexM-WaveCurve` of projectFR (https://github.com/rnwatanabe/projectFR, commit
`695f370`): 900 soleus motoneurons, 400 Ia afferents of the soleus and 160 of the lateral
gastrocnemius, 35 intensities from 9 to 25 mA, 50 ms each, step of 0.05 ms, seeded from the clock.
It was built from source with the script that the example ships for gfortran (`make.sh`), changed
only in the name of the compiler (the script names `gfortran-8`) and in the paths of the MKL; the
`-O3` and the static linking of the MKL are those of the script. `scripts/build-fortran.sh` does
it. The repository of projectFR holds a built program of the example: it was not used. The program
ends with exit code 2 after its last simulation, because it calls gnuplot, which was not
installed; the 35 simulations end before that.

ReMoto 4.8.0 ran the public scenario of the same configuration:

```
java -Xmx2g -jar remoto-cli.jar sweep --protocol hm --range 9:25:0.5 --seed 1 --threads <t> --parallel <p> -o <folder> projectfr-h-reflex-m-wave.json
```

That is 33 intensities. The time per simulation is that of the command divided by the number of
intensities (35 for the Fortran program, 33 for ReMoto). Every sweep of ReMoto gave the same
`sweep.csv` (the start of the SHA-256 of each is in `raw/hm/*.sha`), with 1 thread, with 4 and
with 4 runs side by side.

The Fortran program ran in two ways: with the threads that the MKL chooses (as the example ships)
and with `MKL_NUM_THREADS=1`.

## Case 2: a pool of 100 motoneurons, against MyoGen

The example `examples/01_basic/03_simulate_spike_trains_descending_drive.py` of MyoGen 0.13.0
(https://github.com/NsquaredLab/MyoGen), as shipped: 100 motoneurons and 100 descending Poisson
neurons, 15 s, step of 0.1 ms. The example needs the file of thresholds that example 01 writes
(run once before). In ReMoto, `scenarios/remoto-pool-100.json`: the default scenario with the
soleus pool reduced to 100 motoneurons (88 S, 6 FR, 6 FF), the Ia afferents off and the mean
interval of the 100 descending axons at 2 ms, 15 s at the step of 0.05 ms.

The two models differ (the motoneuron, the synapses, the step), and ReMoto computes in the same run
the force of the muscle and the EMG, which MyoGen computes in later steps. The activity is similar,
not equal: in ReMoto 76 of the 100 units fire, at 14.7 ± 7.8 spikes/s (mean and SD across units,
over the 15 s; `raw/pool/remoto-active-units.txt`); in the example of MyoGen, 81 of the 100, at
16.8 ± 4.9. The description inside the scenario says "about 70 at 16 Hz", which is the count of a
2-s test.

MyoGen has two times: that of the whole example and that of the simulation loop, which its progress
bar reports (column `loop_s`). The rest of the example is importing and compiling, building the
network, saving and plotting. MyoGen is under the AGPL-3 license: none of its code is in this
folder; the example is copied from the clone when it runs.

## What came out

There are 15 runs of case 1 (from 13:37 to 15:55) and 7 of case 2. The load of the machine changed
by more than the programs differ: the same run of ReMoto with 1 thread took 124 s at one moment and
470 s at another, and that of the Fortran program as shipped 516 s and 2185 s. The figure therefore
shows each run at the time it was made, on a logarithmic scale, and a ratio is taken only between
neighboring runs: each run of one program against the runs of the other that ended less than 6 min
before it started or started less than 6 min after it ended. The script of the figure prints each
pair.

| Comparison | Ratio of the time, first over second | Pairs |
|---|---|---|
| Fortran as shipped / ReMoto with 4 threads, per simulation | 3.0 to 5.4 | 4 |
| Fortran with 1 MKL thread / ReMoto with 1 thread, per simulation | 1.9 to 2.6 | 3 |
| ReMoto with 1 thread / with 4 threads, H reflex | 1.3 to 1.7 | 4 |
| ReMoto with 1 thread / whole example of MyoGen, per simulated second | 0.8 to 1.2 | 4 |
| ReMoto with 1 thread / simulation loop of MyoGen | 1.9 to 3.2 | 4 |
| ReMoto with 4 threads / with 1 thread, pool of 100 | 1.3 to 1.4 | 2 |

On the pool of 100 ReMoto was slower with 4 threads than with 1; the cause was not tested. With
the machine at its least loaded, a 50-ms simulation of the H reflex took about 3 s with ReMoto,
and a simulated second of the pool of 100 about 10 s.

## Files

| | |
|---|---|
| `timings.csv` | one row per run, in the order in which they ran; written by `collect.py` |
| `collect.py` | gathers `raw/hm/tempos.csv`, `raw/pool/tempos.csv` and `raw/cpu-windows.csv` |
| `raw/hm/`, `raw/pool/` | what the scripts wrote: `tempos.csv` (column names in Portuguese; `scripts/time-hm.sh` translates them), the time of each command (`.time`), the start of the hash of each sweep of ReMoto (`.sha`), the instant of each simulation of the Fortran program (`.spikes`, `.inicio` for the start, `.fim` for the end) and the summary that MyoGen prints (`.summary`) |
| `scripts/` | the scripts of the measurement, with the comments in English and the folders in variables |
| `scenarios/remoto-pool-100.json` | the scenario of case 2 |

`node paper/scripts/figs-ni.js <folder> timing`, from the root of the repository, draws the figure
and prints the median and the range of each condition and the ratios that the text cites.

## What is not here

- The example pair of force variability of projectFR was not measured: the comparison with the
  Fortran version is on one protocol.
- Nothing was measured on an idle machine.
