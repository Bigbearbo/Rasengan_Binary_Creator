# -*- coding: utf-8 -*-
import json
import os
import 引擎請求開關 as _請求
import re
import sys
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
型檔 = HERE / '知識庫' / '歧義型.json'
卡檔 = HERE / '分層' / '變形卡' / '雙解一_族.jsonl'
_快 = {}

def 開(名=None):
    if _請求.取('雙解', '1') == '0':
        return False
    return 名 is None or os.environ.get(f'雙解_{名}', '1') != '0'

def 型們():
    if '型' not in _快:
        try:
            _快['型'] = {d['名']: d for d in json.load(open(型檔, encoding='utf-8'))['型']}
        except Exception:
            _快['型'] = {}
    return _快['型']

def _讀法(型, i):
    d = 型們().get(型)
    if not d or i >= len(d.get('讀法', [])):
        return (f"讀法{'AB'[i]}", f"讀法{'AB'[i]}")
    x = d['讀法'][i]
    return (x['鍵'], f"{x['鍵']}（{x['說明']}）")

def _數(v):
    if v is None or v == '拒':
        return None
    try:
        return Fraction(str(v))
    except Exception:
        return None

def _ER():
    if 'ER' not in _快:
        import 英文讀解 as ER
        _快['ER'] = ER
    return _快['ER']

def _重讀(q2):
    try:
        r = _ER().解(q2)
    except Exception:
        return None
    return _數(r.get('value')) if r.get('status') == 'ok' else None

def _句們(t):
    return [s for s in re.split('(?<=[.!?])\\s+', t.strip()) if s]

def _問(q):
    s = _句們(q)
    return s[-1] if s else ''

def _fmt(v):
    v = Fraction(v)
    if v.denominator == 1:
        return str(v.numerator)
    f = float(v)
    return f'{f:g}'

def _讀解雙解(q, r, 原):
    雙, 型 = ((原 or {}).get('雙解'), (原 or {}).get('雙解歧義'))
    if not 雙 or not 型 or len(雙) != 2:
        return None
    return (型, [_數(雙[0].get('答')), _數(雙[1].get('答'))], None)
_爭議因 = re.compile('【爭議】(.+?)：東西是給別人的，算在買的人帳上 → ([^；]+)；算給出去 → ([^（；]+)')

def _為他人(q, r, 原):
    for 因 in (str(r.get('拒因') or ''), str((原 or {}).get('拒因') or '')):
        m = _爭議因.search(因)
        if m:
            return ('為他人', [_數(m.group(2).strip()), _數(m.group(3).strip())], m.group(1))
    return None
_否 = re.compile("\\b(\\d+) ((?:[a-z\\-]+ ){0,3}?[a-z]+)\\b([^.?!]*?),? (?:though|but|although) (?:he|she|they|[A-Z][a-z]+) (?:sat out|skipped|failed|missed|did not (?:finish|play|attend|complete)|didn't (?:finish|play|attend|complete)) (\\d+)(?: of them)?", re.I)

def _否定子集(q, r, 原):
    m = _否.search(q)
    if not m:
        return None
    n, k = (int(m.group(1)), int(m.group(4)))
    if k >= n:
        return None
    a = q[:m.start()] + f'{n} {m.group(2)}{m.group(3)}' + q[m.end():]
    b = q[:m.start()] + f'{n - k} {m.group(2)}{m.group(3)}' + q[m.end():]
    return ('否定子集', [_重讀(a), _重讀(b)], m.group(0))
_單位 = '(pound|ounce|kilogram|gram|liter|litre|gallon|cup|inch|foot|mile|hour|minute|kg|lb|yard|meter|metre)'
_帶 = re.compile(f'\\b(\\d+) (1/2|1/3|2/3|1/4|3/4) {_單位}s? (?!of\\b|per\\b|each\\b|a\\b|an\\b|the\\b|and\\b)([a-z]+)\\b', re.I)

def _帶分數(q, r, 原):
    m = _帶.search(q)
    if not m:
        return None
    n, f, u, x = (int(m.group(1)), Fraction(m.group(2)), m.group(3), m.group(4))
    if n < 2:
        return None

    def 改(v):
        return q[:m.start()] + f'{_fmt(v)} {u}s of {x}' + q[m.end():]
    return ('帶分數', [_重讀(改(n * f)), _重讀(改(n + f))], m.group(0))
_群動 = {'ate': 'ate', 'eat': 'eats', 'have': 'has', 'had': 'had', 'bought': 'bought', 'buy': 'buys', 'sold': 'sold', 'sell': 'sells', 'picked': 'picked', 'pick': 'picks', 'collected': 'collected', 'collect': 'collects', 'found': 'found', 'find': 'finds', 'used': 'used', 'use': 'uses', 'spent': 'spent', 'spend': 'spends', 'took': 'took', 'take': 'takes', 'made': 'made', 'make': 'makes', 'caught': 'caught', 'catch': 'catches', 'drank': 'drank', 'drink': 'drinks', 'baked': 'baked', 'bake': 'bakes', 'lost': 'lost', 'lose': 'loses', 'gave': 'gave', 'give': 'gives', 'received': 'received', 'got': 'got', 'get': 'gets'}
_群主 = re.compile('\\b([A-Z][a-z]+) and ([A-Z][a-z]+) (' + '|'.join(_群動) + ') (\\d+)\\b')
_群受 = re.compile('\\b(gives|gave|give|sends|sent|send|hands|handed|hand|pays|paid|pay) ([A-Z][a-z]+) and ([A-Z][a-z]+) (\\$?\\d+)\\b')
_群排 = re.compile('\\b(?:each|every|together|in total|altogether|between them|both|combined|apiece|per|share|shared|split)\\b', re.I)

def _群體數量(q, r, 原):
    s們 = _句們(q)
    if len(s們) < 2:
        return None
    問 = s們[-1]
    for i, s in enumerate(s們[:-1]):
        m = _群主.search(s) or _群受.search(s)
        if not m or _群排.search(s):
            continue
        if m.re is _群主:
            x, y = (m.group(1), m.group(2))
            if x in ('Mr', 'Mrs', 'Ms', 'Dr') or y in ('Mr', 'Mrs', 'Ms', 'Dr'):
                continue
            v = _群動[m.group(3)]
            a句 = s[:m.start()] + f'{x} {v} {m.group(4)}' + s[m.end():]
            b句 = a句 + ' ' + s[:m.start()] + f'{y} {v} {m.group(4)}' + s[m.end():]
        else:
            x, y = (m.group(2), m.group(3))
            a句 = s[:m.start()] + f'{m.group(1)} {x} {m.group(4)}' + s[m.end():]
            b句 = a句 + ' ' + s[:m.start()] + f'{m.group(1)} {y} {m.group(4)}' + s[m.end():]
        if re.search(f'\\b(?:{x}|{y}|they|them|their|each)\\b', 問):
            return None
        前, 後 = (' '.join(s們[:i]), ' '.join(s們[i + 1:]))
        a = ' '.join((t for t in (前, a句, 後) if t))
        b = ' '.join((t for t in (前, b句, 後) if t))
        return ('群體數量', [_重讀(a), _重讀(b)], m.group(0))
    return None
_倒 = re.compile('\\b(pours|poured|pour|puts|put) (\\d[\\d,]*(?:\\.\\d+)?) ?(ml|mL|milliliters?|liters?|litres?|cups?|ounces?|gallons?|L)\\b((?: of [a-z]+)?(?: from (?:the|her|his|their) [a-z]+)?) into (?:her|his|their|each|every) ([a-z]+)', re.I)

def _倒進自己容器(q, r, 原):
    問 = _問(q)
    if not re.search('\\bhave\\b', 問, re.I) or re.search('\\b(?:in the|in his|in her|in their|in each)\\b', 問, re.I):
        return None
    s們 = _句們(q)
    for i, s in enumerate(s們[:-1]):
        m = _倒.search(s)
        if not m:
            continue
        a = ' '.join(s們[:i] + s們[i + 1:])
        b句 = s[:m.start()] + f"{('uses' if m.group(1).lower().endswith('s') else 'used')} {m.group(2)} {m.group(3)}{m.group(4)}" + s[m.end():]
        b = ' '.join(s們[:i] + [b句] + s們[i + 1:])
        return ('倒進自己容器', [_重讀(a), _重讀(b)], m.group(0))
    return None
_元額 = re.compile('\\$(\\d+(?:\\.\\d{1,2})?)(?!\\d)')
_分額 = re.compile('\\b(\\d+) cents?\\b', re.I)

def _錢單位改寫(q, r, 原):
    問 = _問(q)
    if not re.search('\\bhow much\\b', 問, re.I) or re.search('\\$|\\bdollars?\\b|\\bcents?\\b', 問, re.I):
        return None
    前 = q[:len(q) - len(問)]
    if not (_元額.search(前) and _分額.search(前)):
        return None
    a = _分額.sub(lambda m: f'${int(m.group(1)) / 100:.2f}', q)
    b = _元額.sub(lambda m: f'{_fmt(Fraction(m.group(1)) * 100)} cents', q)
    return ('錢單位', [_重讀(a), _重讀(b)], _分額.search(前).group(0))
偵測器 = [('讀解雙解', _讀解雙解), ('為他人', _為他人), ('否定子集', _否定子集), ('帶分數', _帶分數), ('群體數量', _群體數量), ('倒進自己容器', _倒進自己容器), ('錢單位', _錢單位改寫)]

def 觸發(q):
    try:
        import 英文讀解_雙解 as 雙
        if 雙._問(q)[0]:
            return True
    except Exception:
        pass
    return bool(_爭議因.search(q) or _否.search(q) or _帶.search(q) or _群主.search(q) or _群受.search(q) or _倒.search(q) or re.search('times more|cents?\\b|¢|penn(?:y|ies)|nickels?|dimes?|quarters?|cousin|for (?:his|her|their|my|a) |for [A-Z]', q))

def 偵測(q, r, 原=None):
    for 名, f in 偵測器:
        try:
            d = f(q, r, 原)
        except Exception:
            d = None
        if not d:
            continue
        型, 值, 觸 = d
        if not 開(型) or 型們().get(型, {}).get('出條件答案', True) is False:
            continue
        if any((v is None for v in 值)) or 值[0] == 值[1]:
            continue
        out = []
        for i, v in enumerate(值):
            鍵, 讀 = _讀法(型, i)
            out.append({'讀法': 讀, '鍵': 鍵, '答': _fmt(v)})
        _訂正選(q, 型, out)
        return {'型': 型, '條件答案': out, '觸發': 觸}
    return None

def _訂正選(q, 型, out):
    try:
        工具 = str(HERE / '工具')
        if 工具 not in sys.path:
            sys.path.append(工具)
        import 訂正吸收 as _訂
        選, d = _訂.選讀法(q, 型)
    except Exception:
        return
    for c in out:
        if 選 and c['鍵'] == 選:
            c['訂正選'] = True
            c['訂正'] = (d or {}).get('id')

def 掛(q, r, 原=None):
    if not 開() or r.get('欄') == '主':
        return r
    d = 偵測(q, r, 原)
    if d:
        r['條件答案'] = d['條件答案']
        r['條件歧義'] = d['型']
        if d.get('觸發'):
            r['條件觸發'] = d['觸發']
    return r

def 找題(號):
    try:
        for l in open(卡檔, encoding='utf-8'):
            if l.strip():
                d = json.loads(l)
                if d.get('題號') == 號:
                    return d['題']
    except OSError:
        pass
    for p in (HERE, HERE / '英文階梯', HERE / '分層'):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import 引擎
    for 集 in ('外池', '開發', '隨機開發'):
        for x in 引擎.題集(集):
            if x[0] == 號:
                return x[1]
    try:
        import 比率骨架_量 as 比
        for x in 比.尺二():
            if x[0] == 號:
                return x[1]
    except Exception:
        pass
    return None

def 自測():
    例 = [('Tom had 20 apples. He bought 5 more apples for his sister. How many apples does Tom have now?', {'欄': '拒', '拒因': '【爭議】bought 5 more apples for his sister：東西是給別人的，算在買的人帳上 → 25；算給出去 → 20（兩種讀法都合理，不硬選）'}, '為他人', ['25', '20']), ('Derek competed in 18 chess tournaments this spring, though he sat out 3. He entered 8 last autumn. How many chess tournaments did he compete in total?', {'欄': '拒'}, '否定子集', ['26', '23']), ('Mia has 2,000 mL of water in a jug. She pours 350 mL from the jug into her cup. How much water does Mia still have in total?', {'欄': '拒'}, '倒進自己容器', ['2000', '1650']), ('Kate gave the clerk $1.00. Her candy cost 54 cents. How much change should Kate get back?', {'欄': '拒'}, '錢單位', ['0.46', '46']), ('Mom made 32 cookies. Julie and Matt ate 9 cookies after dinner. How many cookies were left?', {'欄': '拒'}, '群體數量', ['23', '14']), ('Mom made 32 cookies. Julie and Matt each ate 9 cookies after dinner. How many cookies were left?', {'欄': '拒'}, None, None), ('Derek competed in 18 chess tournaments this spring. He entered 8 last autumn. How many in total?', {'欄': '主', '答': 26}, None, None)]
    壞 = 0
    for q, r, 型, 答 in 例:
        r2 = 掛(q, dict(r), None)
        got = (r2.get('條件歧義'), [c['答'] for c in r2.get('條件答案', [])] or None)
        if got != (型, 答):
            壞 += 1
            print('壞', q[:80], got, '期望', (型, 答))
    print(f'雙解 自測 {len(例) - 壞}/{len(例)}')
    return 壞

def 卡():
    for p in (HERE, HERE / '英文階梯', HERE / '分層'):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import 引擎
    總 = 壞 = 0
    for l in open(卡檔, encoding='utf-8'):
        if not l.strip():
            continue
        d = json.loads(l)
        總 += 1
        if d.get('層') == '模組':
            舊 = os.environ.get('比率表')
            os.environ['比率表'] = '0'
            try:
                原 = _ER().解(d['題'])
            finally:
                if 舊 is None:
                    os.environ.pop('比率表', None)
                else:
                    os.environ['比率表'] = 舊
            r = 掛(d['題'], {'欄': '拒', '答': None}, 原)
        else:
            r = 引擎.解(d['題'])
        得 = [c['答'] for c in r.get('條件答案', [])]
        期 = d['期望條件答案']
        ok = not 得 if 期 == '無' else r.get('條件歧義') == d.get('型') and [Fraction(x) for x in 得] == [Fraction(str(x)) for x in 期]
        if '期望主' in d:
            主 = '拒' if r['欄'] != '主' else str(r['答'])
            ok = ok and 主 == str(d['期望主'])
        if not ok:
            壞 += 1
            print('壞', d['題號'], d['題'][:90], '得', r['欄'], r['答'], r.get('條件歧義'), 得, '期望', 期)
        else:
            print('過', d['題號'], r.get('條件歧義') or '', 得 or '（無）')
    print(f'雙解一 卡 {總 - 壞}/{總}')
    return 壞
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for p in (HERE, HERE / '英文階梯', HERE / '分層'):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    cmd = sys.argv[1:2]
    if cmd == ['自測']:
        sys.exit(1 if 自測() else 0)
    elif cmd == ['卡']:
        sys.exit(1 if 卡() else 0)
    elif cmd == ['題'] and len(sys.argv) > 2:
        import 引擎
        r = 引擎.解(sys.argv[2])
        print(r['欄'], r['答'], r.get('條件歧義'), json.dumps(r.get('條件答案'), ensure_ascii=False))
    else:
        print(__doc__)
