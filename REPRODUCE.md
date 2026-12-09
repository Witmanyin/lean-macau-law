# Reproduction Guide · 復現與獨立核驗指南 · Guia de Reprodução

## 1. Verify the Pre-Generated Lean 4 Formalization (No Raw Corpus Needed)

Anyone cloning this GitHub repository can verify all **`30,043` Lean 4 theorems** (`83` `.lean` files, zero external dependencies, zero Mathlib download) directly with the pinned Lean `v4.12.0` kernel:

```bash
# Install elan if not already installed
curl https://elan.lean-lang.org/elan-init.sh -sSf | sh -s -- -y

# Option A: Memory-safe shard-by-shard verification (≤ 6 GB RAM, used in GitHub Actions CI)
bash tools/build-all.sh

# Option B: Multi-core parallel verification (12+ GB RAM, ~3.5 minutes on 12-core Apple Silicon)
lake build
python3 -B tools/verify_repo.py
```

`tools/verify_repo.py` checks that:
1. Every `.lean` file in `MoLaw/` and `Gen/` contains **zero** `sorry`, `admit`, or `axiom` tokens outside comments.
2. `results/counts.json` reconciles 100% with every TSV table in `results/` (`3,481 / 3,481` local enactments + `16 / 16` major Codes + `1 / 1` Basic Law).
3. No raw HTML, PDF, or SQLite full-text archives exist inside the repository tree.

## 2. Regenerate Shards from a Local Official Gazette Snapshot

If you maintain a local Official Gazette / Legislative Assembly archive in `../macau-census` (following the manifest schema in `tools/generate.py`):

```bash
python3 -B tools/generate.py --preset full --shards 64 --hist-shards 12
python3 -B tools/classify_taxonomy.py
lake build
python3 -B tools/verify_repo.py
```
