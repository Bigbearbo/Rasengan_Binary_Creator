# -*- coding: utf-8 -*-
from __future__ import annotations
import hashlib
import json
import random
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
資訊句 = HERE.parent / '資訊句'
sys.path.insert(0, str(資訊句))
sys.path.insert(0, str(資訊句 / '校正卡'))
WHO = 'Claude子代理-#354網路讀題器'
_E = {}

def env():
    if not _E:
        import 回饋修正 as F
        S = F.setup()
        _E.update(F=F, S=S, R=F.R, gold=None)
    return _E

def sentences(q):
    return env()['R'].sentences(q)

def 評(sents, lines):
    F = env()['F']
    try:
        e, rows, fix = F._評全(sents, [(int(n), b) for n, b in lines])
    except Exception as ex:
        return ('refused', None, f'例外：{type(ex).__name__}: {str(ex)[:80]}')
    return (e['status'], e.get('value'), e.get('拒答原因'))

def gold():
    E = env()
    if E['gold'] is None:
        E['gold'] = E['S'].X.load_gold()
    return E['gold']

def judge(status, value, g):
    if status != 'ok':
        return '拒'
    return env()['S'].judge(value, g)

def 可用(pid, text=None):
    import 範圍守門
    return 範圍守門.可用(pid, text)

def 外部167():
    import pickle
    S = env()['S']
    PR = pickle.loads(S.PKL.read_bytes())
    side = json.loads((資訊句 / '讀法修補' / '回饋修正' / '351_GPT匯出.json').read_text(encoding='utf-8'))
    ex_ids = {'train-110', 'train-4612', 'train-21'}
    uniq = {}
    for key, info in side['題'].items():
        p = info['題號']
        if p in uniq or p in ex_ids:
            continue
        uniq[p] = {'題號': p, '批': info['批'], 'q': PR[p]['q']}
    ids = sorted(uniq, key=lambda s: int(s.split('-')[-1]))
    random.Random(352).shuffle(ids)
    out = {p: uniq[p] for p in sorted(ids[:150], key=lambda s: int(s.split('-')[-1]))}
    for vid, v in side['變形'].items():
        out[vid] = {'題號': vid, '批': '變形', '原題': v['原題'], 'q': v['q'], '標答': v['標答']}
    return out

def 切(pid):
    h = int(hashlib.sha1(pid.encode()).hexdigest(), 16) % 10
    return 'test' if h == 0 else 'val' if h == 1 else 'train'

def 輸入(sents, n):
    prev = sents[n - 2] if n >= 2 else ''
    return (prev + ' >> ' + sents[n - 1]).strip()

def 拆行(out):
    xs = [x.strip() for x in (out or '').split(' ; ') if x.strip()]
    return [x if x.endswith('.') else x + '.' for x in xs if x != 'skip']
import re as _re
_概念詞 = {'have', 'change', 'transfer', 'differ', 'times', 'partof', 'share', 'rate', 'price', 'buy', 'duration', 'quantity', 'goal', 'progress', 'age', 'equation', 'worth', 'area', 'sell', 'cost', 'each', 'subset', 'ref', 'lost', 'mishap', 'branch', 'stepping', 'default', 'unread', 'add', 'sub', 'mul', 'div', 'neg', 'ask', 'output', 'convert', 'skip', 'start', 'now', 'previous', 'original', 'rest', 'remaining', 'outside', 'total', 'usd', 'the', 'and', 'for', 'with', 'how', 'many', 'much', 'what', 'does', 'did', 'her', 'his', 'she', 'they', 'them', 'each', 'every', 'per', 'more', 'than', 'less', 'fewer', 'half', 'twice', 'times', 'if', 'then', 'there', 'are', 'is', 'was', 'were', 'has', 'had', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'this', 'that', 'these', 'those', 'after', 'before', 'when', 'while', 'but', 'also', 'all', 'some', 'any', 'can', 'will', 'would', 'from', 'into', 'on', 'in', 'at', 'of', 'to', 'by', 'a', 'an', 'it', 'its', 'he', 'him', 'who', 'which', 'not', 'only', 'left', 'you', 'your', 'our', 'we', 'my', 'be', 'been', 'being', 'do', 'so', 'as', 'out', 'up', 'about', 'over', 'again'}
SLOTS = [f'<n{i}>' for i in range(1, 13)] + [f'<p{i}>' for i in range(1, 7)] + [f'<w{i}>' for i in range(1, 13)]
_NUM = _re.compile('(?<![\\w/.])\\d+(?:,\\d{3})*(?:\\.\\d+)?(?:/\\d+)?(?![\\w/])')

def 單數(w):
    w = w.lower()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if w.endswith(('sses', 'xes', 'ches', 'shes')):
        return w[:-2]
    if w.endswith('s') and (not w.endswith(('ss', 'us', 'is'))) and (len(w) > 3):
        return w[:-1]
    return w

def 去詞(inp, out=None):
    m = {}
    nums, k = ({}, 0)

    def nrep(mo):
        nonlocal k
        v = mo.group(0).replace(',', '')
        if v not in nums:
            if k >= 12:
                return mo.group(0)
            k += 1
            nums[v] = f'<n{k}>'
            m[f'<n{k}>'] = v
        return nums[v]
    inp2 = _NUM.sub(nrep, inp)
    out2 = out
    if out2 is not None:
        for v, s in sorted(nums.items(), key=lambda x: -len(x[0])):
            out2 = _re.sub(f'(?<![\\w/.<]){_re.escape(v)}(?![\\w/>])', s, out2)
    names = []
    for w in _re.findall('\\b[A-Z][a-z]+\\b', inp2):
        if w.lower() not in _概念詞 and w not in names and (len(names) < 6):
            names.append(w)
    for i, w in enumerate(names, 1):
        s = f'<p{i}>'
        m[s] = w.lower()
        inp2 = _re.sub(f'\\b{w}\\b', s, inp2)
        if out2 is not None:
            out2 = _re.sub(f'(?<![\\w<]){w.lower()}(?![\\w>(])', s, out2)
    words = []
    for w in _re.findall('\\b[a-z][a-z\\-]{2,}\\b', inp2):
        if w in _概念詞 or w in words:
            continue
        words.append(w)
    for j, w in enumerate(words[:12], 1):
        hit = 單數(w)
        s_ = f'<w{j}>'
        m[s_] = hit
        inp2 = _re.sub(f'(?<![\\w<]){_re.escape(w)}(?![\\w>])', s_, inp2)
        if out2 is not None:
            out2 = _re.sub(f'(?<![\\w<]){_re.escape(hit)}(?![\\w>(])', s_, out2)
    return (inp2, out2, m)

def 還原(out, m):
    return _re.sub('<[npw]\\d+>', lambda mo: m.get(mo.group(0), mo.group(0)), out)
