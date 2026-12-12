#!/bin/bash -l
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 1
#SBATCH --time=0-08:00:00
#SBATCH -p batch
#SBATCH --qos normal

unset SLURM_TRES_PER_TASK SLURM_CPUS_PER_TASK

module load env/testing/2025a
module load devel/ReFrame/4.8.4-GCCcore-14.2.0

cd "${SLURM_SUBMIT_DIR:-$PWD}"
export PYTHONPATH=$PWD:$PYTHONPATH
export RFM_CONFIG_FILES=$PWD/settings.py
export OSU_PERFLOG_DIR=${OSU_PERFLOG_DIR:-perflogs}

mkdir -p reports
reframe -c osu_run.py -r --repeat "${REPEAT:-5}" --performance-report \
        --report-file "reports/report-$(date +%Y%m%d-%H%M%S).json"
