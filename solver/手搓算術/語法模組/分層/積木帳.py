# -*- coding: utf-8 -*-
import json
import os
import sys
import time
from collections import defaultdict
from fractions import Fraction as F
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(HERE)
for _p in (MOD, os.path.join(MOD, '英文階梯')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
os.environ.setdefault('英文讀解_不印缺套件', '1')
import 因果模擬轉接 as TJ
import 事實旁路 as FB
import 因果模擬 as CS
資料 = os.path.join(MOD, '資訊句', '自動放積木', '資料', 'gsm8k_train_官方.jsonl')
出 = os.path.join(HERE, '積木帳.json')

def 標答(a):
    try:
        return F(a.split('####')[-1].strip().replace(',', '').replace('$', ''))
    except Exception:
        return None

def _模組們():
    import 英文樣板_A1四十七 as A47
    import 英文樣板_A1三十六 as A36
    import 英文樣板_A1三十一 as A31
    import 英文樣板_A1四十九 as A49
    import 英文讀解_A1七七 as A77
    import 事實表移轉 as 移
    import 事實表句型 as 句
    TJ._掛A47()
    return (A47, A36, A31, A49, A77, 移, 句)

def 一題(q, 模):
    A47, A36, A31, A49, A77, 移, 句 = 模
    表們 = defaultdict(list)

    def 清():
        FB.旁路.clear()
        FB.改寫註.clear()
        getattr(A31, '事實旁路', []).clear()

    def 收(積木, 來源們, 只原題=True):
        for d in FB.旁路:
            if d['來源'] in 來源們 and (not 只原題 or TJ._正規(d['題']) == TJ._正規(q)):
                表們[積木].append(d['表'])
    呼叫 = (('關係網', lambda: A47.關係網通用(q), {'A1四十七:關係網通用'}), ('單帳流水', lambda: A47.單帳流水(q), {'A1四十七:單帳流水'}), ('期段鏈', lambda: [A36.時間軸量(q), A36.期間鏈合計(q), A36.週日均高(q)], {'A1三十六:時間軸量', 'A1三十六:期間鏈合計', 'A1三十六:週日均高'}), ('全距', lambda: A49.全距倍最低(q), {'A1四十九:全距倍最低'}), ('種類屬性', lambda: __import__('英文樣板_A1倍數表').倍數組合(q), {'A1倍數表:倍數組合'}))
    for 名, f, 源 in 呼叫:
        清()
        try:
            f()
        except Exception:
            pass
        收(名, 源)
    清()
    try:
        A31.關係量(q)
    except Exception:
        pass
    表們['關係量'] += [d['表'] for d in getattr(A31, '事實旁路', []) if TJ._正規(d['題']) == TJ._正規(q)]
    清()
    try:
        新, 用 = A77._分組(q)
        if 用:
            A47.單帳流水(新)
            表們['均分送出'] += [t for s, t in TJ._收旁(q, {'A1四十七:單帳流水'}) if t]
    except Exception:
        pass
    清()
    j = 移.判(q)
    if j['表']:
        表們['移轉庫存'].append(j['表'])
    elif j['結'] == '歧義':
        表們['移轉庫存'].append(None)
    清()
    t = 句.讀表(q)
    if t:
        表們['省略基準倍'].append(t)
    清()
    j = 移.判位置(q)
    if j['表']:
        表們['位置帳'].append(j['表'])
    清()
    t = 句.讀種類表(q)
    if t:
        表們['種類改變'].append(t)
    清()
    t = 句.讀同工表(q)
    if t:
        表們['同工同酬'].append(t)
    return 表們

def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else None
    題們 = [json.loads(l) for l in open(資料, encoding='utf-8') if l.strip()]
    if N:
        題們 = 題們[:N]
    模 = _模組們()
    TJ._停[0] = True
    帳 = defaultdict(lambda: {'觸發': 0, '解對': 0, '答錯': 0, '擋下': 0, '未定': 0, '解對例': [], '答錯例': [], '擋下例': []})
    守 = {'可數不可切→整數 擋下': 0, '可切→允許分數 放行（答出分數）': 0, '不可數沒寫單位 擋下': 0}
    守例 = defaultdict(list)
    t0 = time.time()
    for i, d in enumerate(題們):
        h, q, g = (f'train-{i}', d['question'], 標答(d['answer']))
        try:
            表們 = 一題(q, 模)
        except Exception:
            continue
        for 積木, 表們1 in 表們.items():
            if not 表們1:
                continue
            b = 帳[積木]
            b['觸發'] += 1
            判們 = []
            for 表 in dict.fromkeys(表們1):
                if 表 is None:
                    判們.append(('拒', None, '歧義'))
                    continue
                try:
                    r = CS.模擬(表)[0]
                except Exception as ex:
                    判們.append(('拒', None, f'讀表 {type(ex).__name__}'))
                    continue
                判們.append((r['判'], r['值'], r.get('拒因') or ''))
                因 = r.get('拒因') or ''
                if '【常識預設：名詞屬性】' in 因:
                    k = '不可數沒寫單位 擋下' if '不可數' in 因 else '可數不可切→整數 擋下'
                    守[k] += 1
                    守例[k].append(h)
                elif r['判'] == '答' and r['值'].denominator != 1:
                    名們 = CS.讀表(表)['名們']
                    if any(({'常識標', '可分', '可數'} <= e['標'] for e in 名們.values())):
                        守['可切→允許分數 放行（答出分數）'] += 1
                        守例['可切→允許分數 放行（答出分數）'].append(h)
            值們 = list(dict.fromkeys((v for j, v, _ in 判們 if j == '答')))
            if len(值們) == 1:
                if g is not None and 值們[0] == g:
                    b['解對'] += 1
                    b['解對例'].append(h)
                else:
                    b['答錯'] += 1
                    b['答錯例'].append(f'{h} 答 {值們[0]} 標 {g}')
            elif len(值們) > 1:
                b['未定'] += 1
            elif any((j == '拒' for j, _, _ in 判們)):
                b['擋下'] += 1
                b['擋下例'].append(f"{h} {next((c for j, _, c in 判們 if j == '拒'))[:60]}")
            else:
                b['未定'] += 1
        if (i + 1) % 500 == 0:
            print(f'{i + 1} 題 {time.time() - t0:.0f} 秒｜' + '；'.join((f"{k} {v['觸發']}/{v['解對']}" for k, v in 帳.items())), flush=True)
    out = {'說明': __doc__.strip().splitlines()[0], '題數': len(題們), '秒': round(time.time() - t0), '口徑': '函式級、停求解、參考版因果模擬；解對＝表獨立解出＝標答；答錯＝表答了≠標答；擋下＝模擬守門拒（含移轉庫存的庫存矛盾、歧義）', '積木': {k: {**{x: v[x] for x in ('觸發', '解對', '答錯', '擋下', '未定')}, '解對例': v['解對例'][:8], '答錯例': v['答錯例'][:10], '擋下例': v['擋下例'][:10]} for k, v in 帳.items()}, '名詞屬性守門': 守, '名詞屬性守門例': {k: v[:10] for k, v in 守例.items()}}
    json.dump(out, open(出, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: {x: v[x] for x in ('觸發', '解對', '答錯', '擋下')} for k, v in out['積木'].items()}, ensure_ascii=False))
    print(json.dumps(守, ensure_ascii=False))
if __name__ == '__main__':
    main()
