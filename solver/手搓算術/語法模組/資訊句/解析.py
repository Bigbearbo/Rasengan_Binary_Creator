# -*- coding: utf-8 -*-
from __future__ import annotations
import re
PARAMS = {'數量': (['值', '單位', '物'], [['值', '單位', '物'], ['值', '單位']]), '擁有': (['主體', '物', '值', '時點'], [['主體', '物', '值', '時點'], ['主體', '物', '值']]), '變化': (['主體', '物', '±值', '時點'], [['主體', '物', '±值', '時點'], ['主體', '物', '±值']]), '移轉': (['給方', '收方', '物', '值', '時點'], [['給方', '收方', '物', '值', '時點'], ['給方', '收方', '物', '值']]), '比較差': (['目標', '基準', '物', '差'], [['目標', '基準', '物', '差'], ['目標', '基準', '差']]), '比較倍': (['目標', '基準', '物', '倍'], [['目標', '基準', '物', '倍'], ['目標', '基準', '倍']]), '部分整體': (['整體', '部分', '物'], [['整體', '部分', '物'], ['整體', '部分']]), '比例份': (['整體', '份', '分數'], [['整體', '份', '分數']]), '每組': (['容器', '物', '每組值'], [['容器', '物', '每組值']]), '速率': (['主體', '分子單位', '值', '分母單位'], [['主體', '分子單位', '值', '分母單位'], ['分子單位', '值', '分母單位']]), '單價': (['物', '價', '每量單位'], [['物', '價', '每量單位'], ['物', '價']]), '購買': (['買方', '物', '數量', '單價'], [['買方', '物', '數量', '單價']]), '換算': (['值', '原單位', '目標單位'], [['值', '原單位', '目標單位']]), '題內單位': (['單位', '值', '基本單位'], [['單位', '值', '基本單位']]), '均分': (['整體', '份數', '物', '領取群', '所求'], [['整體', '份數', '物', '領取群', '所求'], ['整體', '份數', '物', '領取群'], ['整體', '份數', '物'], ['整體', '份數']]), '時段': (['主體', '活動', '長度', '單位'], [['主體', '活動', '長度', '單位'], ['主體', '長度', '單位']]), '週期': (['事件', '每', '次數'], [['事件', '每', '次數']]), '條件': (['如果', '則'], [['如果', '則']]), '門檻': (['值', '每滿', '得'], [['值', '每滿', '得']]), '方程': (['左式', '右式'], [['左式', '右式']]), '定義': (['新詞', '展開'], [['新詞', '展開']]), '未讀': (['原文', '理由'], [['原文', '理由'], ['原文']]), '問題': (['所求'], [['所求']]), '輸出格式': (['單位', '樣式'], [['單位', '樣式'], ['單位']]), '年齡': (['主體', '時點'], [['主體', '時點'], ['主體']]), '當': (['別人', '歲'], [['別人', '歲']]), '目標': (['主體', '物', '值'], [['主體', '物', '值']]), '進度': (['主體', '物', '值'], [['主體', '物', '值']]), '還差': (['主體', '物'], [['主體', '物']]), '月數': (['起月', '迄月'], [['起月', '迄月']]), '價值': (['主體', '物'], [['主體', '物']]), '除': (['被除', '除數'], [['被除', '除數']]), '面積': (['區域', '邊', '單位'], [['區域', '邊', '單位']]), '產出': (['主體', '單位'], [['主體', '單位']]), '分段': (['量', '[段寬…]', '[每段率…]'], [['量', '[段寬…]', '[每段率…]']]), '負': (['值'], [['值']]), '賣出': (['主體', '物', '數量', '單價'], [['主體', '物', '數量', '單價']]), '成本': (['主體', '物', '金額'], [['主體', '物', '金額'], ['主體', '金額']]), '營收': (['主體', '期間'], [['主體', '期間'], ['主體']]), '利潤': (['主體', '期間'], [['主體', '期間'], ['主體']]), '分配': (['每個', '物', '數量'], [['每個', '物', '數量']]), '子集比例': (['宇集', '特徵', '比例'], [['宇集', '特徵', '比例']]), '指代': (['主體', '物', '指稱'], [['主體', '物', '指稱'], ['主體', '物']]), '遺失': (['主體', '物', '值'], [['主體', '物', '值'], ['主體', '物']]), '意外動作': (['正常動作', '意外', '機率'], [['正常動作', '意外', '機率']]), '分支': (['前事件', '結果', '機率', '否則'], [['前事件', '結果', '機率', '否則'], ['前事件', '結果', '機率']]), '機率': (['事件', '樣式'], [['事件', '樣式'], ['事件']]), '門檻速率': (['結果', '每步量', '步長', '門檻', '方向', '輸入', '基準'], [['結果', '每步量', '步長', '門檻', '方向', '輸入', '基準'], ['結果', '每步量', '步長', '門檻', '方向', '輸入'], ['結果']]), '預設值': (['值', '前提'], [['值', '前提'], ['值']]), '事件分層': (['主體', '大動作', '子動作'], [['主體', '大動作', '子動作'], ['主體', '大動作']]), '比例': (['群', '份', '物'], [['群', '份', '物'], ['群', '份']]), '個數': (['清單'], [['清單']]), '往返': (['主體', '去程', '次數', '每'], [['主體', '去程', '次數', '每'], ['主體', '去程', '次數']]), '字母數': (['字串'], [['字串']]), '上取整': (['值'], [['值']]), '下取整': (['值'], [['值']]), '四捨五入': (['值'], [['值']])}
DEFAULT = {'時點': '—', '物': '—', '主體': '—', '活動': '—', '每量單位': '—', '理由': '—', '樣式': '數', '期間': '—'}
ARITY = {k: sorted({len(v) for v in vs}) for k, (_, vs) in PARAMS.items()}
NARY = {'加', '減', '乘', '最大', '最小'}
EN = {'數量': 'quantity', '擁有': 'have', '變化': 'change', '移轉': 'transfer', '比較差': 'differ', '比較倍': 'times', '部分整體': 'partof', '比例份': 'share', '每組': 'pergroup', '速率': 'rate', '單價': 'price', '購買': 'buy', '換算': 'convert', '題內單位': 'defunit', '均分': 'split', '時段': 'duration', '週期': 'repeat', '條件': 'if', '門檻': 'threshold', '方程': 'equation', '定義': 'define', '未讀': 'unread', '問題': 'ask', '輸出格式': 'format', '年齡': 'age', '當': 'when', '目標': 'goal', '進度': 'progress', '還差': 'shortfall', '月數': 'monthcount', '價值': 'worth', '面積': 'area', '產出': 'output', '分段': 'tiered', '加': 'add', '減': 'sub', '乘': 'mul', '除': 'div', '負': 'neg', '賣出': 'sell', '成本': 'cost', '營收': 'revenue', '利潤': 'profit', '分配': 'each', '子集比例': 'subset', '指代': 'ref', '遺失': 'lost', '意外動作': 'mishap', '分支': 'branch', '機率': 'chance', '門檻速率': 'stepping', '預設值': 'default', '事件分層': 'subevent', '比例': 'ratio', '個數': 'count', '往返': 'roundtrip', '字母數': 'letters', '上取整': 'ceil', '下取整': 'floor', '四捨五入': 'round', '最大': 'max', '最小': 'min'}
ZH = {v: k for k, v in EN.items()}
ZH['wholeallocation'] = '均分'
EN_WORD = {'？': '?', '—': '-', '起': 'start', '現在': 'now', '外': 'outside', '全部': 'all'}
ZH_WORD = {v: k for k, v in EN_WORD.items()}

def parse(text):
    lines = text if isinstance(text, (list, tuple)) else str(text).splitlines()
    out = []
    for line in lines:
        for raw in _sentences(line):
            out.append(_標源(parse_one(raw), raw))
    return out

def _標源(s, raw):
    try:
        import 說式
        if not 說式.開:
            return s
        from 說式 import 數 as _數
        return _數.標parse(s, raw)
    except ImportError:
        return s
ESC = '\\'

def _scan_quote(s, i, close):
    out, j = ('', i + 1)
    while j < len(s):
        ch = s[j]
        if ch == ESC and j + 1 < len(s):
            out += s[j + 1]
            j += 2
            continue
        if ch == close:
            return (out, j + 1)
        out += ch
        j += 1
    raise ValueError('引號沒有收尾')
QUOTE_CHARS = ',，()（）[]「」"。' + ESC

def _quote(p, en):
    if en:
        return '"' + p.replace(ESC, ESC + ESC).replace('"', ESC + '"') + '"'
    return '「' + p.replace(ESC, ESC + ESC).replace('」', ESC + '」').replace('「', ESC + '「') + '」'

def _skip_quotes(line):
    i = 0
    while i < len(line):
        ch = line[i]
        if ch in '「"':
            close = '」' if ch == '「' else '"'
            try:
                _, j = _scan_quote(line, i, close)
            except ValueError:
                j = len(line)
            i = j
            continue
        yield (i, ch)
        i += 1

def _sentences(line):
    line = line.strip()
    if not line:
        return []
    if '。' not in line:
        return [line]
    out, pos, depth, skip = ([], 0, 0, -1)
    for i, ch in _skip_quotes(line):
        if i < skip:
            continue
        if ch in '（[':
            depth += 1
        elif ch in '）]':
            depth -= 1
        elif ch == '。' and depth == 0:
            j = i + 1
            rest = line[j:].lstrip()
            j = len(line) - len(rest)
            if rest.startswith('「'):
                try:
                    _, j = _scan_quote(line, j, '」')
                except ValueError:
                    j = len(line)
                m = re.match('\\s*#\\d+', line[j:])
                if m:
                    j += m.end()
            elif rest.startswith('出處（無）'):
                j += len('出處（無）')
            out.append(line[pos:j].strip())
            pos = skip = j
    if line[pos:].strip():
        out.append(line[pos:].strip())
    return out

def _body_end(raw):
    depth, seen = (0, False)
    for i, ch in _skip_quotes(raw):
        if ch in '（(':
            depth, seen = (depth + 1, True)
        elif ch in '）)':
            depth -= 1
            if seen and depth == 0:
                return i + 1
    return len(raw)

def _style_is_en(body):
    for _, ch in _skip_quotes(body):
        if ch == '（':
            return False
        if ch == '(':
            return True
    return True

def parse_one(raw):
    raw = raw.strip()
    src = {'原文': None, '句號': None, '出處': '無'}
    k = _body_end(raw)
    body, tail = (raw[:k], raw[k:].strip())
    if tail[:1] in ('。', '.'):
        tail = tail[1:].strip()
    try:
        if tail[:1] in ('「', '"'):
            text, j = _scan_quote(tail, 0, '」' if tail[0] == '「' else '"')
            m = re.match('^\\s*(#(\\d+))?\\s*$', tail[j:])
            if not m:
                raise ValueError('出處格式')
            n = int(m.group(2)) if m.group(2) else None
            src = {'原文': text, '句號': n, '出處': '逐字' if n else '文字'}
        elif tail and (not re.match('^(出處（無）|source\\(none\\))$', tail)):
            raise ValueError(f'句尾多出：{tail[:20]}')
    except ValueError:
        body = raw
    en = _style_is_en(body)
    try:
        if en:
            body = _en_to_zh_punct(body)
        s, rest = _expr(body, en)
        if rest.strip():
            raise ValueError(f'句尾多出：{rest[:20]}')
        if not isinstance(s, dict):
            raise ValueError('不是概念句')
        bad = check(s)
        if bad:
            raise ValueError(bad)
    except ValueError as e:
        s = {'概念': '未讀', '參數': [src['原文'] or raw, f'未讀：格式（{e}）']}
    s.update(src)
    return s

def _en_to_zh_punct(t):
    out, i = ('', 0)
    while i < len(t):
        ch = t[i]
        if ch == '"':
            text, i = _scan_quote(t, i, '"')
            out += _quote(text, False)
            continue
        if ch == '(':
            out += '（'
        elif ch == ')':
            out += '）'
        elif ch == ',':
            out += '，'
            if i + 1 < len(t) and t[i + 1] == ' ':
                i += 1
        else:
            out += ch
        i += 1
    return out

def _expr(t, en):
    t = t.lstrip()
    if t.startswith('['):
        return _args(t[1:], ']', en)
    if t.startswith('「'):
        text, j = _scan_quote(t, 0, '」')
        return (text, t[j:])
    m = re.match('^([^（，\\]）\\[「]+?)（', t)
    if m:
        name = m.group(1).strip()
        if en:
            name = ZH.get(name, name)
        args, rest = _args(t[m.end():], '）', en)
        return ({'概念': name, '參數': args}, rest)
    m = re.match('^([^，\\]）]*)', t)
    v = m.group(1).strip()
    if en:
        v = ZH_WORD.get(v, v)
        if v.startswith('?') and len(v) > 1:
            v = '？' + v[1:]
    return (v, t[m.end():])

def _args(t, close, en):
    args = []
    t = t.lstrip()
    if t.startswith(close):
        return (args, t[1:])
    while True:
        v, t = _expr(t, en)
        args.append(v)
        t = t.lstrip()
        if t.startswith('，'):
            t = t[1:]
            continue
        if t.startswith(close):
            return (args, t[1:])
        raise ValueError(f'括號不對：{t[:30]}')

def check(s, path='句'):
    if isinstance(s, list):
        for x in s:
            e = check(x, path)
            if e:
                return e
        return None
    if not isinstance(s, dict):
        return None
    c, a = (s['概念'], s.get('參數', []))
    if c in NARY:
        if len(a) < 2:
            return f'{c} 至少 2 個參數，收到 {len(a)}'
    elif c in PARAMS:
        full, variants = PARAMS[c]
        hit = [v for v in variants if len(v) == len(a)]
        if not hit:
            return f'{c} 允許 {ARITY[c]} 個參數，收到 {len(a)}'
        got = dict(zip(hit[0], a))
        s['參數'] = a = [got.get(n, DEFAULT.get(n, '—')) for n in full]
        if len(hit[0]) != len(full):
            s['變種'] = len(hit[0])
    else:
        return f'不認得的概念 {c}'
    for x in a:
        e = check(x, path)
        if e:
            return e
    return None

def _val(p, en):
    if isinstance(p, dict):
        return _one(p, en)
    if isinstance(p, list):
        return '[' + (', ' if en else '，').join((_val(x, en) for x in p)) + ']'
    if p is None:
        return '-' if en else '—'
    p = str(p)
    if any((ch in p for ch in QUOTE_CHARS)) or p == '' or (en and (p in ZH_WORD or p.startswith('?'))):
        return _quote(p, en)
    if en:
        if p.startswith('？') and len(p) > 1:
            return '?' + p[1:]
        return EN_WORD.get(p, p)
    return p

def _one(s, en):
    name = EN.get(s['概念'], s['概念']) if en else s['概念']
    sep = ', ' if en else '，'
    body = sep.join((_val(x, en) for x in s.get('參數', [])))
    return f'{name}({body})' if en else f'{name}（{body}）'

def render(sentences, style='中'):
    en = style in ('英', 'en', 'english')
    out = []
    for s in sentences:
        t = _one(s, en) + ('.' if en else '。')
        src = s.get('出處')
        if src == '逐字':
            t += f" {_quote(s['原文'], True)} #{s['句號']}" if en else f"{_quote(s['原文'], False)}#{s['句號']}"
        elif src == '文字':
            t += f" {_quote(s['原文'], True)}" if en else _quote(s['原文'], False)
        else:
            t += ' source(none)' if en else '出處（無）'
        out.append(t)
    return out
