# Force variability across contraction levels

Engine: `remoto-legacy-2b5-rng1-syn2-int1-strict1-nrv1-hill1-gam1`. Seeds: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10. Each run: 5000 ms, analysed from 2000 to 5000 ms. 90 runs; the record of each one has the hash of the scenario that ran, which differs by the command.

## The MVC of the model

Poisson axons at 250 spikes/s, 10 run(s). Mean torque: -180.40 N.m (SD across seeds 0.71). This is the 100 % of the tables below.

| Muscle | Units | Active | Mean rate (Hz) | Highest rate of a unit (Hz) |
|---|---|---|---|---|
| SOL | 900 | 828.4 | 30.8 | 40.5 |
| MG | 600 | 384.3 | 28.3 | 40.8 |
| LG | 260 | 166.8 | 28.4 | 39.8 |

## Calibrated command

Mean (SD across seeds). Torque and its SD in % of the MVC; the CV of the torque in %.

| Level | Rate (/s) | Order | Seeds | Torque | Torque SD | Torque CV | Active SOL | Active MG | Active LG | Rate SOL (Hz) | Rate MG (Hz) | Rate LG (Hz) | ISI CV SOL | CV2 SOL |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 89.3 | 7 | 10 | 10.63 (0.26) | 0.115 (0.031) | 1.09 (0.30) | 328 (5) | 124 (4) | 54 (2) | 12.7 (0.2) | 12.6 (0.2) | 12.7 (0.3) | 0.063 (0.002) | 0.074 (0.002) |
| 20 | 105.7 | 5 | 10 | 20.93 (0.32) | 0.239 (0.058) | 1.14 (0.28) | 450 (5) | 170 (3) | 73 (2) | 14.8 (0.1) | 14.7 (0.2) | 14.8 (0.4) | 0.053 (0.001) | 0.063 (0.002) |
| 30 | 117.1 | 4 | 10 | 29.41 (0.41) | 0.315 (0.063) | 1.07 (0.22) | 526 (5) | 199 (4) | 86 (2) | 16.1 (0.1) | 16.2 (0.3) | 16.1 (0.1) | 0.050 (0.001) | 0.060 (0.001) |
| 40 | 131.6 | 4 | 10 | 40.34 (0.74) | 0.314 (0.072) | 0.78 (0.18) | 605 (6) | 226 (3) | 99 (3) | 17.8 (0.1) | 17.9 (0.2) | 17.8 (0.4) | 0.045 (0.001) | 0.054 (0.001) |
| 50 | 144.9 | 4 | 10 | 50.98 (0.75) | 0.340 (0.078) | 0.67 (0.15) | 673 (5) | 252 (4) | 108 (2) | 19.1 (0.1) | 19.1 (0.3) | 19.2 (0.4) | 0.041 (0.001) | 0.049 (0.001) |
| 60 | 155.5 | 3 | 10 | 60.36 (0.67) | 0.467 (0.118) | 0.77 (0.20) | 727 (6) | 273 (4) | 119 (3) | 20.0 (0.1) | 20.0 (0.2) | 19.9 (0.4) | 0.043 (0.000) | 0.051 (0.000) |
| 70 | 163.1 | 2 | 10 | 68.07 (0.45) | 0.509 (0.116) | 0.75 (0.17) | 766 (5) | 290 (3) | 126 (3) | 20.5 (0.1) | 20.5 (0.2) | 20.5 (0.3) | 0.049 (0.001) | 0.058 (0.001) |
| 80 | 181.6 | 2 | 10 | 79.75 (0.52) | 0.340 (0.070) | 0.43 (0.09) | 799 (2) | 309 (2) | 134 (2) | 22.7 (0.1) | 22.3 (0.2) | 22.3 (0.2) | 0.044 (0.000) | 0.054 (0.001) |

EMG envelopes, mean and SD in % of the envelope at the MVC:

| Level | SOL mean | SOL SD | MG mean | MG SD | LG mean | LG SD |
|---|---|---|---|---|---|---|
| 10 | 14.64 (0.53) | 1.208 (0.138) | 12.44 (0.90) | 1.031 (0.117) | 9.26 (0.90) | 0.863 (0.239) |
| 20 | 25.73 (0.98) | 2.230 (0.309) | 22.80 (1.02) | 1.863 (0.241) | 18.37 (1.56) | 1.516 (0.217) |
| 30 | 34.53 (1.11) | 3.075 (0.542) | 30.08 (1.32) | 2.288 (0.438) | 25.03 (1.27) | 2.054 (0.279) |
| 40 | 46.57 (1.28) | 3.566 (0.395) | 37.92 (1.66) | 2.928 (0.387) | 33.08 (1.49) | 2.295 (0.357) |
| 50 | 56.00 (0.96) | 4.550 (0.518) | 45.41 (1.01) | 3.319 (0.243) | 41.02 (1.61) | 2.996 (0.282) |
| 60 | 63.47 (1.58) | 4.759 (0.997) | 51.82 (1.76) | 3.999 (0.431) | 48.10 (2.02) | 3.814 (0.517) |
| 70 | 69.71 (1.18) | 5.428 (0.770) | 58.02 (1.76) | 4.614 (0.645) | 53.45 (3.14) | 4.119 (0.582) |
| 80 | 79.24 (1.70) | 6.013 (1.102) | 68.85 (1.78) | 5.685 (0.518) | 65.31 (2.66) | 5.005 (0.492) |

## Scaling of the torque SD with the mean torque

Slope of log10(SD) against log10(mean), both in % MVC, with the 95 % interval of a simple regression. *Runs* takes every run as a point; *levels* takes the mean of each level.

| Data | Points | Slope | 95 % interval | r |
|---|---|---|---|---|
| Experiment, published (11 subjects) | | 0.80 | 0.63 to 0.97 | |
| Experiment, means of Table 3 | 8 | 0.79 | 0.62 to 0.96 | 0.977 |
| Calibrated command, runs | 80 | 0.62 | 0.51 to 0.72 | 0.800 |
| Calibrated command, levels | 8 | 0.61 | 0.33 to 0.89 | 0.910 |

## Scaling of the EMG envelopes with the mean torque

| Data | Points | Slope | 95 % interval | r |
|---|---|---|---|---|
| Calibrated command, envelope mean of SOL, levels | 8 | 0.84 | 0.82 to 0.87 | 1.000 |
| Calibrated command, envelope SD of SOL, levels | 8 | 0.78 | 0.71 to 0.85 | 0.996 |
| Calibrated command, envelope mean of MG, levels | 8 | 0.82 | 0.79 to 0.86 | 0.999 |
| Calibrated command, envelope SD of MG, levels | 8 | 0.80 | 0.72 to 0.88 | 0.995 |
| Calibrated command, envelope mean of LG, levels | 8 | 0.95 | 0.92 to 0.98 | 1.000 |
| Calibrated command, envelope SD of LG, levels | 8 | 0.85 | 0.76 to 0.94 | 0.994 |

## Recruitment

Units whose first level of firing (in at least half of the seeds) is each level.

**Calibrated command**

| Muscle | Units | 10 % | 20 % | 30 % | 40 % | 50 % | 60 % | 70 % | 80 % | Never |
|---|---|---|---|---|---|---|---|---|---|---|
| SOL | 900 | 330 | 133 | 72 | 79 | 66 | 54 | 47 | 23 | 96 |
| MG | 600 | 126 | 47 | 26 | 28 | 28 | 19 | 20 | 18 | 288 |
| LG | 260 | 54 | 21 | 12 | 14 | 9 | 10 | 9 | 7 | 124 |

