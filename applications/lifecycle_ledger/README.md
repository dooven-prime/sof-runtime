# Ring-object lifecycle ledger

This case answers three queries for one declared source on the fixed
circular rotation-and-adjacent-collapse action. It does not minimize a
predictive state, and it does not change the Event-Causal Compression Gate.

| Query | Contract | Result |
|---|---|---|
| `selected-chain` | Papers XLI and XLII | Registration origin and the complete selected absorption chain |
| `placement-fibre` | Proper-arc fibre | Exact membership and the enumerated fibre cardinality |
| `endpoint-log-fibre` | Paper XLV, Proposition 5.3 | The complete-log fibre, its cardinality, and the candidate histories |

`forget-log` shows one terminal placement attained by distinct complete logs,
then the placement left after the log is discarded. `all-right-surplus`
instantiates Paper XLV, Corollary 6.5 for complete log (6.1) and the full
packet at site `n-1`. Zero surplus selects the unique literal word for that
pair. The endpoint-only search is a different contract and does not inherit
that uniqueness.

A selected absorption chain is not returned as a complete-log fibre. A
resource stop is `UNRESOLVED_LIMIT` and does not answer membership. The
declared enumeration domain is `n=3,4`. These records are not SOF reports
and they state no throughput or compression-performance claim.

`selected-chain` admits only a proper arc, `2 <= r < n`. The full atom set
and a non-contiguous source are invalid inputs. They are not registered or
unregistered objects. Another source family needs its own observation
contract. `endpoint-log-fibre` checks site uniqueness, nonempty packets,
disjoint atoms, complete atom coverage, and the site range before looking
up a fibre. A placement that fails those checks is invalid. It is not a
cardinality defect, and it is not `NOT_MEMBER`.

From the repository root:

```powershell
python -B -m unittest discover -s applications/lifecycle_ledger -p test_ledger.py
```

The corresponding scoped CI entry is:

```powershell
python -B tools/run_engineering_ci.py lifecycle-ledger --out runs/ci/manual/lifecycle-ledger
```

Use a new output directory. This selection checks only the ledger; the
compression gate and two-ring comparator have separate profiles. The
[application CI guide](../../tests/README.md#application-ci-profiles) describes
prerequisites and result files. These are source-checkout checks, not an
installed `v0.5.0` workflow.
