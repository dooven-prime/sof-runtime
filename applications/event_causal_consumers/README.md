# Event-Causal Q2 and Forward-Operator Controls

**Implementation status:** `SYNTAX_WIDE_Q2_IMPLEMENTED`, 2026-10-20.
**Research status:** research implementation of the declared consumer grammar,
with a paper-owned candidate snapshot binding. No SOF compiler/Registry
promotion or SOFRS adapter is claimed.
**Execution status:** Python 3.11+ standard library. Q2 itself needs no Git,
network, forest/UFE implementation, or installed SOF runtime. The frozen-source
differential tests and older controls accept either pinned Git inputs or the
explicit offline blobs included in the Paper XL source snapshot.
**Paper evidence:** only the source snapshot and bounded records explicitly
bound by RIME `experiments/paper40/`. Directory membership alone is not
evidence. This is neither independent validation nor a machine proof.

The canonical mathematical manuscript is `papers/paper40/Paper XL.md` in the
sibling RIME repository. The earlier unnumbered `event_causal_consumers` notes
remain unpublished writing and implementation provenance. Opening the numbered
draft does not publish this local implementation or change `ECC_SYN_V1`.
This directory adds no compiler rule, runtime schema, CLI/API registration,
report capability, or scientific claim status.

## Standalone Evidence Snapshot

`SNAPSHOT_README.md` and `run_evidence.py` are the portable snapshot entry.
The paper-owned exporter includes the selected sources, both MIT notices,
and three exact XXXIX release blobs. In the extracted archive,
`python -B run_evidence.py` runs all 30 application tests with no skips and
replays the bounded controls without Git, network or either checkout.
The source allowlist and archive hash are owned by RIME `experiments/paper40/`.
The archive is an evidence mirror; this directory remains the maintained code.
No public tag/DOI or verified download is implied by creating that candidate.

## Syntax-Wide Q2

`q2_cli.py` accepts JSON expressions, not Python callbacks. The complete local
language is documented in [Q2_LANGUAGE.md](Q2_LANGUAGE.md): all frozen sorts,
products, records, lists, Options, four causal reads, pure operations,
conditionals, and chronological left folds with lexical bindings. Reports,
guards, and q are statically checked before exploring any states, including
unexecuted branches and empty registered domains.

`q2/model.py` independently enumerates the current partition plus bounded
fusion-event list from the singleton seed to graph closure. No raw-word
length cutoff is used; history words are predecessor witnesses, never state
keys. On the exact generated causal image, `q2/engine.py` checks R, then G,
then T on commonly enabled commands. A rejection includes two actual words,
the same selected F, full causal reads, typed q/report values, guards, and
the two actual successors for T.

`q2/replay.py` separately reconstructs the selected origin and absorption
subsequence by streaming each witness word. It does not call the producer's
step, decoder, saturation, or decision functions, and trusts no state IDs.
It shares the declared record types, static checker, and value interpreter:
this is not an externally independent validation. Replaying two histories
certifies their separation, not the producer's full-domain completeness.

From the runtime repository root:

~~~powershell
$request = 'applications/event_causal_consumers/examples/origin_read_failure.json'
python -B applications/event_causal_consumers/q2_cli.py check $request |
    python -B applications/event_causal_consumers/q2_cli.py verify $request --result -
python -B -m unittest discover -s applications/event_causal_consumers -p test_q2.py -v
~~~

The pipeline sends the produced rejection JSON directly to the verifier;
no pre-existing `rejection.json` file is required.

`check` also attaches an Event-Causal Compression Gate v0 evidence envelope.
The Q2 status remains the decision. Evidence identities are separate: the
request SHA-256, the Q2 decision-source SHA-256, and the separate SHA-256
values of the XXXIX, XLIII, and XLIV adapters. Named citations identify
Paper XL, XXXIX, XLIII, and XLIV.
A citation names a frozen paper version and theorem contract. It is not a
digest of that paper and it is not a proof that the Python code matches it.

A pass binds the declared consumer to the Q2 causal summary. On a pass it
also replays the Paper XXXIX placed-fusion forest and placed forward UFE
along the generated log. `RECOVERED` means both representations reproduce
the selected origin, later absorptions, current carrier, and Carry/Absorb
continuations. It does not claim minimality or that the forest-to-Gamma
decoder is injective. `RECOVERY_DEFECT` means that completed check found an
inconsistency. A resource stop or an exception before the check finishes is
`UNRESOLVED`. Either one leaves `PASS_EXACT` in place. A rejection does not
receive this binding. A rejection records the failed field and compares the
two witness lengths with the conditional complete-log code-list bound
`B(n,m) = n^m * sum_{j=0}^{m-1} 3^(m*j)`. `WITHIN_CODE_LIST_BOUND` and
`CERTIFICATE_LENGTH_DEFECT` are certificate evidence. A length defect does
not replace `FAIL_READ`, `FAIL_GUARD`, or `FAIL_SUCCESSOR`, and this check
does not shorten the witness or treat the causal-summary count as the cover
size. Python correspondence with the Lean complete-log model is not
established. `verify` repeats the same length audit after replay and still
returns `VALID_REJECTION_WITNESS` when the histories separate.

When the request is the Paper XLIII model—at least three sites, the identity
singleton seed, `d(1)=0`, ports `(0,1)`, and selected pair `{0,1}`—a separate
future-event record is attached. Its key is `Sink`, `(Pre, P_x)`, or
`(Reg, P_x)` from Theorem 6.1. For `n=3,4,5` the finite check compares those
keys with the generated future-event congruence, checks that equal keys have
the same one-step output and quotient successor, and replays a distinguishing
word of length at most `6n-10` for every pair of distinct keys. That bound
belongs only to this observer and model. The all-`n` statement remains the
theorem. This record does not change `q` or the R/G/T status.

On that same fixed model, a Paper XLIV record adds a prefix depth `j` beside
the future-event key. For `j>=1`, `L_j` is `bot` before registration and,
after registration, the origin together with the first `j` selected
absorption records, marked short or saturated. Depth `j=0` is future-only:
its label does not retain the registration origin. Different labels are
separated by the current label report. Different future-event keys reuse a
replayed XLIII word. The finite class count is computed on the generated
domain. The growth base, the critical-window ratio, and the relative count
above `theta=1/3` are cited from Paper XLIV and are not read off that finite
count. This record does not change Q2, the XXXIX recovery, or the XLIII key.

The CLI is a local script, not an installed `sof` command. It reads JSON and
writes a decision to stdout; it does not create a report, receipt, or source
artifact. Either JSON input may use `-` for stdin, but not both simultaneously.
Input SHA-256 binds the complete supplied request, including resource policy;
it is not an implementation/proof digest or a promotion certificate.

Local statuses are `PASS_EXACT`, `FAIL_READ`, `FAIL_GUARD`, `FAIL_SUCCESSOR`,
`EMPTY_REGISTERED_DOMAIN`, `INVALID_INPUT`, and `UNRESOLVED_LIMIT`. Exit codes
are 0 for completed decisions (including mathematical rejections), 1 for
invalid input/witnesses, and 2 for resource limits. Time/step/AST/state limits
are cooperative safety bounds, not a word budget or complexity theorem.
An incomplete run issues no exact pass or rejection. Empty registration is
vacuous and does not supply a source or nonempty SOF.

The implementation handles finite well-typed expressions generically. Tests
exercise every constructor, primitive, and base sort on the existing control
environments; they do not exhaust all syntax trees or prove the implementation
correct. No new defect census was added. The optional differential test reads
only the pinned XXXIX inputs described below, not current checkout sources.

An initial Rust enumerator was built as a technical-feasibility prototype for
the fixed singleton-seed, `d(1)=0`, selected-`{0,1}` control family. It lives
under the runtime's
[`event-causal-q2-enumerator` crate](../../plugins/rust/event-causal-q2-enumerator/).
It is an application-specific prototype, not a `sof-runtime`
RunRequest plugin, canonical SOF carrier, or alternate Q2 decision backend.
Cross-language tests compare its exact log-state and Gamma counts with the
Python producer for
`n=3..6`; current Python decision and rejection-replay paths are unchanged.
This feasibility check is not a controlled performance benchmark or a paper
result.

Admission is relative to the supplied reports and command menu. On the same
three-point domain, the same q=(P,F) passes the packet-only consumer but fails
the origin-parent report. A single q preserving every read in the entire
language would have to be injective on the generated causal-summary image:
the four base reads already expose all of Gamma. This is not a claim that
the forest-to-Gamma decoder is injective or globally minimal.

## Scoped CI

From the repository root, run the current compression-gate selection with:

```powershell
python -B tools/run_engineering_ci.py compression-gate --out runs/ci/manual/compression-gate
```

This checks Q2 decision/evidence isolation, XXXIX recovery, and the finite
XLIII/XLIV observer controls. It excludes the older pinned-source operator
controls, the lifecycle ledger, and the two-ring comparator. The output
directory must be new. See the [application CI guide](../../tests/README.md#application-ci-profiles)
for prerequisites, results, and the separately selected observation-obligation
checks. These source-checkout tests are not part of the `v0.5.0` wheel.

## Historical Fixed-Control Scope

The runner saturates exactly three fixed environment/selected-event pairs:

| n | Defect | Seed | F |
|---|---|---|---|
| 2 | (0,0) | identity singleton seed | {0,1} |
| 3 | (0,2,0) | identity singleton seed | {0,1,2} |
| 4 | (0,0,1,2) | identity singleton seed | {0,1} |

Log states and forest states are explored separately to graph closure. Words
are predecessor witnesses, not saturation-key fields. The complete generated
decoder images must coincide. Semantic R/G/T tests run on the log-defined
causal image; operator tests construct partial basis columns on the generated
forest image. Positive controls additionally check every two-command product.
No floating-point matrices or tolerance-based equality is used.

A third comparison constructs a basis e_x-e_pivot for each candidate fiber's
zero-sum subspace and tests its invariance under every declared command and
report-value projector. Membership uses exact integer coefficient sums in
each fiber, not numerical rank. For the fixed four-point full-Gamma decoder,
60 fibers have size 1 and 12 have size 2, giving kernel dimension 12.
This is the kernel reformulation of the forward check, not a reducing-space
or star-closure claim.

Nine fixed report/state/command selections cover full Gamma, packet-only
consumers, the count-fold schema, and read/guard/successor failures. Negative
decisions are replayed from their actual history words. The displayed d/pd,
dd/pdd, and dp/dppd pairs are checked explicitly as well. A separate existing
seven-point invocation checks `dppd; ppd; p^5d` with F={3,5}: unrelated Carry
fusion must update every packet before the later selected Absorb.

The older `fixed_controls.py` runner uses explicitly coded fixed report/state functions. It
does **not** implement the typed consumer grammar, accept arbitrary user
callbacks as that grammar, or issue a syntax-wide Q2 admission certificate.
It remains a separate bounded operator/kernel control; it is not the
implementation behind the JSON engine.
There is no new defect census. The seven-point test is one continuation, not
an exhausted seven-point domain.

## Exact Source Input

`fixed_controls.py` reads only `contract.py`, `log_consumer.py`, and `forest.py`
from RIME content commit `b032b47ec47f28c8b2f65844abbe30dc3b38fef8`
(`paper39-v1.0`). Their exact blob SHA-256 values are pinned in the runner.
It loads the checked bytes in temporary module namespaces, restoring prior
module bindings afterwards; no source files or bytecode are materialized.
It never substitutes current checkout files or writes into the upstream
repository. The frozen
log and forest algorithms share record definitions; this comparison does
not manufacture an external independence claim.

Run from the SOF runtime repository root with an explicit upstream checkout:

~~~powershell
python -B applications/event_causal_consumers/fixed_controls.py --upstream-root ../rime-lite
$env:RIME_LITE_UPSTREAM = (Resolve-Path ../rime-lite).Path
python -B -m unittest discover -s applications/event_causal_consumers -p test_fixed_controls.py
~~~

The older runner writes JSON only to stdout. The Paper XL snapshot runner
also binds its output into the paper-owned bounded record; neither runner
creates a release receipt or public anchor.
An interrupted saturation returns `UNRESOLVED_LIMIT` and exit code 2, not an
exact pass or mathematical rejection. Missing Git blobs, digest drift,
invalid inputs, or mismatched implementations are errors. An empty registered
domain is not a supplied event or a nonempty SOF.

## Known Nonclaims

This is not an installed `ExpertAdapter`, canonical-compilable realization,
SOFRS report, Registry finding, or extension admission. No automatic report,
comparison, epistemic activation, action authorization, or source mutation
is performed. L_q is a forward quotient map, not a Paper VIII strict SOF
morphism. Adjoint, star-closure, spectral, and Lie/Hall preservation are not
inferred. Neither the controls nor the source model supplies old B0, typed
transfer, POS, or a reset bound.
