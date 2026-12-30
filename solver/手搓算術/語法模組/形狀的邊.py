# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
import 詞形
from 讀者寫行 import 一句
_表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
_形 = sorted(((w, 形) for 形, 們 in _表['形狀'].items() for w in 們), key=lambda x: -len(x[0]))
形狀們 = tuple(_表['形狀'])
_邊 = {w: 邊 for 邊, 們 in _表['哪一邊'].items() for w in 們}

def _是邊(w: str) -> str:
    return _邊.get(w) or _邊.get(詞形.幹(w) or w) or _邊.get(w[:-1] if w.endswith('s') else w, '')

def 是形狀(全名: str) -> str:
    return next((形 for w, 形 in _形 if 全名.lower().endswith(w)), '')
_兩邊 = re.compile('^(?P<兩>[Tt]wo)(?: of (?:its|the))? sides(?: of (?P<冠>the|a|an) (?P<主>[a-z ]*(?:triangle|quadrilateral)))? (?:are|measure|have lengths of) (?P<一>\\S+)(?P<單一> [a-z]+)? and (?P<二>\\S+)(?P<單二> [a-z]+)?(?: long| in length)?\\.?$')

def 說兩邊(句: str) -> list[str]:
    if not (m := _兩邊.match(句)):
        return []
    筆 = 一句(句, '幾何量')
    數 = {d.位: d for d in 筆.數 if d.值 is not None}
    if {*數} != {m.start('兩'), m.start('一'), m.start('二')} or not m['單二'] or (m['單一'] and m['單一'] != m['單二']):
        return []
    單 = 筆.名(m.start('單二') + 1, m.end('單二'))
    誰 = 筆.名(*m.span('主')) if m['主'] else 筆.空('東西')
    for 組 in ('一', '二'):
        筆.寫('尺寸', 誰, '邊', 單.字, 數[m.start(組)], 角色='尺寸', 依=(數[m.start('兩')], 單) if 組 == '一' else (單,))
    import 幾何寫行
    return 幾何寫行._交代(筆)

def 讀(句: str) -> list[str]:
    import 東西多大
    低 = 句.lower()
    形 = next(((m, 哪) for w, 哪 in _形 if (m := re.search(f'\\b{re.escape(w)}\\b', 低))), None)
    if not 形 and (m := re.search('\\b(?:rectangle|rectangular [a-z]+)\\b', 低)) and re.search('\\bsides?\\b', 低):
        形 = (m, '長方形')
    邊們 = {_是邊(w) for w in re.findall('[a-z]+', 低)}
    if not (形 or 邊們 & {*_表['不用說形狀']} or ('底' in 邊們 and re.search('\\bits\\b', 低))):
        return []
    筆 = 一句(句, '幾何量')
    形位 = set(range(*形[0].span())) if 形 else set()
    數 = {d.位: d for d in 筆.數 if d.值 is not None and d.字.lower() not in ('one', 'two')}
    寫, 看過, 現, 先, 另, p = ([], [], None, None, False, 0)
    while p < len(句):
        if p in 形位:
            p = max(形位) + 1
            continue
        if p in 數:
            d = 數[p]
            量 = 東西多大._量(筆, d)
            p = 量[2] if 量 else p + len(d.字)
            if 現 is None:
                if 先 is not None:
                    return []
                先 = (d, 量)
            else:
                寫.append((現, 另, d, 量))
                另 = False
            continue
        m = re.match('[A-Za-z]+(?:-[A-Za-z]+)*', 句[p:])
        if not m:
            if 句[p] not in ' ,.':
                return []
            p += 1
            continue
        w = m[0].lower()
        邊 = _是邊(w)
        if 形 and 形[1] == '等腰三角' and (邊 == '股' or w in ('side', 'sides')):
            邊 = '腰'
        elif 形 and 形[1] == '長方形' and (w in ('side', 'sides')):
            邊 = '邊對'
        if 邊:
            看過.append(('哪一邊', p, p + len(w)))
            if 先 is not None:
                寫.append((邊, 另, *先))
                先, 另 = (None, False)
            現 = 邊
        elif w in _表['另一個']:
            另 = True
            看過.append(('另一個', p, p + len(w)))
        elif w in _表['看過']:
            看過.append(('尺寸的說法', p, p + len(w)))
        else:
            return []
        p += len(m[0])
    if 先 is not None or not 寫 or {d.位 for _, _, d, _ in 寫} != set(數):
        return []
    if any((b == '邊對' for b, *_ in 寫)) and sum((1 for b, *_ in 寫 if b == '邊對')) != 2:
        return []
    if not 形 and (代 := re.search('(?i)\\b(it|its)\\b', 句)):
        主 = 筆.空('東西', 代.start(), 代[0])
    else:
        主 = 筆.名(*形[0].span()) if 形 else 筆.空('東西')
    哪個, 過 = (tuple((d for d in 筆.數 if d.位 not in 數)), {})
    for 邊, 是另, d, 量 in 寫:
        名們 = _表['梯形的底'] if 形 and 形[1] == '梯形' and (邊 == '底') else _表['兩個'].get(邊, [邊])
        k = 過.get(邊, 0) + (1 if 是另 and (not 過.get(邊)) else 0)
        if k >= len(名們) or (量 and 量[1] != {'面積': 2}.get(邊, 1)):
            return []
        單 = 量[0] if 量 else None
        if 單 is None and d.值 != 'x':
            return []
        筆.寫('尺寸', 主, 名們[k], 單.字.replace(' ', '_').replace('-', '_') if 單 else '沒寫', d, 角色='尺寸', 依=(*((單,) if 單 else ()), *(哪個 if not 過 else ())))
        過[邊] = k + 1
    for x in 看過:
        筆.用到(*x)
    return 筆.行們
