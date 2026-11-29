#!/bin/bash -l
#SBATCH -N 1
#SBATCH -n 1
#SBATCH --time=0-01:00:00
#SBATCH -p batch
#SBATCH --reservation=mpi_course
#SBATCH --qos normal

module load env/testing/2025a
module load devel/ReFrame/4.8.4-GCCcore-14.2.0

export PYTHONPATH=$PWD:$PYTHONPATH
export RFM_CONFIG_FILES=$PWD/settings.py

reframe -c osu_run.py -r --performance-report