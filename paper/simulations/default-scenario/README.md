# Simulations of the default scenario and of the synapse defect (configuration 17, seed 17)

*Section, table and figure numbers in this README are those of the single manuscript of
2026-12-14, before it was split into a software paper and a JCNS paper; the root README maps
them to the two papers.*

The runs of Section 3.2 "Example: the default scenario" and Section 3.3 "First defect: synaptic
conductances that did not decay" of the paper, of Figs. 5 and 6 and of Table 4, and the short checks
of Section 3.1 "Equivalence and repeatability". All of them run the public scenario
`remoto-17-default-soleus-contraction` (the soleus with 900 motoneurons, 100 descending Poisson
axons with a mean interval of 3 ms, isometric ankle), with a step of 0.05 ms and seed 17. Rerun on
2026-12-14 on the laptop of the paper (Intel i5-10210U, 20 GB, Windows 11, Oracle Java 25.0.2), with
`-Xmx8g`, from copies of the public repository (https://github.com/remoto-simulator/remoto) at the
tags and the commit given in the table. The runs shared the machine with other tasks, and the run
time in `runs.csv` is not a measure of performance.

The output files keep the names the simulator gives them, in Portuguese: `catalogo` (catalogue),
`disparos` (spikes), `forca` (force), `sinais` (signals), `tabela-motoneuronios` (motoneuron table).

## The runs

| Run | Where it enters | Build | Threads | Duration |
|---|---|---|---|---|
| `s17-full` | 3.2, 3.3, Figs. 5 and 6b, Table 4 (column of 4.0.0) | tag `v4.0.0` | 4 | 5 s |
| `s17-frozen` | 3.3, Fig. 6b, Table 4 (column of the 2016 behavior) | tag `v4.0.0` with `paper/scripts/synapse-2016-switch.patch`, `-Dremoto.frozenStep=0.05` | 4 | 5 s |
| `s17-v410` | Table 4 (column of 4.1.0) | tag `v4.1.1`, which has the engine of 4.1.0 | 4 | 5 s |
| `s17-full-f855a62` | the hashes of `paper/scripts/s17-full.sha256` | commit `f855a62` (2026-11-22) | 4 | 5 s |
| `s17-1s-t4`, `s17-1s-t2` | 3.1, checks (ii) and (iii) | tag `v4.0.0` | 4 and 2 | 1 s |
| `s17-200ms-t4`, `s17-200ms-t1` | 3.1, check (i) | tag `v4.0.0`; the 1-thread run on the second copy, the one with the patch, with the switch off | 4 and 1 | 200 ms |

The engine of the runs at tag `v4.0.0` and at commit `f855a62` is `remoto-legacy-2b5-rng1-syn1`;
that of `s17-v410` is `remoto-legacy-2b5-rng1-syn2-int1-strict1-nrv1-hill1`. The scenario of
`v4.1.1` differs from that of `v4.0.0` only in its name ("Soleus contraction" instead of
"Default - Soleus contraction"). The files in `scenarios/` are the ones that ran, as the Windows
checkout writes them (`core.autocrlf=true`, CRLF line endings): the SHA-256 of each one is that of
the `config.json` of the run. The blob in the tag, with LF, has another SHA-256.

`runs.csv` has, for each run, where it enters, the build, the threads, the scenario file and its
SHA-256, the SHA-256 of the `config.json` (the one in the manifest), the engine, the seed, the
duration, the number of outputs and of kept outputs, and the run time.

## What tag v4.0.0 gives, against the hashes of the paper

At tag `v4.0.0`, `s17-full` and `s17-frozen` write 48 outputs, not the 49 of
`paper/scripts/s17-full.sha256` and `s17-frozen-2016.sha256`. Of the 48, 47 have the hash in those
files; the catalogue differs, and `otg-ib-SOL`, the rate of the Golgi tendon organ, is missing.
Scenario 17 has no Ib fibers, and that rate, divided by their number, came out NaN and then
infinite; commit `b5b0adb8` of the public repository, "Results: no NaN in the tendon organ and in
the normalized force" (message translated from Portuguese; 2026-11-23, before the tag), stopped
writing it, without changing the dynamics, because no fiber read it. The runs of the paper were made
on 2026-11-22 with the program of that day (the note in Section 2.9 "Simulations reported here"),
which still wrote it. To check this, `s17-full-f855a62` ran with the program of commit `f855a62`
(2026-11-22, the base of that day): its 49 outputs have exactly the hashes of
`paper/scripts/s17-full.sha256`, and its `outputs.sha256` is that file, line by line. `s17-frozen`
was not rerun at that commit; its 47 common outputs match `s17-frozen-2016.sha256`.

The numbers of the paper do not change: all the outputs that `figs.js` and `stats.js` read are among
the 47.

## What is kept

For each run, in `runs/<run>/`: the `manifest.json`, the `config.json`, the `outputs.sha256` (all
the outputs) and, in `results/`, the outputs that `paper/scripts/figs.js` and
`paper/scripts/stats.js` read:

- `s17-full`: the catalogue, the motoneuron spikes at the terminal (`disparos-SOL`) and at the soma,
  their table, the force, the EMG, the torque, the signals of the first S motoneuron
  (`sinais-SOL-S-1`, Fig. 5d) and the spikes of the tract (9.4 MB);
- `s17-frozen` and `s17-v410`: the catalogue, the spikes and the table of the motoneurons, the force,
  the EMG, the torque and the spikes of the tract, everything that `stats.js` reads (4 MB each). The
  spikes of the tract of `s17-frozen` are the same file as those of `s17-full`, as Section 3.3 says:
  the `outputs.sha256` of the two runs have the same hash for it;
- `s17-1s-t4`: the motoneuron spikes at the terminal and at the soma and the force, for checks (ii)
  and (iii);
- `s17-full-f855a62` and the 200 ms runs: only the hashes.

## Rerun

From the root of the public repository, the copies (see also section 1, "Runs", of
`paper/scripts/README.md`):

```powershell
git worktree add ..\remoto-v400 v4.0.0
```

And, in each copy, the runner (with JDK 25 in `JAVA_HOME`):

```powershell
.\mvnw.cmd -q -pl remoto-cli -am package -DskipTests
```

For `s17-frozen`, a second copy at the same tag with the patch, which is in this repository:

```powershell
git worktree add ..\remoto-v400-2016 v4.0.0
```

```powershell
git -C ..\remoto-v400-2016 apply <path to remoto-paper-2027>\paper\scripts\synapse-2016-switch.patch
```

For `s17-v410` and `s17-full-f855a62`, the copies at tag `v4.1.1` and at commit `f855a62`
(`git worktree add --detach ..\remoto-v411 v4.1.1`; `git worktree add --detach ..\remoto-f855 f855a62`).
The jar is named `remoto-cli-4.0.0-SNAPSHOT.jar` at `v4.0.0`, `remoto-cli-3.0.0-SNAPSHOT.jar` at
`f855a62` and `remoto-cli.jar` at `v4.1.1`. Each run, from the root of the copy (one at a time; the
runs reported here used JDK 25.0.2):

```powershell
& "$env:JAVA_HOME\bin\java.exe" -Xmx8g -jar remoto-cli\target\remoto-cli-4.0.0-SNAPSHOT.jar run scenarios\remoto-17-default-soleus-contraction.json --threads 4 -o <rerun folder>\s17-full
```

```powershell
& "$env:JAVA_HOME\bin\java.exe" -Xmx8g "-Dremoto.frozenStep=0.05" -jar remoto-cli\target\remoto-cli-4.0.0-SNAPSHOT.jar run scenarios\remoto-17-default-soleus-contraction.json --threads 4 -o <rerun folder>\s17-frozen
```

The 1 s and 200 ms runs take `--duration-ms=1000` or `--duration-ms=200` and the number of threads
in the table. The check, from the root of this repository:

```powershell
node paper/scripts/hash-run.js <rerun folder>\s17-full paper/simulations/default-scenario/runs/s17-full/outputs.sha256
```

## From the files to the paper

`figs.js` looks for the runs by the names `s17-full` and `s17-frozen` inside a folder; for this study
that folder is `runs/`:

```powershell
node paper/scripts/figs.js paper/simulations/default-scenario/runs <figures folder>
```

```powershell
node paper/scripts/stats.js paper/simulations/default-scenario/runs/s17-full
```

Checked on 2026-12-14 with the copies in this folder:

- `stats.js` gives, on `s17-full`, the numbers of Section 3.2 and of the column of 4.0.0 in Table 4:
  332 motoneurons recruited, all S, the one with the highest index being 553; 16,458 spikes; 313
  units at 10.57 +/- 4.84 Hz; force of 308.01 +/- 5.71 N from 1 to 5 s (CV of 1.85%); torque of
  -12.74 N m;
- on `s17-frozen`, the column of the 2016 behavior: 394 recruited, 22,739 spikes,
  12.23 +/- 5.04 Hz, 453.02 +/- 9.82 N (CV of 2.17%), -18.74 N m; and the spikes of the tract equal
  to those of `s17-full`;
- on `s17-v410`, the column of 4.1.0: 354 recruited, 18,002 spikes, 10.85 +/- 5.05 Hz,
  348.05 +/- 6.65 N (CV of 1.91%), -14.40 N m;
- `figs.js` remakes Fig. 5 and Fig. 6 identical to those of the manuscript, except for the line
  endings (the checkout of the manuscript has them in CRLF);
- check (i): the two 200 ms runs, from copies built separately, have the 48 outputs identical; (ii)
  so do the 1 s runs with 4 and 2 threads; (iii) the soma spikes and the force of the 1 s run are the
  first second of the 5 s run, line by line, and the terminal spikes of the 1 s run are 3266.
