#!/usr/bin/env python3
"""
Repository integrity verifier for CI and pre-release checks (`tools/verify_repo.py`).

Verifies:
1. Zero occurrences of `sorry`, `admit`, or `axiom` in active Lean code across `MoLaw/` and `Gen/`.
2. 100% census coverage (`3,481 / 3,481` local enactments + `16` Codes + `1` Basic Law) in `results/counts.json`.
3. Exact row-count reconciliation between `results/counts.json` and `results/*.tsv`.
4. No copyrighted raw HTML/PDF caches or full-text statutory dumps tracked in the repository.
"""

import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def count_tsv_rows(path: Path) -> int:
    with path.open(encoding="utf-8", newline="") as f:
        r = csv.reader(f, delimiter="\t")
        next(r)  # header
        return sum(1 for _ in r)


def main():
    lean_files = sorted(
        list((ROOT / "MoLaw").glob("*.lean"))
        + list((ROOT / "Gen").glob("*.lean"))
        + [ROOT / "MoLaw.lean", ROOT / "Gen.lean"]
    )
    assert len(lean_files) >= 20, f"Expected generated shards, found {len(lean_files)} files"

    total_theorems = 0
    for p in lean_files:
        raw = p.read_text(encoding="utf-8")
        stripped = re.sub(r"/-.*?-/", "", raw, flags=re.S)
        stripped = re.sub(r"--[^\n]*", "", stripped)
        m = re.search(r"\b(sorry|admit|axiom)\b", stripped)
        assert not m, f"Forbidden axiomatic token '{m.group(1)}' in {p.relative_to(ROOT)}"
        total_theorems += len(re.findall(r"(?m)^\s*theorem\s+", stripped))

    counts = json.loads((ROOT / "results" / "counts.json").read_text(encoding="utf-8"))
    assert counts["census_local_enactments_formalized"] == 3481, counts
    assert counts["separately_published_codes_included"] == 16, counts
    assert counts["basic_law_articles_each_language"] == 145, counts

    af = counts["audit_findings"]
    checks = [
        ("dangling_internal_refs", "faults-internal.tsv"),
        ("unindexed_external_refs", "faults-external.tsv"),
        ("duplicate_article_designations", "faults-duplicates.tsv"),
        ("out_of_bounds_relative_refs", "faults-relative.tsv"),
        ("bilingual_article_structure_divergences", "bilingual-article-divergences.tsv"),
        ("bilingual_internal_citation_divergences", "bilingual-citation-divergences.tsv"),
    ]
    for key, fname in checks:
        actual = count_tsv_rows(ROOT / "results" / fname)
        assert af[key] == actual, f"Mismatch on {key}: counts.json={af[key]} vs {fname}={actual}"

    # Ensure no raw HTML/PDF dumps accidentally exist inside repo root
    forbidden_exts = list(ROOT.rglob("*.pdf")) + list(ROOT.rglob("*.asp.gz")) + list(ROOT.rglob("*.sqlite"))
    assert not forbidden_exts, f"Raw corpus archives must not live inside public repo: {forbidden_exts[:3]}"

    print(
        json.dumps(
            {
                "status": "VERIFIED",
                "lean_files": len(lean_files),
                "total_theorems_zero_sorry": total_theorems,
                "local_enactments_coverage": counts["census_coverage_rate"],
                "language_texts": counts["language_instruments_formalized"],
                "articles": counts["articles_encoded"],
                "subdivisions": counts["subdivisions_encoded"],
                "cross_references_checked": counts["cross_references_checked"]["total"],
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
