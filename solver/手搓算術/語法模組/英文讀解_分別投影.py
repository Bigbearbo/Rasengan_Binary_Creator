# -*- coding: utf-8 -*-
import re
from dataclasses import dataclass
from 分層.底層 import 世界
from 分層.產出層 import 重複
from 分層.詞形 import 單數
from 英文讀解_七六順位 import _詞數
import 題文正規
_NUM = '(?:[0-9]+|' + '|'.join(_詞數) + ')'
_WORD = '[a-z]+(?:-[a-z]+)*'
_NP = f'{_WORD}(?: {_WORD}){{0,2}}?'
_ACTOR = f'(?P<actor>(?:an?|the) {_WORD}|she|he|they)'
_COUNT = f'(?P<per>{_NUM}) (?P<item>{_WORD})'
_EACH = f'each of (?P<n>{_NUM}) (?P<group>{_NP})'
_PACK = 'packs|puts|places'
_OPEN = re.compile(f'{_ACTOR} (?:{_PACK}) {_COUNT} in {_EACH}')
_INLINE = re.compile(f'{_ACTOR} (?:{_PACK}) {_COUNT} in {_EACH} and (?P<rest>.+)')
_SINGLE = re.compile(f'(?:{_ACTOR} (?:{_PACK}) )?(?P<per>{_NUM}) (?:other )?(?P<item>{_WORD}) in (?:an?) (?P<group>{_NP})')
_REL_TEXT = f'{_WORD} that (?:are|is) {_WORD}'
_REL = re.compile(f'(?P<head>{_WORD}) that (?:are|is) (?P<mod>{_WORD})')
_STOCK_WANT = re.compile(f'how many (?P<item>{_WORD}) (?:are|does (?P<actor>she|he|they|the {_WORD}) (?:pack|put|place)) in the (?P<group>{_REL_TEXT}|{_NP})(?: altogether| in total)?')
_GIVE = re.compile(f'{_ACTOR} (?:hands|gives) {_COUNT} to {_EACH}')
_GET_EACH = re.compile(f'{_EACH} (?:receives|get(?:s)?|is given|are given) {_COUNT}')
_ROSTER = re.compile(f'(?P<left_n>{_NUM}) (?P<left>{_NP}) and (?P<right_n>{_NUM}) (?P<right>{_NP}) (?:are given|receive|get) (?P<item>{_WORD})')
_PER = f'each (?P<group>{_NP}) (?:receives|get(?:s)?|is given) (?P<per>{_NUM})'
_RATES = re.compile(f'(?P<left>{_PER} {_WORD}), (?:whereas|while|and) (?P<right>.+)')
_RATE_ROW = re.compile(f'{_PER}(?: (?P<item>{_WORD}))?')
_GET_WANT = re.compile(f'how many (?P<item>{_WORD}) do (?:all (?P<total_n>{_NUM})|(?:the )?(?:(?P<n>{_NUM}) )?(?P<group>{_NP})) (?:receive|get) (?:altogether|in total)')
_COLLECT = re.compile(f'{_ACTOR} (?P<verb>wraps|packs|collects) {_COUNT} from {_EACH}')
_ALSO = re.compile(f'{_ACTOR} also (?P<verb>wraps|packs|collects) {_COUNT}')
_ACTION_WANT = re.compile(f'how many (?P<item>{_WORD}) are (?P<verb>wrapped|packed|collected)(?:, counting both (?P<left>{_WORD}) and (?P<right>{_WORD}))?')
_PASSIVE = {'wrapped': 'wraps', 'packed': 'packs', 'collected': 'collects'}
_COUNT_UNITS = {'piece', 'object', 'item'}
_CONTRASTS = ({'red', 'orange', 'yellow', 'green', 'blue', 'purple', 'pink', 'white', 'black', 'brown', 'gray'}, {'wooden', 'metal', 'plastic', 'glass'}, {'new', 'returning'}, {'morning', 'afternoon'})

def _number(word):
    return int(word) if word.isascii() and word.isdecimal() else _詞數[word]

def _name(phrase):
    rel = _REL.fullmatch(phrase)
    if rel:
        phrase = f"{rel['mod']} {rel['head']}"
    words = phrase.split()
    return (*words[:-1], 單數(words[-1]))

def _separate_groups(a, b):
    if len(a) != 2 or len(b) != 2 or a[-1] != b[-1] or (a == b):
        return False
    return any(({a[0], b[0]} <= family for family in _CONTRASTS))

@dataclass(frozen=True)
class _Row:
    group: tuple[str, ...]
    item: str
    n: int
    per: int
    source: str

def _row(m, source, *, group=None, count=None, item=None):
    return _Row(() if group == '' else _name(group if group is not None else m['group']), 單數(item if item is not None else m['item']), count if count is not None else _number(m['n']), _number(m['per']), source)

def _answer(rows, selection, why):
    selected = tuple(selection)
    if not selected or any((r.n <= 0 for r in rows)):
        return None
    world = 世界()
    amounts = [重複(world, r.per, r.n) for r in selected]
    return (world.和(amounts).值(), [why, *(f'「{r.source}」→ {r.n} 組 × 每組 {r.per} {r.item} = {amount.值()}' for r, amount in zip(selected, amounts))])

def _same_actor(first, second):
    if second in {'she', 'he', 'they'} or first == second:
        return True
    return first not in {'she', 'he', 'they'} and first.split()[1:] == second.split()[1:]

def _in_containers(facts, want):
    q = _STOCK_WANT.fullmatch(want)
    if not q:
        return None
    source, second = (facts[0], facts[-1])
    if len(facts) == 1:
        m = _INLINE.fullmatch(source)
        second = m['rest'] if m else ''
    else:
        m = _OPEN.fullmatch(source)
    b = _SINGLE.fullmatch(second)
    if not m or not b or (b['actor'] and (not _same_actor(m['actor'], b['actor']))):
        return None
    if q['actor'] and (not _same_actor(m['actor'], q['actor'])):
        return None
    a = _row(m, source)
    b = _row(b, second, count=1)
    if not _separate_groups(a.group, b.group) or a.item != b.item:
        return None
    target, item = (_name(q['group']), 單數(q['item']))
    if len(target) < 2:
        return None
    return _answer((a, b), (r for r in (a, b) if r.group == target and r.item == item), '依問句指定的容器類選取裝入量')

def _recipient_rows(first, second):
    roster, rates = (_ROSTER.fullmatch(first), _RATES.fullmatch(second))
    if roster and rates:
        item = 單數(roster['item'])
        groups = {_name(roster[side]): _number(roster[f'{side}_n']) for side in ('left', 'right')}
        if len(groups) != 2:
            return ()
        rows = []
        for side in ('left', 'right'):
            rate = _RATE_ROW.fullmatch(rates[side])
            if not rate or _name(rate['group']) not in groups or (rate['item'] and 單數(rate['item']) != item):
                return ()
            count = groups[_name(rate['group'])]
            rows.append(_row(rate, f'{first}；{rates[side]}', count=count, item=item))
        return tuple(rows)
    a, b = (_GIVE.fullmatch(first), _GET_EACH.fullmatch(second))
    return (_row(a, first), _row(b, second)) if a and b else ()

def _by_recipients(facts, want):
    q = _GET_WANT.fullmatch(want)
    if not q or len(facts) != 2 or (not (rows := _recipient_rows(*facts))):
        return None
    a, b = rows
    if min(len(a.group), len(b.group)) < 2 or a.group == b.group or a.group[-1] != b.group[-1] or (a.item != b.item) or (a.item != 單數(q['item'])):
        return None
    if q['total_n']:
        if not _ROSTER.fullmatch(facts[0]) or _number(q['total_n']) != a.n + b.n:
            return None
        selected = rows
    else:
        if not _separate_groups(a.group, b.group):
            return None
        target = _name(q['group'])
        selected = tuple((r for r in rows if r.group == target or target == r.group[-1:]))
        if q['n'] and (len(selected) != 1 or _number(q['n']) != selected[0].n):
            return None
    return _answer(rows, selected, '依問句選取收受群組，逐群保留各自的每人量')

def _by_action(facts, want):
    q = _ACTION_WANT.fullmatch(want)
    if not q or len(facts) != 2:
        return None
    first, second = facts
    a, b = (_COLLECT.fullmatch(first), _ALSO.fullmatch(second))
    if not a or not b or a['verb'] != _PASSIVE[q['verb']] or (a['verb'] != b['verb']) or (not _same_actor(a['actor'], b['actor'])):
        return None
    a, b = (_row(a, first), _row(b, second, group='', count=1))
    if a.item == b.item or {a.item, b.item} & _COUNT_UNITS:
        return None
    item = 單數(q['item'])
    if q['left']:
        if item not in _COUNT_UNITS or {單數(q['left']), 單數(q['right'])} != {a.item, b.item}:
            return None
        return _answer((a, b), (a, b), f'按明示的兩個物項合計共同計數單位 {item}')
    return _answer((a, b), (r for r in (a, b) if r.item == item), '依問句選取指定動作的物項')

def 解(question):
    if not re.search('\\beach\\b', question, re.I):
        return None
    *facts, want = tuple((s.strip().rstrip('.?').lower() for s in 題文正規.切句(question, '舊'))) or ('',)
    if len(facts) not in (1, 2):
        return None
    for read in (_in_containers, _by_recipients, _by_action):
        result = read(facts, want)
        if result is not None:
            return result
    return None
