#!/usr/bin/env bash
# Memory-safe shard-by-shard Lean 4 build script (for 6-7 GB RAM CI runners).
set -euo pipefail

echo "[1/3] Building core MoLaw library (Basic, Index, BasicLaw, Lifecycle, Bilingual)..."
lake build MoLaw

echo "[2/3] Checking generated statutory shards sequentially to bound peak RAM..."
for shard_file in Gen/Shard*.lean; do
  mod_name="Gen.$(basename "${shard_file}" .lean)"
  echo "  -> lake build ${mod_name}"
  lake build "${mod_name}"
done

echo "[3/3] Linking umbrella target Gen and running repository integrity audit..."
lake build Gen
python3 -B tools/verify_repo.py
echo "ALL TARGETS AND INTEGRITY CHECKS PASSED."
