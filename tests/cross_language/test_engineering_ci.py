import unittest
from pathlib import Path
import tempfile
from unittest.mock import patch
from tools.run_engineering_ci import (
    COMPRESSION_GATE_ACCEPTED, COMPRESSION_GATE_EXCLUDED, COMPRESSION_GATE_MODULES,
    outcome, guard, fixture_temp_root,
)


class ReportingTests(unittest.TestCase):
    def test_skip_does_not_become_pass(self):
        class Skipped(unittest.TestCase):
            @unittest.skip("unsupported platform")
            def test_not_run(self): pass
        r = unittest.TestResult(); Skipped("test_not_run").run(r)
        self.assertEqual(outcome(r), "UNRESOLVED_COVERAGE")

    def test_empty_selection_does_not_become_pass(self):
        self.assertEqual(outcome(unittest.TestResult()), "UNRESOLVED_COVERAGE")

    def test_compression_gate_acceptance_stops_before_later_cases(self):
        self.assertEqual(COMPRESSION_GATE_ACCEPTED, ("1A-rgt-and-length", "1B-xxxix-recovery", "1C-xl43-future-quotient", "1D-xliv-prefix"))
        self.assertEqual(COMPRESSION_GATE_EXCLUDED, ("lifecycle-ledger", "two-ring-comparator"))
        self.assertNotIn("test_fixed_controls", COMPRESSION_GATE_MODULES)

    def test_lifecycle_ledger_is_a_separate_acceptance(self):
        from tools.run_engineering_ci import LIFECYCLE_LEDGER_ACCEPTED, LIFECYCLE_LEDGER_EXCLUDED
        self.assertEqual(LIFECYCLE_LEDGER_ACCEPTED, ("selected-absorption-chain", "proper-arc-placement-fibre", "literal-endpoint-complete-log-fibre"))
        self.assertEqual(LIFECYCLE_LEDGER_EXCLUDED, ("two-ring-comparator", "compression-gate"))

    def test_two_ring_comparator_names_layers_before_search(self):
        from tools.run_engineering_ci import TWO_RING_ACCEPTED, TWO_RING_EXCLUDED
        self.assertEqual(TWO_RING_ACCEPTED, ("unordered-partition", "literal-placement", "complete-log", "extremal-family-not-generic"))
        self.assertEqual(TWO_RING_EXCLUDED, ("compression-gate", "lifecycle-ledger"))

    def test_obligation_core_and_full_comparison_keep_separate_scopes(self):
        from tools.run_engineering_ci import (
            APPLICATION_PROFILES, OBLIGATION_CORE_MODULES, OBLIGATION_FULL_MODULES,
            OBLIGATION_EXCLUDED,
        )
        self.assertEqual(OBLIGATION_CORE_MODULES, ("test_envelope", "test_adapters", "test_treatment"))
        self.assertEqual(OBLIGATION_FULL_MODULES, ("test_full_comparison",))
        self.assertTrue(set(OBLIGATION_CORE_MODULES).isdisjoint(OBLIGATION_FULL_MODULES))
        self.assertIn("execution-receipts", OBLIGATION_EXCLUDED)
        self.assertNotIn("observation-obligation", APPLICATION_PROFILES)

    def test_obligation_acceptance_restores_import_path_on_failed_checks(self):
        import sys
        from tools.run_engineering_ci import observation_obligation, OBLIGATION_CORE_MODULES
        before = sys.path[:]
        with patch("tools.run_engineering_ci.test_suite", side_effect=RuntimeError("incomplete")) as run:
            with self.assertRaisesRegex(RuntimeError, "incomplete"):
                observation_obligation(Path("unused-output"))
        self.assertEqual(sys.path, before)
        self.assertEqual(run.call_count, 1)
        self.assertEqual(run.call_args.args[0], OBLIGATION_CORE_MODULES)

    def test_existing_protected_baseline_is_not_a_test_receipt(self):
        r = guard()
        self.assertEqual(r["status"], "MATCHED_PROTECTED_BYTES")
        self.assertFalse(r["historical_tests_reexecuted_by_this_check"])

    def test_stable_builder_does_not_implicitly_build_prototypes(self):
        from tools import build_rust_plugins as builder
        for args, expected in ((["builder"], 1), (["builder", "--engineering"], 3)):
            with self.subTest(args=args), patch("sys.argv", args), patch.object(builder, "find_cargo", return_value=Path("cargo")), patch.object(builder.subprocess, "run") as run:
                self.assertEqual(builder.main(), 0)
                self.assertEqual(run.call_count, expected)
                self.assertIn(str(builder.MANIFEST), run.call_args_list[0].args[0])


    def test_fixture_temp_root_is_scoped_and_restored_even_on_failure(self):
        with tempfile.TemporaryDirectory() as parent:
            previous = tempfile.tempdir
            with self.assertRaisesRegex(RuntimeError, "test interruption"):
                with fixture_temp_root(Path(parent)) as root:
                    self.assertEqual(root.parent, Path(parent).resolve())
                    self.assertEqual(Path(tempfile.gettempdir()), root)
                    with tempfile.TemporaryDirectory() as fixture:
                        self.assertEqual(Path(fixture).parent, root)
                    raise RuntimeError("test interruption")
            self.assertEqual(tempfile.tempdir, previous)
            self.assertFalse(root.exists())


if __name__ == "__main__": unittest.main()
