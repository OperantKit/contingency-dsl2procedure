"""Every schedule that can be a component is written with all of its values."""

from __future__ import annotations

import pytest
from contingency_dsl import parse, to_dict

from contingency_dsl2procedure import compile_method

COMPONENTS = [
    # (source, English, Japanese)
    (
        "Adj(delay, start=10s, step=1s)",
        "adjusting (reinforcement delay, initial value 10-s, step 1-s)",
        "調整（強化遅延、初期値 10-s、調整幅 1-s）",
    ),
    (
        "Adj(ratio, start=5, step=2, min=1, max=40)",
        "adjusting (ratio requirement, initial value 5, step 2, "
        "lower bound 1, upper bound 40)",
        "調整（比率要件、初期値 5、調整幅 2、下限 1、上限 40）",
    ),
    (
        "Interlocking(R0=16, T=80s)",
        "interlocking (initial ratio R0=16, time window T=80-s)",
        "インターロッキング（初期比率 R0=16、時間窓 T=80-s）",
    ),
    (
        "Sidman(SSI=20s, RSI=5s)",
        "Sidman avoidance (20-s shock-shock interval, 5-s response-shock interval)",
        "Sidman 回避（SS 間隔 20-s、RS 間隔 5-s）",
    ),
    (
        "DiscriminatedAvoidance(CSUSInterval=10s, ITI=3min, mode=fixed, ShockDuration=0.5s)",
        "discriminated avoidance (fixed-duration mode, 10-s CS-US interval, "
        "3-min intertrial interval, 0.5-s US duration)",
        "弁別回避（固定持続モード、CS-US 間隔 10-s、試行間間隔 3-min、US 持続 0.5-s）",
    ),
    (
        "DiscriminatedAvoidance(CSUSInterval=10s, ITI=3min, "
        "mode=response_terminated, MaxShock=2min)",
        "discriminated avoidance (response-terminated mode, 10-s CS-US interval, "
        "3-min intertrial interval, 2-min maximum US duration)",
        "弁別回避（反応終端モード、CS-US 間隔 10-s、試行間間隔 3-min、最大 US 2-min）",
    ),
    (
        "Escape(SafeDuration=5s, MaxShock=1min)",
        "free-operant escape (5-s safe period, 1-min maximum exposure)",
        "自由オペラント逃避（安全期間 5-s、最大暴露時間 1-min）",
    ),
    (
        "MTS(comparisons=3, consequence=CRF, incorrect=FT5s, ITI=6s, type=identity)",
        "identity matching-to-sample (three comparison stimuli; correct responses: "
        "continuous reinforcement; incorrect responses: 5-s timeout; "
        "6-s inter-trial interval)",
        "同一見本合わせ（比較刺激3個、正反応: 連続強化、誤反応: 5-sのタイムアウト、"
        "試行間間隔 6-s）",
    ),
    (
        "MTS(comparisons=12, consequence=VR3, incorrect=DRL5s, ITI=6s)",
        "arbitrary matching-to-sample (12 comparison stimuli; correct responses: VR 3; "
        "incorrect responses: DRL 5-s; 6-s inter-trial interval)",
        "任意見本合わせ（比較刺激12個、正反応: VR 3、誤反応: DRL 5-s、試行間間隔 6-s）",
    ),
    (
        "GoNoGo(responseWindow=5s, consequence=CRF, incorrect=EXT, falseAlarm=FT10s, ITI=6s)",
        "Go/NoGo discrimination (5-s response window; responses on Go trials: "
        "continuous reinforcement; misses: extinction; false alarms: 10-s timeout; "
        "6-s inter-trial interval)",
        "Go/NoGo 弁別（反応ウィンドウ 5-s、Go 試行での反応: 連続強化、見逃し: 消去、"
        "誤警報: 10-sのタイムアウト、試行間間隔 6-s）",
    ),
    (
        "Chain(FR5, Alt(FR10, FT30s))",
        "(chained FR 5 (alternative FR 10 FT 30-s))",
        "（連鎖 FR 5 （二択 FR 10 FT 30-s））",
    ),
    (
        "Conc(VI30s, FR5, COD=2s)",
        "(concurrent VI 30-s FR 5; 2-s changeover delay)",
        "（並立 VI 30-s FR 5、切替遅延 2-s）",
    ),
    (
        "Conc(VI30s, FR5, COD(1->2)=2s, COD(2->1)=5s)",
        "(concurrent VI 30-s FR 5; 2-s changeover delay from component 1 to component 2; "
        "5-s changeover delay from component 2 to component 1)",
        "（並立 VI 30-s FR 5、成分1→成分2の切替遅延 2-s、成分2→成分1の切替遅延 5-s）",
    ),
    (
        "Conc(VI30s, FR5, FRCO=4)",
        "(concurrent VI 30-s FR 5; 4-response fixed-ratio changeover)",
        "（並立 VI 30-s FR 5、4反応の固定比率切替）",
    ),
    (
        "Conc(VI30s, FR5, PUNISH(changeover)=FR1)",
        "(concurrent VI 30-s FR 5; changeover responses punished under FR 1)",
        "（並立 VI 30-s FR 5、切替反応を FR 1 で罰）",
    ),
    (
        "Conc(VI30s, FR5, PUNISH(1->2)=FR1)",
        "(concurrent VI 30-s FR 5; changeovers from component 1 to component 2 "
        "punished under FR 1)",
        "（並立 VI 30-s FR 5、成分1→成分2の切替を FR 1 で罰）",
    ),
    (
        "Conc(VI30s, FR5, PUNISH(2)=VI9s)",
        "(concurrent VI 30-s FR 5; responses on component 2 punished under VI 9-s)",
        "（並立 VI 30-s FR 5、成分2への反応を VI 9-s で罰）",
    ),
    (
        "Chain(FR5, FI10s, BO=7s)",
        "(chained FR 5 FI 10-s; 7-s blackout between components)",
        "（連鎖 FR 5 FI 10-s、成分間のブラックアウト 7-s）",
    ),
    (
        "Overlay(Conc(VI30s, VI60s), FR1, target=changeover)",
        "(overlay (concurrent VI 30-s VI 60-s) FR 1; punishment of changeover responses only)",
        "（重畳 （並立 VI 30-s VI 60-s） FR 1、罰は切替反応だけ）",
    ),
    (
        "Interpolate(FI15min, FI1min, count=16, onset=3min)",
        "(interpolated FI 15-min FI 1-min; block of 16 reinforcers; onset after 3-min)",
        "（挿入 FI 15-min FI 1-min、16強化のブロック、3-min 経過後に開始）",
    ),
]
IDS = [source for source, _, _ in COMPONENTS]


def _procedure(source: str, style: str) -> str:
    return compile_method(to_dict(parse(source)), style=style).procedure


@pytest.mark.parametrize(("source", "en", "ja"), COMPONENTS, ids=IDS)
def test_a_component_is_written_in_full(source: str, en: str, ja: str) -> None:
    text = f"Mult({source}, EXT)"
    assert f"under a multiple {en} extinction schedule." in _procedure(text, "jeab")
    assert f"多元 {ja} 消去スケジュール" in _procedure(text, "jaba")


@pytest.mark.parametrize("style", ["jeab", "jaba"])
def test_a_repeated_schedule_keeps_the_parameters_of_its_compound(style: str) -> None:
    text = _procedure("Repeat(3, Conc(VI30s, VI60s, COD=2s))", style)
    assert ("2-s changeover delay" if style == "jeab" else "切替遅延 2-s") in text


@pytest.mark.parametrize("style", ["jeab", "jaba"])
@pytest.mark.parametrize(
    ("bound", "written_out"),
    [
        ("let a = VI30s\nMult(a, EXT)", "Mult(VI30s, EXT)"),
        ("let a = VI30s\nlet b = Conc(a, FR5, COD=2s)\nMult(b, a)",
         "Mult(Conc(VI30s, FR5, COD=2s), VI30s)"),
        ("let av = Sidman(SSI=20s, RSI=5s)\nChain(FR10, av)",
         "Chain(FR10, Sidman(SSI=20s, RSI=5s))"),
        ("let a = FI5s\nFR2(a)", "FR2(FI5s)"),
        ("let a = DRL5s\nRepeat(3, a)", "Repeat(3, DRL5s)"),
        ("let a = FR3\nMTS(comparisons=3, consequence=a, incorrect=EXT, ITI=5s)",
         "MTS(comparisons=3, consequence=FR3, incorrect=EXT, ITI=5s)"),
    ],
)
def test_a_bound_name_is_written_out(bound: str, written_out: str, style: str) -> None:
    assert _procedure(bound, style) == _procedure(written_out, style)


@pytest.mark.parametrize("style", ["jeab", "jaba"])
def test_a_name_without_a_schedule_and_an_unknown_type_stay_visible(style: str) -> None:
    fixed = {"type": "Atomic", "dist": "F", "domain": "R", "value": 5}
    program = {
        "type": "Program",
        "schedule": {
            "type": "Compound",
            "combinator": "Mult",
            "components": [{"type": "IdentifierRef", "name": "bg"}, {"type": "Novel"}, fixed],
        },
    }
    assert "``bg`` [Novel] FR 5" in compile_method(program, style=style).procedure


def test_bindings_that_refer_to_each_other_end() -> None:
    program = {
        "type": "Program",
        "bindings": [
            {"name": "a", "value": {"type": "IdentifierRef", "name": "b"}},
            {"name": "b", "value": {"type": "IdentifierRef", "name": "a"}},
        ],
        "schedule": {"type": "Modifier", "modifier": "Repeat", "value": 2,
                     "inner": {"type": "IdentifierRef", "name": "a"}},
    }
    assert "2 repetitions of ``" in compile_method(program).procedure


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("Alt(FR5, FI30s)", "under an alternative FR 5 FI 30-s schedule."),
        ("Overlay(Adj(ratio, start=5, step=2), FR1)", "under an adjusting (ratio "),
        (
            "Overlay(Conc(VI60s, VI180s, COD=2s), FR1)",
            "under a concurrent VI 60-s VI 180-s (2-s changeover delay) schedule.",
        ),
        ("Conc(VI30s, VI60s)", "under a concurrent VI"),
    ],
)
def test_the_sentence_around_a_name(source: str, expected: str) -> None:
    assert expected in _procedure(source, "jeab")


def test_a_compound_that_stands_alone_needs_no_outer_parentheses() -> None:
    source = "Repeat(3, Conc(VI30s, VI60s, COD=2s))"
    assert "VI) 60-s (2-s changeover delay)." in _procedure(source, "jeab").replace("(VI", "VI")
    assert "60-s（切替遅延 2-s）スケジュールを3回" in _procedure(source, "jaba")
