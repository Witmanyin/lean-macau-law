<p align="center">
  <img src="assets/banner.svg" alt="Lean Macau Law · 澳門法律形式化驗證 · O Direito de Macau em Lean 4" width="900">
</p>

<p align="center">
  <strong>English</strong> · <a href="README.zh-MO.md">繁體中文（澳門）</a> · <a href="README.pt-MO.md">Português (Macau)</a> · <a href="docs/DEFECT_TAXONOMY.md">Defect Taxonomy</a> · <a href="REPRODUCE.md">Reproduce</a> · <a href="CHARTER.md">Charter &amp; Scope</a>
</p>

<p align="center">
  <a href="https://github.com/Witmanyin/lean-macau-law/actions/workflows/lean-verify.yml"><img src="https://github.com/Witmanyin/lean-macau-law/actions/workflows/lean-verify.yml/badge.svg" alt="Lean 4 Kernel Verification"></a>
  <img src="https://img.shields.io/badge/Lean_4-v4.12.0-0B3D36" alt="Lean 4 v4.12.0">
  <img src="https://img.shields.io/badge/Theorems-30%2C043_(0_sorry)-C59B27" alt="30,043 Theorems">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="MIT License"></a>
</p>

# Lean Macau Law

Macau SAR legislation, formalized in **Lean 4** across both official languages (**Chinese** and **Portuguese**), so the Lean proof kernel checks statutory structure, cross-references, temporal norm validity (`Status`), and bilingual normative equivalence (`Eq`).

Methodological lineage: Lexifina's [`lean-us-law`](https://github.com/lexifina/lean-us-law) and Richardson Dackam's [`lean-canadian-law`](https://github.com/richardsondx/lean-canadian-law), adapted and extended for Macau's civil-law, bilingual, non-codified temporal legal order.

> **Non-Redistribution & Legal Caveat**: No copyrighted statutory full-text compilations are redistributed in this repository—only structural coordinate encodings (`ns × art × suf × par × item`), citation edges, and machine-checked Lean 4 theorems. Kernel verification surfaces structural, cross-reference, and specified-model divergence anomalies, not judicial interpretation or binding legal validity; consult the Official Gazette ([bo.dsaj.gov.mo](https://www.bo.dsaj.gov.mo)) for authoritative texts.

---

## Scope & Machine-Verified Counts

All counts are produced deterministically by [`tools/generate.py`](tools/generate.py) and reconciled by [`tools/verify_repo.py`](tools/verify_repo.py). Full machine-readable output: [`results/counts.json`](results/counts.json).

- **Local Enactment Census Coverage**: **`3,481 / 3,481` (`100.00%`)** of Macau's post-1976 local Laws (`法律`), Decree-Laws (`法令`), and MSAR Administrative Regulations (`行政法規`)
- **Constitutional & Major Code Coverage**:
  - **Macau Basic Law (`《澳門特別行政區基本法》` / *Lei Básica da RAEM*)**: `145` articles in Chinese + `145` articles in Portuguese ([`MoLaw/BasicLaw.lean`](MoLaw/BasicLaw.lean))
  - **Separately Published Major Codes (`16 / 16`)**: *Código Civil* (`2,116` arts), *Código de Processo Civil* (`1,313` arts), *Código Comercial* (`1,271` arts), *Código de Processo Penal* (`503` arts), *Código Penal* (`353` arts), *RJPI* (`314` arts), *Código do Registo Civil* (`255` arts), *Código do Notariado* (`221` arts), *CPAC* (`187` arts), *CPA* (`176` arts), *Código do Registo Predial* (`159` arts), *Custas* (`137` arts), *Código do Registo Comercial* (`126` arts), *Regulamento do Código da Estrada* (`121` arts), *Código de Processo do Trabalho* (`115` arts), *Código da Estrada* (`102` arts)
- **Distinct Legal Instruments Formalized**: **`3,498`** (`6,168` official language texts: `2,670` bilingual Chinese–Portuguese pairs [including `2` OCR-recovered print pairs] + `828` pre-handover Portuguese-only enactments)
- **Articles Encoded**: **`129,913`**
- **Subdivisions Encoded**: **`504,777`** (`款`/`n.º` paragraphs and `項`/`alínea` items — **`634,690`** total addressable statutory nodes)
- **Cross-References Checked by the Lean 4 Kernel**: **`73,490`**
  - Internal (`條` and `條+款` same-instrument citations): `25,232`
  - External (cross-enactment citations against the `3,482`-enactment Macau index): `20,899` (`98.75%` resolved inside index)
  - Relative paragraph references (`上款`/`前數款` vs `n.º anterior`/`números anteriores`): `27,359`
- **Lean 4 Kernel Theorems Verified**: **`30,043`** across `83` Lean files (`MoLaw/` + `76` LPT load-balanced shards in `Gen/`), with **zero `sorry`, zero `admit`, zero `axiom`**.

---

## Four Formal Advances Over `lean-canadian-law`

1. **Biconditional Witness Soundness & Completeness (`↔`)**: In `lean-canadian-law`, witness-indexed lookup (`ls.get? idx == some target`) only proves valid lookups; an incorrect index from the Python generator can trick Lean into "proving" a false fault. [`MoLaw/Basic.lean`](MoLaw/Basic.lean) proves `resolvesBucketed_iff_inBuckets` (`↔`) and bijective coordinate encoding `decode_encode_coord`, making generator-fabricated false passes **and** false faults logically impossible.
2. **Paragraph-Level & Relative Citation Bounds (`上款` / `n.º anterior`)**: Checks civil-law `條 + 款` targets and detects out-of-bounds `上款` / `número anterior` in Paragraph 1 (hierarchy-word misdesignations `層級詞錯稱`).
3. **Kernel-Proved Bilingual & Duplicate Audits ($O(N \log N)$ Tail-Recursive)**: Where `lean-canadian-law` ran duplicates and English/French divergence in unverified Python scripts, `MoLaw` proves `duplicateArticles`, `bilingualArticleDiff`, and `bilingualInternalRefDiff` directly inside the Lean 4 kernel (`by decide`), plus three-level semantic & systemic-interpretation theorems in [`MoLaw/Bilingual.lean`](MoLaw/Bilingual.lean).
4. **Temporal Norm Lifecycle (`Status`)**: [`MoLaw/Lifecycle.lean`](MoLaw/Lifecycle.lean) formalizes event-sourced statutory validity and proves Macau Civil Code Art. 6(4) non-revival (`non_revival_irreversible`: repealing a repealing law never revives the original law) across arbitrary amendment histories.

---

## Defect Taxonomy & Verified Macau Findings

Following strict legal-informatics attribution ([`docs/DEFECT_TAXONOMY.md`](docs/DEFECT_TAXONOMY.md)), all `3,872` kernel-surfaced anomalies are separated into **(T1) Legislative / Translation Drafting Defects**, **(T2) Post-Repeal Citation Rot**, **(T3) Official HTML / Compilation Artefacts**, and **(T4) Jurisdictional / Historical Frame Boundaries**:

| Taxonomy Class | Attribution Layer | Count | Highlighted Macau Witness |
|---|---|---:|---|
| `T1A` Unilateral / asymmetric dangling ref | L1/T1 Drafting or translation | `1,372` | `DL 79/92/M` Art. 20(3) zh→`10(2)` (dangling) vs pt→`12(2)` (valid); `DL 50/91/M` Art. 5(5) zh→`2(2)` vs pt→`3(2)` |
| `T1B` Bilateral dangling target / scope | L1/T1 Bilateral drafting | `319` | *Industrial Property Code* (`CODE:97/99/M`) Art. 302 (MOP 500k fine) → Art. 236(1)(b), where Art. 236 has no numbered paragraphs |
| `T2A` Post-amendment citation rot | L1/T2 Repeal aftermath | `155` | `Law 9/2018` Art. 30(2) → repealed Art. 20(2) (`二**` / `2**`) |
| `T1C` Enactment-type miscitation | L1/T1 `Lei` vs `DL` error | `23` | `Admin. Reg. 46/2021` (pt) citing `Lei n.º 58/90/M` 4 times instead of `Decreto-Lei n.º 58/90/M`; `Reg. 17/2009` citing `Lei 35/96/M` |
| `T1E/F` Modern & Code hierarchy-word bugs | L1/T1 `上款` vs `上條`/`上項` | `61` | *Commercial Code* Art. 811(1) zh `上款` vs pt `artigo anterior`; `Law 27/2024` (`ns10`) Art. 54(1); `Law 26/2024` (`ns2`) Art. 4(1)(e) & (`ns4`) Art. 2 |
| `T1G` Pre-1999 relative ref anomalies | L1/T1–T3 Historical drafting | `125` | Pre-1999 decrees citing `上款`/`número anterior` in Paragraph 1 |
| `T1H` Distinct-article bilingual conflict | L1/`Eq` Bilingual divergence | `383` | *Civil Procedure Code* Art. 986(3) zh→`982(2)` vs pt→`981(2)` |
| `T3A/B` HTML compilation / granularity | T3 Official database HTML | `759` | *Civil Code* (`CODE:39/99/M`) Chinese Gazette HTML missing headings for Arts. `851` & `1399` (merged into Arts. 850 & 1398) |
| `T1I/J` Duplicate / mutual article drift | L1/T1–T3 Numbering | `436` | *Civil Procedure Code* duplicate Art. 652; `Law 17/2001` duplicate Art. 11 |
| `T4A/B` Pre-1976 & metropolitan frame | T4 Jurisdictional boundary | `237` | `Law 16/2008` Art. 17 → `DL 406/1974`; Portuguese `LEI 112/1991` & `DL 357/1993` |

---

## Repository Layout

- [`MoLaw/Basic.lean`](MoLaw/Basic.lean) — Bijective coordinates, soundness/completeness meta-theorems, $O(N \log N)$ tail-recursive kernel checkers
- [`MoLaw/Index.lean`](MoLaw/Index.lean) — `3,482`-enactment Macau index (`28 × 128` buckets)
- [`MoLaw/BasicLaw.lean`](MoLaw/BasicLaw.lean) — Macau Basic Law (`145` articles, Chinese & Portuguese)
- [`MoLaw/Lifecycle.lean`](MoLaw/Lifecycle.lean) — Temporal validity (`Status`), Civil Code Art. 6(4) non-revival, renvoi cycle unfoundedness
- [`MoLaw/Bilingual.lean`](MoLaw/Bilingual.lean) — Algebraic threshold/partition/deontic equivalence (`Eq`) & three-level `Law 26/2024` Art. 4(1)(e) model
- `Gen/Shard01..76.lean` — Machine-generated statutory definitions and `30,002` shard theorems
- [`results/`](results/) — Machine-readable JSON counts and TSV fault/taxonomy inventories
- [`tools/`](tools/) — Generator (`generate.py`), taxonomy classifier (`classify_taxonomy.py`), memory-safe CI builder (`build-all.sh`), integrity verifier (`verify_repo.py`)

## Quick Verification

```bash
git clone https://github.com/Witmanyin/lean-macau-law.git
cd lean-macau-law

# Memory-safe sequential verification (~6 GB RAM)
bash tools/build-all.sh

# Or full parallel build on multi-core machines (12+ GB RAM)
lake build && python3 -B tools/verify_repo.py
```

## Citation & Author

**Author**: Weiwen Yin (`wwyin@um.edu.mo`), Department of Government and Public Administration, University of Macau.

```bibtex
@software{yin2026leanmacaulaw,
  author       = {Yin, Weiwen},
  title        = {Lean Macau Law: Kernel-Verified Structure, Temporal Lifecycle, and Bilingual Equivalence of Macau SAR Legislation in Lean 4},
  organization = {Department of Government and Public Administration, University of Macau},
  year         = {2026},
  url          = {https://github.com/Witmanyin/lean-macau-law}
}
```

## License

MIT License ([`LICENSE`](LICENSE)).
