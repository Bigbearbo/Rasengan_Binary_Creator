# -*- coding: utf-8 -*-
import re
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
螺旋宣告 = {'名': '所求主人守門', '檔': '分層\\所求主人守門.py', '階': 1, '吃': ['擁有'], '禁': [], '寫': ['拒（查錯：所求主人）'], '來源洞': ['變形-獵1201a', '變形-獵1201e'], '前綴': '守門·所求主人', '開關': '--不要A1所求主人守門', '守': ['所求主人（非 -／群體／代名詞）在事實行的結構格與原句都沒出現 → 拒（缺資訊）'], '入口': '量_正版卡全部 跑()（所有欄）／所求主人守門.查', '註': 'A1 第十四任；外層守門，不動各塊本體'}
開 = '--不要A1所求主人守門' not in _sys.argv
開式內 = '--不要A1所求主人放寬' not in _sys.argv
_不管 = {'-', '所求', '?', '？', '', 'x'}
_群字 = re.compile('\\b(they|them|their|both|all|total|altogether|together|family|families|everyone|everybody|each|every|we|us|our|he|him|his|she|her|it|its|i|me|my|you|your|group|team|class|people|person|other|others|rest|remaining|combined|whole|someone|somebody|anyone|nobody|and|or|siblings?|friends|kids|children|parents|brothers|sisters|cousins|couple|twins|pair|students|members|players|guests|workers|employees|neighbors|neighbours)\\b')
_虛字 = {'the', 'of', 'a', 'an', 'in', 'on', 'at', 'for', 'to', 'with', 'by', 'per', 'from', 'new', 'old', 'first', 'second', 'third', 'last', 'next', 'this', 'that', 'mr', 'mrs', 'ms', 'dr', 'miss'}

def _詞(s):
    return [Z.單數(w) for w in re.findall('[a-z]+', str(s).lower())]

def _所求主人(lines):
    行們 = Z.讀行(lines)
    asks = [(t, raw) for _, t, raw in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], EQ.呼)):
        return (None, 行們)
    Q = asks[0][0][0]
    if Q.名 in ('ask', 'equation') or len(Q) < 2 or isinstance(Q[0], EQ.呼):
        return (None, 行們)
    if not any((str(a).strip() in ('?', '？') for a in Q)):
        return (None, 行們)
    return (str(Q[0]).strip(), 行們)

def 查(lines, 原=None):
    if not 開式內:
        try:
            主, 行們 = _所求主人(list(lines))
        except Exception:
            return None
        return None if 主 is None else _查一(主, 行們)
    原 = 參考算法回ask(原) if 原 else 原
    for ls in (lines, 原) if 原 else (lines,):
        try:
            主們, 行們 = _式內主人(list(ls))
        except Exception:
            continue
        for 主 in dict.fromkeys(主們):
            因 = _查一(主, 行們)
            if 因:
                return 因
    return None

def 參考算法回ask(原):
    import re
    原 = [str(l) for l in 原]
    參 = [l for l in 原 if l.lstrip().startswith('參考算法(')]
    if not 參:
        return 原
    m = re.match('\\s*參考算法\\((.*)\\)\\s*(#\\s*\\d+)?\\s*$', 參[-1])
    out = [l for l in 原 if not l.lstrip().startswith('參考算法(')]
    if not m:
        return out
    for k, l in enumerate(out):
        a = re.match('(\\s*)ask\\((.*)\\)(\\s*\\.?\\s*(?:\\".*|#.*)?)$', l)
        if a:
            out[k] = f'{a.group(1)}ask({m.group(1)}){a.group(3)}'
            break
    return out

def _式內主人(lines):
    行們 = Z.讀行(lines)
    asks = [t for _, t, raw in 行們 if t.名 == 'ask']
    if len(asks) != 1:
        return ([], 行們)
    出 = []

    def 走(z):
        if not isinstance(z, EQ.呼):
            return
        if z.名 not in _算名 and len(z) >= 2 and (not isinstance(z[0], EQ.呼)) and any((str(a).strip() in ('?', '？') for a in z)):
            出.append(str(z[0]).strip())
        for a in z:
            走(a)
    for a in asks[0]:
        走(a)
    return (出, 行們)
_算名 = {'ask', 'add', 'sub', 'mul', 'div', 'equation', 'max', 'min', 'round', 'floor', 'ceil', 'abs', 'sum', 'avg', 'average_of'}

def _事實有人名(行們, 主):
    for _, t, raw in 行們:
        if t.名 in ('ask', '參考算法') or len(t) < 1 or isinstance(t[0], EQ.呼):
            continue
        w = str(t[0]).strip().lower()
        if w != 主 and re.fullmatch('[a-z]{3,}', w) and (not _群字.search(w)) and re.search('\\b' + w.capitalize() + '\\b', raw):
            return True
    return False

def _查一(主, 行們):
    主 = 主.split('｜')[0].split('|')[0].strip().lower()
    if 主 in _不管 or '[' in 主 or ',' in 主 or _群字.search(主):
        return None
    實 = [w for w in _詞(主) if len(w) >= 3 and w not in _虛字]
    if not 實:
        return None
    if not re.fullmatch('[a-z]+', 主):
        return None
    問句 = next((raw for _, t, raw in 行們 if t.名 == 'ask'), '')
    問句 = 問句.split('"', 1)[1] if '"' in 問句 else ''
    if not re.search('(?<=[a-z,] )' + 主.capitalize() + '\\b', 問句):
        if not 開式內 or not 問句 or any((w in _詞(問句) for w in 實)) or (not _事實有人名(行們, 主)):
            return None
    事字 = set()
    for _, t, raw in 行們:
        if t.名 in ('ask', '參考算法'):
            continue
        事字.update(_詞(raw))
    if not 事字 or any((w in 事字 for w in 實)):
        return None
    return f'所求主人守門：所求問 {主}，卡上沒有任何一行事實提到 {主}［缺資訊：換主人／卡寫錯人］'

def _記(值, 因):
    from 分層 import 守門只報告 as _只報
    return _只報.放('所求主人', 值, 因)

def 守結果(lines, r, 原=None):
    if not 開 or not isinstance(r, dict) or r.get('status') != 'ok' or (not lines):
        return r
    因 = 查(lines, 原)
    if 因 is None:
        return r
    if _記(r.get('value'), 因):
        from 分層 import 守門只報告 as _只報
        return _只報.附(r, [_只報.一筆('所求主人', r.get('value'), 因)])
    return {'status': '拒', 'reason': 因, '被擋值': r.get('value')}
