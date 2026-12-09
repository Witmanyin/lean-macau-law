#!/usr/bin/env python3
"""Audit census membership, evidence coverage, and byte-reproduction of public results."""
import csv
from collections import Counter
import filecmp
import gzip
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from generate import BASIC_LAW_ENACT, parse_enact_tuple
from structural_snapshot import unpack

ROOT = Path(__file__).resolve().parents[1]


def check(condition, message):
    if not condition:
        raise SystemExit(message)


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t")


def verify_observations():
    frame = list(rows(ROOT / "data/census.tsv"))
    ids = {r["bo_id"]: parse_enact_tuple(r["type_code"], r["instrument_number"]) for r in frame}
    check(len(ids) == len(frame) == 3481, "Missing or duplicated frozen census ID")
    source_keys = set()
    portal = []
    for r in rows(ROOT / "data/sources.tsv"):
        key = r["bo_id"], r["language"]
        if r["kind"] == "local_html_entry":
            portal.append(key)
        if r["sha256"]:
            check(re.fullmatch(r"[0-9a-f]{64}", r["sha256"]) and r["url"].startswith(("https://","http://")),
                  f"Invalid source digest or URL: {key}")
            source_keys.add((*key, r["kind"]))
    check(len(portal) == 2 * len(ids) and set(portal) == {(i,l) for i in ids for l in ("cn","pt")},
          "Portal source register does not cover both entries for every census ID")

    coverage = {}
    for row in rows(ROOT / "results/language-coverage.tsv"):
        key = row["bo_id"], row["lang"]
        check(key not in coverage, f"Duplicate language coverage: {key}")
        coverage[key] = row
    seen = set()
    categories = Counter()
    sums = Counter()
    with gzip.open(ROOT / "data/structure.jsonl.gz", "rt", encoding="utf-8") as stream:
        header = json.loads(next(stream))
        check(list(map(tuple, header["index"])) == [BASIC_LAW_ENACT, *ids.values()], "Frozen index identity/order differs")
        for line in stream:
            group, tag, cat, docs = json.loads(line)
            ident = docs[0]["bo_id"]
            check(ident not in seen, f"Duplicate instrument ID: {ident}")
            seen.add(ident)
            categories[cat] += 1
            nonempty = 0
            for doc in docs:
                lang = doc["language"]
                key = ident, lang
                art = doc["articles"]
                scope = doc["edition_scope"]
                if ident in ids:
                    check(tuple(doc["enact"]) == ids[ident] and tag == ident and cat == ids[ident][0],
                          f"Incorrect local instrument identity: {ident}")
                check(doc["bo_id"] == ident and key in coverage, f"Missing language coverage: {key}")
                kind = {"BL": "basic_law_html", "CODE": "code_html"}.get(cat, "local_html_entry")
                if scope == "historical_print_headings_only":
                    kind = "original_print"
                if scope == "historical_ocr_excerpt":
                    kind = "gazette_pdf_ocr"
                check((*key, kind) in source_keys, f"No digest for the encoded edition: {key} {kind}")
                n_sub = sum(len(a[2]) for a in art)
                n_alias = sum(len(a[3]) for a in art)
                for a in art:
                    check(set(a[3]).issubset(a[2]), f"Alias absent from lookup addresses: {key}")
                published = coverage.pop(key)
                fields = ("articles","subdivision_coordinates","canonical_subdivision_coordinates","item_lookup_aliases")
                check([int(published[k]) for k in fields] == [len(art), n_sub, n_sub-n_alias, n_alias]
                      and published["edition_scope"] == scope and published["code"] == doc["code"],
                      f"Incorrect language observation: {key}")
                for k,n in (("articles_encoded", len(art)), ("subdivision_coordinates_encoded", n_sub),
                            ("item_lookup_aliases", n_alias), ("language_records_encoded", 1)):
                    sums[k] += n
                nonempty += bool(art)
                if cat == "BL":
                    check([unpack(a[0])[1] for a in art] == list(range(1, 146)), f"Basic Law headings: {lang}")
                    check(art[-1][1] == 3 and len(art[-1][2]) == 3, f"Basic Law annex boundary: {lang}")
                    check(any(unpack(s)[1] == 11 and t[0] == "PRC-CONST" for s,t in doc["external"]) and
                          not any(unpack(s)[1] == 11 and unpack(t)[1] == 31 for s,t in doc["internal"]),
                          f"Basic Law 11 cites the national Constitution: {lang}")
                    check(any(unpack(s)[1] == 89 and unpack(t) == (0,19,0,3,0) for s,t in doc["internal"])
                          and any(unpack(c) == (0,19,0,3,0) for a in art for c in a[2]), f"Basic Law 89 to 19(3): {lang}")
                if doc["code"] == "CODE:55/99/M":
                    suffixes = [unpack(a[0])[2] for a in art if unpack(a[0])[:2] == (0,652)]
                    check(suffixes == list(range(5)), f"Civil Procedure Code 652 through 652-D: {lang}")
            if ident in ids:
                sums["local_with_any_article"] += bool(nonempty)
                sums["local_with_articles_in_both_languages"] += nonempty == 2
            if group == "pt_only":
                absent = coverage.pop((ident, "cn"), {})
                check(absent.get("edition_scope") == "language_not_encoded" and int(absent["articles"]) == 0,
                      f"Missing explicit unencoded counterpart: {ident}")

    check(not coverage and ids.keys() <= seen and len(seen) == 3498 and categories["CODE"] == 16
          and categories["BL"] == 1, "Incomplete frame, code, Basic Law or language coverage")
    output = json.loads((ROOT / "results/counts.json").read_text())
    for k, n in sums.items():
        check(output[k] == n, f"Count mismatch: {k}: expected {n}, got {output[k]}")
    return dict(sums)


def verify_replay():
    with TemporaryDirectory(prefix="macau-law-verify-") as tmp:
        dest = Path(tmp)
        subprocess.run([sys.executable, "-B", str(ROOT / "tools/generate.py"), "--output-root", tmp],
                       stdout=subprocess.DEVNULL, check=True)
        shutil.copytree(ROOT / "evidence", dest / "evidence")
        (dest / "docs").mkdir()
        subprocess.run([sys.executable, "-B", str(ROOT / "tools/classify_taxonomy.py"), "--root", tmp], check=True)
        for folder in ("Gen", "results"):
            expected = {p.name for p in (dest / folder).iterdir() if not p.name.startswith(".")}
            actual = {p.name for p in (ROOT / folder).iterdir() if not p.name.startswith(".")}
            check(expected == actual, f"Inventory differs in {folder}: {expected ^ actual}")
        for path in dest.rglob("*"):
            if path.is_file() and "evidence" not in path.relative_to(dest).parts:
                rel = path.relative_to(dest)
                check((ROOT/rel).is_file() and filecmp.cmp(path, ROOT/rel, shallow=False), f"Rebuild differs: {rel}")


def verify_lean_sources():
    files = [*ROOT.glob("*.lean"), *(ROOT/"MoLaw").glob("*.lean"), *(ROOT/"Gen").glob("*.lean")]
    total = 0
    for p in files:
        code = re.sub(r"/-.*?-/", "", p.read_text(), flags=re.S)
        code = re.sub(r"--[^\n]*", "", code)
        check(not re.search(r"\b(sorry|admit|axiom)\b", code), f"Unchecked Lean declaration in {p.name}")
        total += len(re.findall(r"(?m)^\s*theorem\s+", code))
    tracked = subprocess.run(["git","-C",str(ROOT),"ls-files","-z"], check=True, capture_output=True).stdout.split(b"\0")
    check(not any(p.lower().endswith((b".pdf", b".sqlite", b".html", b".asp.gz", b".html.gz")) for p in tracked),
          "Raw source archive found among published files")
    return {"lean_sources":len(files), "theorem_declarations":total}


if __name__ == "__main__":
    census = verify_observations()
    verify_replay()
    print(json.dumps({"verified": "frozen census, per-language coverage and byte-for-byte replay",
                      **census, **verify_lean_sources()}, indent=2))
