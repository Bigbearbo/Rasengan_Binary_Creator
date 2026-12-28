# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path

@lru_cache(None)
def _字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(類: str, 文: str):
    return re.search(f"(?i)\\b(?:{'|'.join(sorted(_字()[類], key=len, reverse=True))})\\b", 文)

def _單位(w: str) -> str:
    import 單位換算
    import 詞形
    u = 單位換算.單位(w)
    return u.english[1] if u else w if w.endswith('s') or (詞形.幹(w) or w) != w else w + 's'
_是動詞 = '(?:is|are|was|were|has|have|had|to|on|in|at|more|so|already|now|when|before|for|of)\\b'

def _聽(身: str) -> dict | None:
    import 到那麼多
    出 = {'要': '', '現': '', '動': [], '單': set(), '質': {}, '句': set()}
    界 = [0, *[m.end() for m in re.finditer('(?i)[,;.] (?:(?:and|but|then|so) )?|,? (?:and|but|while|yet) ', 身)], len(身)]
    for m in re.finditer('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?(?![\\d/%:])', 身):
        頭, 尾 = (max((x for x in 界 if x <= m.start())), min((x for x in 界 if x >= m.end())))
        片, 後 = (身[頭:尾], 身[m.end():尾])
        寫 = m[0].replace(',', '')
        u = re.match(f' (?:more |extra |additional |other )?(?!{_是動詞})([a-z]+)(?: of ([a-z]+))?', 後)
        if u:
            出['單'].add(_單位(u[1]))
        質 = u[2] if u else None
        向 = 到那麼多.往哪(片)
        條件 = re.match('(?i)(?!when|if|once|because)[^,\\d]*\\b(?:when|once|only if|as soon as|only after)\\b', 身[頭:m.start()])
        if (_有('要', 片) or 條件) and (not (出['要'] and 出['現'])):
            if 出['要'] and 出['要'] != 寫:
                return None
            出['要'], 格 = (寫, '要')
        elif not 出['現'] and (_有('現在', 片) or 向 > 0):
            出['現'], 格 = (寫, '現')
        elif 出['現'] and 向 and (not re.search('(?i)\\b(?:now|there) (?:is|are)\\b', 片)):
            出['動'].append((向, 寫))
            格 = '動'
        else:
            return None
        if 質:
            出['質'].setdefault(格, set()).add(質)
    return 出 if len(出['單']) == 1 and len(set().union(*出['質'].values()) if 出['質'] else ()) <= 1 else None

def _問哪種(問: str) -> str:
    if re.search('(?i)\\btoo (?:many|much|heavy|hot|full)\\b|\\b(?:over|above|beyond|past|surplus|in excess|exceed(?:s|ed)?)\\b|\\bthan (?:is |are |was |were |it |they |the [a-z]+ )?(?:needed|needs?|required|requires|necessary)\\b', 問):
        return '超過'
    if re.search('(?i)\\bcan (?:be |[a-z]+ )?(?:taken? (?:off|out|away)|removed?|come off|get off)\\b.*\\b(?:stays?|still|keeps?|remains?)\\b', 問):
        return '超過'
    if not _有('差多少', 問) and re.search('(?i)\\b(?:are|is|has|have|shows?|holds?)\\b.*\\b(?:now|there|on|in)\\b|\\bdoes [a-z ]+ (?:have|show|hold|read|weigh)\\b', 問) and (not _有('要', 問)):
        return '現在'
    if re.search('(?i)\\bextra\\b', 問) and (not _有('要', 問)) and (not re.search('(?i)\\badd\\b', 問)):
        return '超過'
    return '差' if _有('差多少', 問) else ''

def _問什麼東西(問: str) -> str:
    m = re.search('(?i)\\bhow (?:many|much) (?:more |additional |extra |further )*([a-z]+)', 問)
    return m[1].lower() if m else ''

def _同一種(問的: str, 單: str) -> bool:
    import 單位換算
    if not 問的 or _單位(問的) == 單 or 問的 in ('does', 'do', 'is', 'are', 'must', 'will', 'did', 'needs', 'need'):
        return True
    u = 單位換算.單位(單)
    return bool(u) and (問的 in ('weight', 'mass') and u.dim[:1] in '重質' or (問的 in ('water', 'liquid', 'milk') and '容' in u.dim)) or (問的 == 'money' and 單 in ('dollars', 'cents')) or (問的 in ('heat', 'warmth') and 單 == 'degrees')

def 照題(題: str) -> str:
    if re.search('[\\u4e00-\\u9fff%:]', 題) or not (_有('要', 題) or re.search('(?i)[a-z] (?:when|once|only if|as soon as) ', 題)) or (not re.search('\\d', 題)):
        return 題
    import 做和休息
    import 長方水箱
    import 題文正規
    from 讀者寫行 import 數們
    if any(('/' in str(d.值) for x in 題文正規.切句(題) for d in 數們(x))):
        return 題
    文 = 長方水箱.寫成數(re.sub('\\$(\\d[\\d,.]*\\d|\\d)', '\\1 dollars', re.sub('\\s+', ' ', 題.strip())))
    *句, 問 = 題文正規.切句(文)
    if (m := re.match('(?s)(?:(?:If|When|Since|Because) )?(?P<件>[^?]*\\d[^?]*), (?P<問>(?:by )?how (?:many|much|far|high) [^,?]*\\?)$', 問)):
        句, 問 = ([*句, f"{m['件'][0].upper()}{m['件'][1:]}."], m['問'][0].upper() + m['問'][1:])
    if not 句 or not 問.endswith('?') or re.search('\\d', 問) or (not re.search('(?i)\\bhow (?:many|much)\\b', 問)):
        return 題
    if (後 := _已經觸發(句, 問)):
        return 後
    身 = ' '.join(句)
    if re.search('(?i)\\bhad to (?!be |have |hold |reach |weigh |carry |get |raise |collect |save |need )[a-z]+ [^.]*\\d', 身):
        return 題
    if _有('看不懂', 身) or _有('看不懂', re.sub('(?i)\\bthan\\b', '', 問)):
        return 題
    if len(做和休息.誰們(身)) > 1 and any((re.search('\\d', x) and re.match('(?:There|The|An?|It|They|So|Right|To|Then|Now) ', x) is None and (not _變了(x)) or (re.search('(?i)\\b(?:has|have|had|friend|found|gave it)\\b', x) and any((_是人(w) for w in re.findall('\\b[A-Z][a-z]+\\b', x)))) for x in 句)):
        return 題
    if any((not re.search('\\d', x) and re.search('(?i)\\b(?:some|all|rest|them|enough|few|several)\\b', x) and _變了(x) for x in 句)):
        return 題
    if any((re.match('(?:He|She|[A-Z][a-z]+) (?:still )?(?:needs|wants|must|has to|needed|wanted) ', x) and re.search('\\d', x) and _是人(x.split()[0]) for x in 句)):
        return 題
    聽, 種 = (_聽(身), _問哪種(問))
    if not 聽 or not 聽['要'] or (not 聽['現']) or (not 種):
        return 題
    單 = next(iter(聽['單']))
    if not _同一種(_問什麼東西(問), 單):
        return 題
    動 = ''.join((f'The scale gets {n} {單}. ' if 向 > 0 else f'{n} {單} are taken from the scale. ' for 向, n in 聽['動']))
    if 種 == '現在':
        return f"The scale has {聽['現']} {單}. {動}How many {單} does the scale have now?"
    return f"A scale needs {聽['要']} {單}. The scale has {聽['現']} {單}. {動}" + (f'How many extra {單} does the scale have?' if 種 == '超過' else f'How many more {單} does the scale need?')

def _是人(字: str) -> bool:
    import 文法部件
    return 字 in ('He', 'She') or (字 not in ('It', 'The', 'A', 'An', 'They') and '人' in 文法部件.型別(字))

def _變了(句: str) -> bool:
    import 到那麼多
    return bool(到那麼多.往哪(句))

def _已經觸發(句: list, 問: str) -> str:
    夠 = next((i for i, x in enumerate(句) if re.search('(?i)\\benough\\b', x) and _有('觸發', x) and (not re.search('\\d', x)) and (not re.search('(?i)\\b(?:not|never|if)\\b', x))), None)
    if 夠 is None or 夠 + 1 >= len(句) or (not any((re.search('\\d', x) for x in 句[夠 + 1:]))):
        return ''
    前 = 句[:夠]
    聽 = _聽(' '.join(前))
    if not 聽 or not 聽['要'] or (not 聽['現']) or re.search(f"(?i)\\b{next(iter(聽['單']))}\\b", ' '.join(句[夠 + 1:]) + 問):
        return ''
    return ' '.join([*句[夠 + 1:], 問])

def 不管為了什麼(題: str) -> str:
    import 題文正規
    *句, 問 = 題文正規.切句(re.sub('\\s+', ' ', 題.strip()))
    if not 句 or not re.search('(?i)\\bhow many (?:more|additional|extra) [a-z ]*\\b(?:needs?|needed|required|missing|short)\\b|\\bhow many [a-z]+ short\\b|\\bhow many (?:more|additional) [a-z]+ (?:must|should|does|do) ', 問):
        return 題
    if (人們 := {m[1] for x in 句 if (m := re.match('([A-Z][a-z]+)(?:, who [^,]+,)? (?:needs|wants|requires) \\d', x))}) and len(人們) == 1 and (m := re.fullmatch('How many (?:more |additional |extra )?([a-z]+) (?:(?:are|is) (?:still )?(?:needed|required|missing)|short is [A-Z]?[a-z]+)\\?', 問)):
        問 = f'How many more {m[1]} does {next(iter(人們))} need?'
    為 = re.compile('\\b((?:needs?|needed|wants?|wanted|requires?) \\d+ (?:[a-z]+ )?[a-z]+?)(?: in all| in total| altogether)? (?:for (?:an?|the|his|her|their|its) |to )(?!each|every)[a-z][a-z ]*?(?=[.,;?]| but\\b| and\\b|$)')
    新們 = [為.sub('\\1', x) for x in 句]
    if any((re.search('(?i)\\b(?:each|every|per)\\b', x) for x in 句)):
        return 題
    return ' '.join([*(x if x.endswith('.') else x + '.' for x in 新們), 問])

def 裝多重(題: str) -> str:
    import 換成問的單位
    import 單位換算
    import 詞形
    import 長方水箱
    import 題文正規
    from 基本.查 import 字式
    *句, 問 = 題文正規.切句(長方水箱.寫成數(re.sub('\\s+', ' ', 題.strip())))
    數句 = [x for x in 句 if re.search('\\d', x)]
    q = re.match('(?i)(?:what is the (?:most|greatest number of|maximum number of) |how many )(?P<物>[a-z]+)\\b[^?]*\\b(?:can|could|will|fit|fits)\\b[^?]*\\?$', 問)
    if len(數句) != 2 or not q or re.search('\\d|(?i:\\bmore\\b)', 問) or _有('看不懂', ' '.join((x for x in 句 if x not in 數句))):
        return 題
    最多 = 一個 = None
    for x in 數句:
        if (m := re.search('(?i)\\b(?:can|could|will|is able to|to) (?:only )?(?:safely )?(?:hold|carry|lift|support|take|bear)(?: up to| at most| a maximum of| no more than| only)? (\\d+(?:\\.\\d+)?) ([a-z]+)(?: of ([a-z]+))?\\.?$', x)):
            最多 = m
        elif (m := (re.match(f"(?i){字式('每一個')} (?P<物>[a-z]+) weighs (?P<重>\\d+(?:\\.\\d+)?) (?P<單>[a-z]+)\\.?$", x) or re.match('(?i)(?:the )?(?P<物>[a-z]+) (?:each )?weigh (?P<重>\\d+(?:\\.\\d+)?) (?P<單>[a-z]+)(?: each| apiece)\\.?$', x))):
            一個 = m
    if not 最多 or not 一個:
        return 題
    同物 = lambda a, b: (詞形.幹(a.lower()) or a.lower()) == (詞形.幹(b.lower()) or b.lower())
    重 = 單位換算.單位(最多[2])
    倍 = 換成問的單位.倍(最多[2], 一個['單'])
    if not 重 or not (重.dim.startswith('質') or 重.dim.startswith('重')) or 倍 is None or (not 同物(一個['物'], q['物'])) or (最多[3] and (not 同物(最多[3], q['物']))):
        return 題
    from fractions import Fraction
    物 = 一個['物'].lower() if 同物(一個['物'], q['物']) and (not 一個['物'].endswith('s')) else 詞形.幹(一個['物'].lower()) or 一個['物'].lower()
    return f"Tom has {換成問的單位._寫數(Fraction(最多[1]) * 倍)} dollars. Each {物} costs {一個['重']} dollars. How many {q['物'].lower()} can Tom buy?"
