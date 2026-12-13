# -*- coding: utf-8 -*-
import json
import os
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import A1八七_量 as 量87
保留 = 量87.保留
排除 = 量87.排除
_參 = 量87._參
全尺 = '隨機開發,尺二,開發,外池,變形卡,NIM,Orca批8,驗收半,隨機驗收'
_代RE = re.compile('\\b(?:he|she|him|her)\\b', re.I)
人名臂 = '--人名統一' in sys.argv
長尾檔 = HERE / ('代名詞長尾_人名統一.jsonl' if 人名臂 else '代名詞長尾.jsonl')
差異檔 = HERE / ('代名統一_差異_人名統一.jsonl' if 人名臂 else '代名統一_差異.jsonl')

def _觸發(q):
    return bool(_代RE.search(q))

class _臂:

    def __init__(s, 值):
        s.值 = 值
        s.名們 = ('代名統一', '人名統一') if 人名臂 else ('代名統一',)

    def __enter__(s):
        s.舊 = {n: os.environ.get(n) for n in s.名們}
        for n in s.名們:
            os.environ[n] = s.值

    def __exit__(s, *a):
        for n, v in s.舊.items():
            if v is None:
                os.environ.pop(n, None)
            else:
                os.environ[n] = v

def 比拆解(q):
    import 拆解前處理 as 拆
    拆._強制[0] = True
    with _臂('0'):
        a = 拆.拆(q)
    with _臂('1'):
        b = 拆.拆(q)
    return (a, b)

def 比代指段(q):
    import 英文讀解_代指段 as D
    句們 = D._切句(q)
    with _臂('0'):
        人們0 = D._人名們(q)
    with _臂('1'):
        人們 = D._人名們(q)
    見過, 見過0, 鎖, 異, 爭 = ([], [], {}, [], [])
    import 句子成分 as 成
    for 句 in 句們:
        with _臂('0'):
            a = D._主詞(句, 人們0, 見過0)
        with _臂('1'):
            b = D._主詞(句, 人們, 見過, 鎖)
        for p in re.findall('\\b([A-Z][a-z]{2,})\\b', 句):
            if p in 人們0 and p not in 見過0:
                見過0.append(p)
        m = re.match('\\s*(?:(?:Then|Later|Next|Now|After that|Afterwards|Finally|Also|So|But|And|However),?\\s+)?(he|she|He|She)\\b', re.split('\\b(?:has|had|have|is|was|are|were|spends?|spent|gets?|got|earns?|earned|buys?|bought|gives?|gave|pays?|paid|receives?|received|saves?|saved|wins?|won|decides?|decided|wants?|wanted|uses?|used|makes?|made|puts?|invests?|invested)\\b', 句, 1)[0])
        if m and b is None:
            r = 成.代名鎖定(m.group(1), 見過, D._性別, dict(鎖))
            if r['爭議']:
                爭.append({'代': m.group(1), '候選': r['候選'], '句': 句})
        if a != b:
            異.append({'句': 句, '舊': a, '新': b})
        for p in re.findall('\\b([A-Z][a-z]{2,})\\b', 句):
            if p in 人們 and p not in 見過:
                見過.append(p)
    return (異, 爭)
_影 = {'異': [], '爭': []}

def _裝影子():
    import copy
    import 英文讀解 as ER
    if getattr(ER, '_代名影子裝', False):
        return ER
    原主 = ER._主

    def 影主(w, s, 句首=True, 排除=None):
        k = (s or '').strip().lower()
        k = re.sub('^(?:the|a|an) ', '', k)
        if k not in ('he', 'she', 'him', 'her'):
            return 原主(w, s, 句首, 排除)
        存 = {n: copy.copy(getattr(w, n)) for n in ('代名鎖', '提及', '過程', '已見人', '代名爭議', '性', '性弱') if hasattr(w, n)}
        with _臂('1'):
            try:
                新, 新拒 = (原主(w, s, 句首, 排除), None)
            except ER.拒 as e:
                新, 新拒 = (None, str(e))
            新爭 = getattr(w, '代名爭議', [])[len(存.get('代名爭議', [])):]
        for n in ('代名鎖', '提及', '過程', '已見人', '代名爭議', '性', '性弱'):
            if n in 存:
                setattr(w, n, 存[n])
            elif hasattr(w, n):
                delattr(w, n)
        with _臂('0'):
            try:
                舊, 舊拒 = (原主(w, s, 句首, 排除), None)
            except ER.拒 as e:
                舊, 舊拒 = (None, str(e))
        if 新爭:
            _影['爭'].extend((dict(x, 舊=舊) for x in 新爭))
        if (新, bool(新拒)) != (舊, bool(舊拒)):
            _影['異'].append({'代': k, '舊': 舊 if 舊拒 is None else '拒', '新': 新 if 新拒 is None else '拒：' + 新拒[:80]})
        if 舊拒 is not None:
            raise ER.拒(舊拒)
        return 舊
    ER._主 = 影主
    ER._代名影子裝 = True
    return ER

def 比讀解(q):
    ER = _裝影子()
    _影['異'], _影['爭'] = ([], [])
    with _臂('0'):
        try:
            ER.解(q)
        except Exception:
            pass
    return (list(_影['異']), list(_影['爭']))

def 函式():
    L = [json.loads(l) for l in open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    前 = int(_參('--前', '0') or 0)
    批 = _參('--批')
    起, 迄 = (0, len(L))
    if 前:
        迄 = 前
    if 批 is not None:
        起, 迄 = (int(批) * 1000, min(len(L), int(批) * 1000 + 1000))
    尾檔, 差檔 = (長尾檔, 差異檔) if 批 is None else (長尾檔.with_name(長尾檔.stem + f'_批{批}.jsonl'), 差異檔.with_name(差異檔.stem + f'_批{批}.jsonl'))
    計 = Counter()
    t0 = time.time()
    with open(尾檔, 'w', encoding='utf-8') as 尾, open(差檔, 'w', encoding='utf-8') as 差:
        for i, d in enumerate(L):
            if not 起 <= i < 迄:
                continue
            q = d['question']
            號 = f'train-{i}'
            if not _觸發(q):
                continue
            計['觸發'] += 1
            a, b = 比拆解(q)
            if a != b:
                計['拆解異'] += 1
                差.write(json.dumps({'題號': 號, '處': '拆解前處理.鎖代名', '舊': a, '新': b, '題': q}, ensure_ascii=False) + '\n')
            異, 爭 = 比代指段(q)
            if 異:
                計['代指段異'] += 1
                差.write(json.dumps({'題號': 號, '處': '代指段._主詞', '異': 異, '題': q}, ensure_ascii=False) + '\n')
            if 爭:
                計['代指段爭'] += 1
                for x in 爭:
                    尾.write(json.dumps({'題號': 號, '處': '代指段._主詞', **x, '題': q}, ensure_ascii=False) + '\n')
            異2, 爭2 = 比讀解(q)
            if 異2:
                計['讀解異'] += 1
                差.write(json.dumps({'題號': 號, '處': '英文讀解._主', '異': 異2, '題': q}, ensure_ascii=False) + '\n')
            if 爭2:
                計['讀解爭'] += 1
                for x in 爭2:
                    尾.write(json.dumps({'題號': 號, '處': '英文讀解._主', **x, '題': q}, ensure_ascii=False, default=str) + '\n')
            if a != b or 異 or 異2:
                計['任一異'] += 1
            if 爭 or 爭2:
                計['任一爭'] += 1
            if i % 500 == 0:
                print(f'  {i}/{len(L)} {dict(計)}（{time.time() - t0:.0f} 秒）', flush=True)
                差.flush()
                尾.flush()
    print(f'== 代名統一 函式級（GSM8K train 第 {起}～{迄 - 1} 題，{time.time() - t0:.0f} 秒）==')
    for k in ('觸發', '拆解異', '代指段異', '代指段爭', '讀解異', '讀解爭', '任一異', '任一爭'):
        print(f'{k}：{計[k]}')
    print('差異清單：', 差檔)
    print('長尾帳：', 尾檔)

def 併批():
    for 檔 in (長尾檔, 差異檔):
        批們 = sorted(檔.parent.glob(檔.stem + '_批*.jsonl'), key=lambda p: int(p.stem.rsplit('_批', 1)[1]))
        行 = [l for p in 批們 for l in open(p, encoding='utf-8') if l.strip()]
        open(檔, 'w', encoding='utf-8').writelines(行)
        print(f"{檔.name}：{len(批們)} 批、{len(行)} 行、{len({json.loads(l)['題號'] for l in 行})} 題")

def 題們(名):
    if 名 == 'Orca批8':
        import A1九六_量 as 量96
        return 量96.批八()
    return [x for x in 量87.題們(名) if (名, x[0]) not in 排除]

def 服務():
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    出 = _參('--出') or sys.exit('要 --出')
    抽 = int(_參('--抽', '5'))
    尺們 = (_參('--尺') or 全尺).split(',')
    檔 = 服.連線檔()
    選A, 選B = ({'代名統一': False}, {'代名統一': True})
    if 人名臂:
        選A['人名統一'], 選B['人名統一'] = (False, True)
    A = 服.遠端解(檔, None, 選A)
    B = 服.遠端解(檔, A.規則版, 選B)
    if A.程式版 != B.程式版:
        sys.exit('兩臂開跑時 code 不同，重來')
    print(f'走服務：程式 {A.程式版[:12]}／規則 {A.規則版[:12]}', flush=True)
    t0 = time.time()
    計 = Counter()
    簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
    rnd = random.Random(423)
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = 題們(名)
            中 = [x for x in L if _觸發(x[1])]
            非 = [x for x in L if x not in 中]
            對照 = rnd.sample(非, min(抽, len(非))) if 名 not in 保留 else []
            print(f'{名}：{len(L)} 題，觸發 {len(中)}，對照 {len(對照)}（{time.time() - t0:.0f} 秒）', flush=True)
            for 類, 群 in (('觸發', 中), ('對照', 對照)):
                for x in 群:
                    號, q, g = (x[0], x[1], x[2])
                    try:
                        ra = A(q)
                        rb = B(q)
                    except Exception as e:
                        print(f'服務失敗（停手，整臂重量）最後一題 {名} {號}：{type(e).__name__} {e}', flush=True)
                        return
                    aa = ra['答'] if ra['欄'] == '主' else None
                    ab = rb['答'] if rb['欄'] == '主' else None
                    if 名 == 'Orca批8':
                        ja, jb = ['拒' if v is None else '對' if 量87._同(v, g) else '錯' for v in (aa, ab)]
                    else:
                        ja, jb = (簡(倍._判(名, aa, g, ra['步驟'])), 簡(倍._判(名, ab, g, rb['步驟'])))
                    計[名, 類, 'A', ja] += 1
                    計[名, 類, 'B', jb] += 1
                    if 名 in 保留:
                        continue
                    if ja != jb:
                        print(f'  {名} {類} {號} A={aa}({ja}) B={ab}({jb}) ｜{q[:150]}', flush=True)
                    f.write(json.dumps({'尺': 名, '類': 類, '題號': 號, 'A': None if aa is None else str(aa), 'B': None if ab is None else str(ab), 'jA': ja, 'jB': jb, 'B過程': rb['步驟'][:6], '題': q}, ensure_ascii=False) + '\n')
                    f.flush()
    print(f'== 代名統一（程式 {A.程式版[:12]}）==')
    for 名 in 尺們:
        for 類 in ('觸發', '對照'):
            列 = []
            for 臂 in ('A', 'B'):
                c = [計[名, 類, 臂, j] for j in ('對', '錯', '拒')]
                if sum(c):
                    列.append(f'{臂} {c[0]}/{c[1]}/{c[2]}')
            if 列:
                print(f'{名} {類}（對/錯/拒）：' + '｜'.join(列))
    print(f'完成 {time.time() - t0:.0f} 秒')
if __name__ == '__main__':
    if '--服務' in sys.argv:
        服務()
    elif '--併批' in sys.argv:
        併批()
    else:
        函式()
