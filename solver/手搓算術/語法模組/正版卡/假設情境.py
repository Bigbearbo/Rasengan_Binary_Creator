# -*- coding: utf-8 -*-
import sys, json, re, collections
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
G = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(G), str(G / '資訊句'), str(Path(__file__).resolve().parent)]
import 所求覆寫 as Q
卡夾 = G / '正版卡'
出檔 = 卡夾 / '假設情境_v1.jsonl'
假設字 = re.compile('\\b(would|instead|were to|had been)\\b', re.I)

def 切參(s):
    m = re.match('\\s*([A-Za-z_][\\w ]*)\\(', s)
    if not m:
        return None
    i, 深, 參, 起 = (m.end(), 1, [], m.end())
    while i < len(s) and 深:
        ch = s[i]
        if ch == '(':
            深 += 1
        elif ch == ')':
            深 -= 1
            if 深 == 0:
                參.append(s[起:i].strip())
                break
        elif ch == ',' and 深 == 1:
            參.append(s[起:i].strip())
            起 = i + 1
        i += 1
    if 深:
        return None
    return (m.group(1).strip(), 參, s[i + 1:])

def 鍵(謂, 參):
    if len(參) < 3:
        return None
    單 = 參[3].lower() if len(參) > 3 and 謂 in ('rate', 'have', 'need') else ''
    return (謂, 參[0].lower(), 參[1].lower(), 單)

def 數(t):
    t = t.strip().lstrip('$').replace(',', '')
    try:
        return F(t[:-1]) / 100 if t.endswith('%') else F(t)
    except Exception:
        return None

def 求值(式, 實):
    v = 數(式)
    if v is not None:
        return v
    z = 切參(式)
    if not z:
        return None
    謂, 參, _ = z
    if 謂 in ('add', 'sub', 'mul', 'div') and 參:
        vs = [求值(p, 實) for p in 參]
        if any((x is None for x in vs)):
            return None
        r = vs[0]
        for x in vs[1:]:
            if 謂 == 'add':
                r += x
            elif 謂 == 'sub':
                r -= x
            elif 謂 == 'mul':
                r *= x
            elif x == 0:
                return None
            else:
                r /= x
        return r
    if len(參) >= 3 and 參[2] == '?':
        k = 鍵(謂, 參)
        時 = 參[4].lower() if len(參) > 4 else 參[3].lower() if 謂 not in ('rate', 'have', 'need') and len(參) > 3 else ''
        候 = [v for (kk, tag), v in 實.items() if kk == k]
        if len(候) == 1:
            return 候[0]
        對時 = [v for (kk, tag), v in 實.items() if kk == k and tag == 時]
        return 對時[0] if len(對時) == 1 else None
    return None

def 代字(式, 實):
    if 數(式) is not None:
        return 式.strip()
    z = 切參(式)
    if not z:
        return 式
    謂, 參, _ = z
    if 謂 in ('add', 'sub', 'mul', 'div'):
        return f"{謂}({', '.join((代字(p, 實) for p in 參))})"
    v = 求值(式, 實)
    if v is None:
        return 式
    return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'

def 造(卡):
    問 = [(k, l) for k, l in enumerate(卡) if l.lstrip().startswith('ask(')]
    if len(問) != 1:
        return (None, '留：ask 不是剛好一行')
    k0, l0 = 問[0]
    m = re.search('\\"([^\\"]*)\\"', l0)
    句 = m.group(1) if m else ''
    號 = re.search('#\\s*(\\d+)\\s*$', l0.strip())
    if not 句 or not 號 or (not 假設字.search(句)):
        return (None, '留：問句沒有假設字')
    N = 號.group(1)
    行們 = []
    for k, l in enumerate(卡):
        s = l.lstrip()
        if s.startswith(('ask(', '參考算法(')):
            continue
        z = 切參(s)
        n = re.search('#\\s*(\\d+)\\s*$', l.strip())
        行們.append((k, z[0] if z else None, z[1] if z else None, z[2] if z else '', n.group(1) if n else None, l))
    看過 = {}
    假設 = []
    for k, 謂, 參, 尾, n, l in 行們:
        if not 謂:
            continue
        kk = 鍵(謂, 參)
        if kk is None:
            continue
        if n == N and kk in 看過:
            假設.append((k, 謂, 參, 尾, l, 看過[kk]))
        else:
            看過.setdefault(kk, (k, 參))
    if len(假設) != 1:
        return (None, f'留：假設行 {len(假設)} 行（只做剛好一行）')
    實 = {}
    hk = 假設[0][0]
    for k, 謂, 參, 尾, n, l in 行們:
        if not 謂 or k == hk or 鍵(謂, 參) is None:
            continue
        v = 數(參[2]) if len(參) > 2 else None
        if v is not None:
            時 = (參[4] if len(參) > 4 else 參[3] if 謂 not in ('rate', 'have', 'need') and len(參) > 3 else '').lower()
            實[鍵(謂, 參), 時] = v
    k, 謂, 參, 尾, l, (k實, 參實) = 假設[0]
    v假 = 求值(參[2], 實)
    v實 = 數(參實[2])
    if v假 is None or v實 is None:
        return (None, '留：假設行或實際行的值算不出')
    if v假 == v實:
        return (None, '留：假設行和實際行同值（不是假設，是另一筆同類事件）')

    def 字(v):
        return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'
    新參 = list(參實[:4])
    新參[2] = 代字(參[2], 實)
    原實 = 卡[k實]
    尾實 = 切參(原實.lstrip())[2]
    取代 = {k實: f"{謂}({', '.join(新參)}){尾實}"}
    刪 = {k}
    依 = f'假設行 #{N} {謂} 換掉實際行（{字(v實)} → {字(v假)}）'
    暫卡 = [取代.get(i, x) for i, x in enumerate(卡) if i not in 刪]
    新, 所依 = Q.讀所求(句, 暫卡)
    if not 新:
        return (None, 所依)
    U = 切參(新)[1][1].lower()
    謂新, 參新, _ = 切參(新)
    if 參新[0] == '-' and (not re.search('\\b(total|altogether|combined|together|in all|both)\\b', 句, re.I)):
        單位們 = {(p[1].lower(), p[3].lower() if len(p) > 3 else '') for _, w, p, *_r in 行們 if w and p and (len(p) > 1)}
        單字 = {u for pair in 單位們 for u in pair}
        人 = sorted({p[0].lower() for _, w, p, *_r in 行們 if w and p and (p[0] not in ('-', '')) and (p[0].lower() not in 單字)})
        if len(人) == 1:
            參新[0] = 人[0]
            新 = f"{謂新}({', '.join(參新)})"
    if 謂 == 'rate' and len(參實) > 3 and (U == 參實[3].lower()) and (U != 參實[1].lower()):
        分子, 分母 = (參實[1], 參實[3])
        候 = [(i, p) for i, 謂2, p, 尾2, n2, l2 in 行們 if 謂2 == 'have' and p and (len(p) > 2) and (p[1].lower() == 分母.lower()) and (數(p[2]) is not None) and (i != k)]
        if len(候) != 1:
            return (None, '留：守恆要剛好一行分母存量')
        i, p = 候[0]
        p2 = list(p)
        p2[1] = 分子
        p2[2] = f'mul({p[2]}, {參實[2]})'
        if len(p2) > 3:
            p2[3] = '-'
        取代[i] = f"have({', '.join(p2)}){切參(卡[i].lstrip())[2]}"
        依 += f'；守恆：{分母} 存量 × 實際 {字(v實)} → {分子} 總量 {p2[2]}'
        if 新參[0].lower() == 分母.lower() and 參新[0] not in ('-', '所求'):
            新參[0] = 參新[0]
            取代[k實] = f"{謂}({', '.join(新參)}){尾實}"
    out = []
    for i, x in enumerate(卡):
        if i in 刪 or x.lstrip().startswith('參考算法('):
            continue
        if i == k0:
            out.append(f'ask({新}). "{句}" #{N}')
            continue
        out.append(取代.get(i, x))
    return (out, 依 + '；所求 ' + 所依)
差字 = re.compile('\\b(more|longer|less|fewer|shorter|save|saves|saved|cheaper|extra)\\b', re.I)
兩邊字 = re.compile('([a-z][a-z ]*?)\\s+instead of\\s+([a-z][a-z ]*?)(?=[?.,!]|$)', re.I)
_動詞 = {'using', 'use', 'uses', 'make', 'making', 'made', 'buy', 'buying', 'choose', 'choosing', 'get', 'getting', 'by', 'to'}

def _世界詞(句):
    m = 兩邊字.search(句)
    if not m:
        return None
    X = {Q._單(w) for w in m.group(1).lower().split()[-3:] if len(w) > 2 and w not in _動詞}
    Y = {Q._單(w) for w in m.group(2).lower().split() if len(w) > 2 and w not in _動詞}
    x, y = (X - Y, Y - X)
    return (x, y) if x and y else None

def _詞們(s):
    return {Q._單(w) for w in re.findall('[a-z]+', s.lower())}

def 兩世界(卡):
    問 = [(k, l) for k, l in enumerate(卡) if l.lstrip().startswith('ask(')]
    if len(問) != 1:
        return (None, '留：ask 不是剛好一行')
    k0, l0 = 問[0]
    m = re.search('\\"([^\\"]*)\\"', l0)
    句 = m.group(1) if m else ''
    號 = re.search('#\\s*(\\d+)\\s*$', l0.strip())
    if not 句 or not 號:
        return (None, '留：ask 沒有英文原句')
    s問 = 句.lower()
    mm = list(re.finditer('\\b(how|what)\\b', s問))
    s問 = s問[mm[-1].start():] if mm else s問
    if not 差字.search(s問) or not (假設字.search(句) or 'instead of' in 句.lower()):
        return (None, '留：不是跨世界比差的問句')
    行們 = []
    for k, l in enumerate(卡):
        s = l.lstrip()
        if k == k0 or s.startswith('參考算法('):
            continue
        z = 切參(s)
        行們.append((k, z[0] if z else None, z[1] if z else None, z[2] if z else '', l))
    標們 = collections.defaultdict(set)
    for k, 謂, 參, 尾, l in 行們:
        if 謂 in ('rate', 'have', 'price', 'need') and 參 and (len(參) > 4) and 鍵(謂, 參):
            標們[鍵(謂, 參)].add(參[4].strip().lower())
    多 = [ts for ts in 標們.values() if len(ts) == 2]
    世界 = {}
    if 多 and all((ts == 多[0] for ts in 多)):
        for t in sorted(多[0]):
            w = []
            for k, 謂, 參, 尾, l in 行們:
                if 謂 and 參 and (len(參) > 4) and (len(標們.get(鍵(謂, 參), ())) == 2):
                    if 參[4].strip().lower() != t:
                        continue
                    w.append(f"{謂}({', '.join(參[:4])}){尾}")
                else:
                    w.append(l)
            世界[t] = w
        依 = '世界標記 ' + '／'.join(sorted(多[0]))
    else:
        詞 = _世界詞(句)
        if not 詞:
            return (None, '留：分不出兩個世界（沒有成對的世界標記，也沒有 X instead of Y）')
        x, y = 詞
        for 名, 我, 他 in (('、'.join(sorted(x)), x, y), ('、'.join(sorted(y)), y, x)):
            w = []
            for k, 謂, 參, 尾, l in 行們:
                全 = _詞們(l.split('"')[0])
                主詞 = _詞們(參[0]) if 謂 and 參 else set()
                if 全 & 我 and 全 & 他 and (not (主詞 & 我 and (not 主詞 & 他))):
                    continue
                if 主詞 & 他 and (not 主詞 & 我):
                    continue
                w.append(l)
            世界[名] = w
        依 = f"X instead of Y（{'、'.join(sorted(x))}｜{'、'.join(sorted(y))}）"
    if len(世界) != 2:
        return (None, '留：世界不是剛好兩個')
    out = {}
    句單 = re.sub('\\b(how many [a-z]+|how much)\\s+(more|longer|less|fewer|shorter|extra)\\b', '\\1', 句, flags=re.I)
    for 名, w in 世界.items():
        新, 所依 = Q.讀所求(句單, w)
        if not 新:
            return (None, f'留：世界 {名} 讀不出所求（{所依}）')
        謂新, 參新, _ = 切參(新)
        if 參新[0] == '-' and re.search('\\b(he|she|him|her)\\b', s問):
            單字 = {p[i].lower() for _, ww, p, *_r in 行們 if ww and p for i in (1, 3) if len(p) > i}
            人 = sorted({p[0].lower() for _, ww, p, *_r in 行們 if ww and p and (p[0] not in ('-', '')) and (p[0].lower() not in 單字) and (not _詞們(p[0]) & {Q._單(u) for u in 單字})})
            if len(人) == 1:
                參新[0] = 人[0]
                新 = f"{謂新}({', '.join(參新)})"
        out[名] = [l.replace(f'"{句}"', f'"{句單}"') for l in w] + [f'ask({新}). "{句單}" #{號.group(1)}']
    a, b = sorted(out)
    return ({'甲': out[a], '乙': out[b], '甲名': a, '乙名': b, '合': '差絕對值', '依據': 依}, None)

def 假設事件(卡):
    問 = [(k, l) for k, l in enumerate(卡) if l.lstrip().startswith('ask(')]
    if len(問) != 1:
        return (None, '留：ask 不是剛好一行')
    k0, l0 = 問[0]
    m = re.search('\\"([^\\"]*)\\"', l0)
    句 = m.group(1) if m else ''
    號 = re.search('#\\s*(\\d+)\\s*$', l0.strip())
    if not 句 or not 號 or (not 假設字.search(句)):
        return (None, '留：問句沒有假設字')
    N = 號.group(1)
    from 分層 import 帳 as 帳體
    事件 = []
    for l in 卡:
        s = l.lstrip()
        if s.startswith(('ask(', '參考算法(')):
            continue
        z = 切參(s)
        n = re.search('#\\s*(\\d+)\\s*$', l.strip())
        if z and n and (n.group(1) == N) and (z[0].lower() in 帳體.流向):
            事件.append(z)
    if len(事件) != 1:
        return (None, f'留：問句那句的事件行 {len(事件)} 行（只做剛好一行）')
    s = 句.lower()
    mm = re.search('\\b(?:what|how much)\\b.*\\b(value|worth)\\b.*\\bin (dollars|cents)\\b', s)
    if not mm:
        return (None, '留：假設事件的問法不是 value／worth … in dollars／cents')
    事 = Q.事實字(卡)
    錢 = sorted({u for p, o, u, v in 事 if u in ('usd', 'dollar', 'cent')})
    U = 'cent' if mm.group(2) == 'cents' else 'dollar' if 'dollar' in 錢 and 'usd' not in 錢 else 'usd'
    主 = 事件[0][1][0].strip()
    新 = f'have({主}, {U}, ?, after)'
    out = []
    for i, x in enumerate(卡):
        if i == k0 or x.lstrip().startswith('參考算法('):
            continue
        z = 切參(x.lstrip())
        if z and z[0] == 'value' and (len(z[1]) == 3) and (z[1][1].lower() in ('dollar', 'usd', 'cent')) and (數(z[1][2]) is not None):
            x = f"price({', '.join(z[1])}){z[2]}"
        out.append(x)
    out.append(f'ask({新}). "{句}" #{N}')
    return (out, f'假設事件 {事件[0][0]}（#{N}）已在卡上；所求 value … in {mm.group(2)} → {新}；單位面值 value → price')

def 合兩世界(va, vb):
    if va is None or vb is None:
        return None
    d = abs(F(str(va)) - F(str(vb)))
    return d if d != 0 else None
兩世界檔 = 卡夾 / '假設情境_兩世界_v1.jsonl'

def 載入兩世界():
    if not 兩世界檔.exists():
        return {}
    out = {}
    for l in 兩世界檔.read_text(encoding='utf-8').splitlines():
        if l.strip():
            r = json.loads(l)
            if not Q.保留(r.get('來源')):
                out[r['題號']] = r
    return out

def 主():
    檔 = [卡夾 / '正版卡_共用.jsonl'] + sorted(卡夾.glob('批次*_寫手A.jsonl'))
    R = {}
    for f in 檔:
        for l in f.read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                R.setdefault(x['題號'], (x, f.stem))
    行們 = []
    兩們 = []
    c = collections.Counter()
    留因 = collections.Counter()
    for k, (x, 來) in R.items():
        if Q.保留(來):
            continue
        try:
            新卡, 依 = 造(list(x['卡']))
        except Exception as e:
            新卡, 依 = (None, f'留：例外 {type(e).__name__}')
        if 新卡 is None:
            try:
                新卡2, 依3 = 假設事件(list(x['卡']))
            except Exception as e:
                新卡2, 依3 = (None, f'留：例外 {type(e).__name__}')
            if 新卡2:
                c['假設事件'] += 1
                行們.append({'題號': k, '來源': 來, '依據': 依3, '新卡': 新卡2})
                continue
            try:
                兩, 依2 = 兩世界(list(x['卡']))
            except Exception as e:
                兩, 依2 = (None, f'留：例外 {type(e).__name__}')
            if 兩:
                c['兩世界'] += 1
                兩們.append({'題號': k, '來源': 來, **兩})
                continue
            if not 依.startswith('留：問句沒有假設字'):
                c['留'] += 1
                留因[依] += 1
            continue
        c['改'] += 1
        行們.append({'題號': k, '來源': 來, '依據': 依, '新卡': 新卡})
    出檔.write_text(''.join((json.dumps(r, ensure_ascii=False) + '\n' for r in 行們)), encoding='utf-8')
    兩世界檔.write_text(''.join((json.dumps(r, ensure_ascii=False) + '\n' for r in 兩們)), encoding='utf-8')
    for r in 兩們:
        print(r['題號'], '｜兩世界｜', r['依據'], '｜', r['甲'][-1][:70], '｜', r['乙'][-1][:70])
    print(dict(c))
    for a, n in 留因.most_common(8):
        print('  ', n, a)
    for r in 行們:
        print(r['題號'], '｜', r['依據'])

def 載入():
    if not 出檔.exists():
        return {}
    out = {}
    for l in 出檔.read_text(encoding='utf-8').splitlines():
        if l.strip():
            r = json.loads(l)
            if not Q.保留(r.get('來源')):
                out[r['題號']] = r['新卡']
    return out
if __name__ == '__main__':
    主()
