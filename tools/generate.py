#!/usr/bin/env python3
"""Generate Lean declarations and reports from Macau Gazette structural observations."""
import argparse
import csv
import gzip
import hashlib
import heapq
import json
import re
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent
if __package__:
    from .gazette_parser import FOOT, INLINE_CN, INLINE_PT, SECTION, chinese, decode, heading, tidy
    from .structural_snapshot import load_inputs, save_inputs
else:
    from gazette_parser import FOOT, INLINE_CN, INLINE_PT, SECTION, chinese, decode, heading, tidy
    from structural_snapshot import load_inputs, save_inputs

LANDMARK_EXTRA = [
    ("DL", "101/99/M"),
    ("DL", "79/92/M"),
    ("DL", "50/91/M"),
    ("DL", "52/97/M"),
    ("DL", "53/89/M"),
    ("REGA", "28/2004"),
    ("REGA", "34/2009"),
    ("REGA", "17/2018"),
    ("REGA", "18/2018"),
    ("REGA", "32/2018"),
    ("REGA", "39/2022"),
    ("REGA", "19/2023"),
]

CODE_TITLES = {
    "39/99/M": "Código Civil / 民法典",
    "40/99/M": "Código Comercial / 商法典",
    "55/99/M": "Código de Processo Civil / 民事訴訟法典",
    "58/95/M": "Código Penal / 刑法典",
    "48/96/M": "Código de Processo Penal / 刑事訴訟法典",
    "110/99/M": "Código de Processo Administrativo Contencioso / 行政訴訟法典",
    "97/99/M": "Regime Jurídico da Propriedade Industrial / 工業產權法律制度",
    "63/99/M": "Regime das Custas nos Tribunais / 法院訴訟費用制度",
    "62/99/M": "Código do Notariado / 公證法典",
    "59/99/M": "Código do Registo Civil / 民事登記法典",
    "57/99/M": "Código do Procedimento Administrativo / 行政程序法典",
    "56/99/M": "Código do Registo Comercial / 商業登記法典",
    "46/99/M": "Código do Registo Predial / 物業登記法典",
    "9/2003": "Código de Processo do Trabalho / 勞動訴訟法典",
    "17/93/M": "Regulamento do Código da Estrada / 道路法典規章",
    "16/93/M": "Código da Estrada / 道路法典",
}

CN_DIGITS = r"[0-9〇零一二兩三四五六七八九十百千]+"

RE_CN_PAR = re.compile(rf"^(?:([一二三四五六七八九十百]+)\s*、|第({CN_DIGITS})款)")
RE_CN_ITEM_NUM = re.compile(rf"^[（(]({CN_DIGITS})[）)]")
RE_CN_ITEM_ALPHA = re.compile(r"^([a-zA-Z])\s*[)）]")

RE_PT_PAR = re.compile(r"^(\d+)\s*\.(?!\d)")
RE_PT_ITEM_NUM = re.compile(r"^(\d+)\s*\)")
RE_PT_ITEM_ALPHA = re.compile(r"^([a-zA-Z])\s*\)")

RE_QUOTED_ZH = re.compile(r"「[^」]*」|『[^』]*』|“[^”]*”")
RE_QUOTED_PT = re.compile(r"«[^»]*»|“[^”]*”|\"[^\"]*\"")

OPEN_QUOTES = ("“", "「", "『", "«")
CLOSE_QUOTES = ("”", "」", "』", "»")

ACT_NUM = r"(?P<num>\d{1,4})(?:\s*-\s*(?P<suf>[A-Za-z]{1,2}))?\s*/\s*(?P<year>\d{2,4})(?P<m>\s*/\s*[Mm])?"
RE_EXT_ZH = re.compile(rf"第\s*{ACT_NUM}\s*號(?P<kind>法律|法令|行政法規)")
RE_EXT_PT = re.compile(
    rf"(?<![\w-])(?:do(?=decreto))?(?P<kind>(?:decreto|derecto|dec\.)[\s-]+lei|lei|regulamento\s+administrativo)"
    rf"\s+(?:n\s*\.\s*[oº°]\s*)?{ACT_NUM}\b",
    re.IGNORECASE,
)
RE_BASIC_LAW_ZH = re.compile(r"澳門特別行政區基本法")
RE_BASIC_LAW_PT = re.compile(r"\bLei\s+Básica\b", re.IGNORECASE)

KIND_MAP_ZH = {"法律": "LEI", "法令": "DL", "行政法規": "REGA"}
KIND_CODE = {"BL": 1, "LEI": 2, "DL": 3, "REGA": 4, "CODE": 5, "PRC-CONST": 6}

RE_GUARD_ZH = re.compile(
    r"號(?:法律|法令|行政法規|訓令|批示)|《[^》]+》|基本法|憲法|宪法|組織章程|修改|廢止|增加|取代|重刊"
)
RE_GUARD_PT = re.compile(
    r"\b(?:lei|decreto-lei|decreto\s+lei|dec\.-lei|regulamento\s+administrativo|portaria|"
    r"despacho|constituição|código|estatuto|diploma|convenção|acordo|altera\w*|revoga\w*|adita\w*|republica\w*)\b",
    re.IGNORECASE,
)

# Amendments use both 第十-A條 and 第十條-A for the same article.
CN_POST_ART_SUFFIX = re.compile(rf"第\s*({CN_DIGITS})\s*條\s*-\s*([A-Za-z]{{1,2}})(?![A-Za-z])")

RE_SELF_ZH = re.compile(
    rf"本法(?:律|令|規|典)?第\s*({CN_DIGITS})(?:\s*-\s*([A-Za-z]{{1,2}}))?\s*條(?:第\s*({CN_DIGITS})\s*款)?"
)
RE_SELF_PT = re.compile(
    r"(?:n\s*\.\s*[oº°]\s*(\d+)\s+do\s+)?"
    r"art(?:igo|\.)\s*(\d+)(?:\s*\.\s*[oº°])?(?:\s*-\s*([A-Za-z]{1,2}))?"
    r"\s+(?:d[oa]\s+presente|dest[ea])\s+(?:lei|decreto-lei|regulamento|diploma|código)",
    re.IGNORECASE,
)

RE_INT_QUAL_ZH = re.compile(
    rf"第\s*({CN_DIGITS})(?:\s*-\s*([A-Za-z]{{1,2}}))?\s*條\s*第\s*({CN_DIGITS})\s*款"
)
RE_INT_ART_ZH = re.compile(
    rf"第\s*({CN_DIGITS})(?:\s*-\s*([A-Za-z]{{1,2}}))?\s*條(?!\s*第\s*{CN_DIGITS}\s*款)"
)

RE_INT_QUAL_PT = re.compile(
    r"\bn(?:úmero|\.\s*[oº°])\s*(\d+)\s+do\s+art(?:igo|\.)\s*(\d+)(?:\s*\.\s*[oº°])?(?:\s*-\s*([A-Za-z]{1,2})\b)?",
    re.IGNORECASE,
)
RE_INT_ART_PT = re.compile(
    r"\bart(?:igo|\.)\s*(\d+)(?:\s*\.\s*[oº°])?(?:\s*-\s*([A-Za-z]{1,2})\b)?",
    re.IGNORECASE,
)

RE_REL_PLURAL_ZH = re.compile(r"前數款|以上各款")
RE_REL_SING_ZH = re.compile(r"上款")
RE_REL_PLURAL_PT = re.compile(r"\bn(?:úmeros|\.\s*[oº°]s)\s+anteriores\b", re.IGNORECASE)
RE_REL_SING_PT = re.compile(r"\bn(?:úmero|\.\s*[oº°])\s+anterior\b", re.IGNORECASE)

PRC_CONSTITUTION = ("PRC-CONST", 1, 0, 1982, False)
PRC_CONSTITUTION_ZH = re.compile(r"中[華华]人民共和[國国][憲宪]法")
PRC_CONSTITUTION_PT = re.compile(r"Constituição\s+da\s+República\s+Popular\s+da\s+China", re.IGNORECASE)
PT_ORDINALS = {s: i for i, s in enumerate(
    "primeiro segundo terceiro quarto quinto sexto sétimo oitavo nono décimo".split(), start=1
)}
PT_NATURAL_PAR = re.compile(r"\bparágrafo\s+(" + "|".join(PT_ORDINALS) + r")(?=\s+do\s+artigo)", re.IGNORECASE)

BASIC_LAW_ENACT = ("BL", 1, 0, 1993, False)


def norm_text(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    s = s.translate(str.maketrans({"－": "-", "‐": "-", "–": "-", "—": "-", "\u00ad": None}))
    return s


def parse_cn_int(token: str) -> int:
    return int(chinese(token))


def encode_alpha_suf(suf: str) -> int:
    val = 0
    for ch in (suf or "").upper():
        if "A" <= ch <= "Z":
            val = val * 27 + (ord(ch) - 64)
    return val


def decode_alpha_suf(val: int) -> str:
    if val == 0:
        return ""
    chars = []
    while val > 0:
        rem = val % 27
        chars.append(chr(64 + rem))
        val //= 27
    return "".join(reversed(chars))


def label_to_art_suf(label: str):
    if label == "unique":
        return 0, 0
    m = re.fullmatch(r"(\d+)([A-Za-z]*)", label.strip())
    if not m:
        return 99999, 0
    return min(99999, int(m.group(1))), min(999, encode_alpha_suf(m.group(2)))


def coord_to_int(c: tuple) -> int:
    ns, art, suf, par, item = c
    return ((((ns * 100000 + art) * 1000 + suf) * 1000 + par) * 1000 + item)


def lean_coord(c: tuple) -> str:
    return str(coord_to_int(c))


def coord_to_str(c: tuple) -> str:
    ns, art, suf, par, item = c
    if ns == 999:
        return "quoted_amendment"
    art_s = "unique" if art == 0 else f"{art}{decode_alpha_suf(suf)}"
    out = f"ns{ns}:{art_s}"
    if par > 0:
        out += f":p{par}"
    if item > 0:
        if item > 100:
            out += f":i{chr(96 + item - 100)}"
        else:
            out += f":i{item}"
    return out


def parse_enact_tuple(tc: str, raw_num: str):
    clean = raw_num.strip().upper().replace(" ", "")
    m = re.fullmatch(r"(\d+)(?:-([A-Z]+))?/(\d{2,4})(/M)?", clean)
    if not m:
        raise ValueError(f"Unrecognized instrument number: {tc} {raw_num}")
    num = int(m.group(1))
    suf = encode_alpha_suf(m.group(2) or "")
    yr = int(m.group(3))
    if yr < 100:
        yr += 1900
    has_m = bool(m.group(4))
    return (tc, num, suf, yr, has_m)


def enact_to_str(e: tuple) -> str:
    tc, num, suf, yr, has_m = e
    if tc == "PRC-CONST":
        return "PRC-CONST:1982"
    if tc == "BL":
        return "BL:1/1993"
    suf_s = f"-{decode_alpha_suf(suf)}" if suf else ""
    yr_s = f"{yr % 100:02d}" if (has_m and 1900 <= yr < 2000) else str(yr)
    m_s = "/M" if has_m else ""
    return f"{tc}:{num}{suf_s}/{yr_s}{m_s}"


def enact_to_int(e: tuple) -> int:
    tc, num, suf, yr, has_m = e
    return ((((KIND_CODE[tc] * 2 + (1 if has_m else 0)) * 10000 + yr) * 100000 + num) * 1000 + suf)


def lean_enact(e: tuple) -> str:
    return str(enact_to_int(e))


def extract_host_articles(raw_bytes: bytes, lang: str, allow_restart: bool = True, basic_law: bool = False):
    doc = decode(raw_bytes)
    areas = doc.xpath('//*[@id="content"]') or doc.xpath("//body") or [doc]

    host_entries = []
    external_only_texts = []

    active = None
    started = False
    end = False
    ns = 0
    seen_in_ns = set()
    quote_depth = 0

    for el in areas[0].xpath(".//h1|.//h2|.//h3|.//h4|.//h5|.//h6|.//p"):
        if el.xpath("ancestor::table"):
            continue
        lines = tidy(el.text_content())
        if not lines:
            continue

        # On the Assembly site the annexes follow art. 145 in the same DOM tree.
        if basic_law and el.tag.startswith("h") and "145" in seen_in_ns and re.match(
            r"^(?:附件一|anexo\s+i\b)", lines, re.IGNORECASE
        ):
            break

        opens = sum(lines.count(q) for q in OPEN_QUOTES)
        closes = sum(lines.count(q) for q in CLOSE_QUOTES)
        starts_quoted = lines.lstrip().startswith(OPEN_QUOTES)

        if quote_depth > 0 or (starts_quoted and opens > closes):
            external_only_texts.append(lines)
            quote_depth = max(0, quote_depth + opens - closes)
            continue

        # Try the whole heading before splitting off any inline provision. A
        # suffix like " - A" can otherwise be read as the start of body text.
        title = re.sub(r"\s*\([^()]+\)\s*$", "", lines) if el.tag.startswith("h") else lines
        key = "" if starts_quoted else heading(title, lang)
        inline = None
        if not key and not starts_quoted:
            inline = (INLINE_CN if lang == "cn" else INLINE_PT).match(lines)
            key = heading(inline[1], lang) if inline else ""
        if key:
            if allow_restart and key == "1" and "1" in seen_in_ns and len(seen_in_ns) >= 2:
                ns += 1
                seen_in_ns = set()
            seen_in_ns.add(key)
            started = True
            end = False
            pars = [inline[2]] if inline else []
            host_entries.append([ns, key, pars])
            active = host_entries[-1]
            continue

        if allow_restart and SECTION.fullmatch(lines):
            if seen_in_ns:
                ns += 1
                seen_in_ns = set()
            active = None
            started = False
            continue

        if not started or end:
            continue
        if FOOT.match(lines):
            end = True
            active = None
            continue
        if el.tag == "p" and active and len(lines) > 2 and not lines.lstrip().startswith(("*", "[ 註", "[ Nota")):
            active[2].append(lines)

    return host_entries, external_only_texts


def build_enactment_index(input_root):
    """Load `BL:1/1993` + all 3,481 canonical Macau enactments from `study/core-laws.tsv`."""
    index_list = [BASIC_LAW_ENACT]
    alias_map = {BASIC_LAW_ENACT: (BASIC_LAW_ENACT, 0)}
    with (input_root / "study" / "core-laws.tsv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            tc = r["type_code"].strip().upper()
            et = parse_enact_tuple(tc, r["instrument_number"])
            idx = len(index_list)
            index_list.append(et)
            alias_map[et] = (et, idx)
    return index_list, alias_map


def canonicalize_ext_ref(tc: str, num_s: str, suf_s: str, year_s: str, has_m: bool, alias_map: dict, oob_idx: int):
    yr = int(year_s.strip())
    if yr < 100:
        yr += 1900
    et = (tc, int(num_s), encode_alpha_suf(suf_s or ""), yr, has_m)
    if et in alias_map:
        return alias_map[et]
    return et, oob_idx


def parse_entries_instrument(
    entries: list,
    quoted_blocks: list,
    bo_id_int: int,
    bo_id_label: str,
    self_enact: tuple,
    lang_tag: str,
    alias_map: dict,
    index_len: int,
):
    lean_lang = ".zh" if lang_tag == "cn" else ".pt"

    articles = []
    node_buckets = []
    parsed_articles_raw = []

    for ns_val, label, paragraphs in entries:
        art_n, suf_n = label_to_art_suf(label)
        art_coord = (ns_val, art_n, suf_n, 0, 0)
        sub_coords = []
        seen_subs = set()
        lookup_aliases = set()
        top_level_items = set()
        par_records = []
        current_p = 0
        has_sub_items = False

        def add_sub(c: tuple):
            if c not in seen_subs:
                seen_subs.add(c)
                sub_coords.append(c)

        def add_item(number):
            shortcut = (ns_val, art_n, suf_n, 0, number)
            add_sub(shortcut)
            if current_p:
                lookup_aliases.add(shortcut)
                add_sub((ns_val, art_n, suf_n, current_p, number))
            else:
                top_level_items.add(shortcut)

        for p_text in paragraphs:
            t = norm_text(p_text).strip()
            if lang_tag == "cn":
                mp = RE_CN_PAR.match(t)
                if mp:
                    current_p = min(999, parse_cn_int(mp.group(1) or mp.group(2)))
                    add_sub((ns_val, art_n, suf_n, current_p, 0))
                    par_records.append((current_p, t))
                    continue
                mi = RE_CN_ITEM_NUM.match(t)
                if mi:
                    has_sub_items = True
                    inum = min(99, parse_cn_int(mi.group(1)))
                    add_item(inum)
                    par_records.append((current_p, t))
                    continue
                ma = RE_CN_ITEM_ALPHA.match(t)
                if ma:
                    has_sub_items = True
                    icode = 100 + (ord(ma.group(1).lower()) - 96)
                    add_item(icode)
                    par_records.append((current_p, t))
                    continue
            else:
                mp = RE_PT_PAR.match(t)
                if mp:
                    current_p = min(999, int(mp.group(1)))
                    add_sub((ns_val, art_n, suf_n, current_p, 0))
                    par_records.append((current_p, t))
                    continue
                mi = RE_PT_ITEM_NUM.match(t)
                if mi:
                    has_sub_items = True
                    inum = min(99, int(mi.group(1)))
                    add_item(inum)
                    par_records.append((current_p, t))
                    continue
                ma = RE_PT_ITEM_ALPHA.match(t)
                if ma:
                    has_sub_items = True
                    icode = 100 + (ord(ma.group(1).lower()) - 96)
                    add_item(icode)
                    par_records.append((current_p, t))
                    continue
            if self_enact == BASIC_LAW_ENACT:
                current_p += 1
                add_sub((ns_val, art_n, suf_n, current_p, 0))
            par_records.append((current_p, t))

        par_count = sum(1 for c in sub_coords if c[3] > 0 and c[4] == 0)
        if par_count == 0 and paragraphs:
            par_count = 1
        articles.append({
            "coord": art_coord, "paragraphs": par_count, "subCoords": sub_coords,
            "itemLookupAliases": sorted(lookup_aliases - top_level_items),
        })
        art_idx = len(articles) - 1
        node_buckets.append((art_idx, [art_coord] + sub_coords))
        parsed_articles_raw.append((ns_val, art_n, suf_n, has_sub_items, par_records))

    node_index = {}
    node_set = set()
    for art_idx, bucket in node_buckets:
        for slot_idx, c in enumerate(bucket):
            node_set.add(c)
            if slot_idx < 256:
                node_index.setdefault(c, art_idx * 256 + slot_idx)
    oob_node = len(articles) * 256

    internal_refs = []
    external_refs = []
    relative_refs = []
    seen_int = set()
    seen_ext = set()
    seen_rel = set()

    # For a single-code instrument (`CODE`), also treat its approving Decree-Law/Law as self for ext filtering
    approving_equiv = None
    if self_enact[0] == "CODE":
        approving_tc = "LEI" if (self_enact[1] == 9 and self_enact[3] == 2003) else "DL"
        approving_equiv = (approving_tc, self_enact[1], self_enact[2], self_enact[3], self_enact[4])

    def add_int(site: tuple, target: tuple):
        if target[1] >= 100000 or target[3] >= 1000:
            return
        if (site[0], site[1], site[2]) == (target[0], target[1], target[2]) and (
            target[3] == 0 or site[3] == target[3]
        ):
            return
        key = (site, target)
        if key not in seen_int:
            seen_int.add(key)
            internal_refs.append((site, target, node_index.get(target, oob_node)))

    def add_ext(site: tuple, target_enact: tuple, idx: int):
        if target_enact == self_enact or target_enact == approving_equiv:
            return
        if target_enact[1] >= 100000 or target_enact[3] >= 10000:
            return
        key = (site, target_enact)
        if key not in seen_ext:
            seen_ext.add(key)
            external_refs.append((site, target_enact, idx))

    def scan_ext_in_text(site: tuple, raw_t: str):
        constitution = PRC_CONSTITUTION_ZH if lang_tag == "cn" else PRC_CONSTITUTION_PT
        if constitution.search(raw_t):
            add_ext(site, PRC_CONSTITUTION, index_len)
        if lang_tag == "cn":
            if self_enact != BASIC_LAW_ENACT and RE_BASIC_LAW_ZH.search(raw_t):
                add_ext(site, BASIC_LAW_ENACT, 0)
            for m in RE_EXT_ZH.finditer(raw_t):
                kcode = KIND_MAP_ZH[m.group("kind")]
                te, tidx = canonicalize_ext_ref(
                    kcode, m.group("num"), m.group("suf"), m.group("year"), bool(m.group("m")), alias_map, index_len
                )
                add_ext(site, te, tidx)
        else:
            if self_enact != BASIC_LAW_ENACT and RE_BASIC_LAW_PT.search(raw_t):
                add_ext(site, BASIC_LAW_ENACT, 0)
            for m in RE_EXT_PT.finditer(raw_t):
                kraw = " ".join(m.group("kind").lower().split())
                kcode = "LEI" if kraw == "lei" else "REGA" if kraw.startswith("regulamento") else "DL"
                te, tidx = canonicalize_ext_ref(
                    kcode, m.group("num"), m.group("suf"), m.group("year"), bool(m.group("m")), alias_map, index_len
                )
                add_ext(site, te, tidx)

    quoted_site = (999, 0, 0, 0, 0)
    for q_text in quoted_blocks:
        scan_ext_in_text(quoted_site, norm_text(q_text))

    for ns_val, art_n, suf_n, has_sub_items, par_records in parsed_articles_raw:
        has_numbered_pars = any(pn > 0 for pn, _ in par_records)
        for p_num, raw_t in par_records:
            site = (ns_val, art_n, suf_n, p_num, 0)
            scan_ext_in_text(site, raw_t)

            unquoted = (RE_QUOTED_ZH if lang_tag == "cn" else RE_QUOTED_PT).sub(" ", raw_t)

            if lang_tag == "cn":
                unquoted = CN_POST_ART_SUFFIX.sub(r"第\1-\2條", unquoted)
            else:
                unquoted = PT_NATURAL_PAR.sub(lambda m: f"n.o {PT_ORDINALS[m[1].lower()]}", unquoted)

            if p_num > 0 or (not has_numbered_pars and not has_sub_items):
                eff_p = p_num if p_num > 0 else 1
                if lang_tag == "cn":
                    if RE_REL_PLURAL_ZH.search(unquoted) and (site, eff_p, True) not in seen_rel:
                        seen_rel.add((site, eff_p, True))
                        relative_refs.append((site, eff_p, True))
                    if RE_REL_SING_ZH.search(unquoted) and (site, eff_p, False) not in seen_rel:
                        seen_rel.add((site, eff_p, False))
                        relative_refs.append((site, eff_p, False))
                else:
                    if RE_REL_PLURAL_PT.search(unquoted) and (site, eff_p, True) not in seen_rel:
                        seen_rel.add((site, eff_p, True))
                        relative_refs.append((site, eff_p, True))
                    if RE_REL_SING_PT.search(unquoted) and (site, eff_p, False) not in seen_rel:
                        seen_rel.add((site, eff_p, False))
                        relative_refs.append((site, eff_p, False))

            if lang_tag == "cn":
                for m in RE_SELF_ZH.finditer(unquoted):
                    ta = parse_cn_int(m.group(1))
                    ts = encode_alpha_suf(m.group(2) or "")
                    tp = parse_cn_int(m.group(3)) if m.group(3) else 0
                    add_int(site, (ns_val, ta, ts, tp, 0))
            else:
                for m in RE_SELF_PT.finditer(unquoted):
                    ta = int(m.group(2))
                    ts = encode_alpha_suf(m.group(3) or "")
                    tp = int(m.group(1)) if m.group(1) else 0
                    add_int(site, (ns_val, ta, ts, tp, 0))

            clauses = re.split(r"[。；;]", unquoted) if lang_tag == "cn" else re.split(r"[;.]\s+", unquoted)
            for cl in clauses:
                if not cl.strip():
                    continue
                if lang_tag == "cn":
                    if RE_GUARD_ZH.search(cl) or re.search(rf"第{CN_DIGITS}條\s*[至及、]", cl):
                        continue
                    for m in RE_INT_QUAL_ZH.finditer(cl):
                        add_int(
                            site,
                            (ns_val, parse_cn_int(m.group(1)), encode_alpha_suf(m.group(2) or ""), parse_cn_int(m.group(3)), 0),
                        )
                    for m in RE_INT_ART_ZH.finditer(cl):
                        add_int(
                            site,
                            (ns_val, parse_cn_int(m.group(1)), encode_alpha_suf(m.group(2) or ""), 0, 0),
                        )
                else:
                    if RE_GUARD_PT.search(cl) or re.search(r"\bartigos\b", cl, re.IGNORECASE):
                        continue
                    qual_spans = []
                    for m in RE_INT_QUAL_PT.finditer(cl):
                        qual_spans.append(m.span())
                        add_int(
                            site,
                            (ns_val, int(m.group(2)), encode_alpha_suf(m.group(3) or ""), int(m.group(1)), 0),
                        )
                    for m in RE_INT_ART_PT.finditer(cl):
                        sp = m.span()
                        if any(sp[0] >= qs[0] and sp[1] <= qs[1] for qs in qual_spans):
                            continue
                        add_int(site, (ns_val, int(m.group(1)), encode_alpha_suf(m.group(2) or ""), 0, 0))

    int_faults = [(s, t) for (s, t, _) in internal_refs if t not in node_set]
    ext_faults = [(s, t) for (s, t, idx) in external_refs if idx >= index_len]

    seen_a, dup_set = set(), set()
    for a in articles:
        ac = a["coord"]
        if ac in seen_a:
            dup_set.add(ac)
        else:
            seen_a.add(ac)
    # Canonical ascending order by CoordCode matching `MoLaw.duplicateArticles`
    dup_a = sorted(dup_set, key=coord_to_int)

    rel_faults = []
    for site, par, is_pl in relative_refs:
        if par <= 1:
            rel_faults.append((site, 2 if is_pl else 1))
        elif is_pl and par == 2:
            rel_faults.append((site, 3))

    return {
        "boId": bo_id_int,
        "boIdStr": bo_id_label,
        "enact": self_enact,
        "code": enact_to_str(self_enact),
        "lang": lean_lang,
        "lang_tag": lang_tag,
        "articles": articles,
        "internalRefs": internal_refs,
        "externalRefs": external_refs,
        "relativeRefs": relative_refs,
        "intFaults": int_faults,
        "extFaults": ext_faults,
        "dupArticles": dup_a,
        "relFaults": rel_faults,
    }


def parse_raw_instrument(
    raw_bytes: bytes,
    bo_id_int: int,
    bo_id_label: str,
    self_enact: tuple,
    lang_tag: str,
    alias_map: dict,
    index_len: int,
    allow_restart: bool = True,
):
    entries, quoted_blocks = extract_host_articles(
        raw_bytes, lang_tag, allow_restart=allow_restart, basic_law=(self_enact == BASIC_LAW_ENACT)
    )
    return parse_entries_instrument(
        entries, quoted_blocks, bo_id_int, bo_id_label, self_enact, lang_tag, alias_map, index_len
    )


def chunked_list_expr(rendered_items, chunk_size=128) -> str:
    if not rendered_items:
        return "[]"
    chunks = [
        "[" + ", ".join(rendered_items[i : i + chunk_size]) + "]"
        for i in range(0, len(rendered_items), chunk_size)
    ]
    expr = chunks[-1]
    for c in reversed(chunks[:-1]):
        expr = f"({c} ++ {expr})"
    return expr


def format_instr_lean(ident: str, d: dict) -> str:
    arts_expr = chunked_list_expr([
        f"Article.mk {lean_coord(a['coord'])} {a['paragraphs']} "
        f"{chunked_list_expr([lean_coord(sc) for sc in a['subCoords']])}"
        for a in d["articles"]
    ])
    irefs_expr = chunked_list_expr([f"({lean_coord(s)}, {lean_coord(t)}, {i})" for s, t, i in d["internalRefs"]])
    erefs_expr = chunked_list_expr([f"({lean_coord(s)}, {lean_enact(t)}, {i})" for s, t, i in d["externalRefs"]])
    rrefs_expr = chunked_list_expr([
        f"({lean_coord(s)}, {p}, {'true' if pl else 'false'})" for s, p, pl in d["relativeRefs"]
    ])

    int_f_expr = chunked_list_expr([f"({lean_coord(s)}, {lean_coord(t)})" for s, t in d["intFaults"]])
    ext_f_expr = chunked_list_expr([f"({lean_coord(s)}, {lean_enact(t)})" for s, t in d["extFaults"]])
    dup_f_expr = chunked_list_expr([lean_coord(c) for c in d["dupArticles"]])
    rel_f_expr = chunked_list_expr([f"({lean_coord(s)}, {k})" for s, k in d["relFaults"]])

    lines = [
        f"-- {d['code']} ({d['lang_tag']}, ID #{d['boIdStr']})",
        f"def {ident} : Instr := Instr.mk {d['boId']} {lean_enact(d['enact'])} {d['lang']}",
        f"  {arts_expr}",
        f"  {irefs_expr}",
        f"  {erefs_expr}",
        f"  {rrefs_expr}",
        f"theorem {ident}_internal : internalFaults {ident} = {int_f_expr} := by decide",
        f"theorem {ident}_external : externalFaults MoLaw.Index.macauEnactments {ident} = {ext_f_expr} := by decide",
        f"theorem {ident}_duplicates : duplicateArticles {ident} = {dup_f_expr} := by decide",
        f"theorem {ident}_relative : relativeFaults {ident} = {rel_f_expr} := by decide",
    ]
    return "\n".join(lines)


def symmetric_diff_coords(zk, pk):
    if zk == pk:
        return [], []
    zset, pset = set(zk), set(pk)
    only_z = sorted(zset - pset, key=coord_to_int)
    only_p = sorted(pset - zset, key=coord_to_int)
    return only_z, only_p


def symmetric_diff_edges(zedges, pedges):
    if zedges == pedges:
        return [], []
    zset, pset = set(zedges), set(pedges)
    edge_key = lambda e: (coord_to_int(e[0]), coord_to_int(e[1]))
    only_z = sorted(zset - pset, key=edge_key)
    only_p = sorted(pset - zset, key=edge_key)
    return only_z, only_p


def format_pair_block(tag: str, dz: dict, dp: dict):
    idz = f"instr_{tag}_zh"
    idp = f"instr_{tag}_pt"
    zk = [a["coord"] for a in dz["articles"]]
    pk = [a["coord"] for a in dp["articles"]]
    only_z_art, only_p_art = symmetric_diff_coords(zk, pk)

    zedges = [(s, t) for s, t, _ in dz["internalRefs"]]
    pedges = [(s, t) for s, t, _ in dp["internalRefs"]]
    only_z_ref, only_p_ref = symmetric_diff_edges(zedges, pedges)

    za_expr = chunked_list_expr([lean_coord(c) for c in only_z_art])
    pa_expr = chunked_list_expr([lean_coord(c) for c in only_p_art])
    zr_expr = chunked_list_expr([f"({lean_coord(s)}, {lean_coord(t)})" for s, t in only_z_ref])
    pr_expr = chunked_list_expr([f"({lean_coord(s)}, {lean_coord(t)})" for s, t in only_p_ref])

    lines = [
        format_instr_lean(idz, dz),
        "",
        format_instr_lean(idp, dp),
        f"theorem pair_{tag}_article_diff : bilingualArticleDiff {idz} {idp} = ({za_expr}, {pa_expr}) := by decide",
        f"theorem pair_{tag}_internal_ref_diff : bilingualInternalRefDiff {idz} {idp} = ({zr_expr}, {pr_expr}) := by decide",
        "",
    ]
    return "\n".join(lines), only_z_art, only_p_art, only_z_ref, only_p_ref


def pair_weight(dz: dict, dp: dict) -> int:
    n_art = len(dz["articles"]) + len(dp["articles"])
    n_sub = sum(len(a["subCoords"]) for a in dz["articles"]) + sum(len(a["subCoords"]) for a in dp["articles"])
    n_ref = len(dz["internalRefs"]) + len(dp["internalRefs"]) + len(dz["externalRefs"]) + len(dp["externalRefs"])
    n_flt = len(dz["intFaults"]) + len(dp["intFaults"])
    return n_art * 8 + n_sub * 2 + n_ref * 4 + n_flt * max(20, n_art // 4)


def write_if_changed(path: Path, content: str):
    if not path.exists() or path.read_text(encoding="utf-8") != content:
        path.write_text(content, encoding="utf-8")


def load_print_headings():
    records = {}
    with (PROJECT_ROOT / "data" / "print-headings.tsv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            records.setdefault((row["bo_id"], row["lang"]), []).append(row)
    return records


def recover_print_headings(input_root, rows, enactment, alias_map, index_len):
    """Read reviewed print coordinates only when the supplied PDF matches the edition."""
    first = rows[0]
    pdf = input_root / first["source_path"]
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != first["sha256"]:
        raise ValueError(f"Print source digest mismatch for {first['enactment']}")
    entries = []
    for row in rows:
        if row["enactment"] != enact_to_str(enactment) or row["sha256"] != first["sha256"]:
            raise ValueError(f"Inconsistent print source for {row['enactment']}")
        entries.extend([0, label, []] for label in row["article_headings"].split(","))
    bo = first["bo_id"]
    doc = parse_entries_instrument(entries, [], int(bo), bo, enactment, first["lang"], alias_map, index_len)
    doc["edition_scope"] = "historical_print_headings_only"
    return doc


def load_raw_inputs(input_root: Path, preset: str):
    index_list, alias_map = build_enactment_index(input_root)
    index_len = len(index_list)
    bl_zh_raw = gzip.decompress((input_root / "study" / "sources" / "basic-law-zh-hant.html.gz").read_bytes())
    bl_pt_raw = gzip.decompress((input_root / "study" / "sources" / "basic-law-pt.html.gz").read_bytes())
    bl_zh = parse_raw_instrument(
        bl_zh_raw, 19930331, "BL-1993", BASIC_LAW_ENACT, "cn", alias_map, index_len, allow_restart=False
    )
    bl_pt = parse_raw_instrument(
        bl_pt_raw, 19930331, "BL-1993", BASIC_LAW_ENACT, "pt", alias_map, index_len, allow_restart=False
    )
    # 2. Load Official Gazette HTML enactments (`access/manifest.tsv`)
    with (input_root / "access" / "manifest.tsv").open(encoding="utf-8", newline="") as f:
        man_rows = list(csv.DictReader(f, delimiter="\t"))

    by_bo = {}
    by_tc_num = {}
    for r in man_rows:
        by_bo[(r["bo_id"], r["language"])] = r
        by_tc_num[(r["type_code"], r["instrument_number"], r["language"])] = r

    valid_statuses = {"article_text", "single_article_text", "prose_text", "archived_assembly_html"}
    selected_bo_ids = []
    seen_bo = set()

    if preset == "pilot":
        for r in man_rows:
            if r["language"] == "cn" and r["regime"] == "SAR" and r["type_code"] == "LEI":
                bo = r["bo_id"]
                pt = by_bo.get((bo, "pt"))
                if pt and r["status"] in valid_statuses and pt["status"] in valid_statuses:
                    if r["raw_path"] and pt["raw_path"] and bo not in seen_bo:
                        seen_bo.add(bo)
                        selected_bo_ids.append(bo)
        for tc, num in LANDMARK_EXTRA:
            rz = by_tc_num.get((tc, num, "cn"))
            rp = by_tc_num.get((tc, num, "pt"))
            if rz and rp and rz["status"] in valid_statuses and rp["status"] in valid_statuses:
                bo = rz["bo_id"]
                if bo not in seen_bo:
                    seen_bo.add(bo)
                    selected_bo_ids.append(bo)
    else:
        for r in man_rows:
            if r["language"] == "cn":
                bo = r["bo_id"]
                pt = by_bo.get((bo, "pt"))
                if pt and r["status"] in valid_statuses and pt["status"] in valid_statuses:
                    if r["raw_path"] and pt["raw_path"] and bo not in seen_bo:
                        seen_bo.add(bo)
                        selected_bo_ids.append(bo)

    bilingual_pairs = []  # list of (tag, category, dz, dp)
    for bo in selected_bo_ids:
        rz = by_bo[(bo, "cn")]
        rp = by_bo[(bo, "pt")]
        et = parse_enact_tuple(rz["type_code"].strip().upper(), rz["instrument_number"])
        dz = parse_raw_instrument(
            gzip.decompress((input_root / rz["raw_path"]).read_bytes()),
            int(bo),
            bo,
            et,
            "cn",
            alias_map,
            index_len,
            allow_restart=True,
        )
        dp = parse_raw_instrument(
            gzip.decompress((input_root / rp["raw_path"]).read_bytes()),
            int(bo),
            bo,
            et,
            "pt",
            alias_map,
            index_len,
            allow_restart=True,
        )
        bilingual_pairs.append((bo, rz["type_code"].strip().upper(), dz, dp))

    # 3. Load all 16 Separately Published Major Macau Codes (`scope-3481/codes/sources.tsv`)
    if preset == "full":
        with (input_root / "scope-3481" / "codes" / "sources.tsv").open(encoding="utf-8", newline="") as f:
            code_rows = [r for r in csv.DictReader(f, delimiter="\t") if r["role"] == "body"]
        code_by_bo = {}
        for r in code_rows:
            code_by_bo[(r["bo_id"], r["language"])] = r
        for bo in sorted({r["bo_id"] for r in code_rows}, key=int):
            rz = code_by_bo[(bo, "cn")]
            rp = code_by_bo[(bo, "pt")]
            _, num, suf, yr, hm = parse_enact_tuple("DL", rz["instrument"])
            code_enact = ("CODE", num, suf, yr, hm)
            # Codes are single continuous article sequences (`1..2162`), do not split on chapter headings!
            dz = parse_raw_instrument(
                gzip.decompress((input_root / "scope-3481" / "codes" / rz["path"]).read_bytes()),
                int(bo),
                f"CODE-{bo}",
                code_enact,
                "cn",
                alias_map,
                index_len,
                allow_restart=False,
            )
            dp = parse_raw_instrument(
                gzip.decompress((input_root / "scope-3481" / "codes" / rp["path"]).read_bytes()),
                int(bo),
                f"CODE-{bo}",
                code_enact,
                "pt",
                alias_map,
                index_len,
                allow_restart=False,
            )
            bilingual_pairs.append((f"code_{bo}", "CODE", dz, dp))

    print_sources = load_print_headings()
    ocr_bilingual_pairs = []
    unilateral_pt_items = []
    if preset == "full":
        ocr_by_bo = {}
        with (input_root / "access" / "ocr-article-pairs.tsv").open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                ocr_by_bo.setdefault(r["bo_id"], []).append(r)

        covered_bo = set(selected_bo_ids)
        for bo, rows_ocr in sorted(ocr_by_bo.items(), key=lambda kv: int(kv[0])):
            if bo in covered_bo:
                continue
            covered_bo.add(bo)
            r0 = rows_ocr[0]
            et = parse_enact_tuple(r0["type_code"].strip().upper(), r0["instrument_number"])
            zh_entries = [[0, r["article"].strip(), [p.strip() for p in r["zh_text"].splitlines() if p.strip()]] for r in rows_ocr]
            pt_entries = [[0, r["article"].strip(), [p.strip() for p in r["pt_text"].splitlines() if p.strip()]] for r in rows_ocr]
            dz = parse_entries_instrument(zh_entries, [], int(bo), bo, et, "cn", alias_map, index_len)
            dp = parse_entries_instrument(pt_entries, [], int(bo), bo, et, "pt", alias_map, index_len)
            dz["edition_scope"] = dp["edition_scope"] = "historical_ocr_excerpt"
            ocr_bilingual_pairs.append((bo, r0["type_code"].strip().upper(), dz, dp))

        with (input_root / "study" / "core-laws.tsv").open(encoding="utf-8", newline="") as f:
            core_rows = list(csv.DictReader(f, delimiter="\t"))
        for cr in core_rows:
            bo = cr["bo_id"]
            if bo in covered_bo:
                continue
            rp = by_bo.get((bo, "pt"))
            if rp and rp["status"] in valid_statuses and rp["raw_path"]:
                covered_bo.add(bo)
                tc_u = cr["type_code"].strip().upper()
                et = parse_enact_tuple(tc_u, cr["instrument_number"])
                dp = parse_raw_instrument(
                    gzip.decompress((input_root / rp["raw_path"]).read_bytes()),
                    int(bo),
                    bo,
                    et,
                    "pt",
                    alias_map,
                    index_len,
                    allow_restart=True,
                )
                if not dp["articles"] and (bo, "pt") in print_sources:
                    dp = recover_print_headings(input_root, print_sources[(bo, "pt")], et, alias_map, index_len)
                unilateral_pt_items.append((bo, tc_u, dp))

    return index_list, bl_zh, bl_pt, bilingual_pairs, ocr_bilingual_pairs, unilateral_pt_items


def main():
    ap = argparse.ArgumentParser(description="Rebuild the Macau structural audit and Lean declarations.")
    source = ap.add_mutually_exclusive_group()
    source.add_argument("--input-root", type=Path, help="Census directory containing the frozen original sources")
    source.add_argument("--snapshot", type=Path, help="Portable structural input (default: data/structure.jsonl.gz)")
    ap.add_argument("--output-root", type=Path, default=PROJECT_ROOT)
    ap.add_argument("--write-snapshot", type=Path, help="Export full raw-source observations for reproduction")
    ap.add_argument("--preset", choices=["full", "pilot"], default="full")
    ap.add_argument("--shards", type=int, default=64)
    ap.add_argument("--hist-shards", type=int, default=12)
    args = ap.parse_args()
    if min(args.shards, args.hist_shards) < 1:
        ap.error("Shard counts must be positive")
    if args.write_snapshot and (not args.input_root or args.preset != "full"):
        ap.error("--write-snapshot requires --input-root and --preset full")
    if args.input_root:
        inputs = load_raw_inputs(args.input_root, args.preset)
    else:
        if args.preset != "full":
            ap.error("--preset pilot requires --input-root")
        inputs = load_inputs(args.snapshot or PROJECT_ROOT / "data" / "structure.jsonl.gz")
    if args.write_snapshot:
        save_inputs(args.write_snapshot, *inputs)
    index_list, bl_zh, bl_pt, bilingual_pairs, ocr_bilingual_pairs, unilateral_pt_items = inputs
    index_len = len(index_list)
    selected_bo_ids = [tag for tag, category, _, _ in bilingual_pairs if category != "CODE"]
    code_count = len(bilingual_pairs) - len(selected_bo_ids)
    output_root = args.output_root
    (output_root / "MoLaw").mkdir(parents=True, exist_ok=True)
    idx_chunks = []
    for c_i in range(0, len(index_list), 128):
        c_items = ", ".join(lean_enact(x) for x in index_list[c_i : c_i + 128])
        idx_chunks.append((f"bucket_{c_i // 128:02d}", f"[{c_items}]"))
    chunk_defs = "\n".join(f"def {cname} : List Nat := {cexpr}" for cname, cexpr in idx_chunks)
    bucket_names = ", ".join(cname for cname, _ in idx_chunks)
    write_if_changed(output_root / "MoLaw" / "Index.lean",
        "import MoLaw.Basic\n\n"
        "/-!\n"
        f"# MoLaw.Index: Canonical {index_len}-Enactment Macau Statutory Index (28 × 128 Buckets)\n\n"
        "Covers《澳門特別行政區基本法》(`BL:1/1993`) + all 3,481 local enactments (`core-laws.tsv`).\n"
        "Generated by `tools/generate.py`. Do not edit by hand.\n"
        "-/\n\n"
        "namespace MoLaw.Index\n"
        "open MoLaw\n\n"
        f"{chunk_defs}\n\n"
        f"def macauEnactments : List (List Nat) := [{bucket_names}]\n\n"
        f"theorem macauEnactments_buckets : macauEnactments.length = {len(idx_chunks)} := by decide\n\n"
        "end MoLaw.Index\n",
    )

    bl_block, bl_za, bl_pa, bl_zr, bl_pr = format_pair_block("basicLaw", bl_zh, bl_pt)
    write_if_changed(output_root / "MoLaw" / "BasicLaw.lean",
        "import MoLaw.Basic\n"
        "import MoLaw.Index\n\n"
        "/-!\n"
        "# MoLaw.BasicLaw:《中華人民共和國澳門特別行政區基本法》/ Lei Básica da RAEM\n\n"
        "Extracted structure and checks for 145 article entries in each language.\n"
        "-/\n\n"
        "set_option maxRecDepth 8192\n"
        "set_option maxHeartbeats 0\n\n"
        "namespace MoLaw.BasicLaw\n"
        "open MoLaw\n\n"
        f"{bl_block}"
        "theorem basicLaw_zh_articles_145 : instr_basicLaw_zh.articles.length = 145 := by decide\n"
        "theorem basicLaw_pt_articles_145 : instr_basicLaw_pt.articles.length = 145 := by decide\n\n"
        "end MoLaw.BasicLaw\n",
    )

    write_if_changed(output_root / "MoLaw.lean",
        "import MoLaw.Basic\n"
        "import MoLaw.Index\n"
        "import MoLaw.BasicLaw\n"
        "import MoLaw.Lifecycle\n"
        "import MoLaw.Bilingual\n",
    )

    gen_dir = output_root / "Gen"
    gen_dir.mkdir(parents=True, exist_ok=True)

    num_shards = min(args.shards, max(1, len(bilingual_pairs)))
    weighted = sorted(bilingual_pairs, key=lambda item: pair_weight(item[2], item[3]), reverse=True)
    shard_bins = [[] for _ in range(num_shards)]
    heap = [(0, s_i) for s_i in range(num_shards)]
    heapq.heapify(heap)
    for item in weighted:
        w, s_i = heapq.heappop(heap)
        shard_bins[s_i].append(item)
        heapq.heappush(heap, (w + pair_weight(item[2], item[3]), s_i))

    shard_names = []
    theorems_emitted = 13  # 1 in Index.lean + 12 in BasicLaw.lean

    all_int_faults = []
    all_ext_faults = []
    all_dup_faults = []
    all_rel_faults = []
    all_bilingual_art_diffs = []
    all_bilingual_int_ref_diffs = []

    rel_names = {1: "danglingPrev", 2: "danglingPluralPrev", 3: "pluralPrevAtP2"}

    def record_audit(tag, dz, dp, only_z_art, only_p_art, only_z_ref, only_p_ref):
        for d in (dz, dp):
            for s, t in d["intFaults"]:
                all_int_faults.append((d["code"], d["boIdStr"], d["lang_tag"], coord_to_str(s), coord_to_str(t)))
            for s, t in d["extFaults"]:
                all_ext_faults.append((d["code"], d["boIdStr"], d["lang_tag"], coord_to_str(s), enact_to_str(t)))
            for ac in d["dupArticles"]:
                all_dup_faults.append((d["code"], d["boIdStr"], d["lang_tag"], coord_to_str(ac)))
            for s, kind in d["relFaults"]:
                all_rel_faults.append((d["code"], d["boIdStr"], d["lang_tag"], coord_to_str(s), rel_names[kind]))
        if only_z_art or only_p_art:
            all_bilingual_art_diffs.append((
                dz["code"],
                dz["boIdStr"],
                "|".join(coord_to_str(c) for c in only_z_art),
                "|".join(coord_to_str(c) for c in only_p_art),
            ))
        if only_z_ref or only_p_ref:
            changed_sites = {s for s, _ in only_z_ref} | {s for s, _ in only_p_ref}

            def complete_at_changed_sites(doc):
                edges = sorted({(s, t) for s, t, _ in doc["internalRefs"] if s in changed_sites})
                return "|".join(f"{coord_to_str(s)}->{coord_to_str(t)}" for s, t in edges)

            all_bilingual_int_ref_diffs.append((
                dz["code"],
                dz["boIdStr"],
                "|".join(f"{coord_to_str(s)}->{coord_to_str(t)}" for s, t in only_z_ref),
                "|".join(f"{coord_to_str(s)}->{coord_to_str(t)}" for s, t in only_p_ref),
                complete_at_changed_sites(dz), complete_at_changed_sites(dp),
            ))

    # Record Basic Law audit first
    record_audit("basicLaw", bl_zh, bl_pt, bl_za, bl_pa, bl_zr, bl_pr)

    for s_idx, chunk in enumerate(shard_bins):
        if not chunk:
            continue
        sname = f"Shard{s_idx + 1:02d}"
        shard_names.append(sname)
        blocks_out = [
            f"-- Generated shard {sname} by tools/generate.py. Do not edit by hand.",
            "import MoLaw.Basic",
            "import MoLaw.Index",
            "",
            "set_option maxRecDepth 32768",
            "set_option maxHeartbeats 0",
            "",
            f"namespace MoLaw.Gen.{sname}",
            "open MoLaw",
            "",
        ]
        for tag, _, dz, dp in chunk:
            blk, za, pa, zr, pr = format_pair_block(tag, dz, dp)
            blocks_out.append(blk)
            theorems_emitted += 10
            record_audit(tag, dz, dp, za, pa, zr, pr)

        blocks_out.append(f"end MoLaw.Gen.{sname}\n")
        out_path = gen_dir / f"{sname}.lean"
        new_content = "\n".join(blocks_out)
        if not out_path.exists() or out_path.read_text(encoding="utf-8") != new_content:
            out_path.write_text(new_content, encoding="utf-8")

    # Emit historical shards `Shard65..Shard76` for OCR-recovered bilingual + unilateral Portuguese enactments
    if ocr_bilingual_pairs or unilateral_pt_items:
        hist_bins = [[] for _ in range(args.hist_shards)]
        hist_heap = [(0, h_i) for h_i in range(args.hist_shards)]
        heapq.heapify(hist_heap)
        for bo, cat, dz, dp in ocr_bilingual_pairs:
            w, h_i = heapq.heappop(hist_heap)
            hist_bins[h_i].append(("pair", bo, cat, dz, dp))
            heapq.heappush(hist_heap, (w + pair_weight(dz, dp), h_i))
        for bo, cat, dp in sorted(unilateral_pt_items, key=lambda x: len(x[2]["articles"]), reverse=True):
            w, h_i = heapq.heappop(hist_heap)
            hist_bins[h_i].append(("single_pt", bo, cat, None, dp))
            heapq.heappush(hist_heap, (w + len(dp["articles"]) * 8 + len(dp["internalRefs"]) * 4, h_i))

        base_shard_no = len(shard_names)
        for h_idx, hchunk in enumerate(hist_bins):
            if not hchunk:
                continue
            sname = f"Shard{base_shard_no + h_idx + 1:02d}"
            shard_names.append(sname)
            blocks_out = [
                f"-- Generated historical shard {sname} by tools/generate.py. Do not edit by hand.",
                "import MoLaw.Basic",
                "import MoLaw.Index",
                "",
                "set_option maxRecDepth 32768",
                "set_option maxHeartbeats 0",
                "",
                f"namespace MoLaw.Gen.{sname}",
                "open MoLaw",
                "",
            ]
            for kind_tag, bo, _, dz, dp in hchunk:
                if kind_tag == "pair":
                    blk, za, pa, zr, pr = format_pair_block(bo, dz, dp)
                    blocks_out.append(blk)
                    theorems_emitted += 10
                    record_audit(bo, dz, dp, za, pa, zr, pr)
                else:
                    idp = f"instr_{bo}_pt"
                    blocks_out.append(format_instr_lean(idp, dp))
                    blocks_out.append("")
                    theorems_emitted += 4
                    for s, t in dp["intFaults"]:
                        all_int_faults.append((dp["code"], dp["boIdStr"], dp["lang_tag"], coord_to_str(s), coord_to_str(t)))
                    for s, t in dp["extFaults"]:
                        all_ext_faults.append((dp["code"], dp["boIdStr"], dp["lang_tag"], coord_to_str(s), enact_to_str(t)))
                    for ac in dp["dupArticles"]:
                        all_dup_faults.append((dp["code"], dp["boIdStr"], dp["lang_tag"], coord_to_str(ac)))
                    for s, kind in dp["relFaults"]:
                        all_rel_faults.append((dp["code"], dp["boIdStr"], dp["lang_tag"], coord_to_str(s), rel_names[kind]))
            blocks_out.append(f"end MoLaw.Gen.{sname}\n")
            out_path = gen_dir / f"{sname}.lean"
            new_content = "\n".join(blocks_out)
            if not out_path.exists() or out_path.read_text(encoding="utf-8") != new_content:
                out_path.write_text(new_content, encoding="utf-8")

    # Remove any stale shard files not in `shard_names`
    expected_files = {f"{s}.lean" for s in shard_names}
    for existing in gen_dir.glob("*.lean"):
        if existing.name not in expected_files:
            existing.unlink()

    (output_root / "Gen.lean").write_text(
        "\n".join(f"import Gen.{s}" for s in shard_names) + "\n",
        encoding="utf-8",
    )

    # 5. Emit complete results/ dashboard
    res_dir = output_root / "results"
    res_dir.mkdir(parents=True, exist_ok=True)

    all_pairs_full = [("basicLaw", "BL", bl_zh, bl_pt)] + bilingual_pairs + ocr_bilingual_pairs
    all_docs = []
    for _, cat, dz, dp in all_pairs_full:
        all_docs.append((cat, dz))
        all_docs.append((cat, dp))
    for _, cat, dp in unilateral_pt_items:
        all_docs.append((cat, dp))

    total_arts = sum(len(d["articles"]) for _, d in all_docs)
    total_subs = sum(sum(len(a["subCoords"]) for a in d["articles"]) for _, d in all_docs)
    alias_count = sum(len(a["itemLookupAliases"]) for _, doc in all_docs for a in doc["articles"])
    coverage_rows = []
    local_nonempty = {}
    language_counts = {lang: {"encoded": 0, "with_articles": 0, "empty": 0, "absent": 0,
                              "articles": 0, "subdivision_coordinates": 0,
                              "canonical_subdivision_coordinates": 0, "item_lookup_aliases": 0}
                       for lang in ("cn", "pt")}
    for category, doc in all_docs:
        lang = doc["lang_tag"]
        articles = doc["articles"]
        n_sub = sum(len(a["subCoords"]) for a in articles)
        n_alias = sum(len(a["itemLookupAliases"]) for a in articles)
        n_canonical = n_sub - n_alias
        coverage_rows.append((doc["boIdStr"], doc["code"], lang, len(articles), n_sub, n_canonical,
                              n_alias, doc.get("edition_scope", "source_text")))
        counts_by_lang = language_counts[lang]
        counts_by_lang["encoded"] += 1
        counts_by_lang["with_articles" if articles else "empty"] += 1
        counts_by_lang["articles"] += len(articles)
        counts_by_lang["subdivision_coordinates"] += n_sub
        counts_by_lang["canonical_subdivision_coordinates"] += n_canonical
        counts_by_lang["item_lookup_aliases"] += n_alias
        if category not in {"BL", "CODE"}:
            langs = local_nonempty.setdefault(doc["boIdStr"], set())
            if articles:
                langs.add(lang)
    for bo, _, doc in unilateral_pt_items:
        coverage_rows.append((bo, doc["code"], "cn", 0, 0, 0, 0, "language_not_encoded"))
        language_counts["cn"]["absent"] += 1
    coverage_rows.sort(key=lambda row: (row[1], row[0], row[2]))
    total_int_refs = sum(len(d["internalRefs"]) for _, d in all_docs)
    total_ext_refs = sum(len(d["externalRefs"]) for _, d in all_docs)
    total_rel_refs = sum(len(d["relativeRefs"]) for _, d in all_docs)

    by_cat = {}
    for _, cat, dz, dp in all_pairs_full:
        entry = by_cat.setdefault(
            cat, {"bilingual_pairs": 0, "unilateral_pt": 0, "language_texts": 0, "articles": 0, "subdivisions": 0}
        )
        entry["bilingual_pairs"] += 1
        entry["language_texts"] += 2
        entry["articles"] += len(dz["articles"]) + len(dp["articles"])
        entry["subdivisions"] += sum(len(a["subCoords"]) for a in dz["articles"]) + sum(
            len(a["subCoords"]) for a in dp["articles"]
        )
    for _, cat, dp in unilateral_pt_items:
        entry = by_cat.setdefault(
            cat, {"bilingual_pairs": 0, "unilateral_pt": 0, "language_texts": 0, "articles": 0, "subdivisions": 0}
        )
        entry["unilateral_pt"] += 1
        entry["language_texts"] += 1
        entry["articles"] += len(dp["articles"])
        entry["subdivisions"] += sum(len(a["subCoords"]) for a in dp["articles"])

    local_enactments_covered = len(selected_bo_ids) + len(ocr_bilingual_pairs) + len(unilateral_pt_items)

    counts = {
        "preset": args.preset,
        "macau_index_enactments": index_len,
        "census_local_enactments_total": 3481,
        "census_local_enactments_represented": local_enactments_covered,
        "census_coverage_rate": f"{local_enactments_covered}/3481 (100.00%)" if local_enactments_covered == 3481 else f"{local_enactments_covered}/3481",
        "distinct_legal_instruments_represented": 1 + local_enactments_covered + code_count,
        "paired_language_records": len(all_pairs_full),
        "ocr_recovered_bilingual_pairs": len(ocr_bilingual_pairs),
        "historical_unilateral_pt_records": len(unilateral_pt_items),
        "language_records_encoded": len(all_docs),
        "breakdown_by_category": by_cat,
        "separately_published_codes_included": code_count,
        "basic_law_articles_each_language": 145,
        "shards": len(shard_names),
        "articles_encoded": total_arts,
        "subdivision_coordinates_encoded": total_subs,
        "canonical_subdivision_coordinates": total_subs - alias_count,
        "item_lookup_aliases": alias_count,
        "local_with_any_article": sum(bool(langs) for langs in local_nonempty.values()),
        "local_with_articles_in_both_languages": sum(len(langs) == 2 for langs in local_nonempty.values()),
        "by_language": language_counts,
        "cross_references_checked": {
            "total": total_int_refs + total_ext_refs + total_rel_refs,
            "internal": total_int_refs,
            "external": total_ext_refs,
            "relative": total_rel_refs,
        },
        "kernel_theorems_generated": theorems_emitted,
        "audit_findings": {
            "dangling_internal_refs": len(all_int_faults),
            "unindexed_external_refs": len(all_ext_faults),
            "duplicate_article_designations": len(all_dup_faults),
            "out_of_bounds_relative_refs": len(all_rel_faults),
            "bilingual_article_structure_divergences": len(all_bilingual_art_diffs),
            "bilingual_internal_citation_divergences": len(all_bilingual_int_ref_diffs),
        },
    }
    (res_dir / "counts.json").write_text(json.dumps(counts, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    def write_tsv(filename, header, rows_data):
        with (res_dir / filename).open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(header)
            w.writerows(rows_data)

    write_tsv("language-coverage.tsv", ["bo_id", "code", "lang", "articles", "subdivision_coordinates",
                                       "canonical_subdivision_coordinates", "item_lookup_aliases", "edition_scope"],
              coverage_rows)
    write_tsv("faults-internal.tsv", ["code", "bo_id", "lang", "site", "dangling_target"], all_int_faults)
    write_tsv("faults-external.tsv", ["code", "bo_id", "lang", "site", "unindexed_target"], all_ext_faults)
    write_tsv("faults-duplicates.tsv", ["code", "bo_id", "lang", "duplicate_article"], all_dup_faults)
    write_tsv("faults-relative.tsv", ["code", "bo_id", "lang", "site", "fault_kind"], all_rel_faults)
    write_tsv("bilingual-article-divergences.tsv", ["code", "bo_id", "only_in_zh", "only_in_pt"], all_bilingual_art_diffs)
    write_tsv("bilingual-citation-divergences.tsv", ["code", "bo_id", "only_in_zh", "only_in_pt",
                                                    "all_at_diff_sites_zh", "all_at_diff_sites_pt"],
              all_bilingual_int_ref_diffs)

    print(json.dumps(counts, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
