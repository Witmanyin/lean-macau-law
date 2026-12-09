# Corpus scope and evidence

## Population and units

The local sample is the complete set of 3,481 IDs in the project's Macau census used in the 30 November 2026 screening. The selection includes repealed instruments and instruments with a single encoded language. Researchers can repeat the membership check using the public Gazette IDs, instrument numbers, dates and source links. The sample includes these four strata. [Census](data/census.tsv)

| Local instrument | Number |
|---|---:|
| SAR legislative law | 441 |
| SAR administrative regulation | 917 |
| Pre-handover local law | 340 |
| Pre-handover decree-law | 1,783 |

The 16 separately published code or regime bodies and the Basic Law form additional collections. For the Basic Law the structural sample covers main articles 1–145. Annexes and their amendments require their own editions and numbering. The local sample excludes executive orders and dispatches, treaties, Portuguese metropolitan legislation, national legislation applicable in Macau and the earlier historical archive outside the frozen local census. [Gazette](https://bo.dsaj.gov.mo/) · [Basic Law](https://www.al.gov.mo/zh-hant/basic-law.html)

## What can be observed

Each local law has at least one encoded heading. Of the 3,481 local instruments, 2,653 have headings in both languages and 828 have only Portuguese headings in the release. Source availability, body extraction, bilingual paragraph alignment, and legal review answer different questions. A bilingual record establishes the presence of a heading on each side. A particular source paragraph may still lack a counterpart. [Language records and their scope](results/language-coverage.tsv)

- `source_text` identifies an extraction from the registered HTML edition. The portal sometimes combines amendments or republishes earlier texts on one page.
- `historical_ocr_excerpt` marks the two OCR-recovered pairs. The PDF hash and page lists identify the scanned original. Missing text in the transcription can cause a candidate alert.
- `historical_print_headings_only` applies to the Portuguese Decree-Law 6/87/M. Pages 259–264 of the original supply 42 headings. The print register identifies their pages. [Transcribed coordinates](data/print-headings.tsv)
- `language_not_encoded` marks an absent language record. The source register documents separately located Chinese prints, including the Chinese text of Law 6/87/M. The law and decree-law with that number are distinct instruments. [Source register](data/sources.tsv)

## From an alert to a legal finding

The kernel checks properties of the extracted structure and the hand-written rules. A source-supported finding also requires identifying the exact passage, checking its official language edition, and establishing which version governed at the relevant time. A claim of a practical effect further requires a defensible interpretation applied to concrete facts. Comparative error rates would require a defined unit, independent reviewers and an assessment of missed cases. All public tables record their units. [Classification and source reviews](docs/DEFECT_TAXONOMY.md) · [Legal case models](docs/LEGAL_MODELS.md)

## Historical changes in this release

The initial release used a document-wide comparison for some bilingual references, applied repeal markers found elsewhere on the same page and treated several genuine Portuguese enactments as Macau miscitation candidates. The current release compares complete target sets at each shared source coordinate and separately records specific correction and repeal events. The full 23-row review preserves the old commit and row number. [Evidence register](evidence/enactment-type-review.tsv) · [Versioned changes](evidence/reference-history.tsv)
