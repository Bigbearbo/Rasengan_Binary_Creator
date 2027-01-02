# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
import json
import re
from pathlib import Path
import 移轉字
import 詞形
from 基本 import 查
from 移轉字 import 動詞表
from 基本.共用 import 表 as 在的字
from 基本.分筆 import 代替的字
from 基本.查 import 動作類, 用處的字
from 讀者寫行 import 一句, 名字, 字表
字 = {**移轉字.字, **json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))}
字['介詞'] = [*dict.fromkeys([*字['介詞'], *(w for w in 在的字()['在的介詞'] if w not in ('past', 'across'))])]
_詞式 = re.compile("(?:Mrs?|Ms|Dr)\\.|[A-Za-z]+(?=n't\\b)|n't\\b|[A-Za-z]+(?:-[A-Za-z]+)*(?:'s\\b)?|[^\\sA-Za-z]")

class _不懂(Exception):
    pass

class _不歸(Exception):
    pass

class 詞(str):
    起 = 止 = 0
    數 = None
    說 = ''

    @property
    def 低(self):
        return self.lower()

def 切詞(筆) -> list:
    句, 出, i, 數們 = (筆.句.replace('’', "'"), [], 0, {d.位: d for d in 筆.數})
    尾 = len(句.rstrip(' .!'))
    while i < 尾:
        if (d := 數們.get(i)):
            w = 詞(d.字)
            w.數 = d
        elif (m := _詞式.match(句, i)):
            w = 詞(m[0])
        else:
            i += 1
            continue
        w.起, w.止 = (i, i + len(w))
        出.append(w)
        i = w.止
        低 = [x.低 for x in 出[-2:]]
        if 低 == ['out', 'of']:
            出[-2:] = [_當(出[-2], 'from')]
        elif len(低) == 2 and 低[0] == 'off' and (低[1] in 字['限']) and (not (len(出) > 2 and f'{出[-3].低} off' in 動詞表() and (動詞表()[f'{出[-3].低} off'][0] in 字['上下車']))):
            出[-2] = _當(出[-2], 'from')
        elif w == 'May' and 低[0] in ('in', 'last', 'this', 'next', 'during', 'since', 'early', 'late'):
            出[-1] = _當(w, 'month')
        elif 低[0] == 'that' and w.低 in 字['時間']:
            出[-2] = _當(出[-2], 'this')
    return 出

def _當(w, 字面):
    n = 詞(字面)
    n.起, n.止 = (w.起, w.止)
    return n

def _看(說: str, 段) -> None:
    for w in 段:
        w.說 = 說

def _副(w) -> bool:
    return w.endswith('ly') and w.低 not in 字['ly結尾的東西']

def 找動(們, i):
    for n in (3, 2, 1):
        if i + n <= len(們) and (d := 動詞表().get(' '.join((w.低 for w in 們[i:i + n])))):
            return (*d, n)
    return None

def _述(們, i) -> bool:
    前 = 們[i - 1] if i else None
    return bool(找動(們, i)) and i > 0 and (not (前.數 and (前 != 'x' or i > 1 or (i + 1 < len(們) and 們[i + 1].低 in 字['被動'])) and (找動(們, i)[0] not in ('get on', 'get off')))) and (前.低 not in {*字['限'], *字['介詞']}) and (not 前.endswith("'s")) and (not (們[i].低.endswith('ing') and 前.低 not in 字['被動']))

def _冠(們, i) -> bool:
    return 們[i].低 in ('a', 'an', 'another') and i + 1 < len(們) and (not 們[i + 1].數) and bool(re.match('[a-z]', 們[i + 1])) and (們[i + 1].低 not in 字['墊'])

def 讀(句: str) -> list:
    if re.search('^(?:Then )?(?:An? |Another )?(?:x|\\d+(?:\\.\\d+)?) (?:(?:mL|L|milliliters?|liters?|gallons?|ounces?)(?: of (?:[a-z]+ )*?[a-z]+| portion)?|(?:cups?|quarts?) of [a-z]+) (?:is|are|was|were) (?:then )?(?:added|poured|removed|drained|taken)\\b|^x (?:[a-z]+ )*(?:must|should) be (?:added|removed)\\b|\\b(?:seat|chair|desk|table|bench|spot|space|room)(?:e?s)? (?:is|are|was|were) being used\\b', 句):
        return []
    if re.fullmatch('x (?:[a-z]+ ){1,3}(?:is|are|was|were) not [a-z]+ing\\.', 句):
        return []
    if __import__('基本.片語', fromlist=['有']).有(句):
        return []
    筆 = 一句(句, '移轉讀者')
    全 = 切詞(筆)
    們, 沒成 = 攤平(全)
    低 = {w.低 for w in 們}
    動 = [i for i in range(len(們)) if _述(們, i)]
    if not 動 or 低 & {*字['別類'], *字['關係']} or 們[0].低 in ('after', 'before', 'when', 'while', 'once', 'until', 'since') or re.search('\\d%? off\\b(?! the bus| the train)|\\ban? (?:day|week|month|year|hour|minute|night)\\b(?! (?:ago|later|earlier|before|after)\\b)', 句):
        if 們 and 低 & {*字['沒發生']} and any((找動(們, i) for i in range(len(們)))) and 筆.數 and (not 低 & {*字['別類']}):
            return 筆.不懂(next((w for w in 們 if w.低 in 字['沒發生'])))
        return []
    if 低 & {'nobody', 'noone', 'neither', 'nothing', 'everyone', 'everybody', 'someone', 'anyone'} or 低 >= {'no', 'one'} or 低 & {'discount', 'discounts'}:
        return []
    from 常識 import 結果
    if any((w.低 in 結果.對錯字() and (後 is None or 後 == ',' or 後.低 in ('and', 'but', 'out', 'on', 'in')) and any((x.數 for x in 們[max(0, i - 2):i])) for i, (w, 後) in enumerate(zip(們, [*們[1:], None])))):
        return []
    if (換 := 代替的字.search(句)) and 換['物'][0].isalpha():
        return 筆.不懂('instead')
    if 們 and 們[0].低 == 'no' and (動[0] > 1):
        return []
    if any((w.低 in ('a', 'an') and x.低 in 字['時間單位'] for w, x in zip(們, 們[1:]))) or any((w.低 == 'in' and x.數 and (詞形.幹(y.低) in 字['時間單位']) for w, x, y in zip(們, 們[1:], 們[2:]))):
        return []
    if any((w.低 in ('spend', 'spends', 'spent') and x.數 and (詞形.幹(y.低) in 字['時間單位']) for w, x, y in zip(們, 們[1:], 們[2:]))):
        return []
    if any((w.低 in ('made', 'makes', 'make') and x.低 == 'it' for w, x in zip(們, 們[1:]))):
        return []
    try:
        if (已 := next((w for w in 們 if w.低 == 'already'), None)):
            raise _不懂(已)
        if (沒 := next((w for w, 前 in zip(們, [None, *們]) if w.低 in 字['沒發生'] and (not (w.低 == 'going' and 前 and (前.低 not in 字['被動'])))), None)):
            if (位 := __import__('占位讀者').讀(句)) and (not any((x.startswith('不懂') for x in 位))):
                return []
            raise _不歸 if re.search('\\b(?:is|are|was|were) not broken\\b', 句) else _不懂(沒)
        事們 = 拆事(們)
        if any((詞形.動詞原形(str(w).lower()) in 字['受詞是收的人'] + 字['挑人不是多了人'] for w in 們)) and _給的是人(句):
            return []
        事們[0]['依'] = (*事們[0]['依'], *沒成)
        for 事 in 事們:
            if not 事['份']:
                寫(筆, 事)
        if all((事['份'] for 事 in 事們)):
            return []
        for w in (*全, *們):
            if w.說:
                筆.用到(w.說, w.起, w.止)
    except _不歸:
        return []
    except _不懂 as e:
        if re.search('^It (?:takes|took) |^(?:in|for) (?:x|\\S+) (?:seconds?|minutes?|hours?|days?|weeks?|months?|years?)$', 句 if 句.startswith('It t') else str(e)):
            return []
        有分 = any((d.值 and ('/' in d.值 or '%' in d.字 or 'percent' in d.字) or d.字.lower() in ('rest', 'all', 'half') for d in 筆.數))
        return 一句(句, '移轉讀者').不懂(str(e)) if any((d.值 is not None for d in 筆.數)) and (not 有分) else []
    return 筆.行們
讀.__name__ = '移轉讀者'

def _給的是人(句) -> bool:
    import 螺旋語 as 語
    import 接基本行
    import 移轉部件
    行 = list(接基本行.基本行(句))
    return any((移轉部件.給了誰(行, v['號']) for v in 語.取欄(行, '動')))

def 攤平(們) -> tuple:
    if 們 and 們[0].低 == 'together' and (len(們) > 1):
        們[0].說, 們 = ('一起', 們[1:])
    if (前 := next((i for i, w in enumerate(們[:4]) if w.低 == 'ago'), None)) and 們[前 - 1].低.rstrip('s') in 字['時間單位']:
        _看('時候', 們[:前 + 1])
        們 = 們[前 + 1:][們[前 + 1:前 + 2] == [',']:]
    if [w.低 for w in 們[2:3]] == ['later'] and 們[0].低 in ('a', 'an', 'one') and (們[1].低 in 字['時間單位']):
        _看('時候', 們[:3])
        們 = 們[3:][們[3:4] == [',']:]
    if len(們) > 3 and 們[1].低 in ('made', 'makes', 'let', 'lets', 'had', 'helped', 'helps') and (們[2][0].isupper() or 們[2].低 in ('him', 'her')) and (們[3].低 not in 字['助動']) and (d := 找動(們, 3)) and (d[0].split()[0] == 們[3].低):
        _看('叫別人做', 們[:2])
        們 = 們[2:]
    們 = _去旁邊的話(們)
    低, 沒成 = ([w.低 for w in 們], ())
    想 = next((i for i, w in enumerate(低) if w in 字['想做']), None)
    if 想 and 'but' in 低[想:]:
        但 = 低.index('but', 想)
        if {'only', 'actually', 'instead'} & {*低[但:]} and any((_述(們, i) for i in range(但 + 1, len(們)))) or 低[但 + 1:但 + 2] == ['only']:
            沒成 = tuple((w.數 for w in 們[想:但] if w.數))
            _看('想做、沒做成', 們[想:但 + 1] + [w for w in 們[但 + 1:] if w.低 in ('only', 'actually', 'instead')])
            們 = 們[:想] + [w for w in 們[但 + 1:] if w.低 not in ('only', 'actually', 'instead')]
    for i in range(len(們) - 2, 0, -1):
        if i + 1 < len(們) and 們[i] == ',' and (們[i + 1].低 == 'who'):
            前, 們[i + 1].說 = (們[:i], '接')
            if not any((_述(前, j) for j in range(len(前)))) and (not any((w.數 for w in 前))) and 前[-1][0].isupper():
                _看('別的事', 前[:-1])
                們 = 前[-1:] + 們[i + 2:]
            elif 前[-1][0].isupper():
                們 = 前 + [們[i], 前[-1]] + 們[i + 2:]
    for i in range(len(們) - 3, 0, -1):
        if 們[i].低 in 字['被動'] and 們[i + 2].低 == 'and' and (not 們[i + 1].數) and 找動(們, i + 3) and (not 找動(們, i + 1) or 找動(們, i + 1)[0] in 字['看不出進出的被動']):
            _看('壞了、處理過', 們[i + 1:i + 3])
            們 = 們[:i + 1] + 們[i + 3:]
    return (們, 沒成)
_接 = (',', 'and', 'but', 'then', ';', 'so')

def _沒數沒進出(段) -> bool:
    return not any((w.數 or w.低 in 字['沒發生'] or w.低 in ('some', 'with') for w in 段)) and (not any((找動(段, i) for i in range(len(段)))))

def _去旁邊的話(們) -> list:
    低 = [w.低 for w in 們]
    if 低[-3:] in (['as', 'a', 'gift'], ['as', 'a', 'present']):
        _看('當禮物', 們[-3:])
        們, 低 = (們[:-3], 低[:-3])
    if 低 and 低[0] in ('while', 'before', 'after', 'during') and (',' in 低[:9]) and ((逗 := 低.index(',')) > 1) and _沒數沒進出(們[1:逗]) and (低[1].endswith('ing') or 逗 <= 3):
        _看('時候', 們[:逗 + 1])
        們, 低 = (們[逗 + 1:], 低[逗 + 1:])
    if 'while' in 低[2:] and (當 := 低.index('while', 2)) + 1 < len(低) and 低[當 + 1].endswith('ing') and _沒數沒進出(們[當 + 1:]) and (not {',', 'and', 'but'} & {*低[當:]}):
        _看('時候', 們[當:])
        們, 低 = (們[:當], 低[:當])
    if (萬 := next((i for i in range(3, len(低) - 2) if 低[i:i + 3] == ['just', 'in', 'case']), None)) and _沒數沒進出(們[萬:]):
        萬 -= 低[萬 - 1] == ','
        _看('為了什麼', 們[萬:])
        們, 低 = (們[:萬], 低[:萬])
    走 = next((i for i, w in enumerate(們) if i and 詞形.動詞原形(w.低) in 字['走動']), None)
    接 = next((i for i in range(走 + 1, len(們)) if 低[i] in ('and', 'but')), None) if 走 else None
    if 接 and 接 + 1 < len(們) and (走 <= 8) and _沒數沒進出(們[:接]) and 找動(們, 接 + 1 + (低[接 + 1] in ('then', 'also', 'only'))) and (not {'and', 'or', 'to'} & {*低[:走]}):
        _看('走到哪', 們[走:接 + 1])
        們 = 們[:走] + 們[接 + 1:]
    return 們

def 拆事(們) -> list:
    i, 出 = (0, [])
    if ',' in 們[:7]:
        k = 們.index(',')
        if not any((w.數 for w in 們[:k])) and (not any((找動(們, j) for j in range(k)))):
            i = k + 1
            if 們[0].低 in {*字['介詞'], *字['時間'], *字['助動']}:
                if 們[0].低 in ('from', 'to') and (not any((w.低 in 字['時間'] for w in 們[1:k]))):
                    raise _不懂(' '.join(們[:k]))
                _看('時候', 們[:k])
    while True:
        while i < len(們) and 們[i].低 in _接:
            們[i].說 = '接'
            i += 1
        if i >= len(們):
            return _共用尾(出)
        j = next((j for j in range(i, len(們)) if _述(們, j) or (j == i and 出 and 找動(們, j))), None)
        if 出 and (j is None or (any((w.數 for w in 們[i:j])) and any((w.低 in _接 for w in 們[i:j])))):
            事 = {k: 出[-1][k] for k in ('動', '向', '被', '主', '依')}
            事['接'], i = (True, 讀後(們, i, 事))
        else:
            if j is None:
                raise _不懂(' '.join(們[i:]))
            if 出 and i > 1 and (們[i - 1].低 == 'and') and (們[i - 2] != ',') and (i + 1 < j) and (們[i + 1].低 == 'then') and 們[i].islower():
                raise _不懂(們[i])
            動, 向, n = 找動(們, j)
            _看('動作', 們[j:j + n])
            事 = 讀主(們[i:j], 出[-1] if 出 else None, 動 in 字['上下車'])
            事['動'], 事['向'] = (動, 向)
            if 們[j].低.endswith('ing') and 事['被'] and ('being' not in (w.低 for w in 們[i:j])):
                事['被'] = False
                if 事.get('物') and (not 事['主']) and (動 not in 字['上下車']):
                    raise _不歸
            if 動 in 字['上下車'] and j + n + 1 < len(們) and (們[j + n].低 in 字['限']) and 們[j + n + 1].islower():
                事['車'], n = (們[j + n:j + n + 2], n + 2)
            if 動 == 'leave' and (j + n < len(們) and 們[j + n].低 not in _接 or ('車' not in 事 and 們[j].低 != 'leave')):
                raise _不歸
            if 出 and 出[-1]['被'] and (j == i) and all((w.低 in 字['時間'] + 字['助動'] for w in 們[j + n:])):
                _看('時候', 們[j + n:])
                if 動 in 字['放進去'] and 動作類(出[-1]['動'].split()[0]) in ('拿到', '用錢換進來'):
                    出[-1].update(動=動, 向=向)
                return _共用尾(出)
            if 事['依'] and (not any((w.數 or _冠(們, k) or w.低 in 字['物代'] for k, w in enumerate(們) if k >= j + n))):
                raise _不歸
            i = 讀後(們, j + n, 事)
        if '值' not in 事:
            raise _不懂('多少')
        if not 事['物'] and 出 and (not 事['值'].startswith('$')):
            事['物'] = 出[-1]['物']
        if 事['物'] and {詞形.幹(事['物'][0].低), 詞形.幹(事['物'][-1].低)} & {*字['時間單位']} and (not __import__('概念.手上的時間', fromlist=['當東西']).當東西(' '.join(們).rstrip(' .') + '.')) or re.search('\\d(?:st|nd|rd|th)$', 事['值']):
            raise _不歸
        if not 事['物'] and 向 and any((w.數 and x.低 in 字['時間單位'] and (x.低 in 字['時間']) and (not any((y.數 for y in 們 if y is not w))) for w, x in zip(們, 們[1:]))):
            raise _不歸
        if re.search('\\S quarters$', 事['值']):
            raise _不懂(事['值'])
        出.append(事)
        出 += [{**事, **再, '還有': []} for 再 in 事.get('還有', [])]

def _共用尾(事們) -> list:
    for 前, 後 in zip(事們[-2::-1], 事們[::-1]):
        if 後.get('接') and (not (前.get('介') or any((k in 前 for k in ('收', '給', '由'))))):
            前.update({k: 後[k] for k in ('收', '給', '由') if k in 後})
    for 前, 後 in zip(事們, 事們[1:]):
        if 後.get('接') and 前.get('直接') and (not any((k in 後 for k in ('收', '給', '由')))):
            後.update(收=前['收'], 直接=True)
    return 事們

def 讀主(段, 前, 自己動=False) -> dict:
    while len(段) > 1 and 段[0].低 in ('on', 'in', 'at', 'during') and (k := next((k for k in range(1, min(4, len(段))) if 段[k].低 in {*字['時間'], 'stop', 'station'}), None)):
        k += k + 1 < len(段) and 段[k + 1].低 in 字['時間']
        _看('時候', 段[:k + 1])
        段 = 段[k + 1:]
    if len(段) > 1 and 段[0].低 in 字['時間'] and (段[1][0].isupper() or 段[1].低 in 字['限'] + 字['人代']):
        _看('時候', 段[:1])
        段 = 段[1:]
    if 段 and 段[0].低 in ('the', 'that', 'this', 'last', 'next') and (k := next((k for k in range(1, min(4, len(段) - 1)) if 段[k].低 in 字['時間'] and (段[k + 1][0].isupper() or 段[k + 1].低 in 字['限'] + 字['人代'])), None)):
        _看('時候', 段[:k + 1])
        段 = 段[k + 1:]
    事 = {'被': any((w.低 in 字['被動'] for w in 段)), '主': None, '依': ()}
    第幾 = {id(w) for 前字, w in zip(段, 段[1:]) if w.低 in ('first', 'next') and 前字.低 in 字['限']}
    留 = [w for w in 段 if id(w) in 第幾 or (w.低 not in 字['助動'] and w != ',' and (not (_副(w) and w.islower())))]
    _看('助動、副詞', [w for w in 段 if id(w) not in 第幾 and (w.低 in 字['助動'] or (_副(w) and w.islower()))])
    if 事['被'] and len(留) > 1 and (留[0].低 == 'the') and 留[1].數:
        留 = 留[1:]
    if 自己動 and (not (留 and 留[0].數)):
        raise _不歸
    if (事['被'] or 自己動) and 留 and (留[0].數 or _冠(留, 0)):
        末 = 讀物(留, 0, 事)
        while 末 < len(留) and 留[末].低 in _接 and (末 + 1 < len(留)) and (留[末 + 1].數 or _冠(留, 末 + 1)):
            再 = {'依': ()}
            末 = 讀物(留, 末 + 1, 再)
            事.setdefault('還有', []).append(再)
        if 末 != len(留):
            raise _不懂(' '.join(留[末:]))
        return 事
    if not 留 and 前:
        事['主'], 事['依'] = (前['主'], 前['依'])
        事['被'] = 事['被'] or (前['被'] and (not 事['主']))
        return 事
    if not 留 or any((w.低 in ('and', 'or', 'of', 'both', 'all') for w in 留)):
        raise _不懂(' '.join(段) or '主詞')
    if 留[0].數:
        if 留[0] == 'x' and len(留) == 1:
            事['主'] = 留
            return 事
        事['依'], 留 = ((留[0].數,), 留[1:])
    if not 留 or any((w.數 for w in 留 if id(w) not in 第幾)):
        raise _不懂(' '.join(段))
    事['主'] = 留
    return 事

def 讀後(們, i, 事) -> int:
    while i < len(們):
        w = 們[i]
        if w.低 in _接:
            return i
        if '值' in 事 and 事['動'] == 'spend' and w.低.endswith('ing') and (not any((x.數 for x in 們[i:]))):
            _看('花在哪', 們[i:])
            return len(們)
        if w.低 == 'back':
            事['回'], w.說, i = (True, '動作', i + 1)
        elif w.低 in 字['小詞'] and f"{事['動'].split()[0]} {w.低}" in 動詞表():
            事['動'], w.說, i = (f"{事['動'].split()[0]} {w.低}", '動作', i + 1)
        elif '值' not in 事 and w.低 == 'all' and (i + 1 < len(們)) and 們[i + 1].數 and re.fullmatch('\\d+', str(們[i + 1].數.值)):
            事['依'] = (*事['依'], w.數) if w.數 else 事['依']
            w.說, i = ('哪些', i + 1)
        elif '值' not in 事 and (w.數 and w.低 not in ('another',) or _冠(們, i) or (w.低 == 'the' and i + 1 < len(們) and (們[i + 1].低 == 'rest')) or (w.低 in 字['物代'] and w.低 != 'her' and (i + 1 == len(們) or 們[i + 1].低 in {*字['介詞'], *字['小詞'], *_接}))):
            i = 讀物(們, i, 事)
        elif '值' not in 事 and _買賣的那一個(們, i, 事):
            事['值'], 事['物'], 事['份'], i = (w, 們[i + 1:(n := _物尾(們, i + 1))], False, n)
        elif '值' not in 事 and (n := _整堆(們, i)) and (事['向'] == '失') and (事['動'].split()[0] in 字['帶收方']):
            事['值'], 事['物'], 事['份'], i = (w, 們[i + 1:n], False, n)
        elif '值' not in 事 and [x.低 for x in 們[i:i + 3]] == ['a', 'total', 'of'] and (i + 3 < len(們)) and 們[i + 3].數:
            _看('一共', 們[i:i + 3])
            i += 3
        elif '值' not in 事 and w.低 in ('an', 'a', 'the') and (i + 2 < len(們)) and (們[i + 1].低 in ('additional', 'extra', 'other')) and 們[i + 2].數:
            _看('又', 們[i:i + 2])
            i += 2
        elif '值' not in 事 and w.低 in 字['誰的'] and (i + 2 < len(們)) and (們[i + 1].低 == 'own') and 們[i + 2].數:
            w.說, 事['依'], i = ('哪些', (*事['依'], 名字(們[i + 1].起, str(們[i + 1]))), i + 2)
        elif '值' not in 事 and (w.低 in ('another', 'only', 'just', 'exactly', 'his', 'their', 'the') or (w.低 == 'her' and 事['向'] == '失' and (事['動'].split()[0] not in 字['帶收方']))) and (i + 1 < len(們)) and 們[i + 1].數:
            if w.數:
                事['依'] = (*事['依'], w.數)
            w.說, i = ('哪些', i + 1)
        elif w.低 == 'up' and '值' not in 事 and (i + 1 < len(們)) and 們[i + 1].數 and i and (not 動詞表().get(f'{們[i - 1].低} up')):
            raise _不歸
        elif w.低 in 字['介詞']:
            i = 讀介(們, i, 事)
        elif '值' not in 事 and '物主' not in 事 and re.fullmatch("[A-Z][a-z]+'s", w) and (i + 1 < len(們)) and 們[i + 1].數:
            事['物主'], i = (w, i + 1)
        elif '值' not in 事 and '收' not in 事 and (not w.endswith("'s")):
            k = next((k for k in range(i + 1, len(們)) if 們[k].數 and (not (們[i] == 'x' and k == i)) or _冠(們, k) or 們[k].低 == 'the' or (們[k].低 in 字['誰的'] and [w.低 for w in 們[k + 1:k + 2]] == ['own']) or _整堆(們, k)), len(們))
            if k == len(們) or k - i > 4 or (not _像人(們[i:k])):
                raise _不懂(' '.join(們[i:]))
            事['收'], 事['直接'], i = (們[i:k], True, k)
        elif w.低 in {*字['時間'], *字['助動'], 'himself', 'herself', 'themselves'} or _副(w) or (w.低 in ('this', 'last', 'the', 'that') and i + 1 < len(們) and (們[i + 1].低 in 字['時間'])):
            w.說, i = ('時候、副詞', i + 1)
        else:
            raise _不懂(' '.join(們[i:]))
    return i

def _物尾(們, i) -> int:
    while i < len(們) and re.fullmatch('[a-z][a-z-]*', 們[i]) and (們[i].低 not in {*字['介詞'], *_接, *字['時間']}):
        i += 1
    return i

def _買賣的那一個(們, i, 事) -> bool:
    n = _物尾(們, i + 1)
    return 們[i].低 == 'the' and (事['動'].split()[0] in 字['花錢買'] or 事['動'].split()[0] in 查.動作是('賣')) and (i + 1 < n) and (not any((w.數 for w in 們))) and ((詞形.幹(們[n - 1].低) or 們[n - 1].低) == 們[n - 1].低) and (們[n - 1].低 not in 查.用處的字('其餘', '又一份'))

def _整堆(們, i):
    k = i + 1
    while k < len(們) and 們[k].islower() and (not 們[k].數) and (們[k].低 not in {*字['介詞'], *_接, *字['小詞'], *字['墊'], *字['時間'], *字['助動']}):
        k += 1
    return k if 們[i].低 in ('his', 'her', 'their', 'its', 'the') and i + 1 < k <= i + 4 and (詞形.幹(們[k - 1].低) not in (None, 們[k - 1].低)) and (k == len(們) or 們[k].低 in {*字['介詞'], *_接, *字['小詞']}) else None

def _像人(段) -> bool:
    低 = [w.低 for w in 段]
    if any((w.數 and w != 'x' for w in 段)) or set(低) & {*字['介詞'], *_接, *字['助動']}:
        return False
    return 段[0][0].isupper() or 低 in (['him'], ['her'], ['them'], ['x']) or (低[0] in 字['限'] and len(段) > 1)

def _進了哪裡(句: str) -> tuple:
    import 接基本行
    行 = 接基本行.基本行(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    到 = [詞[r['誰']] for r in 語.取欄(行, '角') if r['角色'] == '到' and r['依據'] in ('into', 'onto') and (r['誰'] in 詞)]
    return (int(到[0]['位']), int(到[0]['位']) + len(到[0]['原字'])) if len(到) == 1 else ()

def 讀物(們, i, 事) -> int:
    from 大類小類 import 是一種
    量 = 們[i]
    事['值'], 事['物'], 事['份'], n = (量, [], False, len(們))
    i += 1
    if 量.低 == 'the':
        事['值'] = 量 = 們[i]
        i += 1
    if 量.低 in ('a', 'an') and i < n and (們[i].低 in 字['說不準的量']):
        raise _不懂(f'{量} {們[i]}')
    if 量.低 in 字['哪兩樣沒說'] and (i >= n or 們[i].低 in {*字['介詞'], *_接, *字['時間']}):
        raise _不懂(量)
    if 量.低 in 字['物代'] and (not (量.數 and i < n and (們[i].低 not in {*字['介詞'], *_接, *字['小詞'], *字['時間']}))):
        事['物'], 事['整批'] = ([量], True)
        return i
    if 量.低 == 'all' and i < n and (們[i].低 == 'but'):
        if i + 1 >= n or not 們[i + 1].數 or '/' in 們[i + 1].數.值:
            raise _不懂(' '.join(們[i - 1:]))
        事['留'], i = (們[i + 1], i + 2)
    百 = bool(re.search('%|percent', 量))
    分 = 量.數 and 量.數.值 not in (None, 'x') and ('/' in 量.數.值 or 百)
    事['份'] = '留' not in 事 and (量.低 in ('all', 'rest') or bool(分 and (i >= n or 們[i].低 in {*字['介詞'], *_接, *字['時間'], *字['限'], *字['人代']} or 百 or (量.低 == 'half'))))
    if [w.低 for w in 們[i:i + 2]] == ['of', 'all']:
        事['依'], i = ((*事['依'], 們[i + 1].數), i + 2)
    事['of the'] = 們[i + 1] if i + 1 < len(們) and 們[i].低 == 'of' and (們[i + 1].低 in ('the', 'his', 'her', 'their', 'its')) else None
    while i < n and 們[i].低 in 字['墊']:
        if 們[i].低 in 用處的字('又一份') and 事.get('動') and (not 事.get('被')):
            事['依'] = (*事['依'], 名字(們[i].起, str(們[i])))
        們[i].說, i = ('哪些', i + 1)
    if i < n and 們[i].低 == 'x' and (量 != 'x'):
        事['物'] = [們[i]]
        return i + 1
    if i < n and 們[i].數 and (們[i].低 == 'rest'):
        return i + 1
    if i < n and 們[i].數:
        raise _不懂(' '.join(們[i:]))
    名 = [們[i]] if i < n and 們[i].低 in 字['物代'] else []
    i += len(名)
    if not 名 and i + 1 < n and re.fullmatch("[A-Z][a-z]+'s", 們[i]):
        事['物主'], i = (們[i], i + 1)

    def 時尾(i):
        return i + 1 < n and 們[i].低 in ('last', 'this', 'next') and (們[i + 1].低 in 字['時間'])
    while not (名 and 名[0].低 in 字['物代']) and i < n and (not 時尾(i)) and (not (們[i].低 == 'down' and i + 1 < n and (們[i + 1].低 in ('a', 'an', 'the')))) and re.fullmatch('[A-Za-z][A-Za-z-]*', 們[i]) and (not 們[i].數) and (們[i].低 not in {*字['介詞'], *_接, *字['時間'], *字['小詞'], *字['助動'], *字['人代']}):
        名.append(們[i])
        i += 1
    if len(名) > 1 and 名[-1].低 == 'more':
        名.pop().說 = '又'
    if 事.get('of the') and (名 or 事['of the'].低 != 'the'):
        事['那堆的'] = True
    if 名 and 詞形.幹(名[0].低) == 'percent':
        raise _不歸
    if 名 and 名[0].低 == 'original':
        raise _不懂('original')
    if i + 1 < n and 們[i].低 == 'of' and 名 and (們[i + 1].低 not in 字['限']) and (們[i + 1].低 not in 字['物代']):
        名.append(們[i])
        i += 1
        while i < n and (not 時尾(i)) and re.fullmatch('[a-z-]+|[A-Z]-[a-z]+', 們[i]) and (們[i].低 not in {*字['介詞'], *_接, *字['時間']}):
            名.append(們[i])
            i += 1
    elif i + 1 < n and 們[i].低 == 'of' and 名:
        if 們[i + 1].低 in 字['物代'] and 是一種(詞形.幹(名[-1].低) or 名[-1].低, 'representation'):
            raise _不歸
        名 = [*名, *們[i:i + 3]]
        i += 3
    if 量.startswith('$') and [w.低 for w in 名[:2]] == ['worth', 'of'] and (事['動'].split()[0] in 字['花錢買']):
        _看('買什麼', 名)
        名 = []
    if 量.startswith('$') and 名 or any((詞形.幹(w.低) in ('dollar', 'cent') for w in 名[:-1])):
        raise _不懂(' '.join([量, *名]))
    事['物'] = 名
    return i

def _要做的(們, i) -> bool:
    from 基本.剖 import 剖
    return any((t.text == 'to' and t.pos_ == 'PART' and (後.text == 們[i + 1]) and (後.pos_ == 'VERB') for 文 in [剖(' '.join(們))] for t, 後 in zip(文, 文[1:])))

def 讀介(們, i, 事) -> int:
    介, k = (們[i].低, i + 1)
    事['介'] = 事.get('介') or 介 not in ('to', 'from', 'by')
    while k < len(們) and 們[k].低 not in {*字['介詞'], *_接, *字['小詞']}:
        k += 1
    段, 低 = (們[i + 1:k], [w.低 for w in 們[i + 1:k]])
    if not 段:
        raise _不懂(' '.join(們[i:]))
    if 介 in ('out', 'up') and 段[0].數 and i and 詞形.動詞原形(們[i - 1].低):
        raise _不歸
    if 介 == 'before' and len(段) > 1 and (低[-2] in __import__('概念.價錢', fromlist=['x']).字表()['價名']) and __import__('概念.價錢', fromlist=['x']).向(詞形.動詞原形(低[-1]) or 低[-1], True):
        raise _不懂(' '.join(們[i:k]))
    if 介 == 'to' and 段[0].islower() and (低[0] not in 字['限']) and 詞形.查動詞(低[0]) and (len(段) > 1 or _要做的(們, i)):
        if 事['動'] == 'use' or any((w.數 for w in 段)):
            raise _不懂(' '.join(們[i:k]))
        _看('為了什麼', 們[i:k])
        return k
    尾 = len(段)
    while 介 in ('to', 'from', 'by') and 尾 > 1 and (低[尾 - 1] in 字['時間'] or (尾 < len(段) and 低[尾 - 1] in ('this', 'last', 'next', 'that', 'the'))):
        尾 -= 1
    if 0 < 尾 < len(段) and 低[尾 - 1] not in 字['限'] and (段[0].低 not in 字['時間']):
        _看('時候', 段[尾:])
        段, 低 = (段[:尾], 低[:尾])
    if 介 in ('to', 'from') and 段[0][0].isupper() and (低[0] not in 字['時間']) and {*低} & {*字['時間']}:
        raise _不懂(' '.join(們[i:k]))
    們[i].說 = '' if 介 == 'with' else '地方、時候'
    if 介 == 'from' and 低[0].endswith('ing') and (len(低[0]) > 5) and (not any((w.數 for w in 段[:1]))):
        _看('做什麼', 段)
        return k
    if 介 == 'with' and k + 1 < len(們) and (們[k].低 == 'and') and (not 找動(們, k + 1)):
        raise _不懂(' '.join(們[i:]))
    if 介 == 'with' and 低[0] in 字['人代'] and (事['動'].split()[0] in ('take', 'bring', 'carry')):
        raise _不歸
    if 介 in ('in', 'into') and 低 not in (['total'], ['all']) and (事['動'] in (*字['放進去'], *字['還在不在']) or (介 == 'into' and 事['動'] == 'bring')):
        介 = 'to'
    if 介 in ('to', 'from', 'by') and (not 找動(段, 0)) and (not set(低) & {*字['時間']}) and (低 == ['x'] or not any((w.數 for w in 段))):
        格 = {'to': '收', 'from': '給', 'by': '由'}[介]
        if 格 in 事 or (介 == 'by' and (not 事['被'])):
            raise _不懂(' '.join(們[i:k]))
        事[格] = 段
    elif (錢 := next((w for w in 段 if w.數 and w != 'x' and (not (介 == 'on' and w.低 == 'all'))), None)):
        if 介 == 'for' and 事['動'].split()[0] in ('buy', 'sell', 'purchase') and (錢.startswith('$') or 低[-1] in ('dollar', 'dollars', 'cents')):
            return k
        raise _不懂(' '.join(們[i:k]))
    elif 介 == 'for' and (段[0][0].isupper() or 低[0] in ('him', 'them') or 低 == ['her'] or (not 事['被'] and 低[-1] in {'friend', *sum(字表()['稱呼性別'].values(), [])})):
        raise _不懂(' '.join(們[i:k]))
    elif 介 != 'with':
        _看('地方、時候', 段)
    if (介 == 'for' or (介 == 'on' and (not {*低} & {*字['時間']}) and (們[min(k + 1, len(們) - 1)].低 not in 字['時間']))) and k + 1 < len(們) and (們[k].低 == 'and') and (not 們[k + 1].數) and (not 找動(們, k + 1)) and (k + 2 == len(們) or 們[k + 2].低 in _接):
        們[k].說 = 們[k + 1].說 = '給誰用'
        return k + 2
    return k

def _名(筆, 段):
    段 = [w for w in 段]
    if len(段) > 2 and 段[0].endswith("'s") and (段[1].低 in {'friend', *sum(字表()['稱呼性別'].values(), [])}) and 段[-1][0].isupper():
        _看('誰的誰', 段[:-1])
        段 = 段[-1:]
    if len(段) > 1 and 段[0].低 in 字['限']:
        段[0].說, 段 = ('誰的', 段[1:])
    return 筆.名(段[0].起, 段[-1].止)

def _人(筆, 段, 不許群=False):
    if len(段) == 1 and 段[0] == 'x':
        return 段[0].數
    if len(段) == 1 and 段[0].低 in {*字['人代'], *字['誰的']}:
        return 筆.空('人', 段[0].起, 段[0])
    if any((not re.fullmatch("[A-Za-z.'-]+", w) or w.低 in {*{*字['助動']} - ({'first', 'next'} if w is not 段[0] else set()), *字['介詞'], *字['時間'], *字['物代']} for w in 段)):
        raise _不懂(' '.join(段))
    if len(段) > 1 and any((w.低 in ('he', 'she', 'they', 'it', 'i', 'we') for w in 段)):
        raise _不懂(' '.join(段))
    return _名(筆, 段)

def _來拿(段) -> bool:
    return bool(段) and (詞形.幹(段[-1].低) or 段[-1].低) in 字['來拿的人']

def 主動拿(事) -> bool:
    return 事['動'] == 'take' and (not 事['被']) and bool(事['主']) and bool(事['物'])

def 其中幾個(事) -> bool:
    return not 事.get('整批') and (事.get('那堆的') or (bool(事['物']) and 事['物'][-1].低 in ('them', 'these', 'those')))

def 向(事) -> str:
    if 事['向'] != '看介詞':
        return 事['向']
    if 事['動'] == 'plant' and 其中幾個(事):
        return '失'
    if 事['動'] == 'plant' and 事['物'] and (詞形.幹(事['物'][-1].低) in ('seed', 'bulb', 'seedling')):
        return '失'
    表 = 字['看介詞'][事['動'].split()[0]]
    得 = 事.get('給') and 表.get('from') or (事.get('收') and 表.get('to')) or 表.get('')
    if not 得 and (事['份'] or (事['物'] and 事['物'][-1].低 in 字['物代']) or (事['被'] and 事.get('由'))):
        得 = '得'
    if not 得 and 主動拿(事):
        得 = '得'
    if not 得:
        raise _不懂(事['動'])
    return 得

def 放進哪(事) -> str:
    收 = 事.get('收')
    if 事['被'] or not 事['主'] or (not 收) or 事.get('整批') or 事['份'] or (not 事['物']) or (not getattr(事['值'], '數', None)) or (事['值'].數.值 is None) or 事['值'].startswith('$'):
        return ''
    if len(收) == 2 and 收[0].低 in 字['誰的'] and (收[1].低 in 字['誰的一整堆']):
        return '自己那一堆'
    return '那裡' if [w.低 for w in 收] == ['it'] or (len(收) > 1 and 收[0].低 == 'the' and (not any((w.數 for w in 收)))) else ''

def 寫(筆, 事):
    if (物主 := 事.get('物主')) and '給' not in 事 and (not (事['主'] and (not 事['被']) and (事['向'] == '失'))):
        名 = _當(物主, 物主[:-2])
        名.起, 名.止 = (物主.起, 物主.止 - 2)
        事['給'] = [名]
    elif 物主 and 事['動'].split()[0] not in 字['帶收方'] and ('給' not in 事):
        名 = _當(物主, 物主[:-2])
        名.起, 名.止 = (物主.起, 物主.止 - 2)
        事['給'] = [名]
        _看('誰做的', 事['主'] or [])
    elif 物主:
        raise _不懂(物主)
    if 事['動'] == 'use' and (not 事['被']) and 事['主'] and (事['主'][0].低 in ('a', 'an', 'each')) and (詞形.幹(事['主'][-1].低) not in {*字['來拿的人'], *sum(字表()['稱呼性別'].values(), []), 'farmer', 'worker', 'baker', 'student', 'child', 'person', 'teacher', 'tailor', 'cook', 'chef', 'painter', 'builder'}):
        raise _不懂(事['動'])
    if 事['動'] == 'take' and (not 事['被']) and 事['主'] and (事['主'][0].低 == 'it') and re.search(' to [a-z]+', 筆.句):
        raise _不歸
    if 事['動'] in 字['上下車']:
        車 = _人(筆, 事['車']) if '車' in 事 else 筆.空('人')
        物段, 量 = (事['物'], 事['值'])
        物 = 物段[0].數 if 物段 and 物段[0] == 'x' else 筆.名(物段[0].起, 物段[-1].止) if 物段 else 筆.空('東西')
        值 = 量.數 if 量.數.值 is not None else 筆.空('數', 量.起, 量)
        筆.寫('移轉', *(('外', 車) if 事['向'] == '得' else (車, '外')), 物, 值, 角色=事['動'].replace(' ', '·'))
        return
    if 事['被'] and 事['動'] == 'use' and ('being' in 筆.句 or re.fullmatch('x are used\\.', 筆.句)) and (not 事.get('由')):
        raise _不歸
    if 事['被'] and 事['動'] == 'take' and 事['物'] and (詞形.幹(事['物'][-1].低) in 字['占的東西']) and (not {'收', '給', '由'} & {*事}):
        raise _不歸
    if 事['動'].split()[0] in 字['花錢買'] and 事['值'].startswith('$'):
        if 事['被'] or {'收', '給', '由'} & {*事} or (not 事['主']):
            raise _不懂(事['值'])
        事.update(動='spend', 向='失')
    方, 主, 收, 給 = (向(事), 事['主'], 事.get('收'), 事.get('給'))
    動頭 = 事['動'].split()[0]
    if 收 and len(收) == 2 and (收[0].低 in 字['誰的']) and (收[1].低 in 字['誰的一整堆']):
        收[1].說, 收 = ('她那一堆', 收[:1])
    if 事['動'] in 字['放進去'] and 放進哪(事):
        if 放進哪(事) == '自己那一堆':
            _看('她那一堆', 收)
            方, 收 = ('得', None)
    elif 事['動'] in 字['放進去']:
        if not 事['被'] or 主 or (not 收 and (事['動'] != 'add' or not 事['物'] or 詞形.幹(事['物'][0].低) in 字['容量單位'])):
            raise _不歸
    if 動頭 in 字['還在不在'] and ' ' not in 事['動'] and (事.get('整批') or not 事['值'].數 or 事['值'].數.值 is None or re.search(f"\\bon(?:to)? (?!(?:{'|'.join(字['限'])}) (?:{'|'.join(字['路上'])})\\b)", 筆.句)):
        raise _不懂(事['動'])
    if 事['被']:
        if 主:
            if 收 or 方 != '失' or 動頭 not in 字['帶收方']:
                raise _不懂(事['動'])
            收 = 主
        主 = 事.get('由')
        if not 主 and (not 收) and (not 給) and (動頭 in 字['壞掉的動作']):
            raise _不歸
        if not 主 and (not 收) and (not 給) and (動頭 in 字['看不出進出的被動']):
            raise _不懂(事['動'])
    if 方 == '失':
        _看('誰做的', 主 if 給 and 主 else [])
        來 = _人(筆, 給) if 給 else _人(筆, 主) if 主 else '外' if 事['主'] or 事['動'] in 字['放進去'] else 筆.空('人')
        去 = _人(筆, 收) if 收 else 筆.空('人') if 事['動'] in (*字['還'], *字['放進去']) or 事.get('回') else '外'
    elif 收:
        if not (主 and (事.get('直接') or 事['動'] == 'bring')):
            raise _不懂('to ' + ' '.join(收))
        來, 去 = ('外', _人(筆, 收))
        if 動頭 in 字['拿自己的給']:
            來 = _人(筆, 主)
    elif not 主 and (not 給):
        if 事['被'] and 動頭 not in ('bring', 'plant') and (事['值'] != 'x') and (動作類(動頭) in ('拿到', '用錢換進來')) and 事['物'] and ({*用處的字('又一份')} & {*筆.句[事['值'].起:事['物'][-1].止].lower().split()}):
            raise _不懂(事['動'])
        進 = _進了哪裡(筆.句) if 事['被'] else ()
        來, 去 = ('外', 筆.名(*進)) if 進 else ('外', 筆.空('人')) if 動頭 in ('bring', 'plant') or 動作類(動頭) == '做出' or (事['值'] == 'x' and 動頭 not in 字['花錢買']) else (筆.空('人'), '外')
    else:
        去 = _人(筆, 主) if 主 else '外'
        來 = _人(筆, 給) if 給 else 筆.空('人') if 事.get('回') or 事['動'] in 字['一定有對方'] or (事['動'] in 字['從別人手上'] and (事['被'] or _來拿(主))) or (事['物'] and 事['物'][-1].低 in 字['物代']) or (事.get('那堆的') and (not 事.get('直接'))) else '外'
    if 動頭 in 字['花錢買'] and 事['值'].startswith('$'):
        raise _不歸
    物段 = 事['物']
    物 = 物段[0].數 if 物段 and 物段[0] == 'x' else 筆.空('東西', 物段[-1].起, 物段[-1]) if 物段 and 物段[-1].低 in 字['物代'] else 筆.名(事['值'].起, 事['值'].起 + 1) if not 物段 and 事['值'].startswith('$') else 筆.名(物段[0].起, 物段[-1].止) if 物段 else 筆.空('東西')
    量 = 事['值']
    值 = 筆.空('數') if 事.get('整批') else 量.數 if 量.數 and 量.數.值 is not None and ('留' not in 事) else 筆.空('數', 量.起, 'all but' if '留' in 事 and 筆.句.startswith('all but', 量.起) else 量)
    依 = (*事['依'], *(筆.名(m.start(), m.end()) for m in re.finditer('\\b(?:altogether|in total|in all|a total of|(?<=\\s)(?:' + '|'.join(字表()['指前面那裡的字']) + '))\\b', 筆.句)))
    import 文法部件
    if 事['物'] and 文法部件.只是煮熟(動頭, 詞形.幹(事['物'][-1].低) or 事['物'][-1].低):
        raise _不歸
    if 其中幾個(事) and 動作類(動頭) == '做出':
        raise _不懂(事['動'])
    if 事['動'] == 'find' and 其中幾個(事):
        raise _不懂(事['動'])
    if 其中幾個(事):
        依 = (*依, 筆.名(事['of the'].起, 事['of the'].止) if 事.get('of the') else 筆.名(事['物'][0].起, 事['物'][-1].止))
    if 事['動'] in 字表()['可能拿手上的來做']:
        依 = (*依, *(筆.名(m.start(), m.end()) for m in re.finditer('[a-z]+', 筆.句) if m.group() in 字表()['又一次的字']))
    角 = 事['動'] + (' back' if 事.get('回') and 'back' not in 事['動'] else '')
    筆.寫('移轉', 來, 去, 物, 值, 角色=角.replace(' ', '·'), 依=依)
    if '留' in 事:
        筆.寫('量', 來, 物, 事['留'].數, 角色='剩下', 時='現在')
