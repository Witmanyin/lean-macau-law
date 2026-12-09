#!/usr/bin/env python3
"""
Classify all kernel-verified structural, cross-reference, and bilingual findings in `results/*.tsv`
into a rigorous Legal-Informatics Defect Taxonomy (distinguishing T1 Legislative/Drafting Defects,
T2 Post-Repeal Citation Rot, T3 Official HTML/Compilation Artefacts, and T4 Jurisdictional/Frame
Boundaries — enforcing Hard Constraint #3 of the Macau Formal Law project).

Outputs:
- `results/taxonomy-summary.json`
- `results/taxonomy-summary.tsv`
- `results/classified-external-miscitations.tsv` (exact enactment-type miscitations, e.g. Lei vs DL)
- `results/classified-citation-rot.tsv` (dangling internal refs pointing to `**` repealed provisions)
- `docs/DEFECT_TAXONOMY.md` (trilingual-headed human-readable taxonomy table & exemplars)
"""

import csv
import gzip
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent
RES_DIR = PROJECT_ROOT / "results"
DOCS_DIR = PROJECT_ROOT / "docs"
CENSUS_ROOT = PROJECT_ROOT.parent / "macau-census"


def read_tsv(path: Path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write_tsv(path: Path, header: list, rows: list):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    DOCS_DIR.mkdir(exist_ok=True)
    counts = json.loads((RES_DIR / "counts.json").read_text(encoding="utf-8"))

    # Build lookup of all 3,481 enactments by (num_norm, year_4d) -> set of type_codes
    by_num_year = defaultdict(set)
    with (CENSUS_ROOT / "study" / "core-laws.tsv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            tc = r["type_code"].strip().upper()
            raw = r["instrument_number"].strip().upper().replace(" ", "")
            m = re.fullmatch(r"(\d+(?:-[A-Z]+)?)/(\d{2,4})(/M)?", raw)
            if m:
                yr = int(m.group(2))
                if yr < 100:
                    yr += 1900
                by_num_year[(m.group(1), yr)].add(tc)

    # Load manifest to check `**` repeal markers in cached HTML for internal faults
    man_map = {}
    with (CENSUS_ROOT / "access" / "manifest.tsv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            man_map[(r["bo_id"], r["language"])] = r
    code_map = {}
    with (CENSUS_ROOT / "scope-3481" / "codes" / "sources.tsv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["role"] == "body":
                code_map[(f"CODE-{r['bo_id']}", r["language"])] = r["path"]

    html_repeal_cache = {}

    def has_repeal_marker(bo_id_str: str, lang: str) -> bool:
        key = (bo_id_str, lang)
        if key in html_repeal_cache:
            return html_repeal_cache[key]
        raw_b = b""
        if key in code_map:
            p = CENSUS_ROOT / "scope-3481" / "codes" / code_map[key]
            if p.exists():
                raw_b = gzip.decompress(p.read_bytes())
        elif key in man_map and man_map[key]["raw_path"]:
            p = CENSUS_ROOT / man_map[key]["raw_path"]
            if p.exists():
                raw_b = gzip.decompress(p.read_bytes())
        txt = raw_b.decode("utf-8", "ignore")
        has_rep = ("**" in txt) or ("廢止" in txt) or ("Revogad" in txt) or ("revogad" in txt)
        html_repeal_cache[key] = has_rep
        return has_rep

    int_rows = read_tsv(RES_DIR / "faults-internal.tsv")
    ext_rows = read_tsv(RES_DIR / "faults-external.tsv")
    dup_rows = read_tsv(RES_DIR / "faults-duplicates.tsv")
    rel_rows = read_tsv(RES_DIR / "faults-relative.tsv")
    art_diff_rows = read_tsv(RES_DIR / "bilingual-article-divergences.tsv")
    ref_diff_rows = read_tsv(RES_DIR / "bilingual-citation-divergences.tsv")

    # 1. Classify external faults (262 rows)
    ext_classes = Counter()
    type_miscitations = []
    for r in ext_rows:
        tgt = r["unindexed_target"]  # e.g. LEI:58/90/M or DL:406/1974
        tc, rest = tgt.split(":", 1)
        m = re.fullmatch(r"(\d+(?:-[A-Z]+)?)/(\d{2,4})(/M)?", rest)
        if m:
            num_part, yr_s, has_m = m.group(1), m.group(2), bool(m.group(3))
            yr = int(yr_s) + (1900 if int(yr_s) < 100 else 0)
            actual_types = by_num_year.get((num_part, yr), set()) - {tc}
            if actual_types:
                ext_classes["T1C_enactment_type_miscitation"] += 1
                type_miscitations.append((
                    r["code"], r["bo_id"], r["lang"], r["site"], tgt, "|".join(sorted(actual_types))
                ))
            elif yr < 1976:
                ext_classes["T4A_pre_1976_historical_frame"] += 1
            elif not has_m and yr < 2000:
                ext_classes["T4B_portuguese_metropolitan_instrument"] += 1
            else:
                ext_classes["T1D_unresolved_local_number"] += 1
        else:
            ext_classes["T1D_unresolved_local_number"] += 1

    # 2. Classify relative faults (186 rows)
    rel_by_doc_site = defaultdict(set)
    for r in rel_rows:
        rel_by_doc_site[(r["bo_id"], r["site"])].add(r["lang"])
    rel_classes = Counter()
    for r in rel_rows:
        langs = rel_by_doc_site[(r["bo_id"], r["site"])]
        if len(langs) == 2:
            rel_classes["T1E_bilateral_hierarchy_word_defect"] += 1
        elif r["bo_id"].startswith("CODE-") or int(r["bo_id"]) >= 18300:
            rel_classes["T1F_unilateral_bilingual_hierarchy_defect"] += 1
        else:
            rel_classes["T1G_pre1999_relative_reference_anomaly"] += 1

    # 3. Classify internal faults (1,846 rows)
    int_by_doc_target = defaultdict(set)
    for r in int_rows:
        int_by_doc_target[(r["bo_id"], r["site"], r["dangling_target"])].add(r["lang"])
    int_classes = Counter()
    citation_rot_rows = []
    for r in int_rows:
        langs = int_by_doc_target[(r["bo_id"], r["site"], r["dangling_target"])]
        is_par_ref = ":p" in r["dangling_target"]
        if len(langs) == 2 and is_par_ref and has_repeal_marker(r["bo_id"], r["lang"]):
            int_classes["T2A_post_amendment_citation_rot_candidate"] += 1
            citation_rot_rows.append((r["code"], r["bo_id"], r["lang"], r["site"], r["dangling_target"]))
        elif len(langs) == 2:
            int_classes["T1B_bilateral_dangling_provision_or_scope"] += 1
        else:
            int_classes["T1A_unilateral_or_asymmetric_dangling_ref"] += 1

    # 4. Classify bilingual citation divergences (967 enactments)
    ref_diff_classes = Counter()
    for r in ref_diff_rows:
        # Check if difference is pure paragraph specificity (e.g., zh cites 8:p4 while pt cites 8) vs distinct articles
        z_arts = {e.split("->")[1].split(":p")[0] for e in r["only_in_zh"].split("|") if "->" in e}
        p_arts = {e.split("->")[1].split(":p")[0] for e in r["only_in_pt"].split("|") if "->" in e}
        if z_arts != p_arts and z_arts and p_arts:
            ref_diff_classes["T1H_distinct_target_article_divergence"] += 1
        else:
            ref_diff_classes["T3A_granularity_or_clause_split_asymmetry"] += 1

    # 5. Classify bilingual article divergences (210 enactments)
    art_diff_classes = Counter()
    for r in art_diff_rows:
        if r["only_in_zh"] and r["only_in_pt"]:
            art_diff_classes["T1I_mutual_article_numbering_divergence"] += 1
        else:
            art_diff_classes["T3B_one_sided_html_heading_or_annex_omission"] += 1

    summary_rows = [
        ("T1A_unilateral_or_asymmetric_dangling_ref", "L1/T1 Legislative or Translation Citation Defect", int_classes["T1A_unilateral_or_asymmetric_dangling_ref"], "DL 79/92/M Art. 20(3) zh->10(2) vs pt->12(2); DL 50/91/M Art. 5(5) zh->2(2) vs pt->3(2)"),
        ("T1B_bilateral_dangling_provision_or_scope", "L1/T1 Bilateral Dangling Target or Cross-Annex Scope", int_classes["T1B_bilateral_dangling_provision_or_scope"], "Industrial Property Code (CODE:97/99/M) Art. 302 -> Art. 236(1) (Art. 236 has no numbered paragraphs)"),
        ("T2A_post_amendment_citation_rot_candidate", "L1/T2 Post-Repeal Citation Rot (Consolidated HTML)", int_classes["T2A_post_amendment_citation_rot_candidate"], "Law 9/2018 Art. 30(2) -> repealed Art. 20(2) (`二**` / `2**`)"),
        ("T1C_enactment_type_miscitation", "L1/T1 Enactment-Type Miscitation (Lei vs DL vs REGA)", ext_classes["T1C_enactment_type_miscitation"], "Admin. Reg. 46/2021 (pt) citing `Lei n.º 58/90/M` 4 times instead of `Decreto-Lei n.º 58/90/M`"),
        ("T1D_unresolved_local_number", "L1/T1 Unresolved Local Enactment Number", ext_classes["T1D_unresolved_local_number"], "Local-format citations absent from the 3,481 enactment register"),
        ("T4A_pre_1976_historical_frame", "T4 Pre-1976 Historical Enactment Boundary", ext_classes["T4A_pre_1976_historical_frame"], "Law 16/2008 Art. 17 citing `DL 406/1974` (Right of Assembly)"),
        ("T4B_portuguese_metropolitan_instrument", "T4 Portuguese Metropolitan Enactment Boundary", ext_classes["T4B_portuguese_metropolitan_instrument"], "Citations to sovereign Portuguese Acts/Decree-Laws without `/M` (e.g. `LEI 112/1991`, `DL 357/1993`)"),
        ("T1E_bilateral_hierarchy_word_defect", "L1/T1 Bilateral Hierarchy-Word Misdesignation", rel_classes["T1E_bilateral_hierarchy_word_defect"], "Law 27/2024 (ns10) Art. 54(1) citing `上款` / `no número anterior` in Paragraph 1"),
        ("T1F_unilateral_bilingual_hierarchy_defect", "L1/T1 Unilateral Bilingual Hierarchy-Word Defect", rel_classes["T1F_unilateral_bilingual_hierarchy_defect"], "Commercial Code Art. 811(1) zh `上款` vs pt `artigo anterior`; Law 26/2024 (ns2) Art. 4(1)(e) & (ns4) Art. 2"),
        ("T1G_pre1999_relative_reference_anomaly", "L1/T1-T3 Pre-1999 Relative Reference Anomaly", rel_classes["T1G_pre1999_relative_reference_anomaly"], "Historical pre-1999 decrees citing `上款`/`número anterior` at paragraph 1 or sole paragraph"),
        ("T1H_distinct_target_article_divergence", "L1/Eq Bilingual Distinct-Article Citation Conflict", ref_diff_classes["T1H_distinct_target_article_divergence"], "Civil Procedure Code Art. 986(3) zh->982(2) vs pt->981(2); DL 53/89/M Art. 24 zh->5 vs pt->15"),
        ("T3A_granularity_or_clause_split_asymmetry", "T3 Citation Granularity or Clause-Split Asymmetry", ref_diff_classes["T3A_granularity_or_clause_split_asymmetry"], "One language cites `Art. X, par. Y` while the other cites `Art. X` or splits sentences differently"),
        ("T1I_mutual_article_numbering_divergence", "L1/T1-T3 Mutual Article Numbering Divergence", art_diff_classes["T1I_mutual_article_numbering_divergence"], "Enactments with mutually non-overlapping article keys across Chinese and Portuguese HTML"),
        ("T3B_one_sided_html_heading_or_annex_omission", "T3 Official Gazette HTML Missing Heading / Annex Asymmetry", art_diff_classes["T3B_one_sided_html_heading_or_annex_omission"], "Civil Code (CODE:39/99/M) Chinese HTML missing headings for Arts. 851 & 1399 (merged into 850 & 1398)"),
        ("T1J_duplicate_article_designations", "L1/T1-T3 Duplicate Article Designations in Same Context", len(dup_rows), "Civil Procedure Code Art. 652; Law 17/2001 Art. 11"),
    ]

    write_tsv(
        RES_DIR / "taxonomy-summary.tsv",
        ["taxonomy_code", "layer_and_attribution", "count", "verified_exemplars"],
        summary_rows,
    )
    write_tsv(
        RES_DIR / "classified-external-miscitations.tsv",
        ["citing_code", "bo_id", "lang", "site", "cited_as", "actual_type_in_index"],
        type_miscitations,
    )
    write_tsv(
        RES_DIR / "classified-citation-rot.tsv",
        ["code", "bo_id", "lang", "site", "dangling_target"],
        citation_rot_rows,
    )

    tax_json = {
        "total_enactments_formalized": counts["distinct_legal_instruments_formalized"],
        "language_texts_formalized": counts["language_instruments_formalized"],
        "classes": [
            {"code": c, "category": cat, "count": cnt, "exemplars": ex}
            for c, cat, cnt, ex in summary_rows
        ],
    }
    (RES_DIR / "taxonomy-summary.json").write_text(
        json.dumps(tax_json, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    md_lines = [
        "# Defect Taxonomy & Attribution Ledger · 缺陷分類學與成因歸屬總表 · Taxonomia de Anomalias",
        "",
        "> **Methodological Rule (Hard Constraint #3)**: Machine-proved structural anomalies must never be lumped together as \"legislative errors\". Each kernel-verified finding is separated into **(T1) Legislative / Translation Drafting Defects**, **(T2) Post-Amendment Citation Rot**, **(T3) Official HTML / Compilation Artefacts**, and **(T4) Jurisdictional / Historical Frame Boundaries**.",
        "",
        "| Code | Attribution Category | Count | Representative Verified Macau Exemplars |",
        "|---|---|---:|---|",
    ]
    for c, cat, cnt, ex in summary_rows:
        md_lines.append(f"| `{c}` | {cat} | **{cnt:,}** | {ex} |")
    md_lines.extend([
        "",
        "## Enactment-Type Miscitations (`T1C`, Automatically Cross-Matched Against the 3,481 Index)",
        "",
        f"Total verified occurrences where an enactment cites a number/year that exists in Macau law under a **different statutory instrument type** (`Lei` vs `Decreto-Lei` vs `Regulamento Administrativo`): **{len(type_miscitations)}** (full table: [`results/classified-external-miscitations.tsv`](../results/classified-external-miscitations.tsv)).",
        "",
    ])
    (DOCS_DIR / "DEFECT_TAXONOMY.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"Classified taxonomy written: {len(summary_rows)} classes, {len(type_miscitations)} type miscitations.")


if __name__ == "__main__":
    main()
