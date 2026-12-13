# -*- coding: utf-8 -*-
import json, os, re, sys, time
from fractions import Fraction
這 = os.path.dirname(os.path.abspath(__file__))
根 = os.path.dirname(這)
sys.path.insert(0, 根)
os.environ['訂正_套用'] = '0'
import 引擎
import importlib.util as _u
_s = _u.spec_from_file_location('提供_訂正', os.path.join(這, '提供_訂正.py'))
訂 = _u.module_from_spec(_s)
_s.loader.exec_module(訂)
題源 = [os.path.join(根, '造表線', '量測', 'GPT開發題.jsonl'), os.path.join(這, '訂正驗題.jsonl')]

def _題們():
    out = []
    for p in 題源:
        if not os.path.exists(p):
            continue
        for l in open(p, encoding='utf-8'):
            try:
                d = json.loads(l)
            except ValueError:
                continue
            q, a = (d.get('題目') or d.get('question'), d.get('標答') or d.get('answer'))
            if q and a is not None:
                out.append((d.get('題號', ''), q, a))
    return out

def _判(r, 標):
    if r.get('欄') != '主' or r.get('答') is None:
        return '拒'
    try:
        return '對' if Fraction(str(r['答']).replace(',', '')) == Fraction(str(標).replace(',', '').replace('$', '')) else '錯'
    except (ValueError, ZeroDivisionError):
        return '錯'

def 驗(號):
    們 = 訂.全部()
    r = next((x for x in 們 if x['號'] == 號), None)
    if not r:
        return None
    rx = re.compile(r['樣式'], re.I)
    來源句 = str((r.get('例') or [''])[0]).strip()
    題 = [(i, q, a) for i, q, a in _題們() if rx.search(q) and (not (來源句 and 來源句 in q))][:120]
    救 = 壞 = 0
    例 = []
    for i, q, a in 題:
        新 = 訂.套(q, 狀態=('候選', '驗過', '退回', '已吸收'), 只=[號])[0]
        前 = _判(引擎._解(q), a)
        後 = _判(引擎._解(新), a)
        if 前 == '拒' and 後 == '對':
            救 += 1
            例.append(('救', i))
        elif 前 == '對' and 後 != '對' or (前 == '拒' and 後 == '錯'):
            壞 += 1
            例.append(('壞', i))
    驗結果 = {'救': 救, '壞': 壞, '題數': len(題), '時': time.strftime('%m-%d %H:%M'), '例': 例[:6]}

    def _改(x):
        x['驗'] = 驗結果
        if x['狀態'] != '已吸收':
            x['狀態'] = '退回' if 壞 else '驗過' if 救 else '候選'
    return 訂.改一條(號, _改)
if __name__ == '__main__':
    號們 = sys.argv[1:] or [x['號'] for x in 訂.全部() if x['狀態'] == '候選']
    for 號 in 號們:
        r = 驗(號)
        print(號, r and r['狀態'], r and r['驗'])
