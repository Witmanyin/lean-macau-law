"""Portable, text-free observations between Gazette extraction and Lean generation.

Each JSON line holds one instrument. References have endpoints, never expected
faults or search witnesses. Loading the snapshot reconstructs those from the
coordinates and the frozen instrument index.
"""
from collections import Counter
import gzip
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

FORMAT = "macau-structural-coordinates-v1"


def pack(c):
    namespace, article, suffix, paragraph, item = c
    if namespace < 0 or not 0 <= article < 100_000 or not all(
        0 <= x < 1_000 for x in (suffix, paragraph, item)
    ):
        raise ValueError(f"Out-of-range coordinate: {c}")
    return (((namespace * 100_000 + article) * 1000 + suffix) * 1000 + paragraph) * 1000 + item


def unpack(n):
    if not isinstance(n, int) or n < 0:
        raise ValueError(f"Invalid coordinate: {n!r}")
    n, item = divmod(n, 1000)
    n, paragraph = divmod(n, 1000)
    n, suffix = divmod(n, 1000)
    namespace, article = divmod(n, 100_000)
    return namespace, article, suffix, paragraph, item


def observations(doc):
    return {
        "bo_id": doc["boIdStr"], "numeric_id": doc["boId"], "code": doc["code"],
        "enact": doc["enact"], "language": doc["lang_tag"],
        "edition_scope": doc.get("edition_scope", "source_text"),
        "articles": [[pack(a["coord"]), a["paragraphs"], [pack(c) for c in a["subCoords"]],
                      [pack(c) for c in a.get("itemLookupAliases", [])]]
                     for a in doc["articles"]],
        "internal": [[pack(s), pack(t)] for s, t, _ in doc["internalRefs"]],
        "external": [[pack(s), t] for s, t, _ in doc["externalRefs"]],
        "relative": [[pack(s), n, plural] for s, n, plural in doc["relativeRefs"]],
    }


def restore(observation, positions, index_length):
    articles = [{"coord": unpack(row[0]), "paragraphs": row[1], "subCoords": [unpack(c) for c in row[2]],
                 "itemLookupAliases": [unpack(c) for c in row[3]] if len(row) > 3 else []}
                for row in observation["articles"]]
    nodes, witnesses = set(), {}
    for i, article in enumerate(articles):
        for slot, coord in enumerate([article["coord"], *article["subCoords"]]):
            nodes.add(coord)
            if slot < 256:
                witnesses.setdefault(coord, i * 256 + slot)
    internal = []
    for source, target in observation["internal"]:
        coord = unpack(target)
        internal.append((unpack(source), coord, witnesses.get(coord, len(articles) * 256)))
    external = [(unpack(s), tuple(t), positions.get(tuple(t), index_length))
                for s, t in observation["external"]]
    relative = [(unpack(s), p, pl) for s, p, pl in observation["relative"]]
    counts = Counter(a["coord"] for a in articles)
    rel_faults = []
    for site, par, plural in relative:
        if par <= 1:
            rel_faults.append((site, 2 if plural else 1))
        elif plural and par == 2:
            rel_faults.append((site, 3))
    lang = observation["language"]
    return {
        "boId": observation["numeric_id"], "boIdStr": observation["bo_id"],
        "code": observation["code"], "enact": tuple(observation["enact"]),
        "lang_tag": lang, "lang": {"cn": ".zh", "pt": ".pt"}[lang],
        "edition_scope": observation["edition_scope"],
        "articles": articles, "internalRefs": internal, "externalRefs": external, "relativeRefs": relative,
        "intFaults": [(s,t) for s,t,_ in internal if t not in nodes],
        "extFaults": [(s,t) for s,t,i in external if i == index_length],
        "dupArticles": sorted(c for c, n in counts.items() if n > 1),
        "relFaults": rel_faults,
    }


def save_inputs(path, index_list, bl_zh, bl_pt, bilingual_pairs, ocr_bilingual_pairs, unilateral_pt_items):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp_path = Path(tmp.name)
    try:
        with temp_path.open("wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
            def line(value):
                gz.write(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode() + b"\n")
            line({"format": FORMAT, "index": index_list})
            for group, records in (
                ("basic", [("basicLaw", "BL", bl_zh, bl_pt)]), ("paired", bilingual_pairs),
                ("print", ocr_bilingual_pairs), ("pt_only", unilateral_pt_items),
            ):
                for tag, category, *docs in records:
                    line([group, tag, category, [observations(d) for d in docs]])
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)


def load_inputs(path):
    groups = {k: [] for k in ("basic", "paired", "print", "pt_only")}
    identifiers = set()
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        header = json.loads(next(stream))
        if header["format"] != FORMAT:
            raise ValueError("Unsupported structural snapshot format")
        index = list(map(tuple, header["index"]))
        if len(index) != len(set(index)):
            raise ValueError("Duplicate instrument in snapshot index")
        positions = {x: n for n, x in enumerate(index)}
        for raw in stream:
            group, tag, category, docs = json.loads(raw)
            langs = [d["language"] for d in docs]
            if tag in identifiers or langs != (["pt"] if group == "pt_only" else ["cn", "pt"]):
                raise ValueError(f"Invalid instrument or language pairing: {tag}")
            identifiers.add(tag)
            groups[group].append((tag, category, *(restore(d, positions, len(index)) for d in docs)))
    if len(groups["basic"]) != 1:
        raise ValueError("Expected one Basic Law pair")
    _, _, bl_zh, bl_pt = groups["basic"][0]
    return index, bl_zh, bl_pt, groups["paired"], groups["print"], groups["pt_only"]
