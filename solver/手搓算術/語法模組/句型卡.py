# -*- coding: utf-8 -*-
import json
import os
import 引擎請求開關 as _請求
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
import 數詞 as _數詞表
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
卡檔 = HERE / '英文階梯' / '說法表_使用者卡.jsonl'
最多層 = 6
_中 = []
for _p in (HERE / '工具',):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
try:
    import 句型改寫 as _JX
except Exception:
    _JX = None
數字字 = {**_數詞表.冠, **_數詞表.一到(12)}
代名詞 = {'he', 'she', 'they', 'him', 'her', 'them', 'i', 'we', 'it'}
_人 = '(?:[A-Z][a-z]+(?: [A-Z][a-z]+)?|[Hh]e|[Ss]he|[Tt]hey|I|[Ww]e|(?:[Tt]he|[Hh]is|[Hh]er|[Tt]heir|[Aa]) [a-z]+(?: [a-z]+)?)'
_數 = '(?:\\d[\\d,]*(?:\\.\\d+)?|' + '|'.join(sorted(數字字, key=len, reverse=True)) + ')'
_名 = '[a-z]+(?: [a-z]+){0,2}?'
_時 = '(?:yesterday|today|tomorrow|tonight|this (?:morning|afternoon|evening|week|month|year)|last (?:night|week|month|year)|on [A-Z][a-z]+day)'

def 開():
    return _請求.取('句型卡', '1') != '0' and '--不要句型卡' not in sys.argv

def _槽型(名):
    名 = 名.split('|')[0].split('.')[-1]
    if 名.startswith('人'):
        return '人'
    if re.fullmatch('[NMK]\\d*', 名):
        return '數'
    if 名 == 'V':
        return '動'
    if 名 == '時間':
        return '時'
    if 名 == '句':
        return '句'
    return '名'

def _正(名):
    return re.sub('\\W', '_', f's_{名}'.encode('unicode_escape').decode('ascii'))

def 編句型(式):
    槽們, 已 = ([], set())

    def 段(s):
        out, i = ('', 0)
        while i < len(s):
            c = s[i]
            if c == '<':
                j = s.index('>', i)
                名 = s[i + 1:j]
                g = _正(名)
                if 名 in 已:
                    out += f'(?P={g})'
                else:
                    已.add(名)
                    槽們.append(名)
                    型 = _槽型(名)
                    out += f'(?P<{g}>' + {'人': _人, '數': _數, '名': _名, '動': '[a-z]+', '時': _時, '句': '.+?'}[型] + ')'
                i = j + 1
            elif c == '[':
                j, d = (i, 0)
                while True:
                    d += {'[': 1, ']': -1}.get(s[j], 0)
                    if d == 0:
                        break
                    j += 1
                out += '(?:\\s*' + 段(s[i + 1:j]) + ')?'
                i = j + 1
            elif c == '(' and re.match("\\(([a-z' ]+\\|)+[a-z' ]+\\)", s[i:]):
                j = s.index(')', i)
                out += '(?:' + '|'.join((re.escape(x) for x in s[i + 1:j].split('|'))) + ')'
                i = j + 1
            elif c == ' ':
                out += '\\s+'
                while i + 1 < len(s) and s[i + 1] == ' ':
                    i += 1
                i += 1
            else:
                out += f'[{c.lower()}{c.upper()}]' if c.isalpha() and c.isascii() else re.escape(c)
                i += 1
        return out
    body = 段(式.strip().rstrip('.?!').strip())
    body = body.replace('\\s+(?:\\s*', '(?:\\s+')
    return (re.compile("(?<![\\w'])" + body + "(?![\\w'])"), 槽們)

def _原(w):
    w = (w or '').lower().strip()
    w = re.sub('^(?:the|a|an|his|her|their|my|our|its) ', '', w)
    return re.sub('(?:es|s)$', '', w) if len(w) > 3 else w

def _數值(s):
    s = (s or '').lower().replace(',', '')
    return Fraction(數字字[s]) if s in 數字字 else Fraction(s)

def _同(名, a, b):
    型 = _槽型(名)
    if 型 == '人':
        if a.lower() in 代名詞 or b.lower() in 代名詞:
            return True
        return a.lower() == b.lower()
    if 型 == '數':
        try:
            return _數值(a) == _數值(b)
        except (ValueError, ZeroDivisionError):
            return False
    if 型 == '名':
        return _原(a) == _原(b)
    return a.lower() == b.lower()

def _槽合格(名, v):
    if _槽型(名) == '名' and _JX is not None and (not _JX.是名詞片語(v)):
        return False
    return True

def 切句(q):
    return [s.strip() for s in re.findall('[^.?!]+[.?!]?', q) if s.strip()]

def _詞法(s):
    return re.findall('∈|\\{|\\}|\\(|\\)|,|且|或|非|在|之前|不同段|同句|有|問句|第\\s*-?\\d+\\s*句|[A-Za-z_][\\w]*', s)

class _析:

    def __init__(self, s):
        self.t, self.i = (_詞法(s), 0)

    def 看(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def 吃(self, x=None):
        v = self.看()
        if x is not None and v != x:
            raise ValueError(f'條件式要 {x}，看到 {v}')
        self.i += 1
        return v

    def 或式(self):
        n = self.且式()
        while self.看() == '或':
            self.吃()
            n = ('或', n, self.且式())
        return n

    def 且式(self):
        n = self.元()
        while self.看() == '且':
            self.吃()
            n = ('且', n, self.元())
        return n

    def _集(self):
        self.吃('{')
        們 = [self.吃()]
        while self.看() == ',':
            self.吃()
            們.append(self.吃())
        self.吃('}')
        return 們

    def 元(self):
        v = self.看()
        if v == '非':
            self.吃()
            return ('非', self.元())
        if v == '(':
            self.吃()
            n = self.或式()
            self.吃(')')
            return n
        if v == '有':
            self.吃()
            self.吃('(')
            x = self.吃()
            self.吃(')')
            return ('有', x, None)
        if v == '問句' or (v and v.startswith('第')):
            self.吃()
            位 = '問' if v == '問句' else int(re.search('-?\\d+', v).group())
            self.吃('∈')
            們 = self._集()
            n = ('有', 們[0], 位)
            for x in 們[1:]:
                n = ('或', n, ('有', x, 位))
            return n
        if v in ('同句', '不同段'):
            self.吃()
            self.吃('(')
            a = self.吃()
            self.吃(',')
            b = self.吃()
            self.吃(')')
            return (v, a, b)
        if v and re.fullmatch('[A-Za-z_]\\w*', v):
            a = self.吃()
            self.吃('在')
            b = self.吃()
            self.吃('之前')
            return ('前', a, b)
        raise ValueError(f'條件式看不懂：{v}')

def 析條件(s):
    p = _析(s)
    n = p.或式()
    if p.看() is not None:
        raise ValueError(f'條件式多出：{p.看()}')
    return n

def _配們(式re, 槽們, 句們, 位=None):
    out = []
    for k, s in enumerate(句們):
        if 位 == '問' and (not (k == len(句們) - 1 and s.endswith('?'))):
            continue
        if isinstance(位, int) and k != (位 - 1 if 位 > 0 else len(句們) + 位):
            continue
        for m in 式re.finditer(s):
            綁 = {名: m.group(_正(名)) for 名 in 槽們 if m.group(_正(名)) is not None}
            if all((_槽合格(n, v) for n, v in 綁.items())):
                out.append((k, m.start(), m.end(), m.group(0), 綁))
    return out

def _合(env, 綁):
    新 = dict(env)
    for k, v in 綁.items():
        if k in 新:
            if not _同(k, 新[k], v):
                return None
            if 新[k].lower() in 代名詞 and v.lower() not in 代名詞:
                新[k] = v
        else:
            新[k] = v
    return 新

def _求(n, 卡, 句們, 狀):
    env, 證 = 狀
    op = n[0]
    if op == '有':
        x, 位 = (n[1], n[2])
        re_, 槽們 = 卡['編'][x]
        out = []
        for 配 in _配們(re_, 槽們, 句們, 位):
            e2 = _合(env, 配[4])
            if e2 is not None:
                out.append((e2, {**證, x: 配}))
        return out[:200]
    if op == '且':
        out = []
        for s in _求(n[1], 卡, 句們, 狀):
            out += _求(n[2], 卡, 句們, s)
            if len(out) >= 200:
                break
        return out[:200]
    if op == '或':
        return (_求(n[1], 卡, 句們, 狀) + _求(n[2], 卡, 句們, 狀))[:200]
    if op == '非':
        return [狀] if not _求(n[1], 卡, 句們, 狀) else []
    if op in ('同句', '前', '不同段'):
        a, b = (n[1], n[2])
        out = []
        for s in _求(('且', ('有', a, None), ('有', b, None)), 卡, 句們, 狀):
            pa, pb = (s[1][a], s[1][b])
            if op == '同句' and pa[0] == pb[0] or (op == '不同段' and pa[0] != pb[0]) or (op == '前' and (pa[0], pa[1]) < (pb[0], pb[1])):
                out.append(s)
        return out
    raise ValueError(op)

def _述詞們(n):
    if n[0] in ('且', '或'):
        return _述詞們(n[1]) + _述詞們(n[2])
    if n[0] == '非':
        return [('非',) + n[1:2] + n[1][1:]] if n[1][0] == '有' else _述詞們(n[1])
    return [n]

def 述詞回報(卡, 句們):
    行 = []
    for n in _述詞們(卡['當樹']):
        if n[0] == '非':
            r = _求(('有', n[2], None), 卡, 句們, ({}, {}))
            行.append(f"非 有({n[2]})：{('成立（沒有配到）' if not r else '不成立（配到第' + str(r[0][1][n[2]][0] + 1) + '句「' + r[0][1][n[2]][3] + '」）')}")
            continue
        r = _求(n, 卡, 句們, ({}, {}))
        名 = {'有': lambda: f'有({n[1]})' + ('' if n[2] is None else f"＠{('問句' if n[2] == '問' else '第' + str(n[2]) + '句')}"), '同句': lambda: f'同句({n[1]},{n[2]})', '不同段': lambda: f'不同段({n[1]},{n[2]})', '前': lambda: f'{n[1]} 在 {n[2]} 之前'}[n[0]]()
        if r:
            ks = [k for k in r[0][1]]
            行.append(f'{名}：成立（' + '；'.join((f'{k}＝第{r[0][1][k][0] + 1}句「{r[0][1][k][3]}」' for k in ks)) + '）')
        else:
            行.append(f'{名}：不成立')
    return 行

def _前文(句們, k, 種):
    前 = ' '.join(句們[:k])
    if 種 == '物':
        m = re.findall('\\b\\d[\\d,]*\\s+([a-z]+)', 前)
        return m[-1] if m else None
    m = re.findall('\\bin (?:his|her|their|the|a|an|my|our) ([a-z]+)', 前)
    return m[-1] if m else None

def _算(式, env):
    s = 式
    for 名 in sorted(env, key=len, reverse=True):
        if _槽型(名) == '數':
            s = s.replace(f'<{名}>', f"Fraction('{_數值(env[名])}')")
    s = s.replace('×', '*').replace('÷', '/').replace('−', '-')
    if re.search("[^\\d\\s()+\\-*/.Fraction']", s.replace('Fraction', '')):
        return None
    try:
        v = eval(s, {'__builtins__': {}}, {'Fraction': Fraction})
    except Exception:
        return None
    return v
_主詞re = re.compile('^\\s*(' + _人 + ')\\b')

def _取(n, env, 句們, k):
    for 選 in n.split('|'):
        if 選 == '前文物':
            v = _前文(句們, k, '物')
        elif 選 == '前文容器':
            v = _前文(句們, k, '容器')
        else:
            v = env.get(選)
        if v is not None:
            return v
    return None

def _段參照(樣板, env, 句們):
    out = {}
    段們 = [x for x in re.split('(?<=[.?!])\\s+', 樣板.strip()) if x.strip()]
    for i, 段 in enumerate(段們, 1):
        for n in re.findall('<([^>]+)>', 段):
            if n.startswith('S') and re.match('S\\d+\\.', n):
                continue
            v = _取(n, env, 句們, 0)
            if v is None:
                continue
            型 = {'人': '人', '名': '物', '數': 'N'}.get(_槽型(n))
            if 型:
                out.setdefault(f'S{i}.{型}', v)
    for i, 句 in enumerate(句們, 1):
        if f'S{i}.人' not in out:
            m = _主詞re.match(句)
            if m:
                out[f'S{i}.人'] = m.group(1)
    return out

def 填(樣板, env, 句們, k, 證):
    用, 算出 = ([], [])
    if 樣板.strip() in ('∅', '刪'):
        return ('', 用, 算出)
    env = {**env, **{a: b for a, b in _段參照(樣板, env, 句們).items() if a not in env}}
    out = 樣板

    def 換算(m):
        v = _算(m.group(0), env)
        if v is None or v.denominator != 1 or v < 0:
            raise ValueError('算式不是非負整數')
        用.extend((_數值(env[n]) for n in re.findall('<([^>]+)>', m.group(0))))
        算出.append(v)
        return str(v.numerator)
    try:
        out = re.sub('[(<][^ ]*?[×÷+−][^ ]*[>)]', 換算, out)
    except (ValueError, KeyError):
        return None

    def 可省(m):
        inner = m.group(1)
        need = re.findall('<([^>]+)>', inner)
        return inner if all((_取(n, env, 句們, k) is not None for n in need)) else ''
    out = re.sub('\\[([^\\]]*)\\]', 可省, out)
    for n in re.findall('<([^>]+)>', out):
        v = _取(n, env, 句們, k)
        if v is None:
            return None
        out = out.replace(f'<{n}>', v, 1)
    out = re.sub('\\s+', ' ', out).strip()
    return (out, 用, 算出)

def _數們(s):
    return [_數值(x) for x in re.findall('(?<![\\w.])(?:\\d[\\d,]*(?:\\.\\d+)?)(?![\\w])', s)] + [Fraction(數字字[w.lower()]) for w in re.findall('\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\\b', s, re.I)]

def _守恆(舊, 新, 用, 算出, 容常數=()):
    import 改寫守恆
    return 改寫守恆.檢查(舊, 新, 用, 算出, 容常數=容常數)

def _百分常數(卡, 用到的則):
    有百分 = any((re.search('<([^>]+)>\\s*%', v) and any((_槽型(n) == '數' for n in re.findall('<([^>]+)>\\s*%', v))) for v in (卡.get('定義') or {}).values()))
    換百 = any((re.search('[÷/]\\s*100(?!\\d)|(?<![\\d.])100\\s*[−-]\\s*<', 右) for 右 in 用到的則))
    return (100,) if 有百分 and 換百 else ()

def _首大寫(s):
    return re.sub('(^|[.?!]\\s+)([a-z])', lambda m: m.group(1) + m.group(2).upper(), s)

def 命中(證):
    return [{'句型': x, '句': k + 1, '起': s0, '訖': e0, '段': 段字, '槽': dict(綁)} for x, (k, s0, e0, 段字, 綁) in sorted(證.items(), key=lambda t: (t[1][0], t[1][1]))]

def _套一解(q, 卡, 句們, env, 證):
    新句們 = list(句們)
    局0 = dict(env)
    for x, 配 in 證.items():
        for 槽, v in 配[4].items():
            局0[f'{x}.{槽}'] = v
    用總, 算總, 改, 簽 = ([], [], [], [])
    for 左, 右 in 卡['則']:
        if 左 not in 證:
            return (None, f'則 的 {左} 沒有配到', None)
        k, s0, e0, 段字, 綁 = 證[左]
        r = 填(右, {**局0, **綁}, 句們, k, 證)
        if r is None:
            return (None, f'則 {左} 填不出（缺槽位或算式不是整數）', None)
        文, 用, 算出 = r
        句 = 新句們[k]
        i = 句.find(段字)
        if i < 0:
            return (None, '則 的原句已被前一行改掉', None)
        新句們[k] = 句[:i] + 文 + 句[i + len(段字):]
        改.append(f'第{k + 1}句「{段字}」⇒「{文}」')
        簽.append((k, s0, e0))
        用總 += 用
        算總 += 算出
    新句們 = [s for s in 新句們 if re.sub('[\\s.?!,]', '', s)]
    新 = _首大寫(' '.join((s if re.search('[.?!]$', s) else s + '.' for s in 新句們)))
    新 = re.sub('\\.\\s*\\.', '.', 新)
    ok, 因 = _守恆(q, 新, 用總, 算總, _百分常數(卡, [右 for 左, 右 in 卡['則'] if 左 in 證]))
    if not ok:
        return (None, f'改寫不守恆：{因}', None)
    return (新, 改, tuple(簽))

def 套卡(q, 卡):
    句們 = 切句(q)
    解們 = _求(卡['當樹'], 卡, 句們, ({}, {}))
    if not 解們:
        return (None, {'卡': 卡['名'], '成立': False})
    各目標, 首錯 = ({}, None)
    for env, 證 in 解們[:40]:
        新, 改, 簽 = _套一解(q, 卡, 句們, env, 證)
        if 新 is None:
            首錯 = 首錯 or 改
            continue
        各目標.setdefault(簽, {}).setdefault(新, (改, 證))
    if not 各目標:
        return (None, {'卡': 卡['名'], '成立': True, '錯': 首錯 or '填不出', '命中': 命中(解們[0][1])})
    暫留 = []
    for 簽, 候 in 各目標.items():
        if len(候) == 1:
            新, (改, 證) = next(iter(候.items()))
            return (新, {'卡': 卡['名'], '成立': True, '改': 改, '命中': 命中(證)})
        暫留.append(' ／ '.join((x[0][0] for x in list(候.values())[:2])))
    return (None, {'卡': 卡['名'], '成立': True, '錯': '暫留：同一位置兩種讀法改法不同（' + 暫留[0] + '）', '命中': 命中(解們[0][1])})

def 拆解鏈(q, 卡們=None):
    卡們 = 上線卡們() if 卡們 is None else 卡們
    鏈, 見 = ([], {q})
    cur = q
    for _ in range(最多層):
        變 = False
        for 卡 in 卡們:
            新, 記 = 套卡(cur, 卡)
            if 新 and 新 != cur:
                if 新 in 見:
                    鏈.append({**記, '題': 新, '停': '繞回'})
                    return (cur, 鏈)
                見.add(新)
                鏈.append({**記, '題': 新})
                cur, 變 = (新, True)
        if not 變:
            break
    return (cur, 鏈)
卡鍵 = ('名', '當', '則', '例', '反例', '拆', '句型', '意思', '除外')
_鍵re = re.compile('^(名|當|則|例|反例|拆|句型|意思|除外)\\s*[:：]\\s*(.*)$')
_定義re = re.compile('^([A-Z][A-Za-z0-9_]*)\\s*=\\s*(.+)$')

def 是卡行(l):
    return bool(_鍵re.match(l.strip()))

def 解析卡們(行們):
    卡們, cur = ([], None)

    def 新():
        return {'名': '', '當': '', '定義': {}, '則': [], '例': [], '反例': [], '除外': []}
    for l in 行們:
        l = l.strip()
        m = _鍵re.match(l)
        if m:
            k, v = m.groups()
            if k in ('名', '拆', '句型') and cur is not None and (cur['當'] or cur['則']) and (k != '名' or cur['名']):
                卡們.append(cur)
                cur = None
            if cur is None:
                cur = 新()
            if k == '名':
                cur['名'] = v
            elif k == '當':
                cur['當'] = v
            elif k == '則':
                cur['則'].append(v)
            elif k in ('例', '反例'):
                cur[k].append(v)
            elif k == '除外':
                cur['除外'].append(v)
            elif k == '拆':
                左, _, 右 = re.split('\\s*(⇒|=>)\\s*', v, maxsplit=1)
                cur['定義']['L'] = 左
                cur['當'] = '有(L)'
                cur['則'].append(f'L ⇒ {右}')
                cur['名'] = cur['名'] or f'拆：{左[:40]}'
            elif k == '句型':
                cur['定義']['L'] = v
                cur['當'] = '有(L)'
                cur['名'] = cur['名'] or f'句型：{v[:40]}'
            elif k == '意思':
                cur['則'].append(f'L ⇒ {v}')
            continue
        m = _定義re.match(l)
        if m and cur is not None:
            cur['定義'][m.group(1)] = m.group(2).split('←')[0].strip()
    if cur is not None:
        卡們.append(cur)
    return 卡們

def 編譯(卡):
    錯 = []
    c = dict(卡)
    c['編'] = {}
    for k, v in 卡.get('定義', {}).items():
        try:
            c['編'][k] = 編句型(v)
        except Exception as ex:
            錯.append(f'{k} 句型編不出：{ex}')
    當 = 卡.get('當') or ''
    for 除 in 卡.get('除外') or []:
        n = f"除{len(c['編'])}"
        try:
            c['編'][n] = 編句型(除)
            當 = f'({當}) 且 非 有({n})'
        except Exception as ex:
            錯.append(f'除外 編不出：{ex}')
    try:
        c['當樹'] = 析條件(當)
    except Exception as ex:
        錯.append(f'當 看不懂：{ex}')
    則 = []
    for l in 卡.get('則') or []:
        p = re.split('\\s*(?:⇒|=>)\\s*', l, maxsplit=1)
        if len(p) != 2 or p[0] not in c['編']:
            錯.append(f'則 要寫成「X ⇒ 樣板」且 X 是定義過的句型：{l}')
            continue
        則.append((p[0], p[1]))
    c['則'] = 則
    if not 則:
        錯.append('沒有 則')
    for n in _名們(c.get('當樹')):
        if n not in c['編']:
            錯.append(f'當 用到沒定義的 {n}')
    return (c, 錯)

def _名們(n):
    if not n:
        return []
    if n[0] == '有':
        return [n[1]]
    if n[0] == '非':
        return _名們(n[1])
    if n[0] in ('同句', '前', '不同段'):
        return [n[1], n[2]]
    return _名們(n[1]) + _名們(n[2])

def 編譯說明(c):
    行 = [f"卡「{c['名']}」編成：條件樹 {c.get('當樹')}"]
    for k, (re_, 槽們) in c['編'].items():
        行.append(f"  {k}＝槽位 {', '.join(槽們) or '（無）'}")
    for 左, 右 in c['則']:
        行.append(f'  則：{左} 配到的那段 ⇒ {右}')
    return 行

def _期(s):
    p = re.split('\\s*=>\\s*|\\s*⇒\\s*', s, maxsplit=1)
    return (p[0].strip(), p[1].strip()) if len(p) == 2 else (s.strip(), None)

def 解改寫(q2, 解=None):
    if 解 is None:
        import 引擎
        解 = 引擎.解
    _中.append(1)
    try:
        return 解(q2)
    finally:
        _中.pop()

def 驗例(c, 解=None):
    out = []
    for 種 in ('例', '反例'):
        for s in c.get(種) or []:
            題, 期 = _期(s)
            新, _鏈 = 拆解鏈(題, [c])
            r = 解改寫(新, 解) if 新 != 題 else 解改寫(題, 解)
            答 = r.get('答') if r.get('欄') == '主' else None
            if 期 is None:
                過 = None
            elif 期 in ('拒', '拒答'):
                過 = 答 is None or 新 == 題
            else:
                try:
                    過 = 答 is not None and Fraction(str(答)) == Fraction(期.replace(',', ''))
                except (ValueError, ZeroDivisionError):
                    過 = str(答) == 期
            out.append((種, 題, 期, 答, 過))
    return out
連線檔 = Path('__internal__/連線.json')
門尺 = ('隨機開發', '尺二', '開發', '外池', '變形卡')
只總數尺 = ('驗收半', '隨機驗收')

def _關卡解(q, 解=None):
    if 解 is None and os.environ.get('引擎服務連線檔') != '0' and 連線檔.exists():
        try:
            import 引擎服務
            r = 引擎服務.呼叫(str(連線檔), '/solve', {'question': q, 'options': {'句型卡': False}})['result']
            _關卡解.來源 = '服務'
            return r
        except Exception:
            pass
    if os.environ.get('卡禁本機') == '1':
        _關卡解.來源 = '服務不可用'
        return {'答': None, '欄': '拒', '拒因': '服務不可用（卡禁本機）'}
    _關卡解.來源 = '本機'
    with _請求.用({'句型卡': '0'}):
        try:
            return 解改寫(q, 解)
        except Exception as ex:
            return {'答': None, '欄': '拒', '拒因': f'例外 {type(ex).__name__}'}
_關卡解.來源 = '?'

def _主答(r):
    return r.get('答') if r.get('欄') == '主' and r.get('答') is not None else None

def _等(a, g):
    try:
        return a is not None and Fraction(str(a)) == Fraction(str(g).replace(',', ''))
    except (ValueError, ZeroDivisionError):
        return str(a) == str(g)

def _帶卡解(q, c, 解=None):
    基 = _關卡解(q, 解)
    新, 鏈 = 拆解鏈(q, [c])
    if 新 == q or _主答(基) is not None:
        return (基, 基, 新, 鏈)
    r2 = _關卡解(新, 解)
    return (基, r2 if _主答(r2) is not None else 基, 新, 鏈)

def _實例(式, env):
    預 = {'人': 'Kim', '數': '3', '名': 'box', '動': 'has', '時': 'today', '句': 'it rains'}

    def 可省(m):
        return m.group(1) if all((n in env for n in re.findall('<([^>]+)>', m.group(1)))) else ''
    s = re.sub('\\[([^\\]]*)\\]', 可省, 式)
    s = re.sub("\\(([a-z' ]+)(?:\\|[a-z' ]+)+\\)", '\\1', s)
    s = re.sub('<([^>]+)>', lambda m: env.get(m.group(1)) or 預[_槽型(m.group(1))], s)
    s = re.sub('\\s+', ' ', s).strip().rstrip('.?!')
    return s[:1].upper() + s[1:] + '.'

def _非們(n, 反=False):
    if n[0] == '非':
        return _非們(n[1], not 反)
    if n[0] in ('且', '或'):
        return _非們(n[1], 反) + _非們(n[2], 反)
    return [n[1]] if n[0] == '有' and 反 else []

def _必有們(n):
    if n[0] == '且':
        return _必有們(n[1]) + _必有們(n[2])
    return [n[1]] if n[0] == '有' else []

def _插句(q, 句):
    句們 = 切句(q)
    k = len(句們) - 1 if 句們 and 句們[-1].endswith('?') else len(句們)
    return ' '.join(句們[:k] + [句] + 句們[k:])
_數位re = re.compile('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?(?![\\w])|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\\b', re.I)

def _數位(s):
    return [(m.start(), m.end(), _數值(m.group(0))) for m in _數位re.finditer(s)]

def _例式們(c, 例們):
    import 訂正吸收 as 訂
    集們 = []
    for 題, 答 in 例們:
        try:
            新0, _ = 拆解鏈(題, [c])
            if 新0 == 題:
                continue
            值0 = [v for _, _, v in _數位(新0)]
            if not 值0 or len(值0) > 6:
                continue
            集們.append((len(值0), {s for _f, s in 訂._算式們(值0, Fraction(str(答).replace(',', '')))}))
        except (ValueError, ZeroDivisionError, TypeError):
            continue
    if len(集們) < 2:
        return set()
    n = 集們[0][0]
    同 = [s for k, s in 集們 if k == n]
    return set.intersection(*同) if len(同) >= 2 else set()

def 換數字變形(c, 題, 答, 次=3, 種=0, 式限=None):
    import random
    import 訂正吸收 as 訂
    新0, _ = 拆解鏈(題, [c])
    if 新0 == 題:
        return ([], '原例卡沒套上')
    值0 = [v for _, _, v in _數位(新0)]
    if not 值0 or len(值0) > 6:
        return ([], '改寫後數字太多或沒有')
    式 = 訂._算式們(值0, Fraction(str(答).replace(',', '')))
    if not 式:
        return ([], '改寫後反推不出算式')
    if 式限:
        式 = [x for x in 式 if x[1] in 式限] or 式
    位 = [(s, e, v) for s, e, v in _數位(題) if v.denominator == 1 and v > 2 and 題[s].isdigit()]
    if not 位:
        return ([], '原題沒有可換的數字')
    rnd = random.Random(種 or len(題) * 7919 + sum(map(ord, 題)))
    out = []
    for _ in range(400):
        新值 = [Fraction(rnd.randint(max(3, int(v * 0.6)), max(4, int(v * 1.5)))) for _, _, v in 位]
        if 新值 == [v for _, _, v in 位]:
            continue
        t = 題
        for (s, e, _), v in sorted(zip(位, 新值), key=lambda x: -x[0][0]):
            t = t[:s] + str(v) + t[e:]
        if t in (x[0] for x in out):
            continue
        新t, _ = 拆解鏈(t, [c])
        if 新t == t:
            continue
        值t = [v for _, _, v in _數位(新t)]
        if len(值t) != len(值0):
            continue
        答們 = set()
        for f, _s in 式:
            try:
                答們.add(f(值t))
            except (TypeError, ZeroDivisionError):
                答們.add(None)
        if len(答們) != 1:
            continue
        a = 答們.pop()
        if a is None or a <= 0 or a.denominator != 1:
            continue
        out.append((t, str(a)))
        if len(out) >= 次:
            break
    return (out, '' if len(out) >= 次 else f'只做出 {len(out)} 題（候選算式 {len(式)} 種，換了數字答案分歧或卡套不上）')

def 門一(c, 解=None):
    import 訂正吸收 as 訂
    明, 過 = ([], True)
    例們 = [(t, g) for t, g in (_期(s) for s in c.get('例') or []) if g not in (None, '拒', '拒答')]
    if not 例們:
        return (False, ['沒有帶答案的 例，做不出變形'])
    try:
        式限 = _例式們(c, 例們)
    except Exception:
        式限 = set()
    for 題, 答 in 例們:
        try:
            變, 因 = 換數字變形(c, 題, 答, 次=3, 式限=式限)
        except (ValueError, ZeroDivisionError, TypeError) as e:
            過 = False
            明.append(f'❌ 例的答案不是數字（{答!s:.30}；{e!s:.40}）｜{題[:60]}')
            continue
        人, 人因 = 訂.換人物(題)
        項 = [('換數字', t, a) for t, a in 變[:2]] + ([(人因, 人, 答)] if 人 else []) + [('換數字', t, a) for t, a in 變[2:3]]
        項 = 項[:3]
        if len(項) < 3:
            過 = False
            明.append(f'❌ 只做出 {len(項)} 個變形（{因 or 人因}）｜{題[:60]}')
        for 名, t, a in 項:
            新, _鏈 = 拆解鏈(t, [c])
            r = _關卡解(新, 解) if 新 != t else None
            答2 = _主答(r) if r else None
            ok = 新 != t and _等(答2, a)
            過 = 過 and ok
            明.append(f"{('✅' if ok else '❌')} {名}：{('卡沒套上' if 新 == t else f'應 {a}／實 {(答2 if 答2 is not None else 拒因(r))}')}｜{t[:90]}")
    return (過, 明)

def 拒因(r):
    return '拒（' + str((r or {}).get('拒因') or '')[:30] + '）'

def 門二(c, 解=None):
    項 = [('自帶反例', _期(s)[0]) for s in c.get('反例') or []]
    例們 = [_期(s)[0] for s in c.get('例') or []]
    for 題 in 例們[:1]:
        句們 = 切句(題)
        解們 = _求(c['當樹'], c, 句們, ({}, {}))
        env = 解們[0][0] if 解們 else {}
        for x in dict.fromkeys(_非們(c['當樹'])):
            項.append((f'插入 {x}', _插句(題, _實例(c['定義'][x], env))))
        if 解們:
            for x in dict.fromkeys(_必有們(c['當樹'])):
                配 = 解們[0][1].get(x)
                if 配 and (not 句們[配[0]].endswith('?')):
                    項.append((f'拿掉 {x}', ' '.join((s for i, s in enumerate(句們) if i != 配[0]))))
    明, 過 = ([], True)
    for 名, t in 項:
        新, 鏈 = 拆解鏈(t, [c])
        if 新 == t:
            ok, 說 = (True, '卡沒觸發')
        else:
            答2 = _主答(_關卡解(新, 解))
            ok, 說 = (答2 is None, '觸發但重讀拒答' if 答2 is None else f'觸發且答出 {答2}（應不觸發）')
        過 = 過 and ok
        明.append(f"{('✅' if ok else '❌')} {名}：{說}｜{t[:90]}")
    if not 項:
        明.append('（沒有反例可跑）')
    return (過, 明)

def _尺題(名):
    if 名 in ('尺二', '變形卡'):
        sys.path.insert(0, str(HERE / '分層'))
        sys.path.insert(0, str(HERE / '英文階梯'))
        import 比率骨架_量 as 比
        return 比.題們(名)
    import 引擎
    見 = set()
    return [x for x in 引擎.題集(名) if not (x[0] in 見 or 見.add(x[0]))]

def _判尺(名, 答, g):
    if 名 == '變形卡':
        import 卡兩臂
        return 卡兩臂._判(g, {'value': 答})
    import 引擎
    return 引擎.判(答, g) if 答 is not None else '拒'

def _哪步(q, 鏈, g, 名, 解=None):
    for i, s in enumerate(鏈, 1):
        a = _主答(_關卡解(s['題'], 解))
        if a is not None and _判尺(名, a, g) != '對':
            return f"第{i}步（{'；'.join(s.get('改') or [])[:80]}）後讀成 {a}"
    return '最後重讀錯'

def 門三(c, 解=None, 抽=20, 秒上限=600):
    import random
    t0 = time.time()
    明, 救題, 害題, 總 = ([], [], [], {'救': 0, '害': 0, '觸發': 0})
    for 名 in 門尺 + 只總數尺:
        try:
            題們 = _尺題(名)
        except BaseException as ex:
            明.append(f'{名}：讀不到（{type(ex).__name__}）')
            continue
        觸, 未 = ([], [])
        for x in 題們:
            (觸 if 拆解鏈(x[1], [c])[0] != x[1] else 未).append(x)
        抽們 = random.Random(len(題們)).sample(未, min(抽, len(未)))
        碰 = sum((1 for x in 抽們 if 拆解鏈(x[1], [c])[0] != x[1]))
        救 = 害 = 0
        for 號, q, g, _子 in 觸:
            if time.time() - t0 > 秒上限:
                明.append(f'{名}：超過 {秒上限} 秒，停在 {救 + 害} 題')
                break
            基, 帶, 新, 鏈 = _帶卡解(q, c, 解)
            j0, j1 = (_判尺(名, _主答(基), g), _判尺(名, _主答(帶), g))
            if j0 != '對' and j1 == '對':
                救 += 1
                if 名 not in 只總數尺:
                    救題.append(f'{名}/{號}')
            elif j0 != '錯' and j1 == '錯':
                害 += 1
                if 名 not in 只總數尺:
                    害題.append(f"{名}/{號}：{_哪步(q, 鏈, g, 名, 解)}｜卡「{c['名']}」")
        總['救'] += 救
        總['害'] += 害
        總['觸發'] += len(觸)
        明.append(f'{名}：{len(題們)} 題、觸發 {len(觸)}、救 {救}、害 {害}' + ('' if 名 in 只總數尺 else f'；抽 {len(抽們)} 題未觸發，卡碰到 {碰}'))
    過 = 總['害'] * 10 <= 總['救'] or 總['害'] == 0
    明.append(f"合計：觸發 {總['觸發']}、救 {總['救']}、害 {總['害']} → {('淨正（害≤救/10）' if 過 else '不過（害 > 救/10）')}")
    return (過, 明, 救題, 害題)

def 三道門(c, 解=None, 門三秒上限=600):
    g1, m1 = 門一(c, 解)
    g2, m2 = 門二(c, 解)
    g3, m3, 救題, 害題 = 門三(c, 解, 秒上限=門三秒上限)
    狀態 = '上線' if g1 and g2 and g3 else '待審'
    救 = int(re.search('救 (\\d+)', m3[-1]).group(1))
    害 = int(re.search('害 (\\d+)', m3[-1]).group(1))
    回條 = [f"三道門（解題走{_關卡解.來源}）：門一 {('過' if g1 else '不過')}｜門二 {('過' if g2 else '不過')}｜門三 {('過' if g3 else '不過')} → {狀態}"]
    回條 += ['  門一 換說法換數字：' + x for x in m1]
    回條 += ['  門二 反例：' + x for x in m2]
    回條 += ['  門三 舊尺不退：' + x for x in m3]
    回條 += ['  救的題：' + ('、'.join(救題[:20]) or '（無）')]
    回條 += ['  害的題（規則／拆解鏈哪一步錯）：' + x for x in 害題[:20]] or ['  害的題：（無）']
    if 狀態 == '待審':
        回條.append('  沒過的例子：' + ' ｜ '.join([x for x in m1 + m2 if x.startswith('❌')][:5] + 害題[:3]))
    return {'狀態': 狀態, '救': 救, '害': 害, '救題': 救題, '害題': 害題, '回條': 回條, '門': {'一': g1, '二': g2, '三': g3}}

def 讀卡們():
    import 引擎規則資料 as 版
    if 版.現用() is not None:
        return list(版.逐列(版.句型))
    out = []
    try:
        for l in open(卡檔, encoding='utf-8'):
            if l.strip():
                out.append(json.loads(l))
    except OSError:
        pass
    return out

def _編上線(各卡, *, 嚴格=False):
    上線 = []
    for card in 各卡:
        if card.get('狀態') != '上線':
            continue
        compiled, errors = 編譯(card)
        if errors and 嚴格:
            raise ValueError(f"生效句型卡「{card.get('名', '')}」：{'；'.join(errors)}")
        if not errors:
            上線.append(compiled)
    return 上線

def 上線卡們():
    import 引擎規則資料 as 版
    if 版.現用() is not None:
        return 版.快取('使用者句型卡', lambda: _編上線(讀卡們(), 嚴格=True))
    if not hasattr(上線卡們, '快') or 上線卡們.快[0] != _指紋():
        上線卡們.快 = (_指紋(), _編上線(讀卡們()))
    return 上線卡們.快[1]

def _指紋():
    try:
        st = os.stat(卡檔)
        return (st.st_mtime_ns, st.st_size)
    except OSError:
        return None

def 存卡(卡, 狀態, 驗):
    import 引擎規則資料 as 版
    if 版.現用() is not None:
        raise RuntimeError('規則版本內不得直接寫檔，請另發新版')
    d = {k: 卡.get(k) for k in ('名', '當', '定義', '例', '反例', '除外')}
    d['則'] = [f'{l} ⇒ {r}' for l, r in 卡['則']] if 卡.get('則') and isinstance(卡['則'][0], tuple) else 卡.get('則')
    d.update({'族': f"使用者卡·{卡.get('名')}", '類': '卡', '出處': '使用者（解題入口）', '狀態': 狀態, '時間': time.strftime('%Y-%m-%d %H:%M'), '驗': [[a, b[:80], c, None if d_ is None else str(d_), e] for a, b, c, d_, e in 驗]})
    舊 = [x for x in 讀卡們() if x.get('名') != d['名']]
    with open(卡檔, 'w', encoding='utf-8') as f:
        for x in 舊 + [d]:
            f.write(json.dumps(x, ensure_ascii=False) + '\n')

def 掛(q, r, 解):
    if r.get('欄') != '拒' or _中 or (not 開()):
        return r
    try:
        卡們 = 上線卡們()
        if not 卡們:
            return r
        新, 鏈 = 拆解鏈(q, 卡們)
        if not 鏈 or 新 == q:
            return r
        r2 = 解改寫(新, 解)
        if r2.get('欄') == '主' and r2.get('答') is not None:
            return dict(r2, 步驟=list(r2.get('步驟') or []) + ['（句型卡：' + ' → '.join((x['卡'] for x in 鏈)) + f'｜{新[:160]}）'], 標記=list(r2.get('標記') or []) + ['【句型卡】'])
    except Exception:
        return r
    return r
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '列':
        for d in 讀卡們():
            print(d.get('狀態'), d.get('名'))
    elif len(a) >= 3 and a[0] == '試':
        卡們 = 解析卡們(open(a[1], encoding='utf-8').read().splitlines())
        for k in 卡們:
            c, 錯 = 編譯(k)
            print('\n'.join(編譯說明(c)) if not 錯 else 錯)
            if not 錯:
                print('\n'.join(述詞回報(c, 切句(a[2]))))
                print(套卡(a[2], c))
    else:
        print(__doc__)
