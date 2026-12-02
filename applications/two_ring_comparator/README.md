# Two-ring cost comparator

This case prices three targets on the guarded two-ring machine. It does not
search for a shorter word, and it does not change the compression gate or
the lifecycle ledger.

| Target | What is retained | What is forgotten |
|---|---|---|
| Unordered partition | The set of packets | Sites, layers, and the event log |
| Literal placement | Packets, sites, and layers | The event log |
| Complete log | Ordered fusions, whole-packet transfers, and one literal placement | Silent letters |

A number is returned only with its evidence source: a theorem instance, a
replayed witness, or a proved bound. A target with no admitted source is
`NOT_PRICED`. It does not inherit a number from another layer.

The admitted finite checks are closed forms, replayed on the strict integers
`n=3` and `n=4`. A value such as `3.0` is `INVALID_INPUT` with reason
`domain`.

- The singleton partition costs 0. Paper XLVI, Theorem 6.2, prices the
  literal endpoint \(Q_n\) at \(n(n-1)\). For `n=3` those values are 0 and 6.
- Paper XLVII, Lemma 4.2, prices the one-block partition at \(2n-3\).
  A replayed word places that packet on the upper ring. Its length bounds
  the literal cost and is not a shortest-path result.
- The delayed log of equation (4.3), for the permutation named in Lemma 4.1,
  has history cost \(\kappa_n(z)+5\binom n2+q\). \(\kappa_n(z)\) is not
  evaluated. The resulting lower bound is higher than the literal witness.

`5\binom n2+K_n-n+2` is the extremal family. `K_n` is not evaluated, and the
expression is not applied to a supplied observation. The exploratory
extraction notes on scan ledgers, residue cuts, pair schedules, and lift
cost remain outside this case. They do not replace `K_n` in equation (4.5).

A complete log may be empty. The seed observation, empty log plus the
singleton seed placement, is a legal target. In the current evidence set it
is `NOT_PRICED`. Packet atoms and fusion layer numbers must be strict
integers. A boolean, float, or string is `INVALID_INPUT` and cannot match
an admitted integer log.

From the repository root:

```powershell
python -B -m unittest discover -s applications/two_ring_comparator -p test_comparator.py
```

The corresponding scoped CI entry is:

```powershell
python -B tools/run_engineering_ci.py two-ring-comparator --out runs/ci/manual/two-ring-comparator
```

Use a new output directory. This selection does not run the compression gate
or lifecycle ledger. The [application CI guide](../../tests/README.md#application-ci-profiles)
describes prerequisites and result files. These are source-checkout checks,
not an installed `v0.5.0` workflow or a new shortest-path search.
