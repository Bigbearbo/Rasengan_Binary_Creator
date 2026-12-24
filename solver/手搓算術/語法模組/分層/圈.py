# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
from .詞形 import 詞組單數
from .部分 import 同字頭
from . import 詞網快照 as _網快
_庫檔 = Path(__file__).resolve().parent.parent / '知識庫' / '名詞類別_WordNet.json'
_快 = None
泛稱 = {'people': '人', 'person': '人', 'human': '人', 'animal': '動物', 'pet': '動物', 'plant': '植物', 'flower': '植物', 'food': '食物'}

def _庫():
    global _快
    if _快 is None:
        try:
            _快 = json.loads(_庫檔.read_text(encoding='utf-8'))['詞']
        except Exception:
            _快 = {}
    return _快

def _查(詞):
    d = _庫()
    t = 詞.strip().lower()
    單 = 詞組單數(t)
    for k in (t, 單, t.split()[-1] if t.split() else t, 單.split()[-1] if 單.split() else 單):
        if k in d:
            return d[k]
    return None
_類檔 = Path(__file__).resolve().parent.parent / '知識庫' / '類別概念.json'
_類快 = None

def _類():
    global _類快
    if _類快 is None:
        try:
            _類快 = json.loads(_類檔.read_text(encoding='utf-8'))
        except Exception:
            _類快 = {'類別': {}, '關係': []}
        _類快['_en'] = {詞組單數(e): k for k, v in _類快['類別'].items() for e in v.get('en', [])}
        _類快['_員'] = {}
        for k, v in _類快['類別'].items():
            for m in v.get('成員', {}):
                _類快['_員'].setdefault(m.replace('_', ' '), []).append(k)
    return _類快

def 類別們(詞):
    d = _類()
    t = 詞組單數(str(詞).strip().lower())
    直 = d['_員'].get(t) or d['_員'].get(t.split()[-1] if t.split() else t) or ([d['_en'][t]] if t in d['_en'] else [])

    def 深(k, n=0):
        上 = d['類別'].get(k, {}).get('上')
        return 深(上, n + 1) if 上 else n
    出 = []
    for k in sorted(直, key=lambda k: -深(k)):
        while k and k not in 出:
            出.append(k)
            k = d['類別'].get(k, {}).get('上')
    return 出

def 學過的線(小, 大):
    d = _類()
    a, b = (詞組單數(str(小).strip().lower()), 詞組單數(str(大).strip().lower()))
    目 = d['_en'].get(b)
    if not 目 or a == b:
        return None

    def 往上(k):
        線 = []
        while k:
            if k == 目:
                return 線
            上 = d['類別'].get(k, {}).get('上')
            if 上:
                線.append((k, '是一種', 上))
            k = 上
        return None
    直 = d['_員'].get(a) or d['_員'].get(a.split()[-1] if a.split() else a) or []

    def 深(k, n=0):
        上 = d['類別'].get(k, {}).get('上')
        return 深(上, n + 1) if 上 else n
    直 = sorted(直, key=lambda k: -深(k))
    for k in 直:
        線 = 往上(k)
        if 線 is not None:
            return [(a, '是一種', k)] + 線
    for k in 直:
        for r in d.get('關係', []):
            if r['邊'] == '代稱':
                甲們 = []
                x = k
                while x:
                    甲們.append(x)
                    x = d['類別'].get(x, {}).get('上')
                if r['甲'] in 甲們:
                    線 = 往上(r['乙'])
                    if 線 is not None:
                        return [(a, '是一種', k), (k, '代稱', r['乙'])] + 線
    return None
_wn = None
_上快 = {}

def _載wn():
    global _wn
    if _wn is None:
        try:
            from 詞網帳 import wn as w
            w.synsets('cow')
            _wn = w
        except Exception:
            _wn = False
    return _wn

def _上位現查(詞):
    if not _載wn():
        return None
    出 = set()
    for 試 in (詞, 詞.split()[-1] if 詞.split() else 詞):
        義們 = _wn.synsets(試.replace(' ', '_'), pos='n')[:3]
        for 義 in 義們:
            for h in 義.closure(lambda x: x.hypernyms() + x.instance_hypernyms()):
                出 |= {l.lower().replace('_', ' ') for l in h.lemma_names()}
        if 義們:
            break
    return 出

def _上位(詞):
    if 詞 not in _上快:
        _上快[詞] = _網快.查('上位', 詞, lambda: _上位現查(詞))
    return _上快[詞]
_自快 = None

def 自學過(小, 大):
    global _自快
    if _自快 is None:
        try:
            _自快 = {(r['小'], r['大']): r['次'] for r in json.loads((_類檔.parent / '類別概念_自學.json').read_text(encoding='utf-8'))['關係']}
        except Exception:
            _自快 = {}
    a, b = (詞組單數(str(小).strip().lower()), 詞組單數(str(大).strip().lower()))
    return _自快.get((a, b), 0) or _自快.get((a, {'people': 'person'}.get(b, b)), 0)
_人的說法 = {'person', 'people', 'human', 'individual'}

def _真的是人(a):
    try:
        from 分層.名稱對齊 import _第一義在
        from 常識 import 集合 as _集
        return bool(_第一義在(a, 'person') or _集._上位類是(a, 'person'))
    except ImportError:
        return True

def 是子集(小, 大):
    a, b = (詞組單數(str(小).strip().lower()), 詞組單數(str(大).strip().lower()))
    if not a or not b or a == b:
        return None
    if 同字頭(a, b):
        return '同字頭'
    if 自學過(a, b):
        return f'自己從卡上學的（{自學過(a, b)} 次）'
    學 = 學過的線(a, b)
    if 學 and (not any((e == '代稱' for _, e, _ in 學))):
        if 角色守73 and b in 泛稱 and (b not in _整類詞) and (not _集合中) and (not _問集合是(a, b)):
            學 = None
    if 學 and (not any((e == '代稱' for _, e, _ in 學))):
        return '學過的類別：' + '→'.join([學[0][0]] + [y for _, _, y in 學])
    上 = _上位(a)
    if 上 is not None and (b in 上 or {'people': 'person'}.get(b, b) in 上):
        if b not in _人的說法 or _真的是人(a):
            return 'WordNet 上位詞'
    v = _查(a)
    if v:
        if any((str(s).split('.')[0].replace('_', ' ') in (b, 'edible ' + b) for s in v.get('is_a', []) + [v.get('義', '')])):
            return 'is_a 鏈'
        if 泛稱.get(b) and v.get('類別') == 泛稱[b]:
            if 兄弟類守 and b not in _整類詞:
                return _問集合類(a, b)
            return '類別＝' + 泛稱[b]
    return None
_整類詞 = {'people', 'person', 'human', 'animal', 'plant', 'food'}
兄弟類守 = '--不要A1圈兄弟類' not in __import__('sys').argv
_集合中 = False

def _問集合類(a, b):
    global _集合中
    if _集合中:
        return None
    _集合中 = True
    try:
        import sys as _s
        根 = str(Path(__file__).resolve().parent.parent)
        if 根 not in _s.path:
            _s.path.insert(0, 根)
        from 常識 import 集合 as _集
        r = _集.屬於(a, b)
    except Exception:
        r = None
    finally:
        _集合中 = False
    if r and r.get('種') == '答' and (r.get('值') == 1) and (r.get('方式') == '類'):
        return '類別＝集合屬於'
    return None
角色守73 = '--不要A1圈角色' not in __import__('sys').argv and __import__('os').environ.get('A1圈角色') != '0'

def _問集合是(a, b):
    global _集合中
    if _集合中:
        return True
    _集合中 = True
    try:
        import sys as _s
        根 = str(Path(__file__).resolve().parent.parent)
        if 根 not in _s.path:
            _s.path.insert(0, 根)
        from 常識 import 集合 as _集
        r = _集.屬於(a, b) or {}
    except Exception:
        r = {'值': 1}
    finally:
        _集合中 = False
    return r.get('值') == 1

def 連(小, 大):
    a, b = (詞組單數(str(小).strip().lower()), 詞組單數(str(大).strip().lower()))
    if not a or not b or a == b:
        return None
    if 同字頭(a, b):
        return [(a, '同字頭', b)]
    學 = 學過的線(a, b)
    if 學:
        return 學
    if _上位(a) is not None:
        線 = _網快.查('連', _網快.鍵(a, b), lambda: _連現查(a, b))
        if 線:
            return 線
    why = 是子集(a, b)
    return [(a, why, b)] if why else None

def _連現查(a, b):
    if not _載wn():
        return None
    目 = {b, {'people': 'person'}.get(b, b)}
    if True:

        def 往上(義, 頭):
            for 路 in 義.hypernym_paths():
                名 = [x.lemma_names()[0].lower().replace('_', ' ') for x in reversed(路)]
                for k, x in enumerate(reversed(路)):
                    if 目 & {l.lower().replace('_', ' ') for l in x.lemma_names()}:
                        鏈 = [頭] + 名[1:k + 1] if 名[0] == 頭 else [頭] + 名[:k + 1]
                        鏈[-1] = b if b in {l.lower().replace('_', ' ') for l in x.lemma_names()} else 鏈[-1]
                        return [(鏈[i], '是一種', 鏈[i + 1]) for i in range(len(鏈) - 1)] or None
            return None
        for 試 in (a, a.split()[-1]):
            義們 = _wn.synsets(試.replace(' ', '_'), pos='n')[:3]
            for 義 in 義們:
                線 = 往上(義, a)
                if 線:
                    return 線
            for 義 in 義們:
                for l in 義.lemmas():
                    for d in l.derivationally_related_forms():
                        if d.synset().pos() == 'n':
                            人 = d.name().lower().replace('_', ' ')
                            線 = 往上(d.synset(), 人)
                            if 線 and 人 != a:
                                return [(a, '代稱', 人)] + 線
            if 義們:
                break
    return None
時間鏈 = ['second', 'minute', 'hour', 'day', 'week', 'month', 'year']
_日內 = {'morning', 'afternoon', 'evening', 'night', 'noon', 'lunch', 'breakfast', 'dinner'}

def 包住(大標, 小標們):
    大 = str(大標).strip().lower()
    小們 = [str(t).strip().lower() for t in 小標們]
    if not 大 or not 小們 or any((not t for t in 小們)):
        return None
    if all((re.search('\\b' + re.escape(t) + '\\b', 大) for t in 小們)):
        return '列舉'
    字們 = re.findall('[a-z]+', 大)
    if not 字們:
        return None
    N = 詞組單數(字們[-1])
    複 = 字們[-1] != N

    def 單位(w):
        w1 = 詞組單數(w)
        if w1 in 時間鏈:
            return w1
        if w1 in _日內:
            return '日內'
        上 = _上位(w1) or set()
        for u in ('day', 'month', 'week', 'year', 'hour'):
            if u in 上 or any((l.split()[-1] == u or l.split()[0] == u for l in 上)):
                return u
        return None

    def 一個(t):
        ws = re.findall('[a-z]+', t)
        if 複 and any((詞組單數(w) == N or 單位(w) == N or (是子集(w, N) and N not in 泛稱) for w in ws)):
            return '同類'
        if N in 時間鏈:
            for w in ws:
                u = 單位(w)
                if u == '日內' and 時間鏈.index(N) >= 時間鏈.index('day'):
                    return '時間包含'
                if u in 時間鏈 and 時間鏈.index(u) < 時間鏈.index(N):
                    return '時間包含'
        return None
    依 = [一個(t) for t in 小們]
    return ('同類' if all((x == '同類' for x in 依)) else '時間包含') if all(依) else None

def 畫(線們, 標題=''):
    點 = {}
    出 = ['graph LR'] + ([f'  %% {標題}'] if 標題 else [])
    已 = set()

    def 號(w):
        return 點.setdefault(w, f'n{len(點)}')
    for 線 in 線們:
        for x, 邊, y in 線 or []:
            if (x, y) not in 已:
                已.add((x, y))
                出.append(f'''  {號(x)}["{x}"] {('-.->' if 邊 == '代稱' else '-->')}|{邊}| {號(y)}["{y}"]''')
    return '\n'.join(出)
if __name__ == '__main__':
    for 小, 大 in [('trombone', 'people'), ('cellist', 'people'), ('cow', 'animal'), ('black pen', 'pen'), ('bike', 'people'), ('marble', 'people')]:
        線 = 連(小, 大)
        print(f'{小} → {大}：', ' '.join((f'{x} —{e}→' for x, e, _ in 線)) + ' ' + 線[-1][2] if 線 else '連不到')
