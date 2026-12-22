#!/bin/bash
# Computing time of a pool of 100 motoneurons driven by 100 descending axons for 15 s, in one Linux
# environment, alternating MyoGen 0.13.0 (its example 03 as shipped; NEURON 8.2.7, step of 0.1 ms)
# and ReMoto 4.8.0 (the scenario remoto-pool-100.json of this folder, step of 0.05 ms). The two
# models differ: this is the cost of a comparable use, not of the same computation.
#
# Use: time-pool.sh <step> ...     steps: m (MyoGen), r1 and r4 (ReMoto with 1 and with 4 threads)
# Each step adds a line to tempos.csv (columns as in time-hm.sh, plus "laco": for MyoGen, the time
# of the simulation loop that its progress bar reports and the active neurons and mean rate that it
# prints; for ReMoto, the number of motoneuron spikes, "disparos").
#
# This is the script that ran, with the comments translated and the folders taken from variables:
#   WORK    folder of the measurement
#   REMOTO  folder with remoto-cli.jar of the tag v4.8.0 and remoto-pool-100.json
#   MYOGEN  clone of MyoGen at the tag v0.13.0 (for the example)
#   VENV    Python virtual environment with myogen==0.13.0 installed from the package index
#   THRESHOLDS  the file thresholds.pkl that example 01 of MyoGen writes (run it once before)
W=${WORK:?}; R=${REMOTO:?}; M=${MYOGEN:?}
mkdir -p $W; cd $W
LOG=$W/tempos.csv
[ -f $LOG ] || echo "rotulo,programa,condicao,inicio,parede_s,cpu_usuario_s,cpu_sistema_s,pico_kB,carga_antes,carga_depois,exit,laco" > $LOG
. ${VENV:?}/bin/activate
export MPLBACKEND=Agg
for s in "$@"; do
  n=$(($(wc -l < $LOG))); c0=$(cut -d' ' -f1 /proc/loadavg); i=$(date '+%H:%M:%S')
  case $s in
    m) r=$(printf "%02d-myogen" $n); mkdir -p $W/$r; cd $W/$r
       cp $M/examples/01_basic/03_simulate_spike_trains_descending_drive.py .
       mkdir -p results; cp ${THRESHOLDS:?} results/
       /usr/bin/time -f "%e,%U,%S,%M" -o $W/$r.time python 03_simulate_spike_trains_descending_drive.py > $W/$r.log 2>&1; e=$?
       laco=$(tr '\r' '\n' < $W/$r.log | grep "Running simulation" | tail -1 | sed -E 's/.*\[([0-9:]+)<.*/\1/')
       atv=$(grep -E "Active neurons|Mean firing rate" $W/$r.log | tail -2 | tr -s '\t\n ' ' ')
       cd $W
       echo "$r,myogen-0.13.0,exemplo 03 como vem (15 s; passo 0.1 ms),$i,$(tail -1 $W/$r.time),$c0,$(cut -d' ' -f1 /proc/loadavg),$e,laço $laco |$atv" >> $LOG ;;
    r1|r4) t=${s#r}; r=$(printf "%02d-remoto-t%s" $n $t); rm -rf $W/$r
       /usr/bin/time -f "%e,%U,%S,%M" -o $W/$r.time java -Xmx3g -jar $R/remoto-cli.jar run $R/remoto-pool-100.json --threads $t -o $W/$r > $W/$r.log 2>&1; e=$?
       sp=$(zcat $W/$r/results/disparos-SOL.csv.gz | tail -n +2 | wc -l)
       echo "$r,remoto-4.8.0,pool de 100 (15 s; passo 0.05 ms) threads=$t,$i,$(tail -1 $W/$r.time),$c0,$(cut -d' ' -f1 /proc/loadavg),$e,$sp disparos" >> $LOG
       rm -rf $W/$r/results ;;
  esac
  tail -1 $LOG
done
