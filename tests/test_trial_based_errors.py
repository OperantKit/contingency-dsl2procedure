"""What follows an error in the sentences of ``MTS`` and ``GoNoGo``."""

from __future__ import annotations

import pytest
from contingency_dsl import parse, to_dict

from contingency_dsl2procedure import compile_method

EXT_EN = "had no programmed consequences (extinction)"
TO_EN = "were followed by a 10-s timeout"
FALSE_ALARMS = "Responses on NoGo trials (false alarms) "
MISSES = "Go trials without a response (misses) "


def _text(source: str, style: str = "jeab") -> str:
    return compile_method(to_dict(parse(source)), style=style).procedure


def _gonogo(errors: str) -> str:
    return f"GoNoGo(responseWindow=5s, consequence=CRF, {errors}, ITI=10s)"


@pytest.mark.parametrize(
    ("errors", "expected"),
    [
        ("incorrect=EXT, falseAlarm=FT10s", [FALSE_ALARMS + TO_EN, MISSES + EXT_EN]),
        ("incorrect=FT10s, falseAlarm=EXT", [FALSE_ALARMS + EXT_EN, MISSES + TO_EN]),
        ("incorrect=FT10s", ["Misses and false alarms " + TO_EN]),
        ("incorrect=EXT", ["Misses and false alarms " + EXT_EN]),
    ],
)
def test_gonogo_states_what_follows_each_error(errors: str, expected: list[str]) -> None:
    text = _text(_gonogo(errors))
    for sentence in expected:
        assert sentence + "." in text
    assert (MISSES in text) == (len(expected) == 2)


@pytest.mark.parametrize("schedule", ["VT10s", "RT10s"])
def test_only_a_fixed_time_is_written_as_a_timeout(schedule: str) -> None:
    text = _text(f"MTS(comparisons=3, consequence=CRF, incorrect={schedule}, ITI=5s)")
    assert "timeout" not in text
    assert f"were followed by a {schedule[:2]} 10-s schedule" in text


def test_gonogo_states_what_follows_each_error_in_japanese() -> None:
    none = "プログラムされた結果は呈示されなかった（消去）。"
    text = _text(_gonogo("incorrect=FT10s, falseAlarm=EXT"), style="jaba")
    assert "NoGo 試行での反応（誤警報）に対しては" + none in text
    misses = text.split("Go 試行での無反応（見逃し）に対しては")[1]
    assert misses.split("。")[0].endswith("のタイムアウトが設定された")
    text = _text(_gonogo("incorrect=EXT"), style="jaba")
    assert "誤反応（見逃し／誤警報）に対しては" + none in text
    assert "無反応" not in text
