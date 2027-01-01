"""Trial-based schedule visitor: MTS (matching-to-sample) and Go/NoGo."""

from __future__ import annotations

from ...ast_types import ScheduleNode
from ...references import ReferenceCollector
from ...style import Style
from ._common import decorate_leaf, format_duration
from ._names import (
    article,
    format_component,
    has_attached,
    is_timeout,
    mts_correction,
    mts_delay,
    spell_count,
)


def visit_trial_based(
    node: ScheduleNode, *, style: Style,
    refs: ReferenceCollector | None = None, first_mention: bool = True,
) -> str:
    trial_type = node.get("trial_type", "")
    if trial_type == "MTS":
        base = _mts(node, style, refs, first_mention)
    elif trial_type == "GoNoGo":
        base = _gonogo(node, style, refs, first_mention)
    else:
        return ""
    return decorate_leaf(base, node, style=style)


def _mts(
    node: ScheduleNode, style: Style,
    refs: ReferenceCollector | None, first_mention: bool,
) -> str:
    comparisons: int = node.get("comparisons", 3)
    consequence = node.get("consequence", {})
    incorrect = node.get("incorrect", {"type": "Special", "kind": "EXT"})
    iti: float = node.get("ITI", 0)
    iti_unit: str = node.get("ITI_unit", "s")
    mts_type: str = node.get("mts_type", "arbitrary")

    iti_str = format_duration(iti, iti_unit, style)
    comp_str = spell_count(comparisons, style)
    consequence_str = _describe_consequence(consequence, style)
    incorrect_str = _describe_incorrect(incorrect, style)
    delay = mts_delay(node, style)
    correction = _describe_correction(node, style)

    if style.locale == "ja":
        type_label = "同一" if mts_type == "identity" else "任意"
        label = (
            f"遅延{type_label}見本合わせ（DMTS）" if delay
            else f"{type_label}見本合わせ（MTS）"
        )
        sentences = [
            f"{label}手続きを使用し、"
            f"各試行において{comp_str}個の比較刺激を呈示した。",
            f"見本刺激の消失から比較刺激の呈示までの遅延は{delay}であった。" if delay else "",
            f"正反応に対しては{consequence_str}。",
            f"誤反応に対しては{incorrect_str}。",
            correction,
            f"試行間間隔は{iti_str}であった。",
        ]
    else:
        type_label = "identity" if mts_type == "identity" else "arbitrary"
        name, abbreviation = (
            ("delayed matching-to-sample", "DMTS") if delay
            else ("matching-to-sample", "MTS")
        )
        label = (
            f"An {type_label} {name} ({abbreviation}) procedure"
            if first_mention
            else f"The {abbreviation} procedure"
        )
        sentences = [
            f"{label} was used with {comp_str} comparison stimuli.",
            f"A {delay} delay separated sample offset from comparison onset."
            if delay else "",
            f"Correct responses {consequence_str}.",
            f"Incorrect responses {incorrect_str}.",
            correction,
            f"A {iti_str} inter-trial interval separated successive trials.",
        ]
    return " ".join(sentence for sentence in sentences if sentence)


def _describe_correction(node: ScheduleNode, style: Style) -> str:
    """How a trial is repeated after an error; empty without a correction."""
    mode, limit = mts_correction(node)
    if not mode:
        return ""
    if style.locale == "ja":
        if mode == "unlimited":
            return "誤反応の後は、正反応が生じるまで同じ試行を繰り返した（修正試行）。"
        return f"誤反応の後は、同じ試行を最大{limit}回繰り返した（修正試行）。"
    if mode == "unlimited":
        extent = "until a correct response occurred"
    else:
        extent = "once" if limit == 1 else f"up to {limit} times"
    return (
        f"After an incorrect response, the same trial was repeated {extent} "
        "(correction procedure)."
    )


def _gonogo(
    node: ScheduleNode, style: Style,
    refs: ReferenceCollector | None, first_mention: bool,
) -> str:
    response_window: float = node.get("responseWindow", 0)
    # Schema field: responseWindowUnit. Accept the snake-case variant as
    # a defensive fallback for older fixtures.
    rw_unit: str = node.get("responseWindowUnit") or node.get(
        "responseWindow_unit", "s",
    )
    consequence = node.get("consequence", {})
    incorrect = node.get("incorrect", {"type": "Special", "kind": "EXT"})
    # A false alarm follows ``incorrect`` unless it has a schedule of its own.
    false_alarm = node.get("falseAlarm", incorrect)
    iti: float = node.get("ITI", 0)
    iti_unit: str = node.get("ITI_unit", "s")

    rw_str = format_duration(response_window, rw_unit, style)
    iti_str = format_duration(iti, iti_unit, style)
    consequence_str = _describe_consequence(consequence, style)
    incorrect_str = _describe_incorrect(incorrect, style)
    false_alarm_str = _describe_incorrect(false_alarm, style)
    same = false_alarm == incorrect

    if style.locale == "ja":
        pieces = [
            "Go/NoGo 弁別手続きを使用した。",
            f"Go 試行では{rw_str}の反応ウィンドウ内の反応に対して{consequence_str}。",
        ]
        if same:
            pieces.append(f"誤反応（見逃し／誤警報）に対しては{incorrect_str}。")
        else:
            pieces.append(f"NoGo 試行での反応（誤警報）に対しては{false_alarm_str}。")
            pieces.append(f"Go 試行での無反応（見逃し）に対しては{incorrect_str}。")
        pieces.append(f"試行間間隔は{iti_str}であった。")
        return "".join(pieces)

    pieces_en = [
        "A Go/NoGo discrimination procedure was used.",
        (
            f"Responses during the {rw_str} response window on Go trials "
            f"{consequence_str}."
        ),
    ]
    if same:
        pieces_en.append(f"Misses and false alarms {incorrect_str}.")
    else:
        pieces_en.append(
            f"Responses on NoGo trials (false alarms) {false_alarm_str}."
        )
        pieces_en.append(
            f"Go trials without a response (misses) {incorrect_str}."
        )
    pieces_en.append(
        f"A {iti_str} inter-trial interval separated successive trials."
    )
    return " ".join(pieces_en)


def _describe_consequence(node: ScheduleNode, style: Style) -> str:
    plain = _describe_plain(node, style)
    if plain:
        return plain
    sched = format_component(node, style=style, first_mention=False)
    if style.locale == "ja":
        return f"{sched}スケジュールに従って強化された"
    return f"were reinforced under {article(sched)} {sched} schedule"


def _describe_incorrect(node: ScheduleNode, style: Style) -> str:
    plain = _describe_plain(node, style)
    if plain:
        return plain
    if is_timeout(node):
        dur = format_duration(node.get("value", 0), node.get("time_unit", "s"), style)
        if style.locale == "ja":
            return f"{dur}のタイムアウトが設定された"
        return f"were followed by a {dur} timeout"
    sched = format_component(node, style=style, first_mention=False)
    if style.locale == "ja":
        return f"{sched}スケジュールが適用された"
    return f"were followed by {article(sched)} {sched} schedule"


def _describe_plain(node: ScheduleNode, style: Style) -> str:
    """``CRF`` and ``EXT`` with nothing attached; empty for any other schedule."""
    if node.get("type") != "Special" or has_attached(node):
        return ""
    kind = node.get("kind", "")
    if kind == "CRF":
        if style.locale == "ja":
            return "強化子が呈示された（連続強化）"
        return "produced a reinforcer (continuous reinforcement)"
    if kind == "EXT":
        if style.locale == "ja":
            return "プログラムされた結果は呈示されなかった（消去）"
        return "had no programmed consequences (extinction)"
    return ""
