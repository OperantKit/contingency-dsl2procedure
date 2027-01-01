"""Names of schedules that stand inside another schedule."""

from __future__ import annotations

from ...ast_types import ScheduleNode
from ...style import Style
from ...vocabulary import format_atomic_abbrev, format_atomic_full, format_combinator
from ._common import fmt_val, format_duration

ADJUSTED = {
    "en": {
        "delay": "reinforcement delay",
        "ratio": "ratio requirement",
        "amount": "reinforcer magnitude",
    },
    "ja": {"delay": "強化遅延", "ratio": "比率要件", "amount": "強化子量"},
}
AVOIDANCE_MODES = {
    "en": {"fixed": "fixed-duration", "response_terminated": "response-terminated"},
    "ja": {"fixed": "固定持続", "response_terminated": "反応終端"},
}


def format_component(
    node: ScheduleNode, *, style: Style, first_mention: bool = False,
    alone: bool = False,
) -> str:
    """Name a schedule that stands inside another one (no framing sentence).

    The name fits both "a {name} schedule" and a list of components. What is
    attached to the schedule (limited hold, timeout, response cost) follows in
    parentheses. ``alone`` says that no other component stands next to it.
    """
    return _component_name(node, style, first_mention, alone) + _attached(node, style)


def article(name: str) -> str:
    """The English article for a name; abbreviations such as ``FR 5`` take "a"."""
    return "an" if name.startswith(("a", "e", "i", "o")) else "a"


def _component_name(
    node: ScheduleNode, style: Style, first_mention: bool, alone: bool,
) -> str:
    node_type = node.get("type", "")
    if node_type == "Atomic":
        return (
            format_atomic_full(node, style)
            if first_mention
            else format_atomic_abbrev(node, style)
        )
    if node_type == "Compound":
        comb = format_combinator(node.get("combinator", ""), style)
        parts = " ".join(
            format_component(c, style=style, first_mention=first_mention)
            for c in node.get("components", [])
        )
        name = f"{comb} {parts}"
        params = _compound_params(node.get("params", {}) or {}, style)
        if not alone:
            # Without them, where the inner compound ends is ambiguous.
            return _in_parentheses([name, *params], style)
        if not params:
            return name
        inside = _in_parentheses(params, style)
        return f"{name}{inside}" if style.locale == "ja" else f"{name} {inside}"
    if node_type == "Special":
        kind = node.get("kind", "")
        return style.special_names.get(kind, kind)
    if node_type == "SecondOrder":
        overall = format_atomic_abbrev(node.get("overall", {}), style)
        unit = format_component(node.get("unit", {}), style=style)
        if style.locale == "ja":
            return f"二次{overall}（{unit}:簡略刺激）"
        return f"second-order {overall} ({unit}:brief stimulus)"
    if node_type == "Modifier":
        return _modifier_name(node, style, first_mention)
    if node_type == "AdjustingSchedule":
        return _adjusting_name(node, style)
    if node_type == "InterlockingSchedule":
        return _interlocking_name(node, style)
    if node_type == "AversiveSchedule":
        return _aversive_name(node, style)
    if node_type == "TrialBased":
        return _trial_based_name(node, style)
    if node_type == "AnnotatedSchedule":
        return format_component(
            node.get("expr", {}), style=style, first_mention=first_mention,
        )
    if node_type == "IdentifierRef":
        return f"``{node.get('name', '')}``"
    # Not left out: a missing component would change what the sentence says.
    return f"[{node_type}]" if node_type else ""


def _modifier_name(node: ScheduleNode, style: Style, first_mention: bool) -> str:
    ja = style.locale == "ja"
    modifier = node.get("modifier", "")
    if modifier in ("DRL", "DRH", "DRO"):
        unit = node.get("time_unit")
        value = node.get("value", 0)
        amount = format_duration(value, unit, style) if unit else fmt_val(value)
        return f"{modifier} {amount}"
    if modifier == "PR":
        step, params = pr_parts(node, style)
        return f"{step}漸進比率{params}" if ja else f"{step} progressive-ratio{params}"
    if modifier == "Lag":
        length = int(node.get("length", 1))
        name = f"Lag {fmt_val(node.get('value'))}".rstrip()
        if length == 1:
            return name
        return (
            f"{name}（{length}反応を1系列とする）" if ja
            else f"{name} (sequences of {length} responses)"
        )
    if modifier == "Repeat":
        inner = format_component(
            node.get("inner", {}), style=style, first_mention=first_mention,
        )
        n = int(node.get("value", 1))
        if ja:
            return f"反復{inner}（{n}回）"
        return f"repeated {inner} ({n} repetition{'' if n == 1 else 's'})"
    if modifier == "Pctl":
        target = node.get("pctl_target", "IRT")
        rank = fmt_val(node.get("pctl_rank", 50))
        below = node.get("pctl_dir", "below") == "below"
        window = node.get("pctl_window")
        if ja:
            size = f"、ウィンドウ={int(window)}" if window else ""
            side = "以下" if below else "以上"
            return f"パーセンタイル（{target}の第{rank}百分位{side}{size}）"
        size = f", window={int(window)}" if window else ""
        side = "at or below" if below else "at or above"
        return f"percentile ({target} {side} the {rank}th percentile{size})"
    return ""


def pr_parts(node: ScheduleNode, style: Style) -> tuple[str, str]:
    """The step name of a progressive ratio, and its parameters in parentheses."""
    ja = style.locale == "ja"
    step = node.get("pr_step", "linear")
    names = (
        {"linear": "線形", "hodos": "Hodos", "exponential": "指数", "geometric": "幾何"}
        if ja
        else {"hodos": "Hodos"}
    )
    labels = (
        (("pr_start", "開始値"), ("pr_increment", "増分"), ("pr_ratio", "比率"))
        if ja
        else (("pr_start", "start"), ("pr_increment", "step"), ("pr_ratio", "ratio"))
    )
    params = [
        f"{label}={fmt_val(node[key])}"
        for key, label in labels
        if node.get(key) is not None
    ]
    return names.get(step, step), f" ({', '.join(params)})" if params else ""


def has_attached(node: ScheduleNode) -> bool:
    """Whether a limited hold, a timeout or a response cost is attached."""
    return node.get("limitedHold") is not None or bool(
        node.get("timeout") or node.get("responseCost")
    )


def _attached(node: ScheduleNode, style: Style) -> str:
    # The wording differs from ``decorate_leaf``: that one describes the whole
    # sentence, and a reader must not take this one for it.
    ja = style.locale == "ja"
    parts: list[str] = []
    hold = node.get("limitedHold")
    if hold is not None:
        dur = format_duration(hold, node.get("limitedHoldUnit", "s"), style)
        parts.append(f"リミテッドホールド {dur}" if ja else f"{dur} limited hold")
    timeout = node.get("timeout")
    if timeout:
        dur = format_duration(
            timeout.get("duration", 0), timeout.get("durationUnit", "s"), style,
        )
        reset = bool(timeout.get("resetOnResponse", False))
        if ja:
            kind = "反応で再開する" if reset else "反応で再開しない"
            parts.append(f"{kind}タイムアウト {dur}")
        else:
            parts.append(f"{dur} {'resetting' if reset else 'non-resetting'} timeout")
    cost = node.get("responseCost")
    if cost:
        amount = fmt_val(cost.get("amount", 0))
        unit = cost.get("unit", "token")
        if ja:
            unit = {"token": "トークン", "point": "ポイント"}.get(unit, unit)
            parts.append(f"各反応で{amount}{unit}を除去")
        else:
            plural = "" if amount == "1" else "s"
            parts.append(f"{amount} {unit}{plural} removed per response")
    if not parts:
        return ""
    return f"（{'、'.join(parts)}）" if ja else f" ({', '.join(parts)})"


def _in_parentheses(parts: list[str], style: Style) -> str:
    return f"（{'、'.join(parts)}）" if style.locale == "ja" else f"({'; '.join(parts)})"


def format_quantity(value: dict | None, style: Style) -> str:
    """A ``{value, time_unit}`` object; the unit is optional. Empty for ``None``."""
    if not value:
        return ""
    unit = value.get("time_unit")
    if unit:
        return format_duration(value.get("value") or 0, unit, style)
    return fmt_val(value.get("value"))


def spell_count(n: int, style: Style) -> str:
    if n < style.spell_numbers_below:
        words = {
            2: "two", 3: "three", 4: "four", 5: "five",
            6: "six", 7: "seven", 8: "eight", 9: "nine",
        }
        return words.get(n, str(n))
    return str(n)


def _adjusting_name(node: ScheduleNode, style: Style) -> str:
    ja = style.locale == "ja"
    target = node.get("adj_target", "")
    labels = (
        ("adj_start", "初期値" if ja else "initial value"),
        ("adj_step", "調整幅" if ja else "step"),
        ("adj_min", "下限" if ja else "lower bound"),
        ("adj_max", "上限" if ja else "upper bound"),
    )
    parts = [ADJUSTED["ja" if ja else "en"].get(target, target)]
    parts += [
        f"{label} {format_quantity(node[key], style)}"
        for key, label in labels
        if node.get(key)
    ]
    return f"調整（{'、'.join(parts)}）" if ja else f"adjusting ({', '.join(parts)})"


def _interlocking_name(node: ScheduleNode, style: Style) -> str:
    r0 = fmt_val(node.get("interlock_R0"))
    window = format_quantity(node.get("interlock_T"), style)
    if style.locale == "ja":
        return f"インターロッキング（初期比率 R0={r0}、時間窓 T={window}）"
    return f"interlocking (initial ratio R0={r0}, time window T={window})"


def _aversive_name(node: ScheduleNode, style: Style) -> str:
    ja = style.locale == "ja"
    kind = node.get("kind", "")
    params = node.get("params", {}) or {}
    mode = params.get("mode", "fixed")
    names = {
        "Sidman": ("Sidman avoidance", "Sidman 回避"),
        "DiscrimAv": ("discriminated avoidance", "弁別回避"),
        "Escape": ("free-operant escape", "自由オペラント逃避"),
    }
    longest = (
        ("maximum US duration", "最大 US") if kind == "DiscrimAv"
        else ("maximum exposure", "最大暴露時間")
    )
    labels = (
        ("SSI", ("shock-shock interval", "SS 間隔")),
        ("RSI", ("response-shock interval", "RS 間隔")),
        ("CSUSInterval", ("CS-US interval", "CS-US 間隔")),
        ("ITI", ("intertrial interval", "試行間間隔")),
        ("SafeDuration", ("safe period", "安全期間")),
        ("ShockDuration", ("US duration", "US 持続")),
        ("MaxShock", longest),
    )
    parts = []
    if kind == "DiscrimAv":
        label = AVOIDANCE_MODES["ja" if ja else "en"].get(mode, mode)
        parts.append(f"{label}モード" if ja else f"{label} mode")
    for key, (en_label, ja_label) in labels:
        if params.get(key):
            amount = format_quantity(params[key], style)
            parts.append(f"{ja_label} {amount}" if ja else f"{amount} {en_label}")
    name = names.get(kind, (kind, kind))[1 if ja else 0]
    return f"{name}（{'、'.join(parts)}）" if ja else f"{name} ({', '.join(parts)})"


def mts_delay(node: ScheduleNode, style: Style) -> str:
    """The retention interval of ``MTS``; empty when the sample stays on.

    ``delay=0s`` is the same procedure as no delay.
    """
    delay = node.get("delay")
    return format_duration(delay, node.get("delay_unit", "s"), style) if delay else ""


def mts_correction(node: ScheduleNode) -> tuple[str, int]:
    """The correction mode of ``MTS`` and its limit (0 for none).

    ``correction=false`` is the same procedure as no correction: the mode is empty.
    """
    correction = node.get("correction") or {}
    mode = correction.get("mode", "disabled")
    if mode == "disabled":
        return "", 0
    return mode, int(correction.get("limit", 0))


def _trial_based_name(node: ScheduleNode, style: Style) -> str:
    ja = style.locale == "ja"
    extinction = {"type": "Special", "kind": "EXT"}
    incorrect = node.get("incorrect", extinction)
    outcomes = [("consequence", node.get("consequence", {}))]
    mode = correction = ""
    if node.get("trial_type") == "MTS":
        n = spell_count(node.get("comparisons", 3), style)
        identity = node.get("mts_type") == "identity"
        if ja:
            name = "同一見本合わせ" if identity else "任意見本合わせ"
            parts = [f"比較刺激{n}個"]
        else:
            name = f"{'identity' if identity else 'arbitrary'} matching-to-sample"
            parts = [f"{n} comparison stimuli"]
        delay = mts_delay(node, style)
        if delay:
            parts.append(
                f"見本刺激の消失後の遅延 {delay}" if ja
                else f"{delay} delay from sample offset"
            )
        mode, limit = mts_correction(node)
        if mode == "unlimited":
            correction = (
                "正反応まで修正試行" if ja else "correction trials until correct"
            )
        elif ja:
            correction = f"修正試行 最大{limit}回"
        else:
            correction = f"up to {limit} correction trial{'' if limit == 1 else 's'}"
        labels = {
            "consequence": "正反応" if ja else "correct responses",
            "incorrect": "誤反応" if ja else "incorrect responses",
        }
        outcomes.append(("incorrect", incorrect))
    else:
        window = format_duration(
            node.get("responseWindow", 0), node.get("responseWindowUnit", "s"), style,
        )
        name = "Go/NoGo 弁別" if ja else "Go/NoGo discrimination"
        parts = [f"反応ウィンドウ {window}" if ja else f"{window} response window"]
        labels = {
            "consequence": "Go 試行での反応" if ja else "responses on Go trials",
            "incorrect": "見逃し" if ja else "misses",
            "falseAlarm": "誤警報" if ja else "false alarms",
        }
        outcomes.append(("incorrect", incorrect))
        outcomes.append(("falseAlarm", node.get("falseAlarm", incorrect)))
    for key, outcome in outcomes:
        what = (
            format_component(outcome, style=style) if key == "consequence"
            else _error_outcome(outcome, style)
        )
        parts.append(f"{labels[key]}: {what}")
    if mode:
        parts.append(correction)
    iti = format_duration(node.get("ITI", 0), node.get("ITI_unit", "s"), style)
    parts.append(f"試行間間隔 {iti}" if ja else f"{iti} inter-trial interval")
    inside = _in_parentheses(parts, style)
    return f"{name}{inside}" if ja else f"{name} {inside}"


def is_timeout(node: ScheduleNode) -> bool:
    """A fixed time after an error is a timeout; the engines reject VT and RT."""
    return (
        node.get("domain") == "T" and node.get("dist") == "F" and not has_attached(node)
    )


def _error_outcome(node: ScheduleNode, style: Style) -> str:
    if not is_timeout(node):
        return format_component(node, style=style)
    dur = format_duration(node.get("value", 0), node.get("time_unit", "s"), style)
    return f"{dur}のタイムアウト" if style.locale == "ja" else f"{dur} timeout"


def _compound_params(params: dict, style: Style) -> list[str]:
    """What is set on a compound schedule, one short phrase for each."""
    ja = style.locale == "ja"
    out: list[str] = []

    def change(entry: dict) -> str:
        a, b = entry.get("from"), entry.get("to")
        return f"成分{a}→成分{b}の" if ja else f"from component {a} to component {b}"

    cod = params.get("COD")
    if cod is not None:
        if "value" in cod:
            dur = format_quantity(cod, style)
            out.append(f"切替遅延 {dur}" if ja else f"{dur} changeover delay")
        if cod.get("base"):
            dur = format_quantity(cod["base"], style)
            out.append(f"基本切替遅延 {dur}" if ja else f"{dur} base changeover delay")
        for entry in cod.get("directional", []) or []:
            dur = format_quantity(entry, style)
            out.append(
                f"{change(entry)}切替遅延 {dur}" if ja
                else f"{dur} changeover delay {change(entry)}"
            )
    frco = params.get("FRCO")
    if frco is not None:
        n = fmt_val(frco.get("value", 0))
        out.append(f"{n}反応の固定比率切替" if ja else f"{n}-response fixed-ratio changeover")
    bo = params.get("BO")
    if bo is not None:
        dur = format_quantity(bo, style)
        out.append(
            f"成分間のブラックアウト {dur}" if ja else f"{dur} blackout between components"
        )
    punish = params.get("PUNISH") or {}
    punished = []
    if punish.get("changeover") is not None:
        punished.append(
            ("切替反応" if ja else "changeover responses", punish["changeover"])
        )
    for entry in punish.get("directional", []) or []:
        what = f"{change(entry)}切替" if ja else f"changeovers {change(entry)}"
        punished.append((what, entry.get("schedule", {})))
    for entry in punish.get("component", []) or []:
        n = entry.get("component")
        what = f"成分{n}への反応" if ja else f"responses on component {n}"
        punished.append((what, entry.get("schedule", {})))
    for what, schedule in punished:
        name = format_component(schedule, style=style)
        out.append(f"{what}を {name} で罰" if ja else f"{what} punished under {name}")
    if params.get("target") == "changeover":
        out.append(
            "罰は切替反応だけ" if ja else "punishment of changeover responses only"
        )
    if params.get("count"):
        n = fmt_val(params["count"].get("value"))
        out.append(f"{n}強化のブロック" if ja else f"block of {n} reinforcers")
    if params.get("onset"):
        dur = format_quantity(params["onset"], style)
        out.append(f"{dur} 経過後に開始" if ja else f"onset after {dur}")
    return out


def expand_bindings(node: object, bindings: dict[str, dict]) -> object:
    """Write out the schedules bound with ``let`` everywhere in ``node``.

    A name that is not bound, or that is bound to itself, stays as it is.
    """
    if isinstance(node, list):
        return [expand_bindings(value, bindings) for value in node]
    if not isinstance(node, dict):
        return node
    if node.get("type") == "IdentifierRef" and node.get("name") in bindings:
        name = node["name"]
        rest = {key: value for key, value in bindings.items() if key != name}
        return expand_bindings(bindings[name], rest)
    return {key: expand_bindings(value, bindings) for key, value in node.items()}
