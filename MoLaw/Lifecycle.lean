/-!
# Temporal validity and legislative references

The event-replay model encodes non-revival after repeal (Macau Civil Code,
Article 6(4)) and the successive commencement provisions for the 1991 Road
Code. Dates are ordered YYYYMMDD labels for calendar dates supplied by the
researcher. The Road Code example distinguishes two readings of the timing
of Decree-Law 32/92/M. See `docs/LEGAL_MODELS.md` for dates and sources.

A separate relation models optional legislative references with terminal nodes.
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

/-- Single-step state transition under Macau Civil Code Art. 6(4).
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

/-! ## Universal Theorems on Macau Civil Code Art. 6(4) (Non-Revival / 禁止默示復活) -/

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

/-- **Theorem (`《民法典》第6條第4款` Irreversibility of Repeal without Express Repristination)**:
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
    Under Macau Civil Code Art. 6(4) historical replay, `L1` is provably `.repealed "L2"`,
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

/-- Decree-Law 32/92/M suspended commencement until revision. It was published
    on 29 June 1992, with no express commencement date of its own. -/
inductive SuspensionTiming where
  | onPublication
  | defaultFifthDay
  deriving DecidableEq, Repr

def suspensionDate : SuspensionTiming → Date
  | .onPublication => 19920629
  | .defaultFifthDay => 19920704

/-- For postponements the event date is the amending decree's effective date.
    The original 90-day term runs from publication on 22 April 1991; its
    nominal 90th day was 21 July 1991. The first extension preceded it. -/
def roadCode1991History (timing : SuspensionTiming) : List Event :=
  [ .publish  "DL:29/91/M" 19910422 19910721
  , .postpone "DL:29/91/M" 19910720 19920101  -- 42/91/M, published 15 July
  , .postpone "DL:29/91/M" 19911228 19920701  -- 61/91/M, published 23 December
  , .suspend  "DL:29/91/M" (suspensionDate timing)
  , .publish  "DL:16/93/M" 19930428 19930601
  , .repeal   "DL:16/93/M" "DL:29/91/M" 19930601 ]

/-- Status at every date, including before publication and after repeal. -/
theorem road_code_active_dates (timing : SuspensionTiming) (t : Date) :
    statusAt (roadCode1991History timing) "DL:29/91/M" t = .inForce ↔
    timing = .defaultFifthDay ∧ 19920701 ≤ t ∧ t < 19920704 := by
  unfold Date at t
  cases timing <;>
    simp [statusAt, roadCode1991History, suspensionDate, replayAux, step, mature, eventDate] <;>
    repeat' split <;> (try simp_all [Date]) <;> (try omega)

/-- On 27 April 1993 the replacement had not yet been published. Its repeal of
    the 1991 Code and its own commencement both took effect on 1 June. -/
theorem road_code_replacement_dates (timing : SuspensionTiming) :
    let history := roadCode1991History timing
    statusAt history "DL:29/91/M" 19930427 = .suspended ∧
    statusAt history "DL:16/93/M" 19930427 = .unenacted ∧
    statusAt history "DL:16/93/M" 19930428 = .pending 19930601 ∧
    statusAt history "DL:29/91/M" 19930531 = .suspended ∧
    statusAt history "DL:16/93/M" 19930531 = .pending 19930601 ∧
    statusAt history "DL:29/91/M" 19930601 = .repealed "DL:16/93/M" ∧
    statusAt history "DL:16/93/M" 19930601 = .inForce := by
  cases timing <;> decide

/-! ## Legislative references with terminal provisions -/

/-- A natural-number rank that decreases along each actual edge excludes a
    two-edge cycle. Terminal provisions have no outgoing edge. -/
theorem renvoi_no_well_founded_two_cycle {α : Type}
    (refersTo : α → α → Prop) (rank : α → Nat)
    (hStrict : ∀ x y, refersTo x y → rank y < rank x) :
    ¬ ∃ x y, refersTo x y ∧ refersTo y x := by
  rintro ⟨x, y, hxy, hyx⟩
  exact Nat.lt_asymm (hStrict x y hxy) (hStrict y x hyx)

def predecessorEdge (x y : Nat) : Prop := x = y + 1

/-- The hypotheses hold for the nonempty chain 2 → 1 → 0 with rank = node
    number, and node 0 has no successor. -/
theorem terminating_renvoi_chain :
    predecessorEdge 2 1 ∧ predecessorEdge 1 0 ∧ (∀ y, ¬ predecessorEdge 0 y) ∧
    (∀ x y, predecessorEdge x y → y < x) ∧
    ¬ ∃ x y, predecessorEdge x y ∧ predecessorEdge y x := by
  have decreases : ∀ x y, predecessorEdge x y → y < x := by
    intro x y h
    simp [predecessorEdge] at h
    omega
  exact ⟨rfl, rfl, by simp [predecessorEdge], decreases,
    renvoi_no_well_founded_two_cycle predecessorEdge id decreases⟩

/-- A reciprocal pair of distinct provisions cannot carry such a rank. -/
theorem reciprocal_renvoi_has_no_rank :
    ¬ ∃ rank : Bool → Nat, ∀ x y, x ≠ y → rank y < rank x := by
  rintro ⟨rank, decreases⟩
  exact renvoi_no_well_founded_two_cycle (· ≠ ·) rank decreases
    ⟨true, false, by decide, by decide⟩

end MoLaw.Lifecycle
