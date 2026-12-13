# -*- coding: utf-8 -*-
import sys, json, re, zipfile
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
G = HERE.parents[1]
sys.path[:0] = [str(G), str(G / '資訊句')]
import 解析 as J
from 分層 import 轉換層 as C
LINE_RE = re.compile('^(.+\\))\\.?\\s+"(.*)"\\s+#(\\d+)\\s*$')
Z = Path(sys.argv[1]) if len(sys.argv) > 1 else G.parents[2] / '視窗AI(APP)用' / '20261128_給視窗GPT_世界引擎輸入包_資訊句_校正版.zip'
來源檔 = [G / '正版卡' / '正版卡_共用.jsonl', G / '讀題統合v2_視窗Claude' / '盲寫25' / '正版卡_視窗Claude_盲寫25.jsonl']
z = zipfile.ZipFile(Z)
題庫 = {d['id']: d for d in (json.loads(l) for l in z.open('problems.jsonl'))}
gold = json.load(z.open('gold.json'))
教材, 清單, 壞行 = ({}, [], [])
for p in 來源檔:
    for x in (json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()):
        pid = x['題號']
        d = 題庫[pid]
        新卡 = []
        for l in x['卡']:
            m = LINE_RE.match(l.strip())
            if not m:
                壞行.append((pid, l[:80]))
                continue
            新卡.append([int(m.group(3)), m.group(1)])
        r = C.答(J.parse(x['卡']), 開=C.寬)
        值 = r['value'] if r['status'] == 'ok' else None
        判 = None if 值 is None else F(值) == F(str(gold[pid]).replace(',', ''))
        if 值 is not None and 判:
            教材[pid] = {'id': pid, 'q': d['question'], '句': d['sentences'], 'lines': [l if l.rstrip().endswith(tuple('0123456789')) else l for l in x['卡']], '值': 值, '來源': f"正版卡｜{x['寫卡人']}｜分層核心寬算出", '原句數': len(d['sentences'])}
        原卡 = []
        for l in d['reads']['A'].get('lines', []):
            m = LINE_RE.match(l.strip())
            if m:
                原卡.append([int(m.group(3)), m.group(1)])
        清單.append({'題號': pid, '原版本': d.get('讀來源', 'v7'), '原卡': 原卡, '新卡': 新卡, '證據': {'實驗': '正版卡（大模型直接寫整張卡）', '檔': p.name, '盲寫': bool(x.get('盲寫')), '分層核心寬': '算不出' if 值 is None else '判對' if 判 else '判錯', '變形': {'來源': '未做'}}, '誰抓到': x['寫卡人'], '狀態': '候選', '來源': '正版卡'})
(HERE / '正版卡_構式教材.json').write_text(json.dumps({'_meta': {'作者': '視窗Claude（Fable）', '日期': '2026-11-29', '說明': __doc__, '統計': {'卡': len(清單), '收進教材': len(教材)}}, '題': 教材}, ensure_ascii=False, indent=1), encoding='utf-8')
(HERE / '正版卡_校正卡清單.json').write_text(json.dumps(清單, ensure_ascii=False, indent=1), encoding='utf-8')
import collections
print('卡', len(清單), '收進構式教材', len(教材), '格式對不上的行', len(壞行), 壞行[:3])
print('校正卡清單 分層核心寬：', dict(collections.Counter((c['證據']['分層核心寬'] for c in 清單))))
