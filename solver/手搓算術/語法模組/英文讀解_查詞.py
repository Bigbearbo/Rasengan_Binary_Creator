# -*- coding: utf-8 -*-
import json
from pathlib import Path
_庫 = Path(__file__).resolve().parent / '知識庫'
領域們 = ('數學應用題', '英文閱讀', 'RPG 事件', '常識', '單位')
_快 = {}

def _讀數字動詞表():
    d = json.load(open(_庫 / '數字動詞表.json', encoding='utf-8'))
    return {k: [{'詞義': v.get('類'), '類': v.get('類'), '方向': v.get('方向'), '原始': v}] for k, v in d.items() if k != '_meta' and isinstance(v, dict)}

def _讀396():
    d = json.load(open(_庫 / '詞義_英文閱讀_396.json', encoding='utf-8'))
    return {k: [{'詞義': s['詞義'], '方向': None, '原始': s} for s in v] for k, v in d.get('詞', {}).items()}
_來源們 = (('數學應用題', '數字動詞表.json', _讀數字動詞表), ('英文閱讀', 'Codex #396（詞義_英文閱讀_396.json）', _讀396))

def _表(領域):
    if 領域 not in _快:
        合 = {}
        for 域, 出處, 讀 in _來源們:
            if 域 != 領域:
                continue
            try:
                for k, L in 讀().items():
                    合.setdefault(k, []).extend((dict(x, 領域=域, 出處=出處) for x in L))
            except Exception:
                pass
        _快[領域] = 合
    return _快[領域]

def _原形們(w):
    w = w.lower().strip()
    yield w
    try:
        from nltk.corpus import wordnet as wn
        for pos in (wn.VERB, wn.NOUN):
            b = wn.morphy(w, pos)
            if b and b != w:
                yield b
    except Exception:
        pass
    for 尾, 換 in (('ied', 'y'), ('ies', 'y'), ('ed', ''), ('ed', 'e'), ('ing', ''), ('ing', 'e'), ('es', ''), ('s', '')):
        if w.endswith(尾) and len(w) - len(尾) >= 3:
            yield (w[:-len(尾)] + 換)

def _查域(詞, 域):
    表 = _表(域)
    for k in _原形們(詞):
        if k in 表:
            return [dict(x, 詞=詞, 原形=k) for x in 表[k]]
    return []

def 查(詞, 領域='數學應用題'):
    本 = _查域(詞, 領域)
    if 本:
        return [dict(x, 借用=False, 標記='') for x in 本]
    for 域 in 領域們:
        if 域 == 領域:
            continue
        借 = _查域(詞, 域)
        if 借:
            return [dict(x, 借用=True, 標記=f'【借用：{域}】') for x in 借]
    return []

def 本領域(領域='數學應用題'):
    return _表(領域)
if __name__ == '__main__':
    import sys
    域 = sys.argv[2] if len(sys.argv) > 2 else '數學應用題'
    for x in 查(sys.argv[1] if len(sys.argv) > 1 else 'left', 域):
        print(x['詞'], x['原形'], x['領域'], x['詞義'], x.get('方向'), x['標記'], x['出處'])
