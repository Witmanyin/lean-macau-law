/-!
# MoLaw.Bilingual: Bilingual Normative Equivalence (`Eq`) & Partition Completeness

Formalizes the third core function of the Macau computational-law architecture:
`Eq : Norm_zh × Norm_pt → Prop`

Decree-Law 101/99/M, Article 1(2), gives the official languages equal dignity.
Article 5 presumes equal meaning and scope and provides a rule for interpreting
discrepancies. These theorems establish consequences of specified readings:
1. **Generic Boundary Divergence Theorem**: Exact necessary-and-sufficient locus where
   inclusive (`≤` / `≥`, e.g. `不超過` / `以上`) and strict (`<` / `>`, e.g. `inferior a` / `mais de`)
   statutory thresholds diverge.
2. **Partition Completeness & Mutual Exclusivity Failure**:
   Proves that Administrative Regulation No. 32/2018 Art. 12 (Recycling Industry Subsidy)
   forms a *well-defined total partition* in Portuguese (`< 200,000` vs `≥ 200,000`), whereas
   the Chinese text (`≤ 200,000` lump-sum AND `≥ 200,000` 3-installment) violates functional
   determinism at exactly `MOP 200,000`!
3. **Deontic Modality Divergence & Higher-Norm Convergence**:
   Models `須` (Obligatory) vs `podem` (Permitted) in Admin. Reg. No. 17/2018 Art. 49(1) and
   *Código de Processo Civil* Art. 1281(2), proving both the exact local counterexample and
   when an independent mandatory norm restores observational equivalence.
4. **Statutory Notch / Cliff Quantification**:
   The literal readings of Talent Law No. 7/2023 Art. 31(3) differ by the exempted amount
   for eligible terminations on the fifth anniversary.
-/

namespace MoLaw.Bilingual

/-! ## 1. Reusable Algebraic Theory of Threshold & Partition Divergence -/

/-- Generic comparison operators appearing in bilingual statutory thresholds. -/
inductive ThresholdOp where
  | lt -- `<`  (`未滿`, `少於`, `inferior a`, `menos de`)
  | le -- `≤`  (`不超過`, `未逾`, `não superior a`, `até`)
  | gt -- `>`  (`超過`, `逾`, `superior a`, `mais de`)
  | ge -- `≥`  (`以上`, `達`, `igual ou superior a`, `a partir de`)
  deriving DecidableEq, Repr

def evalThreshold : ThresholdOp → Int → Int → Bool
  | .lt, x, k => decide (x < k)
  | .le, x, k => decide (x ≤ k)
  | .gt, x, k => decide (x > k)
  | .ge, x, k => decide (x ≥ k)

/-- **Universal Boundary Theorem (Upper Thresholds `≤ k` vs `< k`)**:
    For any threshold `k : Int`, an inclusive upper bound (`不超過 k` / `não superior a k`)
    and a strict upper bound (`少於 k` / `未滿 k` / `inferior a k`) disagree **if and only if** `x = k`. -/
theorem upper_boundary_iff (x k : Int) :
    (evalThreshold .le x k ≠ evalThreshold .lt x k) ↔ x = k := by
  simp [evalThreshold]
  omega

/-- **Universal Boundary Theorem (Lower Thresholds `≥ k` vs `> k`)**:
    For any threshold `k : Int`, an inclusive lower bound (`k 以上` / `igual ou superior a k`)
    and a strict lower bound (`超過 k` / `mais de k`) disagree **if and only if** `x = k`. -/
theorem lower_boundary_iff (x k : Int) :
    (evalThreshold .ge x k ≠ evalThreshold .gt x k) ↔ x = k := by
  simp [evalThreshold]
  omega

/-- Two statutory branches `(branchA, branchB)` form a **Deterministic Total Partition** at input `x`
    iff exactly one branch fires (`branchA x != branchB x`). -/
def isPartitionAt (branchA branchB : Nat → Bool) (x : Nat) : Bool :=
  xor (branchA x) (branchB x)

/-! ## 2. Macau Statutory Proofs Instantiating the Framework -/

namespace RecyclingSubsidy_REGA_32_2018_Art12
/-
  法條錨點：第 32/2018 號行政法規《回收業設備及車輛資助計劃》第 12 條（原刊 BO I, 2018-11-19）
  - 中文第1款（一次性發放資助）：「如獲批給的資助金額不超過澳門幣二十萬元」 (`amount ≤ 200000`)
  - 中文第2款（分三期發放資助）：「如獲批給的資助金額達澳門幣二十萬元」 (`amount ≥ 200000`)
  - 葡文 n.º 1 (de uma só vez): *«Quando o valor do apoio financeiro concedido seja inferior a 200 000 patacas»* (`amount < 200000`)
  - 葡文 n.º 2 (três prestações): *«Quando o valor do apoio financeiro concedido seja igual ou superior a 200 000 patacas»* (`amount ≥ 200000`)
-/
def zhLumpSum (mop : Nat) : Bool := decide (mop ≤ 200000)
def zhThreeInstallments (mop : Nat) : Bool := decide (mop ≥ 200000)

def ptLumpSum (mop : Nat) : Bool := decide (mop < 200000)
def ptThreeInstallments (mop : Nat) : Bool := decide (mop ≥ 200000)

/-- **Theorem (Portuguese Partition Well-Formedness)**:
    For EVERY subsidy amount `mop : Nat`, the Portuguese text triggers *exactly one* payment schedule. -/
theorem pt_is_total_partition (mop : Nat) :
    isPartitionAt ptLumpSum ptThreeInstallments mop = true := by
  simp only [isPartitionAt, ptLumpSum, ptThreeInstallments, xor]
  by_cases h : mop < 200000
  · have h2 : ¬ (mop ≥ 200000) := by omega
    simp [h, h2]
  · have h2 : mop ≥ 200000 := by omega
    simp [h, h2]

/-- **Theorem (Chinese Double-Trigger Specification Bug Characterization)**:
    The Chinese text fails partition mutual-exclusivity **if and only if** `mop = 200000`,
    where BOTH lump-sum (MOP 200,000 upfront) and 3-installment (MOP 150,000 + 30,000 + 20,000) fire! -/
theorem zh_partition_fails_iff (mop : Nat) :
    isPartitionAt zhLumpSum zhThreeInstallments mop = false ↔ mop = 200000 := by
  simp only [isPartitionAt, zhLumpSum, zhThreeInstallments, xor]
  by_cases h1 : mop ≤ 200000 <;> by_cases h2 : mop ≥ 200000 <;> simp [h1, h2] <;> omega

/-- First-installment liquidity gap at MOP 200,000: MOP 200,000 (lump) vs MOP 150,000 (75% first tranche). -/
def firstPayment (isInstallment : Bool) (mop : Nat) : Nat :=
  if isInstallment then (mop * 75) / 100 else mop

theorem mop200k_liquidity_gap :
    zhLumpSum 200000 = true ∧
    zhThreeInstallments 200000 = true ∧
    ptLumpSum 200000 = false ∧
    ptThreeInstallments 200000 = true ∧
    firstPayment false 200000 - firstPayment true 200000 = 50000 := by decide

end RecyclingSubsidy_REGA_32_2018_Art12

namespace TalentStampDuty_LEI_7_2023_Art31
/-
  法條錨點：第 7/2023 號法律《人才引進法律制度》第 31 條第 3 款（原刊 BO I, 2023-05-29, p. 1205）
  - 中文：「按該條第三款（一）項的規定給予豁免之日起計至稅務優惠終止之日不超過五年」 (`signedDaysFrom5thAnniv ≤ 0`)
  - 葡文：*«se o prazo que decorre entre a data da isenção concedida nos termos da alínea 1) do n.º 3 daquele artigo e a da cessação dos benefícios fiscais for inferior a cinco anos»* (`signedDaysFrom5thAnniv < 0`)
-/
/-- Facts for recovery of the Article 27(3)(1) stamp-duty exemption. The first three
    fields record effective termination events under Article 31(2) or (5). The last
    two record independently established recovery grounds under paragraphs 4 and 6. -/
structure StampDutyFacts where
  reviewTerminatedBenefit : Bool := false
  expiredWithoutRenewal : Bool := false
  permitRevoked : Bool := false
  propertyTransferredOrRepurposedWithinPeriod : Bool := false
  unlawfulBenefitTerminated : Bool := false
  deriving DecidableEq, Repr

def benefitCeased (f : StampDutyFacts) : Bool :=
  f.reviewTerminatedBenefit || f.expiredWithoutRenewal || f.permitRevoked ||
    f.unlawfulBenefitTerminated

def independentRecovery (f : StampDutyFacts) : Bool :=
  f.propertyTransferredOrRepurposedWithinPeriod || f.unlawfulBenefitTerminated

/-- Signed calendar days from the fifth anniversary to termination of the benefit.
    A negative value places termination before the anniversary. -/
def zhClawback (f : StampDutyFacts) (signedDays : Int) : Bool :=
  independentRecovery f || (benefitCeased f && evalThreshold .le signedDays 0)

def ptClawback (f : StampDutyFacts) (signedDays : Int) : Bool :=
  independentRecovery f || (benefitCeased f && evalThreshold .lt signedDays 0)

def taxRepayment (clawback : Bool) (exemptedMop : Nat) : Nat :=
  if clawback then exemptedMop else 0

theorem clawback_diverges_iff (f : StampDutyFacts) (signedDays : Int) :
    (zhClawback f signedDays ≠ ptClawback f signedDays) ↔
    (benefitCeased f = true ∧ independentRecovery f = false ∧ signedDays = 0) := by
  cases hc : benefitCeased f <;> cases hi : independentRecovery f <;>
    simp [zhClawback, ptClawback, hc, hi, evalThreshold] <;> omega

/-- The gap is the positive amount actually exempted, in the literal readings modeled here. -/
theorem fifth_anniversary_cliff (f : StampDutyFacts)
    (hc : benefitCeased f = true) (hi : independentRecovery f = false)
    (exemptedMop : Nat) (hPos : 0 < exemptedMop) :
    taxRepayment (zhClawback f 0) exemptedMop = exemptedMop ∧
    taxRepayment (ptClawback f 0) exemptedMop = 0 ∧
    taxRepayment (ptClawback f 0) exemptedMop < taxRepayment (zhClawback f 0) exemptedMop := by
  simp [zhClawback, ptClawback, taxRepayment, evalThreshold, hc, hi, hPos]

theorem nonrenewal_on_anniversary :
    taxRepayment (zhClawback { expiredWithoutRenewal := true } 0) 100000 = 100000 ∧
    taxRepayment (ptClawback { expiredWithoutRenewal := true } 0) 100000 = 0 := by decide

theorem review_termination_without_revocation :
    zhClawback { reviewTerminatedBenefit := true } 0 = true ∧
    ptClawback { reviewTerminatedBenefit := true } 0 = false := by decide

theorem neighboring_days_on_revocation :
    let f : StampDutyFacts := { permitRevoked := true }
    zhClawback f (-1) = true ∧ ptClawback f (-1) = true ∧
      zhClawback f 1 = false ∧ ptClawback f 1 = false := by decide

theorem no_termination_or_independent_ground (days : Int) :
    zhClawback {} days = false ∧ ptClawback {} days = false := by
  simp [zhClawback, ptClawback, independentRecovery, benefitCeased]

theorem independent_grounds_suffice (f : StampDutyFacts) (days : Int)
    (h : f.propertyTransferredOrRepurposedWithinPeriod = true ∨ f.unlawfulBenefitTerminated = true) :
    zhClawback f days = true ∧ ptClawback f days = true := by
  rcases h with h | h <;> simp [zhClawback, ptClawback, independentRecovery, h]

end TalentStampDuty_LEI_7_2023_Art31

namespace FireSafetyRamp_REGA_39_2022_Art108
/-
  法條錨點：第 39/2022 號行政法規《樓宇及場地防火安全技術規章》第 108 條第 2 款（二）項
  - 一般坡度上限：10% (1000 bps)；特殊人群坡度上限：6% (600 bps)
  - 中文：「接待未滿六歲兒童」 (`minAge < 6` -> 600 bps, else 1000 bps)
  - 葡文：*idade não superior a seis anos* (`minAge ≤ 6` -> 600 bps, else 1000 bps)
-/
def maxSlopeBpsZh (minChildAge : Nat) (otherVulnerable : Bool) : Nat :=
  if otherVulnerable || evalThreshold .lt (Int.ofNat minChildAge) 6 then 600 else 1000

def maxSlopeBpsPt (minChildAge : Nat) (otherVulnerable : Bool) : Nat :=
  if otherVulnerable || evalThreshold .le (Int.ofNat minChildAge) 6 then 600 else 1000

/-- Necessary and sufficient condition for a ramp design `(minChildAge, slopeBps)` to pass
    Chinese fire-code review while failing Portuguese fire-code review. -/
theorem ramp_compliance_diverges_iff (minChildAge slopeBps : Nat) (otherVulnerable : Bool) :
    ((slopeBps ≤ maxSlopeBpsZh minChildAge otherVulnerable) ∧
     ¬(slopeBps ≤ maxSlopeBpsPt minChildAge otherVulnerable)) ↔
    (otherVulnerable = false ∧ minChildAge = 6 ∧ 600 < slopeBps ∧ slopeBps ≤ 1000) := by
  cases otherVulnerable <;>
    simp [maxSlopeBpsZh, maxSlopeBpsPt, evalThreshold] <;>
    split <;> split <;> omega

end FireSafetyRamp_REGA_39_2022_Art108

/-! ## 3. Deontic Modality (`須` vs `podem`) & Higher-Norm Convergence -/

inductive Deontic where
  | obligatory -- `須` / `應` / `deve`
  | permitted  -- `得` / `可` / `pode`
  | forbidden  -- `不得` / `禁止` / `é proibido`
  deriving DecidableEq, Repr

/-- Whether omitting action `A` (`performed = false`) violates a local norm of modality `m`,
    optionally overridden by an independent mandatory rule `independentDuty` (e.g. Art. 49(4) request
    or Art. 60(3) mandatory accreditation review in Higher-Ed Reg. 17/2018). -/
def omissionIsBreach (m : Deontic) (independentDuty performed : Bool) : Bool :=
  let effectiveDuty := independentDuty || (m == .obligatory)
  effectiveDuty && !performed

/-- **Deontic Divergence & Convergence Theorem (Admin. Reg. 17/2018 Art. 49(1) & CPC Art. 1281(2))**:
    `obligatory` (`須`/`應`) vs `permitted` (`podem`/`pode`) produces an omission-breach conflict
    **if and only if** the actor omits the action (`performed = false`) AND no independent
    mandatory rule (`independentDuty = false`) already compels it. -/
theorem deontic_obligatory_vs_permitted_iff (independentDuty performed : Bool) :
    (omissionIsBreach .obligatory independentDuty performed ≠
     omissionIsBreach .permitted independentDuty performed) ↔
    (independentDuty = false ∧ performed = false) := by
  cases independentDuty <;> cases performed <;> decide

/-! ## 4. Three-Level Formalization Example: Law No. 26/2024 (`ns2`, Industrial Tax Incentives) Art. 4(1)(e) -/

namespace IndustrialTax_LEI_26_2024_NS2_Art4
/-
  法條錨點：第 26/2024 號法律重刊第 1/86/M 號法律《稅務鼓勵法律》（`ns2`）第 4 條第 1 款 d)、e) 項及第 4 款
  - 中文第 1 款 d) 項：移轉專用於有關工業活動的不動產，印花稅減輕 50%。
  - 中文第 1 款 e) 項：「以無償方式移轉上款所指不動產而生的印花稅減輕百分之五十。」
      * 缺陷 A（層級詞錯稱）：身處第 1 款 (`par = 1`) 卻引用「上款」(`par - 1`)，結構解析為 `none`。
      * 缺陷 B（中葡要件分歧）：若將「上款」解作「上項 d)」，中文要求 `exclusivelyIndustrial = true`；
        而葡文 e) 項原文為 *«Redução a cinquenta por cento do imposto do selo relativo às transmissões
        de imóveis a título gratuito»*，未明寫相同的專用條件。
  - 第 4 款（體系收斂條件）：受移轉人須在批示訂定期間內維持同一業務 (`maintainsSameActivity`)，方獲給予第 1 款 e) 項鼓勵。
-/

/-- Structural resolution of `上款` (`prevParagraph`) from 1-based paragraph index `par`. -/
def resolvePrevParagraph (par : Nat) : Option Nat :=
  if par ≤ 1 then none else some (par - 1)

/-- **Level 1 (Structural Defect)**: At Art. 4, Paragraph 1 (`par = 1`), `上款` is undefined (`none`). -/
theorem zh_strict_literal_dangling : resolvePrevParagraph 1 = none := rfl

/-- Fact record for a real-estate transfer seeking Art. 4(1)(e) 50% stamp-duty reduction. -/
structure TransferFacts where
  isGratuitous          : Bool -- 無償移轉 / a título gratuito
  exclusivelyIndustrial : Bool -- 專用於有關工業活動 / utilizados exclusivamente na actividade industrial
  maintainsSameActivity : Bool -- 第 4 款：受移轉人維持同一業務
  baseStampDutyMop      : Nat  -- 基準印花稅額（澳門元，取偶數或按整數計）
  deriving DecidableEq, Repr

/-- Level 2A: Chinese clause-1 reading (correcting `上款` -> `上項 d)`). -/
def zhClause1Eligible (f : TransferFacts) : Bool :=
  f.isGratuitous && f.exclusivelyIndustrial

/-- Level 2B: Portuguese clause-1 literal reading (*transmissões de imóveis a título gratuito*). -/
def ptClause1LiteralEligible (f : TransferFacts) : Bool :=
  f.isGratuitous

/-- Payable stamp duty (50% reduction when eligible, else 100%). -/
def payableDuty (eligible : Bool) (baseDuty : Nat) : Nat :=
  if eligible then baseDuty / 2 else baseDuty

/-- **Level 2 Theorem (Exact Clause-1 Bilingual Divergence Locus)**:
    Reading Art. 4(1)(e) in isolation, Chinese (corrected `上項`) and Portuguese (literal)
    diverge **if and only if** the transfer is gratuitous (`isGratuitous = true`) AND the
    property is NOT exclusively for industrial use (`exclusivelyIndustrial = false`). -/
theorem clause1_diverges_iff (f : TransferFacts) :
    (zhClause1Eligible f ≠ ptClause1LiteralEligible f) ↔
    (f.isGratuitous = true ∧ f.exclusivelyIndustrial = false) := by
  rcases f with ⟨g, ind, m, d⟩
  cases g <;> cases ind <;> simp [zhClause1Eligible, ptClause1LiteralEligible]

/-- Concrete witness: MOP 200,000 base stamp duty on a gratuitous non-industrial property transfer
    yields MOP 200,000 tax under Chinese Art. 4(1)(e) vs MOP 100,000 under Portuguese literal Art. 4(1)(e). -/
def sampleNonIndustrialGift : TransferFacts :=
  { isGratuitous := true, exclusivelyIndustrial := false, maintainsSameActivity := false, baseStampDutyMop := 200000 }

theorem sample_tax_gap_100k :
    payableDuty (zhClause1Eligible sampleNonIndustrialGift) sampleNonIndustrialGift.baseStampDutyMop = 200000 ∧
    payableDuty (ptClause1LiteralEligible sampleNonIndustrialGift) sampleNonIndustrialGift.baseStampDutyMop = 100000 := by
  decide

/-- Level 3: Systemic reading incorporating Art. 4(4) (`maintainsSameActivity` prerequisite). -/
def zhSystemicEligible (f : TransferFacts) : Bool :=
  zhClause1Eligible f && f.maintainsSameActivity

def ptSystemicEligible (f : TransferFacts) : Bool :=
  ptClause1LiteralEligible f && f.maintainsSameActivity

/-- Paragraph 4 tests whether the transferee maintains the same activity. The following
    implication between activity and exclusive use of the property is an additional
    interpretive hypothesis. The theorem makes its dependence on that premise explicit. -/
theorem art4_4_restores_equivalence (f : TransferFacts)
    (hDomain : f.maintainsSameActivity = true → f.exclusivelyIndustrial = true) :
    zhSystemicEligible f = ptSystemicEligible f := by
  rcases f with ⟨g, ind, m, d⟩
  dsimp [zhSystemicEligible, ptSystemicEligible, zhClause1Eligible, ptClause1LiteralEligible] at *
  cases m with
  | false => simp
  | true =>
      have hInd : ind = true := hDomain rfl
      subst hInd
      simp

/-- A mixed-use property can be represented in the model while the transferee
    continues the same activity. This distinguishes the additional hypothesis. -/
theorem maintained_activity_without_exclusive_use :
    let f : TransferFacts := ⟨true, false, true, 200000⟩
    zhSystemicEligible f = false ∧ ptSystemicEligible f = true := by decide

end IndustrialTax_LEI_26_2024_NS2_Art4

end MoLaw.Bilingual
