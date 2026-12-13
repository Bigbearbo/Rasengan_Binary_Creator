# -*- coding: utf-8 -*-
import collections
import json
import os
import re
import sys
import time
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
出檔 = os.path.join(HERE, '雙解題器_盤點.jsonl')
G1目錄 = os.environ.get('G1_A86_目錄') or '__internal__/g1a86'

def 題們(集):
    if 集 == 'gpt':
        for l in open(os.path.join(HERE, '造表線', '量測', 'GPT開發題.jsonl'), encoding='utf-8'):
            if l.strip():
                d = json.loads(l)
                yield (d['題號'], d['題目'], d['標答'])
    else:
        全 = [json.loads(l) for l in open(os.path.join(HERE, '資訊句', '自動放積木', '資料', 'gsm8k_train_官方.jsonl'), encoding='utf-8') if l.strip()]
        for l in open(os.path.join(HERE, '造表線', '量測', '掛接對照_gsm.jsonl'), encoding='utf-8'):
            if l.strip():
                d = json.loads(l)
                yield (d['題號'], 全[int(d['題號'].split('-')[1])]['question'], d['金'])

def 數(x):
    if x is None:
        return None
    s = str(x).replace(',', '').replace('$', '').strip()
    m = re.fullmatch('(-?\\d+)\\s+(\\d+)/(\\d+)', s)
    try:
        return Fraction(int(m.group(1))) + Fraction(int(m.group(2)), int(m.group(3))) if m else Fraction(s)
    except (ValueError, ZeroDivisionError):
        return None

def 跑(集們):
    os.environ['G1事件橋'] = '0'
    os.environ['G1_A86_目錄'] = G1目錄
    sys.path.insert(0, HERE)
    import 引擎
    import G1引擎接線 as G1
    做 = set()
    if os.path.exists(出檔):
        做 = {(json.loads(l)['集'], json.loads(l)['題號']) for l in open(出檔, encoding='utf-8') if l.strip()}
    f = open(出檔, 'a', encoding='utf-8')
    for 集 in 集們:
        for k, q, 金 in 題們(集):
            if (集, k) in 做:
                continue
            q = re.sub('\\s+', ' ', q).strip()
            t = time.time()
            try:
                r = 引擎.解(q, 取讀解=True)
                主欄, 主答, 主路 = (r.get('欄'), r.get('答'), r.get('路'))
                收據 = r.get('讀解') or {}
            except Exception as e:
                主欄, 主答, 主路, 收據 = ('例外', None, repr(e)[:80], {})
            t1 = time.time()
            b = G1.候選(q, 收據)
            f.write(json.dumps({'集': 集, '題號': k, '金': str(金), '主欄': 主欄, '主答': None if 主答 is None else str(主答), '主路': 主路, 'G1': b.get('status'), 'G1答': b.get('value'), 'G1因': (b.get('reason') or '')[:120], 'G1讀法': b.get('讀法'), '秒主': round(t1 - t, 2), '秒G1': round(time.time() - t1, 2)}, ensure_ascii=False) + '\n')
            f.flush()
    f.close()

def 表():
    R = [json.loads(l) for l in open(出檔, encoding='utf-8') if l.strip()]
    for 集 in ('gpt', 'gsm', None):
        L = [x for x in R if 集 is None or x['集'] == 集]
        c = collections.Counter()
        不一例, 單例 = ([], [])
        G1因 = collections.Counter()
        for x in L:
            金 = 數(x['金'])
            主 = 數(x['主答']) if x['主欄'] == '主' else None
            g = 數(x['G1答']) if x['G1'] == 'ok' else None
            主對 = 主 is not None and 主 == 金
            g對 = g is not None and g == 金
            c['題'] += 1
            c['主答'] += 主 is not None
            c['主對'] += 主對
            c['G1答'] += g is not None
            c['G1對'] += g對
            if g is None:
                G1因[re.sub('\\d+', 'N', x['G1因'])[:40]] += 1
            if 主 is not None and g is not None:
                c['重疊'] += 1
                if 主 == g:
                    c['重疊同值'] += 1
                    c['重疊同值且錯'] += not 主對
                else:
                    c['重疊不一致'] += 1
                    c['不一致·主對G1錯'] += 主對 and (not g對)
                    c['不一致·G1對主錯'] += g對 and (not 主對)
                    c['不一致·兩錯'] += not 主對 and (not g對)
                    不一例.append(x)
            elif g is not None:
                c['只G1'] += 1
                c['只G1·對'] += g對
                c['只G1·錯'] += not g對
                單例.append(x)
        print(f"== {集 or '合計'}：{dict(c)}")
        if 集 is None:
            print('G1 拒因前 8：', G1因.most_common(8))
            for x in 不一例[:5]:
                print('  不一致', x['集'], x['題號'], '主', x['主答'], 'G1', x['G1答'], '金', x['金'])
            for x in 單例[:10]:
                print('  只G1', x['集'], x['題號'], 'G1', x['G1答'], '金', x['金'], '主欄', x['主欄'])
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '跑':
        集們 = ['gpt', 'gsm']
        if '--集' in sys.argv:
            集們 = sys.argv[sys.argv.index('--集') + 1].split(',')
        sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', '團隊系統')))
        import 排程守門
        排程守門.守門('雙解題器線長', '#351 G1 盤點 GPT2641＋GSM1120', mb=900, 分=90, 最多等分=240)
        跑(集們)
    表()
