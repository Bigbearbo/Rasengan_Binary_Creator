# -*- coding: utf-8 -*-
import json
import os
import random
import sys
import time
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '英文階梯'))
import 因果模擬轉接 as TJ
import 因果模擬 as CS
import 因果模擬倉鼠 as CV
import 取題
資料 = os.path.join(HERE, '資訊句', '自動放積木', '資料', 'gsm8k_train_官方.jsonl')
出 = os.path.join(HERE, '英文階梯', '因果模擬轉接_量.json')

def 標答(a):
    s = a.split('####')[-1].strip().replace(',', '').replace('$', '')
    try:
        return F(s)
    except Exception:
        return None

def 抽(N):
    題 = [json.loads(l) for l in open(資料, encoding='utf-8') if l.strip()]
    尺 = json.load(open(os.path.join(HERE, '英文階梯', '隨機池.json'), encoding='utf-8'))
    排 = set(尺.get('驗收', [])) | {'train-373'}
    號 = [f'train-{i}' for i in range(len(題))]
    random.Random(20261207423).shuffle(號)
    選 = []
    for h in 號:
        if h in 排:
            continue
        if 取題.是保留(h):
            continue
        選.append(h)
        if len(選) >= N:
            break
    return [(h, 題[int(h.split('-')[1])]) for h in 選]

def 一題(h, d):
    r = TJ.讀(d['question'])
    主 = r['主']
    主答 = 主.get('value') if 主.get('status') == 'ok' else None
    rec = {'題號': h, '標答': str(標答(d['answer'])), '主判': 主.get('status'), '主值': None if 主答 is None else str(主答), '主拒因': 主.get('拒因'), '帳本值': None if r['主值'] is None else str(r['主值']), '未轉因': r['未轉因'], '表': r['表']}
    因答 = None
    if r['表']:
        try:
            cs = CS.模擬(r['表'])[0]
            rec['因判'], rec['因值'], rec['因拒因'] = (cs['判'], None if cs['值'] is None else str(cs['值']), cs.get('拒因'))
            rec['鏈'] = cs.get('鏈', [])
            rec['推測'] = cs.get('推測', [])
            if cs['判'] == '答' and r.get('丟失'):
                rec['因原值'] = rec['因值']
                rec['因判'], rec['因值'], rec['因拒因'] = ('拒', None, '事實表不完整（主讀法丟失句：' + r['丟失'][0][:60] + '）')
            elif cs['判'] == '答':
                因答 = F(cs['值'])
        except Exception as ex:
            rec['因判'], rec['因值'], rec['因拒因'] = ('拒', None, f'讀表 {type(ex).__name__}: {ex}')
        try:
            vm = CV.模擬VM(r['表'])[0]
            rec['VM判'], rec['VM值'] = (vm['判'], None if vm['值'] is None else str(vm['值']))
            參值 = rec.get('因原值', rec.get('因值'))
            參答 = rec.get('因判') == '答' or rec.get('因原值') is not None
            rec['VM＝參考'] = (vm['判'] == '答') == 參答 and (vm['判'] != '答' or 參值 == rec['VM值'])
            rec['VM步'] = max([x['步'] for _, _, x in vm.get('VM', [])] or [0])
            rec['VM＝詞層參考'] = all((x['參考同'] for _, _, x in vm.get('VM', [])))
        except Exception as ex:
            rec['VM判'], rec['VM值'], rec['VM＝參考'] = ('例外', f'{type(ex).__name__}: {ex}', False)
    else:
        rec['因判'], rec['因值'], rec['因拒因'] = ('未轉', None, r['未轉因'])
    if 主答 is not None and 因答 is not None:
        rec['類'] = '同答' if F(主答) == 因答 else '兩者不同'
    elif 主答 is None and 因答 is not None:
        rec['類'] = '因果模擬救回'
    elif 主答 is not None:
        rec['類'] = '因果模擬拒'
    else:
        rec['類'] = '兩者都拒'
    g = 標答(d['answer'])
    rec['主對'] = 主答 is not None and g is not None and (F(主答) == g)
    rec['因對'] = 因答 is not None and g is not None and (因答 == g)
    rec['來源'] = r.get('來源')
    rec['路由尾'] = next((str(x)[:80] for x in reversed(主.get('過程') or []) if str(x).startswith('（')), '')
    rec['過程'] = [str(x)[:200] for x in 主.get('過程') or []][:40]
    rec['對照'] = {k: v for k, v in r['對照'].items()}
    rec['主解'] = {k: str(v) for k, v in r['主解'].items() if v is not None}
    s = TJ.讀(d['question'], 停求解=True)
    rec['停解來源'], rec['停解候選'], rec['停解未轉因'] = (s.get('來源'), s.get('停解候選'), s.get('未轉因'))
    rec['停解表'] = s['表']
    rec['停解判'], rec['停解值'] = (None, None)
    if s['表']:
        try:
            cs = CS.模擬(s['表'])[0]
            rec['停解判'], rec['停解值'] = (cs['判'], None if cs['值'] is None else str(cs['值']))
            rec['停解拒因'] = cs.get('拒因')
        except Exception as ex:
            rec['停解判'], rec['停解拒因'] = ('拒', f'讀表 {type(ex).__name__}: {ex}')
    rec['停解對'] = rec['停解判'] == '答' and g is not None and (F(rec['停解值']) == g)
    return rec

def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    選 = 抽(N)
    結 = []
    t0 = time.time()
    for h, d in 選:
        結.append(一題(h, d))
        x = 結[-1]
        print(h, x['類'], '主', x['主值'], '因', x.get('因判'), x.get('因值'), '停解', x.get('停解來源'), x.get('停解判'), x.get('停解值'), '標', x['標答'], '|', (x.get('因拒因') or x.get('未轉因') or '')[:70], flush=True)
    統 = {}
    for x in 結:
        統[x['類']] = 統.get(x['類'], 0) + 1
    有表 = [x for x in 結 if x['表']]
    摘 = {'題數': len(結), '四類': 統, '有表': len(有表), '帳本是原答出處': sum((1 for x in 結 if x['主值'] is not None and x['帳本值'] == x['主值'])), '主對': sum((x['主對'] for x in 結)), '因對': sum((x['因對'] for x in 結)), '丟失句擋下': sum((1 for x in 結 if x.get('因原值') is not None)), '丟失句擋下原值對': sum((1 for x in 結 if x.get('因原值') is not None and F(x['因原值']) == F(x['標答']))), '來源': {k: sum((1 for x in 結 if x.get('來源') == k)) for k in ('主讀法帳本', 'A1關係網', 'A1單帳', 'A1關係量', 'A1期段鏈', '組成分堆')}, '落實': f"{sum((1 for x in 結 if x['主對'] and x['因對']))}/{sum((x['主對'] for x in 結))}", '四欄': {'基準答對': sum((x['主對'] for x in 結)), '事實表重算答對': sum((x['因對'] for x in 結)), '不以原答數值選表': sum((1 for x in 結 if x['因對'] and x.get('來源') in ('主讀法帳本', 'A1關係網', 'A1單帳', 'A1關係量', 'A1期段鏈', '組成分堆'))), '停求解獨立解對': sum((x['停解對'] for x in 結)), '停求解獨立解對且基準答對': sum((1 for x in 結 if x['停解對'] and x['主對']))}, '停解來源': {k: sum((1 for x in 結 if x['停解對'] and x.get('停解來源') == k)) for k in ('主讀法帳本', 'A1關係量', 'A1期段鏈', 'A1關係網', 'A1單帳', 'A1全距', '省略基準倍', '移轉接頭', '位置帳', '組成分堆')}, '停解錯': [x['題號'] for x in 結 if x.get('停解判') == '答' and (not x['停解對'])], '救回且對': sum((1 for x in 結 if x['類'] == '因果模擬救回' and x['因對'])), 'VM＝參考': f"{sum((1 for x in 有表 if x.get('VM＝參考')))}/{len(有表)}", 'VM＝詞層參考': f"{sum((1 for x in 有表 if x.get('VM＝詞層參考')))}/{len(有表)}", 'VM最多步': max([x.get('VM步', 0) for x in 有表] or [0]), '秒': round(time.time() - t0, 1)}
    print(json.dumps(摘, ensure_ascii=False))
    json.dump({'摘': 摘, '逐題': 結}, open(出, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    main()
