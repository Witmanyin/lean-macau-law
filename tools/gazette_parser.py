"""Parse headings and numeric designations in Chinese and Portuguese Gazette HTML."""
import re
import unicodedata

FORMAL_NUMBERS = str.maketrans(
    {
        "壹": "一",
        "貳": "二",
        "贰": "二",
        "弍": "二",
        "叁": "三",
        "叄": "三",
        "肆": "四",
        "伍": "五",
        "陸": "六",
        "柒": "七",
        "捌": "八",
        "玖": "九",
        "拾": "十",
        "佰": "百",
        "仟": "千",
        "廿": "二十",
        "卅": "三十",
        "卌": "四十",
    }
)
SECTION = re.compile(
    r"^(?:附件(?:[一二三四五六七八九十A-Z（）() -]{0,12})?|附表(?:[一二三四五六七八九十A-Z（）() -]{0,12})?|Anexos?(?:\s+[IVXLCDMA-Z ()0-9.-]{0,12})?|Mapa(?:\s+[IVXLCDM0-9 ()-]{0,12})?)$",
    re.IGNORECASE,
)
FOOT = re.compile(
    r"^(?:[一二三四五六七八九零〇]{4}年.{1,12}月.{1,8}日(?:核准|通過)|通過日期|立法會主席|公佈命令|命令公[佈布]|Aprovad[oa] (?:em|aos)|O Presidente da Assembleia|A Presidente da Assembleia|Publicada no Boletim)",
    re.IGNORECASE,
)


def tidy(value):
    return " ".join(unicodedata.normalize("NFKC", value).replace("\xa0", " ").split())


def chinese(value):
    value = value.replace(" ", "").strip(".,").translate(FORMAL_NUMBERS)
    if value.replace(",", "").replace(".", "").isdigit():
        parts = re.split(r"[.,]", value)
        if len(parts) > 1 and len(parts[-1]) in (1, 2):
            return float("".join(parts[:-1]) + "." + parts[-1])
        return float("".join(parts))
    ds = dict(zip("零〇一二兩三四五六七八九", [0, 0, 1, 2, 2, 3, 4, 5, 6, 7, 8, 9]))
    us = {"十": 10, "百": 100, "千": 1000, "萬": 10000, "亿": 10**8, "億": 10**8, "兆": 10**12}
    if not value:
        raise ValueError("Missing numeric value")
    if all(c in ds for c in value):
        return int("".join(str(ds[c]) for c in value))
    if "點" in value:
        whole, frac = value.split("點", 1)
        return chinese(whole) + sum(ds[x] / 10**i for i, x in enumerate(frac, 1))
    tot = sec = 0
    last = None
    for c in value:
        if c in us:
            v = us[c]
            if v >= 10000:
                sec = sec if last is None else sec + last
                tot += (sec or 1) * v
                sec = 0
            else:
                sec += (last if last is not None else 1) * v
            last = None
        else:
            last = ds[c]
    return tot + sec + (last or 0)


def heading(value, lang):
    value = re.sub(r"(?:\s*,?\s*\*+)+$", "", value)
    z = value.strip("「」«»“” *;:：。").replace(" ", "").replace("—", "-").replace("–", "-")
    if lang == "cn":
        if z in ("獨一條", "獨一條文", "唯一條文", "獨一條條文"):
            return "unique"
        m = re.fullmatch(
            r"第([零〇一二三四五六七八九十百千兩\d]+)(?:-?([A-Z]{1,2}))?條(?:-?([A-Z]{1,2}))?", z
        )
        if not m:
            return ""
        return str(chinese(m[1])).removesuffix(".0") + (m[2] or m[3] or "")
    z = re.sub(r"^Art[.]", "Artigo", z, flags=re.IGNORECASE)
    if z.casefold() == "artigoúnico":
        return "unique"
    m = re.fullmatch(r"Artigo(\d+)(?:\.?[oº°])?(?:-?([A-Z]{1,2}))?(?:\.?[oº°])?", z, re.IGNORECASE)
    return m[1] + (m[2] or "").upper() if m else ""


# Historical Gazette layouts print an abbreviated heading and the rule in one
# paragraph. For space-only Portuguese separation require a sentence start;
# "Artigo 5.º do ...", a citation, must not start a new article.
INLINE_CN = re.compile(
    r"^(獨一條(?:文)?|唯一條文|第[零〇一二三四五六七八九十百千兩0-9]+條(?:\s*-\s*[A-Z]{1,2})?)"
    r"(?:\s*[-─—–:.。、,]+\s*|\s+(?!第.{1,6}[款項]|所指|至第|的規定))(.+)$"
)
INLINE_PT = re.compile(
    r"^((?i:Artigo|Art\.)\s+(?:(?i:único)|[0-9]+(?:\.[oº°])?(?:-[A-Z]{1,2})?))"
    r"(?:\s*[.:─–—-]+\s+|\s+(?=[A-ZÀ-ÖØ-Þ0-9]))(.+)$"
)


def decode(data):
    from lxml import html

    head = data[:2500]
    m = re.search(rb'charset\s*=\s*["\']?([\w-]+)', head, re.IGNORECASE)
    if data.startswith(b"%PDF"):
        raise ValueError("pdf")
    codec = m[1].decode("ascii").casefold() if m else "utf-8"
    codec = {"big5": "big5hkscs", "windows-1252": "cp1252", "gb2312": "gb18030"}.get(codec, codec)
    return html.fromstring(data.decode(codec, "replace"))
