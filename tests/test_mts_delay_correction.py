"""The retention interval and the correction procedure of ``MTS``."""

from __future__ import annotations

import pytest
from contingency_dsl import parse, to_dict

from contingency_dsl2procedure import compile_method

UNTIL_EN = (
    "After an incorrect response, the same trial was repeated until a correct "
    "response occurred (correction procedure)."
)
UNTIL_JA = "誤反応の後は、正反応が生じるまで同じ試行を繰り返した（修正試行）。"


def _mts(extra: str = "") -> str:
    return f"MTS(comparisons=3, consequence=CRF, ITI=5s{extra})"


def _text(source: str, style: str = "jeab") -> str:
    return compile_method(to_dict(parse(source)), style=style).procedure


@pytest.mark.parametrize(
    ("value", "amount"), [("5s", "5-s"), ("500ms", "500-ms"), ("1.5s", "1.5-s")],
)
def test_delay_is_written_with_its_unit(value: str, amount: str) -> None:
    text = _text(_mts(f", delay={value}"))
    assert "An arbitrary delayed matching-to-sample (DMTS) procedure was used" in text
    assert f"A {amount} delay separated sample offset from comparison onset." in text
    text = _text(_mts(f", delay={value}"), "jaba")
    assert "遅延任意見本合わせ（DMTS）手続きを使用し" in text
    assert f"見本刺激の消失から比較刺激の呈示までの遅延は{amount}であった。" in text


@pytest.mark.parametrize("value", ["true", '"repeat_until_correct"'])
def test_correction_without_a_limit(value: str) -> None:
    assert UNTIL_EN in _text(_mts(f", correction={value}"))
    assert UNTIL_JA in _text(_mts(f", correction={value}"), "jaba")


@pytest.mark.parametrize(
    ("limit", "times"), [(1, "once"), (2, "up to 2 times"), (3, "up to 3 times")],
)
def test_correction_with_a_limit(limit: int, times: str) -> None:
    text = _text(_mts(f", correction={limit}"))
    assert (
        f"After an incorrect response, the same trial was repeated {times} "
        "(correction procedure)." in text
    )
    text = _text(_mts(f", correction={limit}"), "jaba")
    assert f"誤反応の後は、同じ試行を最大{limit}回繰り返した（修正試行）。" in text


def test_delay_and_correction_together() -> None:
    assert _text(_mts(", delay=2s, correction=3")) == (
        "An arbitrary delayed matching-to-sample (DMTS) procedure was used with "
        "three comparison stimuli. "
        "A 2-s delay separated sample offset from comparison onset. "
        "Correct responses produced a reinforcer (continuous reinforcement). "
        "Incorrect responses had no programmed consequences (extinction). "
        "After an incorrect response, the same trial was repeated up to 3 times "
        "(correction procedure). "
        "A 5-s inter-trial interval separated successive trials."
    )


@pytest.mark.parametrize("style", ["jeab", "jaba"])
@pytest.mark.parametrize("extra", [", delay=0s", ", correction=false"])
def test_the_written_defaults_read_like_the_omitted_ones(extra: str, style: str) -> None:
    assert _text(_mts(extra), style) == _text(_mts(), style)


def test_text_without_delay_and_correction() -> None:
    assert _text(_mts()) == (
        "An arbitrary matching-to-sample (MTS) procedure was used with three "
        "comparison stimuli. "
        "Correct responses produced a reinforcer (continuous reinforcement). "
        "Incorrect responses had no programmed consequences (extinction). "
        "A 5-s inter-trial interval separated successive trials."
    )


@pytest.mark.parametrize(
    ("extra", "english", "japanese"),
    [
        (", delay=5s", "5-s delay from sample offset", "見本刺激の消失後の遅延 5-s"),
        (", correction=true", "correction trials until correct", "正反応まで修正試行"),
        (", correction=3", "up to 3 correction trials", "修正試行 最大3回"),
        (", correction=1", "up to 1 correction trial;", "修正試行 最大1回"),
    ],
)
def test_inside_another_schedule(extra: str, english: str, japanese: str) -> None:
    source = f"Mult({_mts(extra)}, EXT)"
    assert english in _text(source)
    assert japanese in _text(source, "jaba")
