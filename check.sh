#!/bin/sh
set -eu
cd "$(dirname "$0")"
./compile.sh
rustc --edition 2024 -C overflow-checks=yes tests/reference.rs -o build/reference
build/reference
"${PYTHON:-python3}" proof/verify.py
rustc --edition 2024 -C overflow-checks=yes replay.rs -o build/replay
build/replay 42 < tests/demo.txt > build/demo.out
diff -u tests/demo.expected build/demo.out
echo "Demo replay passed"
"${PYTHON:-python3}" tests/mutations.py
