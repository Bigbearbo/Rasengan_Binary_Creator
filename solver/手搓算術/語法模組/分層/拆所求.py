# -*- coding: utf-8 -*-
import re, sys, collections
from pathlib import Path
sys.dont_write_bytecode = True
G = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(G), str(G / '資訊句')]
import 解析 as J
算子 = {'加', '減', '乘', '除', '上取整', '下取整', '四捨五入', '最大', '最小', '負', '子集比例'}
空 = {'—', '-', '', None, '名值'}

def _數(x):
    return isinstance(x, str) and re.fullmatch('-?\\d+(\\.\\d+)?(/\\d+)?%?', x) is not None
_預設行 = re.compile('^\\s*default\\(\\s*(-?\\d+(?:\\.\\d+)?(?:/\\d+)?)\\s*,\\s*([a-z]+?)s?\\s+in\\s+an?\\s+[a-z]+\\s*\\)', re.I)

def 字面單位(行們):
    out = {}
    for l in 行們 or []:
        m = _預設行.match(str(l))
        if m:
            out[m.group(1)] = m.group(2).lower()
    return out
每字 = {'each', 'every', 'per', 'a', 'an', 'one'}
混加看問句 = '--不要A2混加' not in sys.argv
混加整詞 = '--不要A2混加整詞' not in sys.argv
每主字頭 = '--不要A2每主字頭' not in sys.argv
帳末 = '--不要A2帳末' not in sys.argv

def _帳末(內):
    if not 帳末:
        return None
    from 分層 import 正版卡翻譯 as T, 帳 as B
    t = T._切(內)
    if not isinstance(t, T.呼):
        return None
    減們 = []
    while isinstance(t, T.呼) and t.名 == 'sub' and (len(t) >= 2):
        減們 = list(t[1:]) + 減們
        t = t[0]

    def 攤(x):
        return [z for y in x for z in (攤(list(y)) if isinstance(y, T.呼) and y.名 == 'add' else [y])]
    減們 = 攤(減們)
    if not 減們 or not isinstance(t, T.呼) or t.名 != 'have' or (len(t) != 4) or any((isinstance(a, T.呼) for a in t)):
        return None
    主, 物, 值, 時 = (T._印(a) for a in t)
    任時 = 帳末任時 and 時 not in 空 and (時 != '—')
    if 值 not in ('?', '？') or (時.lower() not in B.開始字 and (not 任時)) or 主 in 空:
        return None
    for e in 減們:
        if _名值流出(e, 主, 物, T, B):
            continue
        if 帳末任時 and isinstance(e, T.呼) and (e.名 in _被拿) and (len(e) >= 4) and (not any((isinstance(a, T.呼) for a in e))):
            a = [T._印(z) for z in e]
            if a[1] == 主 and a[2] == 物 and (a[3] in ('?', '？')):
                continue
            return None
        if not isinstance(e, T.呼) or B.流向.get(e.名) != -1 or any((isinstance(a, T.呼) for a in e)):
            return None
        a = [T._印(z) for z in e]
        問 = [i for i, z in enumerate(a) if z in ('?', '？')]
        if len(問) != 1 or 問[0] < 2 or a[0] != 主 or (a[問[0] - 1] != 物):
            return None
    return f'have({主}, {物}, ?, end)'
帳末名值 = '--不要K二帳末名值' not in sys.argv
帳末任時 = '--K二帳末任時' in sys.argv or '--不要K四帳末任時' not in sys.argv
_被拿 = {'take', 'takes', 'took', 'steal', 'steals', 'stole'}

def _名值流出(e, 主, 物, T, B):
    if not 帳末名值 or not isinstance(e, T.呼) or e.名 != 'have' or (len(e) != 4) or any((isinstance(a, T.呼) for a in e)):
        return False
    a = [T._印(z) for z in e]
    if a[0] != '名值' or a[2] not in ('?', '？') or '·' not in a[1]:
        return False
    from 分層 import 守恆帳本 as H, 詞形 as W
    動, *參 = a[1].split('·')
    if 帳末任時 and 動 in _被拿 and (len(參) >= 3) and (參[1] == 主):
        return any((W.單數(p) == W.單數(物) for p in 參[2:]))
    if not 參 or 參[0] != 主 or (not (B.流向.get(動) == -1 or 動 in H.移轉字)):
        return False
    return any((W.單數(p) == W.單數(物) for p in 參[1:]))
帳末加 = '--不要A2帳末加' not in sys.argv

def _帳末加(內, 品名):
    if not 帳末加:
        return None
    from 分層 import 正版卡翻譯 as T, 帳 as B
    from 分層 import 守恆帳本 as H
    t = T._切(內)
    if not isinstance(t, T.呼) or t.名 != 'add':
        return None

    def 攤(x):
        return [z for y in x for z in (攤(list(y)) if isinstance(y, T.呼) and y.名 == 'add' else [y])]
    項們 = 攤(list(t))

    def 名值鍵(e):
        if not (帳末名值 and isinstance(e, T.呼) and (e.名 == 'have') and (len(e) == 4) and (T._印(e[0]) == '名值') and (T._印(e[2]) in ('?', '？')) and ('·' in T._印(e[1]))):
            return None
        動, *參 = T._印(e[1]).split('·')
        return (動, 參) if (動 in H.移轉字 or B.流向.get(動) == 1) and 參 else None
    是事件 = lambda e: isinstance(e, T.呼) and (e.名 in H.移轉字 or B.流向.get(e.名) == 1 or 名值鍵(e) is not None)
    期初 = [e for e in 項們 if not 是事件(e)]
    事件們 = [e for e in 項們 if 是事件(e)]
    if len(期初) != 1 or not 事件們:
        return None
    try:
        p = J.parse([f'ask({T._印(期初[0])}).'])[0]
    except Exception:
        return None
    if p.get('概念') != '問題' or not isinstance(p['參數'][0], dict):
        return None
    q = 求什麼(p['參數'][0], 品名)
    mm = re.fullmatch('have\\((.*?), (.*?), \\?, (.*?)\\)', q or '')
    if not mm or mm.group(1) in 空 or (mm.group(3).lower() not in B.開始字 and mm.group(3) != '起'):
        return None
    主, 物 = (mm.group(1), mm.group(2))
    from 分層 import 詞形 as W
    for e in 事件們:
        if any((isinstance(a, T.呼) for a in e)):
            return None
        if (鍵 := 名值鍵(e)):
            動, 參 = 鍵
            if 動 in H.移轉字:
                ok = len(參) >= 3 and 參[1] == 主 and any((W.單數(p) == W.單數(物) for p in 參[2:]))
            else:
                ok = 參[0] == 主 and any((W.單數(p) == W.單數(物) for p in 參[1:]))
            if not ok:
                return None
            continue
        a = [T._印(z) for z in e]
        問 = [i for i, z in enumerate(a) if z in ('?', '？')]
        if e.名 in H.移轉字:
            if len(a) < 4 or 問 != [3] or a[1] != 主 or (W.單數(a[2]) != W.單數(物)):
                return None
        elif len(問) != 1 or 問[0] < 2 or a[0] != 主 or (W.單數(a[問[0] - 1]) != W.單數(物)):
            return None
    return f'have({主}, {物}, ?, end)'
帳末混 = '--不要A3帳末混' not in sys.argv

def _帳開始字():
    from 分層 import 帳 as B
    return B.開始字

def _帳末混(內, 物):
    if not 帳末混:
        return None
    from 分層 import 正版卡翻譯 as T, 帳 as B
    from 分層 import 守恆帳本 as H, 詞形 as W
    t = T._切(內)

    def 攤(x, 號=1):
        if isinstance(x, T.呼) and x.名 == 'add':
            return [z for y in x for z in 攤(y, 號)]
        if isinstance(x, T.呼) and x.名 == 'sub' and (len(x) >= 2):
            return 攤(x[0], 號) + [z for y in list(x)[1:] for z in 攤(y, -號)]
        return [(x, 號)]
    項們 = 攤(t)
    if len(項們) < 2 or any((not isinstance(e, T.呼) or any((isinstance(a, T.呼) for a in e)) for e, _ in 項們)):
        return None
    主們, 物們, 期初, 事件們 = (set(), set(), 0, [])
    for e, 號 in 項們:
        a = [T._印(z) for z in e]
        問 = [i for i, z in enumerate(a) if z in ('?', '？')]
        if 帳末名值 and e.名 == 'have' and (len(a) == 4) and (a[0] == '名值') and (問 == [2]) and ('·' in a[1]):
            動, *參 = a[1].split('·')
            if 動 in H.移轉字 and len(參) >= 3:
                事件們.append(({參[0]: -1, 參[1]: 1}, 號, 參[2]))
            elif 動 == 'change' and len(參) >= 2:
                事件們.append(({參[0]: 1}, 號, 參[1]))
            elif B.流向.get(動) in (1, -1) and len(參) >= 2:
                事件們.append(({參[0]: B.流向[動]}, 號, 參[1]))
            else:
                return None
        elif e.名 == 'have' and len(a) == 4 and (問 == [2]) and (號 == 1) and (a[3] == '起' or a[3].lower() in B.開始字):
            主們.add(a[0])
            物們.add(a[1])
            期初 += 1
        elif e.名 in H.移轉字 and len(a) >= 4 and (問 == [3]):
            事件們.append(({a[0]: -1, a[1]: 1}, 號, a[2]))
        elif e.名 == 'change' and len(問) == 1 and (問[0] == 2) and (len(a) >= 3):
            事件們.append(({a[0]: 1}, 號, a[1]))
        elif B.流向.get(e.名) in (1, -1) and len(問) == 1 and (問[0] == 2) and (len(a) >= 3):
            事件們.append(({a[0]: B.流向[e.名]}, 號, a[1]))
        else:
            return None
    if not 期初 or not 事件們 or len(主們) != 1:
        return None
    主 = next(iter(主們))
    if 主 in 空 or any((誰.get(主) != 號 for 誰, 號, _ in 事件們)):
        return None
    物們 |= {x for _, _, x in 事件們}
    from 常識 import 集合 as _集
    for x in 物們:
        if W.單數(x) == W.單數(物):
            continue
        r = _集.屬於(x, 物)
        if r.get('值') != 1 or r.get('方式') != '類':
            return None
    return 主

def _字頭每(o, per, 品名):
    from 分層 import 詞形 as W
    ws = o.lower().split()
    return len(ws) > 1 and W.單數(ws[-1]) == W.單數(per.lower()) and (o in 品名)
動詞每開 = '--不要A2動詞每' not in sys.argv
列舉字頭開 = '--不要A2列舉字頭' not in sys.argv

def _動詞每(o, per, 句):
    if not (動詞每開 and isinstance(o, str) and isinstance(per, str) and 句) or o in 空 or per in 空 or (per.lower() in 每字):
        return False
    O, P, s = (re.escape(o.lower()), re.escape(per.lower()), str(句).lower())
    return bool(re.search(f'\\b{P} (?:each|every) {O}s?\\b', s) or re.search(f'\\b(?:each|every) {O}s? to {P}\\b', s))

def 動詞每們(parsed):
    return {(str(p['參數'][0]), str(p['參數'][3])) for p in parsed if p.get('概念') == '速率' and len(p.get('參數', [])) > 3 and _動詞每(p['參數'][0], p['參數'][3], p.get('原文'))}

def 列舉頭(名們):
    if not 列舉字頭開 or not isinstance(名們, list) or len(名們) < 2:
        return None
    from 分層 import 詞形 as W
    集 = None
    for n in 名們:
        ws = {W.單數(w) for w in str(n).lower().split() if w not in ('of', 'the', 'a', 'an', 'and')}
        集 = ws if 集 is None else 集 & ws
    return next(iter(集)) if 集 and len(集) == 1 else None
混 = '＊混合單位'
加減分母開 = '--不要A2加減分母' not in sys.argv
_分母齊 = False

def 量綱(x, 品名, 字面=None, 不混=False, 動每=None):
    if 字面 and isinstance(x, str) and (x in 字面):
        return (collections.Counter({字面[x]: 1}), [])
    if not isinstance(x, dict):
        return (collections.Counter(), [])
    c, a = (x.get('概念'), x.get('參數', []))
    if c == '個數' and a and (h := 列舉頭(a[0])):
        return (collections.Counter({h: 1}), [])
    if c in ('擁有', '速率', '單價', '成本'):
        d = collections.Counter()
        標 = []
        if c == '單價':
            item = a[0] if a else None
            d['usd'] += 1
            if item not in 空:
                d[str(item)] -= 1
            return (d, 標)
        o, i = [q if isinstance(q, str) else None for q in (a + [None, None])[:2]]
        if i not in 空:
            d[str(i).split('｜')[0]] += 1
        每主 = c == '速率' and len(a) > 3 and isinstance(a[3], str) and (o not in 空) and (str(a[3]) == str(o) or str(a[3]).lower() in 每字 or (每主字頭 and _字頭每(str(o), str(a[3]), 品名)) or _動詞每(o, a[3], x.get('原文')) or (動詞每開 and 動每 and ((str(o), str(a[3])) in 動每)))
        if o not in 空:
            if str(o) in 品名 or 每主:
                d[str(o)] -= 1
            else:
                標.append(str(o))
        if c == '速率' and len(a) > 3 and isinstance(a[3], str) and (a[3] not in 空) and (not 每主):
            d[str(a[3])] -= 1
        return (d, 標)
    if c in ('乘', '除'):
        d = collections.Counter()
        標 = []
        for k, q in enumerate(a):
            qd, qb = 量綱(q, 品名, 字面, 不混, 動每)
            for u, e in qd.items():
                d[u] += -e if c == '除' and k > 0 else e
            標 += qb
        return (collections.Counter({u: e for u, e in d.items() if e}), 標)
    if c in ('加', '減', '最大', '最小', '上取整', '下取整', '四捨五入', '負'):
        d = None
        標 = None
        正們 = set()
        全們 = set()
        for q in a:
            qd, qb = 量綱(q, 品名, 字面, 不混, 動每)
            if isinstance(q, dict):
                標 = set(qb) if 標 is None else 標 & set(qb)
                正們.add(tuple(sorted((u for u, e in qd.items() if e > 0))))
                if any(qd.values()):
                    全們.add(tuple(sorted(((u, e) for u, e in qd.items() if e))))
            if d is None and (qd or isinstance(q, dict)):
                d = qd
        if _分母齊 and c in ('加', '減') and (len(全們) > 1) and (len({p for p in 正們 if p}) == 1) and (分子 := next((p for p in 正們 if p))):
            d = collections.Counter({u: 1 for u in 分子})
        if 混加看問句 and (not 不混) and (c == '加') and (len({p for p in 正們 if p}) > 1):
            d = collections.Counter(d or {})
            d[混] += 1
        return (d or collections.Counter(), sorted(標 or []))
    return (collections.Counter(), [])

def _時(q):
    b = q.get('參數', [])
    t = b[3] if len(b) > 3 and isinstance(b[3], str) else '-'
    return '-' if t in 空 or t == '—' or t.lower() in 每字 else t
加跨時變化 = '--不要K二加跨時變化' not in sys.argv

def _加跨時(x):
    if not isinstance(x, dict):
        return False
    if x.get('概念') == '加':
        時們 = set()

        def 收(q):
            if isinstance(q, dict):
                if q.get('概念') == '擁有' or (加跨時變化 and q.get('概念') == '變化'):
                    時們.add(_時(q))
                for r in q.get('參數', []):
                    收(r)
        收(x)
        if len(時們) > 1:
            return True
    return any((_加跨時(q) for q in x.get('參數', [])))

def 最外時(x, _頂=True):
    if _頂 and _加跨時(x):
        return None
    if isinstance(x, dict):
        a = x.get('參數', [])
        if x.get('概念') == '擁有' and _時(x) != '-':
            return _時(x)
        for q in a:
            if (t := 最外時(q, False)):
                return t
    return None
錢字 = re.compile('\\$|money|cost|pay|spend|spent|earn|price|dollar|profit|save', re.I)

def _在句(u, 句):
    w = str(u).split()[-1].lower().rstrip('s')
    return bool(w) and re.search(f'\\b{re.escape(w)}(e?s)?\\b', 句.lower()) is not None
_問虛字 = {'does', 'do', 'did', 'is', 'are', 'was', 'were', 'will', 'would', 'can', 'could', 'has', 'have', 'had', 'should', 'must', 'might', 'shall', 'remain', 'remains', 'left', 'in', 'on', 'at', 'from', 'for', 'to', 'there', 'it', 'he', 'she', 'they', 'we', 'you', 'i', 'his', 'her', 'their', 'more', 'less', 'fewer', 'total', 'altogether', 'each', 'per', 'than', 'of', 'with', 'by', 'that', 'which', 'who', 'if', 'when', 'after', 'before', 'during', 'into', 'as', 'so', 'and', 'or', 'but', 'like', 'because', 'while', 'over', 'under', 'up', 'out', 'off', 'through', 'about', 'between', 'among', 'within', 'without', 'worth', 'the', 'a', 'an', 'this', 'these', 'those', 'him', 'them', 'its', 'my', 'our', 'your'}
時字 = re.compile('\\bhow (much time|long)\\b', re.I)

def 問名詞(句):
    m = re.search("\\bhow many ([a-z][a-z' -]*)", (句 or '').lower())
    if not m:
        return None
    頭 = []
    for w in re.split('[\\s,?.]+', m.group(1)):
        w = w.strip("'")
        if not w:
            break
        if w in _問虛字:
            if 頭:
                break
            continue
        頭.append(w)
    if not 頭:
        return None
    if len(頭) >= 2 and 頭[-2] in ('square', 'cubic'):
        return 頭[-1].rstrip('s') or 頭[-1]
    return _單(頭[-1])
問名詞還原 = '--不要K四問名詞還原' not in sys.argv

def _單(w):
    if 問名詞還原:
        from 分層 import 詞形 as W
        return W.單數(w) or w
    return w.rstrip('s') or w
問每分母 = '--不要A3問句每分母' not in sys.argv

def _問每(u, 句):
    w = str(u).lower().strip()
    s = re.sub('\\b(if|knowing that|given that) [^,?]*,', ' ', (句 or '').lower())
    m = list(re.finditer('\\b(how|what)\\b', s))
    s = s[m[-1].start():] if m else s
    s = re.split('\\b(?:if|knowing|given)\\b', s)[0]
    return bool(w) and re.search(f'\\b(each|per|every) {re.escape(w)}(e?s)?\\b', s) is not None

def 求什麼(式, 品名, 句='', 字面=None, _不混=False, 動每=None):
    d, 標 = 量綱(式, 品名, 字面, _不混, 動每)
    if 字面 and any((d.get(u, 0) > 0 for u in set(字面.values()))):
        d, 標 = 量綱(式, 品名, None, _不混, 動每)
    正 = [u for u, e in d.items() if e > 0]
    負 = [u for u, e in d.items() if e < 0]
    if len(正) != 1:
        挑 = [u for u in 正 if _在句(u, 句)]
        if d.get(混, 0) > 0 and 混加整詞:
            挑 = [u for u in 挑 if re.search(f'\\b{re.escape(str(u).lower())}(e?s)?\\b', (句 or '').lower())]
        n = 問名詞(句)
        if not n and d.get(混, 0) > 0 and 混加整詞:
            m = re.search("\\bnumber of ([a-z][a-z'-]*)", (句 or '').lower())
            n = _單(m.group(1)) if m and m.group(1) not in _問虛字 else None
        if len(挑) == 1:
            正 = 挑
        elif n and n not in ('dollar', 'cent', 'buck', 'one'):
            正 = [n]
        elif 錢字.search(句 or '') and (not 時字.search(句 or '')):
            正 = ['usd']
        elif 營收拆開 and (not d) and _營收問.search(句 or '') and (not 時字.search(句 or '')):
            正 = ['usd']
        elif d.get(混, 0) != 0:
            return 求什麼(式, 品名, 句, 字面, _不混=True, 動每=動每)
        else:
            return None
        if not (d.get(混, 0) > 0 and sum((1 for e in d.values() if e > 0)) == 2):
            點 = [u for u in 負 if 問每分母 and _問每(u, 句)]
            負 = 點 if len(點) == 1 else []
    主 = collections.Counter(標).most_common(1)[0][0] if 標 else '-'
    時 = 負[0] if len(負) == 1 else 最外時(式) or '-'
    if 時 in ('—',):
        時 = '-'
    pred = 'rate' if len(負) == 1 else 'have'
    return f'{pred}({主}, {正[0]}, ?, {時})'
減塌開 = '--不要A2減塌' not in sys.argv
營收拆開 = '--不要A3拆營收' not in sys.argv
_營收問 = re.compile('\\bhow much\\b.*\\b(make|made|earn|earned)\\b.*\\b(together|in total|combined|altogether|in all)\\b', re.I)

def _營收所求(式字, 尾):
    if not 營收拆開:
        return None
    句 = re.search('\\"([^\\"]*)\\"', 尾 or '')
    if not 句 or not _營收問.search(句.group(1)) or 時字.search(句.group(1)):
        return None
    剩 = re.sub('\\b(?:price|sell)\\([^()]*\\?[^()]*\\)', 'R', 式字)
    if 'R' not in 剩 or 'price(' not in 式字 or 'sell(' not in 式字 or re.sub('\\b(?:add|mul)\\b|R|[(),\\s]', '', 剩):
        return None
    return 'have(-, usd, ?, -)'

def _格(x):
    a = x.get('參數', [])
    主 = str(a[0]) if a and isinstance(a[0], str) else None
    return (x.get('概念'), '-' if 主 in 空 or 主 == '—' else 主, str(a[1]) if len(a) > 1 else None)

def _方程格們(parsed):
    s = set()

    def 走(x, 在):
        if isinstance(x, dict):
            if 在 and x.get('概念') in ('擁有', '速率'):
                s.add(_格(x))
            for q in x.get('參數', []):
                走(q, 在 or x.get('概念') == '方程')
    for p in parsed:
        if p.get('概念') == '方程':
            走(p, True)
    return s

def _減塌(式, q, 品名, 句, 字面, 動每, 方程格):
    if not 減塌開 or not isinstance(式, dict) or 式.get('概念') != '減':
        return False
    a = 式.get('參數', [])
    if len(a) < 2 or not isinstance(a[0], dict) or a[0].get('概念') not in ('擁有', '速率'):
        return False
    return 求什麼(a[0], 品名, 句, 字面, 動每=動每) == q and _格(a[0]) in 方程格

def _塌已知(q, ps):
    m = re.match('(have|rate)\\((.*?), (.*?), \\?, (.*?)\\)$', q or '')
    if not m:
        return False
    概, 主, 物, 時 = ({'have': '擁有', 'rate': '速率'}[m.group(1)], m.group(2), m.group(3), m.group(4))
    for p in ps:
        a = p.get('參數', [])
        if p.get('概念') != 概 or len(a) < 3 or str(a[1]) != 物:
            continue
        t = str(a[3]) if len(a) > 3 else '-'
        if (概 == '速率' or 時 != '-') and t != 時:
            continue
        if 主 in 空 or str(a[0]) == 主:
            return True
    return False

def 品名們(parsed):
    s = set()

    def 走(x):
        if isinstance(x, dict):
            a = x.get('參數', [])
            if x.get('概念') in ('擁有', '速率') and len(a) > 1 and isinstance(a[1], str):
                s.add(a[1].split('｜')[0])
                if x.get('概念') == '速率' and len(a) > 3 and isinstance(a[3], str):
                    s.add(a[3])
            for q in a:
                走(q)
    for p in parsed:
        走(p)
    return s - 空
剩末開 = '--不要K四剩末' not in sys.argv
差所求開 = '--不要K四差所求' not in sys.argv
_剩字 = re.compile('\\b(left|leftover|remain|remains|remained|remaining)\\b', re.I)
_差問 = re.compile('\\bhow (?:many|much)\\b.*\\b(?:more|fewer|less)\\b.*\\bthan\\b|\\bdifference\\b', re.I)
_起類時 = {'起', 'start', 'before', 'after', 'initially', 'beginning', 'originally'}

def 問段(句):
    s = re.sub('\\b(if|knowing that|given that) [^,?]*,', ' ', (句 or '').lower())
    m = list(re.finditer('\\b(how|what)\\b', s))
    s = s[m[-1].start():] if m else s
    return re.split('\\b(?:if|knowing|given)\\b', s)[0]

def _剩末(q, 式, 句):
    if not 剩末開 or not q:
        return None
    m = re.fullmatch('have\\((.*?), (.*?), \\?, (.*?)\\)', q)
    段 = 問段(句)
    if not m or not _剩字.search(段) or _差問.search(段):
        return None
    時 = m.group(3).strip().lower()
    if 時 in _起類時 or (時 == '-' and isinstance(式, dict) and (式.get('概念') == '減')):
        return f'have({m.group(1)}, {m.group(2)}, ?, end)'
    return None

def _葉們(x, 出):
    if isinstance(x, dict):
        if x.get('概念') in 算子:
            for y in x.get('參數', []):
                _葉們(y, 出)
        else:
            出.append(x)
    return 出

def _差所求(q, 式, 句):
    if not 差所求開 or not q or (not isinstance(式, dict)) or (式.get('概念') != '減') or (len(式.get('參數', [])) != 2):
        return None
    m = re.fullmatch('have\\((.*?), (.*?), \\?, (.*?)\\)', q)
    段 = 問段(句)
    if not m or not _差問.search(段):
        return None
    邊們 = [_葉們(y, []) for y in 式['參數']]
    if not all(邊們) or any((not isinstance(y, dict) for 邊 in 邊們 for y in 邊)):
        return None
    停 = {'the', 'a', 'an', 'of', 'on', 'in', 'at', '-', '—', '名值', '？', '?', '起', '現在'}

    def 字(y):
        a = [str(z).strip().lower() for z in y.get('參數', []) if isinstance(z, str)]
        段們 = a[1].split('·')[1:] if a and a[0] == '名值' and (len(a) > 1) else [a[0]] + a[3:4] if a else []
        s = set()
        for p in 段們:
            if p and (not _數(p)):
                s |= {p} | set(p.split())
        return s - 停
    共 = [set.intersection(*[字(y) for y in 邊]) for 邊 in 邊們]
    在問 = lambda t: re.search(f'(?<![\\w]){re.escape(t)}(?![\\w])', 段) is not None
    for 邊 in 邊們:
        for y in 邊:
            a = y.get('參數', [])
            if y.get('概念') == '擁有' and a and (a[0] != '名值') and (len(a) > 3) and isinstance(a[3], str) and (a[3] not in 空) and (a[3] not in ('—', '起')):
                return None
    標 = []
    for 這, 那 in ((共[0], 共[1]), (共[1], 共[0])):
        候 = {t for t in 這 - 那 if 在問(t)}
        候 = {t for t in 候 if not any((t != u and t in u for u in 候))}
        if len(候) != 1:
            return None
        標.append(next(iter(候)))
    return f'differ({標[0]}, {標[1]}, {m.group(2)}, ?)'

def 拆卡(行們):
    行們 = [l for l in 行們 if not l.lstrip().startswith('參考算法(')]
    from 分層 import 週期 as _週
    行們, _ = _週.改(行們)
    from 分層 import 品項配對 as _品
    行們, _ = _品.改(行們)
    try:
        ps = J.parse(行們)
        品名 = 品名們(ps)
    except Exception:
        return (list(行們), None, '例外')
    已知 = {(p.get('概念'), *[str(q) for q in p.get('參數', [])[:2]]) for p in ps if p.get('概念') in ('擁有', '速率')}
    新 = list(行們)
    參 = None
    狀 = '沒有所求'
    for k, l in enumerate(行們):
        m = re.match('\\s*ask\\((.*)\\)\\s*\\.\\s*(\\".*)?$', l) or re.match('\\s*ask\\((.*)\\)\\s*\\.?\\s*(#.*)?$', l)
        if not m:
            continue
        if (q := (_帳末(m.group(1)) or _帳末加(m.group(1), 品名))):
            尾 = (m.group(2) or '').strip()
            句號 = re.search('#\\s*\\d+\\s*$', 尾)
            新[k] = f'ask({q}). {尾}'.rstrip()
            參 = f"參考算法({m.group(1)}) {(句號.group(0) if 句號 else '')}".rstrip()
            狀 = '拆好'
            continue
        try:
            p = J.parse([l])[0]
        except Exception:
            狀 = '拆不了'
            continue
        if p.get('概念') != '問題' or not isinstance(p['參數'][0], dict):
            if (q := _營收所求(m.group(1), m.group(2) or '')):
                尾 = (m.group(2) or '').strip()
                句號 = re.search('#\\s*\\d+\\s*$', 尾)
                新[k] = f'ask({q}). {尾}'.rstrip()
                參 = f"參考算法({m.group(1)}) {(句號.group(0) if 句號 else '')}".rstrip()
                狀 = '拆好'
                continue
            狀 = '拆不了'
            continue
        式 = p['參數'][0]
        if 式.get('概念') not in 算子:
            狀 = '已是求什麼'
            continue
        q = 求什麼(式, 品名, p.get('原文') or '', 字面單位(行們), 動每=動詞每們(ps))
        if q and 加減分母開 and _塌已知(q, ps):
            global _分母齊
            _分母齊 = True
            try:
                q2 = 求什麼(式, 品名, p.get('原文') or '', 字面單位(行們), 動每=動詞每們(ps))
            finally:
                _分母齊 = False
            q = q2 or q
        if not q:
            狀 = '拆不了'
            continue
        if _減塌(式, q, 品名, p.get('原文') or '', 字面單位(行們), 動詞每們(ps), _方程格們(ps)):
            狀 = '拆不了'
            continue
        for 列 in re.findall('count\\(\\[([^\\]]*)\\]\\)', m.group(1)) if 列舉字頭開 else []:
            h = 列舉頭([w.strip() for w in 列.split(',')])
            if h and (not any((pp.get('概念') == '擁有' and len(pp.get('參數', [])) > 1 and (str(pp['參數'][1]).lower() == h) for pp in ps))):
                新.append(f'have(-, {h}, count([{列}])).')
        混 = re.fullmatch('have\\((.*?), (.*?), \\?, (.*?)\\)', q)
        q0 = q
        if (差 := _差所求(q0, 式, p.get('原文') or '')):
            q = 差
        elif 混 and (混.group(3) == '起' or 混.group(3).lower() in _帳開始字() or (帳末名值 and 混.group(3) == '-')) and (主 := _帳末混(m.group(1), 混.group(2))):
            q = f'have({主}, {混.group(2)}, ?, end)'
        elif (剩 := _剩末(q0, 式, p.get('原文') or '')):
            q = 剩
        elif (mm := re.match('(have|rate)\\((.*?), (.*?), \\?', q)) and ({'have': '擁有', 'rate': '速率'}[mm.group(1)], mm.group(2), mm.group(3)) in 已知:
            q = q.replace(f'({mm.group(2)}, ', '(所求, ', 1)
        尾 = (m.group(2) or '').strip()
        句號 = re.search('#\\s*\\d+\\s*$', 尾)
        新[k] = f'ask({q}). {尾}'.rstrip()
        參 = f"參考算法({m.group(1)}) {(句號.group(0) if 句號 else '')}".rstrip()
        狀 = '拆好'
    return (新, 參, 狀)
if __name__ == '__main__':
    import json, glob
    from 分層 import 正版卡翻譯 as T
    卡夾 = G / '正版卡'
    R = {}
    for f in [卡夾 / '正版卡_共用.jsonl'] + sorted(map(Path, glob.glob(str(卡夾 / '批次*_寫手A.jsonl')))):
        for l in f.read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                R.setdefault(x['題號'], x)
    c = collections.Counter()
    例 = []
    for k, x in R.items():
        try:
            新, 參, 狀 = 拆卡(T.翻(list(x['卡'])))
        except Exception as e:
            狀 = '例外'
        c[狀] += 1
        if 狀 == '拆好' and len(例) < 6:
            例.append((k, [l for l in 新 if l.startswith('ask(')][0][:90], 參[:110]))
    print(dict(c))
    for e in 例:
        print(*e, sep='\n   ')
