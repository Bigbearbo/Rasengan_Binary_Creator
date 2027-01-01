# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import 題文正規
from fractions import Fraction
from pathlib import Path
_MOD = Path(__file__).resolve().parent
_表檔 = _MOD / '英文階梯' / '概念表_分' / '世界事實.jsonl'
_快 = {}
_詞 = re.compile('\\s*(?:(\\d+(?:\\.\\d+)?(?:/\\d+)?)|([A-Za-z_一-鿿][A-Za-z_0-9一-鿿]*)|(\\*\\*|[-+*/^()=]))')

def _切(式):
    out, i = ([], 0)
    while i < len(式):
        if 式[i].isspace():
            i += 1
            continue
        m = _詞.match(式, i)
        if not m or m.end() == i:
            raise ValueError(f'等式看不懂：{式[i:i + 10]}')
        out.append(('數', Fraction(m.group(1))) if m.group(1) else ('名', m.group(2)) if m.group(2) else ('符', '^' if m.group(3) == '**' else m.group(3)))
        i = m.end()
    return out

def 讀式(式):
    詞們 = _切(式)
    i = [0]

    def 看():
        return 詞們[i[0]] if i[0] < len(詞們) else (None, None)

    def 吃():
        if i[0] >= len(詞們):
            raise ValueError(f'等式不完整：{式}')
        i[0] += 1
        return 詞們[i[0] - 1]

    def 和():
        a = 積()
        while 看() in (('符', '+'), ('符', '-')):
            op = 吃()[1]
            a = (op, a, 積())
        return a

    def 積():
        a = 冪()
        while 看() in (('符', '*'), ('符', '/')):
            op = 吃()[1]
            a = (op, a, 冪())
        return a

    def 冪():
        a = 元()
        if 看() == ('符', '^'):
            吃()
            return ('^', a, 冪())
        return a

    def 元():
        t = 吃() if i[0] < len(詞們) else (None, None)
        if t == ('符', '-'):
            return ('負', 元())
        if t == ('符', '('):
            a = 和()
            if 吃() != ('符', ')'):
                raise ValueError(f'括號不配：{式}')
            return a
        if t[0] == '數':
            return ('數', t[1])
        if t[0] == '名':
            return ('變', t[1])
        raise ValueError(f'等式不完整：{式}')
    左 = 和()
    if 看() != ('符', '='):
        raise ValueError(f'等式要有一個 =：{式}')
    吃()
    右 = 和()
    if i[0] != len(詞們):
        raise ValueError(f'等式多出東西：{式}')
    return ('=', 左, 右)

def 變們(樹):
    if 樹[0] == '變':
        return {樹[1]}
    if 樹[0] == '數':
        return set()
    return set().union(*(變們(c) for c in 樹[1:] if isinstance(c, tuple)))

def 載入(檔=None):
    檔 = Path(檔) if 檔 else _表檔
    if 檔 in _快:
        return _快[檔]
    out = []
    for 行 in 檔.read_text(encoding='utf-8').splitlines():
        if 行.strip():
            d = json.loads(行)
            d['樹'] = 讀式(d['式'])
            if 變們(d['樹']) != set(d['槽']):
                raise ValueError(f"世界事實「{d['名']}」的槽跟等式的名字對不上：{sorted(變們(d['樹']))} vs {sorted(d['槽'])}")
            out.append(d)
    _快[檔] = out
    return out

def _單(w):
    w = (w or '').lower().strip()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if w in ('loaves', 'halves', 'shelves', 'leaves', 'calves', 'wolves'):
        return w[:-3] + 'f'
    if w in ('busses', 'minibusses'):
        return w[:-3]
    if w.endswith(('ches', 'shes', 'xes', 'sses')) or w in ('buses', 'gases', 'bonuses', 'campuses', 'viruses', 'minibuses'):
        return w[:-2]
    if w.endswith('us') and _詞形單(w):
        return w
    import 每句出事實
    r = _單尾(w)
    return 每句出事實._幹(w) if r != w else r
_詞形快 = None

def _詞形單(w):
    global _詞形快
    if _詞形快 is None:
        try:
            _詞形快 = json.load(open(Path(__file__).resolve().parent / '知識庫' / '詞形庫.json', encoding='utf-8')).get('反查', {})
        except Exception:
            _詞形快 = {}
    return any((x[0] == 'n' and x[2] == '單' for x in _詞形快.get(w) or []))

def _單尾(w):
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w
_比字 = {'percent', '%', 'percentage'}
_時綱 = ('時間', '曆時間')

def 量綱(單位):
    if not 單位:
        return (None, None)
    if str(單位).lower() in _比字:
        return ('比', 'percent')
    m面 = re.fullmatch('(?i)(?:square|sq\\.?)\\s+([a-z]+)', str(單位).strip())
    if m面:
        g, u0 = 量綱(m面.group(1))
        return (f'{g}^2', f'square {u0}') if g and (not str(g).startswith('件:')) else (None, None)
    import 單位換算
    u = 單位換算.單位(單位) or 單位換算.單位(_單(單位))
    if u is not None:
        return (u.dim, u.english[0] if u.english else 單位)
    鍵 = _單(單位)
    if 鍵.endswith('ie') and len(鍵) > 4:
        鍵 = 鍵[:-2] + 'y'
    return (f'件:{鍵}', _單(單位))

def _基名(dim):
    import 單位換算
    for w in 單位換算.英文單位們():
        u = 單位換算.單位(w)
        if u is not None and u.dim == dim and (u.factor == 1):
            return u.english[0] if u.english else w
    return f'{dim}基本單位'

def _換算常識(單位):
    if not 單位:
        return (Fraction(1), '')
    if str(單位).lower() in _比字:
        return (Fraction(1, 100), '1 percent = 1/100')
    m面 = re.fullmatch('(?i)(?:square|sq\\.?)\\s+([a-z]+)', str(單位).strip())
    if m面:
        f, _ = _換算常識(m面.group(1))
        u0 = 量綱(m面.group(1))[1]
        return (f ** 2, f'1 square {u0} = {_印數(f ** 2)} square {_基名(量綱(m面.group(1))[0])}' if f != 1 else '')
    import 單位換算
    u = 單位換算.單位(單位) or 單位換算.單位(_單(單位))
    if u is None or u.factor == 1:
        return (Fraction(1), '')
    return (Fraction(u.factor), f'1 {(u.english[0] if u.english else 單位)} = {_印數(u.factor)} {_基名(u.dim)}')

def _多單位(讀者, 單位):
    import 單位換算
    m面 = re.fullmatch('(?i)(?:square|sq\\.?)\\s+([a-z]+)', str(單位).strip())
    g = 量綱(m面.group(1) if m面 else 單位)[0]
    文 = _題正規(getattr(讀者, '原文', '') or '')
    種 = set()
    縮 = {單位換算.數後單位(w) for w in re.findall('\\d\\s*([A-Za-z]+)\\b', 文)}
    for w in set(re.findall('[a-z]+', 文.lower())) | 縮:
        u = 單位換算.單位(w) or 單位換算.單位(_單(w))
        if u is not None and u.dim == g:
            種.add(u.canon)
    return len(種) > 1

def _k(讀者, 單位):
    f, 說 = _換算常識(單位)
    if f == 1:
        return None
    if str(單位).lower() not in _比字 and (not _多單位(讀者, 單位)):
        return None
    簿 = 讀者.簿
    表 = getattr(簿, '常識k', None)
    if 表 is None:
        表 = 簿.常識k = {}
    if 說 not in 表:
        名 = 簿.新量名('k')
        簿.量名[名] = f
        簿.量註[名] = f'常識：{說}（單位換算）'
        表[說] = 名
    return 表[說]

def _式(讀者, 值, 單位, 每們=()):
    v = Fraction(str(值))
    乘 = [k for k in [_k(讀者, 單位)] if k]
    除 = [k for w in 每們 for k in [_k(讀者, w)] if k]
    for k in list(乘):
        if k in 除:
            乘.remove(k)
            除.remove(k)
    式 = _印數(v)
    for k in 乘:
        式 += f'*{k}'
        v *= 讀者.簿.量名[k]
    for k in 除:
        式 += f'/{k}'
        v /= 讀者.簿.量名[k]
    return (式, v)

def _項式(讀者, 項):
    式, v = _式(讀者, 項['值'], 項.get('單位'), _每們(項))
    for p in 項.get('加') or []:
        s2, v2 = _式(讀者, p['值'], p.get('單位'), _每們(p))
        式, v = (f'{式}+{s2}', v + v2)
    return (式, v)

def _設(讀者, 名, 項, 量名表=None, 事實表=None):
    簿 = 讀者.簿
    式, v = _項式(讀者, 項)
    量名表 = 簿.量名 if 量名表 is None else 量名表
    事實表 = 簿.事實 if 事實表 is None else 事實表
    if not hasattr(簿, '量值'):
        簿.量值, 簿.量式 = ({}, {})
    簿.量值[名], 簿.量式[名] = (v, 式)
    if re.fullmatch('-?\\d+(?:/\\d+)?', 式):
        量名表[名] = v
    else:
        量名表[名] = None
        事實表.append(('加總', f'K.{名}', 0, 名, [式]))
    return v

def _知(簿, 名):
    v = 簿.量名.get(名)
    return v if v is not None else getattr(簿, '量值', {}).get(名)

def _率份(讀者, 式):
    return Fraction(式) if re.fullmatch('-?\\d+(?:/\\d+)?', 式) else 式

def _式值(簿, x):
    if not isinstance(x, str):
        return Fraction(x)
    v = None
    for 號, tok in enumerate(re.split('([*/])', x)):
        if 號 % 2:
            op = tok
            continue
        t = Fraction(tok) if re.fullmatch('-?\\d+(?:/\\d+)?', tok) else Fraction(_知(簿, tok))
        v = t if v is None else v * t if op == '*' else v / t
    return v

def _每們(項):
    w = 項.get('每')
    return [] if not w else [w] if isinstance(w, str) else list(w)

def _維(項):
    d = {}
    for w, e in [(項.get('單位'), 1)] + [(w, -1) for w in _每們(項)]:
        g = 量綱(w)[0]
        if g is None:
            continue
        d[g] = d.get(g, 0) + e
        if d[g] == 0:
            del d[g]
    return d

def _位(項):
    d = {}
    for w, e in [(項.get('單位'), 1)] + [(w, -1) for w in _每們(項)]:
        g, u = 量綱(w)
        if g is None:
            continue
        k = (g, u)
        d[k] = d.get(k, 0) + e
        if d[k] == 0:
            del d[k]
    return d

def _項綱(項):
    分子, 子名 = 量綱(項.get('單位'))
    分母, 母名 = 量綱(項.get('每')) if 項.get('每') else (None, None)
    return (分子, 子名, 分母, 母名)

def _槽綱(s):
    a, _, b = s.partition('/')
    return (a.strip(), b.strip() or None)

def _一致(綁, 變, 值):
    if not re.fullmatch('[A-Z]', 變):
        return 綁 if 變 == 值 else None
    if 變 in 綁 and 綁[變] != 值:
        return None
    return dict(綁, **{變: 值})

def 配槽(等式, 項們, 問):
    import itertools
    槽們 = list(等式['槽'])
    項們 = [_去中心語(等式, x) for x in 項們]
    問 = _去中心語(等式, 問)
    結果 = []
    問綱 = _項綱(問)
    候 = []
    for 問槽 in 槽們:
        綁0 = _配一(等式['槽'][問槽]['量綱'], 問綱, {})
        if 綁0 is None:
            continue
        剩槽 = [s for s in 槽們 if s != 問槽]
        for 排 in itertools.combinations(range(len(項們)), min(len(項們), len(剩槽))):
            for 槽排 in itertools.permutations(剩槽, len(排)):
                綁 = dict(綁0)
                單 = {問槽: 問綱[1] if 問綱[2] is None else f'{問綱[1]}/{問綱[3]}'}
                分 = _詞分(等式['槽'][問槽], 問)
                ok = True
                if not _必中(等式['槽'][問槽], 問):
                    continue
                for k, s in zip(排, 槽排):
                    if not _必中(等式['槽'][s], 項們[k]):
                        ok = False
                        break
                    綁 = _配一(等式['槽'][s]['量綱'], _項綱(項們[k]), 綁)
                    if 綁 is None:
                        ok = False
                        break
                    g = _項綱(項們[k])
                    單[s] = g[1] if g[2] is None else f'{g[1]}/{g[3]}'
                    分 += _詞分(等式['槽'][s], 項們[k])
                if not ok:
                    continue
                槽 = {s: None for s in 槽們}
                槽[問槽] = '問'
                for k, s in zip(排, 槽排):
                    槽[s] = k
                結果.append({'槽': 槽, '綁': 綁, '單位': 單, '分': 分, '用': set(排)})
    全用 = [r for r in 結果 if len(r['用']) == len(項們)]
    return 全用 or 結果

def _配一(槽綱式, 項綱, 綁):
    a, b = _槽綱(槽綱式)
    分子, _, 分母, _ = 項綱
    if 分子 is None:
        return None
    if a.endswith('^2'):
        if not str(分子).endswith('^2') or b is not None or 分母 is not None:
            return None
        return _一致(綁, a[:-2], str(分子)[:-2])
    if str(分子).endswith('^2'):
        return None
    if (b is None) != (分母 is None):
        return None
    綁 = _一致(綁, a, 分子)
    if 綁 is None:
        return None
    if b is not None:
        綁 = _一致(綁, b, 分母)
    return 綁

def _去中心語(等式, 項):
    詞 = list(項.get('詞') or [])
    if len(詞) < 2:
        return 項
    中 = [{s for s, d in 等式['槽'].items() if w.lower() in (d.get('必詞') or [])} for w in 詞]
    去 = {i + 1 for i in range(len(詞) - 1) if 中[i] and 中[i + 1] and (not 中[i] & 中[i + 1])}
    if not 去:
        return 項
    return dict(項, 詞=[w for i, w in enumerate(詞) if i not in 去])
_前後字 = re.compile('\\b(before|after) (?:(?:a|an|the|this|that|its|any) )?(?:\\$?\\d[\\d.,]*(?: ?%| percent| dollars?|-dollar)? )?(?:(?:store|sale|price|sales) )?(discount|markdown|reduction|tax|taxes|tip)\\b', re.I)

def _前後位(句: str) -> dict:
    位 = {}
    for m in _前後字.finditer(句 or ''):
        事 = {'markdown': 'discount', 'reduction': 'discount', 'taxes': 'tax'}.get(m[2].lower(), m[2].lower())
        位.setdefault(事, set()).add('前' if m[1].lower() == 'before' else '後')
    return {k: next(iter(v)) for k, v in 位.items() if len(v) == 1}
_問價句 = re.compile('(?:what (?P<時1>is|was|will be) (?:the|its) (?:(?P<修>final|sale|new|discounted|reduced|original|regular|usual|normal|full) )?(?:price|cost)(?: of the (?P<物1>[a-z]+))?|how much (?P<時2>does|did|will) (?:it|the (?P<物2>[a-z]+)) (?P<原>originally )?cost)(?P<尾>(?: now| originally| (?:before|after) [a-z0-9% ]+)?)\\?', re.I)

def _問價位(問: str):
    m = _問價句.fullmatch(問.strip())
    if not m:
        return None
    尾, 修 = (m['尾'].strip().lower(), (m['修'] or '').lower())
    if 尾.startswith(('before', 'after')):
        位 = _前後位(問).get('discount')
        return 位 if not 修 or 位 == ('前' if 修 in ('original', 'regular', 'usual', 'normal', 'full') else '後') else None
    if 修 in ('original', 'regular', 'usual', 'normal', 'full') or m['原'] or 尾 == 'originally':
        return '前'
    return '後' if 修 or 尾 == 'now' or (m['時1'] or m['時2']).lower() in ('is', 'does', 'will', 'will be') else None

def _價的位(句: str, 值):
    數 = [m for m in re.finditer('(?<![\\d.,])\\d[\\d,]*(?:\\.\\d+)?(?! ?%| percent)(?![\\d.,]*\\d| ?%| percent)', 句)]
    if len(數) != 1 or Fraction(數[0][0].replace(',', '')) != Fraction(str(值)):
        return {}
    for m in _前後字.finditer(句):
        if m.end() <= 數[0].start() and re.search('\\b(?:on|that|which|of)\\b', 句[m.end():數[0].start()].split(',')[0]):
            return {}
    return _前後位(句)

def 價的兩邊(題: str):
    句們 = 題文正規.切句(題 or '')
    if len(句們) != 2 or len(re.findall('\\d ?(?:%|percent)', 題)) != 1:
        return None
    數 = [x.replace(',', '') for x in re.findall('(?<![\\d.,])\\d[\\d,]*(?:\\.\\d+)?(?![\\d.,]*\\d| ?%| percent)', ' '.join(句們))]
    問位 = _問價位(句們[-1])
    m = 問位 and _問價句.fullmatch(句們[-1].strip())
    物 = m and (m['物1'] or m['物2'])
    價句 = next((x for x in 句們[:-1] if _價的位(x, 數[0])), '') if 數 else ''
    主段 = re.split('\\b(?:next to|near|beside|with|in|on|from|under|behind|by)\\b', 價句)[0]
    if not 問位 or len(數) != 1 or (物 and (not re.search(f'\\b{物}\\b', 主段, re.I))):
        return None
    給 = {w for s in 句們[:-1] if (w := _價的位(s, 數[0]).get('discount'))}
    return (Fraction(數[0]), next(iter(給)), 問位) if len(給) == 1 else None

def 問旁邊的東西(題: str) -> bool:
    句們 = 題文正規.切句(題 or '')
    m = _問價句.fullmatch(句們[-1].strip()) if len(句們) > 1 else None
    物 = m and (m['物1'] or m['物2'])
    價句們 = [x for x in 句們[:-1] if 物 and re.search(f'\\b{物}\\b', x, re.I)]
    return bool(物 and 價句們) and all((re.match(f'(?:After [^,]*, )?(?:A|An|The|One) (?:[a-z]+ )?[a-z]+ (?:next to|near|beside|under|behind|by) (?:a|an|the) (?:[a-z]+ )?{物}\\b', x, re.I) for x in 價句們))

def 沒說是哪邊的價(題: str) -> bool:
    句們 = 題文正規.切句(題 or '')
    if len(句們) != 3 or _問價位(句們[-1]) != '前':
        return False
    價, 折 = 句們[:2]
    return bool(re.search('\\bdiscount\\b', 折) and re.search('\\d ?(?:%|percent)', 折) and (not re.search('\\d ?(?:%|percent)|\\b(?:now|sale|after|before|original|originally|regular|usually|normally|discounted|sold)\\b', 價, re.I)) and re.search('\\bcosts?\\b|\\bprice\\b', 價) and (not re.search('\\b(?:now|after|before)\\b', 折, re.I)))

def _必中(槽, 項):
    if 槽.get('向') and 項.get('向') and (項.get('主類') == '人') and (槽['向'] != 項['向']):
        return False
    if any((項['位'].get(事, 槽.get('位')) != 槽.get('位') for 事 in 槽.get('位詞') or [] if 項.get('位'))):
        return False
    必 = 槽.get('必詞')
    字 = ' ' + ' '.join(項.get('詞') or []).lower() + ' '
    if any((f' {w} ' in 字 for w in 槽.get('禁詞') or [])):
        return False
    if not 必 or any(((項.get('位') or {}).get(事) == 槽.get('位') for 事 in 槽.get('位詞') or [])):
        return True
    return any((f' {w} ' in 字 for w in 必))

def _詞分(槽, 項):
    字 = ' '.join(項.get('詞') or []).lower()
    return sum((1 for w in 槽.get('詞') or [] if w in 字))

def 編譯(等式, 名, 前綴=''):
    行們, 新 = ([], [])

    def 開(樹):
        k = 樹[0]
        if k == '變':
            return 名[樹[1]]
        if k == '數':
            v = f'{前綴}k{len(新) + 1}'
            新.append((v, 樹[1]))
            return v
        if k == '負':
            raise ValueError('世界事實等式暫不收單元負號')
        a, b = (開(樹[1]), 開(樹[2]))
        t = f'{前綴}t{len(新) + 1}'
        新.append((t, None))
        if k == '*':
            行們.append(f't0 比較({t}, {a}, 物1, 倍 {b})')
        elif k == '/':
            行們.append(f't0 比較({a}, {t}, 物1, 倍 {b})')
        elif k == '+':
            行們.append(f't0 加總({t}, {a}, {b})')
        elif k == '-':
            行們.append(f't0 加總({a}, {t}, {b})')
        elif k == '^':
            if 樹[2] != ('數', Fraction(2)):
                raise ValueError('世界事實等式暫只收平方')
            行們.append(f't0 比較({t}, {a}, 物1, 倍 {a})')
        return t
    _, 左, 右 = 等式['樹']
    if 左[0] == '變' and 右[0] in '*/+-^':
        a, b = (開(右[1]), 開(右[2]))
        L = 名[左[1]]
        k = 右[0]
        if k == '*':
            行們.append(f't0 比較({L}, {a}, 物1, 倍 {b})')
        elif k == '/':
            行們.append(f't0 比較({a}, {L}, 物1, 倍 {b})')
        elif k == '+':
            行們.append(f't0 加總({L}, {a}, {b})')
        elif k == '-':
            行們.append(f't0 加總({a}, {L}, {b})')
        else:
            行們.append(f't0 比較({L}, {a}, 物1, 倍 {a})')
    else:
        l, r = (開(左), 開(右))
        行們.append(f't0 比較({l}, {r}, 物1, 倍 1)')
    return (行們, 新)

def _範圍(式, x):
    if (式 or '').startswith('整'):
        if Fraction(x).denominator != 1:
            return False
        式 = 式[1:]
    m = re.fullmatch('\\s*(>=|>|<=|<)\\s*(-?\\d+(?:\\.\\d+)?)\\s*', 式 or '')
    if not m:
        return True
    v = Fraction(m.group(2))
    return {'>=': x >= v, '>': x > v, '<=': x <= v, '<': x < v}[m.group(1)]

def _印數(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f'{x.numerator}/{x.denominator}'
_每字 = '(?:per|every|each|an|a|/)'
_停字 = {'the', 'a', 'an', 'of', 'his', 'her', 'their', 'its', 'my', 'your', 'our', 'this', 'that', 'these', 'those', 'same', 'total', 'some', 'and', 'or', 'to', 'for', 'at', 'in', 'on', 'with', 'by', 'from', 'into', 'each', 'every', 'per', 'one', 'single', 'identical', 'steady', 'constant', 'full', 'whole', 'more', 'than', 'is', 'are', 'was', 'were', 'be', 'it', 'he', 'she', 'they', 'how', 'many', 'much', 'what'}
_形容 = {'brass', 'red', 'blue', 'green', 'small', 'large', 'big', 'new', 'old', 'dried', 'velvet', 'fresh', 'full', 'empty', 'extra', 'identical', 'colored', 'plastic', 'wooden', 'glass', 'paper', 'sewing', 'printing', 'bottling', 'packaging', 'toy', 'garden', 'delivery', 'round'}

def _名詞(字們):
    i = 0
    while i < len(字們) and 字們[i].lower() in _形容:
        i += 1
    if i >= len(字們):
        return (None, 0)
    if i == 0:
        import 單位換算
        原 = 字們[0].strip('.,;:?!')
        全 = 單位換算.數後單位(原)
        if 全 != 原:
            return (全, 1)
    w = 字們[i].lower().strip('.,;:?!')
    if w in ('square', 'sq') and i + 1 < len(字們):
        w2 = 字們[i + 1].lower().strip('.,;:?!')
        if 量綱(f'square {w2}')[0]:
            return (f'square {w2}', i + 2)
    if not re.fullmatch('[a-z]+', w) or w in _停字 or w in ('square', 'cubic'):
        return (None, 0)
    if not _表單位(w) and i + 1 < len(字們) and (字們[i + 1].lower().strip('.,;:?!') not in ('of',)) and re.fullmatch('[a-z]+', 字們[i + 1].lower().strip('.,;:?!') or '-') and (字們[i + 1].lower().strip('.,;:?!') not in _停字) and (not _表單位(字們[i + 1].lower().strip('.,;:?!'))) and (not re.search('[.,;:?!]$', 字們[i])) and (not w.endswith('s')) and 字們[i + 1].lower().strip('.,;:?!').endswith('s'):
        return (_單(字們[i + 1].lower().strip('.,;:?!')) and 字們[i + 1].lower().strip('.,;:?!'), i + 2)
    return (w, i + 1)
_動每 = {'holding', 'holds', 'containing', 'contains', 'with', 'having', 'has', 'weighing', 'weighs', 'costing', 'costs', 'priced', 'filled', 'carrying', 'packed'}

def _每主(句):
    m = re.search('(?i)\\b(?:each|every|a single|one single|one)\\s+([a-z-]+(?:\\s+[a-z-]+){0,2})', 句)
    if not m:
        return None
    字 = m.group(1).lower().split()
    while len(字) > 1 and 字[0] in _形容:
        字 = 字[1:]
    w = 字[0]
    if w in _停字 or _表單位(w) or w in ('of',):
        return None
    return (w, m.start())

def _表單位(w):
    import 單位換算
    w = (w or '').lower()
    return 單位換算.單位(w) is not None or 單位換算.單位(_單(w)) is not None

def _修飾單位(q):

    def 單(u):
        return _表單位(u)
    q = re.sub('(?i)\\b(\\d+(?:\\.\\d+)?) (\\d+(?:\\.\\d+)?)-([a-z]+) ([a-z]+)\\b', lambda m: f'{m.group(1)} {m.group(4)} {m.group(2)} {m.group(3)} per {_單(m.group(4))}' if 單(m.group(3)) else m.group(0), q)
    q = re.sub('(?i)\\b(\\d+(?:\\.\\d+)?) ([a-z]+) of (\\d+(?:\\.\\d+)?)-([a-z]+) ([a-z]+)\\b', lambda m: f'{m.group(1)} {m.group(2)} of {m.group(5)} {m.group(3)} {m.group(4)} per {_單(m.group(2))}' if 單(m.group(4)) else m.group(0), q)
    q = re.sub('(?i)\\b(an?) (\\d+(?:\\.\\d+)?)-([a-z]+) ((?:[a-z]+ )?[a-z]+)\\b', lambda m: f'{m.group(1)} {m.group(4)} for {m.group(2)} {m.group(3)}' if 單(m.group(3)) and (not re.search('\\b(?:bill|note)\\b', m.group(4))) else m.group(0), q)
    return q

def _並列容器句(讀者, 句) -> bool:
    m = re.match('(?i)^\\s*(?:a|an|one) ([a-z]+) (?:holds|contains|can hold) \\d+(?:\\.\\d+)? ([A-Za-z]+)\\b', 句)
    if not m or _表單位(m.group(1)):
        return False
    import 單位換算
    u = 單位換算.數後單位(m.group(2))
    if not _表單位(u) or str(量綱(u)[0] or '').startswith('件:'):
        return False
    return bool(re.search('(?i)\\b(?:another|the other) ' + re.escape(m.group(1)) + '\\b', getattr(讀者, '原文', '') or ''))

def _複合時長(片段):
    項們 = _句項(片段)
    return bool(項們 and 項們[0].get('加'))

def _題正規(q, 容量=True):
    try:
        import 吸附
        q = 吸附._數詞轉(q)
    except Exception:
        pass
    q = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', q)
    q = re.sub('\\$\\s?(\\d+(?:\\.\\d+)?)', '\\1 dollars', q)
    q = re.sub('(?i)\\bhalf an hour\\b', '0.5 hours', q)
    q = re.sub('(?i)\\bin (?:one|1|a single) (hour|minute|second|day|week)\\b', lambda m: m.group() if _複合時長(q[m.start():]) else 'per ' + m.group(1), q)
    q = re.sub('(?i)\\b(\\d+(?:\\.\\d+)?) ([a-z]+) (?:on|in|inside|aboard) (?:each|every) ([a-z]+)\\b', '\\1 \\2 per \\3', q)
    q = _修飾單位(q)
    q = re.sub('(?i)^(\\s*)(?:a|an|one) ([a-z]+) (?:holds|contains|can hold|fits|seats|carries|can carry) (\\d+(?:\\.\\d+)?) ([a-z]+)\\b(?=[^\\d]*$)', lambda m: f'{m.group(1)}{m.group(3)} {m.group(4)} per {m.group(2)}' if not _表單位(m.group(2)) and 容量 else m.group(0), q)
    q = re.sub('(?i)\\b(\\d+(?:\\.\\d+)?) (seconds?|minutes?|hours?|days?) to [a-z]+ (?:an?|one|each) ([a-z]+)\\b', '\\1 \\2 per \\3', q)
    q = re.sub('(?i)\\b(?:a|an|one|each) ([a-z]+) of ((?:[a-z]+ ){0,2}?[a-z]+) (?:costs?|is|sells? for|is priced at) (\\d+(?:\\.\\d+)?) (dollars?|cents?)\\b', lambda m: f'{m.group(2)} {m.group(3)} {m.group(4)} per {m.group(1)}', q)
    q = re.sub('(?i)\\b(\\d+) (\\d+(?:\\.\\d+)?) dollars?(?:-dollar)? (bills?|notes?)\\b', lambda m: f'{m.group(1)} {_單(m.group(3))}s at {m.group(2)} dollars per {_單(m.group(3))}', q)
    q = re.sub('(?i)((?:,|\\band)\\s+|^\\s*(?=1 ))(1|one|a|an) ([a-z]+) at (\\d+(?:\\.\\d+)?) dollars\\b(?!\\s+(?:per|each|apiece))', lambda m: f'{m.group(1)}{m.group(2)} {m.group(3)} at {m.group(4)} dollars per {_單(m.group(3))}', q)
    q = re.sub('(?i)\\b(?:every|each) one\\s+(?:at|for)\\s+(\\d+(?:\\.\\d+)?)\\s+(dollars?|cents?)\\b(?!\\s+(?:each|apiece|per))', 'at \\1 \\2 each', q)
    q = re.sub('(?i)\\b([a-z]+s)\\s+(?:(?:that|which)\\s+)?(?:at|for|cost|costs|are|sell for|sells for|is priced at|are priced at)\\s+(\\d+(?:\\.\\d+)?)\\s+(dollars?|cents?)\\s+(?:each|apiece|a piece)\\b', lambda m: m.group(0) if _表單位(m.group(1)) else f'{m.group(1)} at {m.group(2)} {m.group(3)} per {_單(m.group(1))}' if re.search('\\d\\s+(?:[a-z]+\\s+){0,2}$', q[:m.start()], re.I) else f'{m.group(2)} {m.group(3)} per {_單(m.group(1))}', q)
    q = re.sub('(?i)\\b(into|in)\\s+(?:equal\\s+|even\\s+|same-size\\s+)?([a-z]+s)\\s+of\\s+(\\d+(?:\\.\\d+)?)\\s+([a-z]+)(?:\\s+(?:each|apiece))?\\b', lambda m: f'{m.group(1)} {m.group(3)} {m.group(4)} per {_單(m.group(2))}' if not _表單位(m.group(4)) else m.group(0), q)
    q = re.sub('(?i)\\b([a-z]+s)\\s+(?:that|which)\\s+(?:can\\s+)?(?:hold|fit|seat|carry|contain)s?\\s+(\\d+(?:\\.\\d+)?)\\s+([a-z]+)(?:\\s+(?:each|apiece|at most|maximum))?\\b', lambda m: f'{m.group(2)} {m.group(3)} per {_單(m.group(1))}', q)
    q = re.sub('(?i)\\b([a-z]+s)\\s+(?:holding|containing|carrying|seating|fitting)\\s+(\\d+(?:\\.\\d+)?)\\s+([a-z]+)(?:\\s+(?:each|apiece|at most|maximum))?\\b', lambda m: f'{m.group(2)} {m.group(3)} per {_單(m.group(1))}', q)
    q = re.sub('(?i)\\b([a-z]+s)\\s+(?:that|which)\\s+(?:can\\s+|each\\s+)?[a-z]+\\s+(\\d+(?:\\.\\d+)?)\\s+([a-z]+)\\s+(?:each|apiece)\\b', lambda m: f'{m.group(2)} {m.group(3)} per {_單(m.group(1))}' if not _表單位(m.group(3)) else m.group(0), q)
    return q

def _句項(句, 是問句=False, 前項們=()):
    項們 = []
    每主 = _每主(句)
    數位 = [(m.start(), m.end()) for m in re.finditer('(?<![\\w./])(\\d+(?:\\.\\d+)?(?:/\\d+)?)(?![\\w.:/])', 句)]
    for m in re.finditer('(?<![\\w./])(\\d+(?:\\.\\d+)?(?:/\\d+)?)(?![\\w.:/])', 句):
        if 是問句 and re.search('(?i)\\bhow many\\s*$', 句[:m.start()]):
            continue
        if 是問句 and m.group(1) == '1' and re.search('(?i)\\b(?:of|does|do|did|will|can|for)\\s*$', 句[:m.start()]):
            continue
        後 = 句[m.end():].split()
        if 句[m.end():m.end() + 1] == '%':
            單, 用 = ('percent', 1 if 後 and 後[0] == '%' else 0)
            後 = 句[m.end() + 1:].split()
        else:
            單, 用 = _名詞(後)
        if 單 is None:
            return None
        剩 = ' '.join(後[用:])
        mm = None if 用 and re.search('[,;:]$', 後[用 - 1]) else re.match(f'(?i)^(?:of [a-z]+\\s+|in\\s+)?({_每字})\\s+(?:single\\s+)?([a-z]+)\\b', 剩)
        if mm and mm.group(1).lower() in ('a', 'an'):
            if not _表單位(mm.group(2)):
                mm = None
        if 句[m.end():m.end() + 1] == '%' or re.match('(?i)\\s*percent\\b', 句[m.end():]):
            單 = 'percent'
        前界 = max([e for a0, e in 數位 if e <= m.start()] or [0])
        後界 = min([a0 for a0, e in 數位 if a0 >= m.end()] or [len(句)])
        前段 = 句[前界:m.start()].lower()
        if 前界 and re.search('\\b(?:and|but|while|,)\\b|,', 前段):
            前段 = re.split('\\band\\b|\\bbut\\b|\\bwhile\\b|,', 前段)[-1]
        前字 = re.findall("[a-z']+", 前段)[-8:]
        後段 = 句[m.end():後界].lower()
        if 後界 < len(句):
            後段 = re.split('\\band\\b|\\bbut\\b|\\bwhile\\b|,', 後段)[0]
        後字 = re.findall("[a-z']+", 後段)[:4]
        if 是問句 and any((x['值'] == Fraction(m.group(1)) and _單(x['單位']) == _單(單) for x in list(前項們) + 項們)):
            continue
        項 = {'值': Fraction(m.group(1)), '單位': 單, '文': 句[max(0, m.start() - 20):m.end() + 40], '詞': 前字 + 後字, '起': m.start()}
        每們 = []
        if mm and mm.group(2).lower() not in _停字:
            每們.append(mm.group(2).lower())
        前每 = None
        if re.match('(?i)^(?:each|apiece)\\b\\s*(?:[.,;!?]|$)', 剩.strip()) or (每主 and 每主[0] in _動每 and (每主[1] < m.start())):
            前項 = [x for x in 項們 if not x.get('每') and x['起'] < m.start()]
            if 前項 and _單(前項[-1]['單位']) != _單(單):
                前每 = _單(前項[-1]['單位'])
            else:
                return None
        if 前每:
            每們.append(前每)
        elif 每主 and 每主[1] < m.start() and (每主[0] not in _動每) and (_單(每主[0]) not in {_單(x) for x in 每們}) and (_單(每主[0]) != _單(單)):
            每們.append(每主[0])
        if 每們:
            項['每'] = 每們 if len(每們) > 1 else 每們[0]
        項們.append(項)
    return _併時長(句, 項們)

def _併時長(句, 項們):
    out = []
    for x in 項們:
        前 = out[-1] if out else None
        if 前 and (not 前.get('每')) and (not x.get('每')) and (量綱(前['單位'])[0] in _時綱) and (量綱(x['單位'])[0] == 量綱(前['單位'])[0]) and (_單(前['單位']) != _單(x['單位'])) and re.fullmatch('(?i)\\s*[a-z]+\\s*,?\\s*and\\s*', 句[前['起']:x['起']].split(None, 1)[1] if len(句[前['起']:x['起']].split(None, 1)) > 1 else ''):
            前.setdefault('加', []).append(x)
            continue
        out.append(x)
    return out

def _命令問(s):
    import 問句讀法
    詞們 = 問句讀法.載().get('命令詞') or []
    return bool(詞們) and bool(re.match('\\s*(?:' + '|'.join(map(re.escape, 詞們)) + ')\\b', s))

def _剩問形容() -> set:
    import 問句讀法
    return set((問句讀法.載().get('異主詞動帳') or {}).get('剩問形容') or [])

def _讀問(問句, q):
    s = 問句.lower()
    剩 = bool(re.search('\\b(?:still|left|remain\\w*|change|get back|got back|gets back|receive back)\\b', s))
    s = re.sub('\\d+(?:\\.\\d+)? (?:[a-z]+ ){0,2}?(?:per|every|each|an?) [a-z]+', ' ', s)
    m = re.search('\\bin ([a-z]+(?: [a-z]+)?) per ([a-z]+)\\b', s) or re.search('\\bhow many ((?:[a-z]+ )?[a-z]+) per ([a-z]+)\\b', s)
    if m:
        單 = m.group(1).split()[-1]
        每 = [m.group(2)]
    else:
        m = re.search('\\bhow many (?:more |fewer )?([a-z]+)(?: ([a-z]+))?\\b', s)
        單 = None
        if m:
            一, 二 = (m.group(1), m.group(2))
            if 一 in ('square', 'sq') and 二:
                一, 二 = (f'square {二}', None)
            動 = _停字 | {'does', 'did', 'do', 'will', 'can', 'must', 'could', 'would', 'should', 'pass', 'fill', 'get', 'make'}
            if (一 in _形容 or (剩 and 一 in _剩問形容())) and 二 and (二 not in 動):
                單 = 二
            elif 一 not in _停字:
                單 = 一
        每 = []
        mi = re.search('\\bin (?!all\\b|total\\b|cash\\b)((?:square |sq )?[a-z]+)\\b(?! per)', s)
        if 單 is None and mi and (mi.group(1) not in _停字):
            單 = mi.group(1)
        if 單 is None and (re.search('\\b(?:how much|what)\\b', s) or _命令問(s)) and re.search('\\b(?:cost|pay|paid|earn|earned|spend|spent|money|price|charge|change|back|save|saved|tip|tax|bill|discount|dollars?|' + '|'.join(map(re.escape, _損益問詞())) + ')\\b', s):
            單 = 'dollars'
        if 單 is None and re.search('\\bhow much (?:more )?(?:does|do|did|will) [a-z]+ (?:still )?need\\b', s):
            單 = 'dollars'
        if 單 is None and mi:
            單 = mi.group(1)
        if re.search('\\bhourly\\b', s):
            每 = ['hour']
        mo = re.search('\\b(?:price|cost) of (?:one|1|each|a|a single) ([a-z]+)\\b', s) or re.search('\\bper ([a-z]+)\\b', s)
        if mo and mo.group(1) not in _停字:
            每 = 每 + [mo.group(1)]
        elif (me := re.search('\\b(?:each|every) ([a-z]+)\\s*\\??$', s)) and 量綱(me.group(1))[0] in _時綱:
            每 = 每 + [me.group(1)]
    mone = re.search('\\b(?:does|do|did|will|can) (?:one|1|a single|each) ([a-z-]+(?: [a-z-]+)?)\\b', s)
    if mone:
        字 = mone.group(1).split()
        w = 字[1] if len(字) > 1 and 字[0] in _形容 else 字[0]
        if w not in 每:
            每.append(w)
    if re.search('\\b(?:what|which) percent|\\bhow many percent|\\bpercentage\\b', s):
        單 = 'percent'
    if not 單:
        return None
    return {'單位': 單, '每': (每 if len(每) > 1 else 每[0]) if 每 else None, '詞': re.findall("[a-z']+", s), '剩': 剩}

def _錢單位混問(讀者, 問句):
    s = _題正規(問句)
    問 = _讀問(s, s)
    if not 問 or 量綱(問.get('單位'))[0] != '美元貨幣':
        return None
    if any((量綱(w)[0] == '美元貨幣' for w in re.findall('(?i)\\b(?:in|how many|how much in) ([a-z]+)\\b', s))):
        return None
    單們 = {量綱(w)[1] for w in re.findall('[a-z]+', _題正規(讀者.原文 or '').lower()) if 量綱(w)[0] == '美元貨幣'}
    if len(單們) >= 2:
        return f"【錢單位混用】錢單位混用、問句沒寫單位（題目有 {'、'.join(sorted(單們))}）"
    return None

def _率狀(讀者):
    if not hasattr(讀者, '率量'):
        讀者.率量 = []
    return 讀者.率量

def _綱同(a, b):
    return bool(a and b and (量綱(a)[0] == 量綱(b)[0]))

def _項綱同(x, 單位, 每):
    xm, ym = (_每們(x), [每] if 每 else [])
    return _綱同(x.get('單位'), 單位) and len(xm) == len(ym) and all((_綱同(a, b) for a, b in zip(xm, ym)))

def _開量(讀者, 前, 單位, 每=None, 值=None, 項=None):
    簿 = 讀者.簿
    名 = 簿.新量名(前)
    讀者.未接 = getattr(讀者, '未接', set()) | {名}
    if 項 is not None:
        _設(讀者, 名, 項)
    else:
        簿.量名[名] = 值
    _率狀(讀者).append({'名': 名, '單位': 單位, '每': 每, '知': 值 is not None or 項 is not None, '詞': list((項 or {}).get('詞') or []), 't': getattr(讀者, 't', None), **(_頭飾(項) if 項 is not None and (not 每) else {})})
    return 名

def _末量句(詞):
    表 = _並列表().get('末量詞') or {}
    繫 = set(_並列表().get('繫動詞') or [])
    隔 = set(表.get('隔') or [])
    詞 = [str(w).lower() for w in 詞 or []]
    尾 = [w for w in 詞 if w not in ('now', 'today')]
    if 詞[:1] == ['there'] and 尾[-1:] and (尾[-1] in (表.get('繫後') or [])):
        return True
    for i, w in enumerate(詞[:4]):
        if w in (表.get('動') or []):
            return True
        if w in 繫:
            j = i + 1
            while j < len(詞) and 詞[j] in 隔:
                j += 1
            return j < len(詞) and 詞[j] in (表.get('繫後') or [])
    return False

def 末量接帳(讀者):
    簿 = 讀者.簿
    未 = set(getattr(讀者, '未接', set()) or ())
    for d in list(_率狀(讀者)):
        名 = d['名']
        if 名 not in 未 or not (d.get('散') and d['知']) or d.get('每') or d.get('主') or d.get('向') or (d.get('t') is None):
            continue
        if not _末量句(d.get('詞')):
            continue
        物號 = 簿.物.get(讀者.物名(d['單位']))
        if 物號 is None:
            continue
        持 = {f[3] for f in 簿.事實 if f[0] == '量' and f[4] == 物號} | {x for f in 簿.事實 if f[0] == '移轉' and f[5] == 物號 for x in (f[3], f[4]) if x not in ('外', '*')}
        if len(持) > 1:
            持 = {f[3] for f in 簿.事實 if f[0] == '量' and f[4] == 物號 and (f[3] not in ('外', '*')) and isinstance(f[5], (int, Fraction)) and (not isinstance(f[5], bool))}
        if len(持) != 1:
            continue
        簿.事實.append(('量', f'W末.{名}', d['t'], next(iter(持)), 物號, 名))
        d['散'] = False
        未.discard(名)
    讀者.未接 = 未

def _並列表():
    import 問句讀法
    return 問句讀法.載().get('並列散量') or {}

def _頭飾(項):
    表 = _並列表()
    詞 = [w.lower() for w in 項.get('詞') or []]
    u = str(項.get('單位') or '').lower()
    if not 詞 or not u:
        return {}
    if str(量綱(u)[0] or '').startswith('件:') or (詞[0] == 'there' and u in 詞):
        if u not in 詞:
            return {}
        k = 詞.index(u)
        飾 = []
        for w in reversed(詞[:k]):
            if w in 表.get('存在詞', []):
                break
            飾.insert(0, w)
        return {'頭': _單(u), '飾': 飾}
    v = next((k for k, w in enumerate(詞) if w in 表.get('繫動詞', [])), None)
    if not v:
        return {}
    return {'頭': _單(詞[v - 1]), '飾': 詞[:v - 1]}

def _各人時段可開(讀者, 散們, 主, x):
    if not 主 or 量綱(x['單位'])[0] != '時間' or x.get('每'):
        return False
    名單 = {d['名']: d for d in _率狀(讀者)}
    率主 = [(名單.get(f[3]) or {}).get('主文') for f in 讀者.簿.事實 if f[0] == '率']
    人們 = [主.lower()] + [str(d.get('主') or '').lower() for d in 散們]
    return all((d.get('主') and 量綱(d['單位'])[0] == '時間' for d in 散們)) and len(set(人們)) == len(人們) and all((率主.count(p) == 1 for p in 人們))

def _並列可開(讀者, 散們, x):
    表 = _並列表()
    if 量綱(x['單位'])[0] in ('美元貨幣', '比'):
        return False
    b = _頭飾(x)
    開 = bool(set(b.get('飾') or []) & set(表.get('開頭詞', [])))
    一們 = [d for d in 散們 if str(量綱(d['單位'])[0]).startswith('件:') and _單(d['單位']) == b.get('頭') and (_知(讀者.簿, d['名']) == 1)]
    if 開 and len(散們) == 2 and (len(一們) == 1) and (len(_率狀(讀者)) == 2):
        a = next((d for d in 散們 if d is not 一們[0]))
        if a.get('頭') != b.get('頭') or not _綱同(a['單位'], x['單位']) or a.get('主'):
            return False
        d1 = 一們[0]
        for c in 讀者.簿.數格.values():
            if c.get('格') == d1['名']:
                c['格'], c['角色'] = (a['名'], (c.get('角色') or '') + '（One 的一，限定詞）')
        讀者.率量 = [d for d in _率狀(讀者) if d is not d1]
        讀者.簿.量名.pop(d1['名'], None)
        讀者.未接 = getattr(讀者, '未接', set()) - {d1['名']}
        return True
    import 每句出事實 as _M
    序 = next((_M._序數值(w) for w in b.get('飾') or [] if _M._序數值(w)), None)
    if 序 and 序 >= 2 and b.get('頭') and (len(散們) == 序 - 1) and (len(_率狀(讀者)) == len(散們)) and all((d.get('頭') == b['頭'] and _綱同(d['單位'], x['單位']) and (not d.get('主')) for d in 散們)):
        return True
    if len(散們) != 1 or len(_率狀(讀者)) != 1 or (not _綱同(散們[0]['單位'], x['單位'])) or 散們[0].get('主'):
        return False
    a = 散們[0]
    if not a.get('頭') or a.get('頭') != b.get('頭'):
        return False
    限 = set(表.get('限定詞', []))
    if 開:
        return True
    fa, fb = ([w for w in a.get('飾', []) if w not in 限], [w for w in b['飾'] if w not in 限])
    return bool(fa and fb and (fa != fb))

def _並列比差(讀者, 句號, ID, x, 數):
    表 = _並列表().get('比較差詞') or {}
    詞 = [w.lower() for w in x.get('詞') or []]
    u = str(x.get('單位') or '').lower()
    文 = str(x.get('文') or '')
    m = re.match('\\d[\\d,./]*\\s*([a-z]+)\\s+([a-z]+)\\b(.*)', 文[x['起']:] if isinstance(x.get('起'), int) else '', re.I)
    if not m or not u or m.group(2).lower() not in 表.get('多', []) + 表.get('少', []):
        return '不歸'
    b = _頭飾(x)
    import 每句出事實 as M
    比方 = None
    if re.search('(?i)\\bthan\\b', m.group(3)):
        mt = re.match('(?i)\\s*than (?:the|that|this) (?:([a-z]+) )?([a-z]+)\\s*[.!?]?\\s*$', m.group(3))
        if not mt or not b.get('頭') or M._幹(mt.group(2).lower()) != M._幹(str(b.get('頭')).lower()):
            return '不歸'
        比方 = (mt.group(1) or '').lower()
    號 = 1 if m.group(2).lower() in 表.get('多', []) else -1
    前們 = [d for d in _率狀(讀者) if d.get('散') and b.get('頭') and (d.get('頭') == b.get('頭'))]
    if 比方 is not None and 前們 and 比方 and (比方 not in [w.lower() for w in 前們[0].get('飾') or []]):
        return '世界事實·率：比較差 than 的對象不是前一個同名實體'
    if len(前們) != 1 or len(_率狀(讀者)) != 1 or (not _綱同(前們[0]['單位'], x['單位'])) or (_知(讀者.簿, 前們[0]['名']) is None):
        return '世界事實·率：比較差（k shorter／longer）對不上唯一的前一個同名實體'
    a = 前們[0]
    簿 = 讀者.簿
    名 = 簿.新量名('散')
    簿.量名[名] = None
    讀者.未接 = getattr(讀者, '未接', set()) | {名}
    _率狀(讀者).append({'名': 名, '單位': x['單位'], '每': None, '知': True, '詞': 詞, **b, '散': True, '主': None, '向': None})
    差 = 簿.新量名('差')
    _率狀(讀者)[-1]['差名'] = 差
    _設(讀者, 差, x)
    物 = 簿.物號(_單(x['單位']))
    簿.物註[物] = '可分'
    簿.事實.append(('比較', ID, 讀者.t, 名, a['名'], 物, '差', 差) if 號 > 0 else ('比較', ID, 讀者.t, a['名'], 名, 物, '差', 差))
    讀者.登記(句號, 數, 差, '', _單(x['單位']), '比較差（比前一個同名實體多／少）', ID)
    return None

def _補未知(讀者, x):
    候 = [d for d in _率狀(讀者) if not d['知'] and _項綱同(x, d['單位'], d['每'])]
    if len(候) != 1:
        return None
    _設(讀者, 候[0]['名'], x)
    候[0]['知'] = True
    return 候[0]['名']

def _容器主動向(讀者, 句, 主, x):
    if 主 is None or not _每在後(句, x['值']):
        return None
    import 每句出事實 as M
    向們 = {M._向表('被動動向').get(w) for w in re.findall('[a-z]+', 句.lower())} - {None}
    return 向們.pop() if len(向們) == 1 else None

def _率動根(句) -> tuple[str, str] | None:
    m = re.match('^\\s*(?P<s>(?:[A-Za-z]+ ){0,2}?[A-Za-z]+) (?P<v>[a-z]+?)(?:es|s) (?:\\$?\\d|[a-z]+ \\d)', 句 or '')
    return (m['s'].lower(), m['v']) if m else None

def _句號句(讀者, 事實號, 前='S'):
    句們 = list(getattr(讀者, '句們', None) or [])
    m = re.match(f'{前}(\\d+)\\.', str(事實號))
    return 句們[int(m.group(1))] if m and int(m.group(1)) < len(句們) else ''

def _新施事移們(讀者, 率行, 物號, 略出=False):
    import 每句出事實 as M
    率 = _率動根(_句號句(讀者, 率行[1], 'W'))
    移們 = [f for f in 讀者.簿.事實 if f[0] == '移轉' and f[5] == 物號 and (not (略出 and f[3] != '外' and (f[4] == '外')))]
    if not 率 or not 移們 or any((f[3] != '外' for f in 移們)):
        return []
    代們 = {w.lower() for w in M._主代們()}
    for f in 移們:
        這 = _率動根(_句號句(讀者, f[1]))
        if not 這 or 這[1] != 率[1] or 這[0] == 率[0] or (這[0].split()[-1] in 代們) or (not isinstance(f[6], (int, Fraction))):
            return []
    return 移們

def _新施事(讀者, 句, x) -> str | None:
    import 每句出事實 as M
    這 = _率動根(句)
    if not 這 or 這[0].split()[-1] in {w.lower() for w in M._主代們()}:
        return None
    候 = [d for d in _率狀(讀者) if not d['知'] and _項綱同(x, d['單位'], d['每'])]
    if len(候) != 1:
        return None
    for f in 讀者.簿.事實:
        if f[0] != '率' or f[3] != 候[0]['名'] or (not isinstance(f[6], Fraction)) or (_知(讀者.簿, f[4]) is None):
            continue
        率 = _率動根(_句號句(讀者, f[1], 'W'))
        if 率 and 率[1] == 這[1] and (率[0] != 這[0]):
            return 這[0]
    return None

def _施事單問(讀者, m, 量們):
    簿 = 讀者.簿
    率行 = [f for f in 簿.事實 if f[0] == '率']
    if len(率行) != 1 or not isinstance(率行[0][6], Fraction) or _知(簿, 率行[0][4]) is None or (_知(簿, 率行[0][3]) is not None):
        return '不歸'
    f率 = 率行[0]
    名單 = {d['名']: d for d in 量們}
    率 = _率動根(_句號句(讀者, f率[1], 'W'))
    if not 率 or f率[3] not in 名單 or _單(m['o'].split()[-1]) != _單(名單[f率[3]]['單位']):
        return '不歸'
    移們 = _新施事移們(讀者, f率, f率[5])
    施們 = [d for d in 量們 if d.get('施事')]
    施主 = [_率動根(_句號句(讀者, f[1]))[0] for f in 移們] + [d['施事'] for d in 施們]
    if not 施主 or any((d.get('散') and (not d.get('施事')) for d in 量們)):
        return '不歸'
    v = m['v'].lower()
    if v not in (率[1], 率[1] + 'e'):
        return '不歸'
    S = m['s'].lower()
    if S.startswith('the ') and S.split()[-1] != 率[0].split()[-1]:
        對 = [i for i, p in enumerate(施主) if p.split()[-1] == S.split()[-1]]
        if len(對) != 1 or len(施主) != len(set(施主)):
            return '不歸'
        i = 對[0]
        if i < len(移們):
            名 = 簿.新量名('散')
            簿.量名[名] = Fraction(移們[i][6])
        else:
            名 = 施們[i - len(移們)]['名']
        簿.問 = 名
        讀者.未接 = getattr(讀者, '未接', set()) - {f率[3], f率[4]} - {d['名'] for d in 施們}
        return None
    if not S.startswith('the '):
        import 題文正規
        所 = {k: w for k, w in (題文正規.載().get('所有格主格') or {}).items() if not k.startswith('_')}
        if not all((p.split()[0] in 所 and 所[p.split()[0]] == S and (len(p.split()) >= 2) for p in 施主)):
            return '不歸'
    率頭 = 率[0].split()[-1]
    同們 = [f for f in 移們 if _率動根(_句號句(讀者, f[1]))[0].split()[-1] == 率頭]
    if 同們:
        項 = [f率[3]]
        for f in 同們:
            名 = 簿.新量名('散')
            簿.量名[名] = Fraction(f[6])
            項.append(名)
        答 = 簿.新量名('g')
        簿.量名[答] = None
        簿.事實.append(('加總', 'W施事同人', 讀者.t, 答, 項))
        簿.問 = 答
        讀者.未接 = getattr(讀者, '未接', set()) - {f率[3], f率[4]} - {d['名'] for d in 施們}
        return None
    簿.問 = f率[3]
    讀者.未接 = getattr(讀者, '未接', set()) - {f率[3], f率[4]} - {d['名'] for d in 施們}
    return None

def _施事率根(讀者) -> str | None:
    率行 = [f for f in 讀者.簿.事實 if f[0] == '率']
    if len(率行) != 1:
        return None
    率 = _率動根(_句號句(讀者, 率行[0][1], 'W'))
    return 率[1] if 率 else None

def _過分詞對(根: str, v: str) -> bool:
    import 題文正規
    return v.lower() in {題文正規.過去式(根), 題文正規.過去式(根 + 'e'), 根 + 'ed', 根 + 'd'}

def _施事合計問(讀者, s, 量們):
    m = re.match('(?i)^how many (?P<o>[a-z]+(?: [a-z]+)?) (?:are|were|have been|had been|will be) (?P<v>[a-z]+) (?:in all|in total|altogether)\\s*\\??$', (s or '').strip())
    m單 = None if m else re.match('(?i)^how many (?P<o>[a-z]+(?: [a-z]+)?) (?:does|did|will|can) (?P<s>the [a-z]+|he|she|it|they) (?P<v>[a-z]+)(?: in all| in total| altogether)?\\s*\\??$', (s or '').strip())
    if m單:
        return _施事單問(讀者, m單, 量們)
    if not m:
        m被 = re.match('(?i)^how many (?P<o>[a-z]+(?: [a-z]+)?) (?:are|were|have been|had been|will be) (?P<v>[a-z]+) by (?P<s>the [a-z]+|(?:his|her|their) [a-z]+)\\s*\\??$', (s or '').strip())
        if m被:
            根 = _施事率根(讀者)
            if not 根 or not _過分詞對(根, m被['v']):
                return '不歸'
            return _施事單問(讀者, {'o': m被['o'], 's': 'the ' + m被['s'].split()[-1], 'v': 根}, 量們)
        m差 = re.match('(?i)^how many more (?P<o>[a-z]+(?: [a-z]+)?) (?:does|did) (?P<a>the [a-z]+) (?P<v>[a-z]+) than (?P<b>(?:the|his|her|their) [a-z]+)\\s*\\??$', (s or '').strip())
        if m差:
            名們 = []
            for S in (m差['a'], 'the ' + m差['b'].split()[-1]):
                r = _施事單問(讀者, {'o': m差['o'], 's': S.lower(), 'v': m差['v'].lower()}, 量們)
                if r is not None:
                    return '不歸'
                名們.append(讀者.簿.問)
            if 名們[0] == 名們[1]:
                return '不歸'
            差 = 讀者.簿.新量名('g')
            讀者.簿.量名[差] = None
            讀者.簿.事實.append(('加總', 'W施事差', 讀者.t, 名們[0], [名們[1], 差]))
            讀者.簿.問 = 差
            return None
        return '不歸'
    簿 = 讀者.簿
    率行 = [f for f in 簿.事實 if f[0] == '率']
    if len(率行) != 1 or not isinstance(率行[0][6], Fraction) or _知(簿, 率行[0][4]) is None or (_知(簿, 率行[0][3]) is not None):
        return '不歸'
    f率 = 率行[0]
    名單 = {d['名']: d for d in 量們}
    if f率[3] not in 名單 or _單(m['o'].split()[-1]) != _單(名單[f率[3]]['單位']):
        return '不歸'
    移們 = _新施事移們(讀者, f率, f率[5], 略出=True)
    施們 = [d for d in 量們 if d.get('施事')]
    if any((_單(d['單位']) != _單(名單[f率[3]]['單位']) for d in 施們)) or any((d.get('散') and (not d.get('施事')) for d in 量們)):
        return '不歸'
    if not (移們 or 施們) or any((f[0] == '量' and f[4] == f率[5] and (_知(簿, f[5]) is not None) for f in 簿.事實)) or any((f[0] == '移轉' and f[5] == f率[5] and (f not in 移們) and (not (f[3] != '外' and f[4] == '外')) for f in 簿.事實)):
        return '不歸'
    import 題文正規
    根 = _率動根(_句號句(讀者, f率[1], 'W'))[1]
    if m['v'].lower() not in {題文正規.過去式(根), 題文正規.過去式(根 + 'e'), 根 + 'ed', 根 + 'd'}:
        return '不歸'
    項 = [f率[3]] + [d['名'] for d in 施們]
    for f in 移們:
        名 = 簿.新量名('散')
        簿.量名[名] = Fraction(f[6])
        項.append(名)
    答 = 簿.新量名('g')
    簿.量名[答] = None
    簿.事實.append(('加總', 'W施事合', 讀者.t, 答, 項))
    簿.問 = 答
    讀者.未接 = getattr(讀者, '未接', set()) - {f率[3], f率[4]} - {d['名'] for d in 施們}
    return None

def _失非率總(讀者, 句, 主, x) -> bool:
    每後 = _每在後(句, x['值'])
    向 = _容器主動向(讀者, 句, 主, x) if 主 is not None else _句向(句, x['值'])
    候 = [d for d in _率狀(讀者) if not d['知'] and _項綱同(x, d['單位'], d['每'])]
    率定 = len(候) == 1 and any((f[0] == '率' and f[3] == 候[0]['名'] and isinstance(f[6], Fraction) and (_知(讀者.簿, f[4]) is not None) for f in 讀者.簿.事實))
    if 向 == '得' and 率定:
        return True
    if 向 != '失' and (not (向 == '得' and 每後)):
        return False
    return len(候) == 1 and any((f[0] == '率' and f[3] == 候[0]['名'] for f in 讀者.簿.事實))

def _每容器失行(讀者, 率行, 名單):
    簿, 句們 = (讀者.簿, list(getattr(讀者, '句們', None) or []))
    out = []
    for f in 率行:
        m = re.match('W(\\d+)\\.', str(f[1]))
        if not m or int(m.group(1)) >= len(句們) or f[3] not in 名單 or (f[4] not in 名單):
            continue
        if _知(簿, f[3]) is not None or _知(簿, f[4]) is not None or (not isinstance(f[6], Fraction)):
            continue
        向 = _句向(句們[int(m.group(1))], f[6])
        if 向 in ('得', '失'):
            out.append((f, 向))
    return out if len(out) < len(率行) else []

def _率剩問(讀者, s, 問, 量們):
    import 問句讀法 as Q
    剩詞 = set((Q.載().get('異主詞動帳') or {}).get('剩問') or [])
    合現 = bool(re.search('(?i)\\b(?:is|are) there (?:now )?(?:in all|in total|altogether)\\s*\\??$', s or ''))
    if not 問 or not (問.get('剩') or 剩詞 & set(問.get('詞') or []) or 合現) or (not 問.get('單位')) or 讀者.見:
        return '不歸'
    for d in 量們:
        if d.get('取自一') and re.search('(?i)\\b(?:that|this|the|one|each|every|a)\\s+(?:[a-z]+\\s+)?' + re.escape(d['取自一']) + '\\b(?!es\\b|s\\b)', s or ''):
            return '【不支援】from one 容器拿走後問單一容器的量（這個說法還沒做）'
    import 吸附 as _A0
    if any(('吸附·每' in _A0._詞典().get((w,), []) for w in re.findall('[a-z]+', (s or '').lower()))):
        return '【不支援】問每一個容器的量（How many fish are in each tank now；這個說法還沒做）'
    m人 = re.search('\\b(?:does|did|do|will|would|can)\\s+([A-Z][a-z]+)\\s+(?:have|own|keep|hold)\\b', s or '')
    if m人 and (not any((re.search('\\b' + re.escape(m人.group(1)) + "(?:'s)?\\b[^.]*\\b(?:has|had|have|owns|owned|keeps|kept|holds|held)\\b", 句) for 句 in list(getattr(讀者, '句們', None) or [])[:-1]))):
        return f'【規則守門】問 {m人.group(1)} 的持有，題身只有容器的帳、{m人.group(1)} 沒有持有句'
    簿 = 讀者.簿
    率行 = [f for f in 簿.事實 if f[0] == '率']
    名單 = {d['名']: d for d in 量們}
    每失對 = _每容器失行(讀者, 率行, 名單)
    每失行 = [f for f, _ in 每失對]
    率行 = [f for f in 率行 if f not in 每失行]
    if len(率行) != 1:
        return '不歸'
    總, 底 = (率行[0][3], 率行[0][4])
    if _知(簿, 總) is not None or _知(簿, 底) is None:
        return '不歸'
    if 總 not in 名單 or (_單(名單[總]['單位']) != _單(問['單位']) and 量綱(名單[總]['單位'])[1] != 量綱(問['單位'])[1]):
        return '不歸'
    if 每失行 and (not all((_單(名單[f[4]]['單位']) == _單(名單[底]['單位']) and f[5] == 率行[0][5] for f in 每失行))):
        return '不歸'
    每失名 = {x for f in 每失行 for x in (f[3], f[4])}
    失們 = [d for d in 量們 if d['名'] not in (總, 底) and d['名'] not in 每失名]
    初 = _率流初量(讀者, 率行[0], 失們, 問) if not 每失行 else None
    if 初 is not None:
        d初, 流向 = 初
        失們 = [d for d in 失們 if d is not d初]
    if not (失們 or 每失行 or 初) or not all((d.get('散') and d.get('向') in ('得', '失') and (not d.get('主')) and (_單(d['單位']) == _單(問['單位'])) for d in 失們)):
        return '不歸'
    部們, 得們 = ([], [])
    for f, 向 in 每失對:
        簿.事實.remove(f)
        簿.量名.pop(f[4], None)
        簿.事實.append(('率', 'W每失', 讀者.t, f[3], 底, f[5], f[6]))
        (得們 if 向 == '得' else 部們).append(f[3])
    import 吸附 as _A
    典 = _A._詞典()
    for d in 失們:
        頭 = ' '.join(d.get('詞') or [])
        每 = False
        容 = _單(名單[底]['單位'] or '')
        全句 = list(getattr(讀者, '句們', None) or [])
        for j, 句 in enumerate(全句):
            if j and re.fullmatch('(?i)(?:from|in|on|of|for) (?:each|every) [a-z]+\\s*[.,]?', 全句[j - 1].strip()):
                句 = 全句[j - 1].strip().rstrip('.,') + ' ' + 句
            for 子 in re.split(',?\\s+(?:and|but)\\s+|;', 句.lower()):
                低 = ' '.join(re.findall('[a-z]+', 子))
                if not 頭 or 頭 not in 低:
                    continue
                if re.search('\\b(?:in total|altogether|in all)\\b', 低):
                    continue
                字們 = 低.split()
                for i, w in enumerate(字們):
                    if '吸附·每' not in 典.get((w,), []):
                        continue
                    if i + 2 < len(字們) and _單(字們[i + 1]) != 容 and (_單(字們[i + 2]) == 容):
                        return f'【不支援】每個容器各失去，容器前有修飾（{w} {字們[i + 1]} {字們[i + 2]}），只有部分容器'
                    if 'not' in 字們[max(0, i - 2):i]:
                        continue
                    每 = True
        放 = 得們 if d.get('向') == '得' else 部們
        if not 每:
            放.append(d['名'])
            continue
        值 = 簿.量名.get(d['名'])
        if 值 is None:
            return '不歸'
        失總 = 簿.新量名('失')
        簿.量名[失總] = None
        簿.量名.pop(d['名'], None)
        簿.事實.append(('率', 'W每失', 讀者.t, 失總, 底, 率行[0][5], 值))
        放.append(失總)
    基 = 總
    if 初 is not None:
        基 = d初['名']
        (得們 if 流向 == '得' else 部們).append(總)
    if not 部們 and (not 得們):
        return '不歸'
    if 得們 and (not 部們) and (not 每失對) and (set(得們) <= {d['名'] for d in 失們}) and re.search('(?i)\\b(?:left|remain|remains|remaining)\\b', s or ''):
        return '【規則守門】問剩下（left），題身只有得到、沒有任何失去'
    剩 = 簿.新量名('剩')
    簿.量名[剩] = None
    if 得們:
        合 = 簿.新量名('合')
        簿.量名[合] = None
        簿.事實.append(('加總', 'W每得', 讀者.t, 合, [基] + 得們))
        簿.事實.append(('加總', 'W問剩', 讀者.t, 合, 部們 + [剩]))
    else:
        簿.事實.append(('加總', 'W問剩', 讀者.t, 基, 部們 + [剩]))
    簿.問 = 剩
    讀者.未接 = getattr(讀者, '未接', set()) - {總, 底, 基} - {d['名'] for d in 失們} - 每失名
    return None

def _率流初量(讀者, 率f, 失們, 問):
    初們 = [d for d in 失們 if d.get('散') and d.get('向') is None and (not d.get('主')) and d.get('知')]
    if len(初們) != 1:
        return None
    d = 初們[0]
    單 = _單(d['單位'])
    名單 = {x['名']: x for x in _率狀(讀者)}
    總單 = (名單.get(率f[3]) or {}).get('單位') or ''
    同 = 量綱(d['單位'])[1] == 量綱(問['單位'])[1] == 量綱(總單)[1]
    換 = _綱同(d['單位'], 問['單位']) and _綱同(總單, 問['單位']) and (_換算常識(問['單位'])[0] == 1)
    if not (同 or 換):
        return None
    句們 = list(getattr(讀者, '句們', None) or [])
    m = re.match('W(\\d+)\\.', str(率f[1]))
    if not m or int(m.group(1)) >= len(句們):
        return None
    率句 = 句們[int(m.group(1))]
    初句 = next((s for s in 句們[:int(m.group(1))] if all((w in re.findall('[a-z]+', s.lower()) for w in d.get('詞') or []))), None)
    if 初句 is None:
        return None
    向 = _句向(率句, 率f[6])
    if 向 not in ('得', '失'):
        return None
    初字 = set(re.findall('[a-z]+', 初句.lower())) - {'a', 'an', 'the', 'there', 'is', 'are', 'has', 'have', 'of', 'in', 'on', 'contains', 'holds', 單}
    低 = 率句.lower().strip()
    if re.match('it\\b', 低):
        return None if re.search('(?i)\\b(?:another|other)\\b', 初句) else (d, 向)
    mt = re.match('(?:the|this|that) ([a-z]+)\\b', 低)
    if mt:
        return (d, 向) if mt.group(1) in 初字 else None
    if re.match('\\d', 低) and re.search('\\b(?:is|are|was|were)\\b', 低):
        mf = re.search('\\b(?:from|of|out of|into|to) the ([a-z]+)\\b', 低)
        return (d, 向) if not mf or mf.group(1) in 初字 else None
    return None

def _補全時底(讀者, x):
    if 量綱(x.get('單位'))[0] not in _時綱:
        return None
    候 = [d for d in _率狀(讀者) if not d['知'] and _項綱同(x, d['單位'], d['每'])]
    底們 = {f[4] for f in 讀者.簿.事實 if f[0] == '率'}
    if len(候) < 2 or not all((d['名'] in 底們 for d in 候)):
        return None
    for d in 候:
        _設(讀者, d['名'], x)
        d['知'] = True
    return [d['名'] for d in 候]

def _主(讀者, 句):
    try:
        import 骨架 as G
        骨 = G.骨架(句.strip())
    except Exception:
        return None
    主 = (骨 or {}).get('主體') or {}
    if 主.get('標籤') != '人' or not 主.get('元素') or (not 主.get('名')):
        return None
    return 讀者.主(主['名'])

def _一對一(句):
    try:
        import 事件骨架
        量 = '|'.join((d['量詞'] for d in 事件骨架.事件們.values() if d.get('量詞')))
    except Exception:
        量 = ''
    尾 = f'(?: (?:{量}))?' if 量 else ''
    m = re.match(f'(?i)^\\s*(?:each|every|one|1|a|an) ([a-z]+) (?:is|counts as|makes|equals|makes up|goes into|goes in|fills) (?:exactly )?(?:one|1|a|an|its own|their own) ([a-z]+){尾}\\s*[.;]?\\s*$', 句) or re.match(f'(?i)^\\s*(?:each|every) ([a-z]+) (?:is washed|is done|is loaded|is put|goes|is placed) in (?:its own|a separate|one|1) ([a-z]+){尾}\\s*[.;]?\\s*$', 句)
    if m and _單(m.group(1)) != _單(m.group(2)) and (not _表單位(m.group(1))) and (not _表單位(m.group(2))):
        return m
    return None

def _等價價(讀者, 句號, 句, m, 快, 簿快):
    import copy
    import 每句出事實 as M
    簿 = 讀者.簿
    n0 = len(簿.事實)
    前 = 句[:m.start()] + ' ' * (len(句) - m.start())
    if re.search('\\d', 前):
        r = 率句(讀者, 句號, 前)
        if r:
            return r
    名單 = {d['名']: d for d in _率狀(讀者)}
    w = m.group(3).lower()
    X形 = {w, w[:-1] if w.endswith('s') else w, w[:-2] if w.endswith('es') else w, w[:-3] + 'y' if w.endswith('ies') else w}
    X, Y = (w, m.group(1).lower())
    錢率 = lambda f: f[0] == '率' and (量綱((名單.get(f[3]) or {}).get('單位'))[0] == '美元貨幣' or str(f[3]).startswith('錢'))
    新 = [f for f in 簿.事實[n0:] if 錢率(f)]
    候 = 新 if len(新) == 1 else [f for f in 簿.事實 if 錢率(f) and ((名單.get(f[4]) or {}).get('單位') or '').lower() in X形]
    數 = [x for x in M._數們(句) if m.start(2) <= x[0] < m.end(2)]
    每份, 物號 = (None, None)
    if len(候) == 1:
        每份, 物號 = (候[0][6], 候[0][5])
    elif not 候:
        錢們 = [d for d in _類狀(讀者, '錢') if set(d['項'].get('詞') or []) & X形]
        if len(錢們) == 1:
            d = 錢們[0]
            每份, 物號 = (_率份(讀者, getattr(簿, '量式', {}).get(d['名']) or _印數(_知(簿, d['名']))), 簿.物號('dollars'))
            _類狀(讀者, '錢').remove(d)
            讀者.未接 = getattr(讀者, '未接', set()) - {d['名']}
            for c in 簿.數格.values():
                if c.get('格') == d['名']:
                    c['格'], c['角色'] = (f'W{句號}.等價單價', '單價')
            讀者.率借 = getattr(讀者, '率借', []) + [id(c) for c in 簿.數格.values() if c.get('格') == f'W{句號}.等價單價']
            底X = _散底(讀者, w) or _開量(讀者, '底', w)
            總X = _開量(讀者, '總', 'dollars')
            簿.事實.append(('率', f'W{句號}.等價X', 讀者.t, 總X, 底X, 物號, 每份))
    if 每份 is None or len(數) != 1:
        讀者.率量 = copy.deepcopy(快)
        M._簿還原(讀者, 簿快)
        return f'世界事實·率：等價比較的 {X} 單價讀不到唯一一條（{len(候)}）'
    ID = f'W{句號}.等價'
    底 = _散底(讀者, Y) or _開量(讀者, '底', Y)
    總 = _開量(讀者, '總', 'dollars')
    倍數 = Fraction(str(數[0][2]))
    簿.事實.append(('率', ID, 讀者.t, 總, 底, 物號, 倍數 * 每份 if isinstance(每份, Fraction) else f'{_印數(倍數)}*{每份}'))
    讀者.登記(句號, 數[0], 總, '', Y, '等價倍數', ID)
    return None

def _主限表():
    import 問句讀法
    return 問句讀法.載().get('率主限') or {}

def _率主文(句, 原文, 問=False):
    import 句子成分
    表 = _主限表()
    名 = '(?:[Tt]he\\s+)?([A-Za-z]+)(?:\\s+([A-Z]|\\d+))?'
    if 問:
        m = re.search(f'\\b(?:does|do|did|will|would|can|could|should)\\s+{名}\\s+(?!and\\b)[a-z]+', 句) or re.search(f'\\btake\\s+{名}\\s+to\\b', 句)
    else:
        m = re.match(f'\\s*(?:(?:His|Her|Their|My|Our)\\s+[a-z]+\\s+(?=[A-Z]))?{名}\\s+(?!and\\b)[a-z]+', 句)
    if not m:
        return ''
    w, 代 = (m.group(1), m.group(2))
    if 代:
        return f'{w.lower()} {代}' if w.lower() in 表.get('代號名詞', ()) else ''
    if w[:1].isupper() and 句子成分.是人名(w, 原文 or 句):
        return w.lower()
    return ''

def _率限(句):
    段 = '|'.join(map(re.escape, _主限表().get('路段詞', ())))
    m = 段 and re.search(f'(?i)\\bon the ([a-z]+) ({段})\\b', 句)
    return (m.group(1).lower(), m.group(2).lower()) if m else None

def _率主限不合(讀者, 問句):
    有 = [d for d in _率狀(讀者) if '主文' in d]
    if not 有:
        return None
    Q = _率主文(問句, getattr(讀者, '原文', ''), 問=True)
    主們 = {d['主文'] for d in 有}
    if Q and '' not in 主們 and (Q not in 主們):
        return f'世界事實·率：問句問 {Q}，題身的率是 {sorted(主們)} 的（率不能借給別人）'
    if Q and '' not in 主們 and (len(主們) > 1):
        別 = [d for d in 有 if d['主文'] != Q]
        _率狀(讀者)[:] = [d for d in _率狀(讀者) if not any((d is e for e in 別))]
        讀者.未接 = getattr(讀者, '未接', set()) - {d['名'] for d in 別}
        讀者.率無關 = getattr(讀者, '率無關', set()) | {d['名'] for d in 別}
        別名 = {d['名'] for d in 別}
        讀者.簿.事實[:] = [f for f in 讀者.簿.事實 if not (f[0] == '加總' and f[1] == f'K.{f[3]}' and (f[3] in 別名))]
        讀者.率借 = getattr(讀者, '率借', []) + [id(c) for c in 讀者.簿.數格.values() if c.get('格') in 別名]
    限 = _率限(問句)
    if 限:
        同段 = {d['限'] for d in 有 if d.get('限') and d['限'][1] == 限[1]}
        if 同段 and 限 not in 同段:
            return f"世界事實·率：問句問 on the {' '.join(限)}，題身的率是別的路段的"
    return None

def 率主限題文(q):
    句們 = [x for x in 題文正規.切句(q) if x]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    身, 問句 = (' '.join(句們[:-1]), 句們[-1])
    記號 = _主限表().get('率記號')
    率們 = [x for x in 句們[:-1] if 記號 and re.search(記號, x, re.I)]
    if not 率們:
        return None
    Q = _率主文(問句, q, 問=True)
    if Q and (not re.search(f'(?i)\\b{re.escape(Q)}\\b', 身)):
        主們 = {_率主文(x, q) for x in 率們}
        if '' not in 主們:
            return f'【關係讀錯】問句問 {Q}，題身的率都是 {sorted(主們)} 的（率不能借給別人）'
    限 = _率限(問句)
    if 限 and (not re.search(f'(?i)\\bon the {限[0]} {限[1]}\\b', 身)):
        if any(((_率限(x) or ('', ''))[1] == 限[1] for x in 率們)):
            return f"【關係讀錯】問句問 on the {' '.join(限)}，題身的率是別的路段的"
    時們 = [x for x in 句們[:-1] if re.search('(?i)\\bfor \\S+ (?:more )?(?:second|minute|hour|day|week|month|year)s?\\b', x)]
    m = len(時們) == 1 and re.match('(?i)^\\s*(?:his|her|their|its) (?:[a-z]+ )?([a-z]+) [a-z]+ for \\S+ [a-z]+\\s*\\.?\\s*$', 時們[0])
    if m:
        主們 = [_率動根(x) for x in 率們]
        if all(主們) and all((a[0].split()[-1] != m.group(1).lower() for a in 主們)):
            return f'【關係讀錯】時長是 {m.group(1)} 的，題身的率是 {主們[0][0]} 的（時長不能借給別人）'
    return None

def 問人不在題身(q):
    句們 = [x for x in 題文正規.切句(q) if x]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    身, 問句 = (' '.join(句們[:-1]), 句們[-1])
    import 句子成分 as _成
    名 = lambda t, 文: [w for w in dict.fromkeys(re.findall('\\b[A-Z][a-z]+\\b', t)) if _成.是人名(w, 文)]
    主段 = re.split('(?i)\\b(?:if|when|after|before|given|once|since|because|so that)\\b', re.split('(?i)\\b(?=how|what)\\b', 問句)[-1])[0]
    問人 = [w for w in 名(re.sub('^\\s*\\w+', '', 主段), q) if not re.search(f'\\b{w}\\b', 身)]
    身人 = 名(身, 身)
    if 問人 and 身人:
        return f'【關係讀錯】問句問 {問人[0]}，題身沒有這個人（只有 {身人[:3]}）'
    return None

def 留原處(q):
    import 問句讀法
    表 = 問句讀法.載().get('留原處') or {}
    if not 表:
        return None
    句們 = [x for x in 題文正規.切句(q) if x]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    身, 問句 = (' '.join(句們[:-1]), 句們[-1])
    介 = '|'.join(表['介'])
    for m in re.finditer(f"(?i)\\b(?:{'|'.join(表['留動'])})\\s+(?:{'|'.join(表['指回'])})\\s+(?:{介})\\s+(?:the|a|an|his|her|their)\\s+([a-z]+)", 身):
        if re.search(f'(?i)\\b(?:{介})\\s+(?:the|a|an|his|her|their)\\s+{re.escape(m.group(1))}\\b', 問句):
            return f'【不支援】留原處（{m.group(0)}）：屬於和位置分開，問 {m.group(1)} 的帳只記一欄'
    return None

def _主名們(身):
    主們 = set()
    for s in 題文正規.切句(身):
        m = re.match("\\s*(?:(?:A|An|The|Another|Each|Every)\\s+)?([A-Za-z][\\w']*)(?:\\s+[A-Za-z]+)?\\s+(?:has|had|have|owns|contains)\\s+\\d", s)
        if m:
            主們.add(m.group(1).lower())
    return 主們

def 異主詞動帳(q):
    import 問句讀法
    表 = 問句讀法.載().get('異主詞動帳') or {}
    if not 表:
        return None
    句們 = [x for x in 題文正規.切句(q) if x]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    身句, 問句 = (句們[:-1], 句們[-1])
    身 = ' '.join(身句)
    m = re.search(f"(?i)\\b(?:{'|'.join(表['拿動'])})\\s+(?:\\S+\\s+){{1,4}}?to\\s+(?:{'|'.join(表['反向目的'])})\\b", 身)
    if m:
        return f'【不支援】反向目的子句（{m.group(0)}）：拿是為了放回／送出，帳的方向讀不出'
    if not re.search(f"(?i)\\b(?:{'|'.join(表['剩問'])})\\b", 問句):
        return None
    主們 = _主名們(身)
    if not 主們:
        return None
    代 = set(表['代名詞'])
    for s in 身句:
        if not re.search('\\d', s) or re.search('(?i)\\b(?:has|had|have|owns|contains)\\s+\\d', s):
            continue
        字 = [w.lower() for w in re.findall("[A-Za-z']+", s)]
        if not 字:
            continue
        首 = 字[1] if 字[0] in ('the', 'a', 'an') and len(字) > 1 else 字[0]
        if 首 == 'they' and len(主們) >= 2:
            return f'【不支援】They 指誰不明（持有者 {sorted(主們)}）：{s}'
        import 每句出事實 as M
        m自 = M._自變句.match(s.strip())
        if m自 and len(主們) >= 2 and M._向表('自變動向').get(m自.group('v').lower()):
            return f'【不支援】自然增減（{s.strip()}）：持有者有 {len(主們)} 個，是誰的帳讀不出'
        m所 = re.match('\\s*(?:His|Her|Their)\\s+([a-z]+)\\s+([a-z]+)\\s+\\d+\\s+(?:[a-z]+\\s+)?([a-z]+)\\s*[.!]?\\s*$', s)
        if m所 and m所.group(1) not in 主們 and (m所.group(2) not in 表['跳首']) and re.search(f'(?i)\\b{re.escape(m所.group(3)[:4])}', 問句):
            return f'【不支援】異主詞事件（{s.strip()}）：所有格主詞不是持有者，動的是誰的帳讀不出'
        if 首 in 代 or 首 in 主們 or 字[0] in 表['跳首']:
            continue
        if 主們 & set(字) or set(字) & set(表['指持有']):
            continue
        m主 = re.match('\\s*((?:the|a|an)\\s+)?([A-Za-z]+)\\s+([a-z]+)\\s+\\d+\\s+(?:[a-z]+\\s+)?([a-z]+)', s, re.I)
        if not m主 or m主.group(3).lower() in 表['跳首']:
            continue
        if not (m主.group(1) or 首.endswith('s') or 首 in 表['集體主詞']):
            continue
        if not re.search(f'(?i)\\b{re.escape(m主.group(4)[:4])}', 問句):
            continue
        import 每句出事實 as M
        if len(主們) == 1 and M._外人向().get(m主.group(3).lower()) and (not re.search('(?i)\\b(?:to|from|for|with)\\b', s[m主.end(3):])):
            continue
        return f'【不支援】異主詞事件（{s.strip()}）：主詞不是持有者，從持有者看是得是失讀不出'
    return None

def 率句(讀者, 句號, 句):
    n0 = len(_率狀(讀者))
    r = _率句0(讀者, 句號, 句)
    if r is None:
        主, 限 = (_率主文(句, getattr(讀者, '原文', '')), _率限(句))
        for d in _率狀(讀者)[n0:]:
            d.setdefault('主文', 主)
            d.setdefault('限', 限)
    return r

def _率句0(讀者, 句號, 句):
    import copy
    import 每句出事實 as M
    快, 簿快 = (copy.deepcopy(_率狀(讀者)), M._簿快照(讀者))
    m價 = re.search('(?i)(?:,?\\s*(?:and|while)\\s+|^\\s*)(?:a|an|one|each|the)\\s+([a-z]+)(?:\\s+of\\s+[a-z]+)?\\s+(?:costs?|is priced the same as|sells? for)\\s+(?:the same as|as much as)\\s+(\\S+)\\s+([a-z]+)\\s*[.;]?\\s*$', 句)
    if m價:
        return _等價價(讀者, 句號, 句, m價, 快, 簿快)
    if re.search('(?i)\\b(?:the same as|as much as|as many as)\\s+(?:\\d|one|two|three|four|five|six|seven|eight|nine|ten|twice)\\b', 句):
        return '世界事實·率：等價比較（costs the same as 3 X）讀不出，N X 不是件數'
    m等 = _一對一(句)
    if m等:
        讀者.等同 = {**getattr(讀者, '等同', {}), _單(m等.group(2)): _單(m等.group(1))}
        for x in M._數們(句):
            if x[2] != 1:
                return '世界事實·率：一對一對應句裡有不是 1 的數'
            讀者.登記(句號, x, '', '', _單(m等.group(2)), '一對一對應', f'W{句號}.等')
        return None
    m量 = re.match('(?i)^\\s*(?:a|an|one) ([a-z]+) (?:holds|contains|can hold|fits|seats|carries|can carry) \\d', 句)
    if m量 and len(M._數們(句)) == 1 and (not re.search(f'(?i)\\b{re.escape(m量.group(1))}e?s\\b', 讀者.原文 or '')):
        return '世界事實·率：一個容器裝 N X，題目沒提到多個容器 → 是內容不是容量'
    m容 = re.search('(?i)\\b([a-z]+s),? and (?:each|every) [a-z]+ (?:holds|contains|takes|fits|carries|seats) ([a-z-]+|\\d+)\\s*[.,;?!]?\\s*$', 句)
    數0 = M._數們(句)
    m多 = re.match('(?i)^(\\s*(?:(?:then|later|next),?\\s+)?\\d+)\\s+more(\\s+[a-z]+\\s+(?:are|were|is|was)\\s+[a-z]+\\b.*)$', 句)
    if m多 and (not re.search('(?i)\\bthan\\b', 句)):
        句 = m多.group(1) + ' ' * 5 + m多.group(2).lstrip()
    m一 = re.search('(?i)^\\s*(?:(?:then|later|next),?\\s+)?\\d+\\s+(?:more\\s+)?[a-z]+\\s+(?:are|were|is|was)\\s+[a-z]+(\\s+(?:in|into|to)\\s+(?:one|1|a|an)\\s+(?:of\\s+the\\s+)?([a-z]+?)(?:es|s)?)\\s*[.!]?$', 句)
    if m一 and len(數0) <= 2:
        前 = ' '.join((getattr(讀者, '句們', None) or [])[:句號]).lower()
        問 = (getattr(讀者, '句們', None) or [''])[-1].lower()
        if re.search(f'\\b\\d+ {re.escape(m一.group(2).lower())}', 前) and (not re.search('\\b(?:each|every|per|one|1)\\b', 問)):
            for x in 數0[1:]:
                讀者.登記(句號, x, '', '', m一.group(2).lower(), '場景件數（放進其中一個容器）', f'W{句號}.一')
            句 = 句[:m一.start(1)] + '.'
            數0 = 數0[:1]
    if m容 and 數0 and (數0[-1][1] == m容.end(2)):
        句 = 句[:m容.end(2)] + ' ' + m容.group(1) + 句[m容.end(2):]
    m組 = re.search('(?i)\\b(?:into|in)\\s+(?:equal\\s+|even\\s+|same-size\\s+)?[a-z]+s\\s+of\\s+([a-z-]+|\\d+)(?=\\s*(?:each\\b|apiece\\b|[.,;?!]|$))', 句)
    if m組 and 數0 and (數0[-1][1] == m組.end(1)):
        物們 = {_單(d['單位']) for d in _率狀(讀者) if d.get('散') and str(量綱(d['單位'])[0]).startswith('件:')} | {M._幹(o) for _, o in 讀者.見}
        if len(物們) == 1:
            句 = 句[:m組.end(1)] + ' ' + 物們.pop() + 's' + 句[m組.end(1):]
    讀者._句主 = (句號, _主(讀者, 句), 句)
    r = _率句整(讀者, 句號, 句)
    if r:
        讀者.率量 = copy.deepcopy(快)
        M._簿還原(讀者, 簿快)
        m付 = re.match('(?i)^(?P<a>.*\\b(?:paid|pays|gave|gives|handed|hands)\\b[^$\\d]*\\$\\d[\\d.]*(?:\\s+bill)?)\\s+(?P<b>for\\s+(?:some|the|his|her|their|a few|several)?\\s*[a-z]+.*\\$\\d.*\\b(?:each|apiece)\\b.*)$', 句)
        if m付:
            a = 句[:m付.end('a')] + ' ' * (len(句) - m付.end('a'))
            b = ' ' * m付.start('b') + 句[m付.start('b'):]
            if 錢句(讀者, 句號, a) is None and _率句整(讀者, 句號, b) is None:
                return None
            讀者.率量 = copy.deepcopy(快)
            M._簿還原(讀者, 簿快)
        m零 = re.match('(?i)^(?P<a>.*\\b\\d+\\s+\\$\\d[\\d.]*\\s+(?:bills?|notes?)\\b.*?),?\\s+and\\s+(?P<b>\\$\\d[\\d.]*\\s+in\\s+(?:loose\\s+)?(?:coins|change|quarters|dimes)\\b.*)$', 句)
        if m零:
            a = 句[:m零.end('a')] + ' ' * (len(句) - m零.end('a'))
            b = ' ' * m零.start('b') + 句[m零.start('b'):]
            if _率句整(讀者, 句號, a) is None and 錢句(讀者, 句號, b) is None:
                return None
            讀者.率量 = copy.deepcopy(快)
            M._簿還原(讀者, 簿快)
        m = re.match('(?i)^(?P<a>.*\\d.*?),?\\s+and\\s+(?P<b>(?:for\\s+)?(?:each|every)\\s+[a-z]+\\s+.*\\d.*)$', 句) or re.match('(?i)^(?P<a>[^\\d]*\\d+(?:\\.\\d+)?[^\\d]*?),?\\s+and\\s+(?P<b>[^\\d]*\\d+(?:\\.\\d+)?[^\\d]*\\b(?:each|every|per)\\b[^\\d]*)$', 句) or re.match('(?i)^(?P<a>.*\\d.*?),?\\s+and\\s+(?P<b>(?:a|an|one|each)\\s+[a-z]+\\s+of\\s+[^\\d]*\\bcosts?\\b[^\\d]*\\d[\\d.,]*[^\\d]*)$', 句)
        if m and len(M._數們(句)) >= 2:
            a = 句[:m.end('a')] + ' ' * (len(句) - m.end('a'))
            b = ' ' * m.start('b') + 句[m.start('b'):]
            r2 = _率句整(讀者, 句號, a) or _率句整(讀者, 句號, b)
            if r2:
                讀者.率量 = copy.deepcopy(快)
                M._簿還原(讀者, 簿快)
            else:
                return None
        數們 = M._數們(句)
        if len(數們) == 2 and 數們[0][5] and 數們[1][5] and (_單(數們[0][5]) == _單(數們[1][5])):
            半們 = [句[:x[0]] + ' ' * (x[1] - x[0]) + 句[x[1]:] for x in reversed(數們)]
            率數 = lambda: sum((1 for f in 讀者.簿.事實 if f[0] in ('率', '比較')))
            n0 = 率數()
            if _率句整(讀者, 句號, 半們[0]) or _率句整(讀者, 句號, 半們[1]) or 率數() != n0 + 1:
                讀者.率量 = copy.deepcopy(快)
                M._簿還原(讀者, 簿快)
            else:
                return None
        界 = [0] + [x for m in re.finditer(',\\s*(?:and\\s+)?|;\\s*|\\s+and\\s+', 句) for x in (m.start(), m.end())] + [len(句)]
        段們 = [(界[i], 界[i + 1]) for i in range(0, len(界), 2)]
        if len(數們) >= 3 and len(段們) == len(數們) and all((sum((1 for x in 數們 if a <= x[0] < b)) == 1 for a, b in 段們)):
            率數 = lambda: sum((1 for f in 讀者.簿.事實 if f[0] in ('率', '比較')))
            n0 = 率數()
            for a, b in 段們:
                if _率句整(讀者, 句號, ' ' * a + 句[a:b] + ' ' * (len(句) - b)):
                    break
            else:
                if 率數() == n0 + len(段們):
                    return None
            讀者.率量 = 快
            M._簿還原(讀者, 簿快)
        if len(段們) >= 2 and len(數們) == 2 * len(段們) and all((sum((1 for x in 數們 if a <= x[0] < b)) == 2 for a, b in 段們)) and all((re.search('\\$\\s?\\d', 句[a:b]) for a, b in 段們)):
            率數 = lambda: sum((1 for f in 讀者.簿.事實 if f[0] in ('率', '比較')))
            n0 = 率數()
            for a, b in 段們:
                if _率句整(讀者, 句號, ' ' * a + 句[a:b] + ' ' * (len(句) - b)):
                    break
            else:
                if 率數() == n0 + len(段們):
                    return None
            讀者.率量 = 快
            M._簿還原(讀者, 簿快)
    return r

def _率句整(讀者, 句號, 句):
    import 每句出事實 as M
    一們 = [x for x in M._數們(句) if x[2] == 1 and re.search('(?i)\\bin\\s+(?:a single\\s+)?$', 句[:x[0]]) and re.match('(?i)\\s*(?:single\\s+)?(?:hour|minute|second|day|week)\\b', 句[x[1]:]) and (not _複合時長(句[x[0]:]))]
    位們 = _取自一容器(讀者, 句, M._數們(句))
    舊 = {d['名'] for d in _率狀(讀者)}
    r = _率句整0(讀者, 句號, 句, 一們, 位們)
    if r is None and (一們 or 位們):
        新 = [d['名'] for d in _率狀(讀者) if d['名'] not in 舊]
        if not 新:
            return '世界事實·率：in 1 hour 的 1 接不到率'
        for x in 一們:
            讀者.登記(句號, x, 新[0], '', _單(x[5] or ''), '率的每一', f'W{句號}.一')
        if 位們:
            d新 = next((d for d in _率狀(讀者) if d['名'] == 新[0]))
            容 = _單(位們[0][5] or '')
            if len(位們) != 1 or len(新) != 1 or (not d新.get('散')) or d新.get('主') or (_句向(句, _知(讀者.簿, d新['名'])) != '失') or (not _不超每容器(讀者, d新, 容)):
                return '世界事實·率：from one box 的失去量對不上每容器的量'
            d新['取自一'] = 容
            for x in 位們:
                讀者.登記(句號, x, 新[0], '', _單(x[5] or ''), '取自的容器（位置）', f'W{句號}.位')
    return r

def _取自一容器(讀者, 句, 數們):
    import 問句讀法
    介 = '|'.join(map(re.escape, (問句讀法.載().get('取自一容器') or {}).get('介') or []))
    if not 介:
        return []
    底名 = {f[4] for f in 讀者.簿.事實 if f[0] == '率' and isinstance(f[6], Fraction)}
    每們 = {_單(d['單位']) for d in _率狀(讀者) if d['名'] in 底名}
    out = []
    for x in 數們:
        if x[2] != 1 or not re.search('(?i)\\b(?:' + 介 + ')\\s+$', 句[:x[0]]):
            continue
        if x[5] and _單(x[5]) in 每們:
            out.append(x)
    return out

def _不超每容器(讀者, d, 容器):
    值 = _知(讀者.簿, d['名'])
    底們 = {e['名'] for e in _率狀(讀者) if _單(e['單位']) == 容器}
    每們 = [f[6] for f in 讀者.簿.事實 if f[0] == '率' and isinstance(f[6], Fraction) and (f[4] in 底們)]
    return 值 is not None and len(每們) == 1 and (值 <= 每們[0])

def _率句整0(讀者, 句號, 句, 一們=(), 位們=()):
    import 每句出事實 as M
    _率狀(讀者)
    s = _題正規(句, 容量=not _並列容器句(讀者, 句))
    if 位們:
        import 問句讀法
        介 = '|'.join(map(re.escape, (問句讀法.載().get('取自一容器') or {}).get('介') or []))
        s = re.sub('(?i),?\\s+(?:' + 介 + ')\\s+(?:1|one|a single)\\s+' + re.escape(位們[0][5]) + '\\b', '', s)
        一們 = list(一們) + list(位們)
    r = _鐘點句(讀者, 句號, 句)
    if r != '不歸':
        return r
    項們 = _句項(s)
    if not 項們:
        return '世界事實·率：這句的數讀不出單位'
    數們 = [x for x in M._數們(句) if x not in 一們]
    if len(數們) != sum((1 + len(x.get('加') or []) for x in 項們)):
        return f'世界事實·率：數的個數對不上（{len(數們)} vs {len(項們)}）'
    加數, 主數們, p = ([], [], 0)
    for x in 項們:
        主數們.append(數們[p])
        for _ in x.get('加') or []:
            p += 1
            加數.append((數們[p], 主數們[-1]))
        p += 1
    數們 = 主數們
    r = _率句整1(讀者, 句號, 句, s, 項們, 數們)
    if r is None:
        for 附, 主 in 加數:
            c = 讀者.簿.數格.get((句號, 主[0]))
            if c is not None:
                讀者.登記(句號, 附, c['格'], c.get('主') or '', c.get('物') or '', (c.get('角色') or '') + '（時長的分）', f'W{句號}.加')
    return r

def _鐘點句(讀者, 句號, 句):
    import 每句出事實 as M
    import 問句讀法
    表 = 問句讀法.載().get('鐘點句') or {}
    起, 止 = ('|'.join(表.get('起詞', [])), '|'.join(表.get('止詞', [])))
    if not 起 or not 止:
        return '不歸'
    時 = '(\\d{1,2}):(\\d{2})\\s*([ap]\\.?m\\.?)?'
    m = re.search('(?i)\\b(?:' + 起 + ') at ' + 時 + '(?=\\W|$).*?\\b(?:' + 止 + ') at ' + 時 + '(?=\\W|$)', 句)
    if not m:
        return '不歸'
    數們 = M._數們(句)
    if len(數們) != 4:
        return '世界事實·率：鐘點句還有別的數'

    def 分(h, mm, ap):
        h, mm = (int(h), int(mm))
        if h > 23 or mm > 59:
            return None
        if ap:
            if h > 12 or h == 0:
                return None
            ap = ap.lower().replace('.', '')
            h = h % 12 + (12 if ap in {w.replace('.', '') for w in 表.get('下午詞', [])} else 0)
        return h * 60 + mm
    a, b = (分(*m.group(1, 2, 3)), 分(*m.group(4, 5, 6)))
    if b is not None and re.search('(?i)\\b(?:next|following) (?:day|morning|afternoon|evening|night)\\b', 句):
        b += 24 * 60
    if a is None or b is None or bool(m.group(3)) != bool(m.group(6)) or (b <= a):
        return '世界事實·率：鐘點讀不出時長（跨午或 am／pm 只寫一邊）'
    import 單位換算
    種 = {}
    for w in set(re.findall('[a-z]+', _題正規(getattr(讀者, '原文', '') or '').lower())):
        u = 單位換算.單位(w) or 單位換算.單位(_單(w))
        if u is not None and u.dim == 量綱('minutes')[0]:
            種[u.canon] = w
    單 = next(iter(種.values())) if len(種) == 1 else 'minutes'
    倍 = _換算常識(單)[0] / _換算常識('minutes')[0]
    項 = {'值': Fraction(b - a) / Fraction(倍), '單位': 單, '文': 句, '詞': [單]}
    名 = _開量(讀者, '散', 單, 項=項)
    _率狀(讀者)[-1].update({'散': True, '主': None, '鐘點': True})
    ID = f'W{句號}.鐘'
    for x in 數們:
        讀者.登記(句號, x, 名, '', 'minute', '鐘點（終點−起點）', ID)
    return None

def _率句整1(讀者, 句號, 句, s, 項們, 數們):
    import 每句出事實 as M
    簿 = 讀者.簿
    主 = _主(讀者, 句)
    ID = f'W{句號}.{len(簿.事實) + 1}'
    項們 = _格陣(s, 項們)
    if isinstance(項們, str):
        return 項們
    率們 = [(k, x) for k, x in enumerate(項們) if x.get('每')]
    if not 率們:
        if len(項們) == 1:
            if _付款錢(讀者, 項們[0], 句):
                return '世界事實·率：付款（有找零）不是率的總 → 讓給錢句'
            if 量綱(項們[0]['單位'])[0] == '美元貨幣' and _錢角色(句, 項們[0]['值']) == '找零' and any((_付款錢(讀者, d['項']) for d in _類狀(讀者, '錢'))):
                return '世界事實·率：找零（got $8 back）不是率的總 → 讓給錢句'
            施 = _新施事(讀者, 句, 項們[0])
            事件 = bool(施) or _失非率總(讀者, 句, 主, 項們[0])
            名 = None if 事件 else _補未知(讀者, 項們[0])
            if 名 is None:
                散們 = [d for d in _率狀(讀者) if d.get('散')]
                r均 = _均分句(讀者, 句號, 句, 主, ID, 項們[0], 數們[0], 散們)
                if r均 != '不歸':
                    return r均
                if 事件:
                    散們 = []
                if 散們 and _目標錢(項們[0]) and _前有錢(讀者):
                    散們 = []
                elif 散們 and (not (主 is None and _並列可開(讀者, 散們, 項們[0]))) and (not _各人時段可開(讀者, 散們, 主, 項們[0])):
                    if len(散們) != 1 or _綱同(散們[0]['單位'], 項們[0]['單位']):
                        return '世界事實·率：散量配不成一條率'
                    return _兩量(讀者, 句號, 主, ID, [散們[0], 項們[0]], [None, 數們[0]])
                if 量綱(項們[0]['單位'])[0] in ('美元貨幣', '比'):
                    return '世界事實·率：單獨一筆錢／百分比、前面沒有率在等 → 讓給錢句'
                if 主 is None and 散們:
                    r比 = _並列比差(讀者, 句號, ID, 項們[0], 數們[0])
                    if r比 != '不歸':
                        return r比
                名 = _開量(讀者, '散', 項們[0]['單位'], 項=項們[0])
                _率狀(讀者)[-1].update({'散': True, '主': 主, '向': _句向(句, 項們[0]['值'])})
                if (容向 := _容器主動向(讀者, 句, 主, 項們[0])):
                    _率狀(讀者)[-1].update({'主': None, '向': 容向})
                if 施:
                    _率狀(讀者)[-1]['施事'] = 施
            讀者.登記(句號, 數們[0], 名, 主 or '', _單(項們[0]['單位']), '率的量', ID)
            return None
        if len(項們) != 2:
            return '世界事實·率：沒有率、數又不是兩個'
        return _兩量(讀者, 句號, 主, ID, 項們, 數們)
    return _率一(讀者, 句號, 句, 主, ID, 項們, 數們, 率們)

def _均分表() -> dict:
    import 問句讀法
    return 問句讀法.載().get('均分組') or {}

def _均分句(讀者, 句號, 句, 主, ID, x, 數, 散們):
    表 = _均分表()
    if not 表 or x.get('每') or (not str(量綱(x['單位'])[0] or '').startswith('件:')):
        return '不歸'
    動 = '|'.join(map(re.escape, 表.get('動', [])))
    平 = '|'.join(map(re.escape, 表.get('平', [])))
    指 = '|'.join(map(re.escape, 表.get('指全', [])))
    低 = 句.lower().strip().rstrip('.!')
    被 = re.match('^(?:(?P<p>' + 指 + ')|(?:all (?:of )?)?(?:the|these|those) (?P<o>[a-z]+)) (?:are|were|get|got) (?:then )?(?:' + 動 + ')(?: (?:' + 平 + '))? into \\d+(?:\\.\\d+)? (?:(?:' + 平 + ') )?(?P<y>[a-z]+)(?: (?:' + 平 + '))?$', 低)
    主動 = re.match('^(?:[a-z]+ ){1,2}?(?:' + 動 + ') (?:(?P<p>' + 指 + '|all of (?:them|those|these))|(?:all (?:of )?)?(?:the|these|those) (?P<o>[a-z]+))(?: (?:' + 平 + '))? into \\d+(?:\\.\\d+)? (?:(?:' + 平 + ') )?(?P<y>[a-z]+)(?: (?:' + 平 + '))?$', 低)
    受 = '|'.join(map(re.escape, sorted(表.get('主數受', []), key=len, reverse=True)))
    主數 = re.match('^(?:the )?\\d+(?:\\.\\d+)? (?P<y>[a-z]+) (?:' + 動 + ') (?P<r>' + 受 + ') (?:' + 平 + ')$', 低) if 受 else None
    m = 被 or 主動 or 主數
    if not m or not re.search('\\b(?:' + 平 + ')\\b', 低):
        return '不歸'
    if _單(m['y']) != _單(x['單位']):
        return '不歸'
    if 主數 and (not 散們):
        名 = _開量(讀者, '散', x['單位'], 項=x)
        _率狀(讀者)[-1].update({'散': True, '主': None, '向': None, '均分組': True})
        讀者.均分 = {'組': 名, '部': [], '錢': True, '受': 主數['r'], '句': 句號}
        讀者.登記(句號, 數, 名, '', _單(x['單位']), '均分組數', ID)
        return None
    部 = [d for d in 散們 if not d.get('主') and d.get('向') is None and d.get('知') and str(量綱(d['單位'])[0] or '').startswith('件:')]
    if not 部 or len(部) != len(散們) or len(部) > 4:
        return '世界事實·率：均分的對象（They／them）對不上前面沒主人的件數量'
    if any((_單(d['單位']) == _單(x['單位']) for d in 部)):
        return '世界事實·率：均分的組跟被分的同物'
    if not 主數 and m['o']:
        o = _單(m['o'])
        if not all((_單(d['單位']) == o or _上位含(d['單位'], o) for d in 部)):
            return f"世界事實·率：均分的對象 the {m['o']} 對不上前面的量"
    名 = _開量(讀者, '散', x['單位'], 項=x)
    _率狀(讀者)[-1].update({'散': True, '主': None, '向': None, '均分組': True})
    讀者.均分 = {'組': 名, '部': [d['名'] for d in 部], '句': 句號}
    讀者.登記(句號, 數, 名, '', _單(x['單位']), '均分組數', ID)
    return None

def _上位含(小, 大) -> bool:
    try:
        from 分層 import 圈
        a, b = (_單(小), _單(大))
        return bool(圈.是子集(a, b) or 圈.是子集(a, 大))
    except Exception:
        return False

def _均分問(讀者, s, 量們):
    均 = getattr(讀者, '均分', None)
    if not 均:
        return '不歸'
    if 均.get('錢'):
        return _均分錢問(讀者, s, 量們, 均)
    m = re.match('(?i)^how many (?P<o>[a-z]+) (?:are|were|will be|would be|is) (?:there )?(?:in|on|at) each (?P<y>[a-z]+)\\??$', s.strip()) or re.match('(?i)^how many (?P<o>[a-z]+) (?:does|did|will|would) each (?P<y>[a-z]+) (?:have|get|contain|hold|receive)\\??$', s.strip())
    if not m:
        return '不歸'
    名單 = {d['名']: d for d in 量們}
    組 = 名單.get(均['組'])
    if not 組 or _單(m['y']) != _單(組['單位']):
        return '不歸'
    部 = [名單[n] for n in 均['部'] if n in 名單]
    if len(部) != len(均['部']) or {d['名'] for d in 量們} != {組['名']} | {d['名'] for d in 部}:
        return '世界事實·率：均分題還有別的量'
    o = _單(m['o'])
    if not (all((_單(d['單位']) == o for d in 部)) or (not any((_單(d['單位']) == o for d in 部)) and all((_上位含(d['單位'], m['o']) for d in 部)))):
        return f"世界事實·率：問的 {m['o']} 不是被均分的那些（或它們的總稱）"
    簿 = 讀者.簿
    if len(部) == 1:
        總 = 部[0]['名']
    else:
        總 = 簿.新量名('總')
        簿.量名[總] = None
        簿.事實.append(('加總', 'W均分總', 讀者.t, 總, [d['名'] for d in 部]))
    y = 簿.新量名('y')
    簿.量名[y] = None
    簿.量註[y] = '可數不可分'
    物 = 簿.物號(o)
    簿.事實.append(('比較', 'W均分', 讀者.t, 總, y, 物, '倍', 組['名']))
    簿.問 = y
    for d in 部 + [組]:
        d['散'] = False
    讀者.未接 = getattr(讀者, '未接', set()) - {組['名']} - {d['名'] for d in 部}
    return None

def _均分錢問(讀者, s, 量們, 均):
    表 = _均分表()
    付 = '|'.join(map(re.escape, 表.get('付問動', [])))
    m = re.match('(?i)^how much (?:money )?(?:does|did|will|would|should|must) each (?P<y>[a-z]+) (?:' + 付 + ')\\??$', s.strip()) if 付 else None
    if not m:
        return '不歸'
    名單 = {d['名']: d for d in 量們}
    組 = 名單.get(均['組'])
    if not 組 or _單(m['y']) != _單(組['單位']):
        return '不歸'
    if {d['名'] for d in 量們 if d.get('散')} - {組['名']}:
        return '世界事實·率：均分題還有別的量'
    未接 = set(getattr(讀者, '未接', set()) or set())
    錢們 = sorted({c.get('量名') or c.get('格') for c in 讀者.簿.數格.values() if (c.get('量名') or c.get('格')) in 未接 and c.get('物') == 'dollar'})
    if not 錢們:
        return '世界事實·率：均分的錢讀不出（前面沒有懸空的錢）'
    if len(錢們) > 1 and 均.get('受') not in set(表.get('錢總指', [])):
        return f"世界事實·率：分的是 {均.get('受')}，前面卻有 {len(錢們)} 筆錢（分哪筆讀不出）"
    if 未接 - set(錢們) - {組['名']}:
        return '世界事實·率：均分題還有別的懸空量'
    簿 = 讀者.簿
    if len(錢們) == 1:
        總 = 錢們[0]
    else:
        總 = 簿.新量名('總')
        簿.量名[總] = None
        簿.事實.append(('加總', 'W均分總', 讀者.t, 總, 錢們))
    y = 簿.新量名('y')
    簿.量名[y] = None
    簿.事實.append(('比較', 'W均分', 讀者.t, 總, y, 簿.物號('dollar'), '倍', 組['名']))
    簿.問 = y
    組['散'] = False
    讀者.未接 = 未接 - {組['名']} - set(錢們)
    return None

def _格陣(s, 項們):
    列 = [k for k, x in enumerate(項們) if _單(x['單位']) == 'row' and (not x.get('每'))]
    行 = [k for k, x in enumerate(項們) if _單(x['單位']) == 'column' and (not x.get('每'))]
    if not 列 or not 行:
        return 項們
    if len(列) != 1 or len(行) != 1 or len(項們) != 2:
        return '世界事實·率：列／行的數不只一組，格陣讀不出'
    m = re.search('(?i)\\bcolumns?\\s+of\\s+([a-z]+)\\b', s) or re.search('(?i)\\b([a-z]+s)\\b(?:\\s+(?:in|at|on|of|inside)\\s+(?:an?|the|this|that|his|her|their)\\s+[a-z]+)?\\s+(?:are|were)\\s+(?:neatly\\s+)?(?:arranged|set|placed|planted|laid|lined|organized|organised|displayed|stacked)\\b', s)
    if not m:
        return '世界事實·率：格陣排的是什麼物讀不出'
    x = 項們[行[0]]
    新 = dict(x, 單位=m.group(1).lower(), 每='row')
    return [新 if k == 行[0] else y for k, y in enumerate(項們)]

def _目標錢(x):
    詞 = set(x.get('詞') or [])
    return 量綱(x['單位'])[0] == '美元貨幣' and bool({'buy', 'afford', 'purchase'} & 詞) and bool({'so', 'to', 'order', 'can', 'could'} & 詞)

def _前有錢(讀者):
    return any((量綱(c.get('物'))[0] == '美元貨幣' or str(c.get('文', '')).startswith('$') for c in 讀者.簿.數格.values()))

def _兩量(讀者, 句號, 主, ID, 項們, 數們, 強制=False):
    簿 = 讀者.簿
    if any((量綱(x['單位'])[0] == '比' for x in 項們)):
        return '世界事實·率：有百分比，不是率（讓給錢句）'
    if not 強制 and (_前有錢(讀者) and any((_目標錢(x) for x in 項們)) or not any((量綱(x['單位'])[0] == '美元貨幣' for x in 項們))):
        for j, x in enumerate(項們):
            if x.get('散'):
                continue
            名 = _開量(讀者, '散', x['單位'], 項=x)
            _率狀(讀者)[-1]['散'] = True
            讀者.登記(句號, 數們[j], 名, 主 or '', _單(x['單位']), '率的量', ID)
        return None
    if True:
        時 = [k for k, x in enumerate(項們) if 量綱(x['單位'])[0] in _時綱]
        錢 = [k for k, x in enumerate(項們) if 量綱(x['單位'])[0] == '美元貨幣']
        if len(時) == 1 and len(錢) != 2:
            kd = 時[0]
            時段 = 項們[kd]
            if 時段.get('散') and 時段.get('主') and 主 and (時段['主'] != 主):
                return '世界事實·率：前句工時與本句施事不同，沒有共用時長依據'
        elif len(錢) == 1 and (not 時):
            kd = 1 - 錢[0]
        else:
            return '世界事實·率：兩個量哪個是底讀不出（不是時間、也不是錢）'
        kt = 1 - kd
        總項, 底項 = (項們[kt], 項們[kd])

        def 量(x, 前):
            if x.get('散'):
                x['散'] = False
                return x['名']
            return _開量(讀者, 前, x['單位'], 項=x)
        總 = 量(總項, '總')
        底 = 量(底項, '底')
        每 = _開量(讀者, '率', 總項['單位'], 每=_單(底項['單位']))
        物 = 簿.物號(_單(總項['單位']))
        簿.物註[物] = '可分'
        簿.事實.append(('比較', ID, 讀者.t, 總, 底, 物, '倍', 每))
        if 數們[kt] is not None:
            讀者.登記(句號, 數們[kt], 總, 主 or '', _單(總項['單位']), '率的總', ID)
        if 數們[kd] is not None:
            讀者.登記(句號, 數們[kd], 底, 主 or '', _單(底項['單位']), '率的底', ID)
        return None

def _率一(讀者, 句號, 句, 主, ID, 項們, 數們, 率們):
    import 每句出事實 as M
    簿 = 讀者.簿
    if len(率們) != 1:
        return '世界事實·率：一句有多個率（這一版不讀）'
    k, 率 = 率們[0]
    if isinstance(率['每'], list):
        return _率多底(讀者, 句號, 主, ID, 項們, 數們, k, 率)
    if len(項們) > 2:
        return '世界事實·率：一句有多個數（這一版不讀）'
    每 = 率['每']
    其他 = [(j, x) for j, x in enumerate(項們) if j != k]
    if 其他 and (not _綱同(其他[0][1]['單位'], 每)):
        return '世界事實·率：同句另一個數不是這個率的底'
    物總 = _單(率['單位'])
    件 = str(量綱(物總)[0]).startswith('件:')
    if 其他:
        j, 底項 = 其他[0]
        底 = _開量(讀者, '底', 底項['單位'], 項=底項)
        _買進帳(讀者, 句號, 句, 主, 數們[j], 底項, 物總)
        讀者.登記(句號, 數們[j], 底, 主 or '', _單(底項['單位']), '率的底', ID)
    else:
        持 = sorted({a for a, o in 讀者.見 if M._幹(o) == M._幹(每)})
        if len(持) > 1:
            return f'世界事實·率：帳上有 {len(持)} 個人有 {每}，底是誰的讀不出'
        if len(持) == 1 and (主 is None or 主 == 持[0]):
            主 = 持[0]
            人, 底物 = (簿.人號(主), 簿.物號(M._幹(每)))
            底 = f'{人}.{底物}'
            起 = [f for f in 簿.事實 if f[0] == '量' and f[3] == 人 and (f[4] == 底物)]
            移 = [f for f in 簿.事實 if f[0] == '移轉' and f[5] == 底物 and (人 in (f[3], f[4]))]
            錢帳 = 量綱(物總)[0] == '美元貨幣' and (主, 物總) in 讀者.見
            if not 錢帳 and 起 and isinstance(起[0][5], str) and (_知(簿, 起[0][5]) is None) and (len(移) == 1) and isinstance(移[0][6], Fraction):
                底 = 簿.新量名('件')
                _設(讀者, 底, {'值': 移[0][6], '單位': 每})
                讀者.率借 = list(getattr(讀者, '率借', [])) + [id(c) for c in 簿.數格.values() if c.get('物') and M._幹(str(c['物'])) == M._幹(每) and (Fraction(str(c['值'])) == 移[0][6])]
        elif len(持) == 1:
            return '世界事實·率：句子的主跟帳上有底的人不同'
        else:
            散d = [d for d in _率狀(讀者) if d.get('散') and _綱同(d['單位'], 每)]
            if len(散d) >= 2 and 件:
                return _率配散(讀者, 句號, ID, 率, 散d, 數們[k], 物總)
            散d = 散d[0] if len(散d) == 1 else None
            底 = _散底(讀者, 每) or _開量(讀者, '底', 每)
            if 散d and 件 and (not 主) and 散d.get('主') and (散d.get('向') in ('得', '失')) and ((散d['主'], 物總) in 讀者.見):
                總 = _開量(讀者, '總', 率['單位'])
                簿.事實.append(('率', ID, 讀者.t, 總, 底, 簿.物號(物總), _率份(讀者, _項式(讀者, 率)[0])))
                人 = 簿.人號(散d['主'])
                讀者.t += 1
                簿.事實.append(('移轉', f'{ID}m', 讀者.t, 人, '外', 簿.物號(物總), 總) if 散d['向'] == '失' else ('移轉', f'{ID}m', 讀者.t, '外', 人, 簿.物號(物總), 總))
                讀者.登記(句號, 數們[k], 總, 散d['主'], 物總, '率', ID)
                讀者.未接 = getattr(讀者, '未接', set()) - {總, 底}
                _率狀(讀者)[-1]['知'] = True
                return None
    物總號 = 簿.物號(物總)
    if 主 and 量綱(物總)[0] == '美元貨幣' and ((主, 物總) in 讀者.見) and 其他:
        t = 句.lower()
        出 = re.search('\\b(?:buy|buys|bought|purchase|purchases|purchased|spend|spends|spent|pay|pays|paid|orders?|ordered)\\b', t)
        進 = re.search('\\b(?:sell|sells|sold|earn|earns|earned|charges?|charged|receives?|received)\\b', t)
        if bool(出) == bool(進):
            return '世界事實·率：錢是付出還是收進讀不出（動詞）'
        人 = 簿.人號(主)
        總 = 簿.新量名('錢')
        簿.量名[總] = None
        簿.物註[物總號] = '可分'
        簿.事實.append(('率', ID, 讀者.t, 總, 底, 物總號, _率份(讀者, _式(讀者, 率['值'], 率['單位'], [物總])[0])))
        讀者.t += 1
        簿.事實.append(('移轉', f'{ID}m', 讀者.t, 人, '外', 物總號, 總) if 出 else ('移轉', f'{ID}m', 讀者.t, '外', 人, 物總號, 總))
        讀者.登記(句號, 數們[k], 總, 主, 物總, '單價', ID)
        讀者.未接 = getattr(讀者, '未接', set()) - {底}
        return None
    if 主 and 量綱(物總)[0] == '美元貨幣' and ((主, 物總) in 讀者.見) and ('.' in 底):
        人, 底物號 = (簿.人號(主), 簿.物號(M._幹(每)))
        移 = [f for f in 簿.事實 if f[0] == '移轉' and f[5] == 底物號 and (人 in (f[3], f[4]))]
        if not 移 or not isinstance(移[-1][6], (int, Fraction)):
            return f'世界事實·率：{主} 的 {每} 沒有買進／賣出那一筆，錢是付出還是收進讀不出'
        t句 = 句.lower()
        句出 = re.search('\\b(?:buy|buys|bought|purchase|purchases|purchased|spend|spends|spent|pay|pays|paid|orders?|ordered)\\b', t句)
        句進 = re.search('\\b(?:sell|sells|sold|earn|earns|earned|charges?|charged|receives?|received)\\b', t句)
        前買 = 移[-1][4] == 人
        if bool(句出) != bool(句進) and bool(句進) == 前買:
            if not (句進 and re.search('\\ball (?:of )?(?:the|his|her|their|them)\\b|\\bthem all\\b', t句)):
                return f'世界事實·率：本句動詞跟 {主} 最近那筆 {每} 的移轉方向相反，件數讀不出'
            起 = [f for f in 簿.事實 if f[0] == '量' and f[3] == 人 and (f[4] == 底物號)]
            if len(起) != 1 or not all((isinstance(f[6], (int, Fraction)) for f in 移)):
                return f'世界事實·率：{主} 的 {每} 帳讀不準，賣出全部是幾件讀不出'
            起值 = 起[0][5] if isinstance(起[0][5], (int, Fraction)) else _知(簿, 起[0][5])
            if 起值 is None:
                if re.search('(?i)\\b(?:some|several|a few|many|a number of)\\s+(?:[a-z]+\\s+)?' + re.escape(M._幹(每)), getattr(讀者, '原文', '') or ''):
                    return f'【規則守門】{主} 起始有 {每} 但沒給數，賣出全部是幾件讀不出'
                起值 = Fraction(0)
            件值 = Fraction(起值) + sum((Fraction(f[6]) if f[4] == 人 else -Fraction(f[6]) for f in 移))
            if 件值 <= 0:
                return f'世界事實·率：{主} 賣出全部 {每}，帳上沒有件數'
            件數 = 簿.新量名('件')
            簿.量名[件數] = 件值
            總 = 簿.新量名('錢')
            簿.量名[總] = None
            簿.物註[物總號] = '可分'
            讀者.t += 1
            簿.事實.append(('移轉', f'{ID}s', 讀者.t, 人, '外', 底物號, 件數))
            簿.事實.append(('率', ID, 讀者.t, 總, 件數, 物總號, _率份(讀者, _式(讀者, 率['值'], 率['單位'], [物總])[0])))
            讀者.t += 1
            簿.事實.append(('移轉', f'{ID}m', 讀者.t, '外', 人, 物總號, 總))
            讀者.登記(句號, 數們[k], 總, 主, 物總, '單價', ID)
            return None
        件數 = 簿.新量名('件')
        簿.量名[件數] = Fraction(移[-1][6])
        總 = 簿.新量名('錢')
        簿.量名[總] = None
        簿.物註[物總號] = '可分'
        簿.事實.append(('率', ID, 讀者.t, 總, 件數, 物總號, _率份(讀者, _式(讀者, 率['值'], 率['單位'], [物總])[0])))
        讀者.t += 1
        簿.事實.append(('移轉', f'{ID}m', 讀者.t, 人, '外', 物總號, 總) if 移[-1][4] == 人 else ('移轉', f'{ID}m', 讀者.t, '外', 人, 物總號, 總))
        讀者.登記(句號, 數們[k], 總, 主, 物總, '單價', ID)
        return None
    if 主 and 件:
        if (主, 物總) in 讀者.見:
            向 = _率帳向(句, 物總) if 底 not in getattr(讀者, '未接', set()) or _知(簿, 底) is not None else None
            if not 向:
                return f'世界事實·率：{主} 已經有 {物總} 的帳，率推出的量是加進去還是同一批讀不出'
            總 = _開量(讀者, '總', 率['單位'])
            簿.事實.append(('率', ID, 讀者.t, 總, 底, 物總號, _率份(讀者, _項式(讀者, 率)[0])))
            人 = 簿.人號(主)
            讀者.t += 1
            簿.事實.append(('移轉', f'{ID}m', 讀者.t, 人, '外', 物總號, 總) if 向 == '失' else ('移轉', f'{ID}m', 讀者.t, '外', 人, 物總號, 總))
            讀者.登記(句號, 數們[k], 總, 主, 物總, '率', ID)
            讀者.未接 = getattr(讀者, '未接', set()) - {總, 底}
            _率狀(讀者)[-1]['知'] = True
            return None
        流向 = _率帳向(句, 物總) if _流非持有(讀者, 句號, 主, 物總) and (底 not in getattr(讀者, '未接', set()) or _知(簿, 底) is not None) else None
        if 流向:
            總 = _開量(讀者, '總', 率['單位'])
            簿.事實.append(('率', ID, 讀者.t, 總, 底, 物總號, _率份(讀者, _項式(讀者, 率)[0])))
            讀者.移轉(句號, (None, None, 總, ''), 主 if 流向 == '失' else '外', '外' if 流向 == '失' else 主, 物總, '給出' if 流向 == '失' else '收到')
            讀者.登記(句號, 數們[k], 總, 主, 物總, '率', ID)
            讀者.未接 = getattr(讀者, '未接', set()) - {總, 底}
            _率狀(讀者)[-1]['知'] = True
            return None
        總 = f'{簿.人號(主)}.{物總號}'
        讀者.見.add((主, 物總))
        讀者.物最近 = 物總
        _率狀(讀者).append({'名': 總, '單位': 率['單位'], '每': None, '知': True, '帳': True})
    else:
        總 = _開量(讀者, '總', 率['單位'])
    if not 件:
        簿.物註[物總號] = '可分'
    簿.事實.append(('率', ID, 讀者.t, 總, 底, 物總號, _率份(讀者, _項式(讀者, 率)[0])))
    讀者.登記(句號, 數們[k], 總, 主 or '', 物總, '率', ID)
    return None

def _率帳向(句: str, 物: str) -> str | None:
    import 每句出事實 as M
    m = re.search('\\$?\\d', 句)
    if not m:
        return None
    前 = re.findall('[A-Za-z]+', 句[:m.start()])
    if not 前 or 前[-1].lower() in ('was', 'were', 'is', 'are', 'been', 'be'):
        return None
    for w in reversed(前):
        w = w.lower()
        if M._材料耗用(w, 物):
            return '失'
        向 = M._方向().get(w)
        if 向 in ('得', '失'):
            return 向
    return None

def _流非持有(讀者, 句號, 主, 物) -> bool:
    import 每句出事實 as M
    句們 = list(getattr(讀者, '句們', None) or [])
    if 句們 and (re.search('\\b' + M._起詞, 句們[-1], re.I) or re.search('\\b' + M._句尾起 + '\\s*\\?\\s*$', 句們[-1], re.I)):
        return True
    動 = '|'.join(map(re.escape, _並列表().get('另一持有動') or []))
    if not 動 or not 主:
        return False
    誰 = {str(主).lower(), 'he', 'she', 'they'}
    幹 = M._幹(_單(物))
    for s in 句們[句號 + 1:-1]:
        for m in re.finditer('\\b([a-z]+)\\s+(?:now\\s+|still\\s+)?(?:' + 動 + ')\\s+\\d[\\d,.]*\\s+(?:[a-z]+\\s+){0,2}?([a-z]+)', s.lower()):
            if m.group(1) in 誰 and M._幹(m.group(2)) == 幹:
                return True
    return False

def _買進帳(讀者, 句號, 句, 主, x, 項, 物總):
    import 每句出事實 as M
    句主 = getattr(讀者, '_句主', None)
    if not 主 and 句主 and (句主[0] == 句號):
        主, 句 = (句主[1], 句主[2])
    if not 主 or 量綱(物總)[0] != '美元貨幣' or str(量綱(項['單位'])[0])[:2] != '件:':
        return
    try:
        import 骨架 as G
        骨 = G.骨架(句.strip())
    except Exception:
        return
    物 = M._幹(項['單位'])
    受 = [d for d in (骨 or {}).get('受體') or [] if d.get('數') is not None and Fraction(str(d['數'])) == 項['值'] and (d.get('類') != '錢')]
    if len(受) == 1 and 受[0].get('向') == '得':
        讀者.移轉(句號, x, '外', 主, 物, '收到')

def _受向(句, 值):
    try:
        import 骨架 as G
        骨 = G.骨架(句.strip())
    except Exception:
        return None
    受 = [d for d in (骨 or {}).get('受體') or [] if d.get('數') is not None and Fraction(str(d['數'])) == Fraction(str(值)) and (d.get('類') != '錢')]
    return 受[0].get('向') if len(受) == 1 else None

def _句向(句, 值):
    向 = _受向(句, 值)
    if 向 is None:
        import 每句出事實 as M
        自 = {M._向表('自變動向').get(w) for w in re.findall('[a-z]+', 句.lower())} - {None}
        if not 自:
            分們 = [w for m in re.finditer('\\b(?:is|are|was|were)\\s+(?:then\\s+|also\\s+)?([a-z]+)(?:\\s+and\\s+(?:then\\s+)?([a-z]+))?', 句.lower()) for w in m.groups() if w]
            自 = {M._向表('被動動向').get(w) for w in 分們 if not w.endswith('ing') and (not w.endswith('s'))} - {None}
        向 = 自.pop() if len(自) == 1 else None
    return 向

def _每在後(句, 值) -> bool:
    import 吸附 as _A
    典 = _A._詞典()
    低 = ' '.join(re.findall('[a-z]+|\\d+(?:\\.\\d+)?', 句.lower()))
    m = re.search('(?<![\\d.])' + re.escape(str(值)) + '(?![\\d.])', 低)
    if not m:
        return False
    return any(('吸附·每' in 典.get((w,), []) for w in 低[m.end():].split()))

def _率配散(讀者, 句號, ID, 率, 散們, x, 物總):
    import 每句出事實 as M
    簿 = 讀者.簿
    物們 = []
    for d in 散們:
        詞 = list(d.get('詞') or [])
        if 'of' not in 詞:
            return '世界事實·率：散量沒寫裝的是什麼（N 容器 of X），一條率配不了多個散量'
        後 = 詞[len(詞) - 詞[::-1].index('of'):]
        if not 後 or M._幹(後[-1]) != M._幹(物總):
            return f"世界事實·率：散量裝的 {' '.join(後)} 跟率的物 {物總} 對不上"
        物們.append(讀者.物名(' '.join(後)))
    if len(set(物們)) != len(物們):
        return '世界事實·率：多個散量裝的是同一種物，率的總要接哪一筆讀不出'
    份 = _率份(讀者, _項式(讀者, 率)[0])
    總們 = []
    for j, (d, 物) in enumerate(zip(散們, 物們)):
        總 = _開量(讀者, '總', 率['單位'])
        總們.append(總)
        d['散'] = False
        簿.事實.append(('率', f'{ID}.{j}', 讀者.t, 總, d['名'], 簿.物號(物), 份))
    讀者.登記(句號, x, 總們[0], '', 物總, '率', ID)
    return None

def 懸空接起始(讀者):
    簿 = 讀者.簿
    未 = set(getattr(讀者, '未接', set()) or ())
    if not 未:
        return
    for d in list(_率狀(讀者)):
        名 = d['名']
        if 名 not in 未:
            continue
        率行 = [f for f in 簿.事實 if f[0] == '率' and f[3] == 名]
        if len(率行) == 1 and (not d['知']):
            底 = 率行[0][4]
            if not (isinstance(底, str) and '.' not in 底 and (_知(簿, 底) is not None)):
                continue
            物號, 用 = (率行[0][5], {名, 底})
        elif d.get('散') and d['知'] and (not d.get('每')) and (not d.get('主')) and (not d.get('向')) and ('there' in (d.get('詞') or [])[:3]):
            物號, 用 = (簿.物.get(讀者.物名(d['單位'])), {名})
            if 物號 is None:
                continue
            if d.get('t') and _末量句(d.get('詞')):
                continue
            詞 = [w.lower() for w in d.get('詞') or []]
            單 = str(d['單位']).lower().split()[-1:] or ['']
            if 單[0] in 詞:
                修 = [w for w in 詞[2:詞.index(單[0])] if w not in ('also', 'still', 'now', 'only', 'exactly', 'about', 'a', 'total', 'of')]
                if 修 and (not all((w in 讀者.物名(d['單位']).split() for w in 修))):
                    continue
        else:
            continue
        量行 = [f for f in 簿.事實 if f[0] == '量' and f[4] == 物號]
        持 = {f[3] for f in 量行} | {x for f in 簿.事實 if f[0] == '移轉' and f[5] == 物號 for x in (f[3], f[4]) if x not in ('外', '*')}
        起 = [f for f in 量行 if f[2] == 0 and isinstance(f[5], str) and ('.' not in f[5]) and (_知(簿, f[5]) is None)]
        if len(起) != 1 or len(持) != 1:
            continue
        if any((f[0] in ('比較', '加總', '率') and 起[0][5] in [str(y) for y in f[3:5]] for f in 簿.事實)):
            continue
        if len(率行) == 1 and (not d.get('散')) and _新施事移們(讀者, 率行[0], 物號):
            continue
        簿.事實.append(('比較', f'W接.{名}', 0, 起[0][5], 名, 物號, '倍', Fraction(1)))
        if d.get('散'):
            d['散'] = False
        未 -= 用
    讀者.未接 = 未

def _散底(讀者, 每):
    候 = [d for d in _率狀(讀者) if d.get('散') and _綱同(d['單位'], 每)]
    if len(候) != 1:
        return None
    候[0]['散'] = False
    return 候[0]['名']

def _帳底(讀者, 每):
    import 每句出事實 as M
    簿 = 讀者.簿
    持 = sorted({a for a, o in 讀者.見 if a and _單(o) == _單(每)})
    if len(持) != 1:
        return None
    人, 物 = (簿.人.get(持[0]), 簿.物.get(M._幹(每)) or 簿.物.get(_單(每)))
    if 人 is None or 物 is None:
        return None
    起 = [f for f in 簿.事實 if f[0] == '量' and f[2] == 0 and (f[3] == 人) and (f[4] == 物)]
    if len(起) != 1 or not (isinstance(起[0][5], (int, Fraction)) or _知(簿, 起[0][5]) is not None):
        return None
    return f'{人}.{物}'

def _率多底(讀者, 句號, 主, ID, 項們, 數們, k, 率):
    簿 = 讀者.簿
    每們 = 率['每']
    if len(每們) != 2:
        return '世界事實·率：三重以上分母（這一版不讀）'
    其他 = [(j, x) for j, x in enumerate(項們) if j != k]
    底們 = []
    for w in 每們:
        同 = [(j, x) for j, x in 其他 if _綱同(x['單位'], w)]
        if len(同) == 1:
            j, x = 同[0]
            其他.remove(同[0])
            名 = _開量(讀者, '底', x['單位'], 項=x)
            讀者.登記(句號, 數們[j], 名, 主 or '', _單(x['單位']), '率的底', ID)
            底們.append(名)
        elif 同:
            return f'世界事實·率：同句有多個 {w}，底讀不出'
        else:
            底們.append(_散底(讀者, w) or _帳底(讀者, w) or _開量(讀者, '底', w))
    if 其他:
        return '世界事實·率：同句還有不是底的數'
    物總 = _單(率['單位'])
    物總號 = 簿.物號(物總)
    if not str(量綱(物總)[0]).startswith('件:'):
        簿.物註[物總號] = '可分'
    中 = 簿.新量名('中')
    簿.量名[中] = None
    總 = _開量(讀者, '總', 率['單位'])
    簿.事實.append(('率', ID, 讀者.t, 中, 底們[0], 物總號, _率份(讀者, _項式(讀者, 率)[0])))
    簿.事實.append(('比較', f'{ID}b', 讀者.t, 總, 中, 物總號, '倍', 底們[1]))
    讀者.登記(句號, 數們[k], 總, 主 or '', 物總, '率', ID)
    return None

def _錢角色(句, 值):
    try:
        import 骨架 as G
        角們 = {d['角色'] for d in G.錢角色(句 or '') if Fraction(str(d['值'])) == Fraction(str(值))}
    except Exception:
        return None
    return 角們.pop() if len(角們) == 1 else None

def _付款錢(讀者, x, 句=None):
    角 = x.get('錢角色') or (_錢角色(句, x['值']) if 句 else None)
    return 角 == '交款' and 量綱(x['單位'])[0] == '美元貨幣'

def _率找零(讀者, d):
    import 每句出事實 as M
    我的 = {e['名'] for e in _率狀(讀者)}
    句們 = M._句們(讀者.原文 or '')
    付們, 找們 = ([], [])
    for (i, 起), c in 讀者.簿.數格.items():
        if c.get('格') in 我的 or not 0 <= i < len(句們):
            continue
        if not (str(c.get('文', '')).startswith('$') or 量綱(c.get('物'))[0] == '美元貨幣'):
            continue
        角 = _錢角色(句們[i], c['值'])
        if 角 == '找零':
            找們.append(c)
        elif 角 == '交款':
            付們.append(c)
    if len(付們) != 1 or len(找們) != 1:
        return False
    簿 = 讀者.簿
    名們 = []
    for c in (付們[0], 找們[0]):
        名 = 簿.新量名('錢')
        _設(讀者, 名, {'值': c['值'], '單位': 'dollars'})
        名們.append(名)
    簿.事實.append(('加總', 'W找零', 讀者.t, 名們[0], [d['名'], 名們[1]]))
    讀者.未接 = getattr(讀者, '未接', set()) - {付們[0].get('格'), 找們[0].get('格')}
    讀者.率借 = getattr(讀者, '率借', []) + [id(付們[0]), id(找們[0])]
    return True

def _借帳數(讀者):
    我的 = {d['名'] for d in _率狀(讀者)}
    付格 = {d['名'] for d in _類狀(讀者, '錢')}
    for d in _率狀(讀者):
        if d['知'] or d['每'] or d.get('連'):
            continue
        單 = lambda c: 'dollars' if str(c.get('文', '')).startswith('$') else c.get('物')
        if 量綱(d['單位'])[0] == '美元貨幣' and _率找零(讀者, d):
            d['連'] = True
            continue
        率行 = [f for f in 讀者.簿.事實 if f[0] == '率' and f[3] == d['名']]
        if len(率行) == 1 and _新施事移們(讀者, 率行[0], 率行[0][5]):
            continue
        已借 = set(getattr(讀者, '率借', []))
        候 = [c for c in 讀者.簿.數格.values() if c.get('格') not in 我的 and c.get('格') not in 付格 and (id(c) not in 已借) and _綱同(單(c), d['單位'])]
        if len(候) == 1:
            _設(讀者, d['名'], {'值': 候[0]['值'], '單位': 單(候[0])})
            d['知'] = True
            讀者.率借 = getattr(讀者, '率借', []) + [id(候[0])]

def 率問(讀者, 問句):
    import copy
    快 = copy.deepcopy(_率狀(讀者))
    r = _率問(讀者, 問句)
    if r is not None:
        讀者.率量 = 快
    return r

def _率合計問(讀者, s, 量們):
    s0 = s.strip()
    m和 = re.match('(?i)^how many (?P<o>[a-z]+(?: [a-z]+)?) (?:do|did|will|can|could|would) (?:(?P<a>[A-Z][a-z]+) and (?P<b>[A-Z][a-z]+)|they|they both|both of them|the two of them) (?P<v>[a-z]+) (?:together|in total|altogether|combined|in all)\\??$', s0)
    m差 = re.match('(?i)^how many more (?P<o>[a-z]+(?: [a-z]+)?) (?:does|did|will|can|could|would) (?P<a>[A-Z][a-z]+) (?P<v>[a-z]+) than (?P<b>[A-Z][a-z]+)(?: does| did| will| can| could| would)?\\??$', s0)
    m單 = re.match('(?i)^how many (?P<o>[a-z]+(?: [a-z]+)?) (?:does|did|will|can|could|would) (?P<a>[A-Z][a-z]+) (?P<v>[a-z]+)(?: in total| altogether| in all)?\\??$', s0)
    m = m和 or m差 or m單
    if not m:
        return '不歸'
    簿 = 讀者.簿
    率行 = [f for f in 簿.事實 if f[0] == '率']
    名單 = {d['名']: d for d in 量們}
    if len(率行) != 2:
        return '不歸'
    主 = {}
    for f in 率行:
        文們 = {(名單.get(f[3]) or {}).get('主文'), (名單.get(f[4]) or {}).get('主文')} - {None, ''}
        if len(文們) != 1:
            return '不歸'
        主[文們.pop()] = f
    if len(主) != 2:
        return '不歸'
    if m is m單:
        a = m['a'].lower()
        if a not in 主:
            return '不歸'
        b = next((x for x in 主 if x != a))
    elif m['a']:
        a, b = (m['a'].lower(), m['b'].lower())
        if {a, b} != set(主):
            return f"世界事實·率：問句問 {m['a']}、{m['b']}，題身的率是 {sorted(主)} 的"
    else:
        a, b = sorted(主)
    問單 = _單(m['o'].split()[-1])
    if any((_單((名單.get(f[3]) or {}).get('單位') or '') != 問單 for f in 率行)) or 率行[0][5] != 率行[1][5]:
        return '不歸'
    率名 = {x for f in 率行 for x in (f[3], f[4])}
    散們 = [d for d in 量們 if d.get('散') and d['名'] not in 率名 and (not (m is m單 and (d.get('主') or '').lower() == b))]
    共詞 = {'both', 'each', 'they', 'them', 'all'}
    配 = []
    用 = set()
    for 文, f in 主.items() if m is not m單 else [(a, 主[a])]:
        if _知(簿, f[4]) is not None:
            continue
        u = (名單.get(f[4]) or {}).get('單位') or ''
        同 = [d for d in 散們 if _綱同(d['單位'], u)]
        己 = [d for d in 同 if not 共詞 & set(d.get('詞') or []) and (d.get('主') or '').lower() == 文]
        共 = [d for d in 同 if 共詞 & set(d.get('詞') or [])]
        候 = 己 if 己 else 共
        if len(候) != 1 or (己 and 共):
            return '世界事實·率：每個人的時間對不上唯一一段'
        配.append((f[4], 候[0]['名']))
        用.add(候[0]['名'])
    if not 配 or {d['名'] for d in 散們} - 用:
        return '不歸'
    for 底, 散 in 配:
        簿.事實.append(('加總', 'W合底', 讀者.t, 底, [散]))
    if m is m單:
        簿.問 = 主[a][3]
        他時 = {d['名'] for d in 量們 if d.get('散') and (d.get('主') or '').lower() == b and (量綱(d['單位'])[0] == '時間')}
        讀者.未接 = getattr(讀者, '未接', set()) - 率名 - 用 - 他時
        return None
    g = 簿.新量名('g')
    簿.量名[g] = None
    總a, 總b = (主[a][3], 主[b][3])
    簿.事實.append(('加總', 'W問合', 讀者.t, g, [總a, 總b]) if m和 else ('加總', 'W問差', 讀者.t, 總a, [總b, g]))
    簿.問 = g
    讀者.未接 = getattr(讀者, '未接', set()) - 率名 - 用
    return None
只是一筆進出 = '【關係讀錯】問的是有幾個，這條率算的只是帳上一筆進出'

def _率問(讀者, 問句):
    量們 = _率狀(讀者)
    if not 量們:
        return '世界事實·率：沒有率句，問句不歸率'
    r = _率合計問(讀者, _題正規(問句), 量們)
    if r != '不歸':
        return r
    r = _施事合計問(讀者, _題正規(問句), 量們)
    if r != '不歸':
        return r
    r = _均分問(讀者, _題正規(問句), 量們)
    if r != '不歸':
        return r
    不合 = _率主限不合(讀者, 問句)
    if 不合:
        return 不合
    混 = _錢單位混問(讀者, 問句)
    if 混:
        return 混
    s = _題正規(問句)
    問 = _讀問(s, s)
    r = _單價問(讀者, s, 量們)
    if r != '不歸':
        return r
    r = _整除問(讀者, s, 問)
    if r != '不歸':
        return r
    if (問 is None or not 問.get('單位')) and re.search('(?i)\\bhow long\\b', s):
        時們 = {_單(d['單位']) for d in 量們 if not d['知'] and 量綱(d['單位'])[0] == '時間'}
        if len(時們) == 1:
            問 = {'單位': 時們.pop() + 's', '每': None, '詞': s.lower().split(), '剩': False}
    if 問 is None or not 問.get('單位'):
        import 問句讀法
        for 殼, 綱 in 問句讀法.載().get('量綱殼', {}).items():
            if re.search('(?i)\\b' + re.escape(殼) + '\\b', s):
                單們 = {_單(d['單位']) for d in 量們 if not d['知'] and str(量綱(d['單位'])[0]).startswith(綱)}
                if len(單們) == 1:
                    問 = {'單位': 單們.pop() + 's', '每': None, '詞': s.lower().split(), '剩': False}
                break
    r = _並列問(讀者, s, 問, 量們)
    if r != '不歸':
        return r
    有鈔 = any((_單(d['單位']) in ('bill', 'note') for d in 量們))
    if 問 and 問.get('剩') and (re.search('(?i)\\b(?:change|back)\\b', s) or (有鈔 and re.search('(?i)\\bleft\\b', s))) and (有鈔 or any((_付款錢(讀者, d['項']) for d in _類狀(讀者, '錢')))):
        問 = dict(問, 剩=False)
    r = _率剩問(讀者, s, 問, 量們)
    if r != '不歸':
        return r
    if 問 is None or 問.get('剩') or (not 問.get('單位')):
        return '世界事實·率：問句讀不出所求或問剩下'
    if re.search('(?i)\\bhow many (?:more|fewer)\\b.*\\bthan\\b', s) and any((d.get('散') for d in 量們)):
        return '世界事實·率：比較差問句、還有沒配成率的散量（兩人各自的率），這版不讀'
    項們 = _句項(s, 是問句=True)
    if 項們 is None:
        return '世界事實·率：問句的數讀不出單位'
    散們 = [d for d in 量們 if d.get('散')]
    if len(散們) == 2 and len(項們) == 1 and (not 項們[0].get('每')) and (not 問.get('每')) and (not any((not d['知'] for d in 量們))):
        底們 = [d for d in 散們 if _綱同(d['單位'], 項們[0]['單位'])]
        總們 = [d for d in 散們 if _綱同(d['單位'], 問['單位'])]
        if len(底們) == 1 and len(總們) == 1 and (底們[0] is not 總們[0]):
            if 量綱(總們[0]['單位'])[0] in _時綱 and _施事(底們[0]['單位']):
                return f"世界事實·率：{底們[0]['單位']} 是做事的人／機器、{總們[0]['單位']} 是時間＝工作量反比，這版不讀"
            r = _兩量(讀者, -1, None, 'W問散', [總們[0], 底們[0]], [None, None], 強制=True)
            if r:
                return r
            量們 = _率狀(讀者)
    for x in 項們:
        if x.get('每') or (_補未知(讀者, x) is None and _套率(讀者, x) is None and (_補全時底(讀者, x) is None) and (_反套率(讀者, x) is None)):
            return '世界事實·率：問句的數對不上唯一的未知率量'
    散們 = [d for d in 量們 if d.get('散')]
    if len(散們) == 2 and 問.get('每') and (not any((not d['知'] for d in 量們))):
        r = _兩量(讀者, -1, None, 'W問散', 散們, [None, None], 強制=True)
        if r:
            return r
        量們 = _率狀(讀者)
    散們 = [d for d in 量們 if d.get('散')]
    if len(量們) == 1 and len(散們) == 1 and 散們[0]['知'] and (not 項們) and (not 問.get('每')) and _綱同(散們[0]['單位'], 問['單位']) and (not str(量綱(問['單位'])[0]).startswith('件:')) and (_單(問['單位']) != _單(散們[0]['單位']) or 散們[0].get('鐘點')) and all((c.get('格') == 散們[0]['名'] for c in 讀者.簿.數格.values())):
        d, 簿 = (散們[0], 讀者.簿)
        物 = 簿.物號(_單(問['單位']))
        簿.物註[物] = '可分'
        簿.量名['答'] = None
        _設(讀者, '換', dict(問, 值=1))
        簿.事實.append(('比較', 'W問', 讀者.t, d['名'], '答', 物, '倍', '換'))
        簿.問 = '答'
        d['散'] = False
        讀者.未接 = getattr(讀者, '未接', set()) - {d['名']}
        return None
    if 散們:
        r = _時長和問(讀者, s, 問, 項們, 量們, 散們)
        if r != '不歸':
            return r
        return '世界事實·率：還有沒進率的題給量'
    _借帳數(讀者)
    未 = [d for d in 量們 if not d['知'] and (not d.get('連'))]
    略 = []
    if 問 and (not 問.get('每')) and (未 or len(_帳率們(讀者, 未)) == 2):
        r = _率差問(讀者, s, 問, 未)
        if r != '不歸':
            return r
    if 問 and (not 問.get('每')) and (not re.search('\\b(?:from|only|just|each|per)\\b', s.lower())):
        未, 略 = _率實購(讀者, s, 未)
        if 未 is None:
            return 略
    r = _率找問(讀者, s, 問, 未)
    if r != '不歸':
        return r
    r = _率和問(讀者, s, 問, 未, 單=bool(略))
    if r != '不歸':
        return r
    if re.search('(?i)\\b(?:more|less|fewer)\\b.*\\bthan\\b|\\b(?:farther|further)\\b', s):
        return '世界事實·率：比較差問句沒讀成兩條率的差（不拿單一條率答）'
    候 = [d for d in 量們 if _項綱同(問, d['單位'], d['每']) and (not 未 or not d['知'])]
    if len(未) > 1 or len(候) != 1 or (未 and 候[0] is not 未[0]):
        return '世界事實·率：所求對不上唯一的率量（或還有別的未知）'
    簿 = 讀者.簿
    號名 = {v: k for k, v in (getattr(簿, '物', {}) or {}).items()}
    for f in 簿.事實:
        if f[0] == '率' and len(f) > 4 and (f[3] == 候[0]['名']):
            底名 = 號名.get(str(f[4]).split('@')[0].split('.')[-1])
            if 底名:
                提 = lambda w: bool(re.search('(?i)\\b' + re.escape(w.split()[-1]) + '(?:s|es)?\\b', s))
                別 = [n for n in 號名.values() if n != 底名 and (not 提(底名)) and 提(n) and (_單(n) != _單(問.get('單位') or ''))]
                if 別:
                    return f'世界事實·率：問的是 {別[0]}，率量的底是 {底名}'
    錯 = _花費問對人(讀者, s, 候[0]['名'])
    if 錯:
        return 錯
    if any((f[0] == '移轉' and f[6] == 候[0]['名'] for f in 簿.事實)) and re.search(f"(?i)\\b(?:does|do|did|will) .+ (?:{'|'.join(_主限表()['問有動詞'])})\\b|\\bleft\\b", s):
        return 只是一筆進出
    簿.量名['答'] = None
    _設(讀者, '換', dict(問, 值=1))
    物 = 簿.物號(_單(問['單位']))
    if not str(量綱(問['單位'])[0]).startswith('件:') or 問.get('每'):
        簿.物註[物] = '可分'
    簿.事實.append(('比較', 'W問', 讀者.t, 候[0]['名'], '答', 物, '倍', '換'))
    簿.問 = '答'
    連 = {候[0]['名']}
    變 = True
    while 變:
        變 = False
        for f in 簿.事實:
            名們 = {str(x) for x in f[3:] if isinstance(x, str)} | {str(y) for x in f[3:] if isinstance(x, list) for y in x}
            if 名們 & 連 and (not 名們 <= 連):
                連 |= 名們
                變 = True
    借 = set(getattr(讀者, '率借', []))
    別人 = [c for c in 簿.數格.values() if c.get('格') not in {d['名'] for d in 量們} | getattr(讀者, '率無關', set()) | 連 and id(c) not in 借]
    if 別人 and (not any(('.' in x for x in 連))):
        return '世界事實·率：帳上的題給數沒接到所求（' + '、'.join((str(c.get('文')) for c in 別人[:3])) + '）'
    用過 = {str(x) for g in 簿.事實 if g[0] != '率' for x in g[3:] if isinstance(x, str)} | {str(y) for g in 簿.事實 if g[0] != '率' for x in g[3:] if isinstance(x, list) for y in x}
    別率 = [f for f in 簿.事實 if f[0] == '率' and len(f) > 5 and (f[5] == 物) and (f[3] != 候[0]['名']) and (str(f[3]) not in 用過)]
    if 別率 and (not _問單主(s)):
        return '世界事實·率：還有別條同物的率沒接到所求（問句沒點名是誰的）'
    讀者.未接 = getattr(讀者, '未接', set()) - 連
    return None

def _套率(讀者, x):
    率們 = [d for d in _率狀(讀者) if d.get('每') and _綱同(d['每'], x['單位'])]
    if len(率們) != 1:
        return None
    d = 率們[0]
    簿 = 讀者.簿
    if not d['知']:
        定 = any((f[0] == '比較' and f[-1] == d['名'] and all((_知(簿, n) is not None or '.' in str(n) for n in (f[3], f[4]))) for f in 簿.事實))
        if not 定:
            return None
        d['知'] = True
    底 = _開量(讀者, '底', x['單位'], 項=x)
    總 = _開量(讀者, '總', d['單位'])
    物 = 簿.物號(_單(d['單位']))
    if not str(量綱(d['單位'])[0]).startswith('件:'):
        簿.物註[物] = '可分'
    簿.事實.append(('比較', f'W問套{總}', 讀者.t, 總, 底, 物, '倍', d['名']))
    讀者.未接 = getattr(讀者, '未接', set()) - {底, d['名']}
    return 總

def _並列問(讀者, s, 問, 量們):
    if len(量們) < 2 or not all((d.get('散') and d['知'] and d.get('頭') and (not d.get('每')) for d in 量們)):
        return '不歸'
    名們 = {d['名'] for d in 量們}
    簿 = 讀者.簿
    if not all((c.get('格') in 名們 | {d.get('差名') for d in 量們} for c in 簿.數格.values())):
        return '不歸'
    if len(量們) == 2:
        r = _散比較差問(讀者, s, 量們)
        if r != '不歸':
            return r
    return _散並列和問(讀者, s, 問, 量們)

def _散比較差問(讀者, s, 量們):
    import 規則語言 as 規語
    多 = '(?:' + 規語.編譯('吸附·較多') + '|' + 規語.編譯('吸附·較少') + ')'
    m = re.search('(?i)\\bhow many (' + 多 + ') ([a-z][a-z ]*?) (?:are|were) there than ([a-z][a-z ]*?)\\s*\\?\\s*$', s)
    if not m:
        return '不歸'
    少 = m.group(1).lower() in set(規語.說法('吸附·較少'))
    對們 = []
    for 片 in (m.group(2), m.group(3)):
        詞 = 片.lower().split()
        頭, 飾 = (_單(詞[-1]), set(詞[:-1]) - {'the'})
        候 = [d for d in 量們 if d.get('頭') == 頭 and 飾 <= set(d.get('飾') or [])]
        if len(候) != 1:
            return f'世界事實·率：比較差的「{片}」對不上恰好一個散量'
        對們.append(候[0])
    x, y = 對們
    if x is y:
        return '世界事實·率：比較差兩邊對上同一個散量'
    大, 小 = (y, x) if 少 else (x, y)
    簿 = 讀者.簿
    vb, vs = (_知(簿, 大['名']), _知(簿, 小['名']))
    if vb is None or vs is None or vb <= vs:
        return '世界事實·率：比較差不是正的'
    差 = 簿.新量名('差')
    簿.量名[差] = None
    物 = 簿.物號(_單(大['單位']))
    簿.事實.append(('比較', 'W散差', 讀者.t, 大['名'], 差, 物, '差', 小['名']))
    簿.問 = 差
    for d in 量們:
        d['散'] = False
    讀者.未接 = getattr(讀者, '未接', set()) - {d['名'] for d in 量們}
    return None

def _散並列和問(讀者, s, 問, 量們):
    表 = _並列表()
    a = 量們[0]
    if any((d.get('頭') != a.get('頭') or not _綱同(a['單位'], d['單位']) for d in 量們)):
        return '不歸'
    兩 = '|'.join((re.escape(w) for w in 表.get('兩個詞', [])))
    m = re.search('(?i)\\b(?:the (?:' + 兩 + ')|both(?: the)?) ([a-z]+)\\b', s) if len(量們) == 2 else None
    if not m:
        mn = re.search('(?i)\\b(?:all )?the (?:(\\d+) )?([a-z]+s)\\b', s)
        if mn and (mn.group(1) is None or int(mn.group(1)) == len(量們)):
            m = re.match('(.*)', mn.group(2))
    if not m or _單(m.group(1)) != a['頭']:
        return '不歸'
    if not any((re.search('(?i)\\b' + re.escape(w) + '\\b', s) for w in 表.get('合計詞', []))):
        return '不歸'
    if 問 and 問.get('單位') and (not 問.get('每')):
        if not _綱同(問['單位'], a['單位']):
            return '不歸'
    elif re.search('(?i)\\bhow long\\b', s) and all((_單(a['單位']) == _單(d['單位']) for d in 量們)):
        問 = {'單位': a['單位'], '每': None, '詞': s.lower().split(), '剩': False}
    else:
        return '不歸'
    簿 = 讀者.簿
    名們 = [d['名'] for d in 量們]
    總 = 簿.新量名('總')
    簿.量名[總] = None
    簿.事實.append(('加總', 'W問並列和', 讀者.t, 總, sorted(名們)))
    簿.量名['答'] = None
    _設(讀者, '換', dict(問, 值=1))
    物 = 簿.物號(_單(問['單位']))
    簿.物註[物] = '可分'
    簿.事實.append(('比較', 'W問', 讀者.t, 總, '答', 物, '倍', '換'))
    簿.問 = '答'
    for d in 量們:
        d['散'] = False
    讀者.未接 = getattr(讀者, '未接', set()) - set(名們)
    return None

def _時長和問(讀者, s, 問, 項們, 量們, 散們):
    import 問句讀法
    表 = 問句讀法.載()
    if 項們 or 問.get('每') or 量綱(問['單位'])[0] not in _時綱 or (len(散們) < 2) or (len(散們) != len(量們)):
        return '不歸'
    if not all((d['知'] and 量綱(d['單位'])[0] in _時綱 for d in 散們)):
        return '不歸'
    if not any((re.search('(?i)\\b' + re.escape(w) + '\\b', s) for w in 表.get('時長合計詞', []))):
        return '不歸'
    簿 = 讀者.簿
    名們 = {d['名'] for d in 散們}
    if not all((c.get('格') in 名們 for c in 簿.數格.values())):
        return '不歸'
    import 吸附 as _A
    典 = _A._詞典()
    身 = ' '.join(getattr(讀者, '句們', [])[:-1]) or str(getattr(讀者, '原文', ''))
    相對 = 表.get('時長相對詞', [])
    for m in re.finditer('(?i)(?:\\b([a-z]+) )?\\d[\\d,.]*(?: and an? half)? ([a-z]+)(?: ([a-z]+))?', 身):
        if 量綱(m.group(2))[0] not in _時綱:
            continue
        if (m.group(3) or '').lower() in 相對 or '吸附·每' in 典.get(((m.group(1) or '').lower(),), []):
            return f'世界事實·率：時間量帶比較／相對詞或週期（{m.group(0)}），不是可加的段'
    for m in re.finditer('(?i)\\d[\\d,.]* ([a-z]+) ([a-z]+)', 身):
        if m.group(1).lower() in 相對 and 量綱(m.group(2))[0] in _時綱:
            return f'世界事實·率：時間量帶比較／相對詞或週期（{m.group(0)}），不是可加的段'
    總 = 簿.新量名('總')
    簿.量名[總] = None
    簿.事實.append(('加總', 'W問時和', 讀者.t, 總, sorted(名們)))
    簿.量名['答'] = None
    _設(讀者, '換', dict(問, 值=1))
    物 = 簿.物號(_單(問['單位']))
    簿.物註[物] = '可分'
    簿.事實.append(('比較', 'W問', 讀者.t, 總, '答', 物, '倍', '換'))
    簿.問 = '答'
    for d in 散們:
        d['散'] = False
    讀者.未接 = getattr(讀者, '未接', set()) - 名們
    return None

def _施事(單位) -> bool:
    import 問句讀法
    from 常識 import 集合 as 常集
    上們 = set(問句讀法.載().get('反比施事上位', []))
    w = _單(str(單位 or '')).lower()
    try:
        鏈 = 常集.上位鏈(w) or []
    except Exception:
        return False
    return w in 上們 or any((str(c[0] if isinstance(c, (tuple, list)) else c) in 上們 for c in 鏈))

def _反套率(讀者, x):
    if x.get('每'):
        return None
    率們 = [d for d in _率狀(讀者) if d.get('每')]
    底名們 = {f[4] for f in 讀者.簿.事實 if f[0] == '率'}
    if any((_綱同(d['每'], x['單位']) for d in 率們)) or any((d['名'] in 底名們 and _綱同(d['單位'], x['單位']) for d in _率狀(讀者))):
        return None
    率們 = [d for d in 率們 if _綱同(d['單位'], x['單位'])]
    if len(率們) != 1:
        return None
    d = 率們[0]
    簿 = 讀者.簿
    if not d['知']:
        定 = any((f[0] == '比較' and f[-1] == d['名'] and all((_知(簿, n) is not None or '.' in str(n) for n in (f[3], f[4]))) for f in 簿.事實))
        if not 定:
            return None
        d['知'] = True
    總 = _開量(讀者, '總', x['單位'], 項=x)
    底 = _開量(讀者, '底', d['每'])
    物 = 簿.物號(_單(x['單位']))
    if not str(量綱(x['單位'])[0]).startswith('件:'):
        簿.物註[物] = '可分'
    簿.事實.append(('比較', f'W問反套{總}', 讀者.t, 總, 底, 物, '倍', d['名']))
    讀者.未接 = getattr(讀者, '未接', set()) - {總, d['名']}
    return 總

def 量們0(讀者):
    return list(_率狀(讀者)) + list(_類狀(讀者, '錢'))

def _率找問(讀者, s, 問, 未):
    簿 = 讀者.簿
    if not 未 or 問.get('每') or (not re.search('\\b(?:change|back|left)\\b', s.lower())):
        return '不歸'
    付們 = [d for d in _類狀(讀者, '錢') if _付款錢(讀者, d['項'])]
    率行 = {f[3]: f for f in 簿.事實 if f[0] == '率'}
    名單 = {d['名']: d for d in _率狀(讀者)}
    鈔們 = [d for d in 未 if d['名'] in 率行 and _單((名單.get(率行[d['名']][4]) or {}).get('單位') or '') in ('bill', 'note')]
    if len(付們) + len(鈔們) != 1:
        return '不歸'
    if 鈔們:
        未 = [d for d in 未 if d is not 鈔們[0]]
        付名 = 鈔們[0]['名']
        if not 未:
            return '不歸'
    else:
        付名 = 付們[0]['名']
    if not all((d['名'] in 率行 and (not d['每']) and _綱同(d['單位'], 問['單位']) for d in 未)):
        return '不歸'
    for d in 未:
        底 = 率行[d['名']][4]
        if '.' not in 底 and _知(簿, 底) is None:
            return '世界事實·率：單價表有一項的件數沒給'
    零們 = []
    if 鈔們:
        零們 = [d for d in _類狀(讀者, '錢') if set(d['項'].get('詞') or []) & {'coins', 'coin', 'change', 'loose', 'quarters', 'dimes'}]
        if len(零們) != len(_類狀(讀者, '錢')):
            return '世界事實·率：除了鈔票和零錢還有別的錢沒接上'
    elif len(_類狀(讀者, '錢')) != 1:
        return '世界事實·率：除了付款還有別的錢沒接上'
    import 每句出事實 as M
    借 = set(getattr(讀者, '率借', []))
    我的 = {d['名'] for d in 量們0(讀者)}
    別人 = [c for c in 簿.數格.values() if c.get('格') not in 我的 and id(c) not in 借]
    if 別人:
        return '世界事實·率：帳上的題給數沒接到找零（' + '、'.join((str(c.get('文')) for c in 別人[:3])) + '）'
    for 句 in M._句們(讀者.原文 or ''):
        m = re.search('(?i)\\b(tip|tips|tipped|tax|taxes|fee|fees|donat\\w*|deposit)\\b', 句)
        額 = '(?:\\$\\s?\\d[\\d.,]*|\\d+(?:\\.\\d+)?\\s*(?:%|percent|dollars?|cents?|-dollar))'
        if m and (not re.search(f'(?i){額}(?:\\s+[a-z]+)?\\s+{m.group(1)}\\b|\\b{m.group(1)}\\s+(?:of|was|is|came to|amounted to|worth)?\\s*{額}', 句)):
            return f'世界事實·率：題目有一筆沒給金額的 {m.group(1)}，找零算不出'
    簿.量名['答'] = None
    _設(讀者, '換', dict(問, 值=1))
    找 = 簿.新量名('找')
    簿.量名[找] = None
    物 = 簿.物號(_單(問['單位']))
    簿.物註[物] = '可分'
    if 零們:
        和 = 簿.新量名('付')
        簿.量名[和] = None
        簿.事實.append(('加總', 'W問手上', 讀者.t, 和, [付名] + [d['名'] for d in 零們]))
        付名0, 付名 = (付名, 和)
    簿.事實.append(('加總', 'W問找', 讀者.t, 付名, [d['名'] for d in 未] + [找]))
    簿.事實.append(('比較', 'W問', 讀者.t, 找, '答', 物, '倍', '換'))
    簿.問 = '答'
    讀者.未接 = getattr(讀者, '未接', set()) - {x for d in 未 for x in (d['名'], 率行[d['名']][4])} - {付名} - {d['名'] for d in 零們} - ({鈔們[0]['名'], 率行[鈔們[0]['名']][4]} if 鈔們 else set())
    return None

def _單價問(讀者, s, 量們):
    import 每句出事實 as M
    動 = _字RE('單價問')[4:]
    冠 = '|'.join(map(re.escape, sorted(_多價字('單價冠'), key=len, reverse=True)))
    if not 冠:
        return '不歸'
    m = re.match('(?i)^how much (?:money )?(?:does|did|do|would|will) (?:' + 冠 + ') ([a-z]+) ' + 動 + '\\s*\\??$', s.strip())
    if not m:
        return '不歸'
    x = M._幹(m.group(1).lower())
    簿 = 讀者.簿
    名單 = {d['名']: d for d in 量們}
    中 = [f for f in 簿.事實 if f[0] == '率' and f[3] in 名單 and (f[4] in 名單) and (量綱(名單[f[3]]['單位'])[0] == '美元貨幣') and (M._幹(_單(名單[f[4]]['單位'] or '')) == x)]
    if len(中) != 1 or not isinstance(中[0][6], Fraction):
        return '不歸'
    f = 中[0]
    if any((d.get('散') for d in 量們)):
        return '不歸'
    底 = _開量(讀者, '底', 名單[f[4]]['單位'], 值=1)
    總 = _開量(讀者, '總', 名單[f[3]]['單位'])
    錢 = 名單[f[3]]['單位']
    物 = 簿.物號(_單(錢))
    簿.物註[物] = '可分'
    簿.量名['答'] = None
    _設(讀者, '換', {'單位': 錢, '值': 1})
    簿.事實.append(('率', 'W單價', 讀者.t, 總, 底, f[5], f[6]))
    簿.事實.append(('比較', 'W問', 讀者.t, 總, '答', 物, '倍', '換'))
    簿.問 = '答'
    其他 = {d['名'] for d in 量們}
    讀者.未接 = getattr(讀者, '未接', set()) - 其他 - {底, 總}
    for c in 簿.數格.values():
        if c.get('格') in 其他 - {f[3]}:
            c['角色'] = '【未用：問單價】' + str(c.get('角色') or '')
    讀者.率借 = getattr(讀者, '率借', []) + [id(c) for c in 簿.數格.values()]
    return None

def _率實購(讀者, s, 未):
    import 每句出事實 as M
    if len(未) < 2:
        return (未, [])
    簿 = 讀者.簿
    率行 = {f[3]: f for f in 簿.事實 if f[0] == '率'}
    名單 = {d['名']: d for d in _率狀(讀者)}
    錢 = [d for d in 未 if d['名'] in 率行 and 量綱(d['單位'])[0] == '美元貨幣']
    if len(錢) >= 2 and isinstance((哪 := _問哪幾條(讀者, s, 錢, 率行)), str):
        return (None, 哪)
    底們 = {率行[d['名']][4]: d['名'] for d in 錢}
    if len(錢) < 2 or any((d not in 錢 and d['名'] not in 底們 for d in 未)):
        return (未, [])
    全, 未 = (未, 錢)
    物 = {d['名']: M._幹(_單((名單.get(率行[d['名']][4]) or {}).get('單位') or '')) for d in 未}
    if len(set(物.values())) != len(未) or '' in 物.values():
        return (全, [])
    問詞 = {M._幹(w) for w in re.findall('[a-z]+', s.lower())}
    點 = [d for d in 未 if 物[d['名']] in 問詞]
    留, 因 = (None, '')
    if len(點) == 1:
        留, 因 = (點, '【未用：問句只問另一樣】')
    elif not 點 and _實購問(s):
        句們 = getattr(讀者, '句們', None) or M._句們(讀者.原文 or '')
        實 = _實購(句們, list(物.values()), 問句=s)
        if 實:
            未知底 = {x['名'] for x in 全 if x not in 錢}
            if not 實[2] and any((率行[d['名']][4] not in 未知底 for d in 未 if 物[d['名']] not in 實[0])):
                return (None, '世界事實·率：單價表有一樣物有件數、卻沒讀到買它的句（花費分不清）')
            留 = [d for d in 未 if 物[d['名']] in 實[0]]
            因 = '【未用：沒買】' if not 實[2] else '【未用：別人買的】'
            綁 = {率行[d['名']][4]: 實[0][物[d['名']]] for d in 留 if '.' not in 率行[d['名']][4] and _知(簿, 率行[d['名']][4]) is None}
            if 綁:
                for 底, n in 綁.items():
                    _設(讀者, 底, {'值': n, '單位': (名單.get(底) or {}).get('單位') or 物[next((d['名'] for d in 留 if 率行[d['名']][4] == 底))]})
                    if 底 in 名單:
                        名單[底]['知'] = True
                for i, n in 實[1]:
                    for k, c in 簿.數格.items():
                        if isinstance(k, tuple) and k[0] == i and (str(c.get('文')) == str(n)) and (id(c) not in getattr(讀者, '率借', [])):
                            讀者.率借 = getattr(讀者, '率借', []) + [id(c)]
                            break
                全 = [x for x in 全 if x['名'] not in 綁]
    if not 留 or len(留) == len(未):
        return (全, [])
    略 = [d for d in 未 if d not in 留]
    留名 = {d['名'] for d in 留}
    留 = 留 + [d for d in 全 if d not in 錢 and 底們.get(d['名']) in 留名]
    for d in 略:
        底 = 率行[d['名']][4]
        讀者.未接 = getattr(讀者, '未接', set()) - {d['名'], 底}
        for c in 簿.數格.values():
            if c.get('格') in (d['名'], 底, 率行[d['名']][6] if len(率行[d['名']]) > 6 else None):
                c['角色'] = 因 + str(c.get('角色') or '')
    return (留, 略)

def _損益問詞(名=None):
    return [w for d in 載入() if d.get('類') == '錢' and (名 is None or d['名'] == 名) for w in d.get('問詞') or []]

def _率錢向(讀者, 名):
    import 問句讀法
    d = 問句讀法.載().get('錢向') or {}
    詞向 = {w: '入' for w in d.get('入') or []} | {w: '出' for w in d.get('出') or []}
    句們 = getattr(讀者, '句們', None) or []
    for (句, 位), c in 讀者.簿.數格.items():
        if c.get('格') != 名 or not isinstance(句, int) or (not isinstance(位, int)) or (句 >= len(句們)):
            continue
        前 = re.findall('[a-z]+', str(句們[句])[:位].lower())
        for w in reversed(前):
            if w in 詞向:
                return 詞向[w]
    return None

def _率前字(讀者, 名):
    句們 = getattr(讀者, '句們', None) or []
    for (句, 位), c in 讀者.簿.數格.items():
        if c.get('格') == 名 and isinstance(句, int) and isinstance(位, int) and (句 < len(句們)):
            return re.findall('[a-z]+', str(句們[句])[:位].lower())
    return []

def _率差問(讀者, s, 問, 未):
    m = re.search('(?i)\\b(more|less|fewer)\\b(.*)\\bthan\\b(.*)$', s)
    if not m:
        return '不歸'
    if len(未) != 2 and len((帳 := _帳率們(讀者, 未))) == 2:
        未 = 帳
    if len(未) != 2:
        return '世界事實·率：比較差問句，未知的率總不是兩條'
    簿 = 讀者.簿
    率行 = {f[3]: f for f in 簿.事實 if f[0] == '率'}
    前文, 後文 = (s[:m.start(3)].lower(), m.group(3).lower())
    主們 = _率主們(讀者, {d['名'] for d in 未})

    def 鍵(d):
        k = {主們[d['名']].split()[-1]} if 主們.get(d['名']) else set()
        for c in 簿.數格.values():
            if c.get('格') == d['名'] and c.get('主'):
                k.add(str(c['主']).lower())
            if d['名'] in 率行 and c.get('格') == 率行[d['名']][4] and c.get('物'):
                k.add(str(c['物']).lower().split()[-1])
        return k

    def 在(k, t):
        return any((re.search('\\b' + re.escape(w) + '(?:s|es)?\\b', t) for w in k))
    a, b = 未
    ka, kb = (鍵(a) - 鍵(b), 鍵(b) - 鍵(a))
    if 在(ka, 前文) and 在(kb, 後文) and (not 在(ka, 後文)) and (not 在(kb, 前文)):
        大, 小 = (a, b)
    elif 在(kb, 前文) and 在(ka, 後文) and (not 在(kb, 後文)) and (not 在(ka, 前文)):
        大, 小 = (b, a)
    else:
        return '世界事實·率：比較差問句的兩邊對不上兩條率'
    if m.group(1).lower() != 'more':
        大, 小 = (小, 大)
    簿.量名['答'] = None
    _設(讀者, '換', dict(問, 值=1))
    差 = 簿.新量名('差')
    簿.量名[差] = None
    物 = 簿.物號(_單(問['單位']))
    if not str(量綱(問['單位'])[0]).startswith('件:'):
        簿.物註[物] = '可分'
    簿.事實.append(('比較', 'W問率差', 讀者.t, 大['名'], 差, 物, '差', 小['名']))
    簿.事實.append(('比較', 'W問', 讀者.t, 差, '答', 物, '倍', '換'))
    簿.問 = '答'
    讀者.未接 = getattr(讀者, '未接', set()) - {x for d in 未 for x in (d['名'], 率行[d['名']][4] if d['名'] in 率行 else d['名'])}
    return None
_主樣 = re.compile('^(?:(?:Then|Later|After that|Now|Also),?\\s+)?(?P<su>(?:A|An|The|His|Her|Their|My|Another|One) (?:[a-z]+ ){0,2}?[a-z]+(?: [A-Z][a-z]+)?(?= [a-z]+(?:s|ed)\\b)|(?!(?:A|An|The|His|Her|Their|My|Another|One)\\b)[A-Z][a-z]+|He|She|It|They|We|I)\\b')
_問主樣 = re.compile('(?i)\\b(?:does|did|do|will|can|could)\\s+(?P<su>(?:the|his|her|their|my|each|both) (?:[a-z]+ ){0,2}?[a-z]+|[A-Za-z]+)\\s+[a-z]+')
_群主 = {'they', 'we', 'you', 'both', 'all', 'everyone', 'together'}

def _率主們(讀者, 總名們) -> dict:
    import 問句讀法
    非 = set((問句讀法.載().get('率時長') or {}).get('非施事動詞') or [])
    句們 = list(getattr(讀者, '句們', []) or [])
    主 = {}
    前 = None
    for i, 句 in enumerate(句們):
        m = _主樣.match(句.strip())
        su = m['su'].lower() if m else None
        if m and (句.strip()[m.end():].split() or [''])[0].lower() in 非:
            主[i] = None
            continue
        if su in ('he', 'she', 'it'):
            su = 前
        elif su:
            前 = su
        主[i] = su
    出 = {}
    for (i, _), c in (讀者.簿.數格 or {}).items():
        if c.get('格') in 總名們 and c.get('角色') == '率' and 主.get(i) and (c.get('格') not in 出):
            出[c.get('格')] = 主[i]
    return 出

def _花費問對人(讀者, s, 總名):
    主 = _問單主(s)
    if not 主 or not re.search('(?i)\\b(?:spend|spent|pay|paid)\\b', s):
        return None
    簿, 句們 = (讀者.簿, getattr(讀者, '句們', None) or [])
    i = next((k for k, f in enumerate(簿.事實) if f[0] == '率' and f[3] == 總名 and ('.' in str(f[4])) and ('@' not in str(f[4]))), None)
    if i is None:
        return None
    底主, 底物 = str(簿.事實[i][4]).split('.')[:2]
    買 = {}
    for f in 簿.事實:
        m = re.match('S(\\d+)\\.', str(f[1]))
        if f[0] == '移轉' and f[3] == '外' and (f[5] == 底物) and m and (int(m[1]) < len(句們)) and re.search('(?i)\\b(?:buys?|bought|purchases?|purchased)\\b', 句們[int(m[1])]):
            買.setdefault(f[4], []).append(f[6])
    if not 買:
        return None
    問號 = next((v for k, v in 簿.人.items() if str(k).lower() == 主), None)
    if 問號 is None and len(買) == 1 and (主 in ('he', 'she')):
        問號 = next(iter(買)) if 底主 in 買 else None
    if 問號 is None or len(買.get(問號, [])) != 1:
        return '世界事實·率：問的人買了幾件對不上（價錢不能乘別人的件數）'
    f = 簿.事實[i]
    簿.事實[i] = f[:4] + (買[問號][0],) + f[5:]
    return None

def _問單主(s) -> str | None:
    m = _問主樣.search(s)
    if not m:
        return None
    su = m['su'].lower()
    if su.split()[0] in _群主 or su.split()[-1] in _群主 or re.search('(?i)\\b(?:together|combined)\\b', s):
        return None
    return su

def _帳率們(讀者, 未) -> list:
    簿 = 讀者.簿
    已 = {d['名'] for d in 未}
    補 = []
    狀 = {d['名']: d for d in _率狀(讀者)}
    物名 = {v: k for k, v in (getattr(簿, '物', None) or {}).items()}
    for f0 in [f for f in 簿.事實 if f[0] == '率']:
        n = f0[3]
        d = 狀.get(n) or {'名': n, '單位': 物名.get(f0[5], ''), '每': None, '知': True}
        if '.' not in n or n in 已 or d.get('每') or (not d.get('單位')):
            continue
        行 = [f for f in 簿.事實 if any((x == n or (isinstance(x, (list, tuple)) and n in x) for x in f[3:]))]
        if len(行) != 1 or 行[0][0] != '率' or 行[0][3] != n:
            continue
        if any((c.get('格') == n and c.get('角色') != '率' for c in 簿.數格.values())):
            continue
        補.append(d)
    return list(未) + 補

def _代名指(讀者, 代) -> str | None:
    前, 指 = (None, set())
    for 句 in list(getattr(讀者, '句們', []) or [])[:-1]:
        m = _主樣.match(句.strip())
        su = m['su'].lower() if m else None
        if su == 代:
            指.add(前)
        elif su and su not in ('he', 'she', 'it', 'they', 'we', 'i'):
            前 = su
    return 指.pop() if len(指) == 1 and None not in 指 else None

def _問哪幾條(讀者, s, 未, 率行):
    s0 = re.sub('(?i)(?: (?:in (?:total|all)|altogether|together|combined))?\\s*\\??$', '', s.strip())
    m = re.match('(?i)^how (?:many|much) [a-z]+ of (?P<x>.+?) (?:are|is|were|was|do|does|did|will|can)\\b', s0) or re.match("(?i)^how (?:much|many)(?: money| [a-z]+)? (?:do|does|did|will|would) (?P<x>(?:the|these|those|all|his|her|their|[A-Z][a-z]+'s)\\b.*?|[a-z]+s) (?:cost|weigh)$", s0)
    if not m:
        return None
    詞們 = {e['名']: e for e in _率狀(讀者)}
    物 = {}
    for d in 未:
        底 = 詞們.get(率行[d['名']][4])
        if 底 is None:
            return None
        w = 底.get('詞') or []
        物[d['名']] = {_單(底['單位'])} | ({_單(w[w.index('of') + 1])} if 'of' in w[:-1] else set())
        號 = re.match('W(\\d+)\\.', str(率行[d['名']][1]))
        句們 = getattr(讀者, '句們', None) or []
        if 號 and int(號[1]) < len(句們):
            物[d['名']] |= {_單(x.lower()) for x in re.findall('\\b\\d+(?:\\.\\d+)? [a-z]+ of ([a-z]+)', 句們[int(號[1])], re.I)}
    import 問句讀法
    總稱 = {_單(w) for w in 問句讀法.載().get('總稱') or []}
    留 = set()
    for x in re.split('(?i),? and |, ', m['x']):
        x = re.sub("(?i)^(?:(?:the|these|those|all|of|his|her|their|both|\\d+|[A-Z][a-z]+'s) )+", '', x + ' ').strip().lower()
        頭 = _單(re.split(' of ', x)[-1].split()[-1]) if x else ''
        if not 頭 or 頭 in 總稱:
            return None
        中 = {n for n, v in 物.items() if 頭 in v}
        if not 中 and all((any((_上位含(a, 頭) for a in v)) for v in 物.values())):
            中 = set(物)
        if not 中:
            return f"世界事實·率：問的是 {x}，各條率是 {'、'.join(sorted(set().union(*物.values())))} 的"
        留 |= 中
    return 留 if len(留) < len(未) else None

def _率和問(讀者, s, 問, 未, 單=False):
    簿 = 讀者.簿
    帳補 = False
    if 未 and (not 單) and (not 問.get('每')):
        n0 = len(未)
        未 = _帳率們(讀者, 未)
        帳補 = len(未) > n0
    if len(未) < 2 and (not (單 and 未)) or 問.get('每') or re.search('\\b(?:from|only|just|each|per)\\b', s.lower()):
        return '不歸'
    率行 = {f[3]: f for f in 簿.事實 if f[0] == '率'}
    額底 = {}
    for f in 簿.事實:
        if f[0] == '比較' and f[6] == '倍' and (f[4] in 率行) and isinstance(f[7], str) and (f[3] not in 率行):
            率行[f[3]], 額底[f[3]] = (率行[f[4]], (f[7], f[4]))
    if not all((d['名'] in 率行 and (not d['每']) and _綱同(d['單位'], 問['單位']) for d in 未)):
        return '不歸'
    for d in 未:
        for 底 in (率行[d['名']][4],) + ((額底[d['名']][0],) if d['名'] in 額底 else ()):
            if '.' not in 底 and _知(簿, 底) is None:
                return '世界事實·率：單價表有一項的件數沒給'
    底詞 = {d['名']: set(next((e.get('詞') or [] for e in _率狀(讀者) if e['名'] == 率行[d['名']][4]), [])) & _形容 for d in 未}
    共 = set.intersection(*底詞.values()) if 底詞 else set()
    問詞 = set(re.findall('[a-z]+', s.lower()))
    指 = [d for d in 未 if 底詞[d['名']] - 共 & 問詞]
    分詞 = set().union(*[w - 共 for w in 底詞.values()]) if 底詞 else set()
    if 分詞 and (問詞 & _形容) - 分詞 - 共:
        return '世界事實·率：問句的修飾語（' + '、'.join(sorted((問詞 & _形容) - 分詞 - 共)) + '）題身沒有'
    if 分詞 & 問詞:
        if len(指) != 1:
            return '世界事實·率：問句的修飾語對不上唯一一條率'
        for d in 未:
            if d not in 指:
                讀者.未接 = getattr(讀者, '未接', set()) - {d['名'], 率行[d['名']][4]}
                for c in 簿.數格.values():
                    if c.get('格') in (d['名'], 率行[d['名']][4]):
                        c['角色'] = '【未用：問句只問另一種】' + str(c.get('角色') or '')
        未 = 指
    哪 = _問哪幾條(讀者, s, 未, 率行) if len(未) >= 2 else None
    if isinstance(哪, str):
        return 哪
    if 哪:
        for d in 未:
            if d['名'] not in 哪:
                讀者.未接 = getattr(讀者, '未接', set()) - {d['名'], 率行[d['名']][4]}
                for c in 簿.數格.values():
                    if c.get('格') in (d['名'], 率行[d['名']][4]):
                        c['角色'] = '【未用：問句只問另一樣】' + str(c.get('角色') or '')
        未 = [d for d in 未 if d['名'] in 哪]
    主們 = _率主們(讀者, {d['名'] for d in 未})
    if (su := _問單主(s)) and (len(set(主們.values())) >= 2 or (帳補 and len(主們) != len(未))):
        if su in ('he', 'she'):
            代 = su
            su = _代名指(讀者, su)
            if su and any((a != su and (not a.startswith({'he': 'his ', 'she': 'her '}[代])) for a in 主們.values())):
                su = None
        if not su or len(主們) != len(未):
            return '世界事實·率：問句只問一個人，各條率分屬不同的人（相加不對）'
        對 = {a for a in 主們.values() if a == su or a.split()[-1] == su.split()[-1]}
        if len(對) != 1:
            return '世界事實·率：問句只問一個人，各條率分屬不同的人（相加不對）'
        for d in 未:
            if 主們[d['名']] not in 對:
                讀者.未接 = getattr(讀者, '未接', set()) - {d['名'], 率行[d['名']][4]}
                for c in 簿.數格.values():
                    if c.get('格') in (d['名'], 率行[d['名']][4]):
                        c['角色'] = '【未用：問句只問另一人】' + str(c.get('角色') or '')
        未 = [d for d in 未 if 主們[d['名']] in 對]
    向們 = {d['名']: _率錢向(讀者, d['名']) for d in 未}
    混 = '入' in 向們.values() and '出' in 向們.values()
    if 混:
        import 問句讀法
        淨問 = ((問句讀法.載().get('錢向') or {}).get('淨問') or []) + _損益問詞('利潤')
        有淨 = any((re.search('(?i)\\b' + re.escape(w) + '\\b', s) for w in 淨問))
        虧問 = any((re.search('(?i)\\b' + re.escape(w) + '\\b', s) for w in _損益問詞('虧損')))
        if 虧問 and 有淨:
            return '世界事實·率：同時問利潤和虧損，讀不出要哪個'
        if None in 向們.values() or not (有淨 or 虧問) or re.search('(?i)\\bthan\\b', s):
            return '世界事實·率：收入和支出的率混在一起，問法讀不出（不是淨額）'
    else:
        出詞 = set(json.loads((Path(__file__).resolve().parent / '介面' / '組塊表.json').read_text(encoding='utf-8')).get('流出動詞', {}).get('字') or []) | {'removes', 'removing', 'remove'}
        流 = {d['名']: any((w in 出詞 for w in _率前字(讀者, d['名']))) for d in 未}
        if len(set(流.values())) == 2:
            return '世界事實·率：流進和流出的率混在一起，各流多久讀不出'
        淨必混 = _損益問詞()
        if len(未) >= 2 and any((re.search('(?i)\\b' + re.escape(w) + '\\b', s) for w in 淨必混)):
            return '世界事實·率：問利潤／虧損，各條率的收支方向讀不出（相加不是淨額）'
    簿.量名['答'] = None
    _設(讀者, '換', dict(問, 值=1))
    和 = 簿.新量名('和')
    簿.量名[和] = None
    物 = 簿.物號(_單(問['單位']))
    if not str(量綱(問['單位'])[0]).startswith('件:'):
        簿.物註[物] = '可分'
    if 混:
        入, 出 = (簿.新量名('和'), 簿.新量名('和'))
        簿.量名[入] = 簿.量名[出] = None
        簿.事實.append(('加總', 'W問入', 讀者.t, 入, [n for n, v in 向們.items() if v == '入']))
        簿.事實.append(('加總', 'W問出', 讀者.t, 出, [n for n, v in 向們.items() if v == '出']))
        if 虧問:
            簿.事實.append(('比較', 'W問淨', 讀者.t, 出, 和, 物, '差', 入))
        else:
            簿.事實.append(('比較', 'W問淨', 讀者.t, 入, 和, 物, '差', 出))
    else:
        簿.事實.append(('加總', 'W問和', 讀者.t, 和, [d['名'] for d in 未]))
    簿.事實.append(('比較', 'W問', 讀者.t, 和, '答', 物, '倍', '換'))
    簿.問 = '答'
    讀者.未接 = getattr(讀者, '未接', set()) - {x for d in 未 for x in (d['名'], 率行[d['名']][4]) + 額底.get(d['名'], ())}
    if 額底 and any((d['名'] in 額底 for d in 未)):
        return None
    if re.search('\\b(?:spend|spent|spends|cost|costs|pay for|total)\\b', s.lower()):
        付們 = [d for d in _類狀(讀者, '錢') if _付款錢(讀者, d['項'])]
        if 付們:
            花 = Fraction(0)
            for d in 未:
                f = 率行[d['名']]
                底值 = _知(簿, f[4]) if '.' not in f[4] else None
                if 底值 is None:
                    花 = None
                    break
                花 += _式值(簿, f[6]) * Fraction(str(底值))
            付 = sum((Fraction(str(_知(簿, d['名']) or 0)) for d in 付們))
            if 花 is not None and 付 < 花:
                for k in ('答', '換', 和):
                    簿.量名.pop(k, None)
                簿.事實 = [f for f in 簿.事實 if f[1] not in ('W問和', 'W問')]
                簿.問 = None
                return '世界事實·率：【矛盾：付款不足】付的錢比花的少（題目自相矛盾）'
        持們 = [d for d in _類狀(讀者, '錢') if d['項'].get('錢角色') == '持有']
        for d, 標 in [(d, '付款') for d in 付們] + [(d, '持有') for d in 持們]:
            讀者.未接 = 讀者.未接 - {d['名']}
            for c in 簿.數格.values():
                if c.get('格') == d['名']:
                    c['角色'] = f'【未用：{標}】問花費時{標}的錢只做檢查'
    return None
_要超過 = re.compile('\\b(?:to|and) [a-z]+ (?:up )?(?:with )?an? (?:higher|bigger|larger|greater) (?:[a-z]+ )?than |\\b(?:to|in order to) (?:beat|exceed|surpass|top|outdo|outscore|break|pass|overtake|get ahead of|finish ahead of|set an? (?:new )?record) ?|\\b(?:to|and|will|must|so (?:that )?(?:he|she|they|it)) (?:[a-z]+) (?:strictly )?more (?:[a-z]+ )?than (?=[A-Z]|the |his |her |last |anyone)', re.I)

def _整除問(讀者, s, 問):
    import 每句出事實 as M
    簿 = 讀者.簿
    量們 = _率狀(讀者)
    率行 = [f for f in 簿.事實 if f[0] == '率' and str(f[1]).startswith('W')]
    if len(率行) != 1:
        return '不歸'
    _, RID, _t, 總名, 底名, 物, 每份 = 率行[0]
    總d = next((d for d in 量們 if d['名'] == 總名), None)
    底d = next((d for d in 量們 if d['名'] == 底名), None)
    超 = _要超過.search(s)
    if not 總d or not 底d or (總d['知'] and (not 超)) or 底d['知'] or (not isinstance(每份, Fraction)) or (每份 <= 0) or (每份.denominator != 1):
        return '不歸'
    if not 超 and (not str(量綱(總d['單位'])[0]).startswith('件:')):
        return '不歸'
    q = s.lower()
    if re.search(f"\\b\\d+(?:\\.\\d+)? (?:[a-z]+ )?{re.escape(_單(總d['單位']))}", q):
        return '世界事實·率：分組題的問句另寫了一個總數，跟題身的數對不上'
    m差 = re.search('\\bhow many (?:more|additional|extra) ([a-z]+)\\b', q)
    全 = q + ' ' + _題正規(讀者.原文 or '').lower()
    if m差 and (not (re.search('\\b(?:fill|filled|complete|make|finish)\\b', 全) and re.search('\\b(?:one|1|another|an)\\s+(?:more|extra|additional)\\b|\\banother\\b', 全))):
        m差 = None
    等同 = dict(getattr(讀者, '等同', {}))
    for 原句 in 題文正規.切句(讀者.原文 or '', '舊含分號'):
        m等 = _一對一(原句)
        if m等:
            等同.setdefault(_單(m等.group(2)), _單(m等.group(1)))
    for 乙, 甲 in 等同.items():
        if _綱同(甲, 底d['單位']):
            q = re.sub(f'\\b{re.escape(乙)}(?:e?s)?\\b', 甲 + 's', q)
            if 問 and _綱同(問.get('單位') or '', 乙):
                問 = {**問, '單位': 甲}
    m最少 = re.search('\\b(?:smallest|least|fewest|minimum)\\s+number\\s+of\\s+([a-z]+)\\b', q)
    if m差 and _綱同(m差.group(1), 總d['單位']):
        型 = '差'
    elif m最少 and _綱同(m最少.group(1), 底d['單位']):
        型 = '進'
    elif 問 and (not 問.get('每')) and _綱同(問['單位'], 底d['單位']):
        if 超:
            型 = '超'
        elif re.search('\\b(?:need|needed|needs|required|require|at least|minimum|fewest)\\b', q):
            型 = '進'
        elif _全裝限制(q, 總d['單位']):
            型 = '進'
        elif re.search('\\b(?:full|fill|filled|fills|complete)\\b', q):
            型 = '商'
        elif re.search('\\bhow many (?:[a-z]+ ){1,3}(?:can|could) (?:be [a-z]+|(?:he|she|they|it|we|you|i|(?:the |his |her |their )?[a-z]+) (?!be\\b)[a-z]+)', q):
            型 = '商'
        else:
            型 = '整'
    elif 問 and 問.get('剩') and (not 問.get('每')) and _綱同(問['單位'], 總d['單位']) and re.search('\\b(?:left over|leftover|remain\\w*|left)\\b', q):
        型 = '餘'
    else:
        單 = (m最少.group(1) if m最少 else (問 or {}).get('單位')) or ''
        if 單 and str(量綱(單)[0]).startswith('件:') and (not _綱同(單, 總d['單位'])) and (not _綱同(單, 底d['單位'])) and re.search('\\b(?:need|needed|least|fewest|minimum|smallest|full|fill|filled)\\b', q):
            return f"世界事實·率：問的是 {_單(單)} 的個數，讀到的容量是每 {_單(底d['單位'])}；{_單(單)} 和 {_單(底d['單位'])} 的關係沒交代"
        return '不歸'
    其他 = [d for d in 量們 if d['名'] not in (總名, 底名)]
    散們 = [d for d in 其他 if d.get('散') and d['知'] and _綱同(d['單位'], 總d['單位'])]
    if len(散們) != len(其他):
        return '世界事實·率：分組題還有別的率量'
    持 = sorted({(a, o) for a, o in 讀者.見 if M._幹(o) == M._幹(總d['單位'])})
    if any((d.get('向') == '失' for d in 散們)):
        return '不歸'
    if 總d['知']:
        if 其他 or 持:
            return '世界事實·率：分組的總數不是恰好一筆'
        總 = 總名
    elif len(散們) == 1 and (not 持):
        總 = 散們[0]['名']
    elif not 散們 and len(持) == 1:
        總 = f'{簿.人號(持[0][0])}.{簿.物號(M._幹(持[0][1]))}@t{讀者.t}'
    else:
        return '世界事實·率：分組的總數不是恰好一筆'
    簿.事實.remove(率行[0])
    for x in (底名,) if 總d['知'] else (總名, 底名):
        簿.量名.pop(x, None)
    商, 餘 = (簿.新量名('商'), 簿.新量名('餘'))
    進 = 簿.新量名('進') if 型 == '進' else None
    for x in (商, 餘, 進):
        if x:
            簿.量名[x] = None
    簿.事實.append(('整除', f'{RID}整', 讀者.t, 總, 每份, 商, 餘, 進, 型 == '差'))
    if 型 == '整':
        簿.量名[餘] = Fraction(0)
    if 型 == '超':
        多 = 簿.新量名('多')
        簿.量名[多], 簿.量名[(超名 := 簿.新量名('超'))] = (Fraction(1), None)
        簿.事實.append(('加總', f'{RID}超', 讀者.t, 超名, [商, 多]))
    簿.問 = {'商': 商, '餘': 餘, '進': 進, '整': 商}.get(型) if 型 != '超' else 超名
    if 型 == '差':
        差 = 簿.新量名('差')
        簿.量名[差] = None
        簿.事實.append(('加總', f'{RID}差', 讀者.t, 每份, [差, 餘]))
        簿.問 = 差
    for d in 散們:
        d['散'] = False
    讀者.未接 = getattr(讀者, '未接', set()) - {總名, 底名} - {d['名'] for d in 散們}
    return None

def _類狀(讀者, 類):
    if not hasattr(讀者, '類量'):
        讀者.類量 = {}
    return 讀者.類量.setdefault(類, [])

def _骨向(句, 項們):
    try:
        import 骨架 as G
        骨 = G.骨架(句)
    except Exception:
        return None
    if not 骨:
        return None
    錢受 = [d for d in 骨.get('受體') or [] if d.get('類') == '錢']
    for x in 項們:
        x['錢角色'] = _錢角色(句, x['值'])
        對 = [d for d in 錢受 if d.get('數') is not None and Fraction(str(d['數'])) == x['值']]
        主 = 骨.get('主體') or {}
        分 = _後分句骨(句, x['值'], 主)
        if 分 is not None:
            對 = [d for d in 分.get('受體') or [] if d.get('類') == '錢' and d.get('數') is not None and (Fraction(str(d['數'])) == x['值'])]
        if len(對) == 1 and 對[0].get('向') in ('得', '失'):
            x['向'] = 對[0]['向']
            x['主類'] = 主.get('類')
    if 骨['方法']['動義'] == '未知' and G.需方向(骨) and (not any((x.get('向') for x in 項們))):
        return f"動詞 {骨['動']} 是生字，錢的方向（得／失）推不出（反推 {骨.get('反推向') or '無'} 只當旁證）"
    return None

def _後分句骨(句, 值, 主):
    import 骨架 as G
    名 = 主.get('名')
    if not 名:
        return None
    for m in re.finditer('(?i)(?:,\\s*)?\\band\\s+([a-z]+)\\b', 句):
        後 = 句[m.start(1):]
        if not any((Fraction(n) == 值 for n in re.findall('\\d+(?:\\.\\d+)?', 後.replace(',', '')))):
            continue
        try:
            g = G.骨架(f'{名} {後}')
        except Exception:
            return None
        if g and str(g.get('動') or '').lower() == m.group(1).lower():
            return g
    return None

def _類句(讀者, 句號, 句, 類, 可):
    import 每句出事實 as M
    s = _題正規(句)
    項們 = _句項(s)
    if not 項們:
        return f'世界事實·{類}：這句的數讀不出單位'
    數們 = M._數們(句)
    if len(數們) != len(項們):
        return f'世界事實·{類}：數的個數對不上（{len(數們)} vs {len(項們)}）'
    if any((x.get('每') or not 可(量綱(x['單位'])[0]) for x in 項們)):
        return f'世界事實·{類}：這句有不是這一類的數（或是率）'
    if any((set(x.get('詞') or []) & {'than', 'more', 'greater', 'longer', 'shorter', 'wider', 'narrower', 'less', 'fewer', 'times', 'twice', 'half', 'longer'} for x in 項們)):
        return f'世界事實·{類}：數是比較關係（5 meters greater than its width），不是那個量本身'
    if 類 == '錢':
        因 = _骨向(句, 項們)
        if 因:
            return f'世界事實·{類}：{因}'
    簿 = 讀者.簿
    for k, x in enumerate(項們):
        名 = 簿.新量名(類)
        _設(讀者, 名, x)
        _類狀(讀者, 類).append({'名': 名, '項': x, '鍵': (句號, 數們[k][0])})
        讀者.未接 = getattr(讀者, '未接', set()) | {名}
        讀者.登記(句號, 數們[k], 名, '', _單(x['單位']), 類, f'W{句號}.{類}{k}')
    return None

def _借錢(讀者):
    import 每句出事實 as M
    我的 = {d['名'] for d in _類狀(讀者, '錢')}
    句們 = M._句們(讀者.原文 or '')
    散 = {d['名'] for d in _率狀(讀者) if d.get('散') and d['名'] in getattr(讀者, '未接', set())}
    out = []
    for (i, 起), c in 讀者.簿.數格.items():
        if c.get('格') in 我的 or not 0 <= i < len(句們):
            continue
        s = 句們[i].lower()
        單 = 'dollars'
        if not (str(c.get('文', '')).startswith('$') or 量綱(c.get('物'))[0] == '美元貨幣'):
            mu = re.match('[\\d,.]*\\s*([a-z]+)', s[起:])
            if not (mu and 量綱(mu.group(1))[0] == '美元貨幣'):
                continue
            單 = mu.group(1)
        詞 = re.findall("[a-z']+", s[:起])[-5:] + re.findall("[a-z']+", s[起:])[:4]
        if c.get('角色') == '持有':
            詞 = 詞 + ['持有']
        x = {'值': Fraction(str(c['值'])), '單位': 單, '詞': 詞, '借': True, '鍵': (i, 起)}
        _骨向(句們[i], [x])
        if c.get('格') in 散:
            x['格'] = c['格']
        率行 = [f for f in 讀者.簿.事實 if f[0] == '率' and f[3] == c.get('格')] if c.get('角色') == '率' else []
        底d = [d for d in _率狀(讀者) if 率行 and d['名'] == 率行[0][4] and (not d['知'])]
        if len(率行) == 1 and len(底d) == 1 and (量綱(底d[0]['單位'])[0] in _時綱):
            x.update({'每': 底d[0]['單位'], '格們': {率行[0][3], 率行[0][4]}, '率行': 率行[0]})
        out.append(x)
    return out

def _借時(讀者):
    import 每句出事實 as M
    散 = {d['名'] for d in _率狀(讀者) if d.get('散') and d['名'] in getattr(讀者, '未接', set())}
    句們 = M._句們(讀者.原文 or '')
    out = []
    for (i, 起), c in 讀者.簿.數格.items():
        if c.get('格') not in 散 or 量綱(c.get('物'))[0] not in _時綱 or (not 0 <= i < len(句們)):
            continue
        s = 句們[i].lower()
        詞 = re.findall("[a-z']+", s[:起])[-5:] + re.findall("[a-z']+", s[起:])[:4]
        out.append({'值': Fraction(str(c['值'])), '單位': c['物'], '詞': 詞, '借': True, '鍵': (i, 起), '格': c['格']})
    return out

def _別人的數(讀者, 我的, 借們=(), 略鍵=()):
    借鍵 = {x['鍵'] for x in 借們}
    return [str(c.get('文')) for k, c in 讀者.簿.數格.items() if c.get('格') not in 我的 and k not in 借鍵 and (k not in 略鍵)]

def _旁人非錢物鍵(讀者, 問句):
    import 規則語言 as 規語
    交 = 規語.編譯('量·錢·目標交易動詞')
    代 = 規語.編譯('吸附·代·主格', 不分大小寫=True)
    句們 = list(getattr(讀者, '句們', None) or [])[:-1]
    if not 句們:
        return set()

    def 錢句(s):
        return bool(re.search('\\$\\d', s) or re.search(f'(?i)\\b{交}\\b', s) or any((量綱(m.group(1))[0] == '美元貨幣' for m in re.finditer('\\d[\\d,]*(?:\\.\\d+)? ([a-z]+)', s))))
    名們 = lambda s: {w for w in re.findall('\\b[A-Z][a-z]+\\b', s) if not re.fullmatch(代, w, re.I)}
    參與 = set().union(*[名們(s) for s in 句們 if 錢句(s)]) if any((錢句(s) for s in 句們)) else set()
    問人 = 名們(re.sub('^\\s*\\w+', '', 問句))
    if re.search(f'(?i)\\b{代}\\b', 問句):
        for s in reversed(句們):
            m = re.match('^([A-Z][a-z]+)\\b', s)
            if m and (not re.fullmatch(代, m.group(1), re.I)):
                問人.add(m.group(1))
                break
    略 = set()
    for k, c in 讀者.簿.數格.items():
        主, 物 = (str(c.get('主') or ''), str(c.get('物') or ''))
        if not 主 or not 物 or 主 in 參與 or (主 in 問人) or (量綱(物)[0] == '美元貨幣') or (物 in ('dollar', 'cent')):
            continue
        i = k[0] if isinstance(k, tuple) else None
        if i is None or i >= len(句們) or 錢句(句們[i]) or (主 not in 名們(句們[i])):
            continue
        略.add(k)
    return 略

def _去介片(詞):
    out, 跳 = ([], False)
    for w in 詞:
        if 跳:
            if w in ('the', 'a', 'an', 'his', 'her', 'their', 'its'):
                continue
            跳 = False
            continue
        if w in ('before', 'after', 'including', 'without', 'excluding', 'plus'):
            跳 = True
        out.append(w)
    return out

def _最多買(讀者, 問句, 量們, 借):
    m = re.search('(?i)\\b(?:maximum|greatest|largest|most)\\s+number\\s+of\\s+([a-z]+)\\b.*\\b(?:buy|afford|purchase|get)\\b', 問句) or re.search('(?i)\\bhow\\s+many\\s+([a-z]+)\\s+can\\s+\\w+\\s+(?:buy|afford|purchase)\\b', 問句)
    if not m:
        return '不歸'
    X = _單(m.group(1))
    項們 = [(d['名'], d['項']) for d in 量們] + [(None, x) for x in 借]
    if len(項們) != 2:
        return '世界事實·錢：最多買幾個要恰好一筆價、一筆持有的錢'
    價們 = [(n, x) for n, x in 項們 if X in {_單(w) for w in x.get('詞') or []} and x.get('錢角色') in (None, '價')]
    if len(價們) != 1:
        return f'世界事實·錢：{X} 的價讀不出唯一一筆'
    持們 = [(n, x) for n, x in 項們 if (n, x) is not 價們[0] and x is not 價們[0][1]]
    if len(持們) != 1 or 持們[0][1].get('錢角色') not in (None, '持有'):
        return '世界事實·錢：持有的錢讀不出唯一一筆'
    簿 = 讀者.簿
    名們 = []
    for n, x in (持們[0], 價們[0]):
        if n is None:
            n = 簿.新量名('錢')
            _設(讀者, n, x)
        名們.append(n)
    商, 餘 = (簿.新量名('商'), 簿.新量名('餘'))
    簿.量名[商] = 簿.量名[餘] = None
    簿.事實.append(('整除', 'W錢買', 讀者.t, 名們[0], 名們[1], 商, 餘, None, False))
    簿.行角色['W錢買'] = f'最多買幾個 {X}：持有的錢÷單價取下整'
    簿.問 = 商
    讀者.未接 = getattr(讀者, '未接', set()) - {d['名'] for d in 量們}
    return None
_單價合計問b = re.compile('(?i)^what is the total (?:amount of money|cost|amount) (?:that )?[A-Za-z]+(?: [a-z]+)? (?:spends|spent|pays|paid)\\s*\\?$')

def _單價合計(讀者, 問句):
    if not (re.search('(?i)^how much (?:money )?(?:did|does|do|will) [A-Za-z]+(?: [a-z]+)? (?:pay|spend)(?: (?:in total|altogether|in all|total))?\\s*\\?$', 問句.strip()) or _單價合計問b.search(問句.strip())):
        return '不歸'
    import 每句出事實 as M
    簿 = 讀者.簿
    句們 = getattr(讀者, '句們', None) or M._句們(讀者.原文 or '')
    率行 = {f[3]: f for f in 簿.事實 if f[0] == '率' and 簿.物.get('dollar') == f[5]}
    率們, 買們 = ([], [])
    for (i, 起), c in 簿.數格.items():
        if not 0 <= i < len(句們):
            return '不歸'
        s = 句們[i]
        if c.get('格') in 率行:
            mx = re.search('(?i)\\b([a-z]+)(?: (?:are|is) sold)? (?:cost|costs|for|at)\\s*\\$?$', s[:起])
            mu = re.match('(?i)\\$?\\d+(?:\\.\\d+)?(?: dollars?)? (?:per|a|an|each) ([a-z]+)\\b', s[起:])
            if not mx or not mu:
                return '不歸'
            率們.append((M._幹(mx.group(1).lower()), M._幹(mu.group(1).lower()), 率行[c['格']]))
        else:
            mb = re.match('(?i)\\d+(?:\\.\\d+)? ([a-z]+) of ([a-z]+)\\b', s[起:])
            if not mb or not re.search('(?i)\\b(?:buys?|bought|purchases?|purchased|gets|got)\\b', s[:起]):
                return '不歸'
            買們.append((M._幹(mb.group(2).lower()), M._幹(mb.group(1).lower()), c['值']))
    if not 率們 or len(率們) != len(買們) or len(率們) != len(率行):
        return '不歸'
    if len({x for x, _, _ in 率們}) != len(率們) or sorted((x for x, _, _ in 率們)) != sorted((x for x, _, _ in 買們)):
        return '世界事實·錢：單價表的物跟買的物配不成一對一'
    買 = {x: (u, v) for x, u, v in 買們}
    總們 = []
    for x, u, f in 率們:
        if 買[x][0] != u:
            return f'世界事實·錢：{x} 的單價單位（{u}）跟買的單位（{買[x][0]}）不同，不換算'
        w = 簿.新量名('w')
        簿.量名[w] = 買[x][1]
        簿.事實.append(('比較', f'W買.{f[4]}', 0, f[4], w, f[5], '倍', Fraction(1)))
        總們.append(f[3])
    和 = 簿.新量名('s')
    簿.量名[和] = None
    簿.事實.append(('加總', 'W買和', 讀者.t, 和, 總們))
    簿.行角色['W買和'] = '單價×購買量 各物相加＝總價'
    簿.問 = 和
    讀者.未接 = getattr(讀者, '未接', set()) - set(總們) - {f[4] for _, _, f in 率們}
    return None
_百分鏈快 = None

def _百分鏈表():
    global _百分鏈快
    if _百分鏈快 is None:
        _百分鏈快 = {}
        try:
            for l in open(_MOD / '英文階梯' / '概念表_分' / '比例.jsonl', encoding='utf-8'):
                if l.strip():
                    d = json.loads(l)
                    if d.get('概念') == '百分鏈':
                        _百分鏈快[d['詞'].split('·', 1)[1]] = [w.lower() for w in d.get('字們') or []]
        except (OSError, ValueError):
            pass
    return _百分鏈快

def _有詞(字們, 詞串):
    s = ' ' + 詞串 + ' '
    return [w for w in 字們 if ' ' + w + ' ' in s]

def 百分鏈守門題文(q: str):
    import 每句出事實 as M
    表 = _百分鏈表()
    句們 = M._句們(q or '')
    if len(句們) < 2 or not 表:
        return None
    身們, 問句 = (句們[:-1], 句們[-1])
    方 = 表.get('加', []) + 表.get('減', [])
    比式 = '\\d+(?:\\.\\d+)?\\s*(?:%|percent)'
    改句 = [s for s in 身們 if re.search(比式, s) and _有詞(方, ' '.join(re.findall('[a-z]+', s.lower())))]
    if not 改句:
        return None
    for s in 改句:
        if _有詞(表.get('非實', []), ' '.join(re.findall("[a-z']+", s.lower().replace("n't", " n't")))):
            return f'【關係讀錯】百分比改價那句帶否定／可能（那一步不一定發生），不讀：{s}'
    if sum((len(re.findall(比式, s)) for s in 改句)) >= 2 and _有詞(表.get('問中間', []), ' '.join(re.findall('[a-z]+', 問句.lower()))):
        return '【關係讀錯】問句問百分比改價中間的價（before／first…），不讀'
    主們 = {m.lower() for s in 身們 + [問句] for m in re.findall("\\b([A-Za-z]+)'s (?:price|cost|value)\\b", s)}
    if len(主們) > 1:
        return f'【關係讀錯】百分比作用在不同物的價上 {sorted(主們)}，不讀'
    return None

def _百分鏈(讀者, 問句, 問, 量們, 借):
    import 每句出事實 as M
    表 = _百分鏈表()
    比們 = sorted([d for d in 量們 if 量綱(d['項']['單位'])[0] == '比'], key=lambda d: d['鍵'])
    if not 比們 or not 表 or 借:
        return '不歸'
    錢們 = [d for d in 量們 if d not in 比們]
    句們 = M._句們(讀者.原文 or '')

    def _子句(d):
        i, 起 = d['鍵']
        return re.split('[,.;:]|\\b(?:and|then|but|while)\\b', (句們[i] if 0 <= i < len(句們) else '')[起:].lower())[0]

    def _詞串(d):
        return ' '.join(d['項'].get('詞') or []) + ' ' + ' '.join(re.findall('[a-z]+', _子句(d)))
    費們 = [d for d in 錢們 if _有詞(表.get('費', []), _詞串(d))]
    減們 = [d for d in 錢們 if _有詞(表.get('減費', []), _詞串(d))]
    if len(比們) < 2 and (not 費們) and (not 減們):
        return '不歸'
    if any((d['項'].get('錢角色') == '持有' for d in 錢們)):
        return '不歸'
    if 問 is None or 問.get('每') or _有詞(表.get('問排除', []), ' '.join(re.findall('[a-z]+', 問句.lower()))):
        return '不歸'
    if 減們:
        return '世界事實·錢：百分比鏈帶減項費用（coupon／rebate），這一版不讀'
    if len(費們) > 1:
        return f'世界事實·錢：百分比鏈的固定費用有 {len(費們)} 筆（不挑）'
    for d in 費們:
        if re.search('\\b(?:per|each|every|apiece|a piece)\\b', _詞串(d)):
            return '世界事實·錢：費用是每件算的（per／each），不是固定費用'
        if d['鍵'] < 比們[-1]['鍵']:
            return '世界事實·錢：費用寫在百分比前面，先後讀不出'
    錢們 = [d for d in 錢們 if d not in 費們]
    if len(錢們) != 1:
        return f'世界事實·錢：百分比鏈的舊價候選有 {len(錢們)} 個（不挑）'
    gi, gk = 錢們[0]['鍵']
    反推 = False
    mv = re.match('\\s*\\$?([\\d,]+(?:\\.\\d+)?)', 句們[gi][gk:]) if 表.get('後價') and 0 <= gi < len(句們) else None
    if mv:
        for s原 in 題文正規.切句(讀者.原文 or ''):
            mn = re.search('(?<![\\d.,])\\$?' + re.escape(mv.group(1)) + '(?![\\d,]|\\.\\d)', s原)
            mp = list(re.finditer('\\d+(?:\\.\\d+)?\\s*(?:%|percent\\b)', s原))
            if not (mn and mp):
                continue
            for w in 表['後價']:
                for ma in re.finditer('(?i)\\b' + re.escape(w) + '\\b', s原):
                    if mn.start() < ma.start() < mp[0].start():
                        反推 = True
                    elif ma.end() <= mp[0].start() and mn.start() > mp[-1].end():
                        逗 = s原.find(',', mp[-1].end())
                        反推 = 反推 or (逗 != -1 and mn.start() > 逗)
    if 反推 and (not _有詞(表.get('指原', []), ' '.join(re.findall('[a-z]+', 問句.lower())))):
        return '世界事實·錢：題給的價是打折／加稅之後的價，問句不是問原價（這一版只反推原價）'
    原 = 錢們[0]['名']
    簿 = 讀者.簿
    物 = 簿.物號('錢')
    簿.物註[物] = '可分'
    給名 = 原
    if 反推:
        原 = 簿.新量名('錢')
        簿.量名[原] = None
    鏈, 前向, 前鍵 = (原, None, None)
    行們 = []
    for j, d in enumerate(比們):
        i, 起 = d['鍵']
        if not 0 <= i < len(句們):
            return '世界事實·錢：百分比的句子找不到'
        s = 句們[i]
        頭 = 前鍵[1] if 前鍵 and 前鍵[0] == i else 0
        前 = re.findall('[a-z]+', s[頭:起].lower())
        m = re.match('\\s*[\\d.,]+\\s*(?:%|percent\\b)', s[起:]) or re.match('\\s*\\S+', s[起:])
        後全 = re.findall('[a-z]+', re.split('[,.;:]|\\b(?:and|then|but|while|which|so|yields?)\\b', s[起 + m.end():].lower())[0])
        後 = (後全[:後全.index('of')] if 'of' in 後全 else 後全)[:3]
        後向 = ('減' if _有詞(表.get('減', []), ' '.join(後)) else '') + ('加' if _有詞(表.get('加', []), ' '.join(後)) else '')
        前向詞 = [(k, w) for k, w in enumerate(前) if not (w.endswith('ed') and k > 0 and (前[k - 1] in ('the', 'that', 'this', 'its')))]
        前向們 = [(k, '減') for k, w in 前向詞 if w in 表.get('減', [])] + [(k, '加') for k, w in 前向詞 if w in 表.get('加', [])]
        近向 = max(前向們)[1] if 前向們 else ''
        if len(後向) > 1:
            return '世界事實·錢：百分比後面的方向詞有加有減'
        向 = 後向 or 近向
        續 = False
        if not 向 and _有詞(表.get('接續', []), ' '.join(前[-2:])) and 前向:
            向, 續 = (前向, True)
        介 = 前[-1] if 前 else ''
        成 = 介 in 表.get('成', []) and (not 後向)
        if not 成 and (not 向):
            return f'世界事實·錢：第 {j + 1} 個百分比是漲還是降讀不出'
        參 = 鏈
        if 'of' in 後全[:2]:
            指 = ' '.join(後全[後全.index('of') + 1:][:3])
            原指, 尾指 = (_有詞(表.get('指原', []), 指), _有詞(表.get('指尾', []), 指))
            同價 = 鏈 == 原 and re.search('\\b(?:price|cost|value)\\b', 指)
            if bool(原指) == bool(尾指) and (not 同價):
                return f'世界事實·錢：N% of {指} 指的是哪個價讀不出'
            參 = 原 if 原指 else 鏈
        新 = 簿.新量名('錢')
        簿.量名[新] = None
        if 成:
            行們.append(('比較', f'W錢鏈{j}', 讀者.t, 新, 參, 物, '倍', d['名']))
        else:
            if 介 not in 表.get('增減', []) and 介 not in ('',) and (後向 == '') and (not 近向) and (not 續):
                return f'世界事實·錢：第 {j + 1} 個百分比是增減還是成數讀不出'
            量 = 簿.新量名('錢')
            簿.量名[量] = None
            行們.append(('比較', f'W錢鏈{j}a', 讀者.t, 量, 參, 物, '倍', d['名']))
            行們.append(('加總', f'W錢鏈{j}', 讀者.t, 鏈, [新, 量]) if 向 == '減' else ('加總', f'W錢鏈{j}', 讀者.t, 新, [鏈, 量]))
        鏈, 前向, 前鍵 = (新, 向 or 前向, d['鍵'])
    for d in 費們:
        新 = 簿.新量名('錢')
        簿.量名[新] = None
        行們.append(('加總', 'W錢鏈費', 讀者.t, 新, [鏈, d['名']]))
        鏈 = 新
    問句 = str((getattr(讀者, '句們', None) or [''])[-1])
    利問 = any((re.search('(?i)\\b' + re.escape(w) + '\\b', 問句) for w in _損益問詞()))
    if 利問 and (反推 or re.search('(?i)percent|%', 問句) or any((re.search('(?i)\\b' + re.escape(w) + '\\b', 問句) for w in _損益問詞('虧損'))) or (not re.search('(?i)\\b(?:costs?|costing|bought|buys?|paid|pays?)\\b', ' '.join(讀者.句們[:-1])))):
        return '世界事實·錢：問利潤／虧損，成本是哪個價讀不出'
    簿.事實 += 行們
    簿.量名['答'] = None
    _設(讀者, '換', dict(問, 值=1))
    if 反推:
        簿.事實.append(('比較', 'W錢鏈反', 讀者.t, 給名, 鏈, 物, '倍', '換'))
        簿.事實.append(('比較', 'W錢鏈問', 讀者.t, 原, '答', 物, '倍', '換'))
    elif 利問:
        簿.事實.append(('比較', 'W錢鏈問', 讀者.t, 鏈, 原, 物, '差', '答'))
    else:
        簿.事實.append(('比較', 'W錢鏈問', 讀者.t, 鏈, '答', 物, '倍', '換'))
    簿.問 = '答'
    讀者.未接 = getattr(讀者, '未接', set()) - {d['名'] for d in 量們}
    return None
_標詞 = {'cost', 'costs', 'worth', 'price', 'priced', 'need', 'needs', 'needed'}

def _還差帳(讀者, 問句, 項們, 鍵們, 量們, 物):
    m = re.match('(?i)^how much (?:(?P<more>more) )?(?:money )?(?:does|do|did|will) (?P<s>[A-Z][a-z]+|he|she|they) (?P<still>still )?need(?: to [a-z ]+)?\\?$', 問句.strip())
    if not m or not (m['more'] or m['still']):
        return None
    import 每句出事實 as M
    try:
        import 骨架 as G
    except Exception:
        return None
    句們 = M._句們(讀者.原文 or '')
    代 = {'he', 'she', 'they', 'it'}
    骨們 = {}
    人們 = set()
    for i in {k[0] for k in 鍵們}:
        if not 0 <= i < len(句們):
            return '世界事實·錢：還差帳：數的句號對不上'
        try:
            骨們[i] = G.骨架(_題正規(句們[i])) or {}
        except Exception:
            骨們[i] = {}
        for k in ('主體', '對象'):
            n = (骨們[i].get(k) or {}).get('名') or ''
            if n[:1].isupper() and n.lower() not in 代:
                人們.add(n)
    S = m['s']
    if S.lower() in 代:
        if len(人們) != 1:
            return '世界事實·錢：還差帳：問句代名詞指不定是誰'
        S = next(iter(人們))
    是S = lambda n: bool(n) and (n == S or (n.lower() in 代 and 人們 == {S}))
    標, 得, 失 = ([], [], [])
    轉交 = {((骨們[鍵[0]].get('主體') or {}).get('名'), x.get('值')) for x, 鍵 in zip(項們, 鍵們) if x.get('向') == '失' and 是S((骨們[鍵[0]].get('對象') or {}).get('名')) and (not 是S((骨們[鍵[0]].get('主體') or {}).get('名')))}
    for k, (x, 鍵) in enumerate(zip(項們, 鍵們)):
        骨 = 骨們[鍵[0]]
        主 = (骨.get('主體') or {}).get('名')
        對 = (骨.get('對象') or {}).get('名')
        詞 = set(x.get('詞') or [])
        c = 讀者.簿.數格.get(鍵) or {}
        向 = x.get('向')
        if 向 == '得' and 主 and 主[:1].isupper() and (主.lower() not in 代) and (not 是S(主)) and (not 對) and ((主, x.get('值')) in 轉交):
            continue
        if c.get('角色') == '持有' and c.get('主') == S or (是S(主) and 詞 & {'has', 'have', 'had', 'saved', '持有'} and (not 詞 & {'spent', 'paid', 'gave', 'lost'})):
            得.append(k)
        elif 詞 & _標詞 and '持有' not in 詞 and (c.get('角色') != '持有') and (not 主 or 是S(主)):
            標.append(k)
        elif 是S(主) and 向 in ('得', '失'):
            (得 if 向 == '得' else 失).append(k)
        elif 是S(對) and 向 == '失' and 主 and (not 是S(主)):
            得.append(k)
        else:
            return f"世界事實·錢：還差帳：{x.get('值')} 這筆錢歸不到 {S} 的帳（不是 {S} 的進出）"
    if len(標) != 1 or not 得:
        return '世界事實·錢：還差帳：目標價不是恰好一筆，或 S 沒有錢'
    量名, 換算行, 名 = ({}, [], {})
    for k in 標 + 得 + 失:
        if k < len(量們):
            名[k] = 量們[k]['名']
        else:
            名[k] = f'錢c0_還{k}'
            _設(讀者, 名[k], 項們[k], 量名表=量名, 事實表=換算行)
    差, 左 = ('錢c0_差', '錢c0_左')
    量名[差] = None
    t = 讀者.t
    事實 = list(換算行)
    if 失:
        量名[左] = None
        事實.append(('加總', 'W錢c0.還1', t, 左, [名[標[0]]] + [名[k] for k in 失]))
        事實.append(('加總', 'W錢c0.還2', t, 左, [名[k] for k in 得] + [差]))
    else:
        事實.append(('加總', 'W錢c0.還1', t, 名[標[0]], [名[k] for k in 得] + [差]))
    事實.append(('比較', 'W錢c0問', t, 差, '答', 物, '倍', '換'))
    return {'事實': 事實, '量名': 量名, '問': '答', '用數': list(鍵們), '答範圍': '>0', '來源': f"世界事實·錢:還差帳 {S} 標←{項們[標[0]]['值']} 得←{[項們[k]['值'] for k in 得]} 失←{[項們[k]['值'] for k in 失]}"}

def _類問(讀者, 問句, 類, 等們, 借=(), 問=None):
    混 = _錢單位混問(讀者, 問句)
    if 混:
        return 混
    if 類 == '錢':
        r = _單價合計(讀者, 問句)
        if r != '不歸':
            return r
        if _單價合計問b.search(問句.strip()):
            return '世界事實·錢：What is the total amount of money … spends 只歸單價合計，配不上'
    量們 = _類狀(讀者, 類)
    if not 量們 and (not 借):
        return f'世界事實·{類}：沒有{類}句，問句不歸{類}'
    借格 = {x['格'] for x in 借 if x.get('格')} | {g for x in 借 for g in x.get('格們', ())}
    實鍵 = _實購鍵(讀者, 量們) if 類 == '錢' else set()
    別 = _別人的數(讀者, {d['名'] for d in 量們} | 借格, 借, 略鍵=_旁人非錢物鍵(讀者, 問句) | 實鍵 if 類 == '錢' else ())
    if 別:
        return f"世界事實·{類}：還有別的讀者讀的數沒接到所求（{'、'.join(別[:3])}）"
    if 問 is None:
        s = _題正規(問句)
        問 = _讀問(s, s)
    if 類 == '錢':
        r = _最多買(讀者, 問句, 量們, 借)
        if r != '不歸':
            return r
        r = _百分鏈(讀者, 問句, 問, 量們, 借)
        if r != '不歸':
            return r
    if 問 is None:
        return f'世界事實·{類}：問句讀不出所求'
    問 = dict(問, 詞=_去介片(問.get('詞') or []))
    項們 = [d['項'] for d in 量們] + list(借)
    鍵們 = [d['鍵'] for d in 量們] + [x['鍵'] for x in 借]
    同邊 = None
    if 類 == '錢':
        原句們 = 題文正規.切句(讀者.原文 or '')
        錢項 = [x for x in 項們 if 量綱(x.get('單位'))[0] == '美元貨幣']
        for x in 錢項:
            位們 = [w for w in (_價的位(s, x['值']) for s in 原句們[:-1]) if w]
            x['位'] = 位們[0] if len(位們) == 1 else {}
        問位 = _前後位(原句們[-1]) if 原句們 else {}
        if len(原句們) > 1 and (p := _問價位(原句們[-1])):
            問位.setdefault('discount', p)
        問 = dict(問, 位=問位)
        邊 = 價的兩邊(讀者.原文)
        if 邊 and 邊[1] == 邊[2] and (len(錢項) == 1) and (錢項[0] in 項們[:len(量們)]):
            同邊 = 量們[項們.index(錢項[0])]['名']
    簿 = 讀者.簿
    物 = 簿.物號(類)
    簿.物註[物] = '可分'
    if 同邊:
        組們 = [{'事實': [('比較', 'W錢c0問', 讀者.t, 同邊, '答', 物, '倍', '換')], '量名': {}, '問': '答', '用數': list(鍵們), '答範圍': '>0', '來源': '世界事實·錢:折扣同一邊，題目給的就是所求'}]
    else:
        組們 = _配組(讀者, 類, 等們, 量們, 項們, 鍵們, 問, 物)
    if isinstance(組們, str):
        return 組們
    併用 = False
    if not 組們 and 類 == '錢':
        併 = _多價併(讀者, 量們, 項們)
        if 併 and len(併[0]) == 1 and (len(併[1]) == 1):
            pass
        elif 併:
            組們 = _配組(讀者, 類, 等們, 併[0], 併[1], 鍵們, 問, 物, 前行=併[2])
            if isinstance(組們, str):
                return 組們
            if 組們:
                量們 = 量們 + [d for d in 併[0] if d.get('併')]
                併用 = True
    if not 組們 and 類 == '錢' and (re.search(_字RE('花費問'), 問句) or (併 and len(併[0]) == 1 and re.search(_字RE('付動'), 問句) and (not re.search(_字RE('找零問'), 問句)))):
        組們 = _花費等價(讀者, 類, 量們, 項們, 鍵們, 物)
        if not 組們 and 併 and (len(併[1]) == len(併[0])):
            新鍵 = [d.get('鍵') for d in 併[0]]
            組們 = _花費等價(讀者, 類, 併[0], 併[1], 新鍵, 物)
            for g in 組們:
                g['事實'] = list(併[2]) + g['事實']
                g['量名'] = dict(g['量名'], **{d['名']: None for d in 併[0] if d.get('併')})
                g['用數'] = list(鍵們)
            if 組們:
                量們 = 量們 + [d for d in 併[0] if d.get('併')]
                併用 = True
    if not 組們 and 類 == '錢':
        r = _還差帳(讀者, 問句, 項們, 鍵們, 量們, 物)
        if isinstance(r, dict):
            組們.append(r)
        elif isinstance(r, str):
            return r
    if not 組們:
        return f'世界事實·{類}：沒有等式配得上（題給數全用、量綱、必詞）'
    if 實鍵 and (not 併用):
        return f'世界事實·{類}：買句的件數沒進等式（只有多價實購能用）'
    簿.量名['答'] = None
    _設(讀者, '換', dict(問, 值=1))
    if len(組們) == 1 and (not 組們[0]['答範圍']):
        簿.事實 += 組們[0]['事實']
        簿.量名.update(組們[0]['量名'])
    else:
        讀者.候選組們 = 簿.候選組們 = 組們
    簿.問 = '答'
    for x in 借:
        if x.get('率行') in 簿.事實:
            簿.事實.remove(x['率行'])
    讀者.未接 = getattr(讀者, '未接', set()) - {d['名'] for d in 量們} - 借格 - {簿.數格[k].get('格') for k in 實鍵 if k in 簿.數格}
    return None

def _多價併(讀者, 量們, 項們):
    import 問句讀法
    import 每句出事實 as M
    表 = 問句讀法.載().get('多價買全') or {}
    r = _多價物(量們)
    if not r or not 表:
        return None
    價, 物們 = r
    句們 = getattr(讀者, '句們', None) or M._句們(讀者.原文 or '')
    實 = _實購(句們, 物們, 問句=句們[-1] if 句們 else '')
    if not 實:
        return None
    件 = 實[0]
    if set(件) != set(物們) and (not _實購問(句們[-1] if 句們 else '')):
        return None
    沒買 = [i for i, 物 in zip(價, 物們) if 物 not in 件]
    倍們 = {i: 件[物] for i, 物 in zip(價, 物們) if 物 in 件}
    if 實[2] and len(量們) != len(倍們) + len(沒買):
        return None
    價 = list(倍們)
    買動 = set(表.get('買動', []))
    非花 = set(表.get('非花錢', []))
    價 += [i for i, d in enumerate(量們) if i not in 價 and i not in 沒買 and (d['項'].get('錢角色') == '價') and 買動 & {w.lower() for w in d['項'].get('詞') or []} and ('for' in {w.lower() for w in d['項'].get('詞') or []}) and (not 非花 & {w.lower() for w in d['項'].get('詞') or []})]
    簿 = 讀者.簿
    物 = 簿.物號('錢')
    合 = 簿.新量名('價和')
    名們, 前行 = ([], [])
    for i in 價:
        k = 倍們.get(i, 1)
        if k == 1:
            名們.append(量們[i]['名'])
            continue
        w, 總 = (簿.新量名('件'), 簿.新量名('件價'))
        簿.量名[w], 簿.量名[總] = (k, None)
        前行.append(('比較', f"W錢件.{量們[i]['名']}", 讀者.t, 總, 量們[i]['名'], 物, '倍', w))
        名們.append(總)
    合項 = {'值': sum((Fraction(str(量們[i]['項']['值'])) * 倍們.get(i, 1) for i in 價)), '單位': 量們[價[0]]['項'].get('單位'), '詞': ['total', 'cost'], '錢角色': '價', '向': '失', '主類': '物品'}
    for i in 沒買:
        c = 簿.數格.get(量們[i].get('鍵'))
        if c is not None:
            c['角色'] = '【未用：沒買】這樣物有報價、題中沒有買'
    新量 = [d for i, d in enumerate(量們) if i not in 價 and i not in 沒買] + [{'名': 合, '項': 合項, '併': True}]
    新項 = [d['項'] for d in 新量] + 項們[len(量們):]
    return (新量, 新項, 前行 + [('加總', 'W錢價和', 讀者.t, 合, 名們)])

def _多價物(量們):
    import 每句出事實 as M
    冠, 價動, 價句動 = (_多價字('價冠'), _多價字('價動'), _多價字('價句動'))
    價 = [i for i, d in enumerate(量們) if d['項'].get('錢角色') == '價' and (d['項'].get('主類') == '物品' or (lambda w: len(w) == 2 and w[0] in 冠 and (w[1] in 價句動))([w.lower() for w in (d['項'].get('詞') or [])[:3:2]]))]
    if len(價) < 2:
        return None
    物們 = []
    for i in 價:
        詞 = [w.lower() for w in 量們[i]['項'].get('詞') or []]
        k = next((j for j, w in enumerate(詞) if w in 價動), None)
        if not k:
            return None
        物們.append(M._幹(詞[k - 1]))
    if len(set(物們)) != len(物們):
        return None
    return (價, 物們)

def _實購鍵(讀者, 量們):
    import 每句出事實 as M
    r = _多價物(量們)
    if not r:
        return set()
    句們 = getattr(讀者, '句們', None) or M._句們(讀者.原文 or '')
    實 = _實購(句們, r[1], 問句=句們[-1] if 句們 else '')
    if not 實:
        return set()
    鍵 = set()
    for i, n in 實[1]:
        for k, c in 讀者.簿.數格.items():
            if isinstance(k, tuple) and k[0] == i and (str(c.get('文')) == str(n)) and (k not in 鍵):
                鍵.add(k)
                break
    return 鍵

def _多價字(k) -> set:
    import 問句讀法
    return set((問句讀法.載().get('多價買全') or {}).get(k, []))

def _字RE(k) -> str:
    return '(?i)\\b(?:' + '|'.join(map(re.escape, sorted(_多價字(k), key=len, reverse=True))) + ')\\b'

def _實購問(問句) -> bool:
    return bool(re.search('(?i)^how much (?:money |change )?(?:did|does|do|will|would) .*' + _字RE('實購問動')[4:], 問句))

def _買件(句, 物們, 表):
    import 每句出事實 as M
    買動, 全指 = (set(表.get('買動', [])), set(表.get('全指', [])))
    冠 = set(表.get('件冠', []))
    被 = re.match('^\\s*(?:(?P<p>[A-Za-z]+),?\\s+)?(?P<o>(?:\\d+(?:\\.\\d+)?|[A-Za-z]+) .+?) (?:' + '|'.join(map(re.escape, 表.get('被動be', []))) + ') (?P<v>' + '|'.join(map(re.escape, 表.get('買動被動', []))) + ') by (?P<w>[A-Z][a-z]+)\\s*[.!]?$', 句) if 表.get('被動be') else None
    if 被 and (not 被['p'] or 被['p'].lower() in set(表.get('主詞前略', []))) and (re.match('\\d', 被['o']) or 被['o'].split()[0].lower() in 冠):
        句 = f"{(被['p'] + ' ' if 被['p'] else '')}{被['w']} {被['v']} {被['o']}."
    字 = re.findall('[A-Za-z]+|\\d+(?:\\.\\d+)?', 句)
    低 = [w.lower() for w in 字]
    j = next((k for k, w in enumerate(低) if w in 買動 and (not (k and 低[k - 1] in 表.get('買動前非事件', [])))), None)
    if j is None:
        return None
    略 = set(表.get('主詞前略', []))
    主 = ' '.join((w for w in 字[:j] if w.lower() not in 略))
    後 = 低[j + 1:]
    if not 後:
        return False
    if len(後) >= 3 and re.fullmatch('\\d+', 後[0]) and (後[1:3] == ['of', 'each']):
        return (主, {x: Fraction(後[0]) for x in 物們}, [後[0]])
    if any((x in 全指 for x in 後[:2])):
        return (主, {x: Fraction(1) for x in 物們}, [])
    件, k, 數字 = ({}, 0, [])
    另買 = bool(re.search('(?i)\\bfor \\$?\\d', 句))
    while k < len(後):
        w = 後[k]
        if re.fullmatch('\\d+(?:\\.\\d+)?', w):
            n = Fraction(w)
        elif w in 冠:
            n = Fraction(1)
        else:
            break
        名 = next((m for m in (k + 1, k + 2) if m < len(後) and M._幹(後[m]) in 物們), None)
        if 名 is None:
            if not 另買 or k + 1 >= len(後):
                return False
            名 = k + 1
        else:
            x = M._幹(後[名])
            件[x] = 件.get(x, Fraction(0)) + n
            if w not in 冠:
                數字.append(w)
        k = 名 + 1
        if k + 1 < len(後) and 後[k] == 'and' and (re.fullmatch('\\d+(?:\\.\\d+)?', 後[k + 1]) or 後[k + 1] in 冠):
            k += 1
            continue
        break
    if 買動 & set(後[k:]) or any((M._幹(w) in 物們 for w in 後[k:])) or (k < len(後) and re.search('\\d', ' '.join(後[k:])) and (not set(表.get('買後付款詞', [])) & set(後[k:]))):
        return False
    return (主, 件, 數字) if 件 or 另買 else False

def _實購(句們, 物們, 問句=''):
    import 問句讀法
    表 = 問句讀法.載().get('多價買全') or {}
    if not 表:
        return None
    代, 非名 = (set(表.get('代', [])), set(表.get('非名', [])))
    各, 數, 最近 = ({}, [], None)
    for i, s in enumerate(句們[:-1]):
        m = re.match('^\\s*([A-Z][a-z]+)\\b', s)
        r = _買件(s, 物們, 表)
        if r is not None:
            if r is False:
                return None
            主, 件i, 數字 = r
            主 = 主.lower()
            if 主 in 代 or not 主:
                if 最近 is None:
                    return None
                import 吸附
                性 = (表.get('代性') or {}).get(主)
                if 性 and 吸附._性別(最近) not in (性, None):
                    return None
                主 = 最近
            for x, n in 件i.items():
                各.setdefault(主, {})
                各[主][x] = 各[主].get(x, Fraction(0)) + n
            數 += [(i, w) for w in 數字]
            if 主 not in 代:
                最近 = 主
        elif m and m.group(1).lower() not in 非名 | 代:
            最近 = m.group(1).lower()
    if not 各:
        return None
    問名 = {w.lower() for w in re.findall('\\b[A-Z][a-z]+\\b', re.sub('^\\s*\\w+', '', 問句))}
    if len(各) == 1:
        主 = next(iter(各))
        if 問名 and (not 問名 & set(主.split())):
            return None
        return (各[主], 數, False)
    中 = [k for k in 各 if 問名 & set(k.split())]
    if len(中) != 1 or len(問名) != 1:
        return None
    return (各[中[0]], 數, True)

def _花費等價(讀者, 類, 量們, 項們, 鍵們, 物):
    簿 = 讀者.簿
    組們 = []
    價們 = [i for i, x in enumerate(項們) if x.get('錢角色') == '價']
    if len(價們) == 1 and all((x.get('錢角色') == '持有' for i, x in enumerate(項們) if i != 價們[0])):
        i = 價們[0]
        名 = 量們[i]['名'] if i < len(量們) else f'{類}c0_價'
        量名, 換算行 = ({}, [])
        if i >= len(量們):
            _設(讀者, 名, 項們[i], 量名表=量名, 事實表=換算行)
        組們.append({'事實': 換算行 + [('比較', f'W{類}c0問', 讀者.t, 名, '答', 物, '倍', '換')], '量名': 量名, '問': '答', '用數': list(鍵們), '答範圍': '', '來源': f'世界事實·{類}:花費＝價（持有的錢未用）'})
        for k, x in enumerate(項們):
            if k != i:
                c = 簿.數格.get(鍵們[k])
                if c is not None:
                    c['角色'] = '【未用：持有】問花費時持有的錢只做檢查'
    return 組們

def _配組(讀者, 類, 等們, 量們, 項們, 鍵們, 問, 物, 前行=()):
    組們 = []
    for 等 in 等們:
        for 配 in 配槽(等, 項們, 問):
            if len(配['用']) != len(項們):
                continue
            範 = 等.get('範圍', {})
            if not all((_範圍(範.get(s), Fraction(str(項們[src]['值']))) for s, src in 配['槽'].items() if isinstance(src, int))):
                continue
            j = len(組們)
            名, 量名, 換算行 = ({}, {}, [])
            for 槽名, src in 配['槽'].items():
                if isinstance(src, int) and src < len(量們):
                    名[槽名] = 量們[src]['名']
                    if 量們[src].get('併'):
                        量名[名[槽名]] = None
                else:
                    名[槽名] = f'{類}c{j}_{槽名}'
                    if isinstance(src, int):
                        _設(讀者, 名[槽名], 項們[src], 量名表=量名, 事實表=換算行)
                    else:
                        量名[名[槽名]] = None
            行們, 新 = 編譯(等, 名, 前綴=f'{類}c{j}_')
            量名.update(dict(新))
            事實 = list(前行) + list(換算行)
            for i, L in enumerate(行們):
                m = re.fullmatch('t0 比較\\((\\S+), (\\S+), 物1, 倍 (\\S+)\\)', L)
                if m:
                    事實.append(('比較', f'W{類}c{j}.{i}', 讀者.t, m.group(1), m.group(2), 物, '倍', m.group(3)))
                    continue
                m = re.fullmatch('t0 加總\\((\\S+), (\\S+), (\\S+)\\)', L)
                if m:
                    事實.append(('加總', f'W{類}c{j}.{i}', 讀者.t, m.group(1), [m.group(2), m.group(3)]))
                    continue
                return f'世界事實·{類}：編譯行看不懂 {L}'
            問槽 = next((k for k, v in 配['槽'].items() if v == '問'))
            事實.append(('比較', f'W{類}c{j}問', 讀者.t, 名[問槽], '答', 物, '倍', '換'))
            組們.append({'事實': 事實, '量名': 量名, '問': '答', '用數': list(鍵們), '答範圍': 範.get(問槽) or '', '來源': f"世界事實·{類}:{等['名']} " + '，'.join((f"{s}←{('問' if v == '問' else '?' if v is None else 項們[v]['值'])}" for s, v in 配['槽'].items()))})
    return 組們

def 錢句(讀者, 句號, 句):
    if _全買句(讀者, 句):
        return None
    return _類句(讀者, 句號, 句, '錢', lambda g: g in ('美元貨幣', '比'))

def _全買句(讀者, 句) -> bool:
    if not (_全買形(句) or _點名買形(句, getattr(讀者, '句們', None) or [])):
        return False
    價 = [d for d in _類狀(讀者, '錢') if d['項'].get('錢角色') == '價' or set(d['項'].get('詞') or []) & {'costs', 'cost'}]
    return len(價) >= 2

def _點名買形(句, 句們) -> bool:
    import 問句讀法
    import 每句出事實 as M
    if re.search('\\d', 句) or not 句們:
        return False
    表 = 問句讀法.載().get('多價買全') or {}
    物們 = {M._幹(m.group(1)) for s in 句們 for m in re.finditer(_字RE('價冠') + '\\s+([a-z]+)\\s+costs?\\s+\\$?\\d', s)}
    if len(物們) < 2 or not 表:
        return False
    r = _買件(句, 物們, 表)
    return bool(r) and bool(r[1]) and (not r[2])

def _全買形(句) -> bool:
    import 問句讀法
    if re.search('\\d', 句):
        return False
    表 = 問句讀法.載().get('多價買全') or {}
    m = re.match('^\\s*(?:[A-Z][a-z]+|He|She|They|I|We)\\s+(?:then\\s+|also\\s+)?([a-z]+)\\s+(.+?)\\s*[.!]?\\s*$', 句)
    if not m or m.group(1) not in set(表.get('買動', [])):
        return False
    尾 = m.group(2).lower()
    return bool(re.fullmatch('(?:' + '|'.join(map(re.escape, 表.get('全指', []))) + ')(?:\\s+of\\s+them)?(?:\\s+(?:items|things))?', 尾))

def 全買句文(句, 句們) -> bool:
    return _點名買形(句, 句們) or (_全買形(句) and sum((1 for s in 句們 if re.search('\\bcosts?\\b', s) and re.search('\\d', s))) >= 2)

def _單價含固定費(讀者, 問句):
    簿 = 讀者.簿
    if len(簿.數格) != 3 or not re.search('(?i)\\b(?:fixed|flat)\\b', 讀者.原文 or ''):
        return '不歸'
    m = re.fullmatch('how many ([a-z]+(?: [a-z]+)?) (?:does|did) ([a-z]+) (?:buy|purchase)\\?', 問句.strip().lower())
    if not m:
        return '不歸'
    物名, 買家 = m.groups()
    句們 = 讀者.句們
    if len(句們) != 3:
        return '不歸'
    格們 = {}
    for k, c in 簿.數格.items():
        i, 起 = k
        s = 句們[i].lower()
        左, 右 = (s[:起].rstrip(' $'), s[起 + len(c['文']):].strip(' .'))
        if c.get('角色') == '率' and 左.endswith((' sells ' + 物名 + ' for', ' sold ' + 物名 + ' for', ' sells ' + 物名 + ' at')):
            角 = '單價'
        elif c.get('角色') == '率的量' and 右 in ('dollar', 'dollars'):
            角 = '固定費'
        elif 左 in (買家 + ' pays', 買家 + ' paid', 買家 + ' spends', 買家 + ' spent') and re.fullmatch('dollars? (?:in total|altogether|in all)', 右):
            角 = '總付'
        else:
            return '不歸'
        格們[角] = (k, c)
    if len(格們) != 3:
        return '不歸'
    (kp, p), (kf, f), (kt, t) = [格們[x] for x in ('單價', '固定費', '總付')]
    率行 = [r for r in 簿.事實 if r[0] == '率' and r[3] == p['格'] and (r[6] == p['值'])]
    if len(率行) != 1 or f['格'] != p['格'] or kp[0] != kf[0] or (t.get('主', '').lower() != 買家):
        return '不歸'
    if not re.fullmatch(' dollars? each and (?:charges?|charged) (?:a )?(?:fixed|flat) (?:(?:delivery|shipping|handling) )?fee of ', 句們[kp[0]][kp[1] + len(p['文']):kf[1]].lower()):
        return '不歸'
    if kt[0] == kp[0] or re.search('\\b(?:not|never|discount|coupon|tax|refund|free|extra|additional|per|unless|if|off)\\b', 讀者.原文.lower()):
        return '不歸'
    r = 率行[0]
    總, 底 = r[3:5]
    付款 = [a for a in 簿.事實 if a[0] == '移轉' and a[4] == '外' and (a[6] == t['值'])]
    if len(付款) != 1 or 付款[0][5] not in (r[5], 簿.物.get('total')):
        return '不歸'
    移 = 付款[0]
    費, 付 = (簿.新量名('費'), 簿.新量名('付'))
    簿.量名.update({總: None, 費: f['值'], 付: t['值']})
    簿.數格[kf] = dict(f, 格=費, 角色='固定費')
    簿.數格[kt] = dict(t, 格=付, 角色='總付', 物='dollar')
    簿.行角色[r[1]] = f'單價 {物名} 源{kp}'
    簿.行角色['W含費'] = f'總付 源{kt}＝小計＋固定費 源{kf}'
    幣 = r[5]
    簿.事實 = [(*a[:4], 幣, a[5]) if a[0] == '量' and a[3:5] == (移[3], 移[5]) else (*a[:5], 幣, 付) if a == 移 else a for a in 簿.事實]
    讀者.候選組們 = 簿.候選組們 = [{'事實': [('加總', 'W含費', 讀者.t, 付, [總, 費])], '量名': {}, '問': 底, '用數': [kp, kf, kt], '答範圍': '整>=0', '來源': '世界事實·錢:單價與固定費'}]
    簿.問 = 底
    讀者.未接 = getattr(讀者, '未接', set()) - {總, 底, t['格']}
    return None

def 錢問(讀者, 問句):
    if _單價含固定費(讀者, 問句) is None:
        return None
    return _類問(讀者, 問句, '錢', [x for x in 載入() if x.get('類') == '錢'], 借=_借錢(讀者) + _借時(讀者))
_單位詞 = '(?:feet|foot|inches|inch|yards?|miles?|meters?|centimeters?|millimeters?|kilometers?|ft|in|m|cm)'

def _形詞們(讀者):
    t = re.sub(f'(?i)\\b(?:square|sq)\\s+{_單位詞}\\b', ' ', 讀者.原文 or '').lower()
    return set(re.findall('\\b(?:rectangle|rectangular|square|triangle|triangular)\\b', t))
_形 = 'rectangle|rectangular|square|triangle|triangular'
_形歸 = {'rectangular': 'rectangle', 'triangular': 'triangle'}

def _形提(s):
    t = re.sub(f'(?i)\\b(?:square|sq)\\s+{_單位詞}\\b', lambda m: ' ' * len(m.group(0)), s).lower()
    out = []
    for m in re.finditer(f'\\b(?:(another|a second|a different|a new|the first|first|the original|the second|second|the other)\\s+(?:[a-z]+\\s+)?)?({_形})\\b', t):
        序 = m.group(1)
        序 = None if not 序 else '一' if 'first' in 序 or 'original' in 序 else '二' if 序 in ('the second', 'second') else '他' if 序 == 'the other' else '新'
        out.append((m.start(), _形歸.get(m.group(2), m.group(2)), 序))
    return out

def _形件(讀者):
    import 每句出事實 as M
    import 物件集合
    件形, 句提, 上 = ([], {}, None)
    件持 = {}
    for i, s in enumerate(M._句們(讀者.原文 or '')):
        for 位, 形, 序 in _形提(s):
            同 = [k for k, f in enumerate(件形, 1) if f == 形]
            h = 物件集合.持有者們(s, 位) if 序 is None and 同 else frozenset()
            if h:
                同 = [k for k in 同 if not 件持.get(k) or 件持[k] & h]
            if 序 == '新':
                件形.append(形)
                k = len(件形)
            elif 序 == '一':
                k = 1 if 件形 else 件形.append(形) or 1
            elif 序 == '二':
                k = 2 if len(件形) >= 2 else 件形.append(形) or len(件形)
            elif 序 == '他':
                k = (2 if 上 == 1 else 1) if len(件形) == 2 else -1
            elif len(同) == 1:
                k = 同[0]
            elif not 同:
                件形.append(形)
                k = len(件形)
            else:
                k = -1
            if k > 0:
                件持[k] = 件持.get(k, frozenset()) | (h or 物件集合.持有者們(s, 位))
            句提.setdefault(i, []).append((位, k))
            上 = k if k > 0 else 上
    return (件形, 句提)

def _數件(讀者, 句號, 起):
    件形, 句提 = _形件(讀者)
    前 = [k for 位, k in 句提.get(句號, []) if 位 <= 起]
    if 前:
        return 前[-1]
    for i in sorted((i for i in 句提 if i < 句號), reverse=True):
        return 句提[i][-1][1]
    後 = 句提.get(句號, [])
    return 後[0][1] if 後 else 1 if 件形 else -1

def _問件(讀者, 問句):
    件形, _ = _形件(讀者)
    提 = _形提(問句)
    if not 提:
        return 1 if len(件形) == 1 else -1
    _, 形, 序 = 提[0]
    if 序 == '一':
        return 1 if 件形 and 件形[0] == 形 else -1
    if 序 == '二':
        return 2 if len(件形) >= 2 and 件形[1] == 形 else -1
    if 序 is not None:
        return -1
    同 = [k for k, f in enumerate(件形, 1) if f == 形]
    return 同[0] if len(同) == 1 else -1
_比增 = 'more|longer|greater|larger|wider|taller|higher'
_比減 = 'less|shorter|smaller|narrower|lower'

def _屬詞們():
    return sorted({w for e in 載入() if e.get('類') == '幾何' for v in e['槽'].values() if v['量綱'] == 'A' for w in v.get('必詞') or [] if ' ' not in w}, key=len, reverse=True)

def _屬比們(讀者, 句號, 句):
    import 每句出事實 as M
    屬 = '|'.join(_屬詞們())
    倍 = '|'.join(sorted(M._倍值, key=len, reverse=True))
    頭 = f'\\b(?:its|the|a|an)\\s+(?P<a>{屬})(?:\\s+of\\s+(?:the|its)\\s+[a-z]+)?\\s+(?:that\\s+|which\\s+)?(?:is|was|measures)\\s+'
    尾 = f'\\s+(?:its|the|their)\\s+(?P<b>{屬})\\b'
    差式 = re.compile(頭 + f'(?P<n>\\d+(?:\\.\\d+)?)\\s+(?:(?P<u>[a-z]+)\\s+)?(?P<w>{_比增}|{_比減})\\s+than' + 尾, re.I)
    倍式 = re.compile(頭 + f'(?P<k>{倍}|(?P<d>\\d+(?:\\.\\d+)?)\\s+times)(?:\\s+as\\s+[a-z]+\\s+as)?' + 尾, re.I)
    數們 = {x[0]: x for x in M._數們(句) if x[0] is not None}
    out = []
    for 型, 式 in (('差', 差式), ('倍', 倍式)):
        for m in 式.finditer(句):
            a, b = (m.group('a').lower(), m.group('b').lower())
            簿 = 讀者.簿
            名 = 簿.新量名('幾何比')
            if 型 == '差':
                u = m.group('u')
                if not u or not str(量綱(u)[0] or '').startswith('長度'):
                    return f"世界事實·幾何：比較的差 {m.group('n')} 沒有長度單位"
                項 = {'值': Fraction(m.group('n')), '單位': u, '詞': []}
                位 = m.start('n')
                if re.fullmatch(_比減, m.group('w'), re.I):
                    a, b = (b, a)
            else:
                項 = {'值': Fraction(m.group('d')) if m.group('d') else M._倍值[m.group('k').lower()], '單位': '', '詞': []}
                位 = m.start('d') if m.group('d') else None
            if 型 == '差':
                _設(讀者, 名, 項)
            else:
                簿.量名[名] = 項['值']
            if 位 is not None:
                if 位 not in 數們:
                    return f'世界事實·幾何：比較的數讀不到（{m.group(0)}）'
                讀者.登記(句號, 數們[位], 名, '', _單(項['單位']) if 項['單位'] else '倍', '比較差' if 型 == '差' else '比較倍', f'W{句號}.比{len(out)}')
            out.append((m.span(), {'名': 名, '比': (a, b, 型, 名), '件': _數件(讀者, 句號, m.start()), '項': 項, '鍵': (句號, 位)}))
    return out

def 幾何句(讀者, 句號, 句):
    if not _形詞們(讀者):
        return '世界事實·幾何：題目沒有形狀詞（rectangle／square／triangle）'
    import 每句出事實 as M
    比們 = _屬比們(讀者, 句號, 句)
    if isinstance(比們, str):
        return 比們
    剩 = 句
    for (起, 終), _ in 比們:
        剩 = 剩[:起] + ' ' * (終 - 起) + 剩[終:]
    r = None
    前 = len(_類狀(讀者, '幾何'))
    if not 比們 or M._數們(剩):
        r = _類句(讀者, 句號, 剩, '幾何', lambda g: bool(g) and str(g).startswith('長度'))
        if r is None:
            for d, n in zip(_類狀(讀者, '幾何')[前:], M._數們(剩)):
                d['件'] = _數件(讀者, 句號, n[0])
    if r is None:
        for _, d in 比們:
            _類狀(讀者, '幾何').append(d)
            讀者.未接 = getattr(讀者, '未接', set()) | {d['名']}
    return r

def 幾何問(讀者, 問句, 求格=False):
    import 圖形關係
    r = 圖形關係.問(讀者, 問句)
    if r != '不歸':
        return r
    import 物件集合
    r = 物件集合.物件問(讀者, 問句)
    if r != '不歸':
        return r
    件 = _問件(讀者, 問句)
    if 件 < 1:
        return '世界事實·幾何：問的是哪一個圖形指涉不明'
    件形, _ = _形件(讀者)
    等們 = _形等們(件形[件 - 1])
    if not 等們:
        return f'世界事實·幾何：{件形[件 - 1]} 沒有等式'
    全 = _類狀(讀者, '幾何')
    if not 全:
        return '世界事實·幾何：沒有幾何句'
    量們 = [d for d in 全 if d.get('件') == 件]
    if len(量們) != len(全):
        return '世界事實·幾何：有別的圖形（或屬哪個不明）的數沒接到所求（' + '、'.join((str(d['項']['值']) for d in 全 if d not in 量們)) + '）'
    別 = _別人的數(讀者, {d['名'] for d in 量們})
    if 別:
        return f"世界事實·幾何：還有別的讀者讀的數沒接到所求（{'、'.join(別[:3])}）"
    s = _題正規(問句)
    問 = _讀問(s, s)
    if 問 is None or not 量綱(問.get('單位'))[0]:
        單們 = {_單(d['項']['單位']) for d in 量們 if d['項']['單位'] and (not str(量綱(d['項']['單位'])[0]).endswith('^2'))}
        if len(單們) != 1:
            return '世界事實·幾何：問句沒寫單位、題給長度單位又不唯一'
        u = 單們.pop()
        詞 = re.findall("[a-z']+", s.lower())
        if any((_必中(v, {'詞': 詞}) for 等 in 等們 for v in 等['槽'].values() if v['量綱'] == 'A^2')):
            u = f'square {u}'
        問 = {'單位': u, '每': None, '詞': 詞, '剩': False}
    import 單位換算
    底 = lambda u: re.sub('^(?:square|cubic) ', '', str(u))
    if any((d['項']['單位'] and 單位換算.單位(底(d['項']['單位'])) and 單位換算.單位(底(問['單位'])) and (單位換算.倍(底(d['項']['單位']), 底(問['單位'])) is None) for d in 量們)):
        return '世界事實·幾何：題給的單位換不成問的單位'
    問名, 因 = _幾何件解(讀者, 等們, 量們, 問, 'g', 可給=求格)
    if 因:
        return 因
    簿 = 讀者.簿
    物 = 簿.物號('幾何')
    簿.量名['答'] = None
    _設(讀者, '換', dict(問, 值=1))
    簿.事實.append(('比較', 'W幾何問', 讀者.t, 問名, '答', 物, '倍', '換'))
    簿.問 = '答'
    讀者.未接 = getattr(讀者, '未接', set()) - {d['名'] for d in 量們}
    return None

def 幾何求格(讀者, 問句, 前='幾何格'):
    簿 = 讀者.簿
    舊問, 前長, 舊未接 = (簿.問, len(簿.事實), set(getattr(讀者, '未接', set()) or set()))
    if '答' in 簿.量名 or '換' in 簿.量名:
        return None
    try:
        r = 幾何問(讀者, 問句, 求格=True)
    except Exception:
        r = '例外'
    if r is not None:
        del 簿.事實[前長:]
        簿.量名.pop('答', None)
        簿.問, 讀者.未接 = (舊問, 舊未接)
        return None
    新, 新換 = (簿.新量名(前), 簿.新量名(前 + '換'))
    簿.量名[新] = None
    簿.量名.pop('答', None)
    簿.量名[新換] = 簿.量名.pop('換', None)
    for 表 in (getattr(簿, '量值', None), getattr(簿, '量式', None)):
        if 表 is not None and '換' in 表:
            表[新換] = 表.pop('換')
    改 = {'答': 新, '換': 新換}
    for k in range(前長, len(簿.事實)):
        f = 簿.事實[k]
        簿.事實[k] = (f[0], f'K.{新換}' if f[1] == 'K.換' else f[1]) + tuple((改.get(x, x) if isinstance(x, str) else x for x in f[2:]))
    簿.問 = 舊問
    f = next((f for f in 簿.事實[前長:] if f[1] == 'W幾何問'))
    return (新, f[5])

def _形等們(形):
    return [x for x in 載入() if x.get('類') == '幾何' and 形 in {_形歸.get(w, w) for w in x.get('題詞') or []}]

def _件主們(讀者):
    import 每句出事實 as M
    _, 句提 = _形件(讀者)
    句們 = M._句們(讀者.原文 or '')
    out = {}
    for i, 提們 in 句提.items():
        t = 句們[i].lower() if i < len(句們) else ''
        for 位, k in 提們:
            m = re.compile(f'\\b(?:{_形})\\s+([a-z]+)\\b').search(t, 位)
            if k > 0 and m and (m.group(1) not in _非屬主):
                out.setdefault(k, set()).add(M._幹(m.group(1)))
    return out
_非屬主 = {'is', 'was', 'has', 'had', 'with', 'that', 'which', 'whose', 'of', 'and', 'are', 'were', 'measures', 'measuring', 'in', 'inside'}

def _幾何件解(讀者, 等們, 量們, 問, 前綴, 可給=False):
    標 = '' if 前綴 == 'g' else 前綴
    槽們 = {}
    for 等 in 等們:
        for k, v in 等['槽'].items():
            槽們.setdefault(k, v)

    def 配(x):
        綱 = _項綱(x)
        return [k for k, v in 槽們.items() if _必中(v, x) and _配一(v['量綱'], 綱, {}) is not None]
    綁 = {}
    比們 = []
    for d in 量們:
        if '比' not in d:
            continue
        a, b, 型, 值名 = d['比']
        ka = [k for k, v in 槽們.items() if a in (v.get('必詞') or [])]
        kb = [k for k, v in 槽們.items() if b in (v.get('必詞') or [])]
        if len(ka) != 1 or len(kb) != 1 or ka == kb:
            return (None, f'世界事實·幾何：比較的屬性（{a}／{b}）配不到兩個不同的槽')
        比們.append((ka[0], kb[0], 型, 值名))
    for i, d in enumerate(量們):
        if '比' in d:
            continue
        候 = 配(d['項'])
        if len(候) != 1:
            return (None, f"世界事實·幾何：{d['項']['值']} {d['項']['單位']} 配到 {len(候)} 個槽")
        if 候[0] in 綁:
            return (None, f'世界事實·幾何：兩個數都配到 {候[0]}')
        綁[候[0]] = d['名']
    問候 = [k for k in 配(問) if k not in 綁]
    if not 問候 and 可給 and (len(配(問)) == 1):
        問候 = 配(問)
    if len(問候) != 1:
        return (None, f'世界事實·幾何：所求配到 {len(問候)} 個槽')
    簿 = 讀者.簿
    名 = dict(綁)
    for k in 槽們:
        if k not in 名:
            名[k] = 簿.新量名(f'幾何{k}')
            簿.量名[名[k]] = None
    物 = 簿.物號('幾何')
    簿.物註[物] = '可分'
    for j, 等 in enumerate(等們):
        行們, 新 = 編譯(等, {k: 名[k] for k in 等['槽']}, 前綴=f'{前綴}{j}_')
        for v, x in 新:
            簿.量名[v] = x
        for i, L in enumerate(行們):
            m = re.fullmatch('t0 比較\\((\\S+), (\\S+), 物1, 倍 (\\S+)\\)', L)
            if m:
                簿.事實.append(('比較', f'W幾何{標}{j}.{i}', 讀者.t, m.group(1), m.group(2), 物, '倍', m.group(3)))
                continue
            m = re.fullmatch('t0 加總\\((\\S+), (\\S+), (\\S+)\\)', L)
            if m:
                簿.事實.append(('加總', f'W幾何{標}{j}.{i}', 讀者.t, m.group(1), [m.group(2), m.group(3)]))
                continue
            return (None, f'世界事實·幾何：編譯行看不懂 {L}')
    for i, (ka, kb, 型, 值名) in enumerate(比們):
        簿.事實.append(('比較', f'W幾何{標}比{i}', 讀者.t, 名[ka], 名[kb], 物, 型, 值名))
    return (名[問候[0]], None)

def _逗號who(q: str) -> str:
    import 句法解壓 as _解
    _停 = ('The', 'A', 'An', 'On', 'In', 'At', 'After', 'Then', 'If', 'When', 'Before')
    句們 = 題文正規.切句(q)
    新, 改 = ([], False)
    for i, s in enumerate(句們):
        if i == len(句們) - 1 or s.endswith('?') or len(re.findall(', who\\b', s)) != 1:
            新.append(s)
            continue
        m1 = re.match('^([A-Z][a-z]+), who ((?:(?:originally|initially|already|still|then) )?(?:(has|had|have)\\b|[a-z]+\\b)[^,]*), (?!and\\b|who\\b)([a-z]+\\b.*)$', s)
        if m1 and (not m1.group(3)) and (not (_解._定動.search(m1.group(2)) and _解._定動.search(m1.group(4)))):
            m1 = None
        m2 = re.match('^(.*\\bto ([A-Z][a-z]+)), who ((?:then |later |also )?(?!has\\b|have\\b|had\\b|is\\b|was\\b|originally\\b|initially\\b|needs?\\b|needed\\b)[a-z]+\\b.*)$', s) or re.match('^(.*[a-z].*\\b([A-Z][a-z]+)), who ((?!he\\b|she\\b|they\\b|i\\b|we\\b|you\\b|has\\b|have\\b|had\\b|is\\b|was\\b|are\\b|were\\b|originally\\b|initially\\b)[a-z]+\\b.*)$', s)
        if m2 and ' to ' + m2.group(2) not in m2.group(1) and (not (_解._定動.search(m2.group(3)) and _解._數量.search(m2.group(3)))):
            m2 = None
        if m1 and m1.group(1) not in _停:
            新 += [f'{m1.group(1)} {m1.group(2)}.', f'{m1.group(1)} {m1.group(4)}']
            改 = True
        elif m2 and m2.group(2) not in _停:
            新 += [f'{m2.group(1)}.', f'{m2.group(2)} {m2.group(3)}']
            改 = True
        else:
            新.append(s)
    return ' '.join(新) if 改 else q

def 指錢與who子句(q: str) -> str:
    q = _逗號who(q)
    句們 = 題文正規.切句(q)
    if len(句們) < 2:
        return q
    錢 = re.compile('\\$\\d[\\d,]*(?:\\.\\d+)?|\\b\\d[\\d,]*(?:\\.\\d+)? (?:dollars?|cents?)\\b')
    代 = re.compile('^(He|She|They)\\b')
    新 = list(句們)
    for i in range(1, len(句們) - 1):
        s = 句們[i]
        mg = re.search('\\b(gave|gives|handed|hands|lent|lends|passed|passes) it to\\b', s)
        if mg:
            前錢 = 錢.findall(句們[i - 1])
            if len(前錢) == 1:
                s = s[:mg.start()] + f'{mg.group(1)} {前錢[0]} to' + s[mg.end():]
                mp, mn = (代.match(s), re.match('^([A-Z][a-z]+) [a-z]+', 句們[i - 1]))
                if mp and mn and (mn.group(1) not in ('The', 'A', 'An', 'On', 'In', 'At', 'After', 'Then')):
                    s = mn.group(1) + s[mp.end():]
        新[i] = s
    out = []
    狀 = re.compile('(?<=[a-z,] )([A-Z][a-z]+),? who ((?:has|have|had|needs|need|needed)\\b[^.!?]*|(?:is|was|originally|initially)\\b[^.!?,;]*)([.!])$')
    for i, s in enumerate(新):
        mw = 狀.search(s) if i < len(新) - 1 and len(re.findall('\\bwho\\b', s)) == 1 else None
        if mw and 代.match(s):
            mn = re.match('^([A-Z][a-z]+) [a-z]+', 新[i - 1]) if i > 0 else None
            if mn and mn.group(1) not in ('The', 'A', 'An', 'On', 'In', 'At', 'After', 'Then'):
                s = mn.group(1) + s[代.match(s).end():]
                mw = 狀.search(s)
            else:
                mw = None
        if mw:
            out.append(f'{mw.group(1)} {mw.group(2)}{mw.group(3)}')
            s = s[:mw.start()] + mw.group(1) + mw.group(3)
        out.append(s)
    return ' '.join(out) if out != 句們 else q

def 多價各展開(q: str) -> str:
    表 = __import__('問句讀法').載().get('多價買全') or {}
    各指, 買動 = (表.get('各指') or [], 表.get('買動') or [])
    if not 各指 or not 買動:
        return q
    句們 = 題文正規.切句(q)
    物們 = []
    for t in 句們[:-1]:
        for m in re.finditer('(?i)\\b(?:(?:an?|the) ([a-z]+) costs|([a-z]+) cost) \\$?\\d', t):
            if m.group(1):
                w = m.group(1).lower()
                物們.append(w[:-1] + 'ies' if re.search('[^aeiou]y$', w) else w + ('es' if re.search('(?:s|sh|ch|x)$', w) else 's'))
            else:
                物們.append(m.group(2).lower())
    指 = 題文正規.全指對象(q)
    if isinstance(指, tuple):
        單 = {w.rstrip('s') for w in 指[1]}
        物們 = [w for w in 物們 if w in 指[1] or w.rstrip('s') in 單]
        句們[指[0]] = re.sub('\\b(?:both|all)(?: of them)?(?=[.!]$)', '1 of each', 句們[指[0]])
    if len(物們) < 2 or len(set(物們)) != len(物們) or re.search(_字RE('找零問'), 句們[-1]):
        return q
    RE = re.compile('^(?P<s>.*?\\b(?:' + '|'.join(map(re.escape, 買動)) + ')) (?P<n>\\d+(?:\\.\\d+)?) (?:' + '|'.join(map(re.escape, sorted(各指, key=len, reverse=True))) + ')(?P<e>[.!])$')
    import 思考迴圈_方程 as 方
    改 = False
    for i, t in enumerate(句們[:-1]):
        m = RE.match(t) or RE.match(方._數正規(t))
        if m:
            句們[i] = f"{m['s']} " + ' and '.join((f"{m['n']} {w}" for w in 物們)) + m['e']
            改 = True
    return ' '.join(句們) if 改 else q

def 率句改寫(q: str) -> str:
    import 吸附 as _A
    典 = _A._詞典()

    def 是每(w):
        return '吸附·每' in 典.get((w.lower(),), [])
    句們 = 題文正規.切句(q)
    if len(句們) < 2:
        return q
    原們 = list(句們)
    from 英文讀解_實現性 import _語形
    動原, 分詞, 過, _名 = _語形()

    def 原形(w):
        w = w.lower()
        if w in 分詞:
            return 分詞[w]
        for 尾, 補 in (('ied', 'y'), ('ed', 'e'), ('ed', ''), ('d', '')):
            if w.endswith(尾) and w[:-len(尾)] + 補 in 動原:
                return w[:-len(尾)] + 補
        return None

    def 三單(b):
        return b[:-1] + 'ies' if re.search('[^aeiou]y$', b) else b + ('es' if re.search('(?:s|sh|ch|x|o)$', b) else 's')
    for i, s in enumerate(句們[:-1]):
        m = re.match('^([A-Z][a-z]+) ([a-z]+), (\\d[\\d,]*(?:\\.\\d+)?) ([a-z]+(?: [a-z]+)?) (are|is) ([a-z]+) by ((?:a|an|the) [a-z]+|[A-Z][a-z]+)([.!])$', s)
        if not m or not 是每(m.group(1)) or 量綱(m.group(2))[0] not in _時綱:
            continue
        b = 原形(m.group(6))
        主 = m.group(7)
        if not b or (re.search('s$', 主.split()[-1]) and 主[0].islower()):
            continue
        主 = 主[0].upper() + 主[1:]
        句們[i] = f'{主} {三單(b)} {m.group(3)} {m.group(4)} {m.group(1).lower()} {m.group(2)}{m.group(8)}'
    多價 = len({m.group(1).lower() for t in 句們[:-1] for m in re.finditer('(?i)\\ban? ([a-z]+) costs \\$?\\d', t)}) >= 2
    for i, s in enumerate(句們[:-1]):
        m = re.match('^An? ([a-z]+) ([a-z]+) \\d', s)
        if not m or (多價 and m.group(2).lower() == 'costs'):
            continue
        名, 動 = (m.group(1), m.group(2).lower())
        現 = 動.endswith('s') and (動[:-1] in 動原 or 動[:-2] in 動原 or (動.endswith('ies') and 動[:-3] + 'y' in 動原))
        if 動 in 過.values() or (原形(動) and (not 現)):
            continue
        if not 現 and (not any((是每(w) for w in re.findall('[A-Za-z]+', s)))) and (not any((量綱(t.group(1))[0] in _時綱 for t in re.finditer('(?i)\\ban? ([a-z]+)\\b', s[m.end():])))):
            continue
        幹 = re.escape(名[:max(3, len(名) - 1)])
        if not any((量綱(x.group(1))[0] != '美元貨幣' for j, t in enumerate(句們) if j != i for x in re.finditer(f'(?i)\\b\\d[\\d,]* ({幹}[a-z]*)\\b', t))):
            continue
        句們[i] = 'Each ' + s[s.index(' ') + 1:]
    import 規則語言 as 規語
    代 = 規語.編譯('吸附·代·主格', 不分大小寫=True)
    率們 = [(i, re.match('^An? ([a-z]+) ([a-z]+?)(?:es|s) \\d', s)) for i, s in enumerate(句們[:-1])]
    率們 = [(i, m) for i, m in 率們 if m]
    if len(率們) == 1:
        i, m = 率們[0]
        名, 根 = (m.group(1), m.group(2))
        連 = '^(?:(?:Then|Later|After that|Next|Afterwards),? )?'
        他們 = [j for j in range(len(句們) - 1) if j != i]
        if 他們 and all((re.match(連 + '(' + 代 + ') ', 句們[j], re.I) for j in 他們)):
            for j in 他們:
                mj = re.match(連 + '(?P<p>' + 代 + ') (?P<v>' + re.escape(根) + '(?:e?s|e?d)?) \\d', 句們[j], re.I)
                if mj and mj['p'].lower() in ('he', 'she', 'it'):
                    句們[j] = 句們[j][:mj.start('p')] + ('The ' if mj.start('p') == 0 else 'the ') + 名 + 句們[j][mj.end('p'):]
    for 舊, 新 in zip(原們, 句們):
        if 舊 != 新:
            q = q.replace(舊, 新, 1)
    return q

def 裸數錢單位(q: str) -> str:
    import 規則語言 as 規語
    句們 = 題文正規.切句(q)
    if len(句們) < 2:
        return q
    動 = 規語.編譯('量·錢·持有動詞')
    交 = 規語.編譯('量·錢·目標交易動詞')
    收 = 規語.編譯('量·物·收集動詞')
    代 = 規語.編譯('吸附·代·主格', 不分大小寫=True)
    片 = 規語.編譯('時序·片段', 不分大小寫=True)
    裸 = re.compile(f'^([A-Z][a-z]+) (?:already )?(?:(?:has|have|had) (?:already )?)?{動} (\\d[\\d,]*(?:\\.\\d+)?)((?: so far| already)?(?: {片})?\\s*[.!])$')
    中 = [i for i, s in enumerate(句們[:-1]) if 裸.match(s)]
    if not 中:
        return q
    mq = re.search('(?i)\\bhow many ([a-z]+)', 句們[-1])
    if mq and 量綱(mq.group(1))[0] != '美元貨幣':
        return q

    def 主(i):
        m = re.match('^([A-Z][a-z]+)\\b', 句們[i])
        if not m:
            return None
        if not re.fullmatch(代, m.group(1), re.I):
            return m.group(1)
        for j in range(i - 1, -1, -1):
            mj = re.match('^([A-Z][a-z]+)\\b', 句們[j])
            if mj and (not re.fullmatch(代, mj.group(1), re.I)):
                return mj.group(1)
        return None

    def 錢量(s):
        return re.search('\\$\\d', s) or any((量綱(m.group(1))[0] == '美元貨幣' for m in re.finditer('\\d[\\d,]*(?:\\.\\d+)? ([a-z]+)', s)))
    改 = {}
    for i in 中:
        人 = 主(i)
        if not 人:
            continue
        他句 = [s for j, s in enumerate(句們[:-1]) if j != i and 主(j) == 人]
        if any((m.group(1) is None and 量綱(m.group(2))[0] != '美元貨幣' for s in 他句 for m in re.finditer(f'(?i)\\b{動} (\\$)?\\d[\\d,]*(?:\\.\\d+)? ([a-z]+)', s))) or any((量綱(m.group(1))[0] != '美元貨幣' for s in 他句 for m in re.finditer(f'(?i)\\b{收} (?:\\d[\\d,]*(?:\\.\\d+)? )?([a-z]+)', s))):
            continue
        證 = [s for s in 他句 if 錢量(s) and re.search(f'(?i)\\b{交}\\b', s)]
        if not 證:
            continue
        單們 = {'dollar'} if any(('$' in s for s in 證)) else set()
        for s in 證:
            for w in re.findall('[A-Za-z]+', s):
                g, u = 量綱(w)
                if g == '美元貨幣':
                    單們.add(u)
        if len(單們) == 1:
            改[i] = (next(iter(單們)), any((re.search('\\$\\d', s) for s in 證)))
    if not 改:
        return q
    for i, (單, 符) in 改.items():
        m = 裸.match(句們[i])
        數 = m.group(2)
        新數 = f'${數}' if 單 == 'dollar' and 符 else f"{數} {單}{('' if 數 == '1' else 's')}"
        句們[i] = 句們[i][:m.start(2)] + 新數 + 句們[i][m.end(2):]
    return ' '.join(句們)

def _全裝限制(q, 單位):
    from 概念 import 容量
    動詞 = set(容量.裝的動詞())
    字們 = re.findall('[a-z]+', q.lower())
    for i, 字 in enumerate(字們):
        if 字 not in 動詞 or i == 0 or 字們[i - 1] not in ('can', 'could'):
            continue
        受 = 字們[i + 1:]
        if not 受 or 受[0] != 'all':
            continue
        if 受[1:2] == ['of']:
            受 = 受[1:]
        if 受[1:2] in (['the'], ['these'], ['those']):
            受 = 受[1:]
        return len(受) == 2 and _綱同(受[-1], 單位)
    return False
