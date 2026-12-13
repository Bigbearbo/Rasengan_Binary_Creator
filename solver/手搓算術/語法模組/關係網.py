# -*- coding: utf-8 -*-
import json
import os
import re
import sys
from fractions import Fraction
from 拆解共用 import _HERE, 開, _八快

def 框架表():
    p = _HERE / '介面' / '角色框架.json'
    k = os.path.getmtime(p)
    if _八快.get('框k') != k:
        d = json.load(open(p, encoding='utf-8'))
        動 = {}
        for f in d.get('框架', []):
            for v in f.get('動詞') or []:
                動.setdefault(v.split()[0], f['名'])
        _八快['框'], _八快['框動'], _八快['框k'] = (d, 動, k)
    return (_八快['框'], _八快['框動'])

def _網框(e):
    _, 動 = 框架表()
    主, 對, 類, 物 = (str(e.get('主')), e.get('對方'), e.get('類'), e.get('物'))
    if 主.startswith('@'):
        return ('放入／取出場所', f"變化({主}, {物}, {('+' if 類 in ('+', '到') else '−')}量)")
    f = 動.get(e.get('動') or '')
    if 對 or 類 == '取自':
        給, 收 = (主, 對) if 類 in ('-', '離') else (對, 主)
        return (f or '移轉', f'變化({給}, {物}, −量)＋變化({收}, {物}, ＋量)（同一事件）')
    if f:
        return (f, f"變化({主}, {物}, {('+' if 類 in ('+', '到') else '−')}量)")
    return ('增減', f"變化({主}, {物}, {('+' if 類 in ('+', '到') else '−' if 類 in ('-', '離') else '?')}量)")

def _網核(說):
    if '·k' in 說:
        return '比'
    if 'Σ' in 說 or '＋' in 說 or '合計' in 說:
        return '合計'
    return '有'

def 網前(w):
    try:
        return _網前(w)
    except Exception:
        return None

def _網前(w):
    B = getattr(w, '帳', None)
    return (len(w.eqs), len(B.事) if B else 0, len(getattr(w, '積', [])), set(B.帳) if B else set(), len(getattr(w, '_網邊', [])), len(getattr(w, '過程', [])), len(getattr(w, '記', None) or []))

def 網記句(w, t, 前):
    if 前 is None:
        return
    try:
        B = getattr(w, '帳', None)
        n式, n事, n積, 舊帳, n邊, n程, n記 = 前
        if len(w.eqs) == n式 and (not B or (len(B.事) == n事 and set(B.帳) == 舊帳)) and (len(getattr(w, '積', [])) == n積) and (len(getattr(w, '記', None) or []) == n記):
            return
        條 = {'句': t.strip(), '框': [], '核': [], '式': list(range(n式, len(w.eqs))), '事': [dict(e) for e in B.事[n事:]] if B else [], '新帳': sorted(set(B.帳) - 舊帳, key=str) if B else []}
        if B:
            for k in sorted(set(B.帳) - 舊帳, key=str):
                if not any((e.get('主') == k[0] and e.get('物') == k[1] for e in B.事[n事:])):
                    條['框'].append('擁有')
                    條['核'].append(f'有({k[0]}, {k[1]})')
            for e in B.事[n事:]:
                f, 核 = _網框(e)
                條['框'].append(f)
                條['核'].append(核)
        for i, 說 in getattr(w, '_網邊', [])[n邊:]:
            c = _網核(說)
            條['框'].append('第 8 步吐式')
            條['核'].append(f'{c}：{說}')
        for y, n, x in getattr(w, '積', [])[n積:]:
            條['核'].append(f'倍：{y} ＝ {w.字.get(n)}×{x}')
        條['短'] = [x[3:] for x in getattr(w, '過程', [])[n程:] if x.startswith('短句：')][:4]
        if not 條['框']:
            for r in (getattr(w, '記', None) or [])[n記:]:
                if isinstance(r, dict):
                    條['框'].append('擁有／增減（舊型）')
                    條['核'].append(f"有({r.get('主')}, {r.get('單位') or r.get('物')}{('@' + str(r['時段']) if r.get('時段') else '')})")
        w._網句 = getattr(w, '_網句', []) + [條]
    except Exception:
        pass

def 網候(w, 說, 候們, 採用=None, 理由=''):
    w._網候 = getattr(w, '_網候', []) + [{'說': 說, '候': [str(x) for x in 候們], '採': None if 採用 is None else str(採用), '因': 理由}]

def 網依(w, 目):
    E = __import__('英文讀解')
    if not isinstance(目, dict):
        原 = 目
        目 = {}
        for x in 原 if isinstance(原, (tuple, list)) else ():
            if isinstance(x, dict):
                目 = E.加(目, x)
    式們 = list(w.eqs) + E._積式(w, w.字) if hasattr(w, '字') else list(w.eqs)
    要 = {v for v in 目 if v != 1}
    用 = set()
    變 = True
    while 變:
        變 = False
        for i, e in enumerate(式們):
            if i in 用:
                continue
            if {v for v in e if v != 1} & 要:
                用.add(i)
                要 |= {v for v in e if v != 1}
                變 = True
    return (sorted(用), len(w.eqs))
_未實現 = [[]]

def 未實現記(註們):
    if 註們 is None:
        _未實現[0] = []
        return
    for x in 註們:
        m = re.match('【未用】未發生（(?P<標>[^；）]+)[^）]*）→ 不進帳：(?P<句>.+?)(?:；只讀已實現的後半：(?P<後>.+))?$', str(x))
        if m:
            未實現加(m.group('句'), m.group('標'), m.group('後'))

def 未實現加(句, 標, 後=None):
    句 = str(句).strip()
    if 句.startswith(未實現標記.strip()):
        句 = 句[len(未實現標記.strip()):].strip()
    if any((b['句'] == 句 for b in _未實現[0])):
        return
    數 = re.findall('\\$?\\d[\\d,.]*(?: [a-z]+)?', 句)
    發生 = '是' if str(標).startswith('不動帳') else '否'
    _未實現[0] = _未實現[0] + [{'句': 句, '標': 標, '量': 數, '後': 後, '發生': 發生, '動帳': '否', '實現': 發生}]

def 事件積木(句=None):
    if 句 is None:
        return list(_未實現[0])
    句 = str(句).strip()
    return next((b for b in _未實現[0] if b['句'] == 句), None)
未實現標記 = 'Unrealized event: '
_塊名們 = ('alpha', 'beta', 'gamma', 'delta', 'epsilon', 'zeta', 'eta', 'theta', 'iota', 'kappa')
_塊 = {}

def 留標記(原, 拿掉們, 後們=None):
    from 句子成分 import 切句
    後們 = 後們 or {}
    out = []
    for s in 切句(原.strip()):
        if s in 拿掉們:
            名 = next((x for x in _塊名們 if _塊.get(x) == s), None) or next((x for x in _塊名們 if x not in _塊), None)
            if 名 is None:
                _塊.clear()
                名 = _塊名們[0]
            _塊[名] = s
            out.append(f'{未實現標記}block {名}.')
            if 後們.get(s):
                out.append(後們[s].rstrip('.') + '.')
        else:
            out.append(s)
    return ' '.join(out)

def 留標記實現(原, 實):
    拿, 後們 = (set(), {})
    for x in 實[1]:
        m = re.match('【未用】未發生（[^）]*）→ 不進帳：(?P<句>.+?)(?:；只讀已實現的後半：(?P<後>.+))?$', str(x))
        if not m:
            return None
        拿.add(m.group('句').strip())
        if m.group('後'):
            後們[m.group('句').strip()] = m.group('後')
    if not 拿:
        return None
    return 留標記(原, 拿, 後們)

def 讀標記句(w, t):
    s = t.strip()
    if not s.startswith(未實現標記.strip()):
        return False
    原 = s[len(未實現標記.strip()):].strip()
    m = re.fullmatch('block ([a-z]+)\\.?', 原)
    if m and m.group(1) in _塊:
        原 = _塊[m.group(1)]
    未實現加(原, '未發生／不動帳（留在文字，不執行狀態變化）')
    b = 事件積木(原) or {}
    w.寫(f"短句：（事件積木·發生={b.get('發生', '否')}·動帳=否）{原}：留著當資訊，不進帳")
    return True

def _常值(e, 字=None):
    from fractions import Fraction
    if not isinstance(e, dict):
        return None
    v = Fraction(0)
    for x, c in e.items():
        if x == 1:
            v += Fraction(c)
        elif 字 and x in 字:
            v += Fraction(c) * Fraction(str(字[x]))
        else:
            return None
    return v

def _實(x):
    x = str(x)
    return '外' if x in ('外', 'None', '') else '{' + x.lstrip('@') + '}'

def 句表列(w=None):
    w = w if w is not None else __import__('英文讀解')._末w[0]
    if w is None:
        return []
    B = getattr(w, '帳', None)
    字 = getattr(w, '字', None) or {}
    回 = []
    for 條 in getattr(w, '_網句', []):
        列, 好 = ([], True)
        for k in 條.get('新帳') or []:
            v0 = B.初.get(k) if B else None
            n = _常值(v0, 字)
            if n is None and isinstance(v0, dict) and (len(v0) == 1):
                (var, c), = v0.items()
                for i in 條.get('式') or []:
                    eq = w.eqs[i] if i < len(w.eqs) else {}
                    if isinstance(eq, dict) and var in eq:
                        其他 = _常值({x: k_ for x, k_ in eq.items() if x != var}, 字)
                        if 其他 is not None:
                            n = -其他 / eq[var] * c
                            break
            if n is None:
                if any((e.get('對方') == k[0] and e.get('物') == k[1] for e in 條.get('事') or [])):
                    列.append(f't0 量({_實(k[0])}, {_實(k[1])}, 0)        # 【預設】收的人起點沒說')
                elif not any((e.get('主') == k[0] and e.get('物') == k[1] for e in 條.get('事') or [])):
                    好 = False
                continue
            列.append(f't0 量({_實(k[0])}, {_實(k[1])}, {n})')
        for e in 條.get('事') or []:
            n = _常值(e.get('量'), 字)
            if n is None:
                好 = False
                break
            n = abs(n)
            主, 物, 類, 對 = (e.get('主'), e.get('物'), e.get('類'), e.get('對方'))
            if 對 or 類 == '取自':
                給, 收 = (主, 對) if 類 in ('-', '離') else (對, 主)
            elif 類 in ('+', '到'):
                給, 收 = ('外', 主)
            elif 類 in ('-', '離'):
                給, 收 = (主, '外')
            else:
                好 = False
                break
            列.append(f't+ 移轉({_實(給)} -> {_實(收)}, {_實(物)}, {n})')
        if 條.get('式') and (not 列):
            好 = False
        回.append({'句': 條['句'], '表列': 列 if 好 and 列 else None})
    return 回

def 網寫(w, 目):
    try:
        for 行 in 網回條(w, 目).split('\n'):
            w.寫('【網】' + 行)
    except Exception:
        pass

def 網回條(w=None, 目=None):
    E = __import__('英文讀解')
    w = w if w is not None else E._末w[0]
    if w is None:
        return '（沒有世界）'
    行 = []
    for 條 in getattr(w, '_網句', []):
        行.append(f"句：{條['句']}｜短句：{' ／ '.join(條.get('短') or []) or '—'}｜框架：{'、'.join(dict.fromkeys(條['框'])) or '—'}｜核心詞：{'；'.join(條['核']) or '—'}" + (f"｜式 #{條['式'][0]}～#{條['式'][-1]}" if 條['式'] else ''))
    for b in _未實現[0]:
        行.append(f"事件積木：{b['句']}｜發生={b.get('發生', '否')}｜動帳=否（{b['標']}）｜量 {'、'.join(b['量']) or '—'}｜不執行狀態變化（資訊保留，問「原本打算」時可用）" + (f"｜已實現後半：{b['後']}" if b['後'] else ''))
    for c in getattr(w, '_網候', []):
        行.append(f"候選：{c['說']}｜候 {'、'.join(c['候']) or '（無）'}｜" + (f"採用 {c['採']}" if c['採'] else '排除不了 → 這條讀法不收（交回嚴格讀法；都讀不出才拒）') + (f"（{c['因']}）" if c['因'] else ''))
    if 目 is not None:
        用, n = 網依(w, 目)
        句號 = []
        for 條 in getattr(w, '_網句', []):
            if set(條['式']) & set(用):
                句號.append(條['句'][:40])
        行.append(f"解：所求沿 {len(用)} 條線（式 {', '.join(('#' + str(i) for i in 用 if i < n))}" + ('＋積邊' if any((i >= n for i in 用)) else '') + '）；來自：' + '｜'.join(句號))
    if not hasattr(w, '帳'):
        return '\n'.join(行) or '（沒有帳）'
    B = w.帳
    名 = {}
    for k, e in B.初.items():
        v = _八變名(e)
        if v:
            名[v] = f'{k[0]}.{k[1]}@初'
    行.insert(0, '節點：' + '、'.join((f'{v}={n}' for v, n in 名.items())))
    return '\n'.join(行)

def _八變名(e):
    from 拆解第八步 import _八變名 as f
    return f(e)
