# -*- coding: utf-8 -*-
import re
import sys
import os
import collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import 卡行 as K
try:
    from 分層.正規句 import 數 as _正規句數
    數樣 = re.compile('^-?(?:' + _正規句數 + ')$')
except Exception:
    數樣 = re.compile('^-?(?:\\d+/\\d+|\\$?\\d[\\d,]*(?:\\.\\d+)?%?)$')
運算 = {'add': 'plus', 'sub': 'minus', 'mul': 'times', 'div': 'divided by'}
字運算 = {v: k for k, v in 運算.items()}
後綴 = {'have': ['at', 'for', 'with', 'in', 'on'], 'rate': ['per', 'at', 'for', 'with', 'in']}
預設後綴 = ['at', 'for', 'with', 'in', 'on', 'by']
保留 = ["'s", '’s', ' of ', ' is ', ' plus ', ' minus ', ' times ', ' divided by ', ' equals ', ',', '(', ')', '[', ']', '"', ' at ', ' per ', ' for ', ' with ', ' in ', ' on ', ' by ', ' holds for ']
保留字 = {'the', 'none', 'named', 'only', 'someone', 'unknown', 'nothing', 'of', 'is', 'at', 'per', 'for', 'with', 'in', 'on', 'by', 'plus', 'minus', 'times', 'equals', 'what', 'holds'}
名值模式 = False
已知概念 = set()

class 說不出(Exception):
    pass

class 讀不懂(Exception):
    pass

def _原子(a, 名位=True):
    s = a.strip()
    if s == '-':
        return 'someone'
    if s == '?':
        return 'unknown'
    lo = ' ' + s.lower() + ' '
    need = any((k in lo for k in 保留)) or s.lower() in 保留字 or s.lower().startswith(('the ', 'named ')) or (名位 and K.是值(s)) or (s == '') or s.startswith("'")
    if need:
        if '"' in s:
            raise 說不出(f'名字裡有雙引號：{s}')
        return f'"{s}"'
    return s

def _值位(參):
    for i, a in enumerate(參):
        if K.是值(a):
            return i
    return None

def _名(謂, 參, i):
    前, 後 = (參[:i], list(參[i + 1:]))
    n = 常見參數數.get(謂)
    短 = bool(n) and len(前) + 1 + len(後) < n and (謂 not in ('ask', 'equation', '參考算法')) and (謂 not in 運算)
    if n and len(前) + 1 + len(後) == n:
        while 後 and 後[-1] in ('-', ''):
            後.pop()
    if 謂 == 'have' and i == 2 and (not 後) and 前 and (前[0] == '名值') and isinstance(前[1], str) and ('·' in 前[1]):
        p, *rest = 前[1].split('·')
        if re.fullmatch('[^\\W\\d][\\w\\-]*', p):
            頭字 = 'named ' if p in 已知概念 else ''
            return f'{頭字}{p} of ' + ("'s ".join((_原子(a) for a in rest)) if rest else 'none')
    頭 = "'s ".join((_原子(a) if isinstance(a, str) else _參(a) for a in 前)) if 前 else 'none'
    s = 頭 if 謂 == 'have' and 前 else f'{謂} of {頭}'
    seps = 後綴.get(謂, 預設後綴)
    if len(後) > len(seps):
        raise 說不出(f'{謂} 值後面參數太多（{len(後)}）')
    for j, a in enumerate(後):
        s += f' {seps[j]} ' + (_原子(a) if isinstance(a, str) else _參(a))
    return s + (' only' if 短 else '')

def _是引用(t):
    if not isinstance(t, dict) or '謂' not in t or t['謂'] in 運算:
        return False
    i = _值位(t['參'])
    return i is not None and t['參'][i] == '?'

def _參(t):
    return '(' + 說值(t) + ')'

def 說值(t, 外=None):
    if isinstance(t, str):
        s = t.strip()
        if s == '?':
            return 'unknown'
        if 數樣.match(s) or K.數式.match(s):
            return s
        if s == '-':
            return 'someone'
        if '"' in s:
            raise 說不出(f'名字裡有雙引號：{s}')
        return f'"{s}"'
    if '列' in t:
        return '[' + ', '.join((說值(x) for x in t['列'])) + ']'
    f = t['謂']
    if f in 運算:
        if len(t['參']) < 2:
            raise 說不出(f"{f} 只有 {len(t['參'])} 個參數")
        parts = []
        for x in t['參']:
            s = 說值(x, f)
            if isinstance(x, dict) and x.get('謂') in 運算:
                s = f'({s})'
            parts.append(s)
        return f' {運算[f]} '.join(parts)
    if _是引用(t):
        return _名(f, t['參'], _值位(t['參']))
    return f'{f}(' + ', '.join((說值(x) for x in t['參'])) + ')'

def 說行(d):
    謂, 參 = (d['謂'], d['參'])
    if 謂 == 'ask':
        if len(參) != 1:
            raise 說不出('ask 參數不是一個')
        return f'What is {說值(參[0])}?'
    if 謂 == 'equation' and len(參) == 2:
        return f'{說值(參[0])} equals {說值(參[1])}.'
    if 謂 == '參考算法':
        return f'Reference is {說值(參[0])}.' if len(參) == 1 else (_ for _ in ()).throw(說不出('參考算法參數不是一個'))
    i = _值位(參)
    if i is None:
        if not 參:
            return f'{謂} holds.'
        return f'{謂} holds for ' + ', '.join((_原子(a) if isinstance(a, str) else _參(a) for a in 參)) + '.'
    return f'{_名(謂, 參, i)} is {說值(參[i])}.'

def _頂切(s, sep):
    out, d, q, i, last = ([], 0, False, 0, 0)
    L = len(sep)
    while i < len(s):
        ch = s[i]
        if ch == '"':
            q = not q
        elif not q and ch in '([':
            d += 1
        elif not q and ch in ')]':
            d -= 1
        if not q and d == 0 and s.startswith(sep, i):
            out.append(s[last:i])
            i += L
            last = i
            continue
        i += 1
    out.append(s[last:])
    return out

def _讀原子(s):
    s = s.strip()
    if s.startswith('"') and s.endswith('"') and (len(s) >= 2):
        return s[1:-1]
    if s == 'someone':
        return '-'
    if s == 'unknown':
        return '?'
    if s.startswith('(') and s.endswith(')') and _外層包(s):
        return 讀值(s[1:-1])
    return s

def _外層包(s):
    d, q = (0, False)
    for i, ch in enumerate(s):
        if ch == '"':
            q = not q
        elif not q and ch == '(':
            d += 1
        elif not q and ch == ')':
            d -= 1
            if d == 0 and i != len(s) - 1:
                return False
    return d == 0

def _讀名(s, 值):
    s = s.strip()
    m = re.match('^named ([^\\W\\d][\\w\\-]*) of (.*)$', s, re.S)
    if m:
        前 = [] if m.group(2).strip() == 'none' else [_讀原子(x) for x in _頂切(m.group(2), "'s ")]
        return ('have', ['名值', '·'.join([m.group(1)] + 前), 值, '-'])
    m = re.match('^([^\\W\\d][\\w\\- ]*?) of (.*)$', s, re.S)
    if m and (not s.startswith('"')):
        謂, rest = (m.group(1), m.group(2))
    else:
        謂, rest = ('have', s)
    if 名值模式 and 謂 != 'have' and (謂 not in 已知概念):
        前 = [] if rest.strip() == 'none' else [_讀原子(x) for x in _頂切(rest, "'s ")]
        if all((isinstance(x, str) for x in 前)):
            return ('have', ['名值', '·'.join([謂] + 前), 值, '-'])
    seps = 後綴.get(謂, 預設後綴)
    段 = rest
    尾們 = []
    for j in range(len(seps) - 1, -1, -1):
        parts = _頂切(段, f' {seps[j]} ')
        if len(parts) >= 2:
            尾們.insert(0, (j, parts[-1]))
            段 = f' {seps[j]} '.join(parts[:-1])
    if 尾們 and [j for j, _ in 尾們] != list(range(len(尾們))):
        raise 讀不懂(f'值後面的介系詞順序不對：{s}')
    後 = [_讀原子(x) for _, x in 尾們]
    前 = [] if 段.strip() == 'none' else [_讀原子(x) for x in _頂切(段, "'s ")]
    return (謂, 前 + [值] + 後)

def 讀值(s):
    s = s.strip()
    if not s:
        raise 讀不懂('空的值')
    if s.startswith('(') and s.endswith(')') and _外層包(s):
        inner = 讀值(s[1:-1])
        return inner
    for f, w in 運算.items():
        parts = _頂切(s, f' {w} ')
        if len(parts) >= 2:
            return {'謂': f, '參': [讀值(p) for p in parts]}
    if s.startswith('[') and s.endswith(']'):
        inner = s[1:-1].strip()
        return {'列': [讀值(x) for x in _頂切(inner, ', ')] if inner else []}
    if s == 'unknown':
        return '?'
    if s == 'someone':
        return '-'
    if 數樣.match(s) or K.數式.match(s):
        return s
    m = re.match('^([^\\W\\d][\\w\\-]*)\\((.*)\\)$', s, re.S)
    if m and _外層包('(' + m.group(2) + ')'):
        return {'謂': m.group(1), '參': [_讀參(x) for x in _頂切(m.group(2), ', ')] if m.group(2).strip() else []}
    if s.startswith('"') and s.endswith('"') and (s.count('"') == 2):
        return s[1:-1]
    s, 滿 = _拆only(s)
    謂, 參 = _讀名(s, '?')
    return {'謂': 謂, '參': 參, **({'滿': True} if 滿 else {})}

def _拆only(s):
    s = s.strip()
    return (s[:-5].rstrip(), True) if s.endswith(' only') else (s, False)

def _像名(x):
    x = x.strip()
    return not (x.startswith('(') or x.startswith('[') or 數樣.match(x) or K.數式.match(x) or (x in ('unknown',)))

def _讀參(x):
    return 讀值(x)

def 讀句(s):
    s = s.strip()
    m = re.match('^What is (.*)\\?$', s, re.S)
    if m:
        return {'謂': 'ask', '參': [讀值(m.group(1))]}
    if not s.endswith('.'):
        raise 讀不懂('句尾不是句號')
    body = s[:-1]
    m = re.match('^([^\\W\\d][\\w\\- ]*?) holds(?: for (.*))?$', body, re.S)
    if m and ' is ' not in body.split(' holds')[0]:
        args = [] if m.group(2) is None else [_讀原子(x) for x in _頂切(m.group(2), ', ')]
        return {'謂': m.group(1), '參': args, '滿': True}
    if body.startswith('Reference is '):
        return {'謂': '參考算法', '參': [讀值(body[len('Reference is '):])]}
    eq = _頂切(body, ' equals ')
    if len(eq) == 2:
        return {'謂': 'equation', '參': [讀值(eq[0]), 讀值(eq[1])]}
    parts = _頂切(body, ' is ')
    if len(parts) != 2:
        raise 讀不懂(f'找不到唯一的 is：{s}')
    值 = 讀值(parts[1])
    名, 滿 = _拆only(parts[0])
    謂, 參 = _讀名(名, 值)
    return {'謂': 謂, '參': 參, **({'滿': True} if 滿 else {})}

def _鍵(t):
    if not isinstance(t, dict) or '謂' not in t:
        return None
    i = _值位(t['參'])
    if i is None:
        return None
    n = K.正規({'謂': t['謂'], '參': [a for j, a in enumerate(t['參']) if j != i]})
    return repr(n)

def _引用們(t, out):
    if isinstance(t, dict):
        if '謂' in t and _是引用(t):
            out.append(_鍵(t))
        for x in t.get('參', []) + t.get('列', []):
            _引用們(x, out)

def _換(t, 表):
    if isinstance(t, dict):
        if '謂' in t and _是引用(t) and (_鍵(t) in 表):
            return 表[_鍵(t)]
        if '列' in t:
            return {'列': [_換(x, 表) for x in t['列']]}
        return {'謂': t['謂'], '參': [_換(x, 表) for x in t['參']]}
    return t

def 內聯(行們):
    數 = collections.Counter()
    問用 = set()
    for d in 行們:
        if d['謂'] in ('ask', '參考算法'):
            out = []
            for a in d['參']:
                _引用們(a, out)
            問用.update(out)
            continue
        out = []
        for a in d['參']:
            _引用們(a, out)
        for k in out:
            數[k] += 1
    表 = {}
    刪 = set()
    for idx, d in enumerate(行們):
        if d['謂'] in ('ask', 'equation', '參考算法'):
            continue
        i = _值位(d['參'])
        if i is None or not isinstance(d['參'][i], dict) or d['參'][i].get('謂') is None:
            continue
        if d.get('引') is not None:
            continue
        k = _鍵({'謂': d['謂'], '參': d['參']})
        if k in 問用:
            continue
        if 數.get(k) == 1 and sum((1 for e in 行們 if _鍵({'謂': e['謂'], '參': e['參']}) == k and e['謂'] not in ('ask',))) == 1:
            表[k] = d['參'][i]
            刪.add(idx)
    if not 表:
        return (行們, 0)
    新 = []
    for idx, d in enumerate(行們):
        if idx in 刪:
            continue
        新.append(dict(d, 參=[_換(a, 表) for a in d['參']]))
    for _ in range(5):
        新2 = [dict(d, 參=[_換(a, 表) for a in d['參']]) for d in 新]
        if 新2 == 新:
            break
        新 = 新2
    return (新, len(刪))
常見參數數 = {}

def 學參數數(所有行):
    c = collections.defaultdict(collections.Counter)
    for d in 所有行:
        c[d['謂']][len(d['參'])] += 1
    for p, cc in c.items():
        常見參數數[p] = cc.most_common(1)[0][0]

def _補(t, 頂=False):
    if isinstance(t, str):
        return t
    if '列' in t:
        return {'列': [_補(x) for x in t['列']]}
    參 = [_補(x) for x in t['參']]
    n = 常見參數數.get(t['謂'])
    if n and (not t.get('滿')) and (len(參) < n) and (t['謂'] not in ('ask', 'equation', '參考算法')) and (t['謂'] not in 運算) and (頂 or _是引用(t)):
        參 += ['-'] * (n - len(參))
    return {'謂': t['謂'], '參': 參}

def 補尾(d):
    out = dict(d, **_補({'謂': d['謂'], '參': d['參'], '滿': d.get('滿')}, 頂=True))
    out.pop('滿', None)
    return out

def 說卡(卡, 簡潔=True):
    行們 = []
    for i, l in enumerate(卡):
        d = K.剖(l)
        if d is None:
            raise 說不出(f'第 {i + 1} 行拆不了：{l[:60]}')
        d['_i'] = i
        行們.append(d)
    n = 0
    if 簡潔:
        行們, n = 內聯(行們)
    out = []
    for d in 行們:
        out.append((說行(d), d.get('引'), d.get('標'), d['_i']))
    return (out, n, 行們)

def 讀句們(句們):
    return [讀句(s) for s in 句們]
