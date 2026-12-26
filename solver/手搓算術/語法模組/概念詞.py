# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
from pathlib import Path
HERE = Path(__file__).resolve().parent
概念表檔 = HERE / '英文階梯' / '概念表.jsonl'
分檔夾 = HERE / '英文階梯' / '概念表_分'
開關名 = '概念詞_起點'
_族開關 = {}
_族前綴 = {'時序.': '概念詞_時序', '倍數.': '概念詞_倍數', '比率.': '概念詞_比率'}
讀的概念 = ('時點', '運算', '均分', '具名量', '組成', '移轉', '守恆', '比率', '句構', '量', '比較', '週期', '單位', '吸附')
_舊 = {'英文讀解.四五起點問': '(?:at first|originally|initially|to begin with|to start with|at the start|at the beginning|in the beginning)', '英文讀解.未知在首': '(?:to start with|to begin with|at first|initially|in the beginning|at the start|originally|before)', '英文讀解.起點錢問': '(?:start(?:ed)? with|begin with|began with|at the (?:start|beginning)|at first|initially|originally|in the beginning|to begin with)', '問句規則.所求時': '(?:at first|initially|originally|at the start|to start|start with|started with|starts with|at the beginning)', '因果模擬轉接.問起點': '(?:at first|to start|in the beginning|originally|at the beginning|start with|initially)', 'A1三十二.時序帳問起點': '(?:at the start|at the beginning|in the beginning|at first|first had|originally|to begin with|to start with|initially|in the first place|start(?:ed)? with)', '英文讀解.起始量補述': '(?:initially|at first|originally|in the beginning|to begin with|at the start|at the beginning)', '時序.份額移轉句.前綴': '(?:then|later|after that|next|finally|afterwards)', '時序.A1三十二.時序帳主詞': '(?:later|then|afterwards?|after that|next|finally)', '時序.A1三十六.時序帳句首': '(?:then|finally|later|next)', '時序.A1四十.剩餘鏈主b': '(?:later|then|afterwards?|after that|next|finally)', '時序.A1四十.剩餘鏈主n': '(?:later|then|afterwards?|after that|next|finally)', '時序.A1時點錨.後副': '(?:then|later|next|afterwards)', '時序.A1時點錨.句首': '(?:Then|Next|Later|After that|Afterwards)', '倍數.事實表句型.第二': '(?:twice|double|thrice|triple)', '倍數.事實表句型.K': '(?:twice|double|thrice|triple)', '倍數.帳鏈延伸.倍RE': '(?:twice|double|thrice|triple)', '倍數.帳鏈延伸.同人另物': '(?:twice|thrice)', '倍數.方程.四字': '(?:twice|double|triple|thrice)', '倍數.方程.只twice': '(?:twice)', '倍數.A1九七.四字': '(?:twice|thrice|double|triple)', '倍數.事件句正規.前兩天k1': '(?:twice|double|triple|thrice)', '倍數.事件句正規.前兩天k': '(?:twice|double|triple|thrice)', '倍數.A1三十五.每期倍增': '(?:twice|double|triple|thrice)', '倍數.A1四十六.倍RX': '(?:twice|double|triple|thrice)', '倍數.A1四十九.倍RX': '(?:twice|thrice|double|triple)', '倍數.A1四十九.數倍字': '(?:twice|thrice)', '倍數.A1四十五.倍RX': '(?:twice|double|triple)', '倍數.六五.只twice': '(?:twice)', '倍數.說法正規化.MULT': '(?:twice|double|triple)', '倍數.說法正規化.倍the': '(?:twice)', '比率.方程.每比': '(?:for every|for each)'}
_舊值 = {'倍數.A1三十五.K詞': ('twice', 'double', 'triple', 'thrice'), '倍數.事實旁路.數字詞': ('twice', 'double', 'triple', 'thrice'), '倍數.A1倍數表.接K詞': ('twice', 'double', 'triple', 'thrice')}
_快: dict = {}

def 開(位置: str | None=None) -> bool:
    名 = 開關名
    if 位置:
        名 = _族開關.get(位置) or next((v for k, v in _族前綴.items() if 位置.startswith(k)), 開關名)
    return os.environ.get(名, '1') != '0'

def _檔們():
    fs = [概念表檔]
    try:
        fs += sorted(分檔夾.glob('*.jsonl'))
    except OSError:
        pass
    return fs

def _掃():
    mt, fs = ([], [])
    try:
        mt.append((概念表檔.name, 概念表檔.stat().st_mtime_ns))
        fs.append(概念表檔)
    except OSError:
        pass
    try:
        with os.scandir(分檔夾) as it:
            項 = sorted((e for e in it if e.name.endswith('.jsonl') and e.is_file()), key=lambda e: e.name.lower())
        for e in 項:
            try:
                mt.append((e.name, e.stat().st_mtime_ns))
                fs.append(Path(e.path))
            except OSError:
                pass
    except OSError:
        pass
    return ((str(分檔夾),) + tuple(mt) if mt else None, fs)
_掃快 = {}
_寫版 = [0]
_全掃間隔 = [None]
_近查 = [None]
_近查秒 = 0.1

def 標髒():
    _寫版[0] += 1

def _輕鍵():
    out = [str(分檔夾), _寫版[0]]
    for p in (概念表檔, 分檔夾):
        try:
            st = os.stat(p)
            out.append((st.st_mtime_ns, st.st_size))
        except OSError:
            out.append(None)
    return tuple(out)

def _掃_節流():
    隔 = _全掃間隔[0]
    if 隔 is None:
        隔 = _全掃間隔[0] = int(os.environ.get('概念詞全掃間隔', '200'))
    if 隔 <= 0:
        return _掃()
    import time
    now = time.monotonic()
    近 = _近查[0]
    if 近 is not None and 近[0] == (str(分檔夾), _寫版[0]) and (now - 近[1] < _近查秒):
        return 近[2]
    鍵 = _輕鍵()
    x = _掃快.get(鍵[0])
    if x is None or x[0] != 鍵 or x[1] >= 隔:
        r = _掃()
        if x is not None and x[0] == 鍵 and (r[0] != x[2][0]):
            _寫版[0] += 1
            鍵 = _輕鍵()
        x = [鍵, 0, r]
        _掃快[鍵[0]] = x
    x[1] += 1
    _近查[0] = ((str(分檔夾), _寫版[0]), now, x[2])
    return x[2]

def _表():
    mt, 檔們 = _掃_節流()
    if _快.get('mt') != mt:
        列 = []
        for f in 檔們:
            try:
                文 = f.read_text(encoding='utf-8')
            except OSError:
                continue
            for l in 文.splitlines():
                if l.strip():
                    try:
                        列.append(json.loads(l))
                    except ValueError:
                        pass
        _快.clear()
        _快.update(mt=mt, 列=[d for d in 列 if d.get('概念') in 讀的概念])
    return _快['列']

def 版():
    _表()
    return (開(), _快.get('mt'))

def 節點們() -> dict:
    列 = _表()
    if '節點們' not in _快:
        _快['節點們'] = {d['詞']: d for d in 列 if d.get('細類') == '節點'}
    return _快['節點們']

def _關():
    import sys
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    from 常識 import 關係查詢
    return 關係查詢

def _說法行(節點: str, 看=()) -> list[dict]:
    表 = _表()
    點 = 節點們()
    return _關().繼承收集(節點, lambda n: (點.get(n) or {}).get('上位', ()), lambda n: [d for d in 表 if d.get('細類') == n], lambda n: (點.get(n) or {}).get('排除', ()), lambda d: (d['詞'], d.get('詞類')), 看, 父先排=True)

def 說法(節點: str) -> list[str]:
    _表()
    k = ('說', 節點)
    if k not in _快:
        if 節點 not in 節點們():
            raise KeyError(f'概念表沒有節點 {節點}（概念＝時點、細類＝節點 的行）')
        _快[k] = [d['詞'] for d in _說法行(節點)]
    return list(_快[k])

def 詞形(原形: str) -> list[str]:
    import sys
    if str(HERE / '語形') not in sys.path:
        sys.path.insert(0, str(HERE / '語形'))
    import 還原 as R
    t = R.表()
    if _詞形存.get('表') is not t:
        _詞形存.clear()
        _詞形存['表'] = t
    k = ('詞', 原形)
    if k not in _詞形存:
        _詞形存[k] = _算詞形(原形, t, R)
    return list(_詞形存[k])
_詞形存: dict = {}

def _算詞形(w: str, t, R) -> list[str]:
    例 = [(a['形'], k) for k, v in t['動詞例外'].items() for a in v if a['原形'] == w]
    雙 = w + w[-1] if re.fullmatch('[^aeiou]*[aeiou][bdgklmnprt]', w) else w
    三 = w[:-1] + 'ies' if re.search('[^aeiou]y$', w) else w + ('es' if re.search('(?:s|sh|ch|x|o)$', w) else 's')
    規過 = w + 'd' if w.endswith('e') else w[:-1] + 'ied' if re.search('[^aeiou]y$', w) else 雙 + 'ed'
    過們 = [k for 形, k in 例 if '過去' in 形] or [規過]
    進 = next((k for 形, k in 例 if 形 == '進行'), None) or (w[:-1] + 'ing' if w.endswith('e') and (not w.endswith('ee')) else 雙 + 'ing')
    候 = dict.fromkeys([w, 三, *過們, 進])
    return [w] + [c for c in 候 if c != w and any((x[0] == 'v' and x[1] == w for x in R._候選(c)))]

def _行正規(d: dict) -> str:
    if d.get('正規'):
        return d['詞']
    字 = d['詞'].split()
    if d.get('詞類') == '動詞' and 字:
        頭 = '(?:' + '|'.join(sorted((re.escape(x) for x in 詞形(字[0])), key=len, reverse=True)) + ')'
        return ' '.join([頭] + [re.escape(x) for x in 字[1:]])
    return re.escape(d['詞']).replace('\\ ', ' ')

def 例外們(節點: str, 看=()) -> list[str]:
    點 = 節點們()
    try:
        return _關().繼承收集(節點, lambda n: (點.get(n) or {}).get('上位', ()), lambda n: list((點.get(n) or {}).get('例外們', ())), None, None, 看, 父先排=True)
    except ValueError:
        return []

def 例外(節點: str, 文: str) -> str | None:
    for p in 例外們(節點):
        try:
            if re.search(p, 文, re.I):
                return p
        except re.error:
            continue
    return None

def 正規(節點: str='起點', 位置: str | None=None) -> str:
    if 位置 and (not 開(位置)) and (位置 in _舊):
        return _舊[位置]
    _表()
    k = ('正', 節點)
    if k not in _快:
        說法(節點)
        行們 = _說法行(節點)
        平 = sorted(dict.fromkeys((_行正規(d) for d in 行們 if not d.get('正規'))), key=len, reverse=True)
        _快[k] = '(?:' + '|'.join(平 + [d['詞'] for d in 行們 if d.get('正規')]) + ')'
    return _快[k]

def 正規i(節點: str, 位置: str | None=None) -> str:
    if 位置 and (not 開(位置)) and (位置 in _舊):
        return _舊[位置]
    return '(?i:' + 正規(節點) + ')'

def 值表(節點: str, 欄: str, 位置: str | None=None) -> dict:
    if 位置 and (not 開(位置)) and (位置 in _舊值):
        全 = 值表(節點, 欄)
        return {w: 全[w] for w in _舊值[位置] if w in 全}
    from fractions import Fraction
    out = {}
    for d in _說法行(節點):
        v = (d.get('槽位對應') or {}).get(欄)
        if v is None or d.get('正規'):
            continue
        try:
            v = int(v) if re.fullmatch('\\d+', str(v)) else Fraction(str(v)) if re.fullmatch('\\d+/\\d+', str(v)) else v
        except (ValueError, ZeroDivisionError):
            pass
        字 = d['詞'].split()
        形們 = 詞形(字[0]) if d.get('詞類') == '動詞' and len(字) == 1 else [d['詞']]
        for w in 形們:
            out.setdefault(w, v)
    return out

def 展開佔位(pat: str, 舊: str | None=None) -> str:
    if '{起點' not in pat:
        return pat
    if not 開() and 舊:
        return 舊
    return re.sub('\\{(起點[^{}]*)\\}', lambda m: '(?i:' + 正規(m.group(1)) + ')', pat)
if __name__ == '__main__':
    for n in 節點們():
        print(f"{n}（上位 {節點們()[n].get('上位') or '—'}）：{說法(n)}")
    print(正規('起點·問句'))
