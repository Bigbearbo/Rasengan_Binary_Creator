# -*- coding: utf-8 -*-
import difflib
import json
import os
import re
from fractions import Fraction
_區 = os.path.dirname(os.path.abspath(__file__))
帳檔 = os.path.join(_區, '降解重跑帳.jsonl')
最多候選 = 6
借讀門檻 = float(os.environ.get('降解重跑_借讀門檻', '0.5'))
_進行中 = [0]
_快 = {}

def 開():
    return os.environ.get('降解重跑', '1') not in ('0', 'false', 'False')

def 切句(q):
    return [s for s in re.split('(?<=[.?!])\\s+', q.strip()) if s.strip()]

def 卡住句(q, r):
    文 = '\n'.join([str(r.get('拒因') or '')] + [str(s) for s in r.get('步驟') or []] + [str((v or {}).get('拒因', '')) for v in (r.get('各路') or {}).values() if isinstance(v, dict)])
    句們 = 切句(q)
    for m in re.finditer('第 (\\d+) 句讀不出[^：:\\n]*[：:]\\s*([^\\n]+)', 文):
        t = m.group(2).strip().rstrip('.').strip()
        if len(t) >= 6:
            i = q.lower().find(t.lower())
            if i >= 0:
                return q[i:i + len(t)]
        k = int(m.group(1))
        if 0 < k <= len(句們):
            return 句們[k - 1]
    m = re.search('第 (\\d+) 句讀不出', 文)
    if m and 0 < int(m.group(1)) <= len(句們):
        return 句們[int(m.group(1)) - 1]
    return None
_不規 = {'bought': 'buy', 'got': 'get', 'gave': 'give', 'given': 'give', 'sold': 'sell', 'spent': 'spend', 'took': 'take', 'taken': 'take', 'made': 'make', 'had': 'have', 'has': 'have', 'ate': 'eat', 'eaten': 'eat', 'paid': 'pay', 'found': 'find', 'lost': 'lose', 'brought': 'bring', 'left': 'leave', 'ran': 'run', 'went': 'go', 'gone': 'go', 'did': 'do', 'does': 'do', 'was': 'be', 'were': 'be', 'is': 'be', 'are': 'be', 'been': 'be', 'sent': 'send', 'kept': 'keep', 'put': 'put', 'cut': 'cut', 'drove': 'drive', 'rode': 'ride', 'wrote': 'write', 'read': 'read', 'made': 'make', 'sat': 'sit', 'told': 'tell', 'saw': 'see', 'children': 'child', 'people': 'person', 'feet': 'foot', 'teeth': 'tooth', 'men': 'man', 'women': 'woman', 'mice': 'mouse', 'leaves': 'leaf', 'shelves': 'shelf'}
_虛 = set('a an the of to in on at for with and or but by from as is are was were be been it its he she they them his her their him this that these those there here who which what how many much does do did have has had will would can could each every some all more than then so if'.split())

def 還原(w):
    w = w.lower()
    if w in _不規:
        return _不規[w]
    for a, b in (('ies', 'y'), ('ied', 'y'), ('ches', 'ch'), ('shes', 'sh'), ('xes', 'x'), ('sses', 'ss'), ('ing', ''), ('ed', ''), ('s', '')):
        if w.endswith(a) and len(w) > len(a) + 2 and (not (a == 's' and w.endswith('ss'))):
            return w[:-len(a)] + b
    return w

def 詞集(s):
    out = set()
    for i, m in enumerate(re.finditer("[A-Za-z']+|\\d[\\d,.]*", s)):
        t = m.group(0)
        if t[0].isdigit():
            out.add('N')
            continue
        if t[0].isupper() and (i > 0 or t.lower() not in _虛) and (t.lower() not in _不規):
            continue
        if t.lower() in _虛:
            continue
        out.add(還原(t))
    return out

def jaccard(a, b):
    return len(a & b) / len(a | b) if a or b else 0.0

def _只換一處(句, 原, 換):
    i = 句.find(原)
    if i < 0:
        m = re.search('\\b' + re.escape(原) + '\\b', 句, re.I)
        if not m:
            return None
        i, 原 = (m.start(), m.group(0))
    return 句[:i] + 換 + 句[i + len(原):]

def _介面(名):
    if 名 not in _快:
        import importlib.util as u
        p = os.path.join(_區, '介面', 名 + '.py')
        s = u.spec_from_file_location(名, p)
        m = u.module_from_spec(s)
        s.loader.exec_module(m)
        _快[名] = m
    return _快[名]

def 候選_降解(句):
    out = []
    try:
        r = _介面('提供_字卡').降解({'句': 句, '目標程度': 'A1'})
    except Exception:
        return out
    for x in r.get('換') or []:
        新 = _只換一處(句, x['原'], x['換'])
        if 新 and 新 != 句:
            out.append(('降解', 新, f"{x['原'].lower()}→{x['換'].lower()}", f"字卡 {x['字卡']} {x['原級']}→{x['換級']}"))
    return out

def _泛化(原, 換):
    原t, 換t = (原.split(), 換.split())
    pat, 名 = ([], {})
    for i, w in enumerate(原t):
        if re.fullmatch('\\$?\\d+(?:\\.\\d+)?', w):
            g = f'g{len(名)}'
            名[w] = g
            pat.append(f'(?P<{g}>\\$?\\d+(?:\\.\\d+)?)')
        elif w in 換t and i > 0 and (re.fullmatch('\\$?\\d+(?:\\.\\d+)?', 原t[i - 1]) or w[0].isupper()):
            g = f'g{len(名)}'
            名[w] = g
            pat.append(f'(?P<{g}>[A-Z][a-z]+)' if w[0].isupper() else f'(?P<{g}>[A-Za-z]+)')
        else:
            pat.append(re.escape(w))
    rep = ' '.join((f'\\g<{名[w]}>' if w in 名 else w.replace('\\', '') for w in 換t))
    return ('\\b' + '\\s+'.join(pat) + '\\b', rep)

def _多義表():
    if '多義' in _快:
        return _快['多義']
    表 = []
    p = os.path.join(_區, '介面', '字卡_Gemini審.jsonl')
    if os.path.exists(p):
        for l in open(p, encoding='utf-8'):
            try:
                k = json.loads(l)
            except ValueError:
                continue
            for d in k.get('降級') or []:
                讀 = d.get('引擎讀') or {}
                if 讀.get('換') != '對' or not d.get('原') or (not d.get('換成')):
                    continue
                if ' / ' in d['原']:
                    for a, b in zip(d['原'].split(' / '), d['換成'].split(' / ')):
                        表.append((k['字'], '\\b' + re.escape(a.strip()) + '\\b', b.strip(), f'{a.strip()}→{b.strip()}'))
                    continue
                rx, rep = _泛化(d['原'], d['換成'])
                表.append((k['字'], rx, rep, f"{d['原']}→{d['換成']}"))
    _快['多義'] = 表
    return 表

def 候選_多義(句):
    out = []
    for 字, rx, rep, 鍵 in _多義表():
        try:
            m = re.search(rx, 句)
        except re.error:
            continue
        if not m:
            continue
        新 = 句[:m.start()] + m.expand(rep) + 句[m.end():]
        if 新 == 句:
            continue
        挑 = ''
        try:
            卡 = _介面('提供_字卡').字卡({'字': 字, '句': 句})
            if 卡 and 卡.get('挑義名'):
                挑 = f"；字卡挑義 {卡['挑義名']}"
        except Exception:
            pass
        out.append(('多義', 新, 鍵, f'Gemini 審 {字}{挑}'))
    return out
_半單位 = [('\\bhalf an hour\\b', '30 minutes'), ('\\ban hour and a half\\b', '90 minutes'), ('\\bhalf a day\\b', '12 hours'), ('\\bhalf a dozen\\b', '6'), ('\\bhalf a minute\\b', '30 seconds'), ('\\bhalf a year\\b', '6 months'), ('\\ba quarter of an hour\\b', '15 minutes'), ('\\bquarter of an hour\\b', '15 minutes'), ('\\bthree quarters of an hour\\b', '45 minutes'), ('\\bhalf a mile\\b', '0.5 miles'), ('\\bhalf a dollar\\b', '50 cents'), ('\\ba quarter of a dollar\\b', '25 cents')]

def 候選_數字(句):
    out, 見 = ([], set())
    全 = []
    for rx, 換 in _半單位:
        for m in re.finditer(rx, 句, re.I):
            if not any((m.start() < e and s < m.end() for s, e, _w, _h in 全)):
                全.append((m.start(), m.end(), m.group(0).lower(), 換))
    if len(全) >= 2:
        新 = 句
        for s, e, _w, 換 in sorted(全, reverse=True):
            新 = 新[:s] + 換 + 新[e:]
        out.append(('數字', 新, '＋'.join((f'{w}→{換}' for _s, _e, w, 換 in sorted(全))), '半／四分之一單位表（全換）'))
        見 |= {(s, e) for s, e, _w, _h in 全}
    elif 全:
        s, e, w, 換 = 全[0]
        out.append(('數字', 句[:s] + 換 + 句[e:], f'{w}→{換}', '半／四分之一單位表'))
        見.add((s, e))
    try:
        import 數字前處理
        記 = 數字前處理.處理(句)
    except Exception:
        return out
    for x in 記.get('識字') or []:
        if x.get('改') or x.get('上位') != '數字詞':
            continue
        if x.get('類') == '序數':
            continue
        a, b = x['原']
        if any((a < e and s < b for s, e in 見)):
            continue
        try:
            v = Fraction(str(x['值']))
        except (ValueError, ZeroDivisionError):
            continue
        if v.denominator != 1 or v <= 0:
            continue
        詞 = 句[a:b]
        if re.fullmatch('(?i)an?|one', 詞.strip()):
            continue
        if x.get('類') == '基數' and re.fullmatch('[A-Za-z]+', 詞.strip()):
            continue
        換 = str(v.numerator)
        if x.get('類') == '量詞' and re.search('(?i)\\bpairs?\\b', 詞):
            尾 = re.match('\\s+of\\b', 句[b:])
            新 = 句[:a] + 換 + 句[b + (尾.end() if 尾 else 0):]
        elif x.get('類') == '量詞' and re.search('(?i)\\bdozens?\\b', 詞):
            尾 = re.match('\\s+of\\b', 句[b:])
            新 = 句[:a] + 換 + 句[b + (尾.end() if 尾 else 0):]
        else:
            新 = 句[:a] + 換 + 句[b:]
        if 新 != 句:
            out.append(('數字', 新, f'{詞.lower()}→{換}', f"數字前處理 {x.get('上位')}·{x.get('類')}"))
    return out
_詞切 = re.compile("\\$?\\d[\\d,.]*|[A-Za-z']+|[^\\sA-Za-z\\d]")

def _庫():
    if '庫' in _快 and _快.get('帳mtime') == (os.path.getmtime(帳檔) if os.path.exists(帳檔) else 0):
        return _快['庫']
    庫 = []
    for d in 帳讀():
        if d.get('驗') == '對' and d.get('原句') and d.get('改寫句'):
            庫.append((d['原句'], d['改寫句'], '本帳'))
    p = os.path.join(_區, '介面', '字卡_Gemini審.jsonl')
    if os.path.exists(p):
        for l in open(p, encoding='utf-8'):
            try:
                k = json.loads(l)
            except ValueError:
                continue
            for d in k.get('降級') or []:
                if (d.get('引擎讀') or {}).get('換') == '對' and d.get('例題原') and d.get('例題換'):
                    for a, b in zip(切句(d['例題原']), 切句(d['例題換'])):
                        if a != b:
                            庫.append((a, b, f"Gemini 例題 {k['字']}"))
    p = os.path.join(_區, '介面', '訂正帳.jsonl')
    if os.path.exists(p):
        for l in open(p, encoding='utf-8'):
            try:
                d = json.loads(l)
            except ValueError:
                continue
            if d.get('狀態') != '退回' and len(d.get('例') or []) >= 2:
                庫.append((d['例'][0], d['例'][1], f"訂正帳 {d['號']}"))
    庫 = [(a, b, 源, 詞集(a)) for a, b, 源 in 庫]
    _快['庫'] = 庫
    _快['帳mtime'] = os.path.getmtime(帳檔) if os.path.exists(帳檔) else 0
    return 庫

def _搬差(源句, 改句, 句):
    A, B = (_詞切.findall(源句), _詞切.findall(改句))
    S = _詞切.findall(句)
    sm = difflib.SequenceMatcher(a=[x.lower() for x in A], b=[x.lower() for x in B], autojunk=False)
    塊 = [(i1, i2, j1, j2) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != 'equal']
    if not 塊 or len(塊) > 2:
        return None
    新 = list(S)
    for i1, i2, j1, j2 in reversed(塊):
        if i1 == i2:
            if i1 == 0:
                return None
            i1 -= 1
            j1 -= 1
        舊段 = A[i1:i2]
        對 = {}

        def 等(x, y):
            if re.fullmatch('\\$?\\d[\\d,.]*', x) and re.fullmatch('\\$?\\d[\\d,.]*', y):
                對[x] = y
                return True
            if x[:1].isupper() and y[:1].isupper() and (x.lower() not in _虛) and (y.lower() not in _虛):
                對[x] = y
                return True
            return x.lower() == y.lower()
        找 = None
        for k in range(len(新) - len(舊段) + 1):
            對.clear()
            if all((等(舊段[t], 新[k + t]) for t in range(len(舊段)))):
                找 = k
                break
        if 找 is None:
            return None
        換段 = [對.get(w, w) for w in B[j1:j2]]
        if any((re.fullmatch('\\$?\\d[\\d,.]*', w) and w not in 對.values() for w in 換段)):
            return None
        新[找:找 + len(舊段)] = 換段
    out = ''
    for w in 新:
        out += ('' if not out or re.fullmatch("[.,?!;:%']", w) or out.endswith('$') else ' ') + w
    return out

def 候選_借讀(句):
    out = []
    S = 詞集(句)
    分 = sorted(((jaccard(S, z), a, b, 源) for a, b, 源, z in _庫()), key=lambda x: -x[0])
    for j, a, b, 源 in 分[:5]:
        if j < 借讀門檻:
            break
        新 = _搬差(a, b, 句)
        if 新 and 新.strip() != 句.strip():
            out.append(('借讀', 新, f'{a[:40]}→{b[:40]}', f'相似句 J={j:.2f}（{源}）'))
    return out
零件序 = ['降解', '多義', '數字', '借讀']

def 候選們(q, 句=None):
    段 = 句 if 句 and 句 in q else q
    生 = []
    for f in (候選_降解, 候選_多義, 候選_數字, 候選_借讀):
        try:
            生 += f(段)
        except Exception:
            pass
    次 = 成功次數()
    out, 見 = ([], set())
    for k, (零, 新段, 鍵, 依) in enumerate(生):
        if re.match('(?i)order(?:ed|s)?\\b', 鍵) and re.search('(?i)\\b(?:delivered|arrived|arrive|shipped|cancell?ed|never came)\\b', q):
            continue
        新題 = q.replace(段, 新段, 1)
        if 零 in ('降解', '多義') and '→' in 鍵 and (os.environ.get('降解重跑_全題同換', '1') != '0'):
            原w, 換w = 鍵.split('→', 1)
            if ' ' not in 原w and re.search(f'(?i)\\b{re.escape(原w)}\\b', 新題):
                新題 = re.sub(f'(?i)\\b{re.escape(原w)}\\b', 換w, 新題)
            詞幹 = 原w[:-2] if 原w.endswith('es') and (not 原w.endswith('ses')) else 原w[:-1] if 原w.endswith('s') else 原w
            單換 = 換w[:-2] if re.search('(?:x|ch|sh|ss)es$', 換w) else 換w[:-1] if 換w.endswith('s') and 原w.endswith('s') else None
            if ' ' not in 原w and 單換 and (詞幹 != 原w) and re.search(f'(?i)\\b{re.escape(詞幹)}\\b', 新題):
                新題 = re.sub(f'(?i)\\b{re.escape(詞幹)}\\b', 單換, 新題)
            if ' ' not in 原w and re.search(f'(?i)\\b{re.escape(詞幹)}(?:s|es)?\\b', 新題):
                continue
        if 新題 == q or 新題 in 見:
            continue
        見.add(新題)
        out.append((-次.get((零, 鍵), 0), 零件序.index(零), k, (零, 新題, 鍵, 依, 段, 新段)))
    out.sort()
    return [x[-1] for x in out[:最多候選]]
_字數 = {w: n for n, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_字數.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100})

def _數們(文, 含字=True):
    out = []
    for m in re.finditer('(?<![\\w.])\\$?(\\d[\\d,]*(?:\\.\\d+)?)(?:/(\\d+))?(?![\\w])|\\b([A-Za-z]+)\\b', 文):
        if m.group(1):
            try:
                v = Fraction(m.group(1).replace(',', ''))
                if m.group(2):
                    v = v / int(m.group(2))
                out.append(v)
            except (ValueError, ZeroDivisionError):
                pass
        elif 含字 and m.group(3).lower() in _字數 and (m.group(3).lower() not in ('one', 'zero')):
            out.append(Fraction(_字數[m.group(3).lower()]))
    return out
_不定量 = re.compile('\\b(?:some|a few|several|a couple)\\s+(?:more|of|extra|others?)\\b|\\bseveral\\b|\\ba few\\b', re.I)

def 數都用到(q, r):
    步 = ' '.join((str(s) for s in r.get('步驟') or [])) + ' ' + str(r.get('答'))
    有 = set(_數們(步, 含字=True))
    for m in re.finditer('\\((\\d[\\d,]*(?:\\.\\d+)?)\\)', 步):
        有.add(Fraction(m.group(1).replace(',', '')))
    for m in re.finditer('數字 \\$?(\\d[\\d,]*(?:\\.\\d+)?) 沒被答案用到', 步):
        有.discard(Fraction(m.group(1).replace(',', '')))
    缺 = [v for v in _數們(q) if v not in 有]
    return (not 缺, 缺)

def 帳讀():
    if not os.path.exists(帳檔):
        return []
    out = []
    for l in open(帳檔, encoding='utf-8'):
        try:
            out.append(json.loads(l))
        except ValueError:
            pass
    return out

def 成功次數():
    k = os.path.getmtime(帳檔) if os.path.exists(帳檔) else 0
    if _快.get('次mtime') != k:
        次 = {}
        for d in 帳讀():
            if d.get('驗') in ('對', '?'):
                次[d.get('零件'), d.get('改寫鍵')] = 次.get((d.get('零件'), d.get('改寫鍵')), 0) + (1 if d.get('驗') == '對' else 0.5)
        _快['次'], _快['次mtime'] = (次, k)
    return _快['次']

def 句型鍵(句):
    return ' '.join(sorted(詞集(句)))[:120]

def 記帳(d):
    __import__('鎖追加_入口').追加(帳檔, json.dumps(d, ensure_ascii=False))

def 掛(q, r, 解器):
    if r.get('欄') != '拒' or not 開() or _進行中[0] or (not isinstance(q, str)):
        return r
    前 = {'欄': r.get('欄'), '答': None if r.get('答') is None else str(r.get('答')), '路': r.get('路')}
    _進行中[0] += 1
    try:
        句 = 卡住句(q, r)
        候 = 候選們(q, 句)
        試 = []
        for 零, 新題, 鍵, 依, 段, 新段 in 候:
            if os.environ.get('分述保真', '1') != '0' and 零 == '降解' and (q.count(',') == 1) and any((str(s).startswith('分配說明：') for s in r.get('步驟') or [])) and any((',' in 句段 and 句段 not in 新題 for 句段 in re.split('(?<=[.!?])\\s+', q.strip()))):
                試.append({'零件': 零, '改寫鍵': 鍵, '結': '保留已驗分述'})
                continue
            try:
                r2 = 解器(新題)
            except Exception as e:
                試.append({'零件': 零, '改寫鍵': 鍵, '結': f'例外 {type(e).__name__}'})
                continue
            if r2.get('欄') != '主' or r2.get('答') is None:
                試.append({'零件': 零, '改寫鍵': 鍵, '結': '拒'})
                continue
            if os.environ.get('降解重跑_原題子集', '1') != '0':
                import 量錨守門 as 量錨
                因 = 量錨.子集答全組(q, r2['答']) if 量錨._開('量錨_子集答全組') else None
                if 因:
                    試.append({'零件': 零, '改寫鍵': 鍵, '結': 因})
                    continue
            ok, 缺 = 數都用到(新題, r2)
            if ok and _不定量.search(新題):
                試.append({'零件': 零, '改寫鍵': 鍵, '結': f"答 {r2.get('答')} 但題有不定量"})
                continue
            if not ok:
                試.append({'零件': 零, '改寫鍵': 鍵, '結': f"答 {r2.get('答')} 但沒用到 {','.join((str(x) for x in 缺[:3]))}"})
                continue
            試.append({'零件': 零, '改寫鍵': 鍵, '結': f"收 {r2.get('答')}"})
            r2 = dict(r2)
            r2['步驟'] = list(r2.get('步驟') or []) + [f'［降解重跑］{段.strip()} → {新段.strip()}（{零}：{依}）']
            r2['路'] = (r2.get('路') or '') + '＋降解重跑'
            r2['降解重跑'] = {'前': 前, '卡住句': 句, '試': 試, '救': 零, '改寫鍵': 鍵, '新題': 新題}
            if os.environ.get('降解重跑_記帳', '1') not in ('0', 'false', 'False'):
                try:
                    記帳({'句型': 句型鍵(段), '零件': 零, '改寫鍵': 鍵, '原句': 段.strip(), '改寫句': 新段.strip(), '答': str(r2.get('答')), '驗': '?', '依據': 依})
                except OSError:
                    pass
            return r2
        r = dict(r)
        if 試:
            r['拒因'] = (str(r.get('拒因') or '') + '；試過：' + '、'.join((f"{x['零件']}〔{x['改寫鍵'][:40]}〕{x['結']}" for x in 試))).lstrip('；')
        r['降解重跑'] = {'前': 前, '卡住句': 句, '試': 試, '救': None}
        return r
    finally:
        _進行中[0] -= 1
if __name__ == '__main__':
    import sys
    q = ' '.join(sys.argv[1:]) or 'Tom walked for half an hour. Then he walked 20 minutes. How many minutes did Tom walk?'
    for c in 候選們(q, None):
        print(c[0], '|', c[2], '|', c[3], '|', c[1][:160])
