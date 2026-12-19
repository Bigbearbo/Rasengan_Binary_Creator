# -*- coding: utf-8 -*-
import calendar
import re
from 分層.底層 import 式, 世界
from 分層.詞形 import 單數
from 英文讀解_七六順位 import _詞數
import 題文正規
_英數 = '\\d+|' + '|'.join(_詞數)
_人詞 = '(?!(?:no|never|not|does|did|always|only|sometimes|usually|can|cannot|could|will|would|may|might|should)\\b)[a-z-]+'
_人 = f'(?:an?|the) {_人詞}(?: {_人詞}){{0,2}}?'
_名 = '[a-z][a-z-]*'
_做 = 'labels?|examines?|checks?|tags?|inspects?|visits?|counts?'
_月 = {name.lower(): i for i, name in enumerate(calendar.month_name) if i}
_月日 = '|'.join(_月)
_全掃 = re.compile(f'(?P<人>{_人}) (?P<做>{_做}) (?:every|each) (?P<單>{_名}) numbered (?P<a>\\d+) (?:to|through) (?P<b>\\d+), (?:checking both the first and the last of those {_名}|including (?:(?:both )?endpoints|(?:{_名} )?(?P<首>\\d+) and (?P<尾>\\d+)))')
_停前 = re.compile(f'(?P<人>{_人}) (?P<做>{_做}|begins|starts) (?:with )?(?P<單>{_名}) (?:number )?(?P<a>\\d+) and (?:(?P<續做>{_做}) )?each (?:subsequent|following) (?P<次單>{_名}) (?:until just before|up to but excluding) (?:(?P<末單>{_名}) (?:number )?)?(?P<b>\\d+)')
_連號 = re.compile(f'the numbering has no gaps|the (?P<單>{_名}) are numbered consecutively')
_問件 = re.compile(f'how many (?P<單>{_名}) (?:does (?P<人>{_人}) (?P<做>{_做})|(?P<被標>get labels))')
_行程 = re.compile(f'(?P<人>{_人}) starts on (?P<單>{_名}) (?P<a>\\d+) and finishes on (?P<次單>{_名}) (?P<b>\\d+)')
_步距 = re.compile(f'each move is (?P<向>up|down) by (?:exactly )?(?P<距>{_英數}) (?P<單>{_名})')
_問步 = re.compile(f'how many (?:moves|steps) does (?P<人>{_人}) make')
_問點 = re.compile(f'how many distinct (?P<單>{_名}) does (?P<人>{_人}) stand on(?:, counting the starting (?:{_名}))?')
_讀數跨度 = re.compile(f'{_人} shows (?P<a>\\d+) (?P<單>{_名}) when (?P<事>{_人}) begins and (?P<b>\\d+) (?P<次單>{_名}) when it ends')
_讀數抽樣 = re.compile(f'{_人} takes (?:one|1) (?P<物>{_名}) at each whole-(?P<格>minute|hour) reading from (?P<a>\\d+) (?P<單>{_名}) (?:to|through) (?P<b>\\d+) (?P<次單>{_名}), including both readings')
_期間讀數問 = re.compile(f'how many (?P<單>{_名}) pass during the (?P<事>{_名})')
_讀數件問 = re.compile(f'how many (?P<單>{_名}) does it take')
_兩點 = re.compile(f'{_人} (?P<甲>{_名}) stands at position (?P<a>\\d+) and {_人} (?P<乙>{_名}) at position (?P<b>\\d+) along a [a-z -]+ marked at every whole-numbered position')
_之間 = re.compile(f'how many (?:marked )?positions are between the (?P<錨>{_名})')
_閉日 = re.compile(f'(?P<物>{_人}) is closed from (?P<甲>{_月日}) (?P<a>\\d+) (?:to|through) (?P<乙>{_月日}) (?P<b>\\d+), with both dates included')
_復日 = re.compile(f'(?P<物>{_人}) closes for the whole day on (?P<甲>{_月日}) (?P<a>\\d+) and reopens before business hours on (?P<乙>{_月日}) (?P<b>\\d+)')
_開日 = re.compile(f'it is open on (?P<月>{_月日}) (?P<日>\\d+)')
_日問 = re.compile('(?:on how many dates is it closed|how many full calendar days is it closed) during that stretch')

def _數(v):
    return int(v) if v.isdecimal() else _詞數[v]

def _相同(*名們):
    return len({單數(x) for x in 名們 if x}) == 1

def _同人(a, b):
    return a.split(' ', 1)[1] == b.split(' ', 1)[1]

def _問同做(目, 人, 做):
    if 目['被標']:
        return 做.rstrip('s') == 'label'
    return _同人(人, 目['人']) and 做.rstrip('s') == 目['做'].rstrip('s')

def _計次(a, b, *, 首=True, 尾=True, 步=1, 要到=False):
    w = 世界()
    距 = (式.常(b) - a).值()
    if 距 < 0 or 步 <= 0:
        return None
    格步, 餘 = divmod(距, 步)
    if 要到 and 餘:
        return None
    if 距 == 0:
        return (int(首 and 尾), '起點等於終點，只有兩端都納入才計這一個位置')
    n = w.和((格步, int(首), -int(not 尾 and 餘 == 0))).值()
    說首 = '計起點' if 首 else '排除起點'
    說尾 = '計落在格點的終點' if 尾 else '排除終點'
    return (n, f'{a} 到 {b} 相距 {距}，步距 {步}，完整步數 {格步}；{說首}、{說尾}，計 {n} 次')
計次 = _計次

def _標號(事實, 問):
    if len(事實) != 2 or not (連 := _連號.fullmatch(事實[1])) or (not (目 := _問件.fullmatch(問))):
        return None
    if (m := _全掃.fullmatch(事實[0])):
        if not _相同(m['單'], 連['單'], 目['單']) or not _問同做(目, m['人'], m['做']):
            return None
        if m['首'] and (m['首'], m['尾']) != (m['a'], m['b']):
            return None
        return _計次(int(m['a']), int(m['b']))
    if (m := _停前.fullmatch(事實[0])):
        做 = m['續做'] or m['做']
        同做 = m['做'] in ('begins', 'starts') or m['做'].rstrip('s') == 做.rstrip('s')
        a, b = (int(m['a']), int(m['b']))
        if a < b and 同做 and _相同(m['單'], m['次單'], m['末單'], 連['單'], 目['單']) and _問同做(目, m['人'], 做):
            return _計次(a, b, 尾=False)
    return None

def _落點(事實, 問):
    if len(事實) != 2 or not (m := _行程.fullmatch(事實[0])) or (not (步 := _步距.fullmatch(事實[1]))):
        return None
    a, b, s = (int(m['a']), int(m['b']), _數(步['距']))
    if not _相同(m['單'], m['次單'], 步['單']) or (b - a) * (1 if 步['向'] == 'up' else -1) < 0:
        return None
    數步 = _問步.fullmatch(問)
    數點 = _問點.fullmatch(問)
    目 = 數步 or 數點
    if not 目 or not _同人(m['人'], 目['人']) or (數點 and (not _相同(目['單'], m['單']))):
        return None
    結 = _計次(0, abs(b - a), 首=bool(數點), 步=s, 要到=True)
    if 結 is None:
        return None
    答, 說 = 結
    return (答, f"由 {m['單']} {a} 到 {b}。{說}")

def _時間(事實, 問):
    if len(事實) != 1:
        return None
    if (m := _讀數抽樣.fullmatch(事實[0])) and (目 := _讀數件問.fullmatch(問)):
        if _相同(m['單'], m['次單'], m['格']) and _相同(m['物'], 目['單']):
            return _計次(int(m['a']), int(m['b']))
    if (m := _讀數跨度.fullmatch(事實[0])) and (目 := _期間讀數問.fullmatch(問)):
        if m['事'].split(' ', 1)[1] == 目['事'] and _相同(m['單'], m['次單'], 目['單']):
            a, b = (int(m['a']), int(m['b']))
            if b >= a and 單數(m['單']) in {'second', 'minute', 'hour'}:
                return ((式.常(b) - a).值(), f"問經過的時間：結束讀數 {b} − 開始讀數 {a}，單位為 {m['單']}")
    return None

def _內點(事實, 問):
    if len(事實) == 1 and (m := _兩點.fullmatch(事實[0])) and (目 := _之間.fullmatch(問)):
        a, b = sorted((int(m['a']), int(m['b'])))
        if _相同(m['甲'], m['乙'], 目['錨']):
            return _計次(a, b, 首=False, 尾=False)
    return None

def _日期(事實, 問):
    if not _日問.fullmatch(問):
        return None
    if (m := _閉日.fullmatch(事實[0])):
        尾 = True
    elif (m := _復日.fullmatch(事實[0])):
        尾 = False
    else:
        return None
    a, b = (int(m['a']), int(m['b']))
    if m['甲'] != m['乙'] or not 1 <= a <= b <= calendar.monthrange(2000, _月[m['甲']])[1]:
        return None
    if len(事實) == 2:
        開 = _開日.fullmatch(事實[1])
        if not 尾 or not 開 or 開['月'] != m['乙'] or (int(開['日']) != b + 1):
            return None
        if int(開['日']) > calendar.monthrange(2000, _月[m['甲']])[1]:
            return None
    return _計次(a, b, 尾=尾)

def 解(q):
    if not re.search('\\b(?:numbered|position|reading|starts on|closed|closes|begins)\\b', q, re.I):
        return None
    句們 = tuple((s.strip().rstrip('.?').lower() for s in 題文正規.切句(q, '舊')))
    if len(句們) not in (2, 3):
        return None
    *事實, 問 = 句們
    for 讀 in (_標號, _落點, _時間, _內點, _日期):
        if (結 := 讀(事實, 問)):
            return 結
    return None
