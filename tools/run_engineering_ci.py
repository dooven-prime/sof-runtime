"""Explicit CI scopes; platform exclusions and skips never count as coverage."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"src"), str(ROOT)]

NTFS_MODULES = ("tests.cross_language.test_a0_inventory_shadow", "tests.cross_language.test_a0_malecns_cache_shadow")
LOCAL_ONLY = ["full-carrier benchmarks and source-bound archived Solana captures",
              "historical 43/27-case full acceptance closures and executable digests",
              "remaining prototype/kernel/controller suites outside this selected CI profile"]
COMPRESSION_GATE_MODULES = ("test_gate", "test_xl43", "test_xl44", "test_q2.DecisionTests", "test_q2.SyntaxTests", "test_q2.CLITests")
COMPRESSION_GATE_ACCEPTED = ("1A-rgt-and-length", "1B-xxxix-recovery", "1C-xl43-future-quotient", "1D-xliv-prefix")
COMPRESSION_GATE_EXCLUDED = ("lifecycle-ledger", "two-ring-comparator")
LIFECYCLE_LEDGER_MODULES = ("test_ledger",)
LIFECYCLE_LEDGER_ACCEPTED = ("selected-absorption-chain", "proper-arc-placement-fibre", "literal-endpoint-complete-log-fibre")
LIFECYCLE_LEDGER_EXCLUDED = ("two-ring-comparator", "compression-gate")
TWO_RING_MODULES = ("test_comparator",)
TWO_RING_ACCEPTED = ("unordered-partition", "literal-placement", "complete-log", "extremal-family-not-generic")
TWO_RING_EXCLUDED = ("compression-gate", "lifecycle-ledger")
OBLIGATION_CORE_MODULES = ("test_envelope", "test_adapters", "test_treatment")
OBLIGATION_FULL_MODULES = ("test_full_comparison",)
OBLIGATION_ACCEPTED = ("typed-envelope", "three-declared-adapters", "treatment-record-consistency", "fixed-fixture-fresh-comparison")
OBLIGATION_EXCLUDED = ("execution-receipts", "dependency-discovery", "external-use-qualification", "end-to-end-speedup")
APPLICATION_PROFILES = ("compression-gate", "lifecycle-ledger", "two-ring-comparator")


def command(out, name, argv, timeout=900):
    env = dict(os.environ); env.pop("PYTHONOPTIMIZE", None)
    env["PYTHONPATH"] = os.pathsep.join((str(ROOT/"src"), str(ROOT), env.get("PYTHONPATH", "")))
    env["PIP_FORCE_REINSTALL"] = "1"
    with (out/(name+".stdout.txt")).open("xb") as stdout, (out/(name+".stderr.txt")).open("xb") as stderr:
        subprocess.run(argv, cwd=ROOT, env=env, stdout=stdout, stderr=stderr, check=True, timeout=timeout)


def outcome(result):
    if not result.wasSuccessful(): return "FAILED"
    if result.skipped or result.testsRun == 0: return "UNRESOLVED_COVERAGE"
    return "PASS_SELECTED_CHECKS"


def compression_gate(out):
    """Accept the completed compression gate. Later cases are not this job."""
    app = ROOT / "applications" / "event_causal_consumers"
    saved = sys.path[:]
    sys.path.insert(0, str(app))
    try:
        loader = unittest.TestLoader()
        suite = unittest.TestSuite()
        for name in COMPRESSION_GATE_MODULES:
            suite.addTests(loader.loadTestsFromName(name))
        with (out / "compression-gate.unittest.log").open("x", encoding="utf-8") as handle:
            result = unittest.TextTestRunner(stream=handle, verbosity=2).run(suite)
    finally:
        sys.path[:] = saved
    record = {"status": outcome(result), "tests_run": result.testsRun,
              "modules": list(COMPRESSION_GATE_MODULES),
              "accepted_scope": list(COMPRESSION_GATE_ACCEPTED),
              "not_accepted_by_this_job": list(COMPRESSION_GATE_EXCLUDED),
              "skipped": [{"test": test.id(), "reason": reason, "status": "NOT_EXECUTED"}
                          for test, reason in result.skipped],
              "failures": [test.id() for test, _ in result.failures],
              "errors": [test.id() for test, _ in result.errors]}
    (out / "compression-gate.json").write_text(json.dumps(record, indent=2) + "\n")
    if record["status"] != "PASS_SELECTED_CHECKS":
        raise RuntimeError("compression-gate acceptance incomplete/failed")
    return record


def lifecycle_ledger(out):
    """Accept the three ledger queries. The compression gate and two-ring comparator are not this job."""
    app = ROOT / "applications" / "lifecycle_ledger"
    saved = sys.path[:]
    sys.path.insert(0, str(app))
    try:
        loader = unittest.TestLoader()
        suite = unittest.TestSuite()
        for name in LIFECYCLE_LEDGER_MODULES:
            suite.addTests(loader.loadTestsFromName(name))
        with (out / "lifecycle-ledger.unittest.log").open("x", encoding="utf-8") as handle:
            result = unittest.TextTestRunner(stream=handle, verbosity=2).run(suite)
    finally:
        sys.path[:] = saved
    record = {"status": outcome(result), "tests_run": result.testsRun,
              "modules": list(LIFECYCLE_LEDGER_MODULES),
              "accepted_scope": list(LIFECYCLE_LEDGER_ACCEPTED),
              "not_accepted_by_this_job": list(LIFECYCLE_LEDGER_EXCLUDED),
              "skipped": [{"test": test.id(), "reason": reason, "status": "NOT_EXECUTED"}
                          for test, reason in result.skipped],
              "failures": [test.id() for test, _ in result.failures],
              "errors": [test.id() for test, _ in result.errors]}
    (out / "lifecycle-ledger.json").write_text(json.dumps(record, indent=2) + "\n")
    if record["status"] != "PASS_SELECTED_CHECKS":
        raise RuntimeError("lifecycle-ledger acceptance incomplete/failed")
    return record


def two_ring_comparator(out):
    """Accept the three cost targets and the extremal-family label. No shortest-path search is this job."""
    app = ROOT / "applications" / "two_ring_comparator"
    saved = sys.path[:]
    sys.path.insert(0, str(app))
    try:
        loader = unittest.TestLoader()
        suite = unittest.TestSuite()
        for name in TWO_RING_MODULES:
            suite.addTests(loader.loadTestsFromName(name))
        with (out / "two-ring-comparator.unittest.log").open("x", encoding="utf-8") as handle:
            result = unittest.TextTestRunner(stream=handle, verbosity=2).run(suite)
    finally:
        sys.path[:] = saved
    record = {"status": outcome(result), "tests_run": result.testsRun,
              "modules": list(TWO_RING_MODULES),
              "accepted_scope": list(TWO_RING_ACCEPTED),
              "not_accepted_by_this_job": list(TWO_RING_EXCLUDED),
              "skipped": [{"test": test.id(), "reason": reason, "status": "NOT_EXECUTED"}
                          for test, reason in result.skipped],
              "failures": [test.id() for test, _ in result.failures],
              "errors": [test.id() for test, _ in result.errors]}
    (out / "two-ring-comparator.json").write_text(json.dumps(record, indent=2) + "\n")
    if record["status"] != "PASS_SELECTED_CHECKS":
        raise RuntimeError("two-ring-comparator acceptance incomplete/failed")
    return record


def test_suite(names, out, label):
    loader = unittest.TestLoader(); suite = unittest.TestSuite()
    for name in names: suite.addTests(loader.loadTestsFromName(name))
    with (out/(label+".unittest.log")).open("x", encoding="utf-8") as f:
        result = unittest.TextTestRunner(stream=f, verbosity=2).run(suite)
    record = {"status": outcome(result), "tests_run": result.testsRun,
              "skipped": [{"test": t.id(), "reason": r, "status": "NOT_EXECUTED"} for t, r in result.skipped],
              "failures": [t.id() for t, _ in result.failures], "errors": [t.id() for t, _ in result.errors]}
    (out/(label+".json")).write_text(json.dumps(record, indent=2)+"\n")
    if record["status"] != "PASS_SELECTED_CHECKS": raise RuntimeError("selected CI tests incomplete/failed: "+label)
    return record


def observation_obligation(out):
    """Keep core checks and the finite full comparison as separate acceptances."""
    saved = sys.path[:]
    sys.path.insert(0, str(ROOT / "applications" / "observation_obligation"))
    try:
        core = test_suite(OBLIGATION_CORE_MODULES, out, "obligation-core")
        full = test_suite(OBLIGATION_FULL_MODULES, out, "obligation-full-comparison")
    finally:
        sys.path[:] = saved
    return {
        "status": "PASS_SELECTED_CHECKS",
        "python_optimization": sys.flags.optimize,
        "core": core,
        "fixed_fixture_comparison": full,
        "accepted_scope": list(OBLIGATION_ACCEPTED),
        "not_accepted_by_this_job": list(OBLIGATION_EXCLUDED),
        "external_use_qualification": "not_granted",
    }


@contextmanager
def fixture_temp_root(out):
    # Hosted Windows TEMP may contain RUNNER~1. That is correctly rejected by
    # A0; normal fixtures must start under an explicitly canonical job path.
    previous = tempfile.tempdir
    with tempfile.TemporaryDirectory(prefix="ntfs-fixtures-", dir=out.resolve()) as directory:
        tempfile.tempdir = str(Path(directory).resolve())
        try:
            yield Path(tempfile.tempdir)
        finally:
            tempfile.tempdir = previous


def ntfs_suite(out):
    with fixture_temp_root(out):
        return test_suite(NTFS_MODULES, out, "ntfs")


def guard():
    from applications.shared_a0_extraction_review.sof_gate import inventory
    path = ROOT/"evaluations/internal-runtime-a0-milestone/sof-compatibility-baseline.json"
    expected = json.loads(path.read_bytes())
    if expected["files"] != inventory(): raise ValueError("SOF protected bytes/membership drift")
    return {"status": "MATCHED_PROTECTED_BYTES", "files": len(expected["files"]),
            "historical_tests_reexecuted_by_this_check": False}


def crate(out, name, action):
    manifest = ROOT/"plugins/rust"/name/"Cargo.toml"
    if not manifest.with_name("Cargo.lock").is_file(): raise ValueError("lockfile required: "+name)
    command(out, name+"-"+action, ["cargo", action, "--locked", "--manifest-path", str(manifest)]+(["--release"] if action == "build" else []))


def run(profile, out):
    out = Path(out).resolve(); out.mkdir(parents=True, exist_ok=False)
    report = {"schema": "sof-runtime.internal-engineering-ci.v0", "profile": profile, "platform": sys.platform,
              "status": "INCOMPLETE", "not_executed": list(LOCAL_ONLY), "release_or_tag_created": False}
    try:
        if profile not in APPLICATION_PROFILES:
            report["sof_guard"] = guard()
        command(out, "python-environment", [sys.executable, "-m", "pip", "freeze"])
        if profile == "sof":
            from applications.shared_a0_extraction_review.sof_gate import run as sof_run
            tests = sof_run(out/"sof")
            report["tests"] = tests
            if tests["skipped"]: raise RuntimeError("SOF selected tests skipped")
            report["legacy_cross_language"] = test_suite(["tests.cross_language.test_plugin_protocol", "tests.cross_language.test_rust_positive_word_plugin"], out, "legacy-cross-language")
            report["not_executed"] += ["A0 NTFS controls: separate Windows job", "A0 portable Rust controls: separate portable job"]
        elif profile == "compression-gate":
            report["compression_gate"] = compression_gate(out)
            report["not_executed"] += list(COMPRESSION_GATE_EXCLUDED)
        elif profile == "lifecycle-ledger":
            report["lifecycle_ledger"] = lifecycle_ledger(out)
            report["not_executed"] += list(LIFECYCLE_LEDGER_EXCLUDED)
        elif profile == "two-ring-comparator":
            report["two_ring_comparator"] = two_ring_comparator(out)
            report["not_executed"] += list(TWO_RING_EXCLUDED)
        elif profile == "observation-obligation":
            report["observation_obligation"] = observation_obligation(out)
            report["not_executed"] += list(OBLIGATION_EXCLUDED)
        elif profile == "a0-portable":
            crate(out, "a0-mechanical-core", "test"); crate(out, "a0-inventory-inspector", "build")
            command(out, "core-format", ["cargo", "fmt", "--check", "--manifest-path", str(ROOT/"plugins/rust/a0-mechanical-core/Cargo.toml")])
            report["review_tests"] = test_suite(["tests.cross_language.test_shared_a0_extraction_review", "tests.cross_language.test_engineering_ci"], out, "portable-tests")
            report["ntfs"] = "NOT_EXECUTED_PLATFORM" if os.name != "nt" else "NOT_EXECUTED_PROFILE"
            report["not_executed"] += list(NTFS_MODULES)
            if os.name != "nt":
                binary = ROOT/"plugins/rust/a0-inventory-inspector/target/release/a0-inventory-inspector"
                completed = subprocess.run([str(binary), "unused-root", "unused-manifest", "unused-bindings"], capture_output=True, timeout=15)
                (out/"unsupported-backend.stdout.json").write_bytes(completed.stdout)
                (out/"unsupported-backend.stderr.txt").write_bytes(completed.stderr)
                value = json.loads(completed.stdout)
                if completed.returncode == 0 or value["status"] != "INCOMPLETE" or value["error"]["code"] != "UNSUPPORTED_PLATFORM":
                    raise ValueError("non-Windows backend failed to refuse unsupported observation")
                report["unsupported_backend_refusal"] = "PASS_REFUSAL_ONLY_NOT_NTFS_VALIDATION"
        elif profile == "malecns-profile":
            crate(out, "malecns-profile-census", "test")
            report["profile_tests"] = test_suite(["tests.cross_language.test_malecns_profile_census"], out, "profile-census")
            report["ntfs"] = "NOT_EXECUTED_PROFILE"
            report["not_executed"] += ["A0 filesystem controls: separate platform-scoped jobs"]
        elif profile == "a0-ntfs":
            if os.name != "nt": raise RuntimeError("UNRESOLVED: selected NTFS job requires Windows, not a platform skip")
            from applications.solana_inventory_shadow.reference import Handle
            with tempfile.TemporaryDirectory() as temporary:
                h = Handle(Path(temporary).resolve(), True)
                try: h.ntfs(); h.stamp()
                finally: h.close()
            # The frozen adapters deliberately build offline; populate only
            # their locked dependency caches before invoking the existing tests.
            for name in ("a0-mechanical-core", "a0-inventory-inspector", "solana-publication-recovery"):
                command(out, name+"-fetch", ["cargo", "fetch", "--locked", "--manifest-path", str(ROOT/"plugins/rust"/name/"Cargo.toml")])
            report["ntfs_tests"] = ntfs_suite(out)
            command(out, "ntfs-optimized", [sys.executable, "-B", "-O", "tools/run_engineering_ci.py", "_ntfs-tests", "--out", str(out/"optimized")])
            report["ntfs"] = "EXECUTED_LOCAL_NTFS_FIXTURES"
            report["not_executed"] += ["Windows process-counter attribution: retained local evidence, not this NTFS test menu"]
        elif profile == "_ntfs-tests":
            if os.name != "nt": raise RuntimeError("NTFS optimized subprocess requires Windows")
            report["ntfs_tests"] = ntfs_suite(out)
        else: raise ValueError("unknown CI profile")
        if profile not in APPLICATION_PROFILES:
            report["sof_guard_after"] = guard()
        report["status"] = "PASS_SELECTED_CHECKS"
    except Exception as e:
        report["status"] = "FAILED_OR_UNRESOLVED"; report["error"] = str(e)
        raise
    finally:
        (out/"ci-result.json").write_text(json.dumps(report, sort_keys=True, indent=2)+"\n")
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("profile", choices=("sof", "compression-gate", "lifecycle-ledger", "two-ring-comparator", "observation-obligation", "a0-portable", "malecns-profile", "a0-ntfs", "_ntfs-tests")); p.add_argument("--out", type=Path, required=True)
    a = p.parse_args(); print(json.dumps(run(a.profile, a.out), sort_keys=True))
