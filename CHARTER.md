# Project Charter & Completion Boundaries · 項目憲章與邊界記錄

## Scope & Completion Predicate

This build covers the complete post-1976 Macau statutory census plus constitutional and codified foundations:

1. **`MoLaw/BasicLaw.lean`**: *Basic Law of the Macau SAR* (`《中華人民共和國澳門特別行政區基本法》` / *Lei Básica da RAEM*), all `145` articles in Chinese and Portuguese.
2. **`Gen/Shard01..64.lean`**: All `2,651` bilingual Official Gazette HTML local enactments (`LEI`, `DL`, `REGA`) + all `16` separately published major Macau Codes (`CODE`).
3. **`Gen/Shard65..76.lean`**: All remaining `830` historical pre-handover enactments from the `3,481` local enactment census (`2` print-OCR recovered bilingual enactments `DL 52/93/M` & `LEI 3/98/M` + `828` historical unilateral Portuguese HTML enactments where no official Chinese HTML body exists).
4. **`MoLaw/Lifecycle.lean` & `MoLaw/Bilingual.lean`**: Universal proofs for civil-law non-revival (*Código Civil* Art. 1.º, n.º 4), deferred/suspended commencement (`DL 29/91/M`), renvoi cycle unfoundedness, threshold/partition equivalence (`REGA 32/2018` Art. 12, `LEI 7/2023` Art. 31(3), `REGA 39/2022` Art. 108), deontic convergence (`REGA 17/2018` Art. 49(1)), and three-level systemic interpretation (`LEI 26/2024` `ns2` Art. 4(1)(e)).

## Documented Limits & Queued Follow-Ons

- **Consolidated Gazette HTML vs. As-Enacted Point-in-Time Snapshots**: Official Gazette HTML pages incorporate subsequent repeal markers (`**`) and republications. `tools/classify_taxonomy.py` separates post-repeal citation rot (`T2A`) and HTML heading omissions (`T3B`, e.g. *Código Civil* Chinese HTML Arts. 851 & 1399) from original legislative drafting defects (`T1`). Point-in-time per-Gazette-issue historical reconstruction across all amendment dates is queued for Phase 2.
- **Pre-1999 Scanned-Image Chinese Translations (`416` remaining embedded-PDF files)**: While all `3,481` enactments are formalized in Lean 4 (`2,653` bilingual + `828` Portuguese-only), `416` pre-1999 enactments have embedded scanned PDF pages on their Chinese Gazette entry without machine-reliable bilingual paragraph pairs (after excluding adjacent-statute spillover in OCR triage). Their Portuguese official texts are 100% kernel-checked here.
- **Out-of-Frame Normative Categories**: Executive orders/dispatches (`批示` / *Despachos*), pre-1976 archival Gazette scans (1850–1975), and international treaties are excluded by design from the `3,481` statutory census frame.
