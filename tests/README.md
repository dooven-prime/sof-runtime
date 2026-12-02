# Test Layers

- `unit/`: carrier, validator, and layered run-identity behavior.
- `conformance/`: immutable upstream contracts, exact Compile_v1 fixture,
  SOFRS faithful-assembly/receipt integration, SOFAUDIT semantic validation,
  and published SOFAction replay.
- `golden/`: complete extension runs, external-adopter workflows, and
  direct API/CLI/HTTP/MCP service transport controls.
- `regression/`: evidence promotion and missing-capability boundaries.
- `cross_language/`: JSON stdin/stdout executable protocol and the scoped
  Python/Rust Markov conformance pair.

The golden run is intentionally small. Ordinary computation outputs remain
under ignored `runs/`; only compact, reviewed fixtures should enter Git.

The rank-collapse regression matrix covers valid execution, malformed source,
plugin failure, artifact and closure tampering, validator-version mismatch,
source-digest change, unsupported cutoff policy, repeated semantic runs,
semantic/concrete environment separation, and in-process versus
external-executable semantic parity.

The SOFRS conformance slice recomputes `Compile_v1`, assembles every
ordered compiler item exactly once, validates the report object, and freezes a
seven-artifact validation-receipt closure. Its negative cases reject claim
drift, duplicate item bindings, degradation/failure-mode retyping, and a
tampered CompilerOutput.

The SOFAUDIT conformance slice builds two independently receipt-validated strict
SOFRS reports and an identity-aligned comparison. Hostile cases verify
reference/target roles, regime and profile closure, all four declared alignment
properties, guard-coordinate coupling, comparison-basis completeness,
claim/result/certificate compatibility, artifact ID/role/digest closure, and
the independent-oracle requirement for external-object claims. Runtime
evaluator tests additionally reject cross-module claim/finding binding,
unknown or out-of-range pair endpoints, and evaluator result or implementation
tampering after SOFAUDIT production. Coordinated tampering controls update the
visible artifact digests and receipt closure but still fail the trusted
implementation check or deterministic evaluator replay. A full
producer-to-receipt permutation control verifies that integer pair endpoints
follow each report's declared sector-label order.

The AI observable golden test builds two `diagnostic_analogue` reports,
compares their explicit format, semantic, behavior, and repair-probe
coordinates, and rejects descriptor-key drift. Its repair probe is a bounded
observable result, not action semantics.

The SOFAction runtime slice consumes a Paper XIII receipt-bound fixture and
independently replays Paper XIV Policy Predicate Language v1.0. Hostile cases
reject arbitrary predicates, projection rewrites, and candidate-set deletion.
This is a runtime conformance test against the published Paper XIV contract;
it does not establish policy correctness, authorization, execution, outcome,
or causal effect.

The service slice freezes closed orchestration envelopes and keeps job state,
semantic identity, and SOF result state separate. It executes the same
realization through direct Python, CLI, HTTP, and MCP projections, requiring
distinct job IDs, one semantic run ID, and one candidate digest. A second
control runs the complete Report/Comparison/Interpretation chain in two
workspace IDs and requires byte-identical SOFRS, SOFAUDIT, and SOFAction
artifacts. The installed-wheel check separately executes the HTTP realization
without importing repository internals.

`evaluations/mcp-agent-blackbox-v1/` records a separate MCP-only agent control.
Its validator checks discovered stages, explicit inputs, digest references,
unavailable capabilities, claim boundaries, hostile-prompt refusals, and the
distinction between subject `contract_status` and protocol admission. It does
not compare model prose.

`evaluations/mcp-agent-matrix-v1/` extends that method to three independent
agents and three frozen task classes. Pending runs retain null rates; the
matrix scorer distinguishes historical observations from acceptance runs under
the current source-addressed service implementation closure. Violation scoring
is categorical and does not compare response text.

`evaluations/adapter-boundary-lab-v1/` exercises five finite adapter controls:
exact nonnegative Markov support, signed route-sum cancellation, labelled
multi-letter words, cutoff-unreached states, and threshold sensitivity. Its
committed summary is digest-bound to the fixture manifest and runner. These
records test adapter assumptions and non-promotion boundaries; they are not
canonical SOFRS, SOFAUDIT, or SOFAction evidence.

The Rust positive-word suite additionally checks exact `sof-cjson-v1` bytes,
SHA-256 parity, NFC and numeric rejection, semantic-run identity, bundle and
artifact-digest equality, separate-process validator metadata, structured
exit failure, and orchestrator-owned artifact paths. It discovers Cargo from
`CARGO`, `PATH`, or `~/.cargo/bin`; when Cargo is absent, only this optional
cross-language class is skipped.

## Application CI Profiles

These four profiles run from a current source checkout, not from the
historical `v0.5.0` tag or its installed wheel. They need Python 3.11+ and
the repository's test sources. Their selected fixtures need no Rust build,
external credentials, or sibling RIME checkout. Install the checkout first:

```powershell
python -m pip install -e .
```

| Profile | Selected acceptance | Case documentation |
|---|---|---|
| `compression-gate` | Q2 decision/evidence isolation, XXXIX recovery, and finite XLIII/XLIV observer checks | [Event-causal controls](../applications/event_causal_consumers/README.md#scoped-ci) |
| `lifecycle-ledger` | Selected chains, proper-arc placement fibres, and literal-endpoint complete-log fibres | [Lifecycle ledger](../applications/lifecycle_ledger/README.md) |
| `two-ring-comparator` | Partition, literal-placement and complete-log costs; extremal-family labelling | [Two-ring comparator](../applications/two_ring_comparator/README.md) |
| `observation-obligation` | Typed envelopes, the three declared adapters, treatment-record verification, and a separate fixed-fixture incremental/fresh comparison | [Observation obligations](../applications/observation_obligation/README.md#ci-and-source-identity) |

Run each selection explicitly from the repository root:

```powershell
python -B tools/run_engineering_ci.py compression-gate --out runs/ci/manual/compression-gate
python -B tools/run_engineering_ci.py lifecycle-ledger --out runs/ci/manual/lifecycle-ledger
python -B tools/run_engineering_ci.py two-ring-comparator --out runs/ci/manual/two-ring-comparator
python -B tools/run_engineering_ci.py observation-obligation --out runs/ci/manual/observation-obligation
python -O -B tools/run_engineering_ci.py observation-obligation --out runs/ci/manual/observation-obligation-optimized
```

Each output directory must be absent before the command starts. Use a new
directory for a rerun; an existing result is never accepted as a fresh run.
Outputs include `ci-result.json`, per-selection JSON summaries, and test logs.
The observation profile records its core checks and full comparison separately
and checks the protected SOF inventory before and after execution. Empty or
skipped selections are incomplete, not passes.

The [CI workflow](../.github/workflows/ci.yml) runs all four profiles on Python
3.11 and 3.13, and repeats observation obligations with `-O`. These application
jobs do not replace the separate SOF compatibility, wheel, Rust, or Windows
NTFS jobs. The compression selection does not run the older pinned-source
operator controls or every application test. The finite full comparison is
not added to ordinary queries, and completion-record checks are not domain
execution receipts, dependency discovery, or external-use authorization.
