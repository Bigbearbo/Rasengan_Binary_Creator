# -*- coding: utf-8 -*-
import re
from dataclasses import dataclass
from functools import lru_cache
import 規則語言
import 引擎請求開關
from 分層.底層 import 世界
from 分層.產出層 import 重複
from 分層.詞形 import 單數
from 思考迴圈 import _數詞
import 題文正規
_N = '(?:[0-9]+|' + '|'.join(sorted(_數詞, key=len, reverse=True)) + ')'
_WORD = '[a-z]+(?:-[a-z]+)*'
_NP = f'{_WORD}(?: {_WORD}){{0,2}}?'
_ACTOR = f'(?:(?:an?|the) {_NP}|{_WORD}|{_WORD} {_WORD})'
_TOTAL = f'(?P<total>{_N}) (?P<item>{_NP})'
_GROUPS = f'(?P<count>{_N}) (?P<group>{_NP})'
_EQUAL = '(?:equally|evenly)'
_EQUAL_TAIL = f'(?:sharing them {_EQUAL}|(?:putting|placing) the same number (?:on|in) each|with the same number (?:going to|in|on|for) each(?: (?P<each>{_NP}))?|so that each (?P<so_each>{_NP}) (?:gets|receives|holds|contains) the same number)'
_TAIL = f'(?:,? (?P<tail>{_EQUAL_TAIL}))?'
_PEOPLE = re.compile(f'(?P<actor>{_ACTOR}) (?:gives|gave|hands|handed|distributes|distributed|shares|shared|divides|divided|splits|split) {_TOTAL} (?P<equal>{_EQUAL} )?(?:to|among|between) {_GROUPS}{_TAIL}')
_PACK = re.compile(f'(?P<actor>{_ACTOR}) (?:puts|put|places|placed|sets|set|packs|packed|divides|divided|sorts|sorted) {_TOTAL} (?P<equal>{_EQUAL} )?(?:into|among|on) {_GROUPS}{_TAIL}')
_PASSIVE = re.compile(f'{_TOTAL} (?:are|were) (?:divided|shared|split|distributed|packed) (?P<equal>{_EQUAL} )(?:among|between|into) {_GROUPS}')
_JOINT = re.compile(f'{_GROUPS} (?:divide|divided|share|shared|split) {_TOTAL} (?P<equal>{_EQUAL})')
_RECEIVE_EQUAL = re.compile(f'{_GROUPS} (?:receive|received|get|got) (?P<equal>equal shares) of {_TOTAL}')
_LABEL = f'(?P<label>{_WORD}(?: {_WORD})?)'
_FORM = '(?:is for|is assigned to|is intended for|is marked for|is labeled for)'
_TAG = re.compile(f'one (?P<group>{_NP}) {_FORM} {_LABEL}')
_WANT_MARK = re.compile(f'how many (?P<item>{_NP}) are in the (?P<group>{_NP}) (?:that |which ){_FORM} {_LABEL}')
_ACTIVITY = '(?:works on|is on|belongs to|is a member of)'
_ONLY = re.compile(f', only one of which (?P<role>{_WORD}(?: {_WORD}){{0,4}})$')
_WANT_ROLE = re.compile(f'how many (?P<item>{_NP}) does the (?P<group>{_NP}) (?:that|which) (?P<role>{_WORD}(?: {_WORD}){{0,4}}) (?:get|receive)')
_WANT_MEMBER = re.compile(f'how many (?P<item>{_NP}) does the (?P<group>{_NP}) (?:that|which) {_LABEL} (?P<rel>{_ACTIVITY}) (?:get|receive)')
_WANT_VISITOR = re.compile(f'if {_ACTOR} (?:goes to|visits|enters) (?:just |only )?one of the (?P<group>{_NP}), how many (?P<item>{_NP}) (?:are|were) set aside for that (?P<again>{_NP})')
_WANT_ARRIVAL = re.compile(f'how many (?P<item>{_NP}) does (?P<actor>{_ACTOR}) (?:put|place|pack) in whichever (?P<group>{_NP}) (?:reaches|arrives at) the {_NP} first')
_SCOPE_TAG = re.compile(f'{_GROUPS} (?:is for|are for|is assigned to|are assigned to|works at|work at) {_NP}')
_SCOPE_SWITCH = '英文讀解_均分範圍'

@lru_cache(maxsize=4)
def _scope_questions(total, rest):
    scope = f'(?:all (?:the )?(?:(?P<all_n>{_N}) )?|the (?:(?P<rest>{rest}) (?:(?P<rest_n>{_N}) )?)?)'
    target = f'{scope}(?P<group>{_NP})'
    return (re.compile(f'how many (?P<item>{_NP}) (?:are|go|went) (?:in|on) {target} {total}'), re.compile(f'how many (?P<item>{_NP}) do {target} (?:get|receive) {total}'))

@lru_cache(maxsize=4)
def _questions(selection):
    return (re.compile(f'how many (?P<item>{_NP}) does {selection} (?P<group>{_NP}) (?:receive|get|hold|contain)'), re.compile(f'how many (?P<item>{_NP}) are (?:in|on) {selection} (?P<group>{_NP})'), re.compile(f'{_LABEL} (?P<rel>{_ACTIVITY}) {selection} (?P<group>{_NP})'))

def _number(word):
    return int(word) if word.isdecimal() else _數詞[word]

def _name(phrase):
    words = phrase.split()
    return (*words[:-1], 單數(words[-1]))

def _is_same(asked, recorded):
    asked = _name(asked)
    recorded = _name(recorded)
    return asked == recorded or asked == recorded[-1:]

def _actor(phrase):
    return re.sub('^(?:an?|the) ', '', phrase)

@dataclass(frozen=True)
class _Division:
    total: int
    groups: int
    item: str
    group: str
    actor: str | None
    role: str | None

def _distribution(fact, scope=False):
    role = _ONLY.search(fact)
    body = fact[:role.start()] if role else fact
    patterns = (_PEOPLE, _PACK, _PASSIVE, _JOINT)
    if scope:
        patterns += (_RECEIVE_EQUAL,)
    for pattern in patterns:
        match = pattern.fullmatch(body)
        if not match:
            continue
        slots = match.groupdict()
        if not (slots.get('equal') or slots.get('tail')):
            continue
        each = slots.get('each') or slots.get('so_each')
        if each and (not _is_same(each, match['group'])):
            continue
        total, groups = (_number(match['total']), _number(match['count']))
        if role:
            words = role['role'].split()
            if any((w in _數詞 or w in {'no', 'not', 'never', 'extra', 'more', 'fewer', 'less', 'additional', 'instead'} or 單數(w) == _name(match['item'])[-1] for w in words)):
                return None
        if groups > 0 and total % groups == 0:
            return _Division(total, groups, match['item'], match['group'], slots.get('actor'), role['role'] if role else None)
    return None

def _selection(facts, question, division):
    phrasing = 規則語言.編譯('均分·任意一份問')
    receive, hold, member = _questions(phrasing)
    if len(facts) == 1:
        for pattern in (receive, hold):
            match = pattern.fullmatch(question)
            if match and _is_same(match['group'], division.group):
                return (match, '問同一次等分的其中任一份')
        role = _WANT_ROLE.fullmatch(question)
        if role and role['role'] == division.role and _is_same(role['group'], division.group):
            return (role, f'選取正好一個具「{division.role}」條件的群組')
        visit = _WANT_VISITOR.fullmatch(question)
        if visit and _name(visit['group']) == _name(visit['again']) and _is_same(visit['group'], division.group):
            return (visit, '到場條件指向同一次等分中的一個場所')
        arrive = _WANT_ARRIVAL.fullmatch(question)
        if arrive and division.actor and _is_same(_actor(arrive['actor']), _actor(division.actor)) and _is_same(arrive['group'], division.group):
            return (arrive, '到達順序選取同一次等分中的一個容器')
        return None
    tag = _TAG.fullmatch(facts[1])
    ask = _WANT_MARK.fullmatch(question)
    if tag and ask and (tag['label'] == ask['label']) and (_name(tag['group']) == _name(ask['group'])) and _is_same(tag['group'], division.group):
        return (ask, f'「{facts[1]}」標記同一次等分中的一份，仍保留其份量')
    tag = member.fullmatch(facts[1])
    ask = _WANT_MEMBER.fullmatch(question)
    if tag and ask and (tag['label'] == ask['label']) and (tag['rel'] == ask['rel']) and (_name(tag['group']) == _name(ask['group'])) and _is_same(tag['group'], division.group):
        return (ask, f'「{facts[1]}」指認同一次等分中的一組')
    return None

def _scope(facts, question, division, world):
    total = 規則語言.編譯('均分·合量問')
    rest = 規則語言.編譯('均分·其餘')
    place, recipients = _scope_questions(total, rest)
    match = place.fullmatch(question) or recipients.fullmatch(question)
    if not match or not _is_same(match['group'], division.group):
        return None
    excluded = 1 if division.role else None
    if len(facts) == 2:
        tag = _SCOPE_TAG.fullmatch(facts[1])
        if excluded is not None or not tag or (not _is_same(tag['group'], division.group)):
            return None
        excluded = _number(tag['count'])
        if not 0 < excluded <= division.groups:
            return None
    if not match['rest']:
        if match['all_n'] and _number(match['all_n']) != division.groups:
            return None
        return (match, division.groups, f'問同一次等分的全部 {division.groups} 份')
    if excluded is None or excluded >= division.groups:
        return None
    remaining = int(str(world.差(division.groups, excluded).值()))
    if match['rest_n'] and _number(match['rest_n']) != remaining:
        return None
    return (match, remaining, f'同一次分配共 {division.groups} 份，扣除明示的 {excluded} 份，所求為其餘 {remaining} 份')

def 解(q):
    scope = 引擎請求開關.取(_SCOPE_SWITCH) not in (False, '0', 'false')
    if not scope and (not re.search('\\b(?:one|for|assigned|intended|whichever)\\b', q, re.I)):
        return None
    if not re.search('\\bhow many\\b', q, re.I):
        return None
    original = tuple((s.strip().rstrip('.?') for s in 題文正規.切句(q, '舊')))
    if len(original) not in (2, 3):
        return None
    *facts, question = (s.casefold() for s in original)
    division = _distribution(facts[0], scope)
    if division is None:
        return None
    world = 世界()
    if (result := _selection(facts, question, division)):
        selected, why = result
        count = None
    elif scope and (result := _scope(facts, question, division, world)):
        selected, count, why = result
    else:
        return None
    if not _is_same(selected['item'], division.item):
        return None
    share = world.除(division.total, division.groups).值()
    steps = [f'「{original[0]}」確定同一次等分', why, f'{division.total} {division.item} ÷ {division.groups} {division.group} = {share}']
    if count is None:
        return (share, steps)
    answer = 重複(world, share, count).值()
    return (answer, steps + [f'每份 {share} {division.item} × {count} 份 = {answer}'])
