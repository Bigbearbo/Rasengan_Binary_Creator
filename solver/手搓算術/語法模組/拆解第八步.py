# -*- coding: utf-8 -*-
import json
import os
import re
import sys
from fractions import Fraction
from 拆解共用 import _HERE, 開, _八快
from fractions import Fraction as _F
_八人外 = {'The', 'A', 'An', 'If', 'When', 'After', 'Before', 'Then', 'Each', 'Every', 'She', 'He', 'They', 'It', 'Her', 'His', 'Their', 'There', 'How', 'What', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December', 'I', 'We', 'You', 'Mr', 'Mrs', 'Ms', 'Dr', 'In', 'On', 'At', 'For', 'Of', 'But', 'So', 'And', 'Or', 'All', 'Both', 'Some', 'Now'}

def _八介面():
    if '介面' not in _八快:
        import importlib.util as u
        s = u.spec_from_file_location('介面_拆解八', str(_HERE / '介面' / '介面.py'))
        m = u.module_from_spec(s)
        s.loader.exec_module(m)
        _八快['介面'] = m
    return _八快['介面']

def 槽(字):
    k = 字.lower()
    鍵 = '槽:' + k
    if 鍵 not in _八快:
        v = None
        try:
            卡 = _八介面().叫('詞.字卡', k, 誰='拆解層', 記帳=False).get('值')
            v = ((卡 or {}).get('概念') or {}).get('鬆讀槽')
            if v and v.get('限詞形') and (k not in v['限詞形']):
                v = None
        except Exception:
            v = None
        _八快[鍵] = v
    return _八快[鍵]

def _八比(s):
    m = re.search('(?<![\\d.])(\\d+(?:\\.\\d+)?)(?:\\s*:\\s*|\\s+to\\s+)(\\d+(?:\\.\\d+)?)(?:(?:\\s*:\\s*|\\s+to\\s+)(\\d+(?:\\.\\d+)?))?(?!\\d|\\.\\d)', s)
    if not m:
        return (None, None)
    return ([_F(x) for x in m.groups() if x], m)

def _八別句比(w, 名, 本句):
    全 = getattr(w, '十三全文', '') or ''
    中 = []
    for 句 in _句成.切句(全.strip()) if 全 else []:
        s = 句.strip()
        if s.rstrip('.?') == 本句.strip().rstrip('.?') or s.endswith('?'):
            continue
        if not any(((槽(x) or {}).get('方式') == '比例' for x in re.findall('[A-Za-z]+', s))):
            continue
        誰 = re.findall("\\b([A-Z][a-z]+)(?:'s|’s)", s)
        比, _ = _八比(s)
        if not 比 or len(誰) != len(比) or sorted(誰) != sorted(名):
            continue
        中.append(([比[誰.index(p)] for p in 名], s))
    return 中[0] if len(中) == 1 else None

def 已用句(w, t):
    已 = getattr(w, '_鬆讀已用', None)
    if 已 and t.strip().rstrip('.').strip().lower() in 已:
        w.寫(f'短句：（拆解第 8 步）這句已在分配句用過：{t.strip()}')
        return True
    return False

def 八_分配(w, t):
    E = __import__('英文讀解')
    s = t.strip().rstrip('.!')
    if s.endswith('?'):
        return False
    詞 = list(re.finditer("[A-Za-z]+(?:'s|’s)?", s))
    動 = [(m, (槽(m.group(0)) or {}).get('動作')) for m in 詞]
    動 = [(m, a) for m, a in 動 if a in ('分配', '給')]
    if len({a for _, a in 動}) != 1 or len({m.group(0).lower() for m, _ in 動}) != 1:
        return False
    mv, 作 = 動[0]
    ms = re.match('(?:(?:Then|Later|Finally|Next|After that|Now),? )?(?P<s>[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey)\\b', s[:mv.start()].strip())
    if not ms or ms.group('s') in _八人外 - {'She', 'He', 'They'}:
        return False
    後 = s[mv.end():]
    名 = [x for x in re.findall("\\b([A-Z][a-z]+)\\b(?!'s|’s)", 後) if x not in _八人外 and x != ms.group('s')]
    if len(名) < 2 or len(set(名)) != len(名):
        return False
    方 = {(槽(m.group(0)) or {}).get('方式') for m in 詞} - {None}
    if len(方) > 1:
        return False
    本句無方 = not 方
    方 = 方.pop() if 方 else '比例'
    比, mm, 用句 = (None, None, None)
    if 方 == '等分':
        比 = [_F(1)] * len(名)
    else:
        比, mm = _八比(後) if not 本句無方 else (None, None)
        if 比 is None:
            r = _八別句比(w, 名, s)
            if not r:
                return False
            比, 用句 = r
        if len(比) != len(名) or any((x <= 0 for x in 比)):
            return False
    B = E._帳(w)
    try:
        主 = E._主(w, ms.group('s'))
    except E.拒:
        if ms.group('s').lower() not in ('he', 'she', 'they'):
            return False
        候主 = sorted({kk[0] for kk in B.帳 if not str(kk[0]).startswith('@') and kk not in B.毒} - {p.lower() for p in 名})
        if len(候主) != 1:
            return False
        主 = 候主[0]
        w.寫(f"短句：（拆解第 8 步）{ms.group('s')} ＝ 帳上唯一有量、又不是受者的人 {主}")
    去比 = 後[:mm.start()] + 後[mm.end():] if mm else 後
    數 = list(re.finditer('(?<![\\w.])(\\$)?(\\d+(?:\\.\\d+)?)(?: ([a-z]+))?', 去比))
    if len(數) > 1:
        return False
    if 數:
        d = 數[0]
        物 = 'dollar' if d.group(1) else E._物(d.group(3)) if d.group(3) else None
        if not 物 or 物 in ('to',):
            return False
        量 = E._字(w, d.group(2))
    else:
        指 = [(m, 槽(m.group(0)) or {}) for m in 詞 if m.start() > mv.start()]
        指 = [(m, g) for m, g in 指 if g.get('槽') == '受詞']
        錢 = [g for _, g in 指 if g.get('指代') == '錢']
        剩 = [m for m, g in 指 if g.get('指代') == '剩餘']
        主帳 = [kk for kk in B.帳 if kk[0] == 主 and kk not in B.毒]
        if 錢:
            候 = [kk for kk in 主帳 if kk[1] == 錢[0].get('單位', 'dollar')]
        elif 剩:
            m後 = re.match('\\s+(?:of (?:the |her |his |their )?)?([a-z]+)', s[剩[0].end():])
            x = E._物(m後.group(1)) if m後 and m後.group(1) not in ('between', 'among', 'to', 'equally', 'evenly', 'with', 'in') else None
            候 = [kk for kk in 主帳 if x and (kk[1] == x or E._頭(kk[1]) == E._頭(x))] if x else 主帳
        elif re.search('\\b(?:it|them)\\b', 後[:30]):
            候 = [kk for kk in 主帳 if kk[1] == B.末物] if B.末主 == 主 else []
        elif (m定 := re.match('\\s+(?:all )?(?:of )?(?:the|her|his|their) ([a-z]+)\\b', 後)):
            x = E._物(m定.group(1))
            候 = [kk for kk in 主帳 if kk[1] == x or E._頭(kk[1]) == E._頭(x)]
        else:
            return False
        指說 = re.sub('\\s+(?:between|among|equally|evenly)\\b.*$', '', 後).strip()[:40] or '受詞'
        if len(候) != 1:
            網候(w, f'分配受詞「{指說}」→ {主} 的哪本帳', [f'{k[0]}.{k[1]}' for k in 候], None, '沒有候選' if not 候 else f'{len(候)} 本帳都接得上，別句沒排除')
            return False
        網候(w, f'分配受詞「{指說}」→ {主} 的哪本帳', [f'{候[0][0]}.{候[0][1]}'], f'{候[0][0]}.{候[0][1]}（現量）', '唯一同主同物的帳')
        物 = 候[0][1]
        量 = B.帳[候[0]]
    份 = [E.乘(量, r / sum(比)) for r in 比]
    合 = {}
    for x in 份:
        合 = E.加(合, x)
    if 合 != 量:
        return False
    if 用句:
        w._鬆讀已用 = getattr(w, '_鬆讀已用', set()) | {用句.rstrip('.').strip().lower()}
    w.寫(f'短句：（拆解第 8 步·分配）動作={mv.group(0)}｜給方={主}｜受者=' + '、'.join(名) + f'（{len(名)} 份）｜受詞={E._顯式(量, w)} {物}' + f"｜方式={('等分' if 方 == '等分' else '比例 ' + ':'.join((str(x) for x in 比)))}" + (f'（比例取自：{用句}）' if 用句 else ''))
    for p, x in zip(名, 份):
        E._事件(w, 主, 物, 'give', x, '-', E._主(w, p, 排除=主))
    return True

def 積木表():
    p = _HERE / '介面' / '組塊表.json'
    k = os.path.getmtime(p)
    if _八快.get('表k') != k:
        _八快['表'] = json.load(open(p, encoding='utf-8'))
        _八快['表k'] = k
    return _八快['表']

def 切積木(s):
    T = 積木表()
    s = s.strip().rstrip('.?!')
    out = []
    i = 0
    描述 = sorted(((p, k) for k, ps in T['描述詞'].items() for p in ps), key=lambda x: -len(x[0]))
    停 = set(T['虛詞']) | {'in', 'at', 'on', 'for', 'from', 'each', 'now', 'left', 'more', 'less'}
    while i < len(s):
        r = s[i:]
        if r[0] in ' ,':
            i += 1
            continue
        m = re.match("([A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+)\\b(?!'s)", r)
        if m and (not any((x in _八人外 for x in re.findall('[A-Z][a-z]+', m.group(1))))):
            名 = re.findall('[A-Z][a-z]+', m.group(1))
            if len(set(名)) == len(名):
                out.append(('人物集合', [x.lower() for x in 名]))
                i += m.end()
                continue
        m = re.match("([A-Z][a-z]+)(?:'s|’s) ([a-z]+)\\b", r)
        if m and m.group(1) not in _八人外:
            out.append(('所有格量', (m.group(1).lower(), T['錢名'].get(m.group(2), m.group(2)))))
            i += m.end()
            continue
        m = re.match('(\\d+(?:\\.\\d+)?)\\s*(?:to|:)\\s*(\\d+(?:\\.\\d+)?)\\b', r)
        if m:
            out.append(('比', (_F(m.group(1)), _F(m.group(2)))))
            i += m.end()
            continue
        m = re.match('\\$(\\d+(?:\\.\\d+)?)\\b|(\\d+(?:\\.\\d+)?)(?: ([a-z]+))?(?: ([a-z]+))?\\b', r)
        if m and (m.group(1) or m.group(2)):
            if m.group(1):
                out.append(('數量', (m.group(1), 'dollar')))
                i += m.end()
                continue
            字們 = [x for x in (m.group(3), m.group(4)) if x]
            用 = []
            for x in 字們:
                if x in 停:
                    break
                用.append(x)
            物 = ' '.join(用)
            if 物 and 用[-1] in T['錢名']:
                物 = T['錢名'][用[-1]]
            out.append(('數量', (m.group(2), 物)))
            i += len(m.group(2)) + sum((len(x) + 1 for x in 用))
            continue
        hit = next(((p, k) for p, k in 描述 if r.lower().startswith(p) and (len(r) == len(p) or not r[len(p)].isalpha())), None)
        if hit:
            out.append(('描述', hit[1]))
            i += len(hit[0])
            continue
        m = re.match('[A-Za-z]+', r)
        if not m:
            i += 1
            continue
        w = m.group(0)
        i += m.end()
        wl = w.lower()
        if re.fullmatch('[A-Z][a-z]+', w) and w not in _八人外:
            out.append(('人物', wl))
        elif wl in T['擁有']:
            out.append(('擁有', wl))
        elif wl in T['差詞']:
            out.append(('差詞', wl))
        elif wl in T['虛詞']:
            continue
        elif (槽(wl) or {}).get('方式') == '比例':
            out.append(('比例詞', wl))
        else:
            out.append(('字', wl))
    return out

def 積木類序(塊):
    return [c if c != '描述' else f'描述:{v}' for c, v in 塊]

def _八變名(e):
    if isinstance(e, dict) and len(e) == 1:
        (v, c), = e.items()
        if v != 1 and c == 1:
            return v
    return None

def _八積(w, 數字串, 乘數式):
    E = __import__('英文讀解')
    x = _八變名(乘數式)
    n = _八變名(E._字(w, 數字串))
    if x is None or n is None:
        return None
    y = w.新('s')
    w.積 = getattr(w, '積', []) + [(y, n, x)]
    return E.變(y)

def _八比式(w, 左式, 右式, p串, q串):
    E = __import__('英文讀解')
    k = E.變(w.新('s'))
    a, b = (_八積(w, p串, k), _八積(w, q串, k))
    if a is None or b is None:
        return False
    w.eqs.append(E.加(左式, a, -1))
    w.eqs.append(E.加(右式, b, -1))
    w._網邊 = getattr(w, '_網邊', []) + [(len(w.eqs) - 2, f'左 ＝ {p串}·k'), (len(w.eqs) - 1, f'右 ＝ {q串}·k')]
    return True

def 八_積木陳述(w, t):
    E = __import__('英文讀解')
    if not E.開('組塊'):
        return False
    塊 = 切積木(t)
    序 = 積木類序(塊)
    B = E._帳(w)
    if 序 == ['人物集合', '擁有', '數量', '描述:總共']:
        名, (n, 物) = (塊[0][1], 塊[2][1])
        if not 物:
            return False
        物 = E._物(物) if 物 != 'dollar' else 物
        if any((k[0] in 名 and k[1] == 物 for k in B.帳)):
            return False
        合 = {}
        for p in 名:
            合 = E.加(合, B.帳[E._找帳(w, p, 物)])
        w.eqs.append(E.加(合, E._字(w, n), -1))
        w.群['they'] = list(名)
        網候(w, 'they／both → 群組', ['+'.join(名)], '+'.join(名), '拆分：群組＝成員相加')
        w.寫(f"短句：（拆解第 8 步·積木）〔人物集合 {'、'.join(名)}〕〔擁有〕〔數量 {n} {物}〕〔描述:總共〕→ 成員帳合計 ＝ {n}")
        return True
    if 序 == ['比例詞', '所有格量', '所有格量', '比']:
        (a, xa), (b, xb), (p, q) = (塊[1][1], 塊[2][1], 塊[3][1])
        if xa != xb or a == b or p <= 0 or (q <= 0) or ((a, xa) not in B.帳) or ((b, xb) not in B.帳):
            return False
        mr = re.search('(\\d+(?:\\.\\d+)?)\\s*(?:to|:)\\s*(\\d+(?:\\.\\d+)?)', t)
        if not mr or not _八比式(w, B.初[a, xa], B.初[b, xb], mr.group(1), mr.group(2)):
            return False
        w.寫(f'短句：（拆解第 8 步·積木）〔比例詞〕〔所有格量 {a} 的 {xa}〕〔所有格量 {b} 的 {xb}〕〔比 {p}:{q}〕→ {q}×{a} ＝ {p}×{b}（起點）')
        return True
    return False

def 積木問(w, q):
    E = __import__('英文讀解')
    if not hasattr(w, '帳'):
        return None
    r吐 = 樣板吐式問(w, q)
    if r吐 is not None:
        return r吐
    if not E.開('組塊'):
        return None
    塊 = 切積木(q)
    序 = 積木類序(塊)
    if 序[:3] != ['差詞', '所有格量', '所有格量'] or len(序) > 4 or (len(序) == 4 and 序[3] not in ('描述:現在', '描述:事件前')):
        return None
    B = w.帳
    (a, xa), (b, xb) = (塊[1][1], 塊[2][1])
    if xa != xb or (a, xa) not in B.帳 or (b, xb) not in B.帳:
        return None
    時 = 序[3] if len(序) == 4 else '描述:現在'
    A, Bv = (B.初[a, xa], B.初[b, xb]) if 時 == '描述:事件前' else (B.帳[a, xa], B.帳[b, xb])
    w.寫(f'所求：（拆解第 8 步·積木）〔差詞〕〔所有格量 {a}〕〔所有格量 {b}〕〔{時}〕→ |{a} − {b}|')
    return ('差絕', A, Bv)
_八序 = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth']
_八數詞 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve'.split())}

def _八n(s):
    s = s.lower()
    return _F(_八數詞[s]) if s in _八數詞 else _F(s) if re.fullmatch('\\d+(?:\\.\\d+)?', s) else None

def _八邊(w, 式, 說):
    w.eqs.append(式)
    w._網邊 = getattr(w, '_網邊', []) + [(len(w.eqs) - 1, 說)]

def 八_樣板吐式(w, t):
    E = __import__('英文讀解')
    if not E.開('樣板吐式'):
        return False
    s = t.strip().rstrip('.!')
    if s.endswith('?'):
        return False
    B = E._帳(w)
    全 = getattr(w, '十三全文', '') or ''
    m = re.fullmatch('(?:The|the) ratio of (?P<a>[a-z]+(?: [a-z]+)?) to (?P<b>[a-z]+(?: [a-z]+)?)(?: in (?:the|a|an) (?P<c>[a-z]+))? (?:is|was) (?P<p>\\d+) (?:to|:) (?P<q>\\d+)', s)
    if m and m.group('a').split()[-1] == m.group('b').split()[-1] and (m.group('a') != m.group('b')):
        主 = '@' + m.group('c') if m.group('c') else '@場'
        ka, kb = (E._找帳(w, 主, E._物(m.group('a'))), E._找帳(w, 主, E._物(m.group('b'))))
        p, q = (_F(m.group('p')), _F(m.group('q')))
        if not _八比式(w, B.初[ka], B.初[kb], m.group('p'), m.group('q')):
            return False
        w._八比例群 = (主, ka, kb, E._物(m.group('a').split()[-1]))
        w.寫(f'短句：（拆解第 8 步·比例吐式）〔{ka[1]}〕:〔{kb[1]}〕＝ {p}:{q}（{主[1:]}）→ 式 {q}·{ka[1]} − {p}·{kb[1]} ＝ 0')
        return True
    g = getattr(w, '_八比例群', None)
    if g:
        m = re.fullmatch('There (?:are|were) (?P<n>\\d+) (?P<x>[a-z]+)(?: in (?:the|a) [a-z]+)? in total|(?:The|the) [a-z]+ contains a total of (?P<n2>\\d+) (?P<x2>[a-z]+)|There (?:are|were) (?P<n3>\\d+) (?P<x3>[a-z]+) in (?:the|a) [a-z]+(?: in total)?', s)
        if m and E._物(m.group('x') or m.group('x2') or m.group('x3')) == g[3]:
            n = m.group('n') or m.group('n2') or m.group('n3')
            _八邊(w, E.加(E.加(B.初[g[1]], B.初[g[2]]), E._字(w, n), -1), f'{g[1][1]} ＋ {g[2][1]} ＝ {n}（{s}）')
            w._八比例群 = None
            w.寫(f'短句：（拆解第 8 步·比例吐式）總量 {n} {g[3]} → 式 {g[1][1]} ＋ {g[2][1]} ＝ {n}')
            return True
    m = re.fullmatch('(?P<s>(?:A|The) [a-z]+|[A-Z][a-z]+) bought (?P<n>\\d+) (?P<x>[a-z]+?)s(?: (?:for|at) [^.]+)?', s)
    if m:
        mp = re.search(f"An? (?P<A>[a-z]+) {m.group('x')} costs \\$?(?P<a>\\d+)(?: dollars)? and an? (?P<C>[a-z]+) {m.group('x')} costs \\$?(?P<c>\\d+)(?: dollars)?\\.", 全)
        if mp and mp.group('A') != mp.group('C'):
            主 = E._主(w, re.sub('^A ', 'The ', m.group('s')))
            kA, kC = (E._找帳(w, 主, E._物(f"{mp.group('A')} {m.group('x')}s")), E._找帳(w, 主, E._物(f"{mp.group('C')} {m.group('x')}s")))
            _八邊(w, E.加(E.加(B.帳[kA], B.帳[kC]), E._字(w, m.group('n')), -1), f"{kA[1]} ＋ {kC[1]} ＝ {m.group('n')}（{s}）")
            w._八票 = (主, kA, kC, mp.group('a'), mp.group('c'), mp.group(0).rstrip('.').strip().lower())
            w.寫(f"短句：（拆解第 8 步·票價吐式）{主} 的 〔{kA[1]}〕＋〔{kC[1]}〕＝ {m.group('n')}")
            return True
    g = getattr(w, '_八票', None)
    if g and s.lower() == g[5]:
        w.寫(f'短句：（拆解第 8 步·票價吐式）單價：{g[1][1]} {g[3]}、{g[2][1]} {g[4]}（等總價句一起成式）')
        return True
    if g:
        m = re.fullmatch('The total (?:cost|price) was \\$?(?P<t>\\d+)(?: dollars)?|(?:They|The [a-z]+|[A-Z][a-z]+) paid \\$?(?P<t2>\\d+)(?: dollars)?(?: in total| altogether)?', s)
        if m:
            T = m.group('t') or m.group('t2')
            cA, cC = (_八積(w, g[3], B.初[g[1]]), _八積(w, g[4], B.初[g[2]]))
            if cA is None or cC is None:
                return False
            _八邊(w, E.加(E.加(cA, cC), E._字(w, T), -1), f'{g[3]}·{g[1][1]} ＋ {g[4]}·{g[2][1]} ＝ {T}（{s}）')
            w._八票 = None
            w.寫(f'短句：（拆解第 8 步·票價吐式）總價 → 式 {g[3]}·{g[1][1]} ＋ {g[4]}·{g[2][1]} ＝ {T}')
            return True
    m = re.fullmatch('(?P<s>[A-Z][a-z]+) took (?P<n>\\w+) (?:[a-z]+ )?(?P<u>tests|exams|quizzes)', s)
    if m and _八n(m.group('n')) and re.search('\\baverage\\b', 全):
        主 = E._主(w, m.group('s'))
        n = int(_八n(m.group('n')))
        if n < 1 or n > 10:
            return False
        ks = [E._找帳(w, 主, f'{_八序[i]} score') for i in range(n)]
        w._八平均 = {'主': 主, '分': ks, 'n': n, 'n串': m.group('n') if m.group('n').isdigit() else None}
        w.寫(f'短句：（拆解第 8 步·平均吐式）{主} 考 {n} 次 → 節點 ' + '、'.join((k[1] for k in ks)))
        return True
    g = getattr(w, '_八平均', None)
    if g:
        m = re.fullmatch('(?:Her|His|Their) average score was (?P<A>\\d+)(?: points)?', s)
        if m and '均' not in g:
            合 = {}
            for k in g['分']:
                合 = E.加(合, B.初[k])
            均 = E.變(w.新('s'))
            w.eqs.append(E.加(均, E._字(w, m.group('A')), -1))
            總 = _八積(w, g['n串'], 均) if g.get('n串') else E.乘(均, g['n'])
            _八邊(w, E.加(合, 總, -1), f"Σ{g['n']} 次 ＝ {g['n']}×{m.group('A')}（{s}）")
            g['均'] = m.group('A')
            w.寫(f"短句：（拆解第 8 步·平均吐式）平均 {m.group('A')} → 式 " + ' ＋ '.join((k[1] for k in g['分'])) + f" ＝ {g['n']}×{m.group('A')}")
            return True
        m = re.fullmatch('(?:Her|His) score on the (?P<o>' + '|'.join(_八序) + ') (?:test|exam|quiz) was (?P<v>\\d+)(?: points)?', s)
        if m and _八序.index(m.group('o')) < g['n']:
            k = g['分'][_八序.index(m.group('o'))]
            _八邊(w, E.加(B.初[k], E._字(w, m.group('v')), -1), f"{k[1]} ＝ {m.group('v')}（{s}）")
            w.寫(f"短句：（拆解第 8 步·平均吐式）{k[1]} ＝ {m.group('v')}")
            return True
        m = re.fullmatch('The ratio of (?:her|his) (?P<a>' + '|'.join(_八序) + ') score to (?:her|his) (?P<b>' + '|'.join(_八序) + ') score (?:is|was) (?P<p>\\d+) (?:to|:) (?P<q>\\d+)', s)
        if m and max(_八序.index(m.group('a')), _八序.index(m.group('b'))) < g['n']:
            ka, kb = (g['分'][_八序.index(m.group('a'))], g['分'][_八序.index(m.group('b'))])
            p, q = (_F(m.group('p')), _F(m.group('q')))
            if not _八比式(w, B.初[ka], B.初[kb], m.group('p'), m.group('q')):
                return False
            w.寫(f'短句：（拆解第 8 步·平均吐式）{ka[1]}:{kb[1]} ＝ {p}:{q}')
            return True
        m = re.fullmatch('(?:She|He|[A-Z][a-z]+) took another (?:[a-z]+ )?(?:test|exam|quiz) and scored (?P<v>\\d+)(?: points)?', s)
        if m and g['n'] < 10:
            k = E._找帳(w, g['主'], f"{_八序[g['n']]} score")
            _八邊(w, E.加(B.初[k], E._字(w, m.group('v')), -1), f"{k[1]} ＝ {m.group('v')}（{s}）")
            g['分'].append(k)
            g['n'] += 1
            w.寫(f"短句：（拆解第 8 步·平均吐式）又考一次 → 節點 {k[1]} ＝ {m.group('v')}（共 {g['n']} 次）")
            return True
    return False

def 樣板吐式問(w, q):
    E = __import__('英文讀解')
    g = getattr(w, '_八平均', None)
    if not g or not E.開('樣板吐式'):
        return None
    s = q.strip()
    m = re.search('\\bscore on the (?P<o>' + '|'.join(_八序) + ') (?:test|exam|quiz)\\b', s)
    if m and _八序.index(m.group('o')) < g['n']:
        k = g['分'][_八序.index(m.group('o'))]
        w.寫(f'所求：（拆解第 8 步·平均吐式）{k[1]}')
        return w.帳.初[k]
    m = re.search('\\baverage score for (?:all )?(?P<n>\\w+) (?:tests|exams|quizzes)\\b', s)
    if m and _八n(m.group('n')) == g['n']:
        合 = {}
        for k in g['分']:
            合 = E.加(合, w.帳.初[k])
        w.寫(f'所求：（拆解第 8 步·平均吐式）(' + ' ＋ '.join((k[1] for k in g['分'])) + f") ÷ {g['n']}")
        return ('商', 合, E.常(g['n']))
    return None

def 讀短句(w, t):
    E = __import__('英文讀解')
    if not E.開('鬆讀'):
        return False
    if 已用句(w, t):
        return True
    if __import__('短句讀法').讀先(w, t):
        return True
    for f in (八_分配, 八_積木陳述, 八_樣板吐式):
        k = E._快(w)
        try:
            if f(w, t):
                return True
        except Exception:
            pass
        E._還(w, k)
    return False
from 關係網 import 網候
