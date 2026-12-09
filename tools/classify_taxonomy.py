#!/usr/bin/env python3
"""Summarize public structural results and attach scoped, versioned source reviews."""
import argparse
import csv
import io
import json
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
BOTH = {"cn", "pt"}
REVIEW_COMMIT = "40d08623173cbfaa36a0c4499f85e71097a9fc51"
TYPE_RESULTS = {
    "valid_portuguese_law", "web_tokenization", "print_spelling",
    "historical_type_mismatch",
}
HISTORY_RESULTS = {"historical_reference_corrected", "reference_to_repealed_subdivision"}
INPUTS = {
    "internal": ("faults-internal", "language/site/target record"),
    "external": ("faults-external", "language/site/target record"),
    "duplicate": ("faults-duplicates", "language/duplicate article coordinate"),
    "relative": ("faults-relative", "language/site/fault-kind record"),
    "article_diff": ("bilingual-article-divergences", "instrument with article-set differences"),
    "citation_diff": ("bilingual-citation-divergences", "instrument with citation-set differences"),
}


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def tsv(fields, records):
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fields.split(), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return buf.getvalue()


def unique(rows, fields):
    by_key = {}
    for r in rows:
        key = tuple(r[f] for f in fields.split())
        if key in by_key:
            raise ValueError(f"Duplicate {fields} in evidence or input: {key}")
        by_key[key] = r
    return by_key


def checked_url(value):
    u = urlsplit(value)
    if u.scheme != "https" or not u.netloc:
        raise ValueError(f"Invalid official source link: {value}")


def reviews(evidence):
    type_rows = read_rows(evidence / "enactment-type-review.tsv")
    type_keys = unique(type_rows, "code bo_id lang baseline_site baseline_target")
    positions = {int(r["baseline_tsv_line"]) for r in type_rows}
    if len(type_rows) != 23 or positions != set(range(2, 25)):
        raise ValueError("Historical audit must account for every row of the 23-row baseline table")
    for r in type_rows:
        if r["baseline_commit"] != REVIEW_COMMIT or r["assessment"] not in TYPE_RESULTS:
            raise ValueError("Unrecognized baseline or source assessment")
        checked_url(r["source_url"])
        checked_url(r["corroborating_url"])
    history_rows = read_rows(evidence / "reference-history.tsv")
    for r in history_rows:
        if (r["assessment"] not in HISTORY_RESULTS or not r["change_instrument"]
                or not r["change_provision"] or not r["source_provision"]):
            raise ValueError("A historical attribution requires a source provision and amending provision")
        date.fromisoformat(r["effective_date"])
        for f in ("source_url", "change_url", "corroborating_url"):
            checked_url(r[f])
    return type_keys, unique(history_rows, "code bo_id site target")


def coverage(rows):
    known = defaultdict(set)
    present = defaultdict(set)
    limited = defaultdict(set)
    for (code, bo, lang), r in unique(rows, "code bo_id lang").items():
        if lang not in BOTH or int(r["articles"]) < 0:
            raise ValueError(f"Invalid coverage row: {r}")
        known[code, bo].add(lang)
        if int(r["articles"]):
            present[code, bo].add(lang)
        if r["edition_scope"] in {"historical_ocr_excerpt", "historical_print_headings_only"}:
            limited[code, bo].add(lang)
    return known, present, limited


def classified_sites(raw, kind, present, history, limited=None):
    target_field = {"internal": "dangling_target", "relative": "fault_kind"}[kind]
    groups = defaultdict(set)
    for r in raw:
        groups[r["code"], r["bo_id"], r["site"], r[target_field]].add(r["lang"])
    out = []
    for key, languages in sorted(groups.items()):
        code, bo, site, target = key
        citation_history = history.get(key) if kind == "internal" else None
        if citation_history:
            category = citation_history["assessment"]
        elif present[code, bo] != BOTH:
            category = "missing_nonempty_counterpart"
        elif languages == BOTH:
            category = "same_coordinate_flagged_in_both"
        elif (limited or {}).get((code, bo), set()) & (BOTH - languages):
            category = "counterpart_excerpt_or_headings_only"
        else:
            category = "flagged_in_one_of_two_nonempty_texts"
        out.append(dict(code=code, bo_id=bo, site=site, target_or_kind=target,
                        flagged_languages="|".join(sorted(languages)), classification=category))
    return out


def edge_sets(raw):
    out = defaultdict(set)
    for e in raw.split("|"):
        if e:
            site, target = e.split("->")
            out[site].add(target)
    return out


def article_of(coord):
    # The first two fields retain the enactment namespace and article suffix.
    return ":".join(coord.split(":")[:2])


def citation_sites(rows, present, limited=None):
    out = []
    for r in rows:
        code, bo = r["code"], r["bo_id"]
        differences = [edge_sets(r[f"only_in_{lang}"]) for lang in ("zh", "pt")]
        full = [edge_sets(r[f"all_at_diff_sites_{lang}"]) for lang in ("zh", "pt")]
        sites = differences[0].keys() | differences[1].keys()
        if sites != full[0].keys() | full[1].keys():
            raise ValueError(f"Incomplete full target inventory at difference sites: {bo}")
        for site in sorted(sites):
            zh, pt = full[0][site], full[1][site]
            if zh - pt != differences[0][site] or pt - zh != differences[1][site]:
                raise ValueError(f"Full citation inventories disagree with difference edges: {bo} {site}")
            if present[code, bo] != BOTH:
                result = "missing_nonempty_counterpart"
            elif not zh or not pt:
                other_side = "pt" if zh else "cn"
                result = ("counterpart_excerpt_or_headings_only"
                          if other_side in (limited or {}).get((code, bo), set())
                          else "edges_extracted_on_one_side_at_site")
            elif {x.split(":", 1)[0] for x in zh} != {x.split(":", 1)[0] for x in pt}:
                result = "different_target_namespaces_require_alignment"
            elif {article_of(x) for x in zh} == {article_of(x) for x in pt}:
                result = "same_target_articles_different_subcoordinates"
            else:
                result = "different_target_articles_at_same_site"
            out.append(dict(code=code, bo_id=bo, site=site,
                            zh_targets="|".join(sorted(zh)), pt_targets="|".join(sorted(pt)),
                            classification=result))
    return out


def external_rows(raw, type_checks):
    current = unique(
        (dict(r, current_site=r["verified_current_site"] or r["baseline_site"]) for r in type_checks.values()),
        "code bo_id lang current_site baseline_target",
    )
    out = []
    for r in raw:
        key = tuple(r[f] for f in ("code", "bo_id", "lang", "site", "unindexed_target"))
        review = current.get(key)
        if review:
            label = review["assessment"]
        elif r["unindexed_target"].startswith("PRC-CONST:"):
            label = "identified_prc_constitution_outside_local_index"
        else:
            label = "unresolved_in_local_index"
        out.append(dict(**r, classification=label,
                        baseline_review_line=review["baseline_tsv_line"] if review else ""))
    return out


def summary_rows(inputs, groups):
    summary = []
    for name, (filename, unit) in INPUTS.items():
        summary.append(dict(measure="inventory", category=filename,
                            unit=unit, count=len(inputs[name])))
    for measure, (records, unit, categories) in groups.items():
        matches = Counter(r["classification"] for r in records)
        for cat in sorted(set(categories) | matches.keys()):
            summary.append(dict(measure=measure, category=cat, unit=unit, count=matches[cat]))
    return summary


def build(root):
    results = root / "results"
    inputs = {k: read_rows(results / f"{name}.tsv") for k, (name, _) in INPUTS.items()}
    known, present, limited = coverage(read_rows(results / "language-coverage.tsv"))
    for rows in inputs.values():
        for r in rows:
            key = r["code"], r["bo_id"]
            if key not in known or ("lang" in r and r["lang"] not in known[key]):
                raise ValueError(f"Alert outside encoded language roster: {key}")
    type_checks, history = reviews(root / "evidence")
    internal = classified_sites(inputs["internal"], "internal", present, history, limited)
    relative = classified_sites(inputs["relative"], "relative", present, {}, limited)
    sites = citation_sites(inputs["citation_diff"], present, limited)
    external = external_rows(inputs["external"], type_checks)
    historical_types = [r for r in type_checks.values() if r["assessment"] == "historical_type_mismatch"]
    confirmed_repeals = [r for r in history.values() if r["assessment"] == "reference_to_repealed_subdivision"]
    site_fields = "code bo_id site target_or_kind flagged_languages classification"
    type_fields = ("baseline_commit baseline_tsv_line code bo_id lang baseline_site verified_current_site baseline_target "
                   "assessment verified_location source_url corroborating_url note")
    history_fields = ("code bo_id site target assessment change_instrument source_provision change_provision "
                      "effective_date source_url change_url corroborating_url")
    site_categories = {"missing_nonempty_counterpart", "counterpart_excerpt_or_headings_only",
                       "same_coordinate_flagged_in_both",
                       "flagged_in_one_of_two_nonempty_texts"}
    groups = {
        "internal": (internal, "instrument/site/target", site_categories | HISTORY_RESULTS),
        "relative": (relative, "instrument/site/fault kind", site_categories),
        "external": (external, "language/site/target record", {"unresolved_in_local_index"}),
        "bilingual_citations": (sites, "instrument/site",
                                {"different_target_articles_at_same_site", "missing_nonempty_counterpart",
                                 "edges_extracted_on_one_side_at_site", "same_target_articles_different_subcoordinates",
                                 "different_target_namespaces_require_alignment", "counterpart_excerpt_or_headings_only"}),
        "review_of_40d0862": ([dict(classification=r["assessment"]) for r in type_checks.values()],
                              "row in prior release's 23-row review set", TYPE_RESULTS),
    }
    summary = summary_rows(inputs, groups)
    summary_data = {"classes": summary, "historical_enactment_type_review_commit": REVIEW_COMMIT,
                    "same_site_different_target_instruments": len({r["bo_id"] for r in sites
                        if r["classification"] == "different_target_articles_at_same_site"})}
    files = {
        "classified-internal-sites.tsv": tsv(site_fields, internal),
        "classified-relative-sites.tsv": tsv(site_fields, relative),
        "classified-bilingual-citation-sites.tsv": tsv("code bo_id site zh_targets pt_targets classification", sites),
        "classified-external-refs.tsv": tsv("code bo_id lang site unindexed_target classification baseline_review_line", external),
        "classified-external-miscitations.tsv": tsv(type_fields, historical_types),
        "classified-citation-rot.tsv": tsv(history_fields, confirmed_repeals),
        "taxonomy-summary.tsv": tsv("measure category unit count", summary),
        "taxonomy-summary.json": json.dumps(summary_data, indent=2, ensure_ascii=False) + "\n",
    }
    outputs = {results / name: data for name, data in files.items()}
    outputs[root / "docs" / "DEFECT_TAXONOMY.md"] = render_doc(summary_data, historical_types)
    return outputs


def render_doc(data, confirmed):
    by_law = {r["code"]: r for r in confirmed}
    injury = by_law["DL:78/85/M"]
    labour = by_law["DL:42/84/M"]
    rows = data["classes"]
    inventory = [f"| {r['category']} | {r['count']:,} | {r['unit']} |" for r in rows if r["measure"] == "inventory"]
    candidate = next(r["count"] for r in rows if r["category"] == "different_target_articles_at_same_site")
    explanations = [
        "# Audit results and legal attribution",
        "## Structural screening",
        "The six public inventories use the units below. A missing heading can affect several inventories. "
        "Each table describes the encoded snapshot; a historical or current legal defect requires a separately cited review.",
        "| Inventory | Rows | Unit |\n|---|---:|---|\n" + "\n".join(inventory),
        f"The Chinese and Portuguese lists give different target-article sets at **{candidate:,} matching "
        f"encoded source coordinates** in **{data['same_site_different_target_instruments']:,} instruments**. "
        "The comparison keeps the full targets on both sides, including shared references. The identity of each "
        "starting provision and target still needs checking against the bilingual publication, especially in "
        "republished instruments. One-sided extractions and different paragraph granularity are shown separately. "
        "[Site-level results](../results/classified-bilingual-citation-sites.tsv)",
        "Internal and relative references are grouped by originating instrument, location and target or reference kind. "
        "Two nonempty language records establish that both instruments have at least one encoded article. They do "
        "not establish that the particular clause exists in both. Records with an unavailable counterpart are marked "
        "separately, as are unmatched signals where the counterpart contains only headings or an OCR excerpt. "
        "[Internal references](../results/classified-internal-sites.tsv) · "
        "[Relative references](../results/classified-relative-sites.tsv) · [Counts and units](../results/taxonomy-summary.tsv)",
        "## Source review of enactment-type alerts",
        f"All 23 rows formerly reported as type miscitations in commit `{REVIEW_COMMIT[:7]}` were checked. "
        "Fifteen cite Portuguese statutes correctly. Two reflect tokenization of a compound Portuguese name. "
        "Four come from a printed spelling error in the same compound. "
        f"The remaining **{len(confirmed)}** rows are source-supported historical Chinese instrument-type mismatches.",
        "- Decree-Law 78/85/M, article 51(5). The Chinese print calls 94/84/M a law, while the Portuguese "
        "print identifies the decree-law. [Chinese print, p. 2099](" + injury["source_url"] + ") · "
        "[Portuguese print, p. 2086](" + injury["corroborating_url"] + ") · "
        "[Target decree-law](https://bo.dsaj.gov.mo/bo/i/84/35/declei94.asp)\n"
        "- Decree-Law 42/84/M, annex table, note (1). The separately printed Chinese translation calls 14/84/M "
        "a law. The baseline assigned the footnote to article 36. [Chinese print, p. 1444](" + labour["source_url"] + ") · "
        "[Target decree-law](" + labour["corroborating_url"] + ")",
        "These two observations concern the law's designation. Their effects on individual decisions remain "
        "unestablished. Current unresolved external targets remain leads unless linked to source evidence. "
        "The prior 23-row review can be reconstructed even if the current parser no longer emits a given alert. "
        "For four references in Decree-Law 85/89/M, the reviewed editorial note follows article 9(6). "
        "The evidence retains the previous parser's article 5(6) coordinate and records the corrected coordinate "
        "used to link current occurrences. "
        "[All 23 baseline rows and official sources](../evidence/enactment-type-review.tsv) · "
        "[Current external occurrences](../results/classified-external-refs.tsv)",
        "## Changes over time",
        "Law 27/2024, Annex III, item 48(1), corrected the reference in article 302 of the Industrial Property Regime "
        "with effect from 7 January 2025. The wording in the older snapshot is evidence of a previously corrected "
        "reference. [Official amending law](https://bo.dsaj.gov.mo/bo/i/2025/01/lei27.asp?printer=1) · "
        "[Official concordance, p. 90](https://www.dsaj.gov.mo/other/pre-leg/docs/lei-27-2024_Ref_Anexo_III_pt.pdf#page=90)",
        "Article 30(2) of Law 9/2018 preserves employment-related rights linked to earlier appointments. Law 1/2026 "
        "expressly repealed the cited article 20(2) from 1 June 2026. A transition clause can continue to refer "
        "to an earlier appointment after its legal basis is repealed. Only a documented target and effective date "
        "support this historical classification. The retained filename `classified-citation-rot.tsv` records a "
        "reference to a repealed subdivision and gives its legal context. [Express repeal and commencement](https://bo.dsaj.gov.mo/bo/i/2026/08/lei01_cn.asp) · "
        "[Version evidence and source locations](../evidence/reference-history.tsv)",
        "Rebuild these tables from the published inventories with `python3 -B tools/classify_taxonomy.py`. "
        "Add `--check` to compare every generated classification table and this document byte for byte.",
    ]
    return "\n\n".join(explanations) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare output without writing")
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root containing results and evidence")
    args = parser.parse_args()
    root = args.root.resolve()
    stale = []
    for path, content in build(root).items():
        data = content.encode("utf-8")
        if not path.exists() or path.read_bytes() != data:
            if args.check:
                stale.append(str(path.relative_to(root)))
            else:
                path.write_bytes(data)
    if stale:
        sys.exit("Outdated classification outputs: " + ", ".join(stale))


if __name__ == "__main__":
    main()
