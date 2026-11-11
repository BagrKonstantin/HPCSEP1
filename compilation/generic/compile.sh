#!/bin/bash
#set -euo pipefail

module purge
module load env/testing/2025a
module load toolchain/foss/2025a

OMB_VERSION="7.5"
URL="https://mvapich.cse.ohio-state.edu/download/mvapich/osu-micro-benchmarks-${OMB_VERSION}.tar.gz"
BUILD_DIR="osu-micro-benchmarks-${OMB_VERSION}"
INSTALL_DIR="${PWD}/install_local"

curl -O "${URL}"

tar xf "osu-micro-benchmarks-${OMB_VERSION}.tar.gz"

cd "${BUILD_DIR}"
./configure CC=mpicc CXX=mpicxx --prefix="${INSTALL_DIR}"
make -j "$(nproc)"
make install

echo "${INSTALL_DIR}/libexec/osu-micro-benchmarks/mpi/pt2pt/"