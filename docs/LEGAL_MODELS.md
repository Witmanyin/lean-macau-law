# Legal sources and assumptions for the hand-written models

The proofs compare explicitly encoded readings on the same facts. Under Decree-Law 101/99/M, Article 5, a normative instrument is a single act. Both texts are authoritative and presumed to have the same meaning and scope. Paragraph 3 directs interpreters to seek a common meaning under ordinary interpretive rules and, if that fails, to adopt the meaning most consistent with the instrument’s purpose. An administrative decision, court judgment or independent bilingual legal review is separate evidence of which reading applies in practice. [Gazette, Article 5](https://bo.dsaj.gov.mo/bo/i/99/50/declei101_cn.asp)

## Termination of talent tax benefits

Law 7/2023, Article 31(3), measures time **from the grant of the exemption to cessation of the tax benefit**. This part of paragraph 3 concerns the stamp duty in Article 27(3)(1). Other taxes in the first part of paragraph 3 have a different repayment rule. The Chinese five-year limit includes the fifth anniversary. The Portuguese wording uses a strict upper bound. The model takes a signed offset from that calendar anniversary as input. [Bilingual Gazette, pp. 1204–1205](https://images.bo.dsaj.gov.mo/bo/i/2023/22/LEI-7-2023.pdf#page=16)

| Fact in the model | Source and consequence |
| --- | --- |
| Review results in termination | Under Article 31(2), the director of the Financial Services Bureau can terminate the benefit following review. The input records the termination decision. |
| Residence permit expires without renewal, or is revoked | Article 31(5) makes either event terminate the benefit and applies paragraph 3. |
| Property is transferred or repurposed within the statutory period | Article 31(4) independently requires repayment. The input records that this paragraph's own conditions are satisfied. |
| A benefit obtained using false information or another unlawful means is terminated | Article 31(6) independently requires repayment of the exempted amount. |

Suppose the beneficiary received a MOP 100,000 stamp-duty exemption. On the fifth anniversary the permit expires without renewal, and neither independent ground applies. The two readings give MOP 100,000 and MOP 0 respectively. The amount is an example input. The model also checks review-based termination, the day before and after the anniversary, absence of any trigger, and independent recovery under paragraphs 4 and 6. The theorem `clawback_diverges_iff` identifies the exact conditions for different repayment decisions. [Lean definitions and proofs](../MoLaw/Bilingual.lean)

## Industrial stamp duty

Law 26/2024 republishes Law 1/86/M. In Article 4(1)(e) of the republished law, the Chinese reference to the previous paragraph occurs within paragraph 1. Reading it as a reference to the preceding **item (d)** is an interpretive repair. Item (d) describes property used exclusively for the industrial activity, including its associated services. The Portuguese item (e) mentions gratuitous transfers without expressly repeating that condition. Both models assume the common background requirements for the incentive. [Chinese Gazette text](https://bo.dsaj.gov.mo/bo/i/2025/01/lei26_cn.asp) · [Portuguese Gazette text](https://bo.dsaj.gov.mo/bo/i/2025/01/lei26.asp)

Article 4(4) requires the transferee to maintain the same activity for the period fixed by the Chief Executive. Continuing an activity is a condition on the transferee. Exclusive use concerns the property. The model gives a counterexample in which the transferee continues the activity on mixed-use premises. The two encoded readings can still differ after applying paragraph 4. Their agreement in `art4_4_restores_equivalence` requires a separate premise that continued activity implies exclusive use. These calculations leave the legally preferred interpretation and actual tax assessments open. [Lean proofs](../MoLaw/Bilingual.lean)

## 1991 Road Code

The dates below reconstruct the original enactments. Decree-Law 47/90/M, Article 2(1)–(2), as published in 1990, prescribed commencement on the fifth day after publication unless a special provision specified otherwise. It excluded the publication day from the count. We apply this rule to the two postponing decrees and test its application to the suspension. [1990 Gazette, p. 3106](https://images.bo.dsaj.gov.mo/bo/i/90/34/bo-i-34-90.pdf#page=6)

| Instrument | Publication | Event encoded |
| --- | --- | --- |
| [29/91/M, Article 3](https://images.bo.dsaj.gov.mo/legismac/1991/1991_16/DL28AA91M.pdf#page=4) | 22 April 1991 | Original term of 90 days. The nominal 90th calendar day is 21 July 1991, excluding the publication day. |
| [42/91/M, sole article](https://bo.dsaj.gov.mo/bo/i/91/28/declei42.asp) | 15 July 1991 | On 20 July the scheduled commencement changes to 1 January 1992. |
| [61/91/M, sole article](https://images.bo.dsaj.gov.mo/bo/i/91/51/bo-i-51-91.pdf#page=5) | 23 December 1991 | On 28 December the scheduled commencement changes to 1 July 1992. |
| [32/92/M, sole article](https://images.bo.dsaj.gov.mo/bo/i/92/26/dl-32-92.pdf) | 29 June 1992 | Suspends the 1991 Code's commencement until the revising instrument comes into force. The decree gives no express commencement date of its own. |
| [16/93/M, Articles 2(2) and 3](https://bo.dsaj.gov.mo/bo/i/93/17/codestpt/declei16.asp) | 28 April 1993 | The replacement takes effect and expressly repeals the 1991 decree and its annexed Code on 1 June 1993. |

The 1993 preamble describes a succession of postponements. If the 1992 suspension took effect upon publication, the model gives no active day for the 1991 Code. Applying the ordinary fifth-day rule to the suspension instead moves its effect to 4 July. The model then gives precisely **1, 2 and 3 July 1992** as active dates. This is a sensitivity check on the date assumption. Evidence that the 1991 Code was applied during those three days would require a separate historical finding. Under both readings, on 27 April 1993 the 1991 Code is suspended and the replacement is still unpublished. The theorem `road_code_active_dates` covers every query date for the old Code. The history of the replacement is modeled through its 1993 commencement. [1993 preamble](https://bo.dsaj.gov.mo/bo/i/93/17/codestpt/declei16.asp) · [Lean timeline](../MoLaw/Lifecycle.lean)

## Reference cycles

A legislative reference is a directed edge between provisions. A terminal provision can have no outgoing edge. A natural-number rank strictly decreasing on every actual edge rules out a reciprocal pair. The positive example gives the chain 2 → 1 → 0 with a terminal at 0. The negative example gives two distinct provisions referring to one another and proves that no such rank exists. Both examples are synthetic. Establishing that a particular legal cross-reference requires recursive resolution is a further interpretive step. [Lean relation and witnesses](../MoLaw/Lifecycle.lean)
