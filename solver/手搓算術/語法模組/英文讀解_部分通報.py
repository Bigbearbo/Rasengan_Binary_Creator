"""Describe lexical evidence left in an unread clause. Never call a solver."""

from functools import lru_cache
import re


_丟失句 = re.compile(r"^【丟失】第 (\d+) 句讀不出（.*?），裡面的數量沒進等式：(.+)$")
_字 = re.compile(r"[A-Za-z]+(?:-[A-Za-z]+)*")
_數字 = re.compile(r"(?<!\w)(?:\$\s*)?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+|/\d+)?(?:\s*%)?(?![\w/])")
_量詞 = re.compile(r"\b(?:one|half|twice|thrice|a quarter|a third)\b", re.I)
_製造 = re.compile(r"\b(?:make|makes|made|making|build|builds|built|produce|produces|produced)\b", re.I)
_每 = re.compile(r"\b(?:each|per|every)\b", re.I)
_容納 = re.compile(r"\b(?:hold|holds|contain|contains|accommodate|accommodates)\b", re.I)
_比較 = re.compile(r"\b(?:more|less|fewer|taller|shorter|longer|heavier|lighter)\b", re.I)
_比較參照 = re.compile(r"\b(?:than|as)\b", re.I)
_製造前綴 = re.compile(r"\b(?:(?:needed|required|used)\s+to|it\s+takes)\b", re.I)
_時間 = re.compile(r"\b(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?|(?:weekend|morning|afternoon|evening|night)s?|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b", re.I)
_人名前 = re.compile(r"\b(?:to|from|with|for|and)\s+$", re.I)
_所有格 = re.compile(r"['’]s\b")
_主詞後 = frozenset("is are was were has have had can could does did will would".split())
_非量單位 = frozenset("a an the of to in at for from and or as on per each every than was is are were has have had did does do will should may can could such times more less fewer not now later".split())


@lru_cache(maxsize=4)
def _詞表(詞們, 載):
    from 單位.表 import fixed_table

    tables = {kind: set(map(str.casefold, 詞們(kind))) for kind in ("容器", "得動詞", "失動詞")}
    morphology = 載("語法模組_語形還原", ("語形", "還原.py"))
    if morphology:
        irregular = morphology.表()["動詞例外"]
        for kind in ("得動詞", "失動詞"):
            table = tables[kind]
            forms = {word for word, candidates in irregular.items() if any(c["原形"] in table for c in candidates)}
            table.update(forms)
    return tables, fixed_table()


def _量(句, 數詞, 動詞, 排除):
    matches = sorted((m for p in (_數字, 數詞, _量詞) for m in p.finditer(句)),
                     key=lambda m: (m.start(), -m.end()))
    quantities, objects = [], []
    end = 0
    for m in matches:
        if m.start() < end:
            continue
        end = m.end()
        raw = m[0]
        tail = 句[end:]
        adjacent = re.match(r"[ \t-]+([A-Za-z]+(?:-[A-Za-z]+)*)\b", tail)
        if adjacent and not raw.endswith("%") and not raw.startswith("$"):
            unit = adjacent[1]
            if unit.casefold() not in _非量單位 | 動詞 | 排除 and not _製造.fullmatch(unit):
                raw += adjacent[0]
                objects.append(unit)
        quantities.append(raw)
    return quantities, objects


def _欄(句, 數詞, 詞們, 名掃, 載):
    tables, unit_table = _詞表(詞們, 載)
    tokens = list(_字.finditer(句))
    receivers, actors = 名掃([句])
    names = actors | receivers.get(0, set())
    verbs = tables["得動詞"] | tables["失動詞"]
    quantity, objects = _量(句, 數詞, verbs, names)
    obj = {s.casefold() for s in objects}
    nouns, motions, families = [], [], []
    for i, token in enumerate(tokens):
        word, key = token[0], token[0].casefold()
        next_word = tokens[i + 1][0].casefold() if i + 1 < len(tokens) else ""
        unit = unit_table.lookup(key)
        person_context = (i == 0 or _所有格.match(句, token.end()) or _人名前.search(句[:token.start()])
                          or next_word in _主詞後 or next_word in verbs)
        if _時間.fullmatch(word):
            nouns.append(f"{word}=時間")
        elif key in tables["容器"] or key.removesuffix("s") in tables["容器"]:
            nouns.append(f"{word}=容器")
        elif unit and key in obj:
            nouns.append(f"{word}={unit.dim}單位")
        elif key in names and key not in verbs and person_context:
            nouns.append(f"{word}=人名線索")
        elif key in obj:
            nouns.append(f"{word}=物")
        if _製造.fullmatch(word):
            motions.append(f"{word}=製造")
        # Try the adjacent phrase before the bare word, without changing spelling.
        pair = ""
        if i + 1 < len(tokens) and 句[token.end():tokens[i + 1].start()].isspace():
            pair = f"{key} {next_word}"
        for label in ("得", "失"):
            table = tables[label + "動詞"]
            plural_stems = (key.removesuffix("s"), key.removesuffix("es")) if key.endswith("s") else ()
            if pair in table:
                motions.append(f"{句[token.start():tokens[i + 1].end()]}={label}")
            elif key in table or any(stem in table for stem in plural_stems):
                motions.append(f"{word}={label}")

    if quantity and _製造.search(句):
        families.append("製造用量：命中製造詞，" + ("材料／成品待綁定" if _製造前綴.search(句) else "缺材料用量前綴"))
    if quantity and (_每.search(句) or _容納.search(句)):
        families.append("每件乘：" + ("命中每件詞，件與量待綁定" if _每.search(句) else "命中容納詞，缺「每」"))
    if quantity and _比較.search(句):
        families.append("關係量：命中比較詞，" + ("比較兩端待綁定" if _比較參照.search(句) else "缺比較參照詞"))

    return [f"{label} [{', '.join(list(dict.fromkeys(values))[:limit]) or '—'}]"
            for label, values, limit in (("數量", quantity, 6), ("名詞", nouns, 6), ("動詞", motions, 5), ("近似族", families, 3))]


def 附記(result, *, 數詞, 詞們, 名掃, 載):
    lines = []
    for step in result.get("過程", ()):
        match = _丟失句.fullmatch(step)
        if match:
            number, clause = match.groups()
            lines.append(f"【可讀】第 {number} 句：" + "｜".join(_欄(clause, 數詞, 詞們, 名掃, 載)))
    if lines:
        result["通報"] = [*(result.get("通報") or ()), *lines]
