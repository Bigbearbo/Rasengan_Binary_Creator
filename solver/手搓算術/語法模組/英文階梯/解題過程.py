# -*- coding: utf-8 -*-
import re

def _短句(行):
    m = re.match('^\\s*(?:\\d+\\.\\s*)?(.*?)\\.\\s+"(.*)"\\s+#(\\d+)\\s*$', 行)
    return (m.group(1), m.group(2), int(m.group(3))) if m else (行, '', 0)

def _時點(事實):
    m = re.search(',\\s*(start|now|end|-)\\)$', 事實)
    return {'start': '起點', 'now': '現在', 'end': '結尾', '-': '下一個時間點'}.get(m.group(1), '') if m else ''

def 一題(號, q, 標, M, K):
    out = [f'{號}\u3000標答 {標}', f'【原句】{q}']
    try:
        r = M.讀(q)
    except Exception as e:
        r = {'lines': [], '拒因': f'例外 {type(e).__name__}'}
    lines = r.get('lines') or []
    事 = [_短句(x) for x in lines if not re.match('\\s*(?:\\d+\\.\\s*)?ask\\(', x)]
    問 = [_短句(x) for x in lines if re.match('\\s*(?:\\d+\\.\\s*)?ask\\(', x)]
    out.append('【事件時間軸】（時點｜事實｜原句）')
    if not 事:
        out.append('  （沒讀出任何事實：' + str(r.get('拒因')) + '）')
    有動 = False
    未知 = False
    for i, (f, s, n) in enumerate(事, 1):
        t = _時點(f)
        if re.match('(?:transfer|change)\\(', f):
            有動 = True
        if '?' in f:
            未知 = True
        out.append(f'  {i}. [{t}] {f}\u3000←「{s}」')
    out.append('【所求】' + (問[0][0] if 問 else str(r.get('ask') or '（問句沒讀出）')))
    if 未知:
        out.append('【未知量等式】事件行量欄 ? ＝命名未知 a；所求 a ＝ 現在量 − 起點量（起點 ± a ＝ 現在）')
    a = K.主線(q)
    答 = a['value'] if a['status'] == 'ok' else None
    if a.get('過程'):
        out.append('【英文讀解：短句與變數、等式】')
        out += ['  ' + x for x in a['過程']]
    路 = '模擬（有事件：帳本）' if 有動 else '直接算（事實→方程）'
    if str(a.get('路由', '')).startswith('英文讀解'):
        路 = '英文讀解（短句＋命名變數＋等式，解方程）'
    out.append(f"【路】{路}\u3000【走的路由】{a.get('路由')}")
    if 答 is None:
        out.append(f"【答】拒答（{r.get('拒因') or a.get('路由')}）\u3000【判】拒")
    else:
        try:
            from fractions import Fraction
            對 = Fraction(str(答)) == Fraction(str(標).replace(',', ''))
        except Exception:
            對 = str(答) == str(標)
        out.append(f"【答】{答}\u3000【判】{('對' if 對 else '錯 ★')}")
    return ('\n'.join(out), None if 答 is None else 對)

def 寫出(題們, 路徑, 標頭, M, K):
    import collections
    c = collections.Counter()
    塊 = []
    for 號, q, 標 in 題們:
        t, ok = 一題(號, q, 標, M, K)
        c['拒' if ok is None else '對' if ok else '錯'] += 1
        塊.append(t)
    with open(路徑, 'w', encoding='utf-8') as f:
        f.write(標頭 + f'\n成績：{dict(c)}\n' + '=' * 70 + '\n' + '\n\n'.join(塊) + '\n')
    return dict(c)
