<p align="center"><img src="assets/banner.svg" alt="Lean Macau Law · 澳門法律雙語核驗" width="900"></p>

[繁體中文](README.zh-MO.md) · [Português](README.pt-MO.md) · [GitHub Actions](https://github.com/Witmanyin/lean-macau-law/actions/workflows/lean-verify.yml)

# Lean Macau Law

How much of a MOP 200,000 recycling subsidy should be paid up front? Lean Macau Law uses questions like this to study how the Chinese and Portuguese texts of Macau legislation apply to the same facts. The project compares article numbering and cross-references across the corpus, then uses Lean 4 to test specific legal readings in selected cases. [Research scope](CHARTER.md) · [Case models and legal sources](docs/LEGAL_MODELS.md)

## What is covered

The census includes **3,481 local instruments**. It covers 441 SAR legislative laws, 917 SAR administrative regulations, 340 pre-handover local laws and 1,783 decree-laws. All have at least one encoded article heading. **2,653** have headings in both languages. For the other **828**, this release encodes headings in Portuguese alone. The collection also includes the 145 main articles of the Basic Law in both languages and 16 separately published codes or regimes. [Census](data/census.tsv) · [Coverage by instrument and language](results/language-coverage.tsv)

The coverage table identifies partial editions. Two bilingual records use OCR excerpts. For Decree-Law 6/87/M, it records the 42 Portuguese article headings recovered from the original print. The source register also lists Chinese editions located in separate publications. [Sources, pages and SHA-256](data/sources.tsv) · [Counts and units](results/counts.json)

## What the proofs establish

**Cross-references.** At **210 locations across 152 instruments**, the two language records point to different sets of articles from the same encoded location. Of these locations, 192 are in the local census and 18 are in separately published codes or regimes. The results table lists the targets in each language. Each is a lead for checking the corresponding clauses in the Gazette and determining whether their legal effects differ. [Site-level results](results/classified-bilingual-citation-sites.tsv) · [Classification guide](docs/DEFECT_TAXONOMY.md) · [Structural checks](MoLaw/Basic.lean)

**Payment at the threshold.** Under the literal readings modelled for article 12 of Administrative Regulation 32/2018, an award of exactly MOP 200,000 meets the Chinese conditions for both a lump sum and three instalments. The Portuguese text specifies three instalments at that amount. Lean verifies that the first payment would be MOP 200,000 under the lump-sum schedule and MOP 150,000 under the instalment schedule, a **MOP 50,000 difference**. The payment made to an individual recipient depends on the award decision. [Lean model](MoLaw/Bilingual.lean) · [Gazette publication](https://bo.dsaj.gov.mo/bo/i/2018/47/regadm32.asp)

The evidence tables link reviewed references to specific printed pages and amending provisions. For example, the correction to the reference in article 302 of the Industrial Property Regime took effect on 7 January 2025. [Reviewed records](evidence/enactment-type-review.tsv) · [Version evidence](evidence/reference-history.tsv)

## Reproduce the release

With Python 3.11 and the Lean toolchain recorded in this repository, run the following from the checkout. The verifier rebuilds all generated Lean modules, screening tables and classifications in a temporary directory and compares their contents. The build script also runs this verifier after compiling the core and all 76 shards.

```sh
python3 -m pip install -r requirements.txt
python3 -B -m unittest discover -s tests
bash tools/build-all.sh
```

The public input is a compressed structural snapshot. Source URLs and digests are available for checking individual extractions against the Gazette. The reproduction guide also describes full extraction from a matching source archive. [Reproduction guide](REPRODUCE.md) · [Gazette](https://bo.dsaj.gov.mo/)

## Author and citation

Weiwen Yin, Department of Government and Public Administration, University of Macau. The project draws on Lexifina’s US work and Richardson Dackam’s Canadian project. [Lean US Law](https://github.com/lexifina/lean-us-law) · [Lean Canadian Law](https://github.com/richardsondx/lean-canadian-law)

```bibtex
@software{yin2026leanmacaulaw,
  author = {Yin, Weiwen},
  title = {Lean Macau Law},
  year = {2026},
  organization = {University of Macau},
  url = {https://github.com/Witmanyin/lean-macau-law}
}
```

[MIT License](LICENSE)
