import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("classify_taxonomy", ROOT / "tools/classify_taxonomy.py")
taxonomy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(taxonomy)


def candidate_rows(zh_only, pt_only, full_zh=None, full_pt=None):
    return [{
        "bo_id": "1", "code": "LEI:1/2001",
        "only_in_zh": zh_only, "only_in_pt": pt_only,
        "all_at_diff_sites_zh": zh_only if full_zh is None else full_zh,
        "all_at_diff_sites_pt": pt_only if full_pt is None else full_pt,
    }]


class ClassificationTests(unittest.TestCase):
    def setUp(self):
        self.cover = {("LEI:1/2001", "1"): {"cn", "pt"}}

    def test_different_source_sites_never_form_a_target_mismatch(self):
        result = taxonomy.citation_sites(candidate_rows("ns0:10->ns0:15", "ns0:12->ns0:20"), self.cover)
        self.assertEqual([r["classification"] for r in result],
                         ["edges_extracted_on_one_side_at_site"] * 2)

    def test_matching_site_and_full_article_sets(self):
        result = taxonomy.citation_sites(candidate_rows(
            "ns0:3->ns0:6:p4", "", "ns0:3->ns0:5|ns0:3->ns0:6:p4", "ns0:3->ns0:5"), self.cover)
        self.assertEqual(result[0]["classification"], "different_target_articles_at_same_site")
        # Each language has a shared exact citation to both articles. Differences alone would suggest
        # different articles even though the two full sets mention precisely those same two articles.
        common = "ns0:3->ns0:5|ns0:3->ns0:6"
        result = taxonomy.citation_sites(candidate_rows(
            "ns0:3->ns0:5:p1", "ns0:3->ns0:6:p2",
            common + "|ns0:3->ns0:5:p1", common + "|ns0:3->ns0:6:p2"), self.cover)
        self.assertEqual(result[0]["classification"], "same_target_articles_different_subcoordinates")

    def test_titles_in_different_namespaces_are_separate_sites(self):
        result = taxonomy.citation_sites(candidate_rows("ns0:10->ns0:15", "ns1:10->ns1:20"), self.cover)
        self.assertEqual(len(result), 2)
        self.assertTrue(all(r["classification"] == "edges_extracted_on_one_side_at_site" for r in result))

    def test_different_target_namespaces_require_alignment(self):
        result = taxonomy.citation_sites(candidate_rows("ns0:3->ns1:9", "ns0:3->ns2:9"), self.cover)
        self.assertEqual(result[0]["classification"], "different_target_namespaces_require_alignment")

    def test_omitted_full_inventory_is_detected(self):
        with self.assertRaises(ValueError):
            taxonomy.citation_sites(candidate_rows("ns0:3->ns0:5", "", "", ""), self.cover)

    def test_weak_and_historical_evidence_within_one_law(self):
        _, history = taxonomy.reviews(ROOT / "evidence")
        base = {"code": "LEI:9/2018", "bo_id": "40062", "site": "ns0:30:p2", "lang": "pt"}
        rows = [dict(base, dangling_target=t) for t in ("ns0:20:p2", "ns0:7:p3")]
        verdicts = taxonomy.classified_sites(rows, "internal", {("LEI:9/2018", "40062"): {"pt"}}, history)
        self.assertEqual({r["target_or_kind"]: r["classification"] for r in verdicts},
                         {"ns0:20:p2": "reference_to_repealed_subdivision", "ns0:7:p3": "missing_nonempty_counterpart"})

    def test_nonempty_heading_record_is_not_a_comparable_counterpart_for_citations(self):
        limited = {("LEI:1/2001", "1"): {"cn"}}
        result = taxonomy.citation_sites(candidate_rows("", "ns0:12->ns0:20"), self.cover, limited)
        self.assertEqual(result[0]["classification"], "counterpart_excerpt_or_headings_only")

    def test_corrected_reference_never_counts_as_post_repeal(self):
        _, history = taxonomy.reviews(ROOT / "evidence")
        self.assertEqual(history["CODE:97/99/M", "CODE-18106", "ns0:302", "ns0:236:p1"]["assessment"],
                         "historical_reference_corrected")

    def test_23_old_alerts_keep_their_verified_locations_and_sources(self):
        types, _ = taxonomy.reviews(ROOT / "evidence")
        self.assertEqual(taxonomy.Counter(r["assessment"] for r in types.values()), {
            "valid_portuguese_law": 15, "historical_type_mismatch": 2,
            "print_spelling": 4, "web_tokenization": 2,
        })
        annex = types["DL:42/84/M", "5636", "cn", "ns0:36", "LEI:14/84/M"]
        self.assertIn("footnote", annex["verified_location"])
        # The type mismatch in the dated evidence is retained even if a new extraction relocates the note.
        unreviewed = taxonomy.external_rows([dict(code=annex["code"], bo_id="5636", lang="cn",
                                                  site="ns0:6", unindexed_target="LEI:14/84/M")], types)
        self.assertEqual(unreviewed[0]["classification"], "unresolved_in_local_index")

    def test_relocated_editorial_note_matches_current_sites_and_retains_baseline(self):
        reviews, _ = taxonomy.reviews(ROOT / "evidence")
        notes = [r for r in reviews.values() if r["baseline_tsv_line"] in {"2", "3", "4", "5"}]
        self.assertEqual(len(notes), 4)
        for r in notes:
            self.assertEqual(r["baseline_site"], "ns0:5:p6")
            self.assertEqual(r["verified_current_site"], "ns0:9:p6")
            self.assertEqual(r["verified_location"], "Editorial note following article 9(6)")
            raw = dict(code="DL:85/89/M", bo_id="9172", lang=r["lang"], unindexed_target=r["baseline_target"])
            current, old = taxonomy.external_rows([dict(raw, site="ns0:9:p6"), dict(raw, site="ns0:5:p6")], reviews)
            self.assertEqual(current["classification"], "valid_portuguese_law")
            self.assertEqual(current["baseline_review_line"], r["baseline_tsv_line"])
            self.assertEqual(old["classification"], "unresolved_in_local_index")
            self.assertEqual(old["baseline_review_line"], "")

    def test_cli_detects_changed_row_with_same_number_of_lines(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            (root / "results").mkdir()
            (root / "docs").mkdir()
            shutil.copytree(ROOT / "evidence", root / "evidence")
            headers = {
                "internal": "code bo_id lang site dangling_target", "external": "code bo_id lang site unindexed_target",
                "relative": "code bo_id lang site fault_kind", "duplicate": "code bo_id lang duplicate_article",
                "article_diff": "code bo_id only_in_zh only_in_pt",
                "citation_diff": "code bo_id only_in_zh only_in_pt all_at_diff_sites_zh all_at_diff_sites_pt",
            }
            for kind, (name, _) in taxonomy.INPUTS.items():
                rows = candidate_rows("ns0:3->ns0:7", "ns0:3->ns0:8") if kind == "citation_diff" else []
                (root / "results" / (name + ".tsv")).write_text(taxonomy.tsv(headers[kind], rows))
            languages = [dict(code="LEI:1/2001", bo_id="1", lang=l, articles=8, edition_scope="source_text") for l in ["cn", "pt"]]
            (root / "results/language-coverage.tsv").write_text(taxonomy.tsv("code bo_id lang articles edition_scope", languages))
            command = [sys.executable, "-B", str(ROOT / "tools/classify_taxonomy.py"), "--root", str(root)]
            subprocess.run(command, check=True, capture_output=True)
            subprocess.run(command + ["--check"], check=True, capture_output=True)
            sites = root / "results/classified-bilingual-citation-sites.tsv"
            sites.write_text(sites.read_text().replace("ns0:7", "ns0:9"))
            check = subprocess.run(command + ["--check"], capture_output=True, text=True)
            self.assertNotEqual(check.returncode, 0)
            self.assertIn(sites.name, check.stderr)

    def test_ambiguous_unindexed_target_remains_unattributed(self):
        rows = taxonomy.external_rows([
            dict(code="DL:9/2018", bo_id="22", lang="pt", site="ns0:4", unindexed_target="LEI:37/1981")
        ], {})
        self.assertEqual(rows[0]["classification"], "unresolved_in_local_index")


if __name__ == "__main__":
    unittest.main()
