"""Declare one contract's closure nodes and issue its envelope.

This is not a domain executor and not an incremental scheduler.
"""

import hashlib
import importlib
import sys
from pathlib import Path

from envelope import issue


def file_node(root: Path, name: str, role: str) -> dict[str, str]:
    digest = hashlib.sha256((root / name).read_bytes()).hexdigest()
    return {"id": name, "sha256": digest, "role": role}


def nodes(root: Path, names: tuple[str, ...], role: str) -> list[dict[str, str]]:
    return [file_node(root, name, role) for name in names]


def load_entry(directory: Path, module_name: str, attr: str, owned: tuple[str, ...]):
    """Import one case without leaving its top-level module names on the process path."""
    for name in owned:
        sys.modules.pop(name, None)
    inserted = str(directory)
    sys.path.insert(0, inserted)
    try:
        module = importlib.import_module(module_name)
        return getattr(module, attr)
    finally:
        sys.path.remove(inserted)
        for name in owned:
            sys.modules.pop(name, None)


def obligation(*, contract, query, generation, validation, record, execution,
               evidence_stage, local_evidence_completion, citation):
    """Issue one contract. ``record`` is that contract's ``y`` carrier, or empty when unfinished."""
    return issue(
        contract=contract,
        query=query,
        generation=generation,
        validation=validation,
        record=record,
        execution=execution,
        evidence_stage=evidence_stage,
        local_evidence_completion=local_evidence_completion,
        citation=citation,
    )
