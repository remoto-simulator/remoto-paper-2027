#!/bin/bash
# Computing time of the recruitment curve of the H reflex, in one Linux environment, alternating
# ReMoto 4.8.0 (OpenJDK 25) and the example H-ReflexM-WaveCurve of the version in Fortran
# (projectFR, commit 695f370), built there from source (build-fortran.sh).
#
# Use: time-hm.sh <step> [<step> ...]     steps: r1 r4 rp4 f fN1
#   r1, r4   ReMoto with 1 and with 4 threads, one run at a time
#   rp4      ReMoto with 4 runs side by side, 1 thread each
#   f, fN1   the Fortran program with the threads the MKL chooses, and with one
# Each step adds a line to tempos.csv (the column names are in Portuguese, as they ran: rotulo,
# label; programa, program; condicao, condition; inicio, start; parede_s, wall time; cpu_usuario_s
# and cpu_sistema_s, user and system processor time; pico_kB, largest resident set; carga_antes and
# carga_depois, the 1-minute load average of the Linux environment before and after).
#
# This is the script that ran, with the comments translated and the folders taken from variables:
#   WORK      folder of the measurement (tempos.csv and the files of each run)
#   REMOTO    folder with remoto-cli.jar (built from the tag v4.8.0 with ./mvnw package) and the
#             scenario projectfr-h-reflex-m-wave.json of the same tag
#   PROJECTFR clone of the version in Fortran, with the example already built
W=${WORK:?}; R=${REMOTO:?}; F=${PROJECTFR:?}
mkdir -p $W
LOG=$W/tempos.csv
[ -f $LOG ] || echo "rotulo,programa,condicao,inicio,parede_s,cpu_usuario_s,cpu_sistema_s,pico_kB,carga_antes,carga_depois,exit" > $LOG
n=$(($(wc -l < $LOG)))
remoto() { # threads, runs side by side
  local t=$1 p=$2 r=$(printf "%02d-remoto-t%s-p%s" $n $1 $2)
  rm -rf $W/$r
  local c0=$(cut -d' ' -f1 /proc/loadavg) i=$(date '+%H:%M:%S')
  /usr/bin/time -f "%e,%U,%S,%M" -o $W/$r.time java -Xmx2g -jar $R/remoto-cli.jar sweep --protocol hm --range 9:25:0.5 --seed 1 --threads $t --parallel $p -o $W/$r $R/projectfr-h-reflex-m-wave.json > $W/$r.log 2>&1
  local e=$?
  echo "$r,remoto-4.8.0,threads=$t parallel=$p,$i,$(tail -1 $W/$r.time),$c0,$(cut -d' ' -f1 /proc/loadavg),$e" >> $LOG
  sha256sum $W/$r/sweep.csv | cut -c1-16 > $W/$r.sha
}
fortran() { # number of threads of the MKL, or empty for its default
  local m=$1 r=$(printf "%02d-fortran-mkl%s" $n ${1:-padrao})
  cd $F/Examples/H-ReflexM-WaveCurve
  rm -f spikes*.txt
  local c0=$(cut -d' ' -f1 /proc/loadavg) i=$(date '+%H:%M:%S')
  date +%s.%N > $W/$r.inicio
  if [ -n "$m" ]; then export MKL_NUM_THREADS=$m OMP_NUM_THREADS=$m; else unset MKL_NUM_THREADS OMP_NUM_THREADS; fi
  /usr/bin/time -f "%e,%U,%S,%M" -o $W/$r.time ./HReflexMWave > $W/$r.log 2>&1
  local e=$?
  date +%s.%N > $W/$r.fim
  # the instant at which the spike file of each simulation was written: the time of each simulation
  ls --time-style=+%s.%N -l spikes*.txt | awk '{print $7, $6, $5}' | sort > $W/$r.spikes
  echo "$r,projectFR-695f370,mkl_threads=${m:-padrao},$i,$(tail -1 $W/$r.time),$c0,$(cut -d' ' -f1 /proc/loadavg),$e" >> $LOG
  cd $W
}
for s in "$@"; do
  n=$(($(wc -l < $LOG)))
  case $s in
    r1) remoto 1 1;; r4) remoto 4 1;; rp4) remoto 1 4;;
    f) fortran "";; fN1) fortran 1;;
    *) echo "unknown step: $s";;
  esac
  tail -1 $LOG
done
