#!/bin/bash
# Configure, build and install the SIMPLE pin 3a595f42f (git-archive export) in Release into its own tree.
set -o pipefail
R=/Users/elmlundho/agent_work/arun/mlxf_m1
SRC=$R/scratch/keep/simple_src
T=$R/scratch/keep/simple_release
echo "start $(date) $(uptime)"
cmake -S $SRC -B $T -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTS=ON -DFORTLS=OFF -DCMAKE_INSTALL_PREFIX=$T && \
cmake --build $T -j 12 && cmake --build $T -j 12 --target install
echo "EXIT $? $(date)"
