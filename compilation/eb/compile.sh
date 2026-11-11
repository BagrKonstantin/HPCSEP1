#!/bin/bash

module purge
module load env/testing/2025a
module load tools/EasyBuild

#module use "${EASYBUILD_PREFIX}/modules/all"

#TODO FIX NOT WORKING

eb --try-software=OSU-Micro-Benchmarks,7.5 --try-toolchain=foss,2025a --robot --inject-checksums
