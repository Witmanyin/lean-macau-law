"""Export source provenance or audit a public source against its frozen digest."""
import argparse
import csv
import gzip
import json
import hashlib
import re
import sys
from pathlib import Path
from urllib.request import Request, urlopen

DATA = Path(__file__).resolve().parents[1] / "data"


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t")


def write(path, columns, records):
    with path.open("w", encoding="utf-8", newline="") as stream:
        out = csv.DictWriter(stream, fieldnames=columns.split(), delimiter="\t", lineterminator="\n")
        out.writeheader()
        out.writerows(records)


def digest(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rb") as stream:
        return hashlib.sha256(stream.read()).hexdigest()


def build(root, dest):
    dest.mkdir(parents=True, exist_ok=True)
    frame_cols = "bo_id type_code instrument_number regime publication_date gazette_zh gazette_pt legismac_id"
    frame = [{k:r[k] for k in frame_cols.split()} for r in rows(root/"study/core-laws.tsv")]
    write(dest/"census.tsv", frame_cols, frame)
    sources = []

    def add(ident, lang, kind, state, url, path, expected, pages=""):
        if path:
            actual = digest(root/path)
            if expected and actual != expected:
                raise ValueError(f"Source hash mismatch for {ident}/{lang}: {path}")
            expected = actual
        sources.append(dict(bo_id=ident, language=lang, kind=kind, portal_status=state, url=url,
                            source_path=path, sha256=expected, pdf_pages=pages))

    for row in rows(root/"access/manifest.tsv"):
        add(row["bo_id"], row["language"], "local_html_entry", row["status"],
            row["final_url"] or row["source_url"], row["raw_path"], row["sha256"])
    for row in rows(root/"scope-3481/codes/sources.tsv"):
        if row["role"] == "body":
            add("CODE-"+row["bo_id"], row["language"], "code_html", "body", row["url"],
                "scope-3481/codes/"+row["path"], row["sha256"])
    for lang, slug in (("cn","zh-hant"), ("pt","pt")):
        add("BL-1993", lang, "basic_law_html", "body", f"https://www.al.gov.mo/{slug}/basic-law.html",
            f"study/sources/basic-law-{slug}.html.gz", "")
    ocr = {}
    for row in rows(root/"access/ocr-article-pairs.tsv"):
        for lang, key in (("cn","pages_zh"),("pt","pages_pt")):
            k = (row["bo_id"],lang,row["pdf_url"],row["pdf_sha256"])
            ocr.setdefault(k,set()).update(int(n) for n in re.findall(r"\d+", row[key]))
    for (ident,lang,url,sha), pages in sorted(ocr.items()):
        asset = hashlib.sha256(url.encode()).hexdigest()[:20] + ".pdf"
        add(ident, lang, "gazette_pdf_ocr", "partial_transcription", url, "access/pdf/"+asset, sha,
            "|".join(map(str, sorted(pages))))
    extra_sources = [
        ("7181", "pt", "original_print", "reviewed_article_headings",
         "https://images.bo.dsaj.gov.mo/bo/i/87/06/dl-6-87.pdf",
         "access/pdf/b707cdd953232b51ea33.pdf", "1-7"),
        ("4400", "cn", "separate_chinese_print", "located_separately",
         "https://images.bo.dsaj.gov.mo/bo/i/81/27/bo-i-27-81.pdf", "bo-i-27-81.pdf", "4"),
        ("4604", "cn", "separate_chinese_print", "located_separately",
         "https://images.bo.dsaj.gov.mo/bo/i/82/02/bo-i-2-82.pdf", "bo-i-2-82.pdf", "3"),
        ("6135", "cn", "separate_chinese_print", "located_separately",
         "https://images.bo.dsaj.gov.mo/bo/i/85/17/bo-i-17-85.pdf", "bo-i-17-85.pdf", "4"),
        ("7485", "cn", "authenticated_chinese_print", "located_separately",
         "https://images.bo.dsaj.gov.mo/bo/i/99/50/resol-78-99.pdf", "resol-78-99.pdf", "10"),
    ]
    for ident, lang, kind, state, url, file, pages in extra_sources:
        path = file if "/" in file else "scope-3481/coverage-round3/archive/sources/"+file
        add(ident, lang, kind, state, url, path, "", pages)
    write(dest/"sources.tsv", "bo_id language kind portal_status url source_path sha256 pdf_pages", sources)


def source_bytes(record, root):
    if root:
        path = root / record["source_path"]
        return gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
    request = Request(record["url"], headers={"User-Agent": "Macau-law-source-audit/1.0"})
    with urlopen(request, timeout=30) as stream:
        return stream.read()


def compare_html(ident, lang, raw):
    from generate import parse_raw_instrument
    from structural_snapshot import observations

    with gzip.open(DATA / "structure.jsonl.gz", "rt", encoding="utf-8") as stream:
        index = [tuple(e) for e in json.loads(next(stream))["index"]]
        for line in stream:
            _, _, category, docs = json.loads(line)
            for doc in docs:
                if (doc["bo_id"], doc["language"]) != (ident, lang):
                    continue
                if doc["edition_scope"] != "source_text":
                    raise ValueError("This language record is based on an excerpt or print headings")
                positions = {e: (e, i) for i, e in enumerate(index)}
                parsed = parse_raw_instrument(raw, doc["numeric_id"], ident, tuple(doc["enact"]),
                                              lang, positions, len(index), category not in {"BL", "CODE"})
                # Normalize tuples to JSON arrays for comparison with the portable input.
                actual = json.loads(json.dumps(observations(parsed)))
                return actual == doc
    raise ValueError("No encoded language record at this ID")


def check_source(ident, lang, root, kind, reparse=False):
    matches = [r for r in rows(DATA/"sources.tsv") if r["bo_id"] == ident and r["language"] == lang
               and (not kind or r["kind"] == kind)]
    if not matches:
        raise ValueError("No such ID, language or source kind in data/sources.tsv")
    match = True
    for r in matches:
        print(r["kind"], r["url"], flush=True)
        if not r["sha256"]:
            print("No frozen digest available"); match = False; continue
        if root and not r["source_path"]:
            print("No source path recorded in the local archive")
            match = False
            continue
        raw = source_bytes(r, root)
        actual = hashlib.sha256(raw).hexdigest()
        print("expected", r["sha256"], "observed", actual)
        agrees = actual == r["sha256"]
        if reparse:
            structure_agrees = compare_html(ident, lang, raw)
            print("Re-extracted structural observations:", "match" if structure_agrees else "differ")
            agrees = agrees and structure_agrees
        match &= agrees
    return match


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    cmds = ap.add_subparsers(dest="command", required=True)
    export = cmds.add_parser("export", help="Rebuild both metadata tables from a local source archive")
    export.add_argument("--input-root", required=True, type=Path)
    export.add_argument("--output", type=Path, default=DATA)
    audit = cmds.add_parser("check", help="Compare live source bytes or a local archive copy")
    audit.add_argument("bo_id")
    audit.add_argument("language", choices=("cn","pt"))
    audit.add_argument("--kind")
    audit.add_argument("--input-root", type=Path)
    audit.add_argument("--reparse", action="store_true",
                       help="Report both byte identity and agreement of all re-extracted HTML observations")
    args = ap.parse_args()
    if args.command == "check" and args.reparse and args.kind not in {"local_html_entry","basic_law_html","code_html"}:
        ap.error("--reparse requires a single HTML --kind")
    if args.command == "export":
        build(args.input_root, args.output)
    else:
        return 0 if check_source(args.bo_id, args.language, args.input_root, args.kind, args.reparse) else 1


if __name__ == "__main__":
    sys.exit(main())
