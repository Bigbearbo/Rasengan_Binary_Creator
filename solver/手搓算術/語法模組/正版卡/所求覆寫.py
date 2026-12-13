# -*- coding: utf-8 -*-
import sys, json, re, collections
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
G = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(G), str(G / '資訊句')]
import 解析 as J
from 分層 import 正版卡翻譯 as T, 拆所求 as S
卡夾 = G / '正版卡'
出檔 = 卡夾 / '所求覆寫_v1.jsonl'

def 保留(來):
    m = re.match('批次(\\d+)_', 來 or '')
    return bool(m) and (int(m.group(1)) == 2 or int(m.group(1)) >= 25)

def 正規尾(line):
    s = line.rstrip()
    s2 = re.sub('\\s*\\.?\\s*#?\\s*(常識|#\\d+)\\s*$', '', s)
    if s2 != s and (not re.search('[\\"」]\\s*$', s2)):
        return s2.rstrip('. ') + '. 出處（無）'
    return line

def 算式缺數(ls):

    def 數葉(z, 出):
        if isinstance(z, dict):
            for y in z.get('參數', []):
                數葉(y, 出)
        elif isinstance(z, list):
            for y in z:
                數葉(y, 出)
        elif isinstance(z, str) and re.fullmatch('\\$?-?\\d[\\d,]*(?:\\.\\d+)?%?|\\d+/\\d+', z.strip()):
            t = z.strip().lstrip('$-').replace(',', '')
            try:
                出.add(F(t[:-1]) / 100 if t.endswith('%') else F(t))
            except Exception:
                pass
    try:
        ps = J.parse(list(ls))
    except Exception:
        return set()
    問數, 事數 = (set(), set())
    for p in ps:
        數葉(p, 問數 if p.get('概念') == '問題' else 事數)
    return {v for v in 問數 - 事數 if v not in (1, 100)}

def 拆狀(卡):
    原 = [l for l in 卡 if not l.lstrip().startswith('參考算法(')]
    ls = T.翻([正規尾(l) for l in 原])
    缺 = 算式缺數(ls)
    _, _, 狀 = S.拆卡(ls)
    if 狀 == '拆好' and 缺:
        return ('拆不了', '缺數')
    return (狀, '讀不出單位' if 狀 == '拆不了' else '')
_時單位 = {'second': 'second', 'minute': 'minute', 'hour': 'hour', 'day': 'day', 'week': 'week', 'month': 'month', 'year': 'year'}
_長單位 = ('mile', 'foot', 'feet', 'inch', 'yard', 'meter', 'kilometer', 'centimeter', 'km', 'block')
_錢 = re.compile('\\$|\\bmoney\\b|\\bcost|\\bpay|\\bpaid\\b|\\bspen[dt]|\\bearn|\\bprice|\\bdollars?\\b|\\bprofit|\\bsav(e|ed|ing)\\b|\\bmake\\b|\\bmade\\b|\\bcharge|\\bowe|\\bbudget|\\ballocate|\\brevenue|\\bincome|\\bfee\\b|\\btip\\b|\\bworth\\b|\\bbill\\b', re.I)

def _單(w):
    w = w.lower().strip()
    return {'feet': 'foot', 'inches': 'inch', 'people': 'person', 'children': 'child', 'men': 'man', 'women': 'woman', 'teeth': 'tooth', 'mice': 'mouse', 'geese': 'goose'}.get(w, re.sub('(?<=[^s])s$', '', re.sub('ies$', 'y', re.sub('(ch|sh|x|ss)es?$', '\\1', w))))

def 事實字(卡):
    out = []
    for l in 卡:
        s = l.lstrip()
        if s.startswith(('ask(', '參考算法(')):
            continue
        m = re.match('(\\w[\\w ]*)\\(([^(),]*),\\s*([^(),]*)(?:,\\s*([^(),]*))?', s)
        if m:
            out.append((m.group(1).strip(), m.group(2).strip().lower(), m.group(3).strip().lower(), (m.group(4) or '').strip()))
    return out

def _配單位(詞, 單位們):
    w = _單(詞)
    同 = [u for u in 單位們 if _單(u.split()[-1]) == w]
    if len(set(同)) == 1:
        return 同[0]
    if len(set(同)) > 1:
        return None
    含 = [u for u in 單位們 if w in u.split()]
    if len(set(含)) == 1:
        return 含[0]
    return w

def 讀所求(句, 卡):
    q = re.sub('\\s+', ' ', 句 or '').strip()
    s = q.lower()
    if not q:
        return (None, '留：ask 沒有英文原句')
    s問 = s
    mm = list(re.finditer('\\b(how|what|which|calculate|find|determine|compute)\\b', s))
    if mm:
        s問 = s[mm[-1].start():]
    事 = 事實字(卡)
    單位們 = sorted({u for p, o, u, v in 事 if u not in ('-', '')})
    主人們 = sorted({o for p, o, u, v in 事 if o not in ('-', '')}, key=len, reverse=True)
    if re.search('\\bvalue of [a-z]\\b|\\bwhat is [a-z]\\b|\\bsolve\\b', s):
        return (None, '留：問的是代數未知數（value of X）')
    if re.search('\\b(what fraction|ratio of)\\b', s問):
        return (None, '留：問比值／分數，所求形狀不是一個量')
    if re.search('\\b(what time|which day|what day|which (?:one|of)|who\\b)', s問):
        return (None, '留：問時刻／哪一個，不是量')
    U = 依 = None
    if re.search('\\bpercent|\\bpercentage\\b|%', s問):
        U, 依 = ('percent', 'percent／percentage')
    elif re.search('\\bhow old\\b', s問):
        U, 依 = ('year', 'how old')
    elif (n := S.問名詞(q)) and n not in ('dollar', 'cent', 'buck', 'one', 'time'):
        U = _配單位(n, 單位們)
        依 = f'how many {n}'
        if U is None:
            return (None, f'留：how many {n} 對到卡上好幾個同中心詞的單位')
    elif (m := re.search('\\bhow much ([a-z]+)\\b', s問)) and m.group(1) not in ('money', 'more', 'less') and (_單(m.group(1)) in {_單(u.split()[-1]) for u in 單位們} | {w for u in 單位們 for w in u.split()}):
        U = _配單位(m.group(1), 單位們)
        依 = f'how much {m.group(1)}'
        if U is None:
            return (None, f'留：how much {m.group(1)} 對到卡上好幾個單位')
    elif (m := re.search('\\bhow many (seconds|minutes|hours|days|weeks|months|years)\\b', s問)):
        U, 依 = (_時單位[_單(m.group(1))], m.group(0))
    elif re.search('\\bhow long\\b|\\bhow much (?:longer|time)\\b|\\btotal time\\b|\\bamount of time\\b', s問):
        m = re.search('\\bin (seconds|minutes|hours|days|weeks|months|years)\\b', s)
        時們 = [u for u in 單位們 if u in _時單位] + [m.group(1).strip().lower() for l in 卡 for m in [re.match('\\s*rate\\([^(),]*,[^(),]*,[^(),]*,\\s*([^(),]*)\\)', l)] if m and m.group(1).strip().lower() in _時單位]
        if m:
            U = _時單位[_單(m.group(1))]
        elif len(set(時們)) == 1:
            U = 時們[0]
        elif re.search('\\bhow long\\b', s問) and (長 := [u for u in 單位們 if _單(u.split()[-1]) in _長單位]) and ('take' not in s問):
            U = 長[0] if len(set(長)) == 1 else None
        依 = 'how long／how much time'
        if U is None:
            return (None, '留：時長題，問句和卡都定不出時間單位')
    elif re.search('\\bhow (far|tall|high|wide|deep|long)\\b|\\bdistance\\b|\\bheight\\b', s問):
        m = re.search('\\bin (miles|feet|inches|yards|meters|kilometers|centimeters)\\b', s)
        長 = [u for u in 單位們 if _單(u.split()[-1]) in ('mile', 'foot', 'inch', 'yard', 'meter', 'kilometer', 'centimeter', 'km')]
        if m:
            U = _單(m.group(1))
        elif len(set(長)) == 1:
            U = 長[0]
        依 = 'how far／tall／distance'
        if U is None:
            return (None, '留：長度題，問句和卡都定不出長度單位')
    elif _錢.search(s問) or re.search('\\bhow much\\b.*\\b(in dollars|in cents)\\b', s):
        錢們 = [u for u in 單位們 if u in ('usd', 'dollar', 'cent')]
        if re.search('\\bin cents\\b', s):
            U = 'cent'
        elif 'dollar' in 錢們 and 'usd' not in 錢們:
            U = 'dollar'
        else:
            U = 'usd'
        依 = '錢字（cost／pay／spend／earn／save／make…）'
    elif (m := re.search('\\bhow much ([a-z]+)\\b', s問)) and m.group(1) not in ('more', 'less', 'does', 'do', 'did', 'is', 'are', 'was', 'were', 'will', 'would', 'can', 'could', 'has', 'have', 'had', 'should', 'longer', 'shorter', 'of'):
        U = _配單位(m.group(1), 單位們)
        依 = f'how much {m.group(1)}'
        if U is None:
            return (None, f'留：how much {m.group(1)} 對到卡上好幾個單位')
    else:
        return (None, '留：問句沒有量詞（how many／how much／how long／percent…）')
    通用 = {'usd', 'dollar', 'cent', 'percent', 'year', *_時單位.values(), 'mile', 'foot', 'inch', 'yard', 'meter', 'kilometer', 'centimeter'}
    if U not in 單位們 and U not in 通用:
        return (None, f'留：問句的量詞「{U}」對不到卡上的單位')
    from 分層 import 問句合計 as QS
    形 = set(QS.問句形狀(q))
    差 = bool(形 & {'差多', '差少', '缺'})
    合 = None if 差 else re.search('\\b(in total|total|altogether|all together|combined|together|in all|both|all of them|everyone)\\b', s問)
    主 = '-'
    if not 合 and (not 差):
        位 = []
        for o in 主人們:
            if o != U and o not in ('week', 'day', 'month', 'year', 'hour', 'minute', 'percent') and (mo := re.search(f'\\b{re.escape(o)}\\b', s問)):
                位.append((mo.start(), -len(o), o))
        if 位:
            主 = min(位)[2]
    T時 = None
    m = re.search('\\b(?:per|each|every|a|an|one) (second|minute|hour|day|week|month|year)\\b', s問) or re.search('\\b(hourly|daily|weekly|monthly|yearly|annually)\\b', s問)
    if m and U not in _時單位.values() and (U != 'percent') and (not 差):
        w = m.group(1)
        T時 = {'hourly': 'hour', 'daily': 'day', 'weekly': 'week', 'monthly': 'month', 'yearly': 'year', 'annually': 'year'}.get(w, w)
    pred = 'rate' if T時 else 'have'
    for p, o, u, v in 事:
        if p == pred and o == 主 and (u == U) and re.fullmatch('-?[\\d.,/]+%?', v or ''):
            主 = '所求'
            break
    新 = f"{pred}({主}, {U}, ?, {T時 or '-'})"
    return (新, 依 + ('；合計說法 → 主人不指定' if 合 else '') + (f'；每 {T時} → rate' if T時 else ''))

def 造(卡):
    問 = [(k, l) for k, l in enumerate(卡) if l.lstrip().startswith('ask(')]
    if not 問:
        return (None, None, '留：沒有 ask 行')
    k0, l0 = 問[-1]
    m = re.search('(\\"[^\\"]*\\")', l0)
    句 = m.group(1).strip('"') if m else ''
    號 = re.search('#\\s*\\d+\\s*$', l0)
    新, 依 = 讀所求(句, 卡)
    if not 新:
        return (None, None, 依)
    行 = f'ask({新}). ' + (m.group(1) if m else '') + (' ' + 號.group(0) if 號 else '')
    out = []
    for k, l in enumerate(卡):
        if l.lstrip().startswith('參考算法('):
            continue
        if l.lstrip().startswith('ask('):
            if k == k0:
                out.append(行.rstrip())
            continue
        out.append(l)
    return (out, 新, 依)

def 主():
    檔 = [卡夾 / '正版卡_共用.jsonl'] + sorted(卡夾.glob('批次*_寫手A.jsonl'))
    R = {}
    for f in 檔:
        for l in f.read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                R.setdefault(x['題號'], (x, f.stem))
    行們 = []
    c = collections.Counter()
    留因 = collections.Counter()
    for k, (x, 來) in R.items():
        if 保留(來):
            continue
        try:
            狀, 種 = 拆狀(list(x['卡']))
        except Exception:
            continue
        if 狀 != '拆不了':
            continue
        if 種 == '缺數':
            c['留'] += 1
            留因['留：卡少事實行（算式裡有事實行沒有的數）'] += 1
            行們.append({'題號': k, '來源': 來, '狀': '留', '因': '留：卡少事實行（算式裡有事實行沒有的數）'})
            continue
        新卡, 新, 依 = 造(list(x['卡']))
        if 新卡 is None:
            c['留'] += 1
            留因[依] += 1
            行們.append({'題號': k, '來源': 來, '狀': '留', '因': 依})
            continue
        c['覆寫'] += 1
        行們.append({'題號': k, '來源': 來, '狀': '覆寫', '新ask': 新, '依據': 依, '新卡': 新卡})
    出檔.write_text('\n'.join((json.dumps(r, ensure_ascii=False) for r in 行們)) + '\n', encoding='utf-8')
    print(dict(c))
    for a, n in 留因.most_common():
        print('  ', n, a)

def 載入():
    if not 出檔.exists():
        return {}
    out = {}
    for l in 出檔.read_text(encoding='utf-8').splitlines():
        if l.strip():
            r = json.loads(l)
            if r.get('狀') == '覆寫' and (not 保留(r.get('來源'))):
                out[r['題號']] = r['新卡']
    return out
if __name__ == '__main__':
    主()
