"""Sentences for the annotations that only describe the method.

One function per section. They return full sentences, in English or Japanese,
and an empty list for an annotation that has its sentence elsewhere. ``scope``
is ``"program"``, ``"phase"`` or ``"schedule"``: where the annotation stands.

Free text in an annotation is written as it is; only words with one reading
(``male``, ``3 months``) are translated.
"""

from __future__ import annotations

import re

from ..ast_types import ProgramNode
from ..style import Style
from .annotation_expander import expand_bundled_annotations
from .visitors._common import fmt_val, format_duration, humanize
from .visitors._names import spell_count

# Parameters whose number is in the unit of @clock when it has no unit.
_TIMES = {
    "feeder": "min_cycle",
    "prefeeding": "before",
    "signal": "duration",
    "post_blackout": "duration",
    "random_timer": "every",
    "components": "duration",
}
_AGE = re.compile(r"(\d+(?:\.\d+)?(?:\s*[-–]\s*\d+(?:\.\d+)?)?)\s*(day|week|month|year)s?")
_GROUPS = re.compile(r"groups of (\w+)")
_NUMBERS = {
    "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7",
    "eight": "8", "nine": "9", "ten": "10",
}


def program_annotations(program: ProgramNode) -> list[dict]:
    """The annotations of a program, one for each keyword of a bundle."""
    return expand_bundled_annotations(
        list(program.get("program_annotations", []) or [])
    )


def clock_unit(annotations: list[dict]) -> str:
    """The unit of ``@clock``; seconds without one."""
    for ann in annotations:
        if ann.get("keyword") == "clock":
            return (ann.get("params") or {}).get("unit") or "s"
    return "s"


def with_units(node: object, unit: str) -> object:
    """A copy of ``node`` in which every time of ``_TIMES`` has its unit."""
    if isinstance(node, list):
        return [with_units(value, unit) for value in node]
    if not isinstance(node, dict):
        return node
    node = {key: with_units(value, unit) for key, value in node.items()}
    name = _TIMES.get(str(node.get("keyword", "")))
    params = node.get("params")
    if name and isinstance(params, dict) and isinstance(params.get(name), (int, float)):
        node["params"] = {
            **params, name: {"value": params[name], "time_unit": unit},
        }
    return node


# --- Subjects ----------------------------------------------------------------

def describe_subject(ann: dict, style: Style, *, human: bool = False) -> list[str]:
    ja = style.locale == "ja"
    kw, value, params = _parts(ann)
    if kw == "sex" and value:
        return [_sex(value, ja, human)]
    if kw == "age" and value:
        return [_age(value, ja, human)]
    if kw == "body_weight" and value:
        return [_body_weight(value, params, ja)]
    if kw == "housing" and value:
        return _housing(value, params, ja)
    if kw == "prefeeding" and params.get("amount"):
        return [_prefeeding(params, ja)]
    return []


def _sex(value: str, ja: bool, human: bool) -> str:
    known = {"male": "男性" if human else "雄", "female": "女性" if human else "雌"}
    if value.lower() not in known:
        return (
            f"被験体の性別は次のとおりであった：{value}。" if ja
            else f"The sex of the subjects was as follows: {value}."
        )
    if ja:
        return f"被験体は{known[value.lower()]}であった。"
    return f"The subjects were {value.lower()}."


def _age(value: str, ja: bool, human: bool) -> str:
    match = _AGE.fullmatch(value)
    if ja:
        if match:
            units = {"day": "日齢", "week": "週齢", "month": "か月齢", "year": "歳"}
            return f"被験体は実験開始時に{match[1]}{units[match[2]]}であった。"
        if value.lower() == "adult":
            adult = "成人" if human else "成体"
            return f"被験体は実験開始時に{adult}であった。"
        return f"被験体の実験開始時の齢は次のとおりであった：{value}。"
    if match or value.lower() == "adult":
        old = " old" if match else ""
        return f"The subjects were {value}{old} at the start of the experiment."
    return f"The age of the subjects at the start of the experiment was as follows: {value}."


def _body_weight(level: str, params: dict, ja: bool) -> str:
    basis = str(params.get("basis") or "")
    tolerance = str(params.get("tolerance") or "").lstrip("± ")
    if ja:
        margin = f"（±{tolerance}）" if tolerance else ""
        of = {"free-feeding": "自由摂食時"}.get(basis.lower(), basis)
        base = f"{of}体重の" if of else ""
        return f"被験体の体重を{base}{level}{margin}に維持した。"
    margin = f" (±{tolerance})" if tolerance else ""
    if basis:
        return f"The subjects were maintained at {level} of their {basis} body weights{margin}."
    return f"The subjects were maintained at a body weight of {level}{margin}."


def _housing(value: str, params: dict, ja: bool) -> list[str]:
    cycle = params.get("light_dark")
    alone = value.lower() in ("individual", "individually")
    group = _GROUPS.fullmatch(value.lower())
    if ja:
        if alone:
            first = "被験体は個別に飼育した。"
        elif group:
            size = _NUMBERS.get(group[1], group[1])
            first = f"被験体は{size}匹ずつの群で飼育した。"
        else:
            first = f"被験体の飼育形態は次のとおりであった：{value}。"
        return [first, f"明暗周期は{cycle}であった。"] if cycle else [first]
    on_cycle = f" on a {cycle} light/dark cycle" if cycle else ""
    if alone:
        return [f"The subjects were housed individually{on_cycle}."]
    if group or value.lower() in ("pairs", "groups"):
        return [f"The subjects were housed in {value}{on_cycle}."]
    out = [f"The housing of the subjects was as follows: {value}."]
    if cycle:
        out.append(f"The subjects were kept{on_cycle}.")
    return out


def _prefeeding(params: dict, ja: bool) -> str:
    amount = str(params["amount"])
    before = _amount(params.get("before"))
    if ja:
        when = f"各セッションの{before}前に" if before else "各セッションの前に"
        return f"{when}{amount}の餌を与えた。"
    food = amount if " of " in amount else f"{amount} of food"
    return f"The subjects were given {food} {before + ' ' if before else ''}before each session."


# --- Apparatus ---------------------------------------------------------------

def describe_apparatus(ann: dict, style: Style, *, scope: str = "program") -> list[str]:
    ja = style.locale == "ja"
    kw, value, params = _parts(ann)
    if kw == "feeder" and value:
        return [_feeder(value, params, ja)]
    if kw == "retracted" and value:
        return [_retracted(humanize(value), str(params.get("during") or ""), scope, ja)]
    return []


def _feeder(name: str, params: dict, ja: bool) -> str:
    details = [
        (("位置" if ja else "position"), params.get("position")),
        (("呈示中の照明" if ja else "light during delivery"), params.get("light")),
        (
            ("呈示の最短間隔" if ja else "shortest time between deliveries"),
            _amount(params.get("min_cycle")),
        ),
    ]
    if ja:
        inside = "、".join(f"{label}：{text}" for label, text in details if text)
        inside = f"（{inside}）" if inside else ""
        return f"強化子の呈示には{name}{inside}を使用した。"
    texts = [f"{label}: {text}" for label, text in details if text]
    if name[0].islower():
        device = f"{_article(name)} {name}"
    else:  # a model, not a kind of device
        device = "a feeder"
        texts.insert(0, name)
    inside = f" ({'; '.join(texts)})" if texts else ""
    return f"Reinforcers were delivered by {device}{inside}."


def _retracted(name: str, during: str, scope: str, ja: bool) -> str:
    if ja:
        bare = during.removeprefix("the ")
        bare = {"intertrial interval": "試行間間隔", "inter-trial interval": "試行間間隔"}.get(
            bare, bare
        )
        if not bare:
            whole = "このフェーズを通して" if scope == "phase" else "実験を通して"
            return f"{whole}、{name}を引き込んだ。"
        return f"{bare}の間、{name}を引き込んだ。"
    if not re.match(r"(?:the|both|all|each|every|an?)\b", name, re.IGNORECASE) and (
        not name[-1].isdigit()
    ):
        name = f"the {name}"
    # "the left lever" and "each of the levers" are singular.
    plural = name.endswith("s") and not re.match(r"(?:each|every)\b", name, re.IGNORECASE)
    when = f"during {during}" if during else (
        "throughout the phase" if scope == "phase" else "throughout the experiment"
    )
    return f"{name[0].upper()}{name[1:]} {'were' if plural else 'was'} retracted {when}."


# --- Procedure ---------------------------------------------------------------

def describe_procedure(ann: dict, style: Style, *, scope: str = "program") -> list[str]:
    """Everything of the procedure except ``@pretraining``, which comes first."""
    ja = style.locale == "ja"
    kw, value, params = _parts(ann)
    if kw == "signal" and value:
        texts = [humanize(value), params.get("level"), _amount(params.get("duration"))]
        inside = ("、" if ja else ", ").join(str(text) for text in texts if text)
        if ja:
            return [f"各強化子とともに刺激（{inside}）を呈示した。"]
        return [f"Each reinforcer was presented together with a stimulus ({inside})."]
    if kw == "post_blackout" and params.get("duration"):
        length = _quantity(params["duration"])
        dur = format_duration(*length, style)
        if ja:
            return [
                f"各強化子の終了後に{dur}のブラックアウトを設け、"
                "その間スケジュールは有効でなかった。"
            ]
        return [
            f"A {dur} blackout followed the end of each reinforcer, and the schedule "
            "was not in effect during it."
        ]
    if kw == "random_timer" and params.get("every") and params.get("p") is not None:
        every, p = _amount(params["every"]), fmt_val(params["p"])
        if ja:
            return [
                f"ランダムな間隔は、{every}ごとに確率{p}で強化子を用意して作った。"
            ]
        return [
            "Random intervals were generated by setting up a reinforcer with a "
            f"probability of {p} every {every}."
        ]
    if kw == "session_days" and ann.get("positional") is not None:
        return [_session_days(ann["positional"], ja)]
    if kw == "exposures" and ann.get("positional") is not None:
        n = int(ann["positional"])
        if ja:
            return [f"{'このフェーズ' if scope == 'phase' else '各条件'}は{n}回実施した。"]
        what = "This phase" if scope == "phase" else "Each condition"
        return [f"{what} was given {_times(n, style)}."]
    if kw == "counterbalance" and value:
        if ja:
            return [f"次の点を被験体間でカウンターバランスした：{value}。"]
        return [f"The following was counterbalanced across subjects: {value}."]
    if kw == "components":
        return _components(params, style)
    if kw in ("reinforcer", "consequentStimulus"):
        return _clock_resume(params.get("clock_resume"), ja)
    return []


def describe_pretraining(ann: dict, style: Style) -> list[str]:
    if ann.get("keyword") != "pretraining":
        return []
    ja = style.locale == "ja"
    params = ann.get("params") or {}
    given: list[str] = []
    absent: list[str] = []
    for key, en_name, ja_name in (
        ("magazine", "magazine training", "マガジン訓練"),
        ("lever", "lever-press training", "レバー押し訓練"),
    ):
        amount = params.get(key)
        if amount is None:
            continue
        if amount == 0 or str(amount).lower() == "none":
            absent.append(ja_name if ja else f"no {en_name}")
        elif isinstance(amount, (int, float)):
            n = fmt_val(amount)
            given.append(
                f"{ja_name}を{n}日間" if ja
                else f"{n} day{'' if n == '1' else 's'} of {en_name}"
            )
        else:
            given.append(f"{ja_name}（{amount}）を" if ja else f"{en_name} ({amount})")
    out: list[str] = []
    if given or absent:
        if ja:
            clauses = []
            if given:
                clauses.append("、".join(given) + ("行い" if absent else "行った"))
            if absent:
                clauses.append("と".join(absent) + "は行わなかった")
            out.append(f"最初のフェーズの前に、{'、'.join(clauses)}。")
        else:
            out.append(
                "Before the first phase, the subjects received "
                f"{' and '.join(given + absent)}."
            )
    criterion = params.get("criterion")
    if criterion:
        out.append(
            f"事前訓練は次の基準で終了した：{criterion}。" if ja
            else f"Pretraining ended at the following criterion: {criterion}."
        )
    return out


def _session_days(days: int | str, ja: bool) -> str:
    if isinstance(days, (int, float)):
        n = int(days)
        if ja:
            return f"セッションは週{n}日実施した。"
        return f"Sessions were conducted {n} day{'' if n == 1 else 's'} per week."
    if ja:
        if days.lower() == "daily":
            return "セッションは毎日実施した。"
        return f"セッションの実施日は次のとおりであった：{days}。"
    if days.lower() == "daily":
        return "Sessions were conducted daily."
    return f"The days with a session were as follows: {days}."


def _components(params: dict, style: Style) -> list[str]:
    ja = style.locale == "ja"
    out: list[str] = []
    duration = _amount(params.get("duration"))
    if duration:
        out.append(
            f"成分の1回の呈示は{duration}であった。" if ja
            else f"Each presentation of a component lasted {duration}."
        )
    order = params.get("order")
    most = params.get("max_in_a_row")
    if order == "fixed":
        out.append(
            "成分は固定した順序で呈示した。" if ja
            else "Components were presented in a fixed order."
        )
    elif order == "random":
        if ja:
            limit = (
                "" if most is None
                else "、同じ成分は続けて呈示しなかった" if most == 1
                else f"、同じ成分が続くのは{int(most)}回までとした"
            )
            out.append(f"成分はランダムな順序で呈示し{limit}。" if limit
                       else "成分はランダムな順序で呈示した。")
        else:
            limit = (
                "" if most is None
                else ", and the same component was never presented twice in a row"
                if most == 1
                else ", and the same component was presented no more than "
                f"{spell_count(int(most), style)} times in a row"
            )
            out.append(f"Components were presented in random order{limit}.")
    count = params.get("per_session")
    if count is not None:
        out.append(
            f"各成分を1セッションに{int(count)}回呈示した。" if ja
            else f"Each component was presented {_times(int(count), style)} per session."
        )
    at_end = {
        "finish": (
            "the component continued until the reinforcer was over",
            "強化子が終わるまでその成分を続けた",
        ),
        "cut": ("the component ended at once", "直ちにその成分を終えた"),
    }.get(str(params.get("at_end")))
    if at_end:
        out.append(
            "強化遅延中または強化子の呈示中に成分の時間が終わった場合は、"
            f"{at_end[1]}。" if ja
            else "When the time of a component ended during a delay of reinforcement "
            f"or a reinforcer, {at_end[0]}."
        )
    unobtained = {
        "keep": (
            "was held for the next presentation of that component",
            "、その成分の次の呈示まで保持した",
        ),
        "cancel": ("was canceled", "取り消した"),
    }.get(str(params.get("unobtained")))
    if unobtained:
        out.append(
            f"用意されたが成分の終了までに得られなかった強化子は{unobtained[1]}。" if ja
            else "A reinforcer that was set up but not obtained before its component "
            f"ended {unobtained[0]}."
        )
    return out


def _clock_resume(when: str | None, ja: bool) -> list[str]:
    moments = {
        "delivery": ("the reinforcer was delivered", "強化子が呈示された"),
        "availability": (
            "the reinforcer became available", "強化子が得られるようになった",
        ),
        "post_consumption": (
            "the consumption of the reinforcer was over", "強化子の摂取が終わった",
        ),
    }
    if when not in moments:
        return []
    if ja:
        return [
            "強化子が用意された後、スケジュールの時計は"
            f"{moments[when][1]}時点で再び進めた。"
        ]
    return [
        "After a reinforcer was set up, the clock of the schedule resumed when "
        f"{moments[when][0]}."
    ]


# --- Helpers -----------------------------------------------------------------

def _parts(ann: dict) -> tuple[str, str, dict]:
    value = ann.get("positional")
    return (
        str(ann.get("keyword", "")),
        "" if value is None else str(value).strip(),
        ann.get("params") or {},
    )


def _quantity(value: dict | float) -> tuple[float, str]:
    if isinstance(value, dict):
        return value.get("value", 0), value.get("time_unit") or "s"
    return value, "s"


def _amount(value: dict | float | None) -> str:
    """A time that does not stand before a noun: "30 min", not "30-min"."""
    if value is None:
        return ""
    number, unit = _quantity(value)
    return f"{fmt_val(number)} {unit}" if number else ""


def _times(n: int, style: Style) -> str:
    return {1: "once", 2: "twice"}.get(n) or f"{spell_count(n, style)} times"


def _article(name: str) -> str:
    return "an" if name[0] in "aeio" else "a"
