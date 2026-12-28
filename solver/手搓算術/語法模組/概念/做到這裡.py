# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
import 文法部件
import 螺旋語 as 語
from 基本 import 查
from . import 傳行
_正在 = []

def _有用處(字: str, *處) -> bool:
    return bool({*處} & {*查.字的用處(字.lower())})

def _哪個(文) -> tuple:
    根 = next((t for t in 文 if t.dep_ == 'ROOT'), None)
    主 = next((t for t in 根.children if t.dep_ == 'nsubj'), None) if 根 is not None else None
    物 = next((t for t in 根.children if t.dep_ == 'dobj'), None) if 根 is not None else None
    if 主 is None or 物 is None:
        return ()
    if _有用處(物.text, '全部'):
        物 = next((x for t in 物.children if t.dep_ == 'prep' for x in t.children if x.dep_ == 'pobj'), 物)
    if any((t.like_num for t in 物.subtree)):
        return ()
    if 物.pos_ == 'PRON' and 物.morph.get('Number') == ['Plur'] or (物.tag_ in ('NNS', 'NN') and (_有用處(物.text, '其餘') or (any((t.dep_ == 'det' and t.lower_ == 'the' for t in 物.children)) and 物.tag_ == 'NNS'))):
        return (主, 物)
    return ()

def _說(詞) -> str:
    return ' '.join((t.text for t in 詞.subtree))

def _主(文們: list, 主) -> str:
    if 主.pos_ != 'PRON':
        return _說(主)
    們 = {}
    for 文 in 文們:
        for t in 文:
            if t.dep_ == 'nsubj' and t.pos_ not in ('PRON', 'DET'):
                們.setdefault(t.lower_, _說(t))
            elif t.pos_ == 'PROPN' and t.dep_ in ('pobj', 'conj', 'dative'):
                們.setdefault(t.lower_, _說(t))
    if len(們) != 1 or 主.morph.get('Number') == ['Plur']:
        return ''
    字 = next(iter(們.values())).split()
    return ' '.join(['the', *字[1:]] if 字[0].lower() in ('a', 'an', 'the') else 字)

def _什麼(文們: list, 物, 問文) -> list:
    if 物.pos_ != 'PRON' and (not _有用處(物.text, '其餘')):
        return [物.text]
    前 = {t.lower_ for 文 in 文們 for t in 文 if t.tag_ == 'NNS'}
    if any((t.lower_ == 'much' for t in 問文)) and _有用處(物.text, '其餘'):
        return ['money'] if any((_有用處(t.text, '錢的單位') or t.text == '$' for 文 in 文們 for t in 文)) else []
    if (中 := [t.text for t in 問文 if t.tag_ == 'NNS' and t.lower_ in 前 and any((c.lower_ == 'many' for c in t.children))]):
        return 中[:1]
    return list(dict.fromkeys((t.text for 文 in 文們 for t in 文 if t.tag_ == 'NNS' and any((c.like_num for c in t.children)))))

def _還提到(前文們: list, 後文們: list, 主: str, 物: str) -> bool:

    def 名(文們) -> set:
        return {t.lemma_.lower() for 文 in 文們 for t in 文 if t.tag_ in ('NNS', 'NN', 'NNP') and (not _有用處(t.text, '錢的單位', '其餘'))}
    自 = {w.lower() for w in 主.split()} | {文法部件.剖(物)[0].lemma_.lower(), 物.lower()}
    return bool(名(前文們) & 名(後文們) - 自)

def _是秤的(文們: list, 名: str) -> bool:
    return not any((t.text == 名 and any((c.like_num for c in t.children)) for 文 in 文們 for t in 文)) and any((t.text == 名 and t.dep_ == 'pobj' and (t.head.lower_ == 'of') and ('度量' in 文法部件.型別(t.head.head.lemma_.lower())) for 文 in 文們 for t in 文))

def _剛說了一份(文) -> bool:
    根 = next((t for t in 文 if t.dep_ == 'ROOT'), None)
    主 = next((t for t in 根.children if t.dep_ in ('nsubj', 'nsubjpass')), None) if 根 is not None else None
    return 主 is not None and any((t.like_num for t in 主.subtree)) and any((t.lemma_ == 'be' for t in [根, *根.children]))

def 補(描述: list, 問句: str, 問) -> dict | None:
    if len(描述) < 2 or len(_正在) >= 3:
        return None
    文們, 問文 = ([文法部件.剖(s) for s in 描述], 文法部件.剖(問句))
    for i in range(1, len(描述)):
        if not (中 := _哪個(文們[i])):
            continue
        主詞, 物 = 中
        if i > 1 and 物.pos_ == 'PRON' and _剛說了一份(文們[i - 1]):
            return None
        if not (主 := _主(文們[:i], 主詞)):
            return None
        成 = []
        _正在.append(i)
        try:
            for 名 in _什麼(文們[:i], 物, 問文):
                if _是秤的(文們[:i], 名) or _還提到(文們[:i], [*文們[i:], 問文], 主, 名):
                    continue
                小問 = f"How {('much' if 名 == 'money' else 'many')} {名} does {主} have now?"
                with 傳行.這一題():
                    小 = 問(描述[:i], 小問)
                if 小['判'] != '答' or F(str(小['答'])) <= 0 or (名 != 'money' and F(str(小['答'])).denominator != 1):
                    continue
                有 = f"{主[0].upper() + 主[1:]} has {小['答']} {('dollars' if 名 == 'money' else 名)}."
                句 = 描述[i][:物.idx - len('the ')] + ('the dollars' if 名 == 'money' else f'the {名}') + 描述[i][物.idx + len(物.text):] if _有用處(物.text, '其餘') else 描述[i]
                with 傳行.這一題():
                    果 = 問([有, 句, *描述[i + 1:]], 問句)
                成.append((果, 有, 小問, 小))
        except 傳行.超時:
            return None
        finally:
            _正在.pop()
        成 = [x for x in 成 if x[0]['判'] == '答']
        if len({x[0]['答'] for x in 成}) != 1:
            return None
        果, 有, 小問, 小 = 成[0]
        return {**果, '選': [*小.get('選', []), 語.行('選', '做到這裡', 有, f'先問 {小問}', '讀者指揮'), *果.get('選', [])]}
    return None
