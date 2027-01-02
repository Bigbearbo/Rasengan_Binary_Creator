# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
import 接基本行
import 螺旋語 as 語
import 詞形
import 載入
from 基本.查 import 字式, 變哪邊
from 補省略 import 段
_寫 = {'乘': 'was multiplied by', '除': 'was divided by', '加': 'increased by', '減': 'decreased by'}

@lru_cache(1)
def _字() -> dict:
    return json.loads(載入.檔('概念/字表_數之間.json').read_text(encoding='utf-8'))

def _數們(文: str) -> list:
    出 = []
    for d in 語.取欄(接基本行.基本行(文), '數'):
        if d['位'] != '' and d['原字'].lower() not in ('a', 'an', 'one of', 'number') and re.fullmatch('-?\\d+(?:\\.\\d+|/\\d+)?\\*?', d['值']):
            出.append((int(d['位']), d['原字'], d['值'].rstrip('*')))
    return sorted(set(出))

@lru_cache(1)
def _它() -> re.Pattern:
    名 = '|'.join(_字()['算到的'])
    return re.compile(f"\\b(?:(?:an?|the|that|this|his|her|my|your|its|their|[a-z]+'s) (?:(?!(?:is|was|are|and|by|then|to|from|of|that|this|the|a|an|in|into|first|its|his|her|their|my|your)\\b)[a-z'-]+ ){{0,3}}?(?:{名})(?: (?:{名}))?(?: of (?:it|the number))?(?!s\\b| of\\b|-)|whatever number [a-z]+|what (?:(?:is|was|(?:you|{字式('做事的代名詞')}) (?:have|has|had)) )?(?:{字式('剩下來')}|{字式('還留在那裡')}(?:s|ed))|the {字式('其餘')}|itself|it|everything|that half)\\b")

@lru_cache(None)
def _原(字: str) -> str:
    from 概念.升降 import 幾倍
    return 詞形.動詞原形(字) or (字[:-1] if 字.endswith('s') and 幾倍(字[:-1] + 'd') else 字)

@lru_cache(None)
def _怎麼算(字: str) -> str:
    from 概念 import 價錢
    from 概念.升降 import 幾倍
    原 = _原(字)
    if 原 in {*_字()['得'], *_字()['是']}:
        return ''
    算 = _字()['做'].get(原, '') or _字()['變多變少'].get(原, '')
    if 算 == '倍' or 幾倍(詞形.動詞變化(原).get('過', '') if 詞形.動詞變化(原) else 字):
        return '倍'
    return 算 or ({'漲': '加', '跌': '減'}.get(價錢.向(原, True), '') or {'變多': '加', '變少': '減'}.get(變哪邊(原), '') if 詞形.查動詞(字) or 原 != 字 else '')
_小 = '(?: (?:is|are|was|were|be|being|gets|has|have|had|been|then|next|first|now|also))*'
_尾 = '(?: (?:first|again|next|instead|afterward|on [a-z]+ [a-z]+))?'

def _一步(塊: str, 數: list) -> tuple | None:
    低 = _它().sub(lambda m: '§' * len(m[0]), 塊.lower())
    if (m := re.search(f'(?:\\b([a-z]+) §+|§+{_小} ([a-z]+)) in half{_尾}$', 低)):
        w = m[1] or m[2]
        return ('除', m.start(), '2') if _怎麼算(w) == '減' or 詞形.動詞原形(w) in ('split', 'divide') else None
    if not 數:
        from 概念.升降 import 幾倍
        m = re.search(f'(?:\\b([a-z]+) §+|§+{_小} ([a-z]+)){_尾}$', 低) or re.fullmatch(f'{_小[3:-2]}?\\s*(?:then )?([a-z]+)()', 低)
        w = m and (m[1] or m[2])
        倍 = w and _怎麼算(w) == '倍' and 幾倍(詞形.動詞變化(_原(w))['過'])
        return None if not 倍 else ('除', m.start(), 倍.partition('/')[2]) if '/' in 倍 else ('乘', m.start(), 倍)
    if len(數) != 1:
        return None
    位, 原, 值 = 數[0]
    前, 後 = (低[:位], 低[位 + len(原):])
    幾成 = '/' in 值
    自己 = f'(?: of §+)?{_尾}$'
    if re.search('§+ (?:is|was) taken $', 前) and re.match(' times(?: over)?$', 後):
        return ('乘', 位, 原)
    w = 照自己 = ''
    if (m := re.search(f'(?:\\b([a-z]+)(?: §+)?|§+{_小} ([a-z]+)) by $', 前)) and re.match(自己, 後):
        w, 照自己 = (m[2] or m[1], ' of §' in 後)
        if w in ('is', 'was', 'then'):
            return None
    elif (m := re.search('\\b([a-z]+)(?: away)? $', 前)) and re.match(f'(?: more| units)?(?: of §+)?(?: (?:to|from) §+)?{_尾}$', 後):
        w, 照自己 = (m[1], ' of §' in 後)
        if _怎麼算(w) in ('乘', '除'):
            return None
    elif (m := re.match(f'(?: more| units)?{_小} ([a-z]+)(?: away)?(?: (?:to|from) §+)?{_尾}$', 後)):
        w = m[1] if re.match('(?: more| units)? (?:is|are|was|were|has|have)\\b', 後) or re.search('\\b(?:has|have|had) $', 前) else ''
    elif (m := re.match(f'{_小} ([a-z]+) §+$', 後)) and (not 前.strip()):
        w = ''
    if not w and (m := re.search('from §+ ([a-z]+) is $', 前)) and (not 後.strip()):
        w = m[1]
    算 = _怎麼算(w) if w else ''
    if 算 not in _寫 or (算 in ('加', '減') and 幾成 and (not 照自己) and (not re.search('%|percent', 原))):
        return None
    if 算 in ('乘', '除') and 照自己:
        return None
    return (算, 位, 原)

def _式子(文: str) -> list:
    from 概念 import 數之間
    行 = 數之間.讀(接基本行.基本行(文))
    種 = [語.拆(x) for x in 行]
    if not 種 or any((k not in ('式', '等', '清', '憑') or (k == '清' and '有數' in d['為什麼']) for k, d in 種)):
        return []
    數, 現, 出 = (_數們(文), '那數', [])
    找 = lambda 值: next(((a, b) for a, b, c in 數 if c == 值), None)
    for k, d in 種:
        if k == '式' and d['算'] in _寫:
            算, 甲, 乙 = (d['算'], d['左'], d['右'])
            if 乙 == 現 and 算 in ('加', '乘'):
                甲, 乙 = (乙, 甲)
            if 甲 != 現 or not re.fullmatch('\\d+(?:\\.\\d+|/\\d+)?', 乙):
                return []
            現, 位 = (d['代號'], 找(乙))
            出.append((算, *(位 if 位 and (not (算 == '乘' and (not re.fullmatch('[\\d./]+', 位[1])))) else (None, 乙))))
        elif k == '式' and d['算'] != '到此':
            return []
        elif k == '等':
            if d['左'] != 現 or not (位 := 找(d['右'])):
                return []
            出.append(('得', *位))
    return 出

def _切(文: str) -> list:
    蓋 = _它().sub(lambda m: '§' * len(m[0]), 文.lower())
    出, 起, 接 = ([], 0, '')
    for m in re.finditer('[,;:]? (?:and then|and|(?<!is )(?<!was )(?<!has )(?<!are )then|that|which|before|after|when|because|until) |[,;:] |(?<=[a-z0-9%§]) to (?=(?:[a-z]+ )(?:up with |up at |at )?\\$?\\d)|,? (?=(?:giving|leaving|getting|making|ending up|gives|yields|makes|equals|produces|becomes)\\b)', 蓋):
        if 文[起:m.start()].strip():
            出.append((起, 文[起:m.start()], 接))
            接 = ''
        接 = m[0].strip(' ,;:') or 接
        起 = m.end()
    return [*出, (起, 文[起:].rstrip(' .'), 接)]

def _讀(文: str, 算過: bool) -> list:
    身 = re.sub('^(?:If|When|After|Then|Next|Finally|First|Afterward|Inside),? ', lambda m: ' ' * len(m[0]), 文)
    步們, 倒 = ([], None)
    塊們 = 0
    if (m := re.match('(?i)(?:take |start with |pick |choose )?the number (\\d[\\d.,/]*\\d|\\d)(?= |, )', 身.strip())):
        a = len(身) - len(身.lstrip()) + m.start(1)
        步們.append(('原', a, m[1].rstrip(',')))
        尾 = a + len(m[1].rstrip(','))
        代 = 'it' if m[0].lower().startswith('the ') else '  '
        身 = f"{' ' * (尾 - 2)}{代}{身[尾:]}"
    for 位, 塊, 接 in _切(身):
        偏 = len(塊) - len(塊.lstrip())
        淨 = re.sub(' (?:as the answer|on (?:his|her|the) [a-z]+(?: [a-z]+)?|at the end)$', '', 塊.strip())
        蓋 = [m.span() for m in _它().finditer(淨.lower())]
        數 = [x for x in _數們(f'{淨}.') if _怎麼算(x[1].lower()) != '倍' and (not any((a <= x[0] < b for a, b in 蓋))) and (not re.match('[ -]+(?:step|stage|part)\\b', 淨[x[0] + len(x[1]):]))]
        if (步 := _一步(淨, 數)):
            if 接 in ('after', 'when') and 步們 and (步們[-1][0] == '得') and (倒 is None):
                倒 = 步們.pop()
            步們.append((步[0], 位 + 偏 + 步[1], 步[2]))
        elif not 數:
            if 步們 and 蓋 and (not re.search(f"\\b(?:{'|'.join(_字()['算數的機器'])})\\b", 淨.lower())) or (塊們 and 蓋 and (淨[蓋[0][0]:蓋[0][1]].lower() in ('it', 'itself', 'everything'))) or _讀過算的(淨):
                return []
        elif len(數) == 1 and (not any((_怎麼算(w) in ('乘', '除', '倍') or _字()['做'].get(_原(w)) for w in re.findall('[a-z]+', 淨.lower())))):
            動過 = 算過 or any((x[0] in _寫 for x in 步們)) or re.match('(?i).*\\b(?:equal|equals)\\b', 淨)
            步們.append(('得' if 動過 else '原', 位 + 偏 + 數[0][0], 數[0][1]))
        else:
            return []
        塊們 += 1
    return [*步們, 倒] if 倒 else 步們
_自己寫的 = re.compile('(?:The|Then the) number (?:(?:was (?:multiplied|divided)|increased|decreased) by \\S+(?: percent)?|is now \\S+|was \\S+ at first)\\.')

def _寫成(步們: list, 記=(), 算過=False) -> list:
    出 = []
    for k, (算, 位, 字) in enumerate(步們):
        頭 = 'The number is now ' if 算 == '得' else 'The number was ' if 算 == '原' else f"{('Then the' if k or 算過 else 'The')} number {_寫[算]} "
        出.append((段([(頭, None), (字.lower(), 位), (' at first.' if 算 == '原' else '.', None)]), []))
    return [(出[0][0], [*記]), *出[1:]]

def _幾段的(文: str) -> list:
    return [('幾段的', 值, 位) for 位, 原, 值 in _數們(文) if re.match('[ -]+(?:step|stage|part)\\b', 文[位 + len(原):])] + [('切一半', '1/2', m.start(1)) for m in re.finditer('\\b(?:in|that) (half)\\b', 文)]

def _讀過算的(文: str) -> bool:
    return any((_怎麼算(w) in ('乘', '除', '倍') or w in ('added', 'subtracted') for w in re.findall('[a-z]+', 文.lower())))

def _合理(步們: list) -> bool:
    種 = [x[0] for x in 步們]
    return bool(種) and '得' not in 種[:-1] and ('原' not in 種[1:])

def 拆(文: str) -> list:
    if _自己寫的.fullmatch(文) or re.search('\\bnumbers?[ -](?:of|one|two|line|cube|pattern)\\b|\\bnumbers\\b|\\bdigit|\\bremainder\\b|\\bpercentage\\b|\\baverage\\b', 文) or (not re.search(f"(?i)\\bwhatever number\\b|\\b(?:the|that|this) (?:{'|'.join(_字()['原來的'])}) (?:number|integer|score|value)\\b|\\b(?:an?|my|his|her|your|[a-z]+'s) (?:[a-z-]+ ){{0,2}}(?:number|integer)\\b(?! of\\b)|\\b(?:{'|'.join(_字()['算數的機器'])})\\b|\\b(?:its|the|an?|secret) (?:[a-z]+ )?input\\b|\\b(?:an?|the|[a-z]+'s) (?:{'|'.join(_字()['原來的'])}) (?:{'|'.join(_字()['算到的'])})\\b|\\bthe number \\d", 文)):
        return []
    步們 = _讀(文, False)
    if not _合理(步們) or not any((x[0] in _寫 for x in 步們)):
        if not 步們 and (not _數們(文)) and (re.search(f"(?i)\\b(?:{'|'.join(_字()['算數的機器'])})\\b", 文) or any((_原(w) in _字()['說有一個數'] for w in re.findall('[a-z]+', 文.lower())[:4]))) and re.search('(?i)\\ban? (?:[a-z-]+ ){0,2}(?:number|integer)\\b', 文) and 文.endswith('.') and (not _讀過算的(文)):
            return [(段([('I think of a number.', None)]), [])] if 文 != 'I think of a number.' else []
        步們 = 步們 if _合理(步們) and 步們[0][0] == '原' and (len(步們) == 1) and re.search(f"(?i)\\b(?:number|input|integer|machine|{'|'.join(_字()['算數的機器'])})\\b", 文) and re.search('(?i)\\b(?:begins?|starts?|start|enters?|puts?|feed|gave|picks?|thinks?|into|with)\\b', 文) else _式子(文)
    return _寫成(步們, _幾段的(文)) if _合理(步們) else []

def 是那個數(帳) -> tuple:
    叫 = lambda h: h in 帳.提過 and 帳.提過[h].字.replace('·', ' ').lower().split(' ')[-1] in ('number', 'integer', 'value', 'score', 'machine', 'input')
    變 = any((g[0] == '升降' and 叫(g[3]) for g in 帳.事實))
    只 = all((g[0] in ('升降', '量值', '做', '早於') for g in 帳.事實)) and any((叫(h) for h in 帳.提過))
    return (只, 變, any((g[0] == '量值' and '現' in str(g) for g in 帳.事實)))

def 接著(文: str, 帳) -> list:
    只, 變, 完 = 是那個數(帳)
    if not 只 or 完 or _自己寫的.fullmatch(文):
        return []
    if re.search('(?i)\\binput (?:is|was) ', 文):
        數 = _數們(文)
        return _寫成([('原', 數[0][0], 數[0][1])]) if len(數) == 1 else []
    步們 = _讀(文, 變)
    return _寫成(步們, _幾段的(文), 變) if _合理(步們) and (變 or any((x[0] in _寫 for x in 步們))) else []
