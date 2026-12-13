# -*- coding: utf-8 -*-
import collections
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import time
from fractions import Fraction as F
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.dirname(HERE)
鼠夾 = '__internal__/詞層'
雙向 = os.path.join(GM, '讀題統合v2_視窗Claude', '雙向語法')
for p in (GM, 鼠夾, 雙向):
    if p not in sys.path:
        sys.path.insert(0, p)
import 取題
import 能力階梯 as L
import 組譯 as A
import 參考 as R
import 詞表 as W
import 反向說 as S
import 資訊句輸出 as O
EXE = os.path.join(鼠夾, 'word_run.exe')
詞名 = {v: k for k, v in W.詞號.items()}
未知 = '？'
積木 = {'擁有': {'階': 1, '角色': '起', '吃': [], '寫': ['主'], '倉鼠詞': ['擁有']}, '等組擁有': {'階': 3, '角色': '起', '吃': [], '寫': ['主'], '倉鼠詞': ['式常', '式常', '式乘', '方程']}, '增加': {'階': 4, '角色': '事', '吃': ['主'], '寫': ['主'], '倉鼠詞': ['增加']}, '減少': {'階': 4, '角色': '事', '吃': ['主'], '寫': ['主'], '倉鼠詞': ['減少']}, '移轉': {'階': 4, '角色': '事', '吃': ['給', '收'], '寫': ['給', '收'], '倉鼠詞': ['移轉']}, '百分比減少': {'階': 4, '角色': '事', '吃': ['主'], '寫': ['主'], '倉鼠詞': ['式常', '式乘', '減少格']}, '問餘量': {'階': 1, '角色': '問', '吃': ['主'], '寫': [], '倉鼠詞': ['問題']}, '合計問': {'階': 2, '角色': '問', '吃': ['主', '副'], '寫': [], '倉鼠詞': ['式加', '問題']}, '均分問': {'階': 2, '角色': '問', '吃': ['主'], '寫': [], '倉鼠詞': ['式常', '式除', '問題']}}
單位詞 = {'dollar', 'usd', 'money', 'cent', 'kg', 'kilogram', 'gram', 'pound', 'ounce', 'inch', 'foot', 'feet', 'yard', 'mile', 'meter', 'centimeter', 'liter', 'gallon', 'cup', 'second', 'minute', 'hour', 'day', 'week', 'month', 'year', 'percent', 'point', 'time', 'people', 'person', 'student', 'child', 'friend', 'page', 'step', 'lap', 'degree', 'calorie', 'mph', 'ton', 'quart', 'pint', 'acre', 'km', 'kilometer', 'dozen'}
容器白名單 = {'box', 'bag', 'basket', 'pack', 'packet', 'carton', 'crate', 'jar', 'tray', 'case', 'container', 'bundle'}
代名詞 = {'he', 'she', 'they', 'it', 'we', 'i', 'you', 'his', 'her', 'their'}
受者們 = ['friend', 'classmate', 'cousin', 'neighbor', 'teammate']
物類可用 = {'食物', '植物', '工具器具', '玩具遊戲', '書寫印刷品', '衣物', '材料物質'}
不像物 = {'line', 'chapter', 'copy', 'contract', 'page', 'letter', 'word', 'question', 'turtle', 'chicken', 'bone', 'scoop'}
_詞類 = None
複數表 = {}

def 物類(x):
    global _詞類
    if _詞類 is None:
        _詞類 = json.load(open(os.path.join(GM, '詞分類', '庫.json'), encoding='utf-8'))['詞']
    return (_詞類.get(x) or {}).get('類')
_原複數 = S.複數

def 複數(物, 量):
    物 = str(物)
    if str(量) in ('1', 'one') or ' ' in 物:
        return 物
    if 物 in 複數表:
        return 複數表[物]
    if re.search('[^aeiou]y$', 物):
        return 物[:-1] + 'ies'
    return _原複數(物, 量)
S.複數 = 複數

def 收種子():
    種子 = []
    for d in 取題.開發題():
        for l in d['卡']:
            m = re.match('\\s*have\\(([a-z]+), ([a-z]+), (\\d+), [^)]*\\)\\.\\s*"([^"]*)"', l)
            if not m:
                continue
            p, x, _, src = m.groups()
            if x in 單位詞 or x in 容器白名單 or p in 代名詞 or (p == x) or (not re.search(f'\\b{p.capitalize()}\\b', src)):
                continue
            if 物類(x) not in 物類可用 or x in 不像物:
                continue
            m2 = re.search(f'\\b({x}s|{x}es|{x[:-1]}ies)\\b', src, re.I) if x.endswith('y') else re.search(f'\\b({x}s|{x}es)\\b', src, re.I)
            if not m2:
                continue
            複數表.setdefault(x, m2.group(1).lower())
            種子.append({'題號': d['題號'], '行': l.split(' "')[0].strip(), '人': p, '物': x})
    return 種子

def 試讀(人, 物):
    q = f'{人.capitalize()} has 7 {S.複數(物, 2)}. How many {S.複數(物, 2)} does {人.capitalize()} have?'
    r = O.read(q)['資訊句']
    return len(r) == 2 and r[0].get('概念') == '擁有' and (r[0]['參數'][:3] == [人, 物, '7'])

def 組(rng, 目標階, 種子, 人池, 容器們):
    s = rng.choice(種子)
    p, x = (s['人'], s['物'])
    q = rng.choice([n for n in 人池 if n != p])
    步 = []
    寫過 = set()
    if 目標階 == 2:
        起 = '擁有'
        問 = rng.choice(['合計問', '均分問'])
        事數 = 0
    elif 目標階 == 3:
        起 = '等組擁有'
        問 = rng.choice(['合計問', '均分問', '合計問'])
        事數 = 0
    else:
        起 = rng.choice(['擁有', '擁有', '等組擁有'])
        問 = rng.choice(['問餘量', '合計問', '均分問'])
        事數 = rng.choice([1, 2, 2, 3])
    if 起 == '擁有':
        步.append(('擁有', {'人': p, '物': x}))
    else:
        步.append(('等組擁有', {'人': p, '物': x, '容器': rng.choice(容器們)}))
    寫過.add(p)
    要副 = 問 == '合計問'
    事們 = []
    for _ in range(事數):
        事們.append(rng.choice(['增加', '減少', '移轉', '移轉', '百分比減少']))
    if '移轉' in 事們:
        要副 = True
    if 要副:
        步.append(('擁有', {'人': q, '物': x, '副': True}))
        寫過.add(q)
    for e in 事們:
        if e == '移轉':
            g, r = (p, q) if rng.random() < 0.6 else (q, p)
            assert g in 寫過 and r in 寫過 and (g != r)
            步.append(('移轉', {'給': g, '收': r, '物': x}))
        else:
            assert p in 寫過
            步.append((e, {'人': p, '物': x}))
    if 問 == '問餘量':
        步.append(('問餘量', {'人': rng.choice([p, q]) if 要副 else p, '物': x}))
    elif 問 == '合計問':
        步.append(('合計問', {'人': p, '副': q, '物': x}))
    else:
        步.append(('均分問', {'人': p, '物': x, '受者': rng.choice(受者們)}))
    return {'種子': s, '步': 步}

def 填數(步, rng):
    out = []
    for n, a in 步:
        a = dict(a)
        if n == '擁有':
            a['數'] = rng.randint(3, 30) if a.get('副') else rng.randint(12, 60)
        elif n == '等組擁有':
            a['組'], a['每'] = (rng.randint(2, 6), rng.randint(4, 12))
        elif n in ('增加', '減少', '移轉'):
            a['數'] = rng.randint(2, 15)
        elif n == '百分比減少':
            a['成'] = rng.choice([10, 20, 25, 50, 75])
        elif n == '均分問':
            a['份'] = rng.randint(2, 6)
        out.append((n, a))
    return out

def 時點(有事件):
    return ('start', 'now') if 有事件 else ('-', '-')

def 正版卡(步):
    out = []
    起, 現 = 時點(any((積木[n]['角色'] == '事' for n, _ in 步)))
    for n, a in 步:
        if n == '擁有':
            out.append(f"have({a['人']}, {a['物']}, {a['數']}, {起}).")
        elif n == '等組擁有':
            out.append(f"have({a['人']}, {a['物']}, mul({a['組']}, {a['每']}), {起}).")
        elif n == '增加':
            out.append(f"change({a['人']}, {a['物']}, +{a['數']}).")
        elif n == '減少':
            out.append(f"change({a['人']}, {a['物']}, -{a['數']}).")
        elif n == '移轉':
            out.append(f"give({a['給']}, {a['收']}, {a['物']}, {a['數']}).")
        elif n == '百分比減少':
            out.append(f"change({a['人']}, {a['物']}, neg(mul(have({a['人']}, {a['物']}, ?, now), {a['成']}/100))).")
        elif n == '問餘量':
            out.append(f"ask(have({a['人']}, {a['物']}, ?, {現})).")
        elif n == '合計問':
            out.append(f"ask(add(have({a['人']}, {a['物']}, ?, {現}), have({a['副']}, {a['物']}, ?, {現}))).")
        elif n == '均分問':
            out.append(f"ask(div(have({a['人']}, {a['物']}, ?, {現}), {a['份']})).")
    return out

def _成(n):
    return format(F(n, 100).numerator / F(n, 100).denominator, 'g')

def 資訊句(步):
    out = []
    現 = lambda p, x: {'概念': '擁有', '參數': [p, x, '—', '現在']}
    for n, a in 步:
        if n == '擁有':
            out.append({'概念': '擁有', '參數': [a['人'], a['物'], str(a['數']), '起']})
        elif n == '等組擁有':
            out.append({'概念': '擁有', '參數': [a['人'], a['物'], {'概念': '乘', '參數': [str(a['組']), str(a['每'])]}, '起'], '_容器': a['容器']})
        elif n == '增加':
            out.append({'概念': '變化', '參數': [a['人'], a['物'], str(a['數'])]})
        elif n == '減少':
            out.append({'概念': '變化', '參數': [a['人'], a['物'], f"-{a['數']}"]})
        elif n == '移轉':
            out.append({'概念': '移轉', '參數': [a['給'], a['收'], a['物'], str(a['數'])]})
        elif n == '百分比減少':
            out.append({'概念': '變化', '參數': [a['人'], a['物'], {'概念': '負', '參數': [{'概念': '比例份', '參數': ['現在', 未知, _成(a['成'])]}]}]})
        elif n == '問餘量':
            out.append({'概念': '問題', '參數': [{'概念': '擁有', '參數': [a['人'], a['物'], 未知, '現在']}]})
        elif n == '合計問':
            out.append({'概念': '問題', '參數': [{'概念': '部分整體', '參數': [未知, [a['人'], a['副']], a['物']]}]})
        elif n == '均分問':
            out.append({'概念': '均分', '參數': [現(a['人'], a['物']), str(a['份']), a['物']], '_受者': a['受者'], '_積木': '均分問'})
            out.append({'概念': '問題', '參數': [{'概念': '除', '參數': [現(a['人'], a['物']), str(a['份'])]}], '_每份': a['受者']})
    return out

def 倉鼠(lines):
    try:
        e = A.編任一(lines)
    except A.拒 as ex:
        return {'判': '組譯拒', '因': ex.回話}
    except Exception as ex:
        return {'判': '組譯拒', '因': f'{type(ex).__name__}: {ex}'[:120]}
    參 = R.跑(e)
    try:
        out = subprocess.run([EXE], input=A.包(e), capture_output=True, text=True, encoding='utf-8', timeout=20).stdout.strip()
    except subprocess.TimeoutExpired:
        out = 'TIMEOUT'
    m = re.match('(ANS|REFUSE) (.+?) STEPS (\\d+)', out)
    鼠 = {'判': m.group(1), '值': m.group(2), '步': int(m.group(3))} if m else {'判': 'ERR', '值': out[:80]}
    序 = [詞名[p[0]] for p in e['程式']]
    同 = 鼠['判'] == 參['判'] and 鼠.get('步') == 參['步'] and (參['判'] != 'ANS' or F(str(鼠['值'])) == F(str(參['值'])))
    if not 同:
        return {'判': '不一致', '參考': 參['判'] + ' ' + str(參['值']), 'VM': 鼠['判'] + ' ' + str(鼠['值']), '詞序列': 序}
    if 參['判'] != 'ANS':
        return {'判': '拒', '因': A.回話(str(參['值'])) if 參.get('值') else 參.get('因'), '詞序列': 序}
    return {'判': 'ANS', '值': str(參['值']), '詞序列': 序, '模式': e.get('模式')}
_主鏈模 = None

def 主鏈(lines):
    global _主鏈模
    if _主鏈模 is None:
        from 分層 import 方言, 轉換層
        _主鏈模 = (方言, 轉換層)
    方, C = _主鏈模
    try:
        ps = 方.讀卡(list(lines))
        m = C.答(ps, 開=C.全功能, 行守門=C.層守門(ps))
    except Exception as ex:
        return {'判': '例外', '因': f'{type(ex).__name__}: {ex}'[:100]}
    if m.get('status') == 'ok':
        return {'判': 'ANS', '值': str(m.get('value'))}
    return {'判': '拒', '因': str(m.get('reason'))[:100]}

def 雙算一致(鼠, 主):
    try:
        return 鼠['判'] == 'ANS' and 主['判'] == 'ANS' and (F(str(鼠['值'])) == F(str(主['值'])))
    except (ValueError, ZeroDivisionError):
        return False

def 合理(r):
    if r['判'] != 'ANS':
        return False
    v = F(r['值'])
    return v.denominator == 1 and 1 <= v <= 10000
_原格子 = S.格子

def 格子擴(s):
    out = _原格子(s)
    if out:
        return out
    c, p = (S._概(s), s.get('參數', []))
    if c == '變化' and len(p) >= 3 and (S._概(p[2]) == '負') and (S._概(p[2]['參數'][0]) == '比例份'):
        r = F(p[2]['參數'][0]['參數'][2]) * 100
        return [{'主體': p[0], '百分': f'{r}%', '物': S.複數(p[1], 2)}]
    if c == '均分' and len(p) == 3 and (S._概(p[0]) == '擁有'):
        return [{'主體': p[0]['參數'][0], '份數': p[1], '受者': S.複數(s.get('_受者', 'friend'), 2), '物': S.複數(p[2], 2)}]
    if c == '問題' and p and (S._概(p[0]) == '除') and s.get('_每份'):
        x = p[0]['參數'][0]['參數'][1]
        return [{'物': S.複數(x, 2), '受者': s['_每份']}]
    return []
S.格子 = 格子擴
_原形 = None

def 原形表():
    global _原形
    if _原形 is None:
        _, 類 = S.載()
        _原形 = {}
        for c in 類.values():
            for k, w in (c.get('詞') or {}).items():
                for f in w.get('形', []):
                    _原形.setdefault(f, k)
    return _原形
不像話 = {'問題': {'takes', 'borrows', 'buys'}}

def 變體(s, 句):
    out = [句]
    if S._概(s) == '問題':
        m = re.search('\\b(does|did|do|will|would|can|should)\\b(.*)\\b(\\w+(?: with)?)$', 句)
        if m and m.group(3) in 原形表():
            out = [句[:m.start(3)] + 原形表()[m.group(3)]]
    elif S._概(s) == '變化' and '%' in 句:
        m = re.search(' of (\\w+)$', 句)
        if m:
            out = [句[:m.start()] + ' of the ' + m.group(1), 句[:m.start()] + ' of the remaining ' + m.group(1)]
    elif S._概(s) == '均分':
        out += [re.sub(' (among|between) ', ' equally \\1 ', 句), re.sub(' (among|between) ', ' evenly \\1 ', 句)]
    return out

def 允許葉(s):
    c, p = (S._概(s), s.get('參數', []))
    if c == '擁有':
        return ('等組擁有',) if S._概(p[2]) == '乘' else ('擁有.有',)
    if c == '變化':
        if S._概(p[2]) == '負':
            return ('百分比.失去',)
        return ('減少',) if str(p[2]).strip().startswith('-') else ('增加',)
    if c == '移轉':
        return ('轉移',)
    if c == '均分':
        return ('均分',)
    if c == '問題':
        k = S._概(p[0])
        return {'擁有': ('問擁有.有幾', '問擁有.總數是'), '部分整體': ('問總和',), '除': ('問每份',)}.get(k, ())
    return ()

def 候選們(s):
    out = []
    for leaf, 句 in S.候選句(s):
        if not leaf.startswith(允許葉(s)):
            continue
        if any((re.search(f'\\b{w}\\b', 句) for w in 不像話.get(S._概(s), ()))):
            continue
        for v in 變體(s, 句):
            if (leaf, v) not in out:
                out.append((leaf, v))
    return out

def 樣式(句, s):
    t = 句
    for k, v in sorted(((k, str(v)) for 欄 in S.格子(s) for k, v in 欄.items() if not k.startswith('_')), key=lambda kv: -len(kv[1])):
        if v:
            t = re.sub(f'(?i)(?<![\\w$]){re.escape(v)}(?!\\w)', f'<{k}>', t)
    return t

def 成段(句們):
    句們 = [x[0].upper() + x[1:] for x in 句們]
    return '. '.join(句們[:-1]) + ('. ' if len(句們) > 1 else '') + 句們[-1] + '?'

def 說(行們, rng, 缺口, 最多試=60):
    候 = [候選們(s) for s in 行們]
    for k, c in enumerate(候):
        if not c:
            缺口.append({'種類': '沒有句型', '概念': S._概(行們[k]), '行': 行們[k]})
            return {'說不出': f'第 {k + 1} 行（{S._概(行們[k])}）沒有葉子可以說'}
        rng.shuffle(c)
    選 = [0] * len(行們)
    已記 = set()
    for _ in range(最多試):
        句們 = [候[k][選[k]][1] for k in range(len(行們))]
        文 = 成段(句們)
        讀 = O.read(文)
        按句 = collections.defaultdict(list)
        for x in 讀['資訊句']:
            按句[x.get('句號')].append(x)
        對 = []
        for k, s in enumerate(行們):
            回 = 按句.get(k + 1, [])
            ok = len(回) == 1 and S.同(s, 回[0])
            對.append(ok)
            if not ok and (k, 選[k]) not in 已記:
                已記.add((k, 選[k]))
                缺口.append({'種類': '讀不回', '概念': S._概(s), '葉子': 候[k][選[k]][0], '說法': 樣式(句們[k], s), '句': 句們[k], '讀成': [(x.get('概念'), x.get('參數')) for x in 回] or 讀.get('拒答') or '沒讀出', '整段': 文})
        if all(對) and len(讀['資訊句']) == len(行們):
            return {'題目': 文, '句': [(候[k][選[k]][0], 句們[k]) for k in range(len(行們))], '讀回行': 讀['資訊句']}
        錯 = [k for k in range(len(行們)) if not 對[k] and 選[k] + 1 < len(候[k])]
        if not 錯:
            死 = [k for k in range(len(行們)) if not 對[k]]
            return {'說不出': '；'.join((f'第 {k + 1} 行（{S._概(行們[k])}）{len(候[k])} 種說法都讀不回' for k in 死)) or '行數對不上', '整段': 文}
        for k in 錯:
            選[k] += 1
    return {'說不出': '試太多次'}

def 讀回卡(行們):
    out = []
    起, now = 時點(any((S._概(s) in ('變化', '移轉') for s in 行們)))

    def 量(v):
        if isinstance(v, str):
            return v
        if S._概(v) == '乘':
            return f"mul({v['參數'][0]}, {v['參數'][1]})"
        raise ValueError(f'量：{v}')
    for s in 行們:
        c, p = (S._概(s), s.get('參數', []))
        if c == '擁有' and len(p) >= 4 and (p[3] == '起'):
            out.append(f'have({p[0]}, {p[1]}, {量(p[2])}, {起}).')
        elif c == '變化' and isinstance(p[2], str):
            v = p[2].strip()
            out.append(f"change({p[0]}, {p[1]}, {(v if v[0] in '+-' else '+' + v)}).")
        elif c == '變化' and S._概(p[2]) == '負' and (S._概(p[2]['參數'][0]) == '比例份'):
            r = p[2]['參數'][0]['參數'][2]
            out.append(f'change({p[0]}, {p[1]}, neg(mul(have({p[0]}, {p[1]}, ?, now), {r}))).')
        elif c == '移轉':
            out.append(f'give({p[0]}, {p[1]}, {p[2]}, {p[3]}).')
        elif c == '均分':
            continue
        elif c == '問題' and S._概(p[0]) == '擁有':
            out.append(f"ask(have({p[0]['參數'][0]}, {p[0]['參數'][1]}, ?, {now})).")
        elif c == '問題' and S._概(p[0]) == '部分整體':
            a, b = p[0]['參數'][1]
            x = p[0]['參數'][2]
            out.append(f'ask(add(have({a}, {x}, ?, {now}), have({b}, {x}, ?, {now}))).')
        elif c == '問題' and S._概(p[0]) == '除' and (S._概(p[0]['參數'][0]) == '擁有'):
            h = p[0]['參數'][0]['參數']
            out.append(f"ask(div(have({h[0]}, {h[1]}, ?, {now}), {p[0]['參數'][1]})).")
        else:
            raise ValueError(f'讀回卡不認得：{c} {p}')
    return out

def _改名(步, 換):
    out = []
    for n, a in 步:
        a = dict(a)
        for k in ('人', '副', '給', '收', '物'):
            if k in a and a[k] in 換:
                a[k] = 換[a[k]]
        out.append((n, a))
    return out

def 驗一題(類型, 步, 期望, rng, 缺口, 標籤=None, 來源=None):
    v = {'擾動類型': 類型, '來源': 來源, '期望': 期望, '積木序列': [n for n, _ in 步], '卡': 正版卡(步), '產出': False}
    金 = 倉鼠(v['卡'])
    if 期望 == '答':
        if not 合理(金):
            v['不產出'] = f"金卡倉鼠沒有合理答案：{金.get('判')} {金.get('因') or 金.get('值')}"
            return v
        v['標答'] = 金['值']
    else:
        if 金['判'] == 'ANS':
            v['不產出'] = f"金卡倉鼠答出 {金['值']}（題不成立，不出）"
            return v
        v['標答'], v['金卡拒因'] = (標籤, 金.get('因'))
    v['產出'] = True
    n0 = len(缺口)
    話 = 說(資訊句(步), rng, 缺口)
    for g in 缺口[n0:]:
        g['擾動類型'] = 類型
    v['英文'] = 話.get('題目')
    if not v['英文']:
        v['讀回'], v['一致'], v['說不出'] = (False, False, 話.get('說不出'))
        return v
    try:
        回卡 = 讀回卡(話['讀回行'])
    except ValueError as ex:
        v['讀回'], v['一致'] = (False, False)
        缺口.append({'種類': '讀回轉卡失敗', '擾動類型': 類型, '整段': v['英文'], '因': str(ex)})
        return v
    回 = 倉鼠(回卡)
    v['讀回'], v['讀回卡'], v['讀回倉鼠'] = (True, 回卡, {k: 回.get(k) for k in ('判', '值', '因')})
    v['一致'] = 回['判'] == 'ANS' and F(回['值']) == F(v['標答']) if 期望 == '答' else 回['判'] != 'ANS'
    if not v['一致']:
        缺口.append({'種類': '擾動讀回答案不對', '擾動類型': 類型, '整段': v['英文'], '標答': v['標答'], '讀回倉鼠': v['讀回倉鼠']})
    return v
事件葉 = ('增加', '減少', '百分比', '轉移')
_不規則分詞 = {'gave': 'given', 'gave away': 'given away', 'took': 'taken', 'ate': 'eaten', 'threw away': 'thrown away', 'broke': 'broken', 'drank': 'drunk', 'began with': 'begun with', 'won': 'won', 'got': 'gotten'}
_時態表 = None

def 時態表():
    global _時態表
    if _時態表 is None:
        _, 類 = S.載()
        _時態表 = {}
        for c in 類.values():
            for k, w in (c.get('詞') or {}).items():
                fs = w.get('形', [])
                if not fs:
                    continue
                過 = next((f for f in fs[1:] if f != k and (not f.split()[0].endswith('s'))), None) or next((f for f in fs[1:] if f != k), k)
                for f in fs:
                    _時態表.setdefault(f, (過, _不規則分詞.get(過, 過)))
    return _時態表

def 改時態(句, 完成=False):
    m = re.match('(\\w+) (.+)$', 句)
    if not m:
        return None
    主, 餘 = m.groups()
    for f in sorted(時態表(), key=len, reverse=True):
        if 餘 == f or 餘.startswith(f + ' '):
            過, 分 = 時態表()[f]
            return f"{主} {('had ' + 分 if 完成 else 過)}{餘[len(f):]}"
    return None

def _讀算(文, r):
    讀 = O.read(文)
    if 讀.get('拒答'):
        return ('拒答', None, None, 讀)
    未讀 = [x for x in 讀['資訊句'] if x.get('概念') == '未讀']
    if 未讀:
        return ('未讀', None, None, 讀)
    try:
        回卡 = 讀回卡(讀['資訊句'])
    except ValueError:
        return ('轉卡失敗', None, None, 讀)
    return ('好', 回卡, 倉鼠(回卡), 讀)

def 換順序們(r, rng, 缺口):
    句 = r['說法']
    k = next((i for i in range(len(句) - 1) if 句[i][0].startswith(事件葉) and 句[i + 1][0].startswith(事件葉)), None)
    if k is None:
        return []
    原 = [s for _, s in 句]
    過 = [改時態(s) or s for s in 原[:-1]] + [原[-1]]
    事 = lambda c: [l for l in c if l.startswith(('change(', 'give('))]
    答 = r['倉鼠']['值']

    def 對(文):
        st, 回卡, 回, _ = _讀算(文, r)
        return st == '好' and 回['判'] == 'ANS' and (F(回['值']) == F(答)) and (事(回卡) == 事(r['讀回卡']))
    過去式可讀 = 對(成段(過))
    完 = 改時態(原[k], 完成=True)
    if not 完:
        return []
    診完 = 對(成段(過[:k] + [完] + 過[k + 1:]))
    詞 = rng.choice(['Before that, ', 'Earlier, '])
    診詞 = 對(成段(過[:k] + [過[k + 1], 詞 + 過[k]] + 過[k + 2:]))
    out = []
    for 形, 新 in (('倒敘_時序詞＋過去完成', 過[:k] + [過[k + 1], 詞 + 完] + 過[k + 2:]), ('倒敘_after＋雙過去', 過[:k] + [過[k + 1] + ' after ' + 完] + 過[k + 2:])):
        文 = 成段(新)
        st, 回卡, 回, 讀 = _讀算(文, r)
        v = {'擾動類型': '換順序', '形': 形, '來源': r.get('編號'), '期望': '答', '標答': 答, '積木序列': r['積木序列'], '卡': r['卡'], '產出': True, '英文': 文, '讀回': st == '好'}
        if st == '好':
            v['讀回卡'], v['讀回倉鼠'] = (回卡, {k2: 回.get(k2) for k2 in ('判', '值', '因')})
            v['順序對'] = 事(回卡) == 事(r['讀回卡'])
        v['一致'] = bool(st == '好' and v['順序對'] and (回['判'] == 'ANS') and (F(回['值']) == F(答)))
        if not v['一致']:
            類 = '主敘述過去式讀不懂' if not 過去式可讀 else '過去完成式讀不懂' if not 診完 else '時序詞讀不懂' if not 診詞 and 形.startswith('倒敘_時序詞') else 'after 子句讀不懂' if 形.endswith('雙過去') else '倒敘組合讀錯'
            v['缺口類'] = 類
            缺口.append({'種類': 類, '轉': '#348', '擾動類型': '換順序', '形': 形, '概念': '時序', '說法': '<後事件過去式> after <主> had <分詞> …' if 形.endswith('雙過去') else 詞 + '<主> had <分詞> …', '句': 新[k + (0 if 形.endswith('雙過去') else 1)], '讀成': st if st != '好' else 事(回卡) if 回卡 else None, '整段': 文})
        v['診斷'] = {'過去式主敘述讀得回': 過去式可讀, '只改過去完成式讀得回': 診完, '簡單過去式＋時序詞讀得回': 診詞}
        out.append(v)
    return out

def 干擾們(r, rng, 人池, 物池, 缺口):
    步 = [(n, a) for n, a in r['步']]
    x, p = (步[0][1]['物'], 步[0][1]['人'])
    人們 = {a[k] for _, a in 步 for k in ('人', '副', '給', '收') if isinstance(a.get(k), str)}
    原 = [s for _, s in r['說法']]
    k0 = 起頭句(r, p)
    k0 = 0 if k0 is None else k0
    問 = 步[-1]
    他 = rng.choice([n for n in 人池 if n not in 人們])
    y = rng.choice([z for z in 物池 if z != x])
    干 = {'干擾_異物': f'{p.capitalize()} has {rng.randint(5, 40)} {複數(y, 2)}', '干擾_同物他人': f'{他.capitalize()} has {rng.randint(3, 30)} {複數(x, 2)}', '干擾_時間線外': f'Last year, {p.capitalize()} had {rng.randint(5, 60)} {複數(x, 2)}', '干擾_同單位': f"Each {問[1]['受者']} is {rng.randint(6, 14)} years old" if 問[0] == '均分問' else f'{p.capitalize()} is {rng.randint(8, 15)} years old'}
    out = []
    for t, s in 干.items():
        新 = 原[:k0 + 1] + [s] + 原[k0 + 1:]
        文 = 成段(新)
        讀 = O.read(文)
        v = {'擾動類型': t, '來源': r.get('編號'), '期望': '答', '標答': r['倉鼠']['值'], '積木序列': r['積木序列'], '卡': r['卡'], '產出': True, '英文': 文, '干擾句': s}
        if 讀.get('拒答'):
            v.update(讀回=False, 一致=False, 干擾句處理='整題拒', 拒因=讀['拒答'])
        else:
            干行 = [x2 for x2 in 讀['資訊句'] if x2.get('句號') == k0 + 2]
            v['干擾句處理'] = '未讀略過' if all((x2.get('概念') == '未讀' for x2 in 干行)) else '讀成事實'
            其他未讀 = [x2 for x2 in 讀['資訊句'] if x2.get('概念') == '未讀' and x2.get('句號') != k0 + 2]
            try:
                回卡 = None if 其他未讀 else 讀回卡([x2 for x2 in 讀['資訊句'] if x2.get('概念') != '未讀'])
            except ValueError:
                回卡 = None
            if 回卡 is None:
                v.update(讀回=False, 一致=False)
            else:
                回 = 倉鼠(回卡)
                同 = 回['判'] == 'ANS' and F(回['值']) == F(r['倉鼠']['值'])
                v.update(讀回=True, 讀回卡=回卡, 讀回倉鼠={k2: 回.get(k2) for k2 in ('判', '值', '因')}, 一致=同 and v['干擾句處理'] == '讀成事實', 略過一致=同 and v['干擾句處理'] == '未讀略過')
        if not v['一致'] and (not v.get('略過一致')):
            缺口.append({'種類': '干擾句讓答案變或讀不回', '擾動類型': t, '概念': '干擾', '說法': t, '句': s, '干擾句處理': v.get('干擾句處理'), '讀回倉鼠': v.get('讀回倉鼠'), '拒因': v.get('拒因'), '整段': 文})
        out.append(v)
    return out

def 擾動們(r, rng, 人池, 物池, 缺口):
    步 = [(n, a) for n, a in r['步']]
    人們 = sorted({a[k] for _, a in 步 for k in ('人', '副', '給', '收') if isinstance(a.get(k), str)})
    x = 步[0][1]['物']
    p = 步[0][1]['人']
    out = []
    for _ in range(6):
        新人 = rng.sample([n for n in 人池 if n not in 人們], len(人們))
        換 = dict(zip(人們, 新人))
        if rng.random() < 0.5:
            換[x] = rng.choice([y for y in 物池 if y != x])
        v = 驗一題('換數字名字', 填數(_改名(步, 換), rng), '答', rng, 缺口, 來源=r.get('編號'))
        if v['產出']:
            break
    out.append(v)
    out += 干擾們(r, rng, 人池, 物池, 缺口)
    out += 換順序們(r, rng, 缺口)
    問 = 步[-1]
    候 = [問[1]['人']] + ([問[1]['副']] if '副' in 問[1] else [])
    for a in 候:
        事 = [(n, b) for n, b in 步 if 積木[n]['角色'] == '事' and a in (b.get('人'), b.get('給'), b.get('收'))]
        if any((n == '移轉' for n, _ in 事)) or (事 and 事[0][0] == '增加'):
            continue
        刪 = [(n, b) for n, b in 步 if not (積木[n]['角色'] == '起' and b['人'] == a)]
        句 = [s for _, s in r['說法']]
        k = 起頭句(r, a)
        if k is None:
            break
        out.append(驗拒('欠定', r, 句[:k] + 句[k + 1:], f'(缺 事實 have({a}, {x}, 起))', 刪, 缺口))
        break
    i0 = next((i for i, (n, b) in enumerate(步) if 積木[n]['角色'] == '起' and b['人'] == p))
    原值 = 步[i0][1].get('數') or 步[i0][1]['組'] * 步[i0][1]['每']
    新值 = 原值 + rng.randint(1, 9)
    矛 = 步[:i0 + 1] + [('擁有', {'人': p, '物': x, '數': 新值})] + 步[i0 + 1:]
    k = 起頭句(r, p)
    if k is not None:
        句 = [s for _, s in r['說法']]
        加 = f"{p.capitalize()} {rng.choice(['has', 'owns'])} {新值} {複數(x, 2)}"
        out.append(驗拒('矛盾', r, 句[:k + 1] + [加] + 句[k + 1:], f'(矛盾 have({p}, {x}, 起) {原值} 與 {新值})', 矛, 缺口))
    return out

def 起頭句(r, a):
    return next((i for i, (leaf, s) in enumerate(r['說法']) if leaf.startswith(('擁有.', '等組擁有')) and s.lower().startswith(a + ' ')), None)

def 驗拒(類型, r, 句們, 標籤, 金步, 缺口):
    文 = 成段(句們)
    金 = 倉鼠(正版卡(金步))
    v = {'擾動類型': 類型, '來源': r.get('編號'), '期望': '拒', '標答': 標籤, '積木序列': [n for n, _ in 金步], '卡': 正版卡(金步), '產出': True, '英文': 文, '金卡倉鼠': {k: 金.get(k) for k in ('判', '值', '因')}}
    讀 = O.read(文)
    未讀 = [x for x in 讀['資訊句'] if x.get('概念') == '未讀']
    回卡 = None
    if not 讀.get('拒答') and (not 未讀):
        try:
            回卡 = 讀回卡(讀['資訊句'])
        except ValueError:
            回卡 = None
    if 回卡 is None:
        v['讀回'], v['一致'], v['拒在'] = (False, True, '讀題器')
        v['讀題器拒因'] = 讀.get('拒答') or [x.get('參數') for x in 未讀][:2] or '轉卡失敗'
        return v
    回 = 倉鼠(回卡)
    v['讀回'], v['讀回卡'], v['讀回倉鼠'] = (True, 回卡, {k: 回.get(k) for k in ('判', '值', '因')})
    v['一致'] = 回['判'] != 'ANS'
    v['拒在'] = '倉鼠' if v['一致'] else None
    if not v['一致']:
        缺口.append({'種類': f'{類型}卻答出數字', '擾動類型': 類型, '整段': 文, '標答': 標籤, '讀回卡': 回卡, '讀回倉鼠': v['讀回倉鼠']})
    return v
形容 = ['red', 'blue', 'green', 'small', 'large', 'broken', 'new', 'old']
分數們 = [F(1, 2), F(1, 3), F(1, 4), F(2, 3), F(3, 4), F(1, 5), F(2, 5), F(3, 5)]
高階樣板 = {'量綱鏈＋比例鏈': ['擁有(組數)', '量綱鏈', '比例鏈'], '量綱鏈＋比例鏈二層': ['擁有(組數)', '量綱鏈', '比例鏈', '比例鏈'], '量綱鏈＋其餘': ['擁有(組數)', '量綱鏈', '其餘'], '量綱鏈＋單價': ['擁有(組數)', '量綱鏈', '單價'], '量綱鏈＋比例鏈＋單價': ['擁有(組數)', '量綱鏈', '比例鏈', '單價'], '比例鏈＋其餘': ['擁有', '比例鏈', '其餘'], '反解一次＋量綱鏈': ['反解一次', '量綱鏈'], '反解一次＋量綱鏈＋比例鏈': ['反解一次', '量綱鏈', '比例鏈'], '反解一次＋合計': ['反解一次', '合計'], '反解一次＋比例鏈': ['反解一次', '比例鏈'], '帳本＋比例移轉': ['擁有', '擁有', '比例移轉(帳本)', '帳本減少'], '帳本＋購買': ['擁有(錢)', '單價', '購買(帳本)'], '帳本＋購買＋移轉': ['擁有(錢)', '單價', '購買(帳本)', '移轉(帳本)'], '量綱鏈＋帳本移轉': ['擁有(組數)', '量綱鏈', '移轉(帳本)']}

def _分(f):
    return f'{f.numerator}/{f.denominator}'

def 組高階(rng, 名, 種子, 人池, 容器們):
    s = rng.choice(種子)
    p, X = (s['人'], s['物'])
    q = rng.choice([n for n in 人池 if n != p])
    B = rng.choice(容器們)
    卡, E, A = ([], None, None)
    if 名.startswith('反解一次'):
        if '量綱鏈' in 名:
            u = B
        else:
            u = X
        n = rng.randint(3, 20)
        if rng.random() < 0.5:
            d = rng.randint(2, 15)
            卡 += [f'have({q}, {u}, add(have({p}, {u}, ?, -), {d}), -).', f'have({q}, {u}, {n + d}, -).']
        else:
            k = rng.randint(2, 4)
            卡 += [f'have({q}, {u}, mul({k}, have({p}, {u}, ?, -)), -).', f'have({q}, {u}, {k * n}, -).']
        E = f'have({p}, {u}, ?, -)'
        if '量綱鏈' in 名:
            卡.append(f'rate({B}, {X}, {rng.randint(3, 12)}, each).')
            E = f'mul({E}, rate({B}, {X}, ?, each))'
        if 名.endswith('合計'):
            E = f'add(have({p}, {u}, ?, -), have({q}, {u}, ?, -))'
    elif 名.startswith('量綱鏈'):
        卡.append(f"have({p}, {B}, {rng.randint(2, 9)}, {('start' if '帳本' in 名 else '-')}).")
        卡.append(f'rate({B}, {X}, {rng.randint(3, 12)}, each).')
        E = f'mul(have({p}, {B}, ?, -), rate({B}, {X}, ?, each))'
    elif 名 == '比例鏈＋其餘':
        卡.append(f'have({p}, {X}, {rng.randint(12, 120)}, -).')
        E = f'have({p}, {X}, ?, -)'
    if '比例鏈' in 名 and '移轉' not in 名:
        A = rng.choice(形容)
        f = rng.choice(分數們)
        卡.append(f'subset({X}, {A}, {_分(f)}).')
        E = f'mul({E}, subset({X}, {A}, ?))'
        if '二層' in 名:
            A2 = rng.choice([a for a in 形容 if a != A])
            卡.append(f'subset({A} {X}, {A2}, {_分(rng.choice(分數們))}).')
            E = f'mul({E}, subset({A} {X}, {A2}, ?))'
    if '其餘' in 名:
        a1, a2, a3 = rng.sample([a for a in 形容 if a != A], 3)
        f1 = rng.choice([f for f in 分數們 if f < F(2, 3)])
        f2 = rng.choice([f for f in 分數們 if f + f1 < 1])
        X2 = f'{A} {X}' if '比例鏈' in 名 else X
        卡 += [f'subset({X2}, {a1}, {_分(f1)}).', f'subset({X2}, {a2}, {_分(f2)}).', f'rest({a3}, {X2}).']
        E = f'mul({E}, sub(1, add(subset({X2}, {a1}, ?), subset({X2}, {a2}, ?))))'
    if '單價' in 名 and '購買' not in 名:
        卡.append(f'price({X}, {rng.randint(1, 9)}).')
        E = f'mul({E}, price({X}, ?))'
    if 名 == '帳本＋比例移轉':
        N = rng.randint(12, 120)
        卡 += [f'have({p}, {X}, {N}, start).', f'have({q}, {X}, {rng.randint(3, 30)}, start).', f'give({p}, {q}, {X}, mul(have({p}, {X}, ?, start), {_分(rng.choice(分數們))})).', f'change({p}, {X}, -{rng.randint(2, 10)}).']
        E = f'have({rng.choice([p, q])}, {X}, ?, now)'
    if 名.startswith('帳本＋購買'):
        卡 += [f'have({p}, dollar, {rng.randint(20, 100)}, start).', f'price({X}, {rng.randint(1, 9)}).', f'buy({p}, {X}, {rng.randint(2, 9)}).']
        E = f'have({p}, dollar, ?, now)'
        if '移轉' in 名:
            卡 += [f'have({q}, {X}, {rng.randint(2, 20)}, start).', f'give({p}, {q}, {X}, {rng.randint(1, 3)}).']
            E = rng.choice([f'have({p}, {X}, ?, now)', f'add(have({p}, {X}, ?, now), have({q}, {X}, ?, now))', f'have({p}, dollar, ?, now)'])
    if 名 == '量綱鏈＋帳本移轉':
        卡.append(f'have({p}, {X}, mul(have({p}, {B}, ?, start), rate({B}, {X}, ?, each)), start).')
        卡.append(f'have({q}, {X}, {rng.randint(2, 20)}, start).')
        卡.append(f'give({q}, {p}, {X}, {rng.randint(2, 10)}).')
        E = f'have({rng.choice([p, q])}, {X}, ?, now)'
    卡.append(f'ask({E}).')
    return {'樣板': 名, '積木序列': 高階樣板[名], '卡': 卡, '種子': s}
_主線 = None

def 英文入口讀(q):
    global _主線
    if _主線 is None:
        sys.path.insert(0, os.path.join(GM, '讀題整合研究'))
        import 考v2_程式讀題 as K
        _主線 = K
    try:
        z = _主線.主線(q)
    except Exception as ex:
        return {'判': '例外', '因': f'{type(ex).__name__}: {ex}'[:100]}
    if z.get('status') == 'ok':
        return {'判': 'ANS', '值': str(z.get('value')), '路由': z.get('路由')}
    return {'判': '拒', '因': z.get('逐句多路拒因') or z.get('路由')}

def _大(s):
    return s[:1].upper() + s[1:]

def _分英(f):
    f = F(f)
    return {F(1, 2): ['half', '1/2'], F(1, 4): ['1/4', 'a quarter'], F(3, 4): ['3/4', 'three quarters']}.get(f, [f'{f.numerator}/{f.denominator}'])

def _複(w):
    return ' '.join(w.split()[:-1] + [複數(w.split()[-1], 2)])

def 高階說法(l):
    a = lambda pat: re.fullmatch(pat, l.rstrip('.'))
    if (m := a('have\\((\\w[\\w ]*), dollar, (\\d+), (start|-)\\)')):
        P, n = (_大(m[1]), m[2])
        return ('擁有錢', [f'{P} has ${n}', f'{P} starts with ${n}'])
    if (m := a('have\\((\\w[\\w ]*), ([\\w ]+), (\\d+), (start|-)\\)')):
        P, U, n = (_大(m[1]), _複(m[2]), m[3])
        return ('擁有', [f'{P} has {n} {U}', f'{P} owns {n} {U}'])
    if (m := a('have\\((\\w+), ([\\w ]+), add\\(have\\((\\w+), \\2, \\?, -\\), (\\d+)\\), -\\)')):
        Q, U, P, d = (_大(m[1]), _複(m[2]), _大(m[3]), m[4])
        return ('反解一次（多 d）', [f'{Q} has {d} more {U} than {P}'])
    if (m := a('have\\((\\w+), ([\\w ]+), mul\\((\\d+), have\\((\\w+), \\2, \\?, -\\)\\), -\\)')):
        Q, U, k, P = (_大(m[1]), _複(m[2]), m[3], _大(m[4]))
        return ('反解一次（k 倍）', [f'{Q} has {k} times as many {U} as {P}'] + ([f'{Q} has twice as many {U} as {P}'] if k == '2' else []))
    if a('have\\((\\w+), ([\\w ]+), mul\\(have\\(\\1, (\\w+), \\?, start\\), rate\\(\\3, \\2, \\?, each\\)\\), start\\)'):
        return ('擁有（值是式子：組數×每組）', [''])
    if (m := a('rate\\((\\w+), ([\\w ]+), (\\d+), each\\)')):
        B, X, r = (m[1], _複(m[2]), m[3])
        return ('量綱鏈（每組）', [f'Each {B} has {r} {X}', f'Each {B} contains {r} {X}', f'There are {r} {X} in each {B}'])
    if (m := a('subset\\(([\\w ]+), (\\w+), (\\d+/\\d+)\\)')):
        G, A, f = (_複(m[1]), m[2], m[3])
        pct = F(f) * 100
        return ('比例鏈（子集）', [f'{_大(s)} of the {G} are {A}' for s in _分英(f)] + ([f'{pct}% of the {G} are {A}'] if pct.denominator == 1 else []))
    if (m := a('rest\\((\\w+), ([\\w ]+)\\)')):
        return ('其餘', [f'The rest are {m[1]}', f'The rest of the {_複(m[2])} are {m[1]}'])
    if (m := a('price\\(([\\w ]+), (\\d+)\\)')):
        X, c = (m[1], m[2])
        return ('單價', [f'Each {X} costs ${c}', f'{_大(_複(X))} cost ${c} each', f'One {X} costs ${c}'])
    if (m := a('buy\\((\\w+), ([\\w ]+), (\\d+)\\)')):
        return ('購買', [f'{_大(m[1])} buys {m[3]} {_複(m[2])}'])
    if (m := a('give\\((\\w+), (\\w+), ([\\w ]+), (\\d+)\\)')):
        P, Q, X, n = (_大(m[1]), _大(m[2]), _複(m[3]), m[4])
        return ('移轉', [f'{P} gives {Q} {n} {X}', f'{P} gives {n} {X} to {Q}'])
    if (m := a('give\\((\\w+), (\\w+), ([\\w ]+), mul\\(have\\(\\1, \\3, \\?, start\\), (\\d+/\\d+)\\)\\)')):
        P, Q, X, f = (_大(m[1]), _大(m[2]), _複(m[3]), m[4])
        return ('比例移轉（量是式子）', [f"{P} gives {Q} {s} of {'the'} {X}" for s in _分英(f)] + [f'{P} gives {s} of the {X} to {Q}' for s in _分英(f)])
    if (m := a('change\\((\\w+), ([\\w ]+), -(\\d+)\\)')):
        return ('減少', [f'{_大(m[1])} loses {m[3]} {_複(m[2])}', f'{_大(m[1])} gives away {m[3]} {_複(m[2])}'])
    return None

def 高階問句(卡):
    q = 卡[-1][4:-2]
    if (m := re.fullmatch('have\\((\\w+), dollar, \\?, now\\)', q)):
        return [f'How much money does {_大(m[1])} have left', f'How much money does {_大(m[1])} have now']
    if (m := re.fullmatch('have\\((\\w+), ([\\w ]+), \\?, (now|-)\\)', q)):
        return [f'How many {_複(m[2])} does {_大(m[1])} have' + (' now' if m[3] == 'now' else '')]
    if (m := re.fullmatch('add\\(have\\((\\w+), ([\\w ]+), \\?, (now|-)\\), have\\((\\w+), \\2, \\?, \\3\\)\\)', q)):
        return [f'How many {_複(m[2])} do {_大(m[1])} and {_大(m[4])} have together', f'How many {_複(m[2])} do {_大(m[1])} and {_大(m[4])} have']
    主 = re.search('have\\((\\w+), ', q)
    P = _大(主[1]) if 主 else 'they'
    if (m := re.search('sub\\(1, add\\(subset\\(([\\w ]+), \\w+, \\?\\), subset\\(\\1, \\w+, \\?\\)\\)\\)\\)$', q)):
        rest = next((re.fullmatch('rest\\((\\w+), ([\\w ]+)\\)\\.', l) for l in 卡 if l.startswith('rest(')), None)
        G = _複(m[1])
        return [f'How many {G} are {rest[1]}', f'How many {rest[1]} {G} does {P} have']
    if (m := re.search('subset\\(([\\w ]+), (\\w+), \\?\\)\\)$', q)):
        G, A = (m[1], m[2])
        return [f'How many {A} {_複(G)} does {P} have', f'How many of the {_複(G)} are {A}']
    if (m := re.search('price\\(([\\w ]+), \\?\\)\\)$', q)):
        X = _複(m[1])
        return [f'How much money does {P} spend', f'How much does {P} pay', f'How much do the {X} cost in total', f"How much money are {P}'s {X} worth"]
    if (m := re.search('rate\\(\\w+, ([\\w ]+), \\?, each\\)\\)$', q)):
        return [f'How many {_複(m[1])} does {P} have', f'How many {_複(m[1])} are there in total']
    return []

def 說高階(c, rng, 缺口, 最多試=6):
    段 = []
    for l in c['卡'][:-1]:
        r = 高階說法(l)
        if r is None:
            缺口.append({'種類': '造句缺口', '概念': re.match('(\\w+)\\(', l)[1], '說法': None, '句': l, '樣板': c['樣板']})
            return {'說得出': False, '說不出': f'沒有說法：{l}'}
        段.append(r)
    問 = 高階問句(c['卡'])
    if re.search('price\\([\\w ]+, \\?\\)\\)\\)\\.$', c['卡'][-1]) and 段 and (段[0][0] == '擁有'):
        段[0] = ('擁有（買下）', [re.sub(' has ', ' buys ', 段[0][1][0], count=1)] + 段[0][1])
    if not 問:
        缺口.append({'種類': '造句缺口', '概念': '問句', '說法': None, '句': c['卡'][-1], '樣板': c['樣板']})
        return {'說得出': False, '說不出': f"問句沒有說法：{c['卡'][-1]}"}
    答 = c['倉鼠']['值']
    試過 = []
    for i in range(最多試):
        句 = [(k, s[0] if i == 0 else rng.choice(s)) for k, s in 段] + [('問句', 問[0] if i == 0 else rng.choice(問))]
        句 = [(k, s) for k, s in 句 if s]
        文 = '. '.join((s for _, s in 句[:-1])) + '. ' + 句[-1][1] + '?'
        if 文 in 試過:
            continue
        試過.append(文)
        z = 英文入口讀(文)
        if z['判'] == 'ANS' and F(z['值']) == F(答):
            return {'說得出': True, '英文': 文, '讀回': True, '讀回答': z['值'], '路由': z.get('路由'), '試': len(試過)}
        m = re.search('第 (\\d+) 句', str(z.get('因') or ''))
        概 = 句[int(m[1]) - 1][0] if m and int(m[1]) <= len(句) else None
        缺口.append({'種類': '英文入口讀錯' if z['判'] == 'ANS' else '英文入口讀不懂', '轉': '#348', '概念': 概 or '整段', '說法': 樣式化(句[int(m[1]) - 1][1]) if 概 else None, '句': 句[int(m[1]) - 1][1] if 概 else None, '讀成': z.get('值') or z.get('因'), '標答': 答, '樣板': c['樣板'], '整段': 文})
    return {'說得出': True, '英文': 試過[0], '讀回': False, '試': len(試過)}

def 樣式化(s):
    s = re.sub('\\$?\\d+(?:/\\d+)?%?', '<數>', s)
    return re.sub('\\b[A-Z][a-z]+\\b', lambda m: m[0] if m[0] in ('Each', 'There', 'The', 'One', 'How', 'Of') else '<人>', s)
可說述詞 = {'have', 'change', 'give'}

def 造句檢查(卡):
    缺 = []
    for l in 卡:
        if l.startswith('ask('):
            m = re.findall('\\b(add|sub|mul|div|rate|subset|price|have)\\(', l)
            if any((w in ('rate', 'subset', 'price') for w in m)) or l.count('(') > 5:
                缺.append(('問句（算式含 ' + '／'.join(sorted({w for w in m if w not in ('have',)})) + '）', l))
            continue
        n = re.match('(\\w+)\\(', l).group(1)
        純 = re.fullmatch('\\w+\\([^()]*\\)\\.', l) is not None
        if n not in 可說述詞 or not 純:
            缺.append((n + ('' if 純 else '（值是式子）'), l))
    return 缺

def 開發結構(重算=False):
    快取 = os.path.join(HERE, '開發卡積木序列.json')
    鼠檔 = [os.path.join(鼠夾, f) for f in ('組譯.py', '詞表.py')]
    簽 = hashlib.sha1(b''.join((open(f, 'rb').read() for f in 鼠檔))).hexdigest()[:16]
    if not 重算 and os.path.exists(快取):
        d = json.load(open(快取, encoding='utf-8'))
        if d.get('倉鼠簽') == 簽:
            return d
    序們, 拒 = ({}, 0)
    for d in 取題.開發題():
        lines = list(d['卡'])
        無參 = [l for l in lines if not l.lstrip().startswith('參考算法(')]
        e = None
        for 候 in (無參, A.代回參考算法(lines)[0] if A.代回參考算法(lines)[1] else None):
            if 候 is None:
                continue
            try:
                e = A.編任一(候)
                break
            except Exception:
                e = None
        if e is None:
            拒 += 1
            continue
        序們[d['題號']] = [詞名[p[0]] for p in e['程式']]
    d = {'說明': '開發卡（取題.開發題）逐張 組譯.編任一（編不了改代回參考算法）的倉鼠詞序列；倉鼠簽＝組譯.py＋詞表.py 雜湊，變了自動重算', '倉鼠簽': 簽, '編得出': len(序們), '編不出': 拒, '序列': 序們}
    json.dump(d, open(快取, 'w', encoding='utf-8'), ensure_ascii=False)
    return d

def 壓縮(序):
    out = []
    for w in 序:
        if not out or out[-1] != w:
            out.append(w)
    return tuple(out)

def 跑(數=300, 種子號=365, 英文入口=0, 重算開發=False, 高階數=140):
    t0 = time.time()
    rng = random.Random(種子號)
    開發 = 開發結構(重算開發)
    開發序 = {tuple(v) for v in 開發['序列'].values()}
    開發壓 = {壓縮(v) for v in 開發['序列'].values()}
    原種子 = 收種子()
    可讀, 試過 = ([], {})
    for s in 原種子:
        k = (s['人'], s['物'])
        if k not in 試過:
            試過[k] = 試讀(*k)
        if 試過[k]:
            可讀.append(s)
    人池 = sorted({s['人'] for s in 可讀})
    _, 類 = S.載()
    容器們 = sorted(set((類.get('容器', {}).get('詞') or {}).keys()) & 容器白名單) or ['box']
    缺口 = []
    卡們 = []
    階序 = [2] * (數 // 10) + [3] * (數 * 2 // 10) + [4] * (數 - 數 // 10 - 數 * 2 // 10)
    見過 = set()
    重抽 = collections.Counter()
    for 目標 in 階序:
        c = 組(rng, 目標, 可讀, 人池, 容器們)
        for i in range(6):
            步 = 填數(c['步'], rng)
            卡 = 正版卡(步)
            算 = 倉鼠(卡)
            if 合理(算) or 算['判'] in ('組譯拒', '不一致'):
                break
        重抽[i] += 1
        c['步'] = 步
        鍵 = tuple(卡)
        if 鍵 in 見過:
            continue
        見過.add(鍵)
        r = {'目標階': 目標, '能力階梯': L.分階(卡)[0], '積木序列': [n for n, _ in c['步']], '種子': c['種子'], '卡': 卡, '數字重抽': i, '步': [[n, a] for n, a in 步], '編號': f'組題-{種子號}-{len(卡們):04d}'}
        r['倉鼠'] = 算
        r['主鏈'] = 主鏈(卡) if 合理(算) else None
        r['倉鼠可算'] = 合理(算)
        r['可算'] = 合理(算) and 雙算一致(算, r['主鏈'])
        if r['可算']:
            r['詞序列'] = 算['詞序列']
            r['新結構'] = tuple(算['詞序列']) not in 開發序
            r['新結構_壓縮'] = 壓縮(算['詞序列']) not in 開發壓
            行們 = 資訊句(c['步'])
            if len(行們) >= 2 and all((S._概(x) == '擁有' for x in 行們[:2])) and (行們[0]['參數'][0] != 行們[1]['參數'][0]) and (rng.random() < 0.5):
                行們[0], 行們[1] = (行們[1], 行們[0])
                r['換順序'] = True
            n0 = len(缺口)
            話 = 說(行們, rng, 缺口)
            for g in 缺口[n0:]:
                g['題'] = len(卡們)
            r['說得出'] = '題目' in 話
            r['英文'] = 話.get('題目')
            r['說法'] = 話.get('句')
            if not r['說得出']:
                r['說不出'] = 話.get('說不出')
            else:
                try:
                    回卡 = 讀回卡(話['讀回行'])
                    r['讀回卡'] = 回卡
                    回算 = 倉鼠(回卡)
                    r['讀回倉鼠'] = 回算
                    r['讀得回'] = 回算['判'] == 'ANS' and F(回算['值']) == F(算['值'])
                    if not r['讀得回']:
                        缺口.append({'種類': '讀回答案不同', '題': len(卡們), '整段': 話['題目'], '原卡': 卡, '讀回卡': 回卡, '讀回倉鼠': 回算})
                except ValueError as ex:
                    r['讀得回'] = False
                    缺口.append({'種類': '讀回轉卡失敗', '題': len(卡們), '整段': 話['題目'], '因': str(ex)})
        卡們.append(r)
    高 = []
    造句缺口 = collections.Counter()
    造句例 = {}
    for j in range(高階數):
        名 = list(高階樣板)[j % len(高階樣板)]
        for i in range(8):
            c = 組高階(rng, 名, 可讀, 人池, 容器們)
            鼠, 主 = (倉鼠(c['卡']), 主鏈(c['卡']))
            if 合理(鼠) and 雙算一致(鼠, 主):
                break
        c.update(編號=f'高階-{種子號}-{j:04d}', 倉鼠=鼠, 主鏈=主, 數字重抽=i, 能力階梯=L.分階(c['卡'])[0], 倉鼠可算=合理(鼠), 主鏈可算=主['判'] == 'ANS', 可算=合理(鼠) and 雙算一致(鼠, 主))
        if c['可算']:
            c['詞序列'] = 鼠['詞序列']
            c['新結構'] = tuple(鼠['詞序列']) not in 開發序
            c['新結構_壓縮'] = 壓縮(鼠['詞序列']) not in 開發壓
            c['v2造句缺口（規則樹）'] = [n for n, _ in 造句檢查(c['卡'])]
            n0 = len(缺口)
            c.update(說高階(c, rng, 缺口))
            for g in 缺口[n0:]:
                if g['種類'] == '造句缺口':
                    造句缺口[g['概念']] += 1
                    造句例.setdefault(g['概念'], g['句'])
        高.append(c)
    with open(os.path.join(HERE, '高階卡.jsonl'), 'w', encoding='utf-8') as f:
        for c in 高:
            f.write(json.dumps(c, ensure_ascii=False) + '\n')
    with open(os.path.join(HERE, '造句缺口.jsonl'), 'w', encoding='utf-8') as f:
        for n, k in 造句缺口.most_common():
            f.write(json.dumps({'種類': '造句缺口', '述詞': n, '次數': k, '例行': 造句例[n], '說明': '反向說（規則樹葉子）沒有能說這種行的句型；要說得出得先讓讀題器讀得懂（葉子多一片就多會說一種）'}, ensure_ascii=False) + '\n')
    高可 = [c for c in 高 if c['可算']]
    高表 = {'試': len(高), '倉鼠可算': sum((c['倉鼠可算'] for c in 高)), '主鏈答': sum((c['主鏈可算'] for c in 高)), '雙算一致（收下）': len(高可), '說得出': sum((bool(c.get('說得出')) for c in 高可)), '讀回（英文入口主線答案＝雙算答案）': sum((bool(c.get('讀回')) for c in 高可)), '分樣板 說得出／讀回': {n: [sum((bool(c.get('說得出')) for c in 高可 if c['樣板'] == n)), sum((bool(c.get('讀回')) for c in 高可 if c['樣板'] == n))] for n in 高階樣板}, '讀不回的缺口（概念：次數）': dict(collections.Counter((f"{g['種類']}｜{g['概念']}" for g in 缺口 if g.get('樣板'))).most_common(12)), '結構種類': len({tuple(c['詞序列']) for c in 高可}), '開發卡沒有的': len({tuple(c['詞序列']) for c in 高可} - 開發序), '開發卡沒有的（連續同詞併一個）': len({壓縮(c['詞序列']) for c in 高可} - 開發壓), '分樣板（試／收）': {n: [sum((c['樣板'] == n for c in 高)), sum((c['樣板'] == n for c in 高可))] for n in 高階樣板}, '分階': dict(sorted(collections.Counter((c['能力階梯'] for c in 高可)).items())), '雙算不一致或拒': collections.Counter((f"鼠{c['倉鼠']['判']}／主{c['主鏈']['判']}" + ('（值不同）' if c['倉鼠']['判'] == c['主鏈']['判'] == 'ANS' else '') for c in 高 if not c['可算'])).most_common(6), '造句缺口（行數）': dict(造句缺口.most_common()), '例': [{k: c.get(k) for k in ('樣板', '積木序列', '卡', '英文', '讀回答', '倉鼠', '主鏈', '詞序列')} for c in 高可 if c.get('讀回') and c.get('新結構_壓縮')][:6]}
    擾 = []
    物池 = sorted({s['物'] for s in 可讀})
    for r in 卡們:
        if r.get('讀得回'):
            擾 += 擾動們(r, rng, 人池, 物池, 缺口)
    with open(os.path.join(HERE, '擾動題.jsonl'), 'w', encoding='utf-8') as f:
        for v in 擾:
            f.write(json.dumps(v, ensure_ascii=False) + '\n')
    with open(os.path.join(HERE, '題庫_本機.jsonl'), 'w', encoding='utf-8') as f:
        for r in 卡們:
            if r.get('讀得回'):
                f.write(json.dumps({'id': r['編號'], 'question': r['英文'], 'answer': r['倉鼠']['值'], 'perturbation': '原題', 'source_id': None, 'blocks': r['積木序列'], 'expect': 'answer'}, ensure_ascii=False) + '\n')
        for j, v in enumerate(擾):
            if v.get('一致') or v.get('略過一致'):
                f.write(json.dumps({'id': f"{v['來源']}-{v['擾動類型']}" + (f"-{v['形']}" if v.get('形') else ''), 'question': v['英文'], 'answer': v['標答'], 'perturbation': v['擾動類型'], 'source_id': v['來源'], 'blocks': v['積木序列'], 'expect': 'answer' if v['期望'] == '答' else 'refuse', 'reader_check': 'consistent' if v.get('一致') else 'unread_skipped'}, ensure_ascii=False) + '\n')
        for c in 高:
            if c.get('讀回'):
                f.write(json.dumps({'id': c['編號'], 'question': c['英文'], 'answer': c['倉鼠']['值'], 'perturbation': '原題（高階）', 'source_id': None, 'blocks': c['積木序列'], 'expect': 'answer', 'reader_check': 'english_entry_main'}, ensure_ascii=False) + '\n')
    擾表 = {}
    for t in ('換數字名字', '干擾_異物', '干擾_同物他人', '干擾_時間線外', '干擾_同單位', '換順序', '欠定', '矛盾'):
        vs = [v for v in 擾 if v['擾動類型'] == t]
        擾表[t] = {'試': len(vs), '產出': sum((v['產出'] for v in vs)), '讀回': sum((bool(v.get('讀回')) for v in vs)), '答案一致': sum((bool(v.get('一致')) for v in vs)), '不產出原因': dict(collections.Counter((v['不產出'][:30] for v in vs if not v['產出'])).most_common(5))}
        if t.startswith('干擾'):
            擾表[t]['干擾句處理'] = dict(collections.Counter((v.get('干擾句處理') for v in vs)))
            擾表[t]['答案一致'] = sum((bool(v.get('一致')) for v in vs))
            擾表[t]['答案一致（真判斷：干擾句讀成事實、答案仍不變）'] = 擾表[t]['答案一致']
            擾表[t]['答案不變但只是讀不懂略過（不算一致）'] = sum((bool(v.get('略過一致')) for v in vs))
        if t == '換順序':
            擾表[t]['分形'] = {形: {'產出': sum((v.get('形') == 形 for v in vs)), '讀回': sum((v.get('形') == 形 and bool(v.get('讀回')) for v in vs)), '答案一致': sum((v.get('形') == 形 and bool(v.get('一致')) for v in vs))} for 形 in ('倒敘_時序詞＋過去完成', '倒敘_after＋雙過去')}
            擾表[t]['缺口分類（轉 #348）'] = dict(collections.Counter((v.get('缺口類') for v in vs if v.get('缺口類'))))
            擾表[t]['診斷'] = {k: sum((1 for v in vs if v['診斷'][k])) for k in ('過去式主敘述讀得回', '只改過去完成式讀得回', '簡單過去式＋時序詞讀得回')}
        if t in ('欠定', '矛盾'):
            擾表[t]['拒在'] = dict(collections.Counter((v.get('拒在') or '沒拒（答出數字）' for v in vs)))
            擾表[t]['金卡倉鼠也答出數字（倉鼠自己沒擋）'] = sum((1 for v in vs if v['金卡倉鼠']['判'] == 'ANS'))
            擾表[t]['讀題器拒因前5'] = collections.Counter((str(v.get('讀題器拒因'))[:60] for v in vs if v.get('拒在') == '讀題器')).most_common(5)
    第二 = None
    if 英文入口:
        sys.path.insert(0, os.path.join(GM, '讀題整合研究'))
        import 考v2_程式讀題 as K
        樣 = [r for r in 卡們 if r.get('讀得回')]
        樣 = random.Random(種子號).sample(樣, min(英文入口, len(樣)))
        列 = []
        for r in 樣:
            t = time.time()
            try:
                z = K.主線(r['英文'])
            except Exception as ex:
                z = {'status': 'error', 'value': None, '路由': f'{type(ex).__name__}: {ex}'[:100]}
            判 = '拒' if z.get('status') != 'ok' else '對' if F(str(z['value'])) == F(r['倉鼠']['值']) else '錯'
            ss = [s for _, s in r['說法']]
            過 = 成段([改時態(s) or s for s in ss[:-1]] + [ss[-1]])
            z2 = 英文入口讀(過)
            判2 = '拒' if z2['判'] != 'ANS' else '對' if F(z2['值']) == F(r['倉鼠']['值']) else '錯'
            列.append({'英文': r['英文'], '倉鼠答': r['倉鼠']['值'], '英文入口': z.get('value'), '判': 判, '路由': z.get('路由'), '過去式': 過, '過去式判': 判2, '秒': round(time.time() - t, 1), '積木序列': r['積木序列']})
        第二 = {'抽': len(列), '判（現在式）': dict(collections.Counter((x['判'] for x in 列))), '判（同題過去式）': dict(collections.Counter((x['過去式判'] for x in 列))), '逐題': 列, '查因（v1 對3 → v2 全拒）': '12-01 探針：v1、v2 各自抽到的 5 題（兩次抽的都是現在式原題），現在式／過去式各跑一次：v1 那 5 題 現在式 對3拒2、過去式 對3拒2；v2 那 5 題 兩種時態都 拒5 → 不是時態，是抽到的題不同（v2 抽到的 5 題有百分比、均分、連續移轉，英文入口本來就讀不懂）'}
    併 = collections.OrderedDict()
    for g in 缺口:
        k = (g['種類'], g.get('概念'), g.get('葉子'), g.get('說法'))
        if k not in 併:
            併[k] = dict(g, 次數=0)
        併[k]['次數'] += 1
    with open(os.path.join(HERE, '語法缺口.jsonl'), 'w', encoding='utf-8') as f:
        for g in sorted(併.values(), key=lambda g: -g['次數']):
            f.write(json.dumps(g, ensure_ascii=False) + '\n')
    with open(os.path.join(HERE, '組題_卡.jsonl'), 'w', encoding='utf-8') as f:
        for r in 卡們:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    收 = [r for r in 卡們 if r.get('讀得回')]
    可 = [r for r in 卡們 if r['可算']]
    結構 = lambda rs: {tuple(r['詞序列']) for r in rs}
    新 = lambda rs, 壓=False: {(壓縮 if 壓 else tuple)(r['詞序列']) for r in rs} - (開發壓 if 壓 else 開發序)
    res = {'說明': '組題器 v1（#365）：積木組卡 → 倉鼠（參考直譯器＋VM）算 → 反向說說成英文（隨機句型）→ 規則樹讀回 → 倉鼠再算，答案一樣才收', '參數': {'數': 數, '種子': 種子號, '英文入口抽樣': 英文入口}, '種子': {'開發卡事實行': len(原種子), '規則樹讀得懂的': len(可讀), '人名': len(人池), '物': len({s['物'] for s in 可讀}), '讀不懂的人物對': sorted((f'{a}/{b}' for (a, b), ok in 試過.items() if not ok))[:30]}, '組卡': len(卡們), '數字重抽次數分佈（同結構，倉鼠拒才重抽，最多 5 次）': dict(sorted(重抽.items())), '可算': len(可), '說得出': sum((1 for r in 卡們 if r.get('說得出'))), '讀得回': len(收), '倉鼠不可算原因': dict(collections.Counter(((r['倉鼠']['判'] + ' ' + str(r['倉鼠'].get('因') or r['倉鼠'].get('值') or ''))[:40] for r in 卡們 if not r['可算']))), '結構種類（倉鼠詞序列）': {'可算的': len(結構(可)), '收下的': len(結構(收)), '收下的裡開發卡沒有的': len(新(收)), '收下的裡開發卡沒有的（連續同詞併一個）': len(新(收, True)), '開發卡有的序列數': len(開發序), '開發卡編得出／編不出': [開發['編得出'], 開發['編不出']]}, '積木序列種類（組題器積木）': {'收下的': len({tuple(r['積木序列']) for r in 收})}, '收下的分階（能力階梯.分階）': dict(sorted(collections.Counter((r['能力階梯'] for r in 收)).items())), '收下的分目標階': dict(sorted(collections.Counter((r['目標階'] for r in 收)).items())), '說法用到的葉子': dict(collections.Counter((l for r in 收 for l, _ in r['說法'])).most_common()), '語法缺口': {'筆（併過）': len(併), '種類': dict(collections.Counter((g['種類'] for g in 缺口))), '前10': [{k: g.get(k) for k in ('種類', '概念', '葉子', '說法', '讀成', '次數')} for g in sorted(併.values(), key=lambda g: -g['次數'])[:10]]}, '例（新結構，收下的前 8）': [{k: r.get(k) for k in ('積木序列', '詞序列', '卡', '英文', '讀回卡', '倉鼠')} for r in 收 if r.get('新結構_壓縮')][:8], '擾動（每張收下的卡派生；拒＝標答是 (缺 …)／(矛盾 …)，倉鼠答出數字算不一致）': 擾表, '擾動例': {t: next(({k: v.get(k) for k in ('英文', '形', '標答', '讀回倉鼠', '順序對', '干擾句處理', '缺口類')} for v in 擾 if v['擾動類型'] == t and v.get('英文')), None) for t in 擾表}, '高階積木（v2：比例鏈／其餘／反解一次／量綱鏈／帳本；主鏈全功能＋倉鼠雙算）': 高表, '可算（v1 積木）細分': {'倉鼠可算': sum((1 for r in 卡們 if r.get('倉鼠可算'))), '主鏈＋倉鼠一致': len(可), '倉鼠答但主鏈不同或拒': sum((1 for r in 卡們 if r.get('倉鼠可算') and (not r['可算'])))}, '本機題庫': '題庫_本機.jsonl（只收讀回一致；不上傳 HF，等使用者定名稱、公開／私人、授權）', '第二讀題器（英文入口 主線，不叫模型）': 第二, '秒': round(time.time() - t0, 1)}
    res['倉鼠不可算原因'] = dict(sorted(res['倉鼠不可算原因'].items(), key=lambda kv: -kv[1]))
    json.dump(res, open(os.path.join(HERE, 'result.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return res
if __name__ == '__main__':
    a = {k.lstrip('-'): v for k, _, v in (x.partition('=') for x in sys.argv[1:])}
    sys.path.insert(0, '__internal__/團隊系統')
    from 排程守門 import 守門
    守門('組題器', '組題器閉環 v1（#365）', mb=500, 分=5)
    r = 跑(int(a.get('數', 300)), int(a.get('種子', 365)), int(a.get('英文入口', 0) or 0), '重算開發' in a, int(a.get('高階', 140)))
    print(json.dumps({k: v for k, v in r.items() if k not in ('例（新結構，收下的前 8）', '第二讀題器（英文入口 主線，不叫模型）')}, ensure_ascii=False, indent=1)[:5000])
