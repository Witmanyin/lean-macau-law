/-!
# MoLaw.Lifecycle: Temporal Norm Validity (`Status`) & Renvoi Cycle Unfoundedness

Formalizes the second core function of the Macau computational-law architecture:
`Status : Prov × Date → NormState`

Unlike consolidated common-law snapshots (US Code / Canadian LIMS XML), Macau has no single
consolidated code: whether a norm is in force at date `t` is a function of the *historical
event log* under civil-law lifecycle rules:
1. **Non-Revival (`民法典第1條第4款` / *Código Civil* Art. 1.º, n.º 4)**:
   *"A revogação de uma lei revogatória não importa o renascimento da lei que esta revogara."*
   (Repealing a repealing statute does NOT revive the originally repealed statute.)
2. **Deferred & Suspended Commencement**:
   e.g., the 1991 Road Code (*Decreto-Lei n.º 29/91/M*), postponed by `42/91/M`, `61/91/M`,
   and `32/92/M`, then superseded by `16/93/M` without ever entering into force.
3. **Dynamic Renvoi (`準用` / *remissão*) Well-Foundedness**:
   Proves that a cycle in the `準用` relation admits no inductive depth measure.
-/

namespace MoLaw.Lifecycle

abbrev Date := Nat
abbrev LawId := String

/-- Lifecycle state of a Macau enactment or provision along the timeline. -/
inductive NormState where
  | unenacted      -- Not yet enacted / before publication
  | pending (commence : Date) -- Published (`公佈`) but awaiting `生效` (vacatio legis / postponed)
  | inForce         -- Currently binding (`生效`)
  | suspended       -- Temporarily suspended (`暫停生效`)
  | repealed (byLaw : LawId) -- Expressly or tacitly repealed (`廢止`)
  deriving DecidableEq, Repr

/-- Legislative lifecycle events ordered chronologically. -/
inductive Event where
  | publish   (law : LawId) (atDate : Date) (commenceDate : Date)
  | postpone  (target : LawId) (atDate : Date) (newCommence : Date)
  | suspend   (target : LawId) (atDate : Date)
  | repeal    (repealer : LawId) (target : LawId) (atDate : Date)
  | revive    (reviver : LawId) (target : LawId) (atDate : Date) -- Express repristination only
  deriving DecidableEq, Repr

def eventDate : Event → Date
  | .publish _ d _  => d
  | .postpone _ d _ => d
  | .suspend _ d    => d
  | .repeal _ _ d   => d
  | .revive _ _ d   => d

/-- Automatic transition when the calendar reaches a pending commencement date before the next event. -/
def mature (s : NormState) (t : Date) : NormState :=
  match s with
  | .pending c => if c ≤ t then .inForce else .pending c
  | other      => other

/-- Single-step state transition under Macau Civil Code Art. 1(4).
    Crucially, `.repeal r target _` targeting `r'` has NO effect on a distinct `law` that was
    previously `.repealed r'` — non-repristination is structural! -/
def step (law : LawId) (s : NormState) (e : Event) : NormState :=
  let s' := mature s (eventDate e)
  match e with
  | .publish l _ c =>
      if l = law then (if c ≤ eventDate e then .inForce else .pending c) else s'
  | .postpone target _ newC =>
      if target = law then
        match s' with
        | .pending _ => .pending newC
        | other      => other
      else s'
  | .suspend target _ =>
      if target = law then
        match s' with
        | .inForce | .pending _ => .suspended
        | other                 => other
      else s'
  | .repeal byLaw target _ =>
      if target = law then .repealed byLaw else s'
  | .revive _ target _ =>
      if target = law then .inForce else s'

/-- Replay historical events occurring up to query date `t`, then mature to `t`. -/
def replayAux (law : LawId) (t : Date) : NormState → List Event → NormState
  | s, [] => mature s t
  | s, e :: es =>
      if eventDate e ≤ t then
        replayAux law t (step law s e) es
      else
        replayAux law t s es

def statusAt (history : List Event) (law : LawId) (t : Date) : NormState :=
  replayAux law t .unenacted history

/-! ## Universal Theorems on Macau Civil Code Art. 1(4) (Non-Revival / 禁止默示復活) -/

/-- Predicate asserting an event is NOT an express repristination (`revive`) or re-enactment (`publish`) of `law`. -/
def noExpressRevival (law : LawId) : Event → Bool
  | .revive _ target _ => !(decide (target = law))
  | .publish l _ _     => !(decide (l = law))
  | _                  => true

theorem mature_repealed (byLaw : LawId) (t : Date) :
    mature (.repealed byLaw) t = .repealed byLaw := rfl

theorem step_preserves_repealed (law byLaw : LawId) (e : Event)
    (hNoRev : noExpressRevival law e = true) :
    ∃ r, step law (.repealed byLaw) e = .repealed r := by
  cases e with
  | publish l d c =>
      simp [noExpressRevival] at hNoRev
      simp [step, mature, hNoRev]
  | postpone target d newC =>
      simp [step, mature]
  | suspend target d =>
      simp [step, mature]
  | repeal r2 target d =>
      simp [step, mature]
      split
      · exact ⟨r2, rfl⟩
      · exact ⟨byLaw, rfl⟩
  | revive rev target d =>
      simp [noExpressRevival] at hNoRev
      simp [step, mature, hNoRev]

/-- **Theorem (`民法典第1條第4款` Irreversibility of Repeal without Express Repristination)**:
    Once a law enters `.repealed byLaw`, ANY sequence of subsequent events containing no express
    revival/re-publication of `law` — *including repealing `byLaw` itself!* — leaves `law` repealed. -/
theorem non_revival_irreversible (law : LawId) (t : Date) :
    ∀ (es : List Event) (byLaw : LawId),
      (∀ e ∈ es, noExpressRevival law e = true) →
      ∃ r, replayAux law t (.repealed byLaw) es = .repealed r
  | [], byLaw, _ => ⟨byLaw, rfl⟩
  | e :: es, byLaw, hAll => by
      simp only [replayAux]
      split
      · have he : noExpressRevival law e = true := hAll e (List.Mem.head _)
        obtain ⟨r', hstep⟩ := step_preserves_repealed law byLaw e he
        rw [hstep]
        exact non_revival_irreversible law t es r' (fun x hx => hAll x (List.Mem.tail _ hx))
      · exact non_revival_irreversible law t es byLaw (fun x hx => hAll x (List.Mem.tail _ hx))

/-- **Theorem (Snapshot Fallacy Witness)**:
    A naive static graph solver that treats `active(L) ↔ ¬∃ R, active(R) ∧ repeals(R, L)`
    falsely predicts `L1` is active after `L3` repeals `L2` (which had repealed `L1`).
    Under Macau Civil Code Art. 1(4) historical replay, `L1` is provably `.repealed "L2"`,
    while `L2` is `.repealed "L3"` and `L3` is `.inForce`. -/
def chainRepealHistory : List Event :=
  [ .publish "L1" 19900101 19900101
  , .publish "L2" 19950101 19950101
  , .repeal  "L2" "L1" 19950101
  , .publish "L3" 20050101 20050101
  , .repeal  "L3" "L2" 20050101 ]

theorem chain_repeal_non_revival :
    statusAt chainRepealHistory "L1" 20261209 = .repealed "L2" ∧
    statusAt chainRepealHistory "L2" 20261209 = .repealed "L3" ∧
    statusAt chainRepealHistory "L3" 20261209 = .inForce := by decide

/-- **Real Macau Witness — 1991 Road Code (`DL 29/91/M`) Never Entered into Force**:
    Published 1991-04-22 (initial commencement 1991-10-01), postponed by `DL 42/91/M`,
    `DL 61/91/M`, and `DL 32/92/M`, then repealed & replaced by `DL 16/93/M` on 1993-04-26
    (effective 1993-06-01). Thus its bilingual internal-citation discrepancy (Art. 109(i):
    Chinese citing Art. 101(4) vs Portuguese citing Art. 101(2)) was never `.inForce` at any sample date! -/
def roadCode1991History : List Event :=
  [ .publish  "DL:29/91/M" 19910422 19911001
  , .postpone "DL:29/91/M" 19910715 19920101  -- DL 42/91/M
  , .postpone "DL:29/91/M" 19911230 19920701  -- DL 61/91/M
  , .suspend  "DL:29/91/M" 19920629           -- DL 32/92/M suspends commencement
  , .publish  "DL:16/93/M" 19930426 19930601
  , .repeal   "DL:16/93/M" "DL:29/91/M" 19930601 ]

theorem road_code_1991_never_active_on_milestones :
    statusAt roadCode1991History "DL:29/91/M" 19910901 ≠ .inForce ∧
    statusAt roadCode1991History "DL:29/91/M" 19911101 ≠ .inForce ∧
    statusAt roadCode1991History "DL:29/91/M" 19920301 ≠ .inForce ∧
    statusAt roadCode1991History "DL:29/91/M" 19920801 = .suspended ∧
    statusAt roadCode1991History "DL:29/91/M" 19930602 = .repealed "DL:16/93/M" ∧
    statusAt roadCode1991History "DL:16/93/M" 19930602 = .inForce := by decide

/-! ## Renvoi (`準用`) Cycle Unfoundedness -/

/-- If `renvoi : α → α` represents a mandatory total `準用` chain and admits a strict decrease
    measure `rank : α → Nat` (required for well-founded norm resolution), no 2-cycle or self-loop can exist. -/
theorem renvoi_no_well_founded_two_cycle {α : Type}
    (renvoi : α → α) (rank : α → Nat)
    (hStrict : ∀ x, rank (renvoi x) < rank x) :
    ¬ ∃ x, renvoi (renvoi x) = x := by
  intro ⟨x, hCycle⟩
  have h1 : rank (renvoi x) < rank x := hStrict x
  have h2 : rank (renvoi (renvoi x)) < rank (renvoi x) := hStrict (renvoi x)
  rw [hCycle] at h2
  omega

end MoLaw.Lifecycle
