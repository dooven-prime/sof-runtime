# Observation Obligation Envelope

Internal observation-obligation experiment. This directory is not part of
the `sof-runtime` wheel.

`issue` builds four slots and three identities for one declared observation
contract:

```text
I_semantic = H(C, x)
I_closure  = H(G, V)
I_result   = H(I_semantic, y)
```

`y` is the normative field list on that contract. `G` and `V` are the node
lists the caller declares. The envelope does not classify files, read a
machine, cache an answer, or emit reuse, revalidation, or redo.

`local_evidence_completion` stores a reported flag such as the compression
gate's `current_use`. `external_use_qualification` stays `not_granted`.
A finished length defect can leave the local flag true; that is not a
mathematical authorization. Unfinished generation does not receive
`normative_result_id`. Unfinished evidence keeps a finished generation's
result and withholds current use. A fractional budget such as
`max_seconds` stays in the execution record.

Job, workspace, transport, output path, run number, seal time, and absolute
paths are excluded from the hashed inputs. A citation or archive location
stored on the admission slot is not an identity input.

`verify_identities` recomputes the three digests from `inputs` only. It does
not read the external slots. `verify_envelope` is the consumer check:

```text
Pi_external = Pi_C(y)
```

The delivered projection, admission identity, unfinished-result rule,
`not_granted` qualification, and profile must agree with the recomputed
record. `generation_id` and `validation_id` are recomputed from the declared
nodes. A completed obligation must carry its projection and result identity,
and that projection's fields must be exactly `normative_fields`. This
profile rejects a non-empty `treatment`. A malformed record fails the check
and does not raise. Passing `verify_envelope` does not prove source
authenticity, closure completeness, or external use. `inputs.projection`
and `slots.projection` are separate copies.

## Adapters

Step 03 adds three adapters under `adapters/`. Each one calls its existing
case entry and declares `G(C)` and `V(C)` for that contract. They do not
share a mathematical executor, rewrite `PASS_EXACT`, `REGISTERED`, or
`NOT_PRICED`, or choose reuse, revalidation, or redo.

The compression adapter separates the Q2 decision, XXXIX recovery, an XLIII
or XLIV record when that record is present, and rejection replay. The ledger
adapter uses one contract per query kind. `ledger.py` is in both closures.
The two-ring adapter uses one contract per cost target. A finished
`NOT_PRICED` result has a normative identity and still has
`external_use_qualification = not_granted`.

Q2's decision query excludes execution budgets. Rejection verification also
binds the full request digest checked by replay, including its resource
declaration. Changing those resources therefore creates a new rejection
obligation; fractional limits enter this binding through the digest, not as
floating-point values in the identity payload.

## Treatment

Step 04 is `treatment.py`, profile `observation-obligation-treatment-v0`.
`decide` recomputes the plan from a verified prior envelope and a current
declaration admitted by the same contract and closure rules as `issue`.
An unchanged closure reuses a result only when prior evidence is completed.
Otherwise the historical result identity is kept and the decision is
`prior-evidence-unfinished`. `apply` records a separate completion.
`validated` and `checked` are status words, not evidence that a function
ran. Completion statuses must agree with the recomputed action, and work
flags must be strict booleans. `envelope_checks` counts admission checks of
the prior envelope; it is not a count of domain validation or returned
evidence checks.

For `Revalidate`, `validate()` must return a v0 envelope for the current
question and both current closures, with completed evidence and the retained
normative result identity. `apply` keeps it as `validation_evidence` for the
checker. Returning only `{"completed": true}` leaves the revalidation
unresolved. A `Redo` generation envelope must also match the current question
and both closures and have finished generation. Its evidence may remain
unfinished without deleting that historical result. `result_id_unchanged`
is recomputed and is present only for a generated result.

These checks establish record consistency, not execution attestation or
external use. Declared execution failures become `unresolved` and name the
stage. The identity envelope still rejects a `treatment` field. Declared
node digests are not a discovery of every dependency. Step 05's full
comparison remains separate and is not run by this path.

## Finite Full Comparison

Step 05 is `test_full_comparison.py`, not an extra stage of an ordinary
query. Its 11 fixed fixtures cover Q2 pass/read/guard/successor results, the
three ledger queries, and partition, literal-placement, complete-log, and
unpriced two-ring targets. Each fixture's fresh path invokes the existing
domain entry again; it does not copy the incremental projection.

Reuse and declared-generation-delta cases cover all 11 fixtures. The four
Q2 fixtures also exercise validation-only treatment: the evidence builder
runs again while the Q2 decider is prohibited. These are 26 normal finite
comparisons. Mixed ledger and two-ring dependencies stay generation changes,
not validation-only changes. Prior-closure variants are explicit fixture
declarations, not claims that an older source version was executed.

The acceptance also injects evidence exceptions, resource stops, and a
finished length defect. A self-consistent but wrong history must fail the
fresh comparison. Different contracts cannot be compared as the same
question, and two absent result identities are not an exact match. An
unfinished evidence stage preserves history without completing acceptance.

Run this separate acceptance from the repository root:

```powershell
python -B -m unittest discover -s applications/observation_obligation -p test_full_comparison.py -v
```

The counters are observations of the local fixture harness, not portable
execution receipts, a proof that a named domain function ran elsewhere, or
an end-to-end speedup measurement. `verify_treatment` still proves record
consistency only. Verifiable execution receipts require their own later
acceptance; Step 05 does not implement that layer or grant external use.

## CI and Source Identity

The separate `observation-obligation` CI job runs on Python 3.11 and 3.13,
both normally and with `-O`. Core checks and the finite full comparison have
separate test logs and JSON results. A failed, skipped, or empty selection
cannot pass. The protected SOF source inventory is checked before and after
this profile. CI output is generated under `runs/ci/` and is not a committed
execution receipt.

See the [application CI guide](../../tests/README.md#application-ci-profiles)
for prerequisites and the other three selections. Every `--out` directory
must be new; use a fresh path when repeating a command.

```powershell
python -B tools/run_engineering_ci.py observation-obligation --out runs/ci/obligation-normal
python -O -B tools/run_engineering_ci.py observation-obligation --out runs/ci/obligation-optimized
```

The annotated [observation-obligation-v0 source tag](https://github.com/dooven-prime/sof-runtime/tree/observation-obligation-v0)
identifies this source-only experimental milestone. Resolve its exact commit
with `git rev-parse 'observation-obligation-v0^{commit}'`. Its scope is the
Q2 evidence isolation, this directory, the internal plans, and the associated
CI checks, against the unchanged `sof-runtime` 0.5.0 software baseline. It is
not a package release, a public runtime workflow, or an execution-receipt
acceptance. The software's `v0.5.0` tag and citation identity remain separate.
