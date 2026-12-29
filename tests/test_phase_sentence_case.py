"""The schedule sentence continues "In the X phase," and is cased accordingly."""

from __future__ import annotations

import pytest

from contingency_dsl2procedure import compile_method

_LAG = {"type": "Modifier", "modifier": "Lag", "value": 8.0, "length": 4}


def _procedure(schedule: dict, style: str = "jeab") -> str:
    ast = {
        "type": "PhaseSequence",
        "shared_annotations": [],
        "shared_param_decls": [],
        "phases": [{"type": "Phase", "label": "Baseline", "schedule": schedule}],
    }
    return compile_method(ast, style=style).procedure


def test_lag_in_phase_jeab() -> None:
    assert _procedure(_LAG) == (
        "In the Baseline phase, responses were reinforced under a Lag 8 "
        "schedule with sequences of 4 responses."
    )


def test_lag_in_phase_jaba() -> None:
    assert _procedure(_LAG, "jaba") == (
        "【Baseline】 Lag 8スケジュール（4反応を1系列とする）に従って反応が強化された。"
    )


@pytest.mark.parametrize(
    ("schedule", "expected"),
    [
        ({"type": "Special", "kind": "CRF"}, "each response "),
        ({"type": "PhaseRef", "ref": "Training"}, "the Training phase "),
        ({"type": "MTS", "params": {"samples": 3, "comparisons": 3}},
         "a matching-to-sample (MTS) "),
        ({"type": "Serial", "cs_list": ["light", "tone"],
          "isi": {"value": 3, "unit": "s"}}, "conditioned stimuli light"),
        ({"type": "Differential", "cs_positive": "tone",
          "cs_negative": "light", "us": "shock"}, "differential conditioning "),
    ],
)
def test_sentence_opener_is_lowercased(schedule: dict, expected: str) -> None:
    assert _procedure(schedule).startswith(f"In the Baseline phase, {expected}")


def test_only_the_first_sentence_is_lowercased() -> None:
    prose = _procedure({
        "type": "Compound", "combinator": "Conc",
        "components": [
            {"type": "Atomic", "dist": "V", "domain": "I", "value": 30.0, "time_unit": "s"},
            {"type": "Atomic", "dist": "V", "domain": "I", "value": 60.0, "time_unit": "s"},
        ],
        "params": {"COD": {"value": 2.0, "time_unit": "s"}},
    })
    assert "phase, responses were" in prose
    assert ". A 2-s changeover delay" in prose


def test_proper_adjective_keeps_its_capital() -> None:
    prose = _procedure({
        "type": "Contingency", "p_us_given_cs": 0.9, "p_us_given_no_cs": 0.1,
    })
    assert "phase, Pavlovian contingency" in prose


@pytest.mark.parametrize("cs", ["A", "CS1", "Tone"])
def test_stimulus_name_keeps_its_case(cs: str) -> None:
    prose = _procedure({"type": "CSOnly", "cs": cs, "trials": 20})
    assert f"phase, {cs} was presented alone" in prose


def test_single_program_sentence_stays_capitalized() -> None:
    ast = {"type": "Program", "param_decls": [], "bindings": [], "schedule": _LAG}
    assert compile_method(ast).procedure.startswith("Responses were ")
