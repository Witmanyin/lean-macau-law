<p align="center"><img src="assets/banner.svg" alt="Lean Macau Law · 澳門法律雙語核驗" width="900"></p>

[繁體中文](README.zh-MO.md) · [Português](README.pt-MO.md) · [GitHub Actions](https://github.com/Witmanyin/lean-macau-law/actions/workflows/lean-verify.yml)

# Lean Macau Law

This research dataset uses Lean 4 to check a structural map of Macau legislation and to test selected readings of bilingual provisions. It records the source of each language edition, the addresses extracted from it, and the assumptions behind each hand-written case. [Scope](CHARTER.md) · [Case models and legal sources](docs/LEGAL_MODELS.md)

## What is covered

The frozen local census contains **3,481 instruments**. It includes 441 SAR legislative laws, 917 SAR administrative regulations, 340 pre-handover local laws and 1,783 decree-laws. Every local ID has at least one encoded article heading. **2,653** have at least one heading in each language. For the remaining **828**, this release encodes Portuguese alone. Two of the bilingual pairs use OCR excerpts. For Decree-Law 6/87/M, only the 42 original Portuguese headings have been recovered. A surviving Chinese edition can exist even where this dataset lacks a Chinese record. [Census](data/census.tsv) · [Language coverage](results/language-coverage.tsv) · [Sources, pages and SHA-256](data/sources.tsv)

Alongside that census, the project represents the 145 main articles of the Basic Law in both languages and 16 separately published codes or regimes. An approving decree and its attached code can each appear in their respective inventories. Headings, paragraphs, item addresses and citation edges are counted across language records. Short lookup addresses are reported separately from canonical subdivision coordinates. [Counts and units](results/counts.json)

## What the proofs establish

The Lean kernel checks the published citation and address lists, including missing targets, duplicate headings and differences between the two graphs. Extraction and legal attribution remain empirical steps. The screening tables use several units, ranging from an individual reference at a coordinate to a whole instrument. The site-level comparison retains all targets of a citation at the same source coordinate in each language. Each resulting lead needs edition and clause review. [Structural definitions](MoLaw/Basic.lean) · [Reviewed findings and table definitions](docs/DEFECT_TAXONOMY.md)

For example, under the displayed readings of article 12 of Administrative Regulation 32/2018, a recycling subsidy of exactly MOP 200,000 qualifies for both payment schedules in Chinese and only the instalment schedule in Portuguese. The first payment under the two schedules differs by MOP 50,000. The theorem checks the threshold and arithmetic. An actual award would require evidence of the authority’s decision. [Lean model](MoLaw/Bilingual.lean) · [Gazette publication](https://bo.dsaj.gov.mo/bo/i/2018/47/regadm32.asp)

The source review revisits all 23 instrument-type alerts reported in the initial release. Two Chinese historical print records use the wrong instrument designation. Each has a page locator, including the annex footnote previously attributed to a main article. The Industrial Property Regime article 302 example is documented as a reference corrected with effect from 7 January 2025. [Reviewed records](evidence/enactment-type-review.tsv) · [Version evidence](evidence/reference-history.tsv)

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
