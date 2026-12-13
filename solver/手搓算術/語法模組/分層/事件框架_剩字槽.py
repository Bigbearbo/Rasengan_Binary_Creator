# -*- coding: utf-8 -*-
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, HERE, MOD / '句法讀題'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
os.chdir(MOD)
for x in ('事件框架', '事件框架_改答', '時序剝除'):
    os.environ[x] = '0'
預設角色 = {'主詞＿動詞': '修飾事件（不改論元，只標屬性／時序）', '句首＿逗號': '篇章／時序標記（不改帳）', '限定詞／數字＿名詞': '物品細分（形容詞，不改量）', '動詞＿to＋動詞': '情態（不進帳）', '句尾': '範圍／合計修飾（不改帳）'}
反例表 = {'主詞＿動詞': {'never', 'not', 'only', 'again', 'no', "n't", 'also', 'still', 'already', 'back', 'each', 'all', 'both', 'originally', 'initially'}, '句首＿逗號': {'instead', 'otherwise', 'altogether', 'together', 'originally', 'initially', 'if', 'afterwards'} - {'afterwards'}, '限定詞／數字＿名詞': {'extra', 'more', 'remaining', 'other', 'additional', 'left', 'total', 'same', 'whole', 'each', 'every', 'half', 'fewer', 'less', 'new', 'old', 'first', 'second', 'third', 'last', 'another', 'rest', 'remaining', 'only', 'same'}, '動詞＿to＋動詞': {'decided', 'decide', 'decides', 'managed', 'started', 'starts', 'began', 'begins', 'continued', 'used', 'had', 'has', 'have', 'needs', 'need', 'needed', 'went', 'helped', 'tried', 'agreed', 'chose', 'chooses'}, '句尾': {'each', 'apiece', 'left', 'more', 'again', 'back', 'instead', 'less', 'fewer', 'twice', 'later', 'earlier', 'before', 'after', 'first', 'originally', 'initially', 'per', 'remaining', 'only', 'already'}}

def 錨(t):
    p = t.pos_
    if p in ('PROPN', 'PRON'):
        return '人'
    if p in ('VERB', 'AUX'):
        return '動詞'
    if p == 'NUM' or re.fullmatch('\\$?[\\d.,/]+', t.text):
        return '數字'
    if p == 'NOUN':
        return '物品'
    if p == 'DET':
        return '限定詞'
    if p == 'ADP':
        return '介詞'
    if p == 'PUNCT':
        return '標點'
    if p == 'CCONJ':
        return '連接'
    return None
_運形 = {'not': '右動詞', "n't": '右動詞', 'never': '右動詞', 'only': '右動詞', 'half': '右名詞片語', 'third': '右名詞片語', 'quarter': '右名詞片語', 'all': '右名詞片語', 'both': '右名詞片語', 'times': '左數字＋右比較', 'twice': '右比較', 'each': '左數量', 'apiece': '左數量', 'and': '兩邊', 'more': '左數字＋右比較', 'fewer': '左數字＋右比較', 'less': '左數字＋右比較'}

def 運算詞判(doc):
    toks = list(doc)
    out = []
    for i, t in enumerate(toks):
        w = t.text.lower()
        if w not in _運形:
            continue
        綁 = _運形[w]
        h = t.head
        if 綁 == '右動詞':
            對 = h.i > i and h.pos_ in ('VERB', 'AUX') or (i + 1 < len(toks) and toks[i + 1].pos_ in ('VERB', 'AUX'))
        elif 綁 == '右名詞片語':
            右名 = [x for x in toks[i + 1:i + 6] if x.pos_ in ('NOUN', 'PROPN', 'PRON')]
            對 = bool(右名) and (h.i > i or any((x.head.i == i or t in x.ancestors or x in t.subtree for x in 右名)))
        elif 綁 == '右比較':
            對 = any((x.text.lower() == 'as' for x in toks[i + 1:i + 4]))
        elif 綁 == '左數字＋右比較':
            對 = i > 0 and (toks[i - 1].pos_ == 'NUM' or re.fullmatch('[\\d.]+', toks[i - 1].text) is not None) and any((x.text.lower() in ('than', 'as') for x in toks[i + 1:i + 6]))
        elif 綁 == '左數量':
            對 = any((x.pos_ == 'NUM' or re.fullmatch('\\$?[\\d.]+', x.text) for x in toks[max(0, i - 4):i]))
        else:
            左 = next((x for x in reversed(toks[:i]) if x.pos_ not in ('PUNCT', 'DET', 'ADJ', 'NUM')), None)
            右 = next((x for x in toks[i + 1:] if x.pos_ not in ('PUNCT', 'DET', 'ADJ', 'NUM', 'ADV')), None)
            類 = lambda x: '名' if x.pos_ in ('PROPN', 'NOUN', 'PRON') else x.pos_
            對 = bool(左 and 右 and (類(左) == 類(右)))
        out.append((w, 綁, bool(對), h.text))
    return out

def 槽們(doc):
    toks = list(doc)
    out = []
    逗 = next((i for i, t in enumerate(toks) if t.text == ','), None)
    for i, t in enumerate(toks):
        a = 錨(t)
        w = t.text.lower()
        if t.pos_ == 'PART' and w == 'to' or w in _運形:
            continue
        控 = t.pos_ in ('VERB', 'AUX') and i + 2 < len(toks) and (toks[i + 1].text.lower() == 'to') and (toks[i + 2].pos_ in ('VERB', 'AUX'))
        if a is not None and (not 控):
            continue
        if not 控 and t.pos_ not in ('ADV', 'ADJ', 'PART', 'SCONJ', 'INTJ', 'X'):
            continue
        if 控:
            槽 = '動詞＿to＋動詞'
        else:
            左 = next((錨(toks[j]) for j in range(i - 1, -1, -1) if 錨(toks[j]) not in (None, '標點', '連接')), '句首')
            右 = next((錨(toks[j]) for j in range(i + 1, len(toks)) if 錨(toks[j]) not in (None, '連接')), '句尾')
            if 右 == '標點' and i + 1 < len(toks) and (toks[i + 1].text in ('.', '!')) or all((錨(toks[j]) in (None, '標點') for j in range(i + 1, len(toks)))):
                右 = '句尾'
            if 逗 is not None and i < 逗 and all((錨(toks[j]) in (None, '連接') or toks[j].pos_ in ('ADV', 'SCONJ') for j in range(0, i))) and all((錨(toks[j]) is None for j in range(i + 1, 逗))):
                槽 = '句首＿逗號'
            elif 左 == '人' and 右 == '動詞':
                槽 = '主詞＿動詞'
            elif 左 in ('限定詞', '數字') and 右 == '物品':
                槽 = '限定詞／數字＿名詞'
            elif 右 == '句尾':
                槽 = '句尾'
            else:
                槽 = f'其他（{左}＿{右}）'
        out.append((槽, w))
    return out

def main():
    import 英文讀解 as ER
    import 解壓
    nlp = 解壓.nlp()
    題 = [('外部', d['題號'], d['題目']) for d in map(json.loads, open(HERE / 'GPT外部回歸_1208.jsonl', encoding='utf-8')) if d]
    題 += [('GPT開發', d['題號'], d['題目']) for d in map(json.loads, open(HERE / 'GPT新題_1207.jsonl', encoding='utf-8')) if d]
    題 += [('事件題', d['id'], d['question']) for d in map(json.loads, open(HERE / 'GPT事件題_1208b.jsonl', encoding='utf-8')) if d]
    槽詞 = defaultdict(Counter)
    運 = defaultdict(Counter)
    拒數 = Counter()
    for 集, h, q in 題:
        r = ER.解(q)
        if r.get('status') == 'ok' and r.get('value') is not None:
            continue
        拒數[集] += 1
        for s in re.split('(?<=[.!?])\\s+', q.strip()):
            if not s or s.rstrip().endswith('?'):
                continue
            doc = nlp(s)
            for 槽, w in 槽們(doc):
                槽詞[槽][w] += 1
            for w, 綁, 對, h in 運算詞判(doc):
                運[w, 綁][對] += 1
    報 = {'拒答題數': dict(拒數), '槽': {}}
    for 槽, c in sorted(槽詞.items(), key=lambda kv: -sum(kv[1].values())):
        n = sum(c.values())
        反 = {w: k for w, k in c.items() if w in 反例表.get(槽, set())}
        定 = n - sum(反.values()) if 槽 in 預設角色 else 0
        報['槽'][槽] = {'剩字數': n, '詞': dict(c.most_common()), '預設角色': 預設角色.get(槽, '（無預設，位置不足以定角色）'), '位置定角色比例': round(定 / n, 3) if n else None, '反例': 反}
    總 = sum((sum(c.values()) for c in 運.values()))
    對 = sum((c[True] for c in 運.values()))
    報['運算詞'] = {'共': 總, '綁定範圍判對': 對, '比例': round(對 / 總, 3) if 總 else None, '各詞': {f'{w}（{綁}）': {'對': c[True], '錯': c[False]} for (w, 綁), c in sorted(運.items(), key=lambda kv: -sum(kv[1].values()))}}
    s = json.dumps(報, ensure_ascii=False, indent=1)
    出 = sys.argv[sys.argv.index('--出') + 1] if '--出' in sys.argv else None
    if 出:
        open(出, 'w', encoding='utf-8').write(s)
    print('拒答題數', dict(拒數))
    print('運算詞', {k: v for k, v in 報['運算詞'].items()})
    for 槽, d in 報['槽'].items():
        print(f"{槽}：{d['剩字數']} 個｜位置定角色 {d['位置定角色比例']}｜反例 {d['反例']}｜詞 {dict(list(d['詞'].items())[:15])}")
if __name__ == '__main__':
    main()
