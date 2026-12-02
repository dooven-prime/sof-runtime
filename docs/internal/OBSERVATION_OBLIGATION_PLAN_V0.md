# Observation Obligation Plan v0

2026-12-01. **Internal experiment plan, not a release, not a SOF contract, and
not a package-version change.** sof-runtime stays `0.5.0`. The three merged
application cases stay outside the wheel. P-01 and P-02 stay frozen and are
not runtime dependencies of this experiment. No object, schema, or source
file is imported from either prototype. Their completion status is not
rewritten here.

The call-path facts below come from reading the merged sources. They are not
a re-executed acceptance.

## What This Experiment Asks

Paper XL asks which state distinctions can be deleted while a declared
consumer stays intact. This experiment asks which validation work can be
omitted while a declared observation stays intact. The shared shape is

```text
less internal work + the same declared external observation + a checkable sufficiency record
```

That is a methodological correspondence. It does not extend a Paper XL
theorem to an arbitrary build system.

The useful result is a small mechanism that can say when to redo, when to
revalidate, and when to do neither. It is not another runtime and not a
larger verification platform.

The core rule of the whole experiment is: first establish which work can be
omitted, and only then decide how to perform the remaining work faster.
Saving work is not a reason to weaken the declared evidence standard, and a
new mathematical result is not a reason to repeat every validation.

```text
less internal structure or work
  + the same external promise
  + a checkable sufficiency record
```

## Negative Boundaries Taken From The Frozen Prototypes

P-01 may skip a producer call on a selective branch. Its certification path
still runs a full compilation oracle. A selective call count is not an
end-to-end speedup.

P-02 already separates three identities, classifies a closure delta, and
disposes of a result in four states. Its own review leaves reachable-closure
extraction, observation-receipt binding, and a forced verify-then-apply
sequence partial. Those gaps stay in P-02. This plan extracts the rule and
does not finish that prototype.

Two consequences follow:

- An incremental path and a full-comparison path are recorded separately.
  The full comparison checks declared fixtures. It is not a step of every
  ordinary query. Dropping it later requires its own verification contract.
- The public path is one sequence. A caller-obeyed order is not the
  contract.

```text
admit
  -> verify prior record and current closure
  -> derive treatment
  -> execute the required work within budget
  -> verify the resulting evidence
  -> project
```

The checker recomputes identities, closure differences, and the treatment
basis. It does not trust a stored `Reuse`, `Revalidate`, or success word.
Recomputing a digest shows that a record matches its inputs. It does not
show that every dependency was captured. Version 0 of this experiment is
limited to the declared and checked dependency domains of the three merged
cases.

## Local Invariant

Let `g` be the generation process, `v` the evidence process, and `Pi_N` the
normative-result projection. For a fixed query contract, fixed generation
dependencies, and a completed generation result:

```text
Pi_N(run(g, v1, x)) = Pi_N(run(g, v2, x))
```

`v1` and `v2` include normal return, a raised evidence exception, a resource
stop, and a failed check. The full outputs need not be equal. An evidence
change must not rewrite a normative decision that has already completed.

Control-flow separation is required. A field that says "validation" is not
enough. The same source file may be generation for one observation contract
and validation for another. `G = G(C)` and `V = V(C)` are closures of a
concrete contract `C`, not two permanent file lists for the repository.

Keeping a completed decision is a historical fact. It does not grant that
decision current-use status under the evidence contract. Current use
requires the verification state that the contract names. An unfinished
evidence stage stays unfinished. Only a finished check that finds a definite
mismatch is an evidence defect.

## Four Slots

The working name is `ObservationObligation`. The outer record has four slots.
It does not read machine-internal state, and it does not unify the three
mathematical meanings.

| Slot | Obligation |
|---|---|
| Admission | Contract, types, and applicable domain |
| Budget | Bounded execution and an explicit unfinished state |
| Evidence | Result identity, sources, and the verification scope |
| Projection | Only the fields the contract promises |

`PASS_EXACT`, `REGISTERED`, and `NOT_PRICED` remain domain statuses. The
outer layer reports whether admission succeeded, whether execution finished
inside the budget, whether the evidence was recomputed, and whether the
projection matches the contract. A completed query may be `NOT_PRICED` and
still contain no exact cost.

## Triple Identity

`H` is a typed, versioned canonical digest. It is not a test of mathematical
semantic equivalence. For observation contract `C`, normalized query `x`,
generation closure `G`, validation closure `V`, and normative result `y`:

```text
I_semantic = H(C, x)
I_closure  = H(G, V)
I_result   = H(I_semantic, y)
```

| Identity | Question | Excluded |
|---|---|---|
| `semantic_input_id` | What is being asked? | Job id, workspace, transport |
| `execution_closure_id` | Which generation and validation dependencies were used? | Local absolute paths, output directory |
| `normative_result_id` | What did this obligation actually return? | Log timestamps, run numbers, seal time |

`G` and `V` keep their own digests. They are not extra top-level identities.
Execution-only budgets are outside `I_semantic` and inside the execution
record. A request digest used as a verifier's claim binding remains semantic
input: rejection verification retains the full replay request digest, even
when it covers resource declarations. A budget stop does not receive an
`I_result` that presents itself as a completed mathematical result.

A paper-version change that changes the observation contract opens a new
obligation. A bibliographic link or an archive-location correction does not
by itself change the mathematical semantics.

## Treatment

When the closure is complete, the prior record verifies, and the contract
is unchanged:

```text
Redo        if G_old != G_new
Revalidate  if G_old == G_new and V_old != V_new
Reuse       if G_old == G_new and V_old == V_new and prior evidence is completed
```

A change of contract or semantic input creates a new obligation. An
unconfirmed closure, an unverifiable prior record, an illegal current
declaration, unfinished prior evidence under an unchanged closure, or an
insufficient budget stays `UNRESOLVED`. The decider does not guess a
treatment. Unfinished prior evidence keeps the historical result identity
and ends this reusability decision as `prior-evidence-unfinished`.

The treatment plan and the completion result are different records.
`Revalidate` means verification must be run again. It does not mean that
verification succeeded. `Redo` means generation must be run again. It does
not issue a new normative result before generation finishes.

On the declared acceptance domain, the incremental normative result must
match a fresh normative generation, and it must meet the evidence conditions
of the current validation closure:

```text
A_C(x; G, V, prior) = F_C(x; G)
```

| Treatment | Normative result identity | Work |
|---|---|---|
| Reuse | Kept | Check the stored record and the current closure |
| Revalidate | Kept | Run the required validation again |
| Redo | Recomputed; the digest may still match | Generate again, then validate |
| New obligation | New semantic identity | Run the new contract on its own |

`Redo` does not imply that `normative_result_id` changes. A changed
generation process can return the same normative result. The result digest
then stays the same and the closure digest changes. That separates a change
in the result from a change in the method that produced it.

If a component cannot yet be split safely, it is included in both closures
that it can affect. An extra execution is preferred to a wrong reuse.

## Declared Roles For The First Three Contracts

These roles are the current reading of the merged call graph. They are the
declarations that fault injection must confirm or reject.

| Component | Role relative to a contract |
|---|---|
| `q2/engine.py` | Decision generation and the outer control flow of `check()` |
| `q2/certificate.py` | Mixed control dependency of the Q2 decision obligation until isolation holds; only then a validation dependency of that obligation |
| `q2/replay.py` | Generation process of the separate rejection-verification obligation |
| `lifecycle_ledger/machine.py` | Mathematical execution dependency |
| `lifecycle_ledger/ledger.py` | Mixed admission, query, and envelope dependency |
| `two_ring_comparator/evidence.py` | Generation dependency of the cost result |

`audit_lengths()` may be validation for the original Q2 decision and
generation for a verification query whose normative result includes the
length-audit conclusion. The file name does not assign the layer.

### `certificate.py` Control Edges

`decide()` does not import `certificate.py`. After generation, recovery, and
the XLIII/XLIV observations, `check()` freezes the normative result and calls
`bind_evidence`. Evidence is built by `evidence_for` on an independent copy.
On a normal return the copy's evidence record is merged; the caller's
normative fields are a separate copy. `Q2_DECISION_FILES` still omits
`certificate.py`.

`replay.py` still calls `audit_lengths()` before it returns
`VALID_REJECTION_WITNESS`. That remains a separate observation obligation.
`audit_lengths()` there is not reclassified by this step.

Local `test_gate`, `test_xl43`, `test_xl44`, and `test_q2` cover the fault
matrix below, including a partial write before the exception. One
pre-existing optional frozen-source differential stayed skipped. This is not
a CI rerun. Passing the matrix does not yet admit "edit `certificate.py`,
then revalidate"; that fixture waits until the obligation envelope can name
`G(C)` and `V(C)`.

## Step 01 Fault Matrix

The first acceptance is control-flow isolation of `certificate.py`. After
isolation, with the query contract, generation dependencies, and completed
generation result held fixed:

| Injected change | Normative decision | Evidence result |
|---|---|---|
| Evidence serialization changes | Unchanged | Sealed again |
| Length-audit formula changes | Unchanged | Audited again |
| `audit_lengths()` raises `InputError` | Completed `FAIL_*` unchanged | Evidence stage failed |
| `seal()` raises `KeyError` | Unchanged | Evidence unfinished |
| `seal()` raises `OSError` | Unchanged | Seal unfinished |
| Evidence-stage budget stop | Unchanged | `UNRESOLVED` |
| Decision-stage budget stop | No completed normative result | `UNRESOLVED` |

An arbitrary evidence exception is not an evidence mismatch. The rejection
verifier in `replay.py` is a separate observation obligation. Its use of
`audit_lengths()` is classified against that contract, not against the
original Q2 decision.

Three control-flow details belong to the same matrix. They do not add an
architecture layer.

| Detail | Required property |
|---|---|
| Exception after a partial write | If evidence handling mutates its working object and then raises, the normative result is still the frozen one |
| Budget boundary | Validation budget exhausted after generation finished: keep the completed result and mark evidence `UNRESOLVED`. Generation not finished: do not issue a completed result identity |
| Use versus retention | The original decision may remain. An unfinished evidence stage does not receive the current-use qualification the contract requires |

Catching `seal()` inside `try/except` does not meet the first detail. A
mutable object can already have been changed. The ownership order is:

```text
generation finishes
  -> freeze the normative result
  -> build evidence on an independent copy
  -> merge only the projection the contract allows
```

`current_use` is false when the evidence stage did not finish, and when the
run has no completed normative decision. A finished length audit that reports
`CERTIFICATE_LENGTH_DEFECT` stays a completed evidence record; the defect
remains in the certificate and does not replace the decision. In particular,
`current_use` stays true for that finished defect. It records local
completion of this evidence contract, not an external mathematical
authorization.

Step 02 keeps those meanings apart. The envelope in
`applications/observation_obligation/` stores `local_evidence_completion` as a
reported flag and sets `external_use_qualification` to `not_granted`. It does
not copy `current_use` into that qualification. The normative result `y` is
the projection named by one observation contract. A Q2 decision projection
and an XXXIX recovery projection are different contracts, so a change in only
one of them changes only that contract's `I_result`. `G(C)` and `V(C)` are
the closures the contract declares to the envelope. The envelope does not
classify files, cache a result, or choose reuse, revalidation, or redo.

`verify_identities` recomputes only `I_semantic`, `I_closure`, and
`I_result` from `inputs`. It does not read the external slots. The consumer
check is `verify_envelope`: the stored identities must match those inputs,
and the delivered projection must be that same `y`:

```text
Pi_external = Pi_C(y)
```

Unfinished generation cannot carry `normative_result_id`. Finished
generation keeps that identity and the contract projection even when the
evidence stage did not finish. Evidence completion restricts current use; it
does not delete the historical result. The projection's keys must be exactly
`normative_fields`, and comparison is typed, so bool, int, and float stay
distinct. `generation_id` and `validation_id` are recomputed from the
declared nodes. `external_use_qualification` stays `not_granted` on both the
envelope and the evidence slot, `profile` must be the current version, and
`treatment` must be empty. A budget value such as `max_seconds` is checked
with the execution record, not with the float-free identity encoding. A
malformed slot shape returns a failed check. It does not raise.
Passing `verify_envelope` is internal recomputability of one record. It does
not prove that the source is authentic, that the dependency closure is
complete, or that external use is granted. `inputs.projection` and
`slots.projection` are separate copies.

## Order

| Step | Delivery | Stays out |
|---|---|---|
| 01 | Control-flow isolation. A completed normative decision survives evidence exceptions, resource stops, and failed checks | No new obligation package yet |
| 02 | Obligation envelope: four slots, three identities, and an independent recomputation of those identities | No cache, no incremental treatment, and no shared mathematical executor |
| 03 | Three adapters in `applications/observation_obligation/adapters/`. Each query declares its entry, normative projection, `G(C)`, and `V(C)` | No unified domain status, cache, or incremental treatment |
| 04 | `treatment.py` plans `Reuse`, `Revalidate`, `Redo`, `NewObligation`, or `UNRESOLVED` from a verified prior record and a currently admitted declaration. Unfinished prior evidence is not `Reuse`. A completion status word is not evidence that work ran | No dependency discovery, cache, or claim that selective work is faster |
| 05 | `test_full_comparison.py`: finite incremental/fresh comparison on fixed fixtures, plus the fault-propagation cases | No per-query full oracle or execution-receipt acceptance |

Step 05's fixtures and command are documented in the observation-obligation
README. Fresh means invoking the existing domain entry again, not relabelling
the retained projection. Prior-closure variants are declared fixture controls,
not attestations of historical source execution. Local callback counters
remain fixture observations. Completion-record consistency does not prove
that a named domain function actually ran; verifiable execution receipts
belong to a later, independent acceptance and are not supplied by this layer.

## Source Milestone Closeout

The `observation-obligation` CI profile retains separate core and finite
comparison results and runs in normal and optimized Python modes. Skipped
or empty selections are incomplete. The source milestone is the annotated
`observation-obligation-v0` tag, issued after clean-checkout acceptance and
PR checks. This does not change software version 0.5.0, publish a new wheel,
move a historical tag, or complete the historical GitHub Release page.
Verifiable domain-execution receipts remain a separate future acceptance.

## Nonclaims

- P-01 and P-02 are not imported, extended, or marked complete.
- sof-runtime is not bumped past `0.5.0`, and the applications are not moved
  into the wheel.
- No cross-repository runtime dependency is added.
- Selective work is not an end-to-end speedup.
- A recomputed digest is not proof that the dependency domain is complete.
- Equal normative result identities are not equal generation methods.
- A retained completed decision is not current-use authorization.
- This correspondence does not transfer Paper XL to a general build system.
