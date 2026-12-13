# -*- coding: utf-8 -*-
import sys, json, re, zipfile, collections
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
G = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(G), str(G / '資訊句')]
import 解析 as J
from 分層 import 轉換層 as C
話 = {'有事實沒用到': 'A fact line is not connected to the question: {0}. Either the ask(...) must use it, or it is not needed.', '解不出': 'The facts do not determine the asked quantity. Check that ask(...) refers to owners/things exactly as written in the facts.', '所求時間單位對不上': 'The question asks for a different time unit than your ask(...) computes: {0}.', '非整數答案': 'The result is not a whole number; re-check the relations (or the question may ask to round).', '問題不是剛好一個': 'There must be exactly one ask(...) line.', '有未讀句': 'A line could not be parsed; use only the listed concepts and the exact format.', '率沒有乘上量就當成量用': 'A rate (per-unit value) is used as a plain amount; multiply it by how many units.', '矛盾': 'Two facts contradict each other; use `start`/`now` or change(...) when an amount changes.'}

def 回饋(reason):
    k = re.split('[：（]', reason)[0]
    return 話.get(k, 'The program could not use this reading: ' + reason).format(reason.split('：', 1)[-1])
if __name__ == '__main__':
    回 = [json.loads(l) for l in Path(sys.argv[1]).read_text(encoding='utf-8-sig').splitlines() if l.strip()]
    res = {}
    for r in 回:
        lines = [l.strip() for l in str(r.get('answer') or '').splitlines() if re.match('\\s*[a-z_]+\\(', l)]
        ps = J.parse(lines) if lines else []
        a = C.答(ps, 開=C.寬) if ps else {'status': '拒', 'reason': '沒有可解析的行', 'value': None}
        res[r['key']] = {'行數': len(lines), 'status': a['status'], 'value': a.get('value'), 'reason': a.get('reason'), '回饋': None if a['status'] == 'ok' else 回饋(a['reason'] or '')}
    gold = json.load(zipfile.ZipFile(sys.argv[2]).open('gold.json'))
    cnt = collections.defaultdict(collections.Counter)
    for k, v in res.items():
        pid, 臂 = k.split('|')
        v['判'] = '拒' if v['status'] != 'ok' else '對' if F(v['value']) == F(str(gold[pid]).replace(',', '')) else '錯'
        v['標'] = gold[pid]
        cnt[臂][v['判']] += 1
    Path(sys.argv[3]).write_text(json.dumps({'統計': {k: dict(v) for k, v in cnt.items()}, '逐題': res}, ensure_ascii=False, indent=1), encoding='utf-8')
    print({k: dict(v) for k, v in cnt.items()})
