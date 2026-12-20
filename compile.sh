#!/bin/sh
set -eu
mkdir -p build
sed '/^#\[total\]$/d; /^    ensures .*}$/d' usage/src/lib.rt > build/usage.rs
rustc --edition 2024 --crate-type lib -C overflow-checks=yes --emit mir build/usage.rs -o build/usage.mir
