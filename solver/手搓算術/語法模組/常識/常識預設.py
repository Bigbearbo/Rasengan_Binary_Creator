# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path as _語法模組路
import sys as _語法模組sys
if str(_語法模組路(__file__).resolve().parents[1]) not in _語法模組sys.path:
    _語法模組sys.path.append(str(_語法模組路(__file__).resolve().parents[1]))
import 題文正規
import sys
from fractions import Fraction
from pathlib import Path
_檔 = Path(__file__).resolve().parent / '常識預設.json'
_快 = {}

def _資料():
    if 'd' not in _快:
        try:
            _快['d'] = json.loads(_檔.read_text(encoding='utf-8'))
        except Exception:
            _快['d'] = {}
    return _快['d']

def 預設(鍵):
    return _資料().get('預設', {}).get(鍵)

def 關係(名):
    return _資料().get('關係', {}).get(名)

def 詞常識(鍵):
    e = _資料().get('詞常識', {}).get(鍵)
    return e if isinstance(e, dict) else None

def 套用(題目):
    out = []
    for 鍵, e in _資料().get('預設', {}).items():
        式 = e.get('線索式')
        if 式 and re.search(式, 題目, flags=re.I):
            out.append((鍵, e))
    return out

def _集合():
    if 'S' not in _快:
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from 常識 import 集合 as S
        _快['S'] = S
    return _快['S']

def 屬性預設(物, 名):
    S = _集合()
    r = S.屬性(物, 名)
    b = None
    if r.get('種') == '答' and re.search('屬於 \\S+ person ', r.get('句', '')):
        e0 = _資料().get('屬性預設', {}).get(名)
        b = S.屬於(物, e0['類']) if e0 else None
        if b and (b.get('值') == 1 or b.get('種') == '疑'):
            r = {'種': '缺'}
    if r.get('種') == '答' and r.get('值') is not None:
        return (Fraction(r['值']), r.get('句', ''))
    e = _資料().get('屬性預設', {}).get(名)
    if not e:
        return None
    b = b or S.屬於(物, e['類'])
    if b.get('種') == '疑' and re.search('候選[^)]*動物', b.get('句', '')):
        b = dict(b, 種='答', 值=1)
    if b.get('種') == '答' and b.get('值') == 1:
        return (Fraction(e['值']), f"【推測：{名}預設】【常識預設：{e['類']} 的{名} {e['值']}】{b.get('句', '')}")
    return None

def 裸數單位(數, 後字=''):
    e = 預設('裸數單位') or {}
    表 = e.get('量詞', {})
    w = (後字 or '').strip().lower()
    if w in 表:
        n = 表[w]
        return (w, None if n is None else Fraction(n), f'{數} {w}：量詞' + (f' 每 {w} {n} 件' if n is not None else '，每單位幾件要題目給'))
    return (None, Fraction(1), f'【常識預設：裸數單位】{數} 掛在所屬名詞本身、單位＝個體（不繼承前文量詞）')

def 名詞屬性(名詞):
    表 = (_資料().get('屬性預設', {}).get('名詞屬性') or {}).get('表', {})
    w = (名詞 or '').strip().lower()
    w = w.split()[-1] if w else w
    for k in (w, w[:-1] if w.endswith('s') else w, w[:-2] if w.endswith('es') else w):
        if k in 表:
            e = 表[k]
            return {'可數': bool(e[0]), '可切': bool(e[1]), '基本單位詞': e[2], '切開後': e[3] if len(e) > 3 else None}
    return {'未知': True}

def 可切判定(名詞, 題文=''):
    import re
    區 = _資料().get('屬性預設', {}).get('可切條件') or {}
    w = (名詞 or '').strip().lower()
    w = w.split()[-1] if w else w
    候 = [k for k in (w, w[:-1] if w.endswith('s') else None, w[:-2] if w.endswith('es') else None) if k]
    預, 來 = (None, None)
    for k in 候:
        if k in 區.get('預設表', {}):
            預, 來 = (bool(區['預設表'][k]), '可切條件.預設表')
            break
    if 預 is None:
        e = 名詞屬性(w)
        if not e.get('未知'):
            預, 來 = (e['可切'], '名詞屬性.表')
    覆 = []
    名式 = '\\b(?:' + '|'.join((re.escape(k) for k in {w, *候})) + ')(?:e?s)?\\b'
    for 句 in 題文正規.切句(題文 or '', '舊'):
        if not w or not re.search(名式, 句, re.I):
            continue
        for 類, 詞們 in (區.get('覆寫') or {}).items():
            for 詞 in 詞們:
                if re.search('\\b' + re.escape(詞) + '\\b', 句, re.I):
                    覆.append({'類': 類, '依據': 詞, '句': 句.strip()})
    return {'名詞': w, '預設': 預, '預設來源': 來, '值': True if 覆 else 預, '覆寫': 覆}

def 名詞標(名詞):
    e = 名詞屬性(名詞)
    if e.get('未知'):
        return ''
    return ('可數' if e['可數'] else '不可數') + (' 可分' if e['可切'] else ' 不可分')
_可分標 = {'可數', '不可數', '可分', '不可分'}
寫死清單 = ('事實表句型.py 讀表：名 物1 = <單位> ; 可分', '事實表移轉.py：名 物1 = <item> ; 可數 不可分', '因果模擬轉接.py _轉（主讀法帳本）：名 cN = <字串> ; 可分 [起始0]', '因果模擬轉接.py _單帳表（A1四十七 單帳流水）：名 物1 = 帳上的物 ; 可分', '英文樣板_A1三十一.py _吐事實（關係量）：名 物1 = <物> ; 可數 不可分／可分（依度量詞清單）', '英文樣板_A1三十六.py _物行：名 物1 = <物> ; 可數 不可分／dollar|量 ; 可分', '英文樣板_A1三十六.py 年齡：名 年齡 = age ; 屬性 可數 不可分', '英文樣板_A1三十六.py 週日均高：名 物1 = <X> ; 可數 不可分', '英文樣板_A1四十九.py 全距倍最低：名 物1 = score ; 可分')

def 寫死標(字, 標):
    import os
    if os.environ.get('名詞屬性查表', '1') != '1':
        return 標
    if 名詞屬性(字).get('未知'):
        return 標
    return ' '.join((t for t in str(標).split() if t not in _可分標))

def 基本單位詞(名詞):
    e = 名詞屬性(名詞)
    if e.get('未知'):
        return ('未知', None)
    return (e['基本單位詞'], e['可數'])
if __name__ == '__main__':
    for q in sys.argv[1:]:
        for 鍵, e in 套用(q):
            print(鍵, e.get('值'), e.get('說明'))
