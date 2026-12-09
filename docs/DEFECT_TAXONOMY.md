# Defect Taxonomy & Attribution Ledger · 缺陷分類學與成因歸屬總表 · Taxonomia de Anomalias

> **Methodological Rule (Hard Constraint #3)**: Machine-proved structural anomalies must never be lumped together as "legislative errors". Each kernel-verified finding is separated into **(T1) Legislative / Translation Drafting Defects**, **(T2) Post-Amendment Citation Rot**, **(T3) Official HTML / Compilation Artefacts**, and **(T4) Jurisdictional / Historical Frame Boundaries**.

| Code | Attribution Category | Count | Representative Verified Macau Exemplars |
|---|---|---:|---|
| `T1A_unilateral_or_asymmetric_dangling_ref` | L1/T1 Legislative or Translation Citation Defect | **1,372** | DL 79/92/M Art. 20(3) zh->10(2) vs pt->12(2); DL 50/91/M Art. 5(5) zh->2(2) vs pt->3(2) |
| `T1B_bilateral_dangling_provision_or_scope` | L1/T1 Bilateral Dangling Target or Cross-Annex Scope | **319** | Industrial Property Code (CODE:97/99/M) Art. 302 -> Art. 236(1) (Art. 236 has no numbered paragraphs) |
| `T2A_post_amendment_citation_rot_candidate` | L1/T2 Post-Repeal Citation Rot (Consolidated HTML) | **155** | Law 9/2018 Art. 30(2) -> repealed Art. 20(2) (`二**` / `2**`) |
| `T1C_enactment_type_miscitation` | L1/T1 Enactment-Type Miscitation (Lei vs DL vs REGA) | **23** | Admin. Reg. 46/2021 (pt) citing `Lei n.º 58/90/M` 4 times instead of `Decreto-Lei n.º 58/90/M` |
| `T1D_unresolved_local_number` | L1/T1 Unresolved Local Enactment Number | **2** | Local-format citations absent from the 3,481 enactment register |
| `T4A_pre_1976_historical_frame` | T4 Pre-1976 Historical Enactment Boundary | **108** | Law 16/2008 Art. 17 citing `DL 406/1974` (Right of Assembly) |
| `T4B_portuguese_metropolitan_instrument` | T4 Portuguese Metropolitan Enactment Boundary | **129** | Citations to sovereign Portuguese Acts/Decree-Laws without `/M` (e.g. `LEI 112/1991`, `DL 357/1993`) |
| `T1E_bilateral_hierarchy_word_defect` | L1/T1 Bilateral Hierarchy-Word Misdesignation | **49** | Law 27/2024 (ns10) Art. 54(1) citing `上款` / `no número anterior` in Paragraph 1 |
| `T1F_unilateral_bilingual_hierarchy_defect` | L1/T1 Unilateral Bilingual Hierarchy-Word Defect | **12** | Commercial Code Art. 811(1) zh `上款` vs pt `artigo anterior`; Law 26/2024 (ns2) Art. 4(1)(e) & (ns4) Art. 2 |
| `T1G_pre1999_relative_reference_anomaly` | L1/T1-T3 Pre-1999 Relative Reference Anomaly | **125** | Historical pre-1999 decrees citing `上款`/`número anterior` at paragraph 1 or sole paragraph |
| `T1H_distinct_target_article_divergence` | L1/Eq Bilingual Distinct-Article Citation Conflict | **383** | Civil Procedure Code Art. 986(3) zh->982(2) vs pt->981(2); DL 53/89/M Art. 24 zh->5 vs pt->15 |
| `T3A_granularity_or_clause_split_asymmetry` | T3 Citation Granularity or Clause-Split Asymmetry | **584** | One language cites `Art. X, par. Y` while the other cites `Art. X` or splits sentences differently |
| `T1I_mutual_article_numbering_divergence` | L1/T1-T3 Mutual Article Numbering Divergence | **35** | Enactments with mutually non-overlapping article keys across Chinese and Portuguese HTML |
| `T3B_one_sided_html_heading_or_annex_omission` | T3 Official Gazette HTML Missing Heading / Annex Asymmetry | **175** | Civil Code (CODE:39/99/M) Chinese HTML missing headings for Arts. 851 & 1399 (merged into 850 & 1398) |
| `T1J_duplicate_article_designations` | L1/T1-T3 Duplicate Article Designations in Same Context | **401** | Civil Procedure Code Art. 652; Law 17/2001 Art. 11 |

## Enactment-Type Miscitations (`T1C`, Automatically Cross-Matched Against the 3,481 Index)

Total verified occurrences where an enactment cites a number/year that exists in Macau law under a **different statutory instrument type** (`Lei` vs `Decreto-Lei` vs `Regulamento Administrativo`): **23** (full table: [`results/classified-external-miscitations.tsv`](../results/classified-external-miscitations.tsv)).

