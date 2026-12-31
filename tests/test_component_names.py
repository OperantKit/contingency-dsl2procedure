"""A schedule inside another one keeps its name and its limited hold."""

from __future__ import annotations

import pytest
from contingency_dsl import parse, to_dict

from contingency_dsl2procedure import compile_method

NAMES = [
    # (source, English, Japanese)
    ("DRL5s", "DRL 5-s", "DRL 5-s"),
    ("DRH5s", "DRH 5-s", "DRH 5-s"),
    ("DRO10s", "DRO 10-s", "DRO 10-s"),
    (
        "PR(linear, start=1, increment=2)",
        "linear progressive-ratio (start=1, step=2)",
        "線形漸進比率 (開始値=1, 増分=2)",
    ),
    ("PR(hodos)", "Hodos progressive-ratio", "Hodos漸進比率"),
    (
        "FR2(FI5s)",
        "second-order FR 2 (FI 5-s:brief stimulus)",
        "二次FR 2（FI 5-s:簡略刺激）",
    ),
    ("Lag 5", "Lag 5", "Lag 5"),
    (
        "Lag(5, length=4)",
        "Lag 5 (sequences of 4 responses)",
        "Lag 5（4反応を1系列とする）",
    ),
    (
        "Pctl(IRT, 50, window=20)",
        "percentile (IRT at or below the 50th percentile, window=20)",
        "パーセンタイル（IRTの第50百分位以下、ウィンドウ=20）",
    ),
    ("Repeat(3, FR10)", "repeated FR 10 (3 repetitions)", "反復FR 10（3回）"),
    (
        "Repeat(3, DRL5s)",
        "repeated DRL 5-s (3 repetitions)",
        "反復DRL 5-s（3回）",
    ),
    ("VI30s LH5s", "VI 30-s (5-s limited hold)", "VI 30-s（リミテッドホールド 5-s）"),
    ("DRL5s LH2s", "DRL 5-s (2-s limited hold)", "DRL 5-s（リミテッドホールド 2-s）"),
    (
        "FR2(FI5s) LH3s",
        "second-order FR 2 (FI 5-s:brief stimulus) (3-s limited hold)",
        "二次FR 2（FI 5-s:簡略刺激）（リミテッドホールド 3-s）",
    ),
    (
        "CRF LH5s",
        "continuous reinforcement (5-s limited hold)",
        "連続強化（リミテッドホールド 5-s）",
    ),
    (
        "VI30s TO(duration=10s, reset_on_response=true)",
        "VI 30-s (10-s resetting timeout)",
        "VI 30-s（反応で再開するタイムアウト 10-s）",
    ),
    (
        "VI30s ResponseCost(amount=2, unit=\"token\")",
        "VI 30-s (2 tokens removed per response)",
        "VI 30-s（各反応で2トークンを除去）",
    ),
]
IDS = [source for source, _, _ in NAMES]


def _procedure(source: str, style: str) -> str:
    return compile_method(to_dict(parse(source)), style=style).procedure


@pytest.mark.parametrize(("source", "en", "ja"), NAMES, ids=IDS)
def test_mts_names_what_follows_a_response(source: str, en: str, ja: str) -> None:
    text = f"MTS(comparisons=3, consequence={source}, incorrect={source}, ITI=5s)"
    english, japanese = _procedure(text, "jeab"), _procedure(text, "jaba")
    assert f"Correct responses were reinforced under a {en} schedule." in english
    assert f"Incorrect responses were followed by a {en} schedule." in english
    assert f"正反応に対しては{ja}スケジュールに従って強化された。" in japanese
    assert f"誤反応に対しては{ja}スケジュールが適用された。" in japanese


@pytest.mark.parametrize(("source", "en", "ja"), NAMES, ids=IDS)
def test_gonogo_names_what_follows_a_response(source: str, en: str, ja: str) -> None:
    text = (
        f"GoNoGo(responseWindow=5s, consequence={source}, incorrect={source}, "
        "falseAlarm=EXT, ITI=5s)"
    )
    english, japanese = _procedure(text, "jeab"), _procedure(text, "jaba")
    assert f"on Go trials were reinforced under a {en} schedule." in english
    assert f"(misses) were followed by a {en} schedule." in english
    assert f"反応に対して{ja}スケジュールに従って強化された。" in japanese
    assert f"（見逃し）に対しては{ja}スケジュールが適用された。" in japanese


@pytest.mark.parametrize(("source", "en", "ja"), NAMES, ids=IDS)
def test_a_compound_names_its_components(source: str, en: str, ja: str) -> None:
    text = f"Conc({source}, VI60s)"
    assert f"concurrent {en} VI 60-s schedule." in _procedure(text, "jeab")
    assert f"並立 {ja} VI 60-sスケジュール" in _procedure(text, "jaba")


def test_the_article_fits_a_name_that_starts_with_a_vowel() -> None:
    text = _procedure(
        "MTS(comparisons=3, consequence=PR(exponential), incorrect=EXT, ITI=5s)", "jeab"
    )
    assert "under an exponential progressive-ratio schedule." in text


def test_a_fixed_time_with_a_limited_hold_is_not_shortened_to_a_timeout() -> None:
    source = "MTS(comparisons=3, consequence=CRF, incorrect=FT5s LH2s, ITI=5s)"
    assert "followed by a FT 5-s (2-s limited hold) schedule." in _procedure(source, "jeab")


def test_a_limited_hold_of_the_trials_stays_at_the_end() -> None:
    source = "MTS(comparisons=3, consequence=VI30s LH5s, incorrect=EXT, ITI=5s) LH3s"
    text = _procedure(source, "jeab")
    assert "VI 30-s (5-s limited hold) schedule." in text
    assert text.count("with a 3-s limited hold") == 1
