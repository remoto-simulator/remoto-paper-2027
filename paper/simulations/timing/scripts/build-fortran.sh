#!/bin/bash
# Builds the example H-ReflexM-WaveCurve of the version of ReMoto in Fortran from its source, with
# the build script that the example ships for gfortran (make.sh), changed only in the name of the
# compiler and in the paths of the Intel MKL as Ubuntu 24.04 packages it (packages gfortran and
# intel-mkl; gfortran 13.3.0 and MKL 2020.4 in the measurement). The optimization level (-O3) and
# the static linking of the MKL are those of the script.
#
# Use: build-fortran.sh <clone of projectFR at commit 695f370>
# The repository holds a built program of the example; this script replaces it, and the
# measurement checked that the program run was the one just built.
cd "${1:?}/Examples/H-ReflexM-WaveCurve" || exit 1
sed -e 's/gfortran-8/gfortran/g' \
    -e 's|\$MKLROOT/include/mkl_spblas.f90|/usr/include/mkl/mkl_spblas.f90|' \
    -e 's|\${MKLROOT}/lib/intel64/|/usr/lib/x86_64-linux-gnu/|g' \
    -e 's|-I\$MKLROOT/include|-I/usr/include/mkl|' make.sh > make-local.sh
rm -f HReflexMWave
bash make-local.sh && ls -l HReflexMWave
