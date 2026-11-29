BIN=stage/aion/local/builtin/OSUBuildGeneric/install_local/libexec/osu-micro-benchmarks/mpi/pt2pt

# 1. Linked against foss/2025a OpenMPI?
module purge && module load env/testing/2025a toolchain/foss/2025a
ldd $BIN/osu_latency | grep -i mpi

# 2. Quick 2-process runs (inside your allocation)
srun -n 2 $BIN/osu_latency -m 8192:8192
srun -n 2 $BIN/osu_bw -m 1048576:1048576