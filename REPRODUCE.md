# Reproduction guide

Use the same commit for data, code and results. The checkout contains a frozen text-free structural input, the source register and page-level evidence for the reviewed cases. Replaying that input tests the generator and counts. Re-extracting an edition from its source also tests how the input was constructed.

## Build from the public checkout

Install Python 3.11 and the Lean toolchain in `lean-toolchain` (Lean 4.12.0). With elan installed, running `lake` from the repository selects the pinned toolchain. These commands use an isolated Python environment.

```sh
git clone https://github.com/Witmanyin/lean-macau-law.git
cd lean-macau-law
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -B -m unittest discover -s tests
bash tools/build-all.sh
```

The shell script builds the handwritten core and 76 generated shards sequentially, builds the umbrella module and runs the data verifier. GitHub Actions compiles the shards in eight groups and checks the umbrella against the compiled modules from the same run. [Build script](tools/build-all.sh) · [CI workflow](.github/workflows/lean-verify.yml)

## Regenerate and check every published result

```sh
python -B tools/generate.py
python -B tools/classify_taxonomy.py
python -B tools/verify_repo.py
```

The default generator reads `data/structure.jsonl.gz`. The first JSON line contains the version and census index. Each following line identifies an instrument and its editions. An article record contains its packed address, paragraph count, subdivision addresses and lookup aliases. A citation records its origin and destination. The loader reconstructs lookup witnesses and missing targets from these data. The classifier uses the generated inventories and the two curated tables in `evidence/`. Neither the structural observations nor the evidence tables require a network connection for replay. [Snapshot reader](tools/structural_snapshot.py) · [Gazette extraction rules](tools/gazette_parser.py)

The verifier compares census membership, the source register, per-language coverage and actual input coordinates. It checks source-shaped regressions in the released data, regenerates the Lean modules and all files in `results/` in a temporary directory, and compares their bytes along with the generated taxonomy document. `python -B tools/classify_taxonomy.py --check` checks just the classification outputs.

## Verify an original source

The source register includes stable IDs, the actual source URL, the SHA-256 digest of the source bytes and, where relevant, PDF page locators. For gzipped local HTML, the digest is calculated after decompression. A hash mismatch on a live site shows its current response differs from the frozen file. The following commands check a code's Chinese HTML, re-extract its full structural record, and check the original Portuguese print supplying a decree's headings. They contact the listed official source. The command reports the digest and, with `--reparse`, the outcome of a separate comparison of the coordinates and citation edges. A changed digest gives a nonzero exit code even when the structure matches. For example, on 9 December 2026 the live Portuguese Basic Law page had different bytes from the archived HTML, but re-extraction reproduced every published structural observation.

```sh
python -B tools/source_register.py check CODE-17571 cn --kind code_html --reparse
python -B tools/source_register.py check 7181 pt --kind original_print
```

The same commands accept `--input-root /path/to/macau-census` for an archived copy. For the historical Chinese print of **Law** 6/87/M, use `check 7485 cn --kind authenticated_chinese_print`. For the Portuguese **Decree-Law** 6/87/M, compare the recorded coordinates against the registered original pages. OCR excerpts and manually recorded headings require a separate check against the page image. [Public source register](data/sources.tsv) · [Heading transcriptions](data/print-headings.tsv)

## Rebuild the portable input from an archived corpus

A matching archive supplies the original HTML/PDF files and the catalogue manifests (`study/core-laws.tsv`, `study/sources/`, `access/manifest.tsv`, `access/ocr-article-pairs.tsv` and `scope-3481/codes/sources.tsv`). The source register gives relative paths and digests. The OCR transcription itself and the full underlying archive are held separately. The extraction code is included here. To compare independently without overwriting the release, run the following from the checkout with `ARCHIVE` set to the matching archive directory.

```sh
out=$(mktemp -d)
python -B tools/generate.py --input-root "$ARCHIVE" --output-root "$out" --write-snapshot "$out/structure.jsonl.gz"
python -B tools/source_register.py export --input-root "$ARCHIVE" --output "$out/data"
cmp data/census.tsv "$out/data/census.tsv"
cmp data/sources.tsv "$out/data/sources.tsv"
python -c 'import gzip,sys; sys.exit(gzip.open(sys.argv[1],"rb").read() != gzip.open(sys.argv[2],"rb").read())' data/structure.jsonl.gz "$out/structure.jsonl.gz"
```

Public raw-source spot checks and whole-corpus structural replay answer different reproduction questions. Neither procedure independently validates the legal interpretation of a case. The case notes give the model assumptions, version dates and Gazette sources needed for that step. [Case notes](docs/LEGAL_MODELS.md)
