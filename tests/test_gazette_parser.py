"""Source-shaped fixtures for published Macau structural audit regressions."""
import sys
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import generate as g


def parse(body, lang, basic=False):
    law = g.BASIC_LAW_ENACT if basic else ("DL", 1, 0, 1987, True)
    return g.parse_raw_instrument(
        ("<html><body><div id='content'>" + body + "</div></body></html>").encode(),
        1, "1", law, lang, {}, 0, allow_restart=False,
    )


class GazetteRegression(unittest.TestCase):
    def test_amendment_suffixes_and_editorial_notes(self):
        for lang, titles in [("cn", ["第六百五十二條", "第六百五十二條 - A*", "第六百五十二條 - B*",
                                     "第六百五十二條 - C*", "第六百五十二條 - D*"]),
                             ("pt", ["Artigo 652.º", "Artigo 652.º- A*", "Artigo 652.º - B*",
                                     "Artigo 652.º-C*, **", "Artigo 652.º - D*"])]:
            d = parse("".join("<h3>"+t+"</h3><p>sample text</p>" for t in titles), lang)
            self.assertEqual([a["coord"][2] for a in d["articles"]], list(range(5)))
            self.assertEqual(d["dupArticles"], [])

    def test_article_suffix_in_internal_citations(self):
        html = ("<h3>第一條</h3><p>但不影響本法第九百三十七條-A第三款規定之適用。</p>"
                "<h3>第九百三十七條-A</h3><p>三、適用範圍。</p>")
        doc = parse(html, "cn")
        self.assertEqual([target for _, target, _ in doc["internalRefs"]], [(0, 937, 1, 3, 0)])
        self.assertEqual(doc["intFaults"], [])

    def test_natural_paragraphs_and_external_constitution(self):
        zh = parse("<h3>第十一條</h3><p>根據中華人民共和國憲法第三十一條制定。</p>"
                   "<h3>第十九條</h3><p>首段文字。</p><p>第二段內容。</p><p>第三段內容。</p>"
                   "<h3>第八十九條</h3><p>但本法第十九條第三款規定的情況除外。</p>", "cn", True)
        pt = parse("<h3>Artigo 11.º</h3><p>De acordo com o artigo 31.º da Constituição da República Popular da China.</p>"
                   "<h3>Artigo 19.º</h3><p>Primeiro.</p><p>Segundo.</p><p>Terceiro.</p>"
                   "<h3>Artigo 89.º</h3><p>Salvo o caso previsto no parágrafo terceiro do artigo 19.º desta Lei.</p>",
                   "pt", True)
        for d in [zh, pt]:
            target = (0,19,0,3,0)
            self.assertIn(target, d["articles"][1]["subCoords"])
            self.assertEqual({e[1] for e in d["internalRefs"]}, {target})
            self.assertEqual(d["intFaults"], [])
            self.assertIn(g.PRC_CONSTITUTION, {e[1] for e in d["externalRefs"]})

    def test_basic_law_main_text_ends_before_annex(self):
        for lang, title, annex, new_title in [
            ("cn", "第一百四十五條", "附件一", "澳門特別行政區行政長官的產生辦法"),
            ("pt", "Artigo 145.º", "ANEXO I * Metodologia para a Escolha", "Anexo II"),
        ]:
            with self.subTest(lang=lang):
                html = (f"<h3>{title}</h3><p>First paragraph.</p><p>Second paragraph.</p>"
                        f"<p>Third paragraph.</p><h2>{annex}</h2><h2>{new_title}</h2>"
                        "<p>1. Annex matter.</p><p>Annex continuation.</p>")
                article, = parse(html, lang, True)["articles"]
                self.assertEqual(article["paragraphs"], 3)
                self.assertEqual(article["subCoords"], [(0, 145, 0, n, 0) for n in (1, 2, 3)])

    def test_portuguese_number_does_not_alias_macau_number(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "study").mkdir()
            (root / "study" / "core-laws.tsv").write_text("type_code\tinstrument_number\nLEI\t37/81/M\n")
            index, aliases = g.build_enactment_index(root)
        records = [[0, "1", ["A Lei n.º 37/81, da nacionalidade portuguesa.", "A Lei n.º 37/81/M."]]]
        doc = g.parse_entries_instrument(records, [], 1, "1", ("DL", 49, 0, 1990, True),
                                         "pt", aliases, len(index))
        self.assertEqual([(g.enact_to_str(target), i) for _, target, i in doc["externalRefs"]],
                         [("LEI:37/1981", 2), ("LEI:37/81/M", 1)])

    def test_top_level_item_and_lookup_aliases_are_separate(self):
        html = ("<h3>Artigo 1.º</h3><p>a) Top-level item.</p><p>1. First paragraph.</p>"
                "<p>a) Item in paragraph.</p><p>b) Further item in paragraph.</p>")
        article, = parse(html, "pt")["articles"]
        self.assertEqual(article["itemLookupAliases"], [(0, 1, 0, 0, 102)])
        self.assertEqual(len(article["subCoords"]), 5)

    def test_document_with_no_heading_stays_empty(self):
        for lang, text in [("pt", "TÍTULO I"), ("cn", "第一編")]:
            self.assertEqual(parse(f"<h2>{text}</h2>", lang)["articles"], [])

    def test_full_decree_law_token(self):
        for token in ["Decreto--Lei", "Derecto-Lei", "doDecreto-Lei", "Decreto-Lei", "Decreto Lei", "Dec.-Lei"]:
            d = parse("<h3>Artigo 1.º</h3><p>Nos termos " + token + " n.º 58/90/M.</p>", "pt")
            self.assertEqual([g.enact_to_str(e[1]) for e in d["externalRefs"]], ["DL:58/90/M"], token)

    def test_historical_inline_headings(self):
        for lang, line, label in [("cn","獨一條──廢止有關權限。",0),("cn","獨一條，凡符合本法要件者。",0),
                                  ("cn","第一條、批准發行硬幣。",1),("pt","Art. 2.º ─ A moeda é emitida.",2)]:
            d = parse("<p>"+line+"</p>",lang)
            self.assertEqual([a["coord"][1] for a in d["articles"]], [label])

    def test_enumerated_prose_does_not_become_article(self):
        d = parse("<h3>第一條</h3><p>第九條所指條件適用。</p>", "cn")
        self.assertEqual(len(d["articles"]),1)


if __name__ == "__main__":
    unittest.main()
