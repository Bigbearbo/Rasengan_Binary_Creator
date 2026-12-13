# -*- coding: utf-8 -*-
import re, sys
from pathlib import Path
sys.dont_write_bytecode = True
G = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(G), str(G / '資訊句')]
import 解析 as J
from 分層 import 部分 as P
from 分層.剩餘子類 import 求全部, _正, 交 as _交
from 分層.兩層組式 import 單數
合計說法 = '\\b(in all|in total|altogether|all together|together|combined|total|both|sum)\\b'
不是合計 = '\\b(more|less|fewer|than|left|remain|remaining|each|average|per|percent|percentage|not|rest|lose|lost|spend|spent|difference|times)\\b'
停字 = {'are', 'is', 'do', 'does', 'did', 'were', 'was', 'will', 'would', 'can', 'could', 'in', 'on', 'at', 'there', 'have', 'has', 'had', 'of', 'does', 'the', 'they', 'he', 'she', 'it', 'we', 'you', 'i', 'for', 'to', 'from', 'did'}

def _中心(名):
    w = 單數(_正(名)).split()
    return w[-1] if w else ''
常識開 = '--不要合計子類常識' not in sys.argv

def _常識鍵(行們):
    out = set()
    for l in 行們:
        s = str(l)
        if s.lstrip().startswith('參考算法(') or not ('常識' in s or '出處（無）' in s):
            continue
        try:
            for p in J.parse([s]):
                if p.get('概念') == '擁有':
                    out.add((_正(p['參數'][0]), _正(p['參數'][1])))
        except Exception:
            continue
    return out

def _引用(x, 出):
    if isinstance(x, dict):
        if x.get('概念') == '擁有':
            a = x.get('參數', [])
            出.add((_正(a[0]), _正(a[1])))
        for y in x.get('參數', []):
            _引用(y, 出)

def 解(行們):
    拒 = lambda r: {'status': '拒', 'value': None, 'reason': '合計子類：' + r, '式': ''}
    try:
        ps = J.parse([l for l in 行們 if not l.lstrip().startswith('參考算法(')])
    except Exception as e:
        return 拒(f'讀不了（{type(e).__name__}）')
    擁 = [p for p in ps if p.get('概念') == '擁有']
    問 = [p for p in ps if p.get('概念') == '問題']
    if len(問) != 1 or len(擁) < 2 or len(擁) + 1 != len(ps):
        return 拒('不是「只有擁有＋一個問題」的卡')
    句 = ' '.join(str(問[0].get('原文', '')).lower().split())
    if not re.search(合計說法, 句):
        return 拒('問句沒有合計的說法')
    if re.search(不是合計, 句):
        return 拒('問句有比較／剩下／平均之類，不是單純合計')
    m = re.search("how many ((?:[a-z'\\-]+ ){0,3}?[a-z'\\-]+?)(?= (?:" + '|'.join(停字) + ')\\b|[?,.]|$)', 句)
    if not m:
        return 拒('讀不出 how many 後面的名詞')
    名詞 = [w for w in m.group(1).split() if w not in ('total', 'more')]
    if not 名詞:
        return 拒('how many 後面沒有名詞')
    H = 單數(名詞[-1])
    try:
        表, 序 = 求全部(擁)
    except ValueError as e:
        return 拒(f"{e.args[0]} {(e.args[1] if len(e.args) > 1 else '')}")
    引 = {}
    for p in 擁:
        s = set()
        _引用(p['參數'][2], s)
        引[_正(p['參數'][0]), _正(p['參數'][1])] = s
    家 = [k for k in 序 if _中心(k[1]) == H]
    常 = _常識鍵(行們) if 常識開 else set()
    家 = [k for k in 家 if k not in 常]
    if len(家) < 2:
        return 拒(f'中心詞 {H} 的擁有不到兩筆')
    主句 = re.sub('^if [^,]*,\\s*', '', 句)
    點 = [k for k in 家 if k[0] and k[0] not in ('-', '—', '所求') and (k[0] in 主句)]
    主們 = {k[0] for k in 點}
    if 主們 and len({k[0] for k in 家}) > 1:
        家 = [k for k in 家 if k[0] in 主們]
        if len(家) < 2:
            return 拒('點名的主人只有一筆')
    物 = [單數(k[1]) for k in 家]
    for a in 物:
        if a.startswith('both '):
            return 拒('有 both，可能重疊')
        for b in 物:
            if a != b and P.同字頭(a, b) and (len({k[0] for k in 家}) == 1):
                return 拒(f'{a} 和 {b} 會重複算')
    用 = set(家)
    待 = list(家)
    while 待:
        x = 待.pop()
        for y in 引.get(x, ()):
            if y not in 用:
                用.add(y)
                待.append(y)
    沒用 = [k for k in 序 if k not in 用 and k not in 常]
    if 沒用:
        return 拒(f'有擁有沒用到：{沒用[0]}')
    v = sum((表[k] for k in 家))
    if v <= 0 or v in {表[k] for k in 序}:
        return 拒(f'答案 {v} 不是正數或是卡上現成的數')
    值 = str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'
    return _交({'status': 'ok', 'value': 值, 'reason': '', '式': ' + '.join((f'{k[1]}({k[0]})' for k in 家)), '積木': '合計子類'}, v)
