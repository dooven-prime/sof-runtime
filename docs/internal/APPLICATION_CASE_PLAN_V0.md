# Application Case Plan v0

2026-11-30. **Internal plan, not a release and not a SOF contract.**

Case 1A is in `applications/event_causal_consumers/q2/certificate.py`.
Request, Q2 decision source, XXXIX adapter, and XLIII adapter have separate
SHA-256 identities. Paper citations name versioned theorem contracts and are
not those digests.

Case 1B is in `q2/xxxix.py`. `RECOVERED` covers origin, absorptions, carrier,
and Carry/Absorb continuations. A finished mismatch is `RECOVERY_DEFECT`.
A resource stop or an unfinished exception is `UNRESOLVED`. Both leave the
completed Q2 status unchanged.

Case 1C is in `q2/xl43.py`. It applies only to the fixed Paper XLIII model
and records Theorem 6.1 keys plus replayed Theorem 6.2 words on `n=3,4,5`.
It does not change `q` or an R/G/T status. `6n-10` is not a bound for an
arbitrary Q2 consumer.

Case 1D is in `q2/xl44.py`. It reuses the XLIII future-event key and adds
`L_j`. Depth 0 does not retain the registration origin. Finite class counts
and cited growth statements are separate outputs.

Case 2 is in `applications/lifecycle_ledger/`. Its three queries are the
selected absorption chain, the proper-arc placement fibre, and the
literal-endpoint complete-log fibre. `selected-chain` admits only a proper
arc. `endpoint-log-fibre` admits only a literal placement whose sites are
unique and in range, whose packets are nonempty, and whose atoms are
disjoint and exhaustive. Inputs outside those contracts are invalid, not
unregistered objects and not cardinality defects. The CI job
`lifecycle-ledger` accepts this case. Case 3 is in
`applications/two_ring_comparator/`. It names the unordered partition, the
literal placement, and the complete log as separate targets, and it prices
a layer only from an admitted theorem, replayed witness, or proved bound.
It does not search for a shorter word. Log atoms and fusion layers must be
strict integers, and the empty effective log is a legal target. The seed
observation is admitted and `NOT_PRICED`. `J_n` remains the extremal family
and is not a generic evaluator. `K_n` stays unevaluated; the exploratory
Josephus extraction notes are not an evidence source for this case. The CI
job `two-ring-comparator` accepts that finite scope. The CI job
`compression-gate` accepts 1A--1D and does not accept the ledger or the
comparator. A skipped test in any of these jobs is unresolved, not a pass.

No package version, public workflow, compiler carrier, Registry finding, or
performance claim is created by this document. The first application
candidate is the Event-Causal Compression Gate. It is not a general RIME
state-compression platform.

The three acceptance cases share one thin evidence envelope. They do not share
one machine, one observation contract, or one optimality theorem. The line
they instantiate is

```text
necessity of structure -> sufficiency of information -> boundary of forgetting -> cost of retention
```

The question at each step is the same shape: if only one observation is
promised, which states, histories, or relations must be kept, and which part
of the structure can be removed without breaking that promise.

Paper XL is the formal instance already used by the compression gate. For a
candidate compression `q` and a declared consumer, sufficiency is not a
compression ratio. It is the joint descent of the report, the guard, and the
successor: `q(x)=q(y)` implies equal reports, equal guards, and equal
compressed successors for every action enabled at both states. When the
implication holds, some distinctions in the original state are unnecessary
for that consumer. When it fails, two real histories show which distinction
cannot be deleted. That is structure elimination with a proof obligation.

Paper XLIII supplies the minimal right congruence of one future-event
observer. Paper XLIV shows how the necessary state structure grows when a
longer history prefix is retained. Papers XLV and XLVII approach from the
other side: some information can be forgotten, but a later demand for the
complete history meets either irrecoverability or an additional
implementation cost.

| Step | Where it is carried | Question |
|---|---|---|
| Necessity of structure | Paper XL R/G/T, then XLIII and XLIV | Which distinctions does this observer still require? |
| Sufficiency of information | Event-Causal Compression Gate | Does the retained structure support the promised consumer? |
| Boundary of forgetting | Lifecycle Ledger, with XLV | After the history is omitted, what can no longer be told apart? |
| Cost of retention | Two-Ring Comparator, with XLVII | What does it cost to keep the history that forgetting discarded? |

Labels such as state compression, lifecycle management, and resource
optimization do not replace this line.

Four constraints govern changes inside that line:

- The external contract stays small. An internal calculation is not an
  external promise.
- Each internal invariant stays local. An implementation may be replaced only
  while the stated constraint remains explicit.
- A breach names the observation, action, or historical relation that failed.
  Failure is not only a global verdict of incorrectness.
- Facts, observation contracts, derived interpretations, and proof records
  stay separate. A later interpretation may replace an earlier one without
  rewriting a fact that has already occurred.

Together these constraints allow internal structure to be added, replaced, or
removed without breaking a property that has already been promised. Removing
a structure, once it has been shown to be unnecessary, is part of that
understanding.

## Order

| Order | Case | Acceptance delivery | After acceptance |
|---|---|---|---|
| 1 | Event-Causal Compression Gate | Decide whether a candidate state supports a declared consumer; on failure, return replayable histories | XLIII distinguishing words and XLIV prefix configuration, each under its own model contract |
| 2 | Ring-object lifecycle ledger | Query origin, selected absorption chain, placement fibre, and literal-endpoint log fibre | No predictive-state minimization prerequisite |
| 3 | Two-ring cost comparator | Compare unordered partition, literal endpoint, and complete-log costs on the XLVI machine | Resource optimization only after this comparator's per-instance rule exists |
| Later | Coordinate substructure tracker | Rank-five or proper-arc trackability inside one declared family | Independent mathematical demonstration; not part of the first three acceptances |

P0 and P1 come first. They show two different capabilities: whether declared
information suffices, and whether an irreversible merge history can be
recovered exactly. The two-ring case is the third acceptance because its
machine and cost contract are separate. Coordinate tracking stays available
as a later demonstration and does not block these three.

## Shared Evidence Envelope

Each case emits the same outer record. The inner model stays case-local.

- **Model identity.** Machine, generators, initial state, observation
  contract, paper version, and source SHA-256. A digest identifies bytes. It
  is not a proof certificate or an execution attestation.
- **Input and output.** Query object, candidate compression or terminal
  constraint, and either an exact decision or a cost interval.
- **Replayable evidence.** Actual execution histories, replay result, and,
  when the decision is a rejection, the concrete failed field. Replay checks
  the supplied witness. It does not by itself prove producer completeness.
- **Scope.** One of: all-parameter theorem instance, finite exact computation,
  or algorithmic control that is not yet formalized. `UNRESOLVED_LIMIT` and
  every other resource stop are incomplete runs. They are never mathematical
  rejections and never exact passes.

Existing artifact identity may bind these records. The cases do not enter
Manifest, Typed SOF IR, CompilerOutput, or SOFRS.

## Case 1 — Event-Causal Compression Gate

Owner: `applications/event_causal_consumers/`. The current Q2 engine remains
the decider. This case adds theorem-level evidence and concrete state
representations. It does not replace static checking, generated-domain
closure, R/G/T evaluation, or rejection replay.

Statuses stay:

`PASS_EXACT`, `FAIL_READ`, `FAIL_GUARD`, `FAIL_SUCCESSOR`,
`EMPTY_REGISTERED_DOMAIN`, `INVALID_INPUT`, `UNRESOLVED_LIMIT`.

Evidence added around a completed decision:

| Relation | Content |
|---|---|
| Declared consumer and candidate | `D` and compression expression `q` |
| Existing Q2 decision | Exact R, then G, then T on the generated causal image |
| Pass | Bind the observation contract and the state representation that was actually available |
| Rejection | Two real histories and the failed read, guard, or successor field |
| Closure | Replay of the witness, source identity, and verifier result |

`verify` already re-executes a rejection. The next checks attach to that path.

### 1A. Bounded-history length check

On `FAIL_READ`, `FAIL_GUARD`, and `FAIL_SUCCESSOR`, check the two witness
histories against the R/G/T bounded-history certificate for the declared
complete-state encoding. A length failure is an evidence defect in the
witness, not a new R/G/T status. The check does not synthesize a shorter
witness and does not claim a general automaton bound.

### 1B. XXXIX representation adapter

For the declared singleton-seed, single-defect circular domain, adapt the
Paper XXXIX placed-fusion forest and the placed forward UFE so a passing
consumer can recover the selected origin, later absorptions, current carrier,
and legal continuations from that representation. Sufficiency is for the
declared consumer on the generated forward domain. It is not minimality,
injectivity of the forest-to-Gamma decoder, or a universal compression.

### 1C. XLIII future-event quotient

Add future-event quotient keys and explicit distinguishing words only for the
Paper XLIII model: identity singleton seed, rotation and adjacent collapse,
selected source pair `F={0,1}`, future-event observation. The `6n-10` letter
bound applies to inequivalent states under that future-event congruence. It
is not a distinguishing-word bound for an arbitrary Q2 consumer.

### 1D. XLIV prefix configuration

Prefix memory is a separate observation configuration: registration origin,
the first `j` selected absorption records, and all future selected events.
Report three quantities separately:

- exponential growth rate;
- finite state count on the computed domain;
- observation semantics.

For depth proportion `θ = j/n`, the growth base reaches `9/2` at `θ = 1/3`
and stays there. That does not make the prefix observer identical to the
complete-summary observer. The critical-window ratio tends to `1/2`. For a
fixed `θ > 1/3`, the relative state count tends to 1. Do not display any one
of these as the other two.

### Gate acceptance

A fixture set covers one exact pass, one read failure, one guard failure, one
successor failure, empty registration, invalid input, and a forced resource
stop. Rejection fixtures replay. Pass fixtures name the bound representation.
XLIII fixtures, when enabled, state the model restriction next to any
`6n-10` check. No fixture promotes the gate to an `ExpertAdapter` or a
canonical carrier.

## Case 2 — Ring-Object Lifecycle Ledger

This case does not minimize a predictive state. It answers three queries for
one declared source arc or registered object on the fixed circular
rotation-and-adjacent-collapse action.

| Query | Source | Result |
|---|---|---|
| How was this object formed and absorbed? | XLI, XLII | Registration origin and the complete selected absorption chain |
| Which terminal placements are legal for this summary? | Proper-arc fibre | Fibre parameters and a membership decision |
| Which complete logs can realize this literal endpoint? | XLV, M5 | Actual log fibre, its cardinality, and candidate histories |

Selected absorption records and XLV complete effective-fusion logs are
different observation contracts. A chain query must not return a complete-log
fibre, and an endpoint query must not return a selected-chain summary as if
it were that fibre.

The all-right surplus identity and its uniqueness theorem apply to a specified
complete log together with a literal endpoint. Zero surplus yields the unique
literal chronological word for that pair. It does not give a unique shortest
word for an arbitrary event ledger.

The demonstration is one terminal state attained by distinct fusion logs,
then the smaller object obtained by forgetting the log. The point is the lost
information. No throughput, latency, or production-compression claim belongs
in the result.

### Ledger acceptance

Each query names its observation contract in the envelope. The chain query
admits only a proper arc. A source outside that shape is invalid, including
the full atom set and a non-contiguous set; it is not an unregistered arc.
Endpoint lookup admits only a literal placement with unique in-range sites,
nonempty packets, and atoms that are disjoint and exhaustive. Failure of
that check is invalid input, not a cardinality defect and not non-membership.
Fibre membership is an exact yes or no for a supplied placement that has
already passed its contract check. Endpoint results report the fibre
cardinality they actually enumerated or the theorem instance they
instantiated. A resource stop remains `UNRESOLVED_LIMIT`.

## Case 3 — Two-Ring Cost Comparator

Papers XLVI and XLVII supply a second machine: two directed rings, independent
rotations, adjacent fusion, and one guarded whole-packet transfer. This case
is a three-level cost comparator, not an instance oracle for the global
history premium. The admitted checks name the unordered partition, the
literal placement, and the complete log as separate targets, and they name
the evidence source of each returned cost. A shorter construction or a
measured hot path is not part of this acceptance.

For an unordered partition `π`, a literal endpoint `Q`, and a complete event
log `H`, the comparator reports the applicable relation among

```text
ℓ_n(π) ≤ d_n(Q) ≤ λ_n(H,Q)
```

together with the scope of each number: theorem instance, finite exhaustive
shortest-path value, or proved bound. The same unordered partition does not
determine the literal placement cost, and the literal placement cost does not
determine the history-preserving cost.

The global extremum

```text
J_n = 5\binom{n}{2} + K_n - n + 2
```

is an upper bound and the value of the proved extremal family. It does not
compute the exact history premium of an arbitrary `(H,Q)`. An exact value for
a concrete input requires a dedicated optimality theorem or a complete
shortest-path search on a declared small domain. Search incompleteness is a
resource or scope stop, not a lower-cost witness.

Resource optimization, including shorter constructions and measured hot paths,
starts only after this comparator can say which layer and which proof scope
produced each number.

### Comparator acceptance

Fixtures include one partition-only query, one literal endpoint whose
placement cost differs from that partition cost, and one complete log whose
history-preserving cost is higher still. At least one fixture is an extremal
`J_n` witness, labelled as extremal rather than as a generic evaluator. No
fixture claims that every `(H,Q)` has been priced by `J_n`.

## Nonclaims

- Q2 is not rewritten, and its statuses are not extended to mean theorem
  acceptance.
- `6n-10` is not a universal distinguishing bound.
- Growth base `9/2` is not identity of prefix and complete-summary observers.
- Selected absorption chains are not complete fusion logs.
- Zero all-right surplus is not unique shortest implementation of every ledger.
- `J_n` is not the exact premium of every observation.
- Coordinate tracking, CRDT convergence, replica join, and distributed merge
  are outside these three acceptances.
- A passing case is not an SOF report, a new carrier, or evidence that a
  production system is faster.

The successor experiment is
`docs/internal/OBSERVATION_OBLIGATION_PLAN_V0.md`. It asks which validation
work can be omitted while a declared observation stays intact. It does not
reopen these three acceptances, and it does not import P-01 or P-02.
