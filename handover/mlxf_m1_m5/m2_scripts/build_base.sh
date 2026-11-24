#!/bin/bash
# Build one base tree from scratch: configure, build, fast gate, install. Usage: build_base.sh <src> <tree> <Debug|Release>
set -u
SRC=$1; TREE=$2; TYPE=$3
rm -rf "$TREE"; mkdir -p "$TREE"
echo "== $(date) uptime: $(uptime)"
echo "== configure $TYPE"
cmake -S "$SRC" -B "$TREE" -DCMAKE_BUILD_TYPE=$TYPE -DBUILD_TESTS=ON -DFORTLS=OFF -DMLXF_WERROR=ON -DCMAKE_INSTALL_PREFIX="$TREE" || exit 10
echo "== build"
cmake --build "$TREE" -j 12 || exit 11
echo "== fast gate"
"$SRC/scripts/run_fast_gate.sh" "$TREE"; G=$?
echo "== fast gate rc=$G"
[ $G = 0 ] || exit 12
echo "== install"
cmake --build "$TREE" -j 12 --target install || exit 13
echo "== done $(date) uptime: $(uptime)"
