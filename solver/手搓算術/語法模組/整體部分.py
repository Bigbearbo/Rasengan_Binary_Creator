# -*- coding: utf-8 -*-
import json
import re
from fractions import Fraction as F
from pathlib import Path
_檔 = Path(__file__).resolve().parent / '英文階梯' / '概念表_分' / '整體部分.jsonl'
_快 = None

def _表() -> dict:
    global _快
    if _快 is None:
        d, 單 = ({}, {})
        with open(_檔, encoding='utf-8') as f:
            for L in f:
                if not L.strip():
                    continue
                x = json.loads(L)
                k = x.get('細類')
                if not k or k == '節點':
                    continue
                d.setdefault(k, []).append(x['詞'])
                if k.startswith('單位·'):
                    單[x['詞'].lower()] = (k, x.get('標', x['詞']))
        d['_單位'] = 單
        _快 = d
    return _快

def _alt(k: str) -> str:
    return '|'.join(sorted((re.escape(w) for w in _表().get(k, [])), key=len, reverse=True))

def _單位(w: str):
    return _表()['_單位'].get((w or '').lower().strip('.'))

def _幹(w: str) -> str:
    import 每句出事實 as M
    return M._幹(w.strip().lower())

def _代(s: str):
    import 數
    out, 值們, i = ([], [], 0)
    for x in 數.吃數(s):
        if x.角色 == '名字' or x.起 < i:
            continue
        out.append(s[i:x.起])
        out.append(f'#{len(值們)}#')
        值們.append(x)
        i = x.迄
    out.append(s[i:])
    return (''.join(out), 值們)
_號 = '#(\\d+)#'

def _值(值們, g: str | None) -> F | None:
    return None if g is None else F(值們[int(g)].值)

class _題:

    def __init__(self):
        self.整體 = None
        self.整體of = None
        self.量 = None
        self.單 = None
        self.份N = None
        self.份詞 = None
        self.分K = None
        self.分源 = '全'
        self.剩分 = None
        self.去n = None
        self.去們 = []
        self.給n = None
        self.給分 = None
        self.吃n = None
        self.吃分 = None
        self.吃每 = False
        self.分人 = None
        self.收人 = None

def _同人(記: str | None, w: str | None) -> bool:
    if 記 is None or w is None:
        return True
    from 分層 import 詞形
    return 詞形.詞組單數(記.split()[-1]) == 詞形.詞組單數(w.split()[-1])

def _整體片(題: _題, t: str):
    W = _alt('整體物')
    動 = '(?:is|was|has|holds|contains)\\b'
    泛 = f'(?!{動})[a-z]+(?:\\s+(?!{動}|of\\b)[a-z]+)?'
    m = re.match(f'(?i)^(?:(?:a|an|the|one)|{_號})\\s+(?:{_號}[- ]?(?P<u>[a-z]+)\\s+)?(?P<w>{W}|{泛})(?:\\s+of\\s+(?P<of>[a-z]+))?(?:\\s+{_號}\\s*-?(?P<u2>[a-z]+)\\s+long)?\\s+(?P<rest>{動}.+)$', t)
    if not m:
        return (None, m)
    return (m, m)

def _讀身(題: _題, s: str, 值們) -> bool:
    t = s.rstrip('.!').strip()
    T = _表()
    mf = re.search('#(\\d+)#\\s+of\\s+(?:the\\s+)?#(\\d+)#\\s+equal\\s+[a-z]+\\s+of\\b', t)
    if mf:
        a, b = (_值(值們, mf.group(1)), _值(值們, mf.group(2)))
        if not (b and 0 < a < b):
            return False
        from types import SimpleNamespace
        值們 = list(值們) + [SimpleNamespace(值=a / b)]
        t = t[:mf.start()] + f'#{len(值們) - 1}# of' + t[mf.end():]
    P, H, C = (_alt('份詞'), _alt('人詞'), _alt('容器詞'))
    切, 分享, 共, 吃, 給, 去 = (_alt('切動詞'), _alt('分享動詞'), _alt('共享動詞'), _alt('吃動詞'), _alt('給動詞'), _alt('去掉被動'))
    用 = _alt('用掉動詞')
    剩形 = _alt('剩形容')
    if not (P and H and 切 and 分享):
        return False
    P, H, C = (f'(?:{P}|[a-z]+)', f'(?:{H}|[a-z]+)', f'(?:{C}|[a-z]+)')
    m, _ = _整體片(題, t)
    首號 = re.match(f'^{_號}', t)
    if m is not None and (首號 and _值(值們, 首號.group(1)) != 1 or (題.整體 is not None and _幹(m.group('w').split()[-1]) != _幹(題.整體.split()[-1]))):
        m = None
    if m is not None:
        題.整體 = m.group('w').lower()
        題.整體of = m.group('of') or 題.整體of
        g數 = re.findall(_號, t[:m.start('rest')])
        u = m.group('u') or m.group('u2')
        if g數 and 首號 and (g數[0] == 首號.group(1)):
            g數 = g數[1:]
        if g數:
            if len(g數) != 1 or not u or (not _單位(u)):
                return False
            題.量, 題.單 = (_值(值們, g數[0]), _單位(u))
        rest = m.group('rest')
        mm = re.fullmatch(f'(?i)is\\s+(?:{切})\\s+into\\s+{_號}\\s+(?:equal\\s+|equal-sized\\s+)?(?P<p>{P})', rest)
        if mm:
            題.份N, 題.份詞 = (_值(值們, mm.group(1)), mm.group('p').lower())
            return True
        mm = re.fullmatch(f'(?i)is\\s+(?:{分享})\\s+(?:equally\\s+)?(?:among|between|by|with)\\s+{_號}\\s+(?P<h>{H}|{C})(?:\\s+equally)?', rest)
        if mm and (re.search('(?i)\\bequally\\b', rest) or re.search('(?i)\\bshared\\b', rest)):
            題.分K, 題.分人 = (_值(值們, mm.group(1)), mm.group('h').lower())
            return True
        mm = re.fullmatch(f'(?i)is\\s+(?:{分享})\\s+equally\\s+into\\s+{_號}\\s+(?:{C})', rest)
        if mm:
            題.分K = _值(值們, mm.group(1))
            return True
        mm = re.fullmatch(f'(?i)(?:holds|contains|has)\\s+{_號}\\s*(?P<u>[a-z]+)(?:\\s+of\\s+[a-z]+)?', rest)
        if mm and _單位(mm.group('u')) and (題.量 is None):
            題.量, 題.單 = (_值(值們, mm.group(1)), _單位(mm.group('u')))
            return True
        mm = re.fullmatch(f"(?i)has\\s+{_號}\\s+(?:of it\\s+)?(?:{_alt('剩詞')})", rest)
        if mm and 題.剩分 is None:
            v = _值(值們, mm.group(1))
            if not 0 < v < 1:
                return False
            題.剩分 = v
            return True
        return False
    if 題.整體 is None:
        return False
    mm = re.fullmatch(f'(?i)it\\s+is\\s+(?:{分享})\\s+equally\\s+(?:into|among|between)\\s+{_號}\\s+(?P<h>{C}|{H})', t)
    if mm and 題.分K is None:
        題.分K, 題.分人 = (_值(值們, mm.group(1)), mm.group('h').lower())
        return True
    mm = re.fullmatch(f'(?i){_號}\\s+(?P<h>{H})\\s+(?:then\\s+)?(?:{共})\\s+(?:all\\s+)?(?:of\\s+)?the\\s+(?:(?P<剩>{剩形})\\s+)?(?P<x>[a-z]+(?:\\s+[a-z]+)?)(?:\\s+of\\s+(?P<xof>[a-z]+))?\\s+equally', t)
    if mm and 題.分K is None:
        x = mm.group('x').lower()
        if mm.group('xof') and mm.group('xof').lower() != (題.整體of or ''):
            return False
        if 題.份詞 and _幹(x) == _幹(題.份詞) and (not mm.group('剩')):
            題.分K, 題.分源, 題.分人 = (_值(值們, mm.group(1)), '片', mm.group('h').lower())
            return True
        if _幹(x.split()[-1]) == _幹(題.整體.split()[-1]):
            if mm.group('剩') and 題.剩分 is None:
                return False
            題.分K, 題.分源, 題.分人 = (_值(值們, mm.group(1)), '剩' if mm.group('剩') else '全', mm.group('h').lower())
            return True
        return False
    mm = re.fullmatch(f'(?i)(?:if\\s+)?(?:then\\s+|another\\s+)?{_號}\\s+(?:more\\s+|other\\s+)?(?:of the\\s+)?(?P<p>{P})\\s+(?:are|were|is|was|have been|has been|had been)\\s+(?:also\\s+|then\\s+)?(?P<v>{去})', t)
    if mm and 題.份N:
        if _幹(mm.group('p')) != _幹(題.份詞):
            return False
        題.去們.append((_值(值們, mm.group(1)), mm.group('v').lower() in {w.lower() for w in _表().get('吃被動', [])}))
        題.去n = sum((n for n, _ in 題.去們))
        題.去吃 = all((吃 for _, 吃 in 題.去們))
        return True
    mm = re.fullmatch(f'(?:[A-Z][a-z]+|He|She|They)\\s+(?:{吃})\\s+#(\\d+)#\\s+(?:of the\\s+)?(?P<p>{P})', t)
    if mm and 題.份N and (not 題.分K):
        if _幹(mm.group('p')) != _幹(題.份詞):
            return False
        題.去們.append((_值(值們, mm.group(1)), True))
        題.去n = sum((n for n, _ in 題.去們))
        題.去吃 = all((吃 for _, 吃 in 題.去們))
        return True
    mm = re.fullmatch(f'(?i){_號}\\s+(?P<h>{H})\\s+(?:then\\s+)?(?:{給})\\s+their\\s+shares\\s+to\\s+(?:one|a|another|their|#\\d+#)\\s+(?P<h2>{H})(?:\\s+who\\s+(?:has|had|did not get|does not have)\\s+no\\s+share|\\s+who\\s+(?:did not get|does not have)\\s+a\\s+share)?', t)
    if mm and 題.分K and (題.給n is None) and _同人(題.分人, mm.group('h')):
        題.給n, 題.收人 = (_值(值們, mm.group(1)), mm.group('h2').lower())
        return True
    mm = re.fullmatch(f"(?i){_號}\\s+(?P<h>{H})\\s+(?:then\\s+)?(?:{吃}{('|' + 用 if 用 else '')})\\s+their\\s+shares", t)
    if mm and 題.分K and (題.吃n is None) and _同人(題.分人, mm.group('h')):
        題.吃n = _值(值們, mm.group(1))
        return True
    mm = re.fullmatch(f'(?i){_號}\\s+(?P<h>{H})\\s+(?:then\\s+)?(?:{給})\\s+{_號}\\s+of\\s+(?:her|his|their)\\s+share\\s+to\\s+(?:a|one|another|her|his|their)\\s+(?P<h2>{H})', t)
    if mm and 題.分K and (題.給分 is None) and (_值(值們, mm.group(1)) == 1) and _同人(題.分人, mm.group('h')):
        題.給分, 題.收人 = (_值(值們, mm.group(3)), mm.group('h2').lower())
        return True
    mm = re.fullmatch(f'(?i)(?:(?P<每>each)|#(?P<k>\\d+)#)\\s+(?P<h>{H})\\s+(?:then\\s+)?(?:{吃})\\s+#(?P<f>\\d+)#\\s+of\\s+(?:her|his|their)\\s+share', t)
    if mm and 題.分K and (題.吃分 is None) and _同人(題.分人, mm.group('h')):
        if not mm.group('每') and _值(值們, mm.group('k')) != 1:
            return False
        題.吃分 = _值(值們, mm.group('f'))
        題.吃每 = bool(mm.group('每'))
        return 0 < 題.吃分 <= 1
    return False

def _問(題: _題, q: str, 值們):
    t = q.rstrip('?').strip()
    W, P, H, C = (_alt('整體物'), _alt('份詞'), _alt('人詞'), _alt('容器詞'))
    P, H, C = (f'(?:{P}|[a-z]+)', f'(?:{H}|[a-z]+)', f'(?:{C}|[a-z]+)')
    分問 = _alt('分數問詞')
    剩 = _alt('剩詞')
    整詞 = {題.整體, 題.整體.split()[-1]} | ({題.整體of, f'{題.整體} of {題.整體of}'} if 題.整體of else set())
    整alt = '|'.join(sorted((re.escape(w) + '(?:e?s)?' for w in 整詞), key=len, reverse=True))
    mm = re.fullmatch(f'(?i)what\\s+(?:{分問})\\s+(?:of\\s+(?:the|this|that|a|an)\\s+(?:whole\\s+|entire\\s+|original\\s+)?(?:{整alt})\\s+)?(?P<r>.+)', t)
    if mm and 分問:
        if re.match('(?i)of\\b', mm.group('r')):
            return None
        r = mm.group('r').lower()
        m2 = re.fullmatch(f'does\\s+each\\s+(?P<h>{H})\\s+(?:get|receive|have|eat)', r)
        if m2:
            return ('每份', '分', None) if _同人(題.分人, m2.group('h')) else None
        if re.fullmatch(f'(?:is|was)\\s+(?:{剩})|(?:{剩})|is\\s+(?:still\\s+)?(?:{剩})(?:\\s+over)?', r):
            return ('剩', '分', None)
        if re.fullmatch('(?:has|have)\\s+been\\s+eaten|(?:was|were|is)\\s+eaten|did\\s+they\\s+eat|have\\s+they\\s+eaten', r):
            return ('吃總', '分', None)
        if re.fullmatch('(?:has|did)\\s+(?:he|she)\\s+(?:eaten|eat)', r):
            return ('吃一', '分', None)
        m2 = re.fullmatch(f'does\\s+(?:the|that|this|her|his|their)\\s+(?P<h>{H})\\s+(?:get|receive|have)', r)
        if m2:
            return ('友', '分', None) if _同人(題.收人, m2.group('h')) else None
        return None
    mm = re.fullmatch(f'(?i)how\\s+many\\s+(?P<p>{P})\\s+(?:does|will|did)\\s+each\\s+(?P<h>{H})\\s+(?:get|receive|have)', t)
    if mm and 題.份詞 and (_幹(mm.group('p')) == _幹(題.份詞)) and _同人(題.分人, mm.group('h')):
        return ('每人片', '片', None)
    mm = re.fullmatch(f'(?i)(?:how\\s+long\\s+is\\s+each\\s+(?P<p>{P})|what\\s+is\\s+the\\s+length\\s+of\\s+each\\s+(?P<p2>{P}))(?:\\s+in\\s+(?P<u>[a-z]+))?', t)
    if mm:
        return ('份', '量', mm.group('u'))
    mm = re.fullmatch(f'(?i)how\\s+(?:much(?:\\s+[a-z]+)?|many\\s+(?P<u>[a-z]+)(?:\\s+of\\s+[a-z]+)?)\\s+(?:is|are)\\s+(?:there\\s+)?in\\s+each\\s+(?P<h>{C})', t)
    if mm and _同人(題.分人, mm.group('h')):
        return ('每份', '量', mm.group('u'))
    mm = re.fullmatch(f'(?i)how\\s+(?:much(?:\\s+[a-z]+)?|many\\s+(?P<u>[a-z]+)(?:\\s+of\\s+[a-z]+)?)\\s+(?:does|will|did)\\s+each\\s+(?P<h>{H})\\s+(?:get|receive|have)', t)
    if mm and _同人(題.分人, mm.group('h')):
        return ('每份', '量', mm.group('u'))
    return None

def 讀(讀者, 句們: list[str]):
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return '不歸'
    t0, _ = _代(句們[0])
    if _整體片(_題(), t0.rstrip('.!').strip())[0] is None:
        return '不歸'
    題 = _題()
    for s in 句們[:-1]:
        t, 值們 = _代(s)
        if not _讀身(題, t, 值們):
            return '不歸'
    if 題.整體 is None or not (題.份N or 題.分K or 題.剩分):
        return '不歸'
    t, 值們 = _代(句們[-1])
    問 = _問(題, t, 值們)
    if 問 is None:
        return '不歸'
    鍵, 型, 問單 = 問
    for n in (題.份N, 題.分K, 題.去n, 題.給n, 題.吃n):
        if n is not None and (n <= 0 or n.denominator != 1):
            return '不歸'
    if 題.去n is not None and 題.去n > 題.份N:
        return '【關係讀錯】整體部分：去掉的份數多於切成的份數'
    for n in (題.給n, 題.吃n):
        if n is not None and n > 題.分K:
            return '【關係讀錯】整體部分：給出／吃掉的人數多於分到的人數'
    if 型 == '量':
        if 題.量 is None or 題.單 is None:
            return '不歸'
        if 問單 and (_單位(問單) or (None, None))[1] != 題.單[1]:
            return '不歸'
    簿 = 讀者.簿
    整名 = 題.整體of or 題.整體
    物 = 簿.物號(_幹(整名.split()[-1]))
    簿.物註[物] = '可分'
    行們 = []

    def 開(v, 前):
        名 = 簿.新量名(前)
        簿.量名[名] = v
        return 名

    def 比(a, b, k, 物號=物):
        行們.append(('比較', 'W整體', 0, a, b, 物號, '倍', F(k)))
    量 = {}
    量['全'] = 開(F(1) if 型 != '量' else 題.量, 'w')
    被分 = 量['全']
    if 題.剩分 is not None:
        量['剩已'] = 開(None, 'r')
        比(量['剩已'], 量['全'], 題.剩分)
        if 題.分源 == '剩':
            被分 = 量['剩已']
    if 題.份N:
        量['份'] = 開(None, 'p')
        比(量['全'], 量['份'], 題.份N)
    if 題.分K:
        if 題.分源 == '片':
            片物 = 簿.物號(_幹(題.份詞))
            量['片總'] = 開(題.份N, 'n')
            量['每人片'] = 開(None, 'c')
            比(量['片總'], 量['每人片'], 題.分K, 片物)
            量['每份'] = 開(None, 's')
            比(量['全'], 量['每份'], 題.分K)
        else:
            量['每份'] = 開(None, 's')
            比(被分, 量['每份'], 題.分K)
    if 題.去n is not None:
        量['去'] = 開(None, 'e')
        比(量['去'], 量['份'], 題.去n)
        量['剩'] = 開(None, 'r')
        行們.append(('加總', 'W整體', 0, 量['全'], [量['去'], 量['剩']]))
        if getattr(題, '去吃', False):
            量['吃總'] = 量['去']
        elif any((吃 for _, 吃 in 題.去們)):
            量['吃總'] = 開(None, 'e')
            比(量['吃總'], 量['份'], sum((n for n, 吃 in 題.去們 if 吃)))
    if '每份' in 量 and 題.分源 != '片':
        if 題.給n is not None:
            量['友'] = 開(None, 'f')
            比(量['友'], 量['每份'], 題.給n)
        if 題.給分 is not None:
            量['友'] = 開(None, 'f')
            比(量['友'], 量['每份'], 題.給分)
        if 題.吃n is not None:
            量['吃總'] = 開(None, 'e')
            比(量['吃總'], 量['每份'], 題.吃n)
            量['剩'] = 開(None, 'r')
            行們.append(('加總', 'W整體', 0, 量['全'], [量['吃總'], 量['剩']]))
        if 題.吃分 is not None:
            量['吃一'] = 開(None, 'e')
            比(量['吃一'], 量['每份'], 題.吃分)
            if 題.吃每:
                量['吃總'] = 開(None, 'e')
                比(量['吃總'], 量['吃一'], 題.分K)
    if 鍵 == '剩' and '剩' not in 量 and ('剩已' in 量) and (not 題.分K):
        鍵 = '剩已'
    if 鍵 == '吃一' and 題.吃每:
        return '不歸'
    if 鍵 not in 量:
        return '不歸'
    if 型 == '片' and 題.份N % 題.分K:
        return '【關係讀錯】整體部分：片數不能平分給每個人'
    簿.事實.extend(行們)
    簿.問 = 量[鍵]
    return None
