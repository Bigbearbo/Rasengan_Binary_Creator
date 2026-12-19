# -*- coding: utf-8 -*-
import json
import os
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
import 題文正規
保留 = 量87.保留
_參 = 量87._參
全尺 = '隨機開發,尺二,開發,外池,變形卡,NIM,Orca批8,驗收半,隨機驗收'

def 題們(名):
    if 名 == 'Orca批8':
        import A1九六_量 as 量96
        return 量96.批八()
    return [x for x in 量87.題們(名) if (名, x[0]) not in 量87.排除]

def _觸發(q):
    import 拆解前處理 as 拆層
    舊 = os.environ.get('拆解層')
    os.environ['拆解層'] = '1'
    try:
        return bool(拆層.改寫(q)[1])
    finally:
        if 舊 is None:
            os.environ.pop('拆解層', None)
        else:
            os.environ['拆解層'] = 舊

def 入口題():
    t = open('__internal__/題目.txt', encoding='utf-8').read()
    out = []
    for m in re.finditer('^# (\\d+)\\. (\\S+)\\n(.*?)\\n答案: (.+?)$', t, re.M | re.S):
        out.append((m.group(1), m.group(3).strip(), m.group(4).strip()))
    return out

def er題():
    L = [json.loads(l) for l in open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    E = [json.loads(l) for l in open(_參('--er檔') or '__internal__/讀英文七八_er.jsonl', encoding='utf-8')]
    out = []
    for d in E:
        i = int(d['題號'].split('-')[1])
        out.append((d['題號'], L[i]['question'], L[i]['answer'].split('####')[-1].strip()))
    return out
_旗 = []

def _自套(ER):
    if getattr(ER, '_拆解旗', None) is not None:
        return False
    原 = ER._切句

    def 切(q):
        r = 原(q)
        if _旗 and _旗[-1] == '拆' and (os.environ.get('拆解層_句號') != '0'):
            return 題文正規.切句(' '.join(r), '句號')
        return r
    ER._切句 = 切
    return True

def _本機(q, 值, 自套):
    import 英文讀解 as ER
    import 拆解前處理 as 拆層
    舊 = os.environ.get('拆解層')
    os.environ['拆解層'] = 值
    try:
        if 自套 and 值 == '1':
            r = 拆層.兩讀(q, ER.解, _旗) or ER.解(q)
        else:
            r = ER.解(q)
        v = r.get('value') if r.get('status') == 'ok' else None
        return (v, [x for x in r.get('過程') or [] if str(x).startswith('【丟失】')], r)
    except Exception as e:
        return (None, [], {'過程': [f'例外 {type(e).__name__} {e}']})
    finally:
        if 舊 is None:
            os.environ.pop('拆解層', None)
        else:
            os.environ['拆解層'] = 舊

def _判(v, g):
    if v is None:
        return '拒'
    return '對' if 量87._同(v, g) else '錯'

def 本機():
    import 英文讀解 as ER
    自套 = _自套(ER) if '--自套' in sys.argv or getattr(ER, '_拆解旗', None) is None else False
    for 步 in (_參('--關') or '').split(','):
        if 步:
            os.environ[f'拆解層_{步}'] = '0'
    print(f'自套 {自套}', flush=True)
    for 名, L in (('入口32', 入口題()), ('er150', er題())):
        計 = Counter()
        for 號, q, g in L:
            觸 = _觸發(q)
            a, 丟a, ra = _本機(q, '0', 自套)
            b, 丟b, rb = (a, 丟a, ra) if not 觸 else _本機(q, '1', 自套)
            for 臂, v, 丟 in (('A', a, 丟a), ('B', b, 丟b)):
                計[臂, '丟句'] += len(丟)
                計[臂, '有丟題'] += bool(丟)
                計[臂, _判(v, g)] += 1
            計['觸發'] += 觸
            if 觸 and (len(丟a) != len(丟b) or a != b or '--全' in sys.argv):
                註 = next((x for x in rb.get('過程', []) if str(x).startswith('（拆解層')), '')
                print(f'  {名} {號} 標={g} A={a} B={b} 丟 {len(丟a)}→{len(丟b)}｜{註[:220]}', flush=True)
        print(f"== {名}：{len(L)} 題，觸發 {計['觸發']}")
        for 臂 in ('A', 'B'):
            print(f"  {臂}：丟失句 {計[臂, '丟句']}、有丟題 {計[臂, '有丟題']}、對/錯/拒 {計[臂, '對']}/{計[臂, '錯']}/{計[臂, '拒']}", flush=True)

def 服務():
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    出 = _參('--出') or sys.exit('要 --出')
    尺們 = (_參('--尺') or 全尺).split(',')
    B選 = {'拆解層': True}
    for 步 in (_參('--關') or '').split(','):
        if 步:
            B選[f'拆解層_{步}'] = False
    檔 = 服.連線檔()
    A = 服.遠端解(檔, None, {'拆解層': False})
    B = 服.遠端解(檔, A.規則版, B選)
    if A.程式版 != B.程式版:
        sys.exit('兩臂開跑時 code 不同，重來')
    print(f'走服務：程式 {A.程式版[:12]}／規則 {A.規則版[:12]}｜B {B選}', flush=True)
    t0 = time.time()
    計 = Counter()
    簡 = lambda j: '對' if j == '對' else '拒' if j == '拒' else '錯'
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = 題們(名)
            中 = [x for x in L if _觸發(x[1])]
            print(f'{名}：{len(L)} 題，觸發 {len(中)}（{time.time() - t0:.0f} 秒）', flush=True)
            for x in 中:
                號, q, g = (x[0], x[1], x[2])
                try:
                    ra = A(q)
                    rb = B(q)
                except Exception as e:
                    print(f'服務失敗（停手，整臂重量）最後一題 {名} {號}：{type(e).__name__} {e}', flush=True)
                    return
                if ra.get('程式版', A.程式版) != A.程式版:
                    print('code 中途變了（整臂重量）', flush=True)
                    return
                aa = ra['答'] if ra['欄'] == '主' else None
                ab = rb['答'] if rb['欄'] == '主' else None
                if 名 == 'Orca批8':
                    ja, jb = ['拒' if v is None else '對' if 量87._同(v, g) else '錯' for v in (aa, ab)]
                else:
                    ja, jb = (簡(倍._判(名, aa, g, ra['步驟'])), 簡(倍._判(名, ab, g, rb['步驟'])))
                計[名, 'A', ja] += 1
                計[名, 'B', jb] += 1
                if 名 in 保留:
                    continue
                if ja != jb:
                    print(f'  {名} {號} A={aa}({ja}) B={ab}({jb}) ｜{q[:150]}', flush=True)
                f.write(json.dumps({'尺': 名, '題號': 號, 'A': None if aa is None else str(aa), 'B': None if ab is None else str(ab), 'jA': ja, 'jB': jb, 'B過程': rb['步驟'][-3:], '題': q}, ensure_ascii=False) + '\n')
                f.flush()
    print(f'== 拆解層（程式 {A.程式版[:12]}）B={B選} ==')
    for 名 in 尺們:
        列 = []
        for 臂 in ('A', 'B'):
            c = [計[名, 臂, j] for j in ('對', '錯', '拒')]
            列.append(f'{臂} {c[0]}/{c[1]}/{c[2]}')
        print(f'{名} 觸發（對/錯/拒）：' + '｜'.join(列))
    print(f'完成 {time.time() - t0:.0f} 秒')
if __name__ == '__main__':
    if '--服務' in sys.argv:
        服務()
    else:
        本機()
