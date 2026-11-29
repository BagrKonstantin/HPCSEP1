#!/bin/bash
module purge
module load env/testing/2025a
module use $PWD/stage/aion/local/builtin/OSUBuildEasyBuild/easybuild/modules/all

module avail OSU-Micro-Benchmarks      # shows what is really available
module load perf/OSU-Micro-Benchmarks/7.5-gompi-2025a

which osu_latency osu_bw
srun -n 2 osu_latency -m 8192:8192
srun -n 2 osu_bw -m 1048576:1048576