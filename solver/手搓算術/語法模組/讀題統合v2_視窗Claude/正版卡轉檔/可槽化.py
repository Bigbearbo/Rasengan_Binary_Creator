# -*- coding: utf-8 -*-
import sys, json, re, collections
from fractions import Fraction as Fr
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parents[1]
sys.path.insert(0, str(MOD / '句法讀題'))
sys.path.insert(0, str(MOD))
from 積木架構 import 回歸 as R0
import importlib.util
cfg = R0.解設定('+分層核心_寬')
S, st = R0._裝掃描器(cfg, None)
spec = importlib.util.spec_from_file_location('驗卡', str(MOD / '讀題統合v2_視窗Claude' / '正版卡_驗卡.py'))
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
LINE_RE = re.compile('^(.*?)\\s+"(.*)"\\s+#(\\d+)\\s*$')
NUM_RE = re.compile("(?<![\\w'.])(?<![A-Za-z] )(\\d+(?:\\.\\d+)?|\\.\\d+)(?:/(\\d+))?(?![\\w.]*\\w)")
WORDS = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'twice': 2, 'double': 2, 'triple': 3, 'thrice': 3, 'half': Fr(1, 2), 'third': Fr(1, 3), 'quarter': Fr(1, 4), 'trio': 3, 'quartet': 4, 'pair': 2, 'couple': 2}

def tofr(a, b=None):
    x = Fr(a)
    return x / int(b) if b else x

def sent_nums(sent):
    s = sent.lower().replace(',', '')
    out = set()
    for m in re.finditer('(\\d+(?:\\.\\d+)?|\\.\\d+)(?:\\s*/\\s*(\\d+))?\\s*(%|percent)?', s):
        v = tofr(m.group(1), m.group(2))
        out.add(v)
        if m.group(3):
            out.add(v / 100)
    for w, v in WORDS.items():
        if re.search('\\b' + w + 's?\\b', s):
            out.add(Fr(v))
    if re.search('\\b(a|one) (third)\\b', s):
        out.add(Fr(1, 3))
    return out

def offenders(body, sent):
    ok = sent_nums(sent)
    res = []
    for m in NUM_RE.finditer(body):
        v = tofr(m.group(1), m.group(2))
        if v in (0, 1) or v in ok or -v in ok or (v * 100 in ok):
            continue
        res.append((m.group(0), v))
    return res

def line_unit(body):
    m = re.match('^\\w+\\(\\s*[^,()]+,\\s*([^,()]+),', body)
    return m.group(1).strip() if m else 'item'
COIN = {'penn': ('penny', 1), 'nickel': ('nickel', 5), 'dime': ('dime', 10), 'quarter': ('quarter', 25)}

def const_ref(v, sent, body):
    s = sent.lower()
    if v == 2 and 'weekend' in s:
        return ('have(weekend, day, 2, -)', 'have(weekend, day, ?, -)')
    if v == 7 and re.search('\\bweek', s):
        return ('have(week, day, 7, -)', 'have(week, day, ?, -)')
    if v == 12 and 'dozen' in s:
        u = line_unit(body)
        return (f'rate(-, {u}, 12, dozen)', f'rate(-, {u}, ?, dozen)')
    if v == 60 and re.search('\\bhour|minute', s):
        return ('rate(-, minute, 60, hour)', 'rate(-, minute, ?, hour)')
    if v == 24 and re.search('\\bday|hour', s):
        return ('rate(-, hour, 24, day)', 'rate(-, hour, ?, day)')
    if v == 52 and re.search('\\byear|week', s):
        return ('rate(-, week, 52, year)', 'rate(-, week, ?, year)')
    for k, (nm, val) in COIN.items():
        if v == val and k in s and (val > 1):
            return (f'have({nm}, cent, {val}, -)', f'have({nm}, cent, ?, -)')
    return None
HAVE_RE = re.compile('^have\\(([^,()]+),\\s*([^,()]+),\\s*(-?[\\d./]+),\\s*([\\w-]+)\\)$')
RATE_RE = re.compile('^rate\\(([^,()]+),\\s*([^,()]+),\\s*(-?[\\d./]+),\\s*([\\w-]+)\\)$')

def other_ref(v, n, lines, unit):
    c = set()
    for m_, body in lines:
        if m_ == n:
            continue
        for RE, fn in ((HAVE_RE, 'have'), (RATE_RE, 'rate')):
            m = RE.match(body)
            ru = m.group(2).strip() if m else ''
            if m and '/' not in m.group(3) and (tofr(m.group(3)) == v) and (ru in unit or unit in ru):
                c.add(f'{fn}({m.group(1).strip()}, {m.group(2).strip()}, ?, {m.group(4)})')
    return next(iter(c)) if len(c) == 1 else None

def parse_card(lines):
    out = []
    for l in lines:
        m = LINE_RE.match(l.strip())
        if m:
            out.append((int(m.group(3)), m.group(1).rstrip('.').strip(), l))
        else:
            out.append((None, l.strip(), l))
    return out

def convert(d):
    sents = d['句']
    P = parse_card(d['lines'])
    facts = [(n, b) for n, b, _ in P if n is not None and (not b.startswith('ask('))]
    new, acts, consts, pending = ([], [], [], 0)
    for n, body, orig in P:
        if n is None or body.startswith('ask('):
            new.append(orig)
            continue
        sent = sents[n - 1]
        b2 = body
        for tok, v in offenders(body, sent):
            ref = None
            c = const_ref(v, sent, body)
            if c:
                if c[0] not in consts:
                    consts.append(c[0])
                ref = c[1]
                acts.append(('常識', tok, c[0]))
            else:
                r = other_ref(v, n, facts, line_unit(body))
                if r:
                    ref = r
                    acts.append(('引前句', tok, r))
            if ref:
                b2 = re.sub("(?<![\\w'.])(?<![A-Za-z] )" + re.escape(tok) + '(?![\\w.]*\\w)', ref, b2)
            else:
                pending += 1
        new.append(orig if b2 == body else f'{b2}. "{sent}" #{n}')
    if consts:
        new = [c + '. 常識' for c in consts] + new
    return (new, '未動' if not acts and (not pending) else '轉換' if not pending else '部分', acts, pending)

def to_judge(lines):
    out = []
    for l in lines:
        m = LINE_RE.match(l.strip())
        if m:
            out.append(f"{m.group(1).rstrip('.')} #{m.group(3)}")
        elif l.rstrip().endswith('常識'):
            out.append(l.rstrip()[:-2].rstrip())
        else:
            out.append(l)
    return out

def judge(pid, lines):
    return V.驗({pid: to_judge(lines)})[pid]['判']
if __name__ == '__main__':
    src = json.loads((HERE / '正版卡_構式教材.json').read_text(encoding='utf-8'))
    raw = src['題']
    outT, rows = ({}, {})
    cnt = collections.Counter()
    for pid, d in raw.items():
        new, stt, acts, pend = convert(d)
        b4 = judge(pid, d['lines'])
        if stt == '未動':
            aft, final = (b4, d['lines'])
            cnt['沒有要轉'] += 1
        else:
            aft = judge(pid, new)
            if b4 == '對' and aft != '對':
                final = d['lines']
                cnt['退回(判分變差)'] += 1
                stt = '退回'
            else:
                final = new
                cnt['採用:' + stt] += 1
        cnt['前_' + b4] += 1
        cnt['後_' + (aft if final is new else b4)] += 1
        outT[pid] = dict(d, lines=final)
        rows[pid] = {'狀態': stt, '未解數': pend, '前': b4, '後': aft, '動作': acts, '原': d['lines'] if stt != '未動' else None, '新': final if stt not in ('未動',) else None}
    meta = {'作者': 'Claude子代理-正版卡可槽化', '日期': '2026-11-29', '說明': __doc__, '統計': dict(cnt)}
    (HERE / '正版卡_構式教材_可槽化.json').write_text(json.dumps({'_meta': meta, '題': outT}, ensure_ascii=False, indent=1), encoding='utf-8')
    (HERE / 'result_可槽化轉換.json').write_text(json.dumps({'統計': dict(cnt), '逐題': rows}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(dict(cnt), ensure_ascii=False, indent=1))
