# -*- coding: utf-8 -*-
import collections
import json
import os
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
表檔 = os.path.join(HERE, '英文階梯', '說法表.jsonl')

def 全關():
    return '--不要A1四十五' in sys.argv or os.environ.get('A1四十五') == '0'

def 重讀表():
    import 引擎規則資料 as 版
    if 版.現用() is not None:
        return 版.快取('A1.重讀表', lambda: [d for d in 版.逐列(版.說法) if d.get('線') == 'A1' and d.get('類') == '重讀'])
    if not hasattr(重讀表, '快'):
        out = []
        try:
            for l in open(表檔, encoding='utf-8'):
                if l.strip():
                    d = json.loads(l)
                    if d.get('線') == 'A1' and d.get('類') == '重讀':
                        out.append(d)
        except Exception:
            out = []
        重讀表.快 = out
    return 重讀表.快

def 序改():
    rows = [r for r in 重讀表() if not r.get('程式')]
    if not rows:
        return None
    return tuple(((r['子族'], r['說法'], r['動作'], r['例'], r.get('條件')) for r in rows))

def 字彙():
    import 引擎規則資料 as 版
    if 版.現用() is not None:
        return 版.快取('A1.字彙', _表字彙)
    if not hasattr(字彙, '快'):
        字彙.快 = _表字彙()
    return 字彙.快

def _表字彙():
    w = set()
    for r in 重讀表():
        for k in ('說法', '動作', '條件'):
            t = r.get(k) or ''
            t = re.sub('\\\\[a-zA-Z]', ' ', t)
            w |= {x.lower() for x in re.findall('[A-Za-z]+', t)}
    w |= {_鍵(x) for x in list(w)}
    return w

def _鍵(x):
    import 英文樣板_A1四十二 as A42
    k = A42._單(x.lower())
    return k[:-1] if k.endswith('s') and len(k) > 3 else k
_數詞 = set('one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand half twice double triple dozen'.split())

def _詞們(t):
    import 英文樣板_A1四十二 as A42
    名, 數, 詞 = (collections.Counter(), collections.Counter(), collections.Counter())
    低 = {w.lower() for w in re.findall('\\b[a-z]+\\b', t)}
    for m in re.finditer('\\$?\\d+(?:,\\d{3})*(?:\\.\\d+)?(?:/\\d+)?%?|[A-Za-z]+', t):
        x = m.group(0)
        if x[0].isdigit() or x[0] == '$':
            數[x.replace('$', '').replace(',', '')] += 1
        elif x.lower() in _數詞:
            數[x.lower()] += 1
        elif x[0].isupper() and x not in A42._非名 and (x.lower() not in 低) and (x.lower() not in 字彙()):
            名[x] += 1
        else:
            詞[_鍵(x)] += 1
    return (名, 數, 詞)

def 重讀守門(原, 改, 補主=None, 容=()):
    if 全關() or '--不要A1四十五重讀守門' in sys.argv:
        return None
    n0, d0, w0 = _詞們(原)
    n1, d1, w1 = _詞們(改)
    if d0 != d1:
        return f'說法重讀守門：數字變了（{dict(d0 - d1)} → {dict(d1 - d0)}）'
    多, 少 = (n1 - n0, n0 - n1)
    if 少:
        return f'說法重讀守門：人名少了 {dict(少)}'
    if 多:
        if not (補主 and set(多) == {補主} and (多[補主] == 1) and (set(n0) == {補主})):
            return f'說法重讀守門：人名多了 {dict(多)}（只准全題單一主角時補一次）'
    彙 = 字彙()
    容 = {_鍵(w) for w in 容}
    變 = sorted((w for w in set(w0) | set(w1) if w not in 彙 and (w1[w] < w0[w] and w not in 容 or (w1[w] > w0[w] and (not w0[w])))))
    if 變:
        return f'說法重讀守門：沒登記的詞改了 {變}（說法表 線＝A1 類＝重讀 沒有這些詞；物／名詞片語不准換）'
    return None
_排除RX = '(?i),?\\s+(?:and |but )?(?:not|rather than|instead of) (?:in )?((?:square |cubic )?[a-z]+)\\?$'

def 剝排除(問):
    m = re.search(_排除RX, 問)
    if not m:
        return (問, None)
    return (問[:m.start()] + '?', m.group(1).lower())

def 是單位(w):
    import 英文樣板_A1四十 as A40
    w = w.lower().strip()
    if w.startswith('square '):
        w = w[7:]
    if not hasattr(是單位, '快'):
        try:
            是單位.快 = {A40._u(x[7:] if x.startswith('square ') else x) for pair in A40._換算圖() for x in pair}
        except Exception:
            是單位.快 = set()
    return A40._u(w) in 是單位.快

def 問句有單位詞(問):
    return any((是單位(x) for x in re.findall('(?i)\\b[a-z]+\\b', 問) if x.lower() not in ('in', 'a', 'an', 'the', 'of', 'is', 'what')))
_非單位 = set('the a an total all his her their its my our your each order this that these those both addition which comparison\ngeneral time cash advance fact case contrast return person front back exchange charge stock place turn order line full\n'.split())

def 未知單位(問, *, 目標=None):
    if os.environ.get('A1四十六') == '0':
        return None
    for m in re.finditer('(?i)\\bin ((?:square |cubic )?[a-z]+(?: [a-z]+)?)', 問):
        if _修飾他物(問, m.start(), 目標):
            continue
        ws = m.group(1).lower().split()
        if ws[0] in _非單位:
            continue
        if ws[0] in ('square', 'cubic'):
            if len(ws) < 2 or not 是單位(ws[1]):
                return ' '.join(ws)
            continue
        if len(ws) == 2 and ws[1] in ('unit', 'units'):
            return ' '.join(ws)
        if not 是單位(ws[0]):
            return ws[0]
    return None

def _修飾他物(問, i, 目標):
    if not 目標:
        return False
    前 = 問[:i]
    mc = list(re.finditer('(?i)\\b(?:for comparison with|in comparison with|in comparison to|compared (?:to|with)|to compare (?:it )?(?:to|with)|versus|vs\\.?)\\b', 前))
    if mc and (not re.search('(?i)\\bthe (?:area|size|surface) of the\\b', 前[mc[-1].end():])):
        return True
    m = re.search('(?i)\\b(?:the|a|an|his|her|their|its)\\s+((?:[a-z]+ ){0,2}[a-z]+)\\s+$', 前)
    if not m:
        return False
    名 = m.group(1).lower().split()[-1]
    目 = {w.rstrip('s') for w in 目標.lower().split()}
    return 名.rstrip('s') not in 目 and 名 not in ('area', 'size', 'surface')

def 所求單位(問, 式=('how many',), *, 後='\\b', 平方=False, 錨=False, 剝=False, 目標=None):
    排 = None
    if 剝:
        問, 排 = 剝排除(問)
        if re.search('(?i)\\b(?:not|rather than|instead of)\\b', 問):
            return (None, 排 or '?', 問)
    w = '(?:square [a-z]+|[a-z]+)' if 平方 else '[a-z]+'
    for f in 式:
        m = None
        if f == 'in尾':
            m = re.search('(?i)\\bin (' + w + ')\\?$', 問)
            if m and _修飾他物(問, m.start(), 目標):
                m = None
        elif f == 'how many':
            m = re.match('(?i)how many (' + w + ')' + 後, 問) if 錨 else re.search('(?i)\\bhow many (' + w + ')' + 後, 問)
        elif f == '名詞of':
            m = re.search('(?i)\\b(?:calculate|find|determine|what is) the (?:total )?(?:amount|number|volume) of ([a-z]+)\\b', 問)
        elif f == 'in任':
            m2 = re.search('(?i)\\bin (' + w + ') and (?:in )?(' + w + ')\\b', 問)
            if m2 and 是單位(m2.group(1)) and 是單位(m2.group(2)):
                return (None, '多', 問)
            m = re.match('(?i)in (' + w + '),', 問)
            if not (m and 是單位(m.group(1))):
                c = [x for x in re.finditer('(?i)\\bin (' + w + ')\\b', 問) if 是單位(x.group(1)) and (not _修飾他物(問, x.start(), 目標))]
                m = c[0] if len(c) == 1 else None
        elif f == '插入':
            m = re.search(', in ([a-z]+),', 問)
            if m:
                return (m.group(1), 排, 問.replace(m.group(0), ''))
        if m:
            return (m.group(1), 排, 問)
    return (None, 排, 問)
from fractions import Fraction
_N = '(\\d+(?:\\.\\d+)?)'

def _拆(q):
    import 英文樣板_A1四十二 as A42
    p = A42.拆(q)
    if not p:
        return None
    t = ' '.join(p[0]) + ' ' + p[1]
    t = re.sub('(?i)\\b(?:the two of them|two of them|two equal shares|between the two)\\b', ' ', t)
    t = re.sub('(?i)(?:^|(?<=[.!?] ))One (?=[a-z]+ (?:costs|is|sells))', ' ', t)
    return (p[0], p[1].strip(), A42._數們(t))

def _ok(v, 過程):
    import 英文樣板_A1四十四 as A44
    return A44._ok(v, 過程)

def _同(a, b):
    import 英文樣板_A1四十四 as A44
    if not a or not b:
        return False
    return A44._同詞(a, b) or a.lower().rstrip('s') == b.lower().rstrip('s')

def _名們(t):
    import 英文樣板_A1四十四 as A44
    out = []
    for w, a, b in A44.名位(t):
        if w not in out:
            out.append(w)
    return out
_總詞 = '(?:together|in total|combined|between them|altogether|in all|total)'
_多 = {'more': 1, 'extra': 1, 'larger': 1, 'bigger': 1, 'greater': 1, 'fewer': -1, 'less': -1, 'smaller': -1}
import 規則語言 as _R
_倍詞 = {**_R.值('運算·倍·字', '倍'), 'half': Fraction(1, 2)}
_倍RX = '(' + _R.編譯('比較·倍·K', 位置='比較倍K.A1四十五') + '|half)'

def _倍(w):
    w = w.lower()
    import 英文拆接 as _拆
    return Fraction(_倍詞[w]) if w in _倍詞 else Fraction(_拆.數字詞(w.split()[0]))
_序詞 = {'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}
族們 = ()
觸發詞 = {'裝箱剩': {'are full'}, '週期剪髮': {'a haircut costs'}}
_自綁時點 = {'增減百分比反推'}

def 試(q):
    if '--不要A1四十五樣板' in sys.argv or 全關():
        return None
    多時點 = len({m.lower() for m in re.findall('(?i)\\b(?:last|this|next) (?:year|month|week)\\b|\\b(?:yesterday|today|tomorrow)\\b', q)}) >= 2
    for 名, f in 族們:
        if f'--不要A1四十五{名}' in sys.argv:
            continue
        if 多時點 and 名 not in _自綁時點:
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    return None
自測對 = (('數', 'Ava received $80. She spent 1/8 of the money on clothes. How much money is left?', 'Ava has $80. She spent 1/4 of it on clothes. How much money does Ava have left?', 'Ava', False), ('數', 'Ava received 30 stickers. She gave 12 stickers away. How many stickers does Ava still own?', 'Ava has 30 stickers. She gave 21 stickers away. How many stickers does Ava have?', None, False), ('人', 'Mia received $80. Her brother Leo spent $12. How much money is left?', 'Mia has $80. Her brother Leo spent $12. How much money does Mia have left?', 'Mia', False), ('物', "Ben received 20 coins. Then he put 5 of them in his jar. How many coins are in Ben's jar?", 'Ben has 20 coins. Then he put 5 of them in his jar. How many coins does Ben have?', None, False), ('正', 'Ava received $80. She spent 1/8 of the money on clothes and then paid $12 for a movie ticket. How much money is left?', 'Ava has $80. She spent 1/8 of it on clothes and another $12 on a movie ticket. How much money does Ava have left?', 'Ava', True))

def 自測():
    壞 = 0
    for 類, 原, 改, 主, 該過 in 自測對:
        r = 重讀守門(原, 改, 主)
        ok = (r is None) == 該過
        壞 += not ok
        print(f"{('過' if ok else '壞')} [{類}] {r or '放行'}")
    print(f'自測 {len(自測對) - 壞}/{len(自測對)}')
    return 壞
if __name__ == '__main__':
    sys.path.insert(0, HERE)
    if '--自測' in sys.argv:
        sys.exit(1 if 自測() else 0)
