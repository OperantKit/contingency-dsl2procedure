"""A schedule defined by an imported module is refused, not left out of the text."""

from __future__ import annotations

import io
import json

import pytest

from contingency_dsl2procedure import (
    UnsupportedModuleError,
    compile_method,
    compile_paper,
)
from contingency_dsl2procedure.cli import main

CALL = {"type": "ExtensionCall", "module": "M", "name": "Go", "args": [3], "params": {}}
FR = {"type": "Atomic", "dist": "F", "domain": "R", "value": 5.0}
CONC = {"type": "Compound", "combinator": "Conc", "components": [CALL, FR]}


def program(schedule: dict) -> dict:
    return {"type": "Program", "param_decls": [], "bindings": [], "schedule": schedule}


ROOTS = [
    CALL,
    program(CALL),
    program(CONC),
    {"type": "PhaseSequence", "phases": [{"type": "Phase", "label": "A", "schedule": CALL}]},
    {"type": "Paper", "experiments": [{"type": "Experiment", "label": "1", "body": program(CALL)}]},
]


@pytest.mark.parametrize("root", ROOTS)
@pytest.mark.parametrize("compile_", [compile_method, compile_paper])
def test_refused(root: dict, compile_) -> None:
    with pytest.raises(UnsupportedModuleError, match=r"M\.Go"):
        compile_(root)


def test_an_import_that_only_annotates_is_compiled() -> None:
    root = program(FR) | {"imports": [{"type": "Import", "name": "M"}]}
    assert "fixed-ratio" in compile_method(root).to_text()


def test_cli_reports_it(monkeypatch, capsys) -> None:
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(program(CALL))))
    assert main(["-"]) == 4
    assert "M.Go" in capsys.readouterr().err
