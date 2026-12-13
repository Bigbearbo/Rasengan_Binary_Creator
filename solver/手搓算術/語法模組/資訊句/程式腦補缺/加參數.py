# -*- coding: utf-8 -*-
import json
from pathlib import Path
p = Path('__internal__/團隊參數.json')
raw = p.read_bytes()
crlf = b'\r\n' in raw
d = json.loads(raw.decode('utf-8'))
新 = {'補缺_多所求_開': '#355 程式腦補缺：同一題的問題句寫兩行以上時，每次只留一行各解一次；全部同值才答。只有一行解得出時，那一行必須是加減乘除的具體算式，題目也不能問百分比。', '補缺_遺失累計_開': '#355 程式腦補缺：問遺失／賣掉總量，卻沒有遺失事件時，用『只被變化減過、沒被加過』的同主體同物帳，減少量＝第一版－最後一版。', '補缺_成本反推_開': '#355 程式腦補缺：成本（主體，物，？）金額未知時，當成一個未知數進錢帳，由起始和剩下的觀察解出（train-8：預算 200、剩 16，反推鞋子多少錢）。'}
for k, v in 新.items():
    if k not in d:
        d[k] = {'值': 0, '單位': '開關', '範圍': [0, 1], '說明': v, '出處': '；Claude 分身-#355程式腦模擬補缺', '用在哪': '語法模組/資訊句/程式腦.py'}
s = json.dumps(d, ensure_ascii=False, indent=1) + '\n'
if crlf:
    s = s.replace('\n', '\r\n')
p.write_bytes(s.encode('utf-8'))
print('ok', [k for k in 新 if k in d])
