# Audit results and legal attribution

## Structural screening

The six public inventories use the units below. A missing heading can affect several inventories. Each table describes the encoded snapshot; a historical or current legal defect requires a separately cited review.

| Inventory | Rows | Unit |
|---|---:|---|
| faults-internal | 1,707 | language/site/target record |
| faults-external | 302 | language/site/target record |
| faults-duplicates | 372 | language/duplicate article coordinate |
| faults-relative | 187 | language/site/fault-kind record |
| bilingual-article-divergences | 147 | instrument with article-set differences |
| bilingual-citation-divergences | 970 | instrument with citation-set differences |

The Chinese and Portuguese lists give different target-article sets at **210 matching encoded source coordinates** in **152 instruments**. The comparison keeps the full targets on both sides, including shared references. The identity of each starting provision and target still needs checking against the bilingual publication, especially in republished instruments. One-sided extractions and different paragraph granularity are shown separately. [Site-level results](../results/classified-bilingual-citation-sites.tsv)

Internal and relative references are grouped by originating instrument, location and target or reference kind. Two nonempty language records establish that both instruments have at least one encoded article. They do not establish that the particular clause exists in both. Records with an unavailable counterpart are marked separately, as are unmatched signals where the counterpart contains only headings or an OCR excerpt. [Internal references](../results/classified-internal-sites.tsv) · [Relative references](../results/classified-relative-sites.tsv) · [Counts and units](../results/taxonomy-summary.tsv)

## Source review of enactment-type alerts

All 23 rows formerly reported as type miscitations in commit `40d0862` were checked. Fifteen cite Portuguese statutes correctly. Two reflect tokenization of a compound Portuguese name. Four come from a printed spelling error in the same compound. The remaining **2** rows are source-supported historical Chinese instrument-type mismatches.

- Decree-Law 78/85/M, article 51(5). The Chinese print calls 94/84/M a law, while the Portuguese print identifies the decree-law. [Chinese print, p. 2099](https://images.bo.dsaj.gov.mo/bo/i/85/32/dl-78-85.pdf#page=23) · [Portuguese print, p. 2086](https://images.bo.dsaj.gov.mo/bo/i/85/32/dl-78-85.pdf#page=10) · [Target decree-law](https://bo.dsaj.gov.mo/bo/i/84/35/declei94.asp)
- Decree-Law 42/84/M, annex table, note (1). The separately printed Chinese translation calls 14/84/M a law. The baseline assigned the footnote to article 36. [Chinese print, p. 1444](https://images.bo.dsaj.gov.mo/bo/i/84/20/dl-42-84-cn.pdf#page=4) · [Target decree-law](https://bo.dsaj.gov.mo/bo/i/84/11/declei14.asp)

These two observations concern the law's designation. Their effects on individual decisions remain unestablished. Current unresolved external targets remain leads unless linked to source evidence. The prior 23-row review can be reconstructed even if the current parser no longer emits a given alert. For four references in Decree-Law 85/89/M, the reviewed editorial note follows article 9(6). The evidence retains the previous parser's article 5(6) coordinate and records the corrected coordinate used to link current occurrences. [All 23 baseline rows and official sources](../evidence/enactment-type-review.tsv) · [Current external occurrences](../results/classified-external-refs.tsv)

## Changes over time

Law 27/2024, Annex III, item 48(1), corrected the reference in article 302 of the Industrial Property Regime with effect from 7 January 2025. The wording in the older snapshot is evidence of a previously corrected reference. [Official amending law](https://bo.dsaj.gov.mo/bo/i/2025/01/lei27.asp?printer=1) · [Official concordance, p. 90](https://www.dsaj.gov.mo/other/pre-leg/docs/lei-27-2024_Ref_Anexo_III_pt.pdf#page=90)

Article 30(2) of Law 9/2018 preserves employment-related rights linked to earlier appointments. Law 1/2026 expressly repealed the cited article 20(2) from 1 June 2026. A transition clause can continue to refer to an earlier appointment after its legal basis is repealed. Only a documented target and effective date support this historical classification. The retained filename `classified-citation-rot.tsv` records a reference to a repealed subdivision and gives its legal context. [Express repeal and commencement](https://bo.dsaj.gov.mo/bo/i/2026/08/lei01_cn.asp) · [Version evidence and source locations](../evidence/reference-history.tsv)

Rebuild these tables from the published inventories with `python3 -B tools/classify_taxonomy.py`. Add `--check` to compare every generated classification table and this document byte for byte.
