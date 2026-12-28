# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 占位讀者
import 單位換算
import 詞形
from 基本 import 換寫
from 讀者寫行 import 一句
_表 = json.loads(Path(__file__).with_name('容量讀者.json').read_text(encoding='utf-8'))
_冠 = "(?:the|a|an|each|every|one|this|that|his|her|their|its|my|our|any|[A-Z][a-z]+(?:'s|’s))"
_代 = '(?:it|they|he|she)'
_停 = set('in on at inside into for to by and but that which who when if with from per each every a an the or so because while before after until of is are was were can could during'.split()) | set(_表['不接'])
_多 = '(?:' + '|'.join(sorted(_表['最多'], key=len, reverse=True)) + ')'
_上限 = '(?:' + '|'.join(sorted(_表['上限詞'], key=len, reverse=True)) + ')'
_一次 = '|'.join(sorted(_表['一次'], key=len, reverse=True))
_趟詞 = '|'.join(sorted(_表['趟詞'], key=len, reverse=True))
_現有詞 = '|'.join(sorted(_表['現有副詞'], key=len, reverse=True))
_名段 = '(?:(?!(?:that|which|who|with|and|or|of|in|on|at|has|have|had|is|are|was|were|can|could)\\b)[A-Za-z][A-Za-z-]*)(?: (?!(?:that|which|who|with|and|or|of|in|on|at|has|have|had|is|are|was|were|can|could|only)\\b)[A-Za-z][A-Za-z-]*){0,3}'

@lru_cache(maxsize=1)
def _式們() -> dict:

    def 或(詞們):
        return '(?:' + '|'.join(sorted(詞們, key=len, reverse=True)) + ')'
    單 = lambda v: 詞形.動詞變化(v)
    本 = {f for v in _表['本來就是裝得下'] for f in (v, *單(v).values()) if not f.endswith('ing')}
    裝著 = {f for v in _表['裝著'] for f in (v, *單(v).values()) if not f.endswith('ing')}
    裝動名 = {f for v in _表['裝'] for f in 單(v).values() if f.endswith('ing')}
    分裝 = {f for v in _表['分裝'] for f in (v, *單(v).values()) if not f.endswith('ing')}
    副 = '(?: (?:only|each|both|now|safely|comfortably|also|still|all))*'
    return {'裝': re.compile(f"(?<=[A-Za-z]) {或(裝著)}(?= {_上限} \\d)|\\b(?:can|could|(?:is|are|was|were) able to){副} (?:{或(_表['裝'])})\\b|\\b(?:is|are|was|were) capable of {或(裝動名)}\\b|\\b(?:must|has to|should) (?:{或(_表['裝'])})(?= exactly \\d)|(?<=[a-z]) {或(本)}(?= (?:{_多} )?(?:\\d|x\\b|[a-z]+(?:-[a-z]+)? [a-z]))(?! (?:for|in|on|at|of|are|is|were|was|and|or)\\b)"), '擺': re.compile(f"\\b(?:can|could|may){副} (?:{或(_表['擺'])}|be (?:safely )?{或(_表['被擺'])})(?: up| down)?(?= (?:in|on|inside|into|at)\\b)"), '空間': re.compile(f"\\b(?:has|have|had|with) (?:enough |a |an |only |a total |a maximum |a max |a full |a seating |a storage |a carrying |a passenger |a loading )*{或(_表['空間'])} (?:for|of|to {或(_表['裝'])})\\b"), '容量是': re.compile('\\b(?:capacity|maximum load|max load|limit)(?: of (?P<誰>[^,]+?))? (?:is|was)\\b'), '否裝': re.compile(f"\\b(?:(?:cannot|can't|can not|could not|couldn't|(?:is|are|was|were) not able to|(?:isn't|aren't|wasn't|weren't) able to) {或(_表['裝'])}|(?:is|are|was|were) incapable of {或(裝動名)})\\b"), '裝成': re.compile(f'(?:Then,? |Finally,? |After that,? )?(?P<主>[A-Z][a-z]+|(?:[Tt]he|[Aa]n?) [a-z]+) (?:then |now |later |also )?{或(分裝)} (?P<物>them|it|all (?:of )?(?:the |his |her |their |its )?(?:remaining )?[a-z]+(?: [a-z]+)?|(?:the|his|her) remaining [a-z]+) (?:up )?(?:into|in) (?P<箱>[a-z]+) (?:of (?P<每>\\d+)|(?:with a (?:max |maximum )?capacity of|of {_上限}|that (?:can )?hold(?: {_上限})?) (?P<每二>\\d+)(?: (?P<物二>[a-z]+))? each)\\.?$')}

class _不懂(Exception):
    pass

def _數後的物(句: str, d) -> tuple:
    j, 段 = (d.位 + len(d.字), [])
    while (m := re.compile(' ([a-z]+(?:-[a-z]+)*|mL|L)\\b').match(句, j)):
        if m[1] in ('home', 'back', 'away') and 段:
            break
        if m[1] in _停 and (not (m[1] == 'of' and 段 and re.match(' (?!the\\b|his\\b|her\\b|their\\b|them\\b|each\\b|space\\b|room\\b)[a-z]+', 句[m.end():]))) or m[1].endswith('ly'):
            break
        段.append(m.span(1))
        j = m.end()
    if len(段) > 5:
        raise _不懂(d.字)
    return (段[0][0], 段[-1][1]) if 段 else None

def _尾(筆, 起: int) -> None:
    餘 = 筆.句[起:].rstrip(' .,;').lstrip(' ,;')
    止 = len(筆.句.rstrip(' .,;'))
    while 餘:
        if (m := re.match(f'(?:{_一次})\\b', 餘)):
            pass
        elif (m := re.match(f"(?:{'|'.join(_表['另外的人'])}) (?:its|the|a) [a-z]+$", 餘)):
            pass
        elif (m := re.match('(?:in|on|at|inside|to|into|for|of) (?:(?:it|them|space|capacity|weight|storage)\\b|(?:(?:the|a|an|its|his|her|their|each|every|one|any) )?[a-z]+(?: [a-z]+)?$)', 餘)):
            pass
        elif (m := re.match('(?:each|apiece|total|maximum|max|home|back|away)\\b', 餘)):
            pass
        else:
            raise _不懂(餘.split()[0])
        筆.用到('地方、一次', 止 - len(餘), 止 - len(餘) + m.end())
        餘 = 餘[m.end():].lstrip(' ,')

def _誰(筆, 起: int, 迄: int):
    文 = 筆.句[起:迄]
    左 = len(文) - len(文.lstrip(' ,'))
    文, 起 = (文.strip(' ,'), 起 + 左)
    if (m := re.fullmatch(f'(?i:{_代})', 文)):
        return 筆.空('東西' if 文.lower() in ('it', 'they') else '人', 起, 文)
    if re.fullmatch('[A-Z][a-z]+', 文) and (not re.fullmatch(_冠, 文, re.I)):
        return 筆.名(起, 起 + len(文))
    if (m := re.fullmatch(f'(?:(?i:each|every|any|one) (?:of )?)?(?:(?i:{_冠}) )?(?P<名>{_名段})(?: (?:in|on|at|of) .+)?', 文)):
        筆.用到('哪一個', 起, 起 + m.start('名'))
        筆.用到('地方', 起 + m.end('名'), 起 + len(文))
        return 筆.名(起 + m.start('名'), 起 + m.end('名'))
    raise _不懂(文 or '誰裝')

def _主段(句: str, 迄: int) -> tuple:
    前 = 句[:迄].rstrip()
    if (m := re.search(',? (?:that|which|who)$', 前)):
        段 = 前[:m.start()]
        介 = max([k.end() for k in re.finditer('\\b(?:into|in|with|from|on|onto|using|by) ', 段)], default=0)
        冠 = [k.end() for k in re.finditer(f'(?i:\\b(?:the|a|an|each|every|one|his|her|their|its)) ', 段)]
        return (max((冠 or [段.rfind(' ') + 1])[-1], 介), len(段))
    起 = max([m.end() for m in re.finditer('(?:^|, |; |\\b(?:and|but|that|so|because) )', 前) if m.end() < len(前)], default=0)
    return (起, len(前))

def _是人(文: str) -> bool:
    文 = 文.strip(' ,')
    return 文.lower() in ('he', 'she', 'they', 'we', 'you') or bool(re.fullmatch('[A-Z][a-z]+', 文))
_量杯 = f"(?:mL|L|{'|'.join(sorted({w for u in 單位換算._表().by_canon.values() if u.dim[:2] in ('容量', '重量') for w in u.english if w.isascii()}, key=len, reverse=True))})"
_人們 = '(?:people|persons?|passengers?|students?|kids?|children|adults?|guests?|riders?)'
_器 = '(?:The |An? |Another |A (?:second|third|fourth|fifth) |Each |Every |One |This )(?P<器>[a-z]+(?: (?!(?:can|could|will|now|still|also|only|then)\\b|[a-z]+ly\\b)[a-z]+)?(?: [A-Z])?|[A-Z])|(?P<器二>[A-Z][a-z]+ [A-Z])'
_裝著 = re.compile(f'(?:{_器}) holds? (?P<數>\\d+(?:\\.\\d+)?) (?P<物>{_量杯}(?: of [a-z]+(?: [a-z]+)?)?|{_人們})\\.?$')

def _寫裝著(筆, m) -> list:
    格 = '器' if m['器'] else '器二'
    主, d = (筆.名(*m.span(格)), next((x for x in 筆.數 if x.位 == m.start('數'))))
    依 = tuple((x for x in 筆.數 if x is not d))
    筆.寫('率', 主, '外', 筆.名(*m.span('物')), d, 角色='裝得下', 性質='上限', 依=依)
    if not re.fullmatch(_人們, m['物']):
        筆.寫('裝載', 主, 筆.名(*m.span('物')), d, 角色='也許滿')
    return 占位讀者._交代(筆, m, 0)

def 句首每(句: str) -> bool:
    return 句.startswith(('Each ', 'Every '))
_現有 = re.compile(f'(?:The |An? |Another |This )(?P<器>[a-z]+(?: (?!{_現有詞})[a-z]+)?(?: [A-Z])?) (?P<時>{_現有詞}) (?:holds|held) (?P<數>\\d+(?:\\.\\d+)?) (?P<物>{_量杯}(?: of [a-z]+(?: [a-z]+)?)?)\\.?$')

def 讀(句: str) -> list:
    if 占位讀者.問總容(句):
        return []
    if 換寫.旁邊在前(句) or 換寫.地方在前(句):
        return []
    if 占位讀者.說滿不滿(句):
        return []
    筆 = 一句(句, '容量讀者')
    if (m := _現有.match(句)) and len(筆.數) == 1:
        筆.寫('量', 筆.名(*m.span('器')), 筆.名(*m.span('物')), 筆.數[0], 角色='持有', 時='起初' if m['時'] in ('initially', 'originally') else '現在')
        return 占位讀者._交代(筆, m, 0)
    式 = _式們()
    if (m := 式['裝成'].match(句)) and len([d for d in 筆.數 if d.值 is not None]) == 1:
        d = next((d for d in 筆.數 if d.值 is not None))
        全 = re.fullmatch('(?:all (?:of )?)?(?:the |his |her |their |its )?(?:remaining )?(?P<名>.+)', m['物'])
        物 = 筆.名(*m.span('物二')) if m['物二'] else 筆.空('東西', m.start('物'), m['物']) if m['物'] in ('them', 'it') else 筆.名(m.start('物') + 全.start('名'), m.end('物'))
        筆.寫('率', 筆.名(*m.span('箱')), '外', 物, d, 角色='裝得下', 性質='上限', 依=tuple((x for x in 筆.數 if x.值 is None)))
        筆.寫('裝載', 占位讀者.誰裝(筆, m, 0), 物, 筆.空('數'), 角色='全裝')
        if not m['物二'] and 全.start('名'):
            筆.用到('全部', m.start('物'), m.start('物') + 全.start('名'))
        if m['物二']:
            筆.用到('就是裝的東西', *m.span('物'))
        return 占位讀者._交代(筆, m, 0)
    數 = [d for d in 筆.數 if d.值 is not None]
    if not 數 or re.search('%|\\d/\\d|\\btimes\\b|\\bas (?:many|much) (?!as \\d)\\S*.*?\\bas\\b|\\b(?:half|third|quarter|fourth)s?\\b', 句):
        return []
    if re.search('\\bsleeps? (?:\\S+ )?(?:for |about )?\\S+ (?:and |more )?(?:\\S+ )?(?:hours?|minutes?|nights?|times)\\b', 句):
        return []
    try:
        if (否 := 式['否裝'].search(句)):
            raise _不懂(否[0])
        if re.search('\\b(?:would|will|to|did|must) sleep\\b', 句):
            return []
        if (m := _裝著.match(句)) and (re.fullmatch(_人們, m['物']) or not 句首每(句)):
            return _寫裝著(筆, m)
        for 種 in ('空間', '容量是', '擺', '裝'):
            if (m := 式[種].search(句)):
                break
        else:
            return []
        if re.search('\\b(?:per|an?|each|every) (?:hour|minute|second|day|week|month|year)s?\\b|\\bin (?:one|an?|\\d+) (?:hour|minute|day)', 句):
            return []
        if re.search('(?i)^(?:if|when|suppose)\\b', 句):
            raise _不懂(句.split()[0])
        if 種 == '擺':
            前數 = [d for d in 數 if d.位 < m.start()]
            if 前數 and re.match(' (?:more|additional|extra|other)\\b', 句[前數[0].位 + len(前數[0].字):]):
                return []
            if len(數) != 1 or not 前數:
                raise _不懂(m[0].strip())
            d, 物 = (前數[0], _數後的物(句, 前數[0]))
            if 句[物[1] if 物 else d.位 + len(d.字):m.start()].strip():
                raise _不懂(句[物[1] if 物 else d.位 + len(d.字):m.start()].split()[0])
            前文 = 句[:d.位]
            處 = re.match(f' (?:in|on|inside|into|at) (?P<處>[^,.]+?)(?: (?:{_一次}))?[.]?$', 句[m.end():])
            if not 處:
                raise _不懂(m[0].strip())
            誰 = (m.end() + 處.start('處'), m.end() + 處.end('處'))
            if not re.fullmatch(f'(?i)(?:{_多} )?', 前文):
                raise _不懂(前文.split()[0] if 前文.split() else 句)
            筆.用到('最多', 0, d.位)
            筆.用到('地方、一次', 誰[1], len(句.rstrip(' .')))
        else:
            後數 = [d for d in 數 if d.位 >= m.end()]
            if not 後數:
                return []
            d, 物 = (後數[0], _數後的物(句, 後數[0]))
            中 = 句[m.end():d.位].strip()
            if re.match(' (?:more|additional|extra|other)\\b', 句[d.位 + len(d.字):]):
                return []
            if 中 and (not re.fullmatch(f'(?:{_多} ?)+', 中)):
                raise _不懂(中.split()[0])
            筆.用到('最多', m.end(), d.位)
            誰 = _主段(句, m.start())
            if (接 := re.search('\\b(?:that|which|who)\\s*$', 句[誰[1]:m.start()])):
                筆.用到('接', 誰[1] + 接.start(), m.start())
                if (前 := re.match('(?:[A-Z][a-z]+|The [a-z]+|He|She) (?:is filling|fills|is using|uses) (?:an?|the|his|her) $', 句[:誰[0]])):
                    筆.用到('誰在用', 0, 前.end())
            放 = 種 == '裝' and re.search('\\b(?:fit|store|seat|take|put|pack|load)s?$', m[0]) and _是人(句[slice(*誰)]) and re.search('\\b(?:in|on|into|inside) (?P<處>(?:each|every|one|a|an|the|his|her|its|their) [a-z]+(?: [a-z]+)?)\\.?$', 句)
            if 放:
                筆.用到('做的人', *誰)
                誰 = 放.span('處')
            if 種 == '容量是':
                if m['誰']:
                    誰 = m.span('誰')
                elif (k := re.search("(?P<名>[A-Za-z-]+(?: [a-z-]+)*?)(?:'s|’s) (?:[a-z]+ )*$", 句[:m.start()])):
                    誰 = k.span('名')
                elif (k := re.search('\\b(?P<名>(?i:its))\\s+(?:[a-z]+ )*$', 句[:m.start()])):
                    誰 = None
                    主 = 筆.空('東西', k.start('名'), k['名'])
                else:
                    raise _不懂('capacity')
                筆.用到('上限', m.start() if m['誰'] else k.end('名'), m.start())
            _尾(筆, 物[1] if 物 else d.位 + len(d.字))
            if (多 := [x for x in 數 if x is not d and (not (x.位 == 0 and x.字 == 'One'))]):
                raise _不懂(多[0].字)
        if (剛 := re.match('must|has to|should', m[0])):
            筆.用到('一定要', m.start(), m.start() + 剛.end())
        筆.用到('裝得下', m.start() + (剛.end() if 剛 else 0), m.end())
        if 誰:
            主 = _誰(筆, *誰)
    except _不懂 as e:
        return 一句(句, '容量讀者').不懂(str(e))
    依 = tuple((x for x in 筆.數 if x.值 is None and x.字.lower() in ('each', 'every', 'all') or (x.位 == 0 and x.字 == 'One')))
    if any((x.值 is None and x not in 依 for x in 筆.數)):
        return 一句(句, '容量讀者').不懂(next((x.字 for x in 筆.數 if x.值 is None and x not in 依)))
    趟 = re.search(f'\\b(?:per|(?:on|in|with|for) (?:each|every|one)|each|every) (?P<名>{_趟詞})\\b', 句)
    筆.寫('率', 主, 筆.名(*趟.span('名')) if 趟 and 趟['名'] != 'time' else '外', 筆.名(*物) if 物 else 筆.空('東西'), d, 角色='裝得下·剛好' if re.match('must|has to|should', 句[m.start():]) else '裝得下', 性質='上限', 依=依)
    return 筆.行們
讀.__name__ = '容量讀者'
