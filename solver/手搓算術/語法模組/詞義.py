# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
import 文法部件 as 部
_詞性 = {'NOUN': '名', 'PROPN': '名', 'VERB': '動', 'ADJ': '形', 'ADV': '副', 'AUX': '助', 'INTJ': '名', 'NUM': '名'}

@lru_cache(maxsize=1)
def 表() -> dict:
    return json.loads((Path(__file__).resolve().parent / '詞義表.json').read_text(encoding='utf-8'))

def _頭(t) -> str | None:
    字們, 低 = (表()['字'], t.text.lower())
    if t.text[:1].isupper() and t.pos_ == 'PROPN' and (t.ent_type_ == 'PERSON'):
        return None
    from 詞網帳 import wn
    return next((w for w in (低, wn.morphy(低, 'n'), wn.morphy(低, 'v'), t.lemma_.lower()) if w in 字們), None)

def 多義字們(句: str) -> list:
    return [t.idx for t in 部._剖(句) if _頭(t)]

def 鎖(句: str, 位: int, 前文=()) -> dict | None:
    文 = 部._剖(句)
    t = next((x for x in 文 if x.idx == 位), None)
    if t is None or not (字 := _頭(t)):
        return None
    們, 性 = (表()['字'][字], _性(t, 文))
    if (先 := next(((x, 因) for x in 們 for c in x.get('先', []) if (因 := _看(c, t, 文))), None)):
        return _回(t, *先, 們)
    實 = [x for x in 文 if x.pos_ != 'PUNCT']
    if 字 == 'left' and len(實) == 2 and (實[0].pos_ == 'NUM'):
        return _回(t, None, '只有數量和 left', [x for x in 們 if x['意'] in ('剩下', '離開')])
    if 性 == '形' and t.dep_ in ('dobj', 'pobj') and any(('名' in x['詞'] for x in 們)):
        return _回(t, None, '單獨當受詞，兩種都通', [x for x in 們 if {'名', '形'} & set(x['詞'])])
    合 = [x for x in 們 if 性 in x['詞'] and ('形' not in x or t.tag_ in x['形'])] or [x for x in 們 if 性 in x['詞']] or 們
    if len(合) == 1:
        return _回(t, 合[0], f'在這裡是{性}詞', 合)
    中 = [(x, 因) for x in 合 if (因 := next((因 for c in x.get('線索', []) if c != '不然' and (因 := _看(c, t, 文))), None))]
    if len(中) == 1:
        return _回(t, *中[0], 合)
    if not 中 and (餘 := [x for x in 合 if '不然' in x.get('線索', [])]):
        return _回(t, 餘[0], '沒有別的意思的線索', 合)
    if not 中 and 前文:
        前中 = [(x, 因) for x in 合 if (因 := next((f'前面說過 {w}' for c in x.get('線索', []) if c.startswith('旁:') for s in 前文 for w in [_有字(c, s)] if w), None))]
        if len(前中) == 1:
            return _回(t, *前中[0], 合)
    return _回(t, None, '兩邊都有線索' if 中 else '這一句看不出來', [x for x, _ in 中] or 合)

def _有字(線: str, 句: str) -> str | None:
    群 = 表()['線索群']
    字們 = {y for x in 線.partition(':')[2].split() for y in (群[x[1:]] if x[0] == '@' else [x])}
    return next((t.text for t in 部._剖(句) if {t.text.lower(), t.lemma_.lower()} & 字們), None)

def _回(t, x, 因, 候) -> dict:
    return {'字': t.text, '位': t.idx, '意思': x and x['意'], '型別': x and x['型'], '依據': 因, '候選': [{'意思': y['意'], '型別': y['型']} for y in 候]}

def 行(句: str) -> list:
    import 螺旋語 as 語
    出 = []
    for r in (鎖(句, p) for p in 多義字們(句)):
        頭 = f"{r['字']}@{r['位']}"
        出.append(語.行('詞義', 頭, r['意思'], r['型別'], r['依據']) if r['意思'] else 語.行('未定', 頭, ' '.join((x['意思'] for x in r['候選'])), '文法部件', 句))
    return 出

def _性(t, 文) -> str:
    前 = 文[t.i - 1] if t.i else None
    後 = 文[t.i + 1] if t.i + 1 < len(文) else None
    性, 低 = (_詞性.get(t.pos_, '名'), t.text.lower())
    if 性 == '名' and 前 is not None and (前.tag_ == 'NNS') and (t.tag_ == 'NN') and (後 is None or 後.pos_ in ('SCONJ', 'ADP', 'DET', 'ADV', 'PRON', 'PUNCT')) and any(('動' in x['詞'] for x in 表()['字'].get(低, []))):
        return '動'
    if 低 == 'can' and 後 is not None and (後.tag_ == 'VB'):
        return '助'
    if 低.endswith('ing') and t.text.lower() != _頭(t):
        return '動'
    if t.tag_ == 'MD' and 前 is not None and (前.pos_ == 'NUM' or 前.text.lower() == 'one'):
        return '名'
    if t.tag_ == 'MD':
        return '助'
    if 前 is not None and 性 in ('動', '助') and (前.pos_ in ('DET', 'NUM') or 前.tag_ == 'PRP$') and (t.tag_ != 'VBN') and (後 is None or 後.pos_ not in ('NOUN',)):
        return '名'
    if 性 == '名' and 前 is not None and (前.pos_ in ('NOUN', 'PROPN') or 前.text.lower() == 'each'):
        助 = next((x for x in reversed(文[:t.i]) if x.lemma_ == 'do'), None)
        if 助 is not None and (not any((x.pos_ == 'VERB' for x in 文[助.i + 1:t.i]))) or not any((x.pos_ == 'VERB' or (x.pos_ == 'AUX' and x.lemma_ != 'do') for x in 文 if x.i != t.i)):
            return '動'
    if 前 is not None and (前.text.lower() == 'to' and 前.tag_ == 'TO' or 前.tag_ == 'MD') and (性 == '名'):
        return '動'
    if 性 == '名' and t.dep_ in ('amod', 'compound') and (t.tag_ in ('JJ', 'NN')) and ('形' in {z for x in 表()['字'][_頭(t)] for z in x['詞']}) and (t.head.i > t.i):
        return '形'
    return 性

def _看(線: str, t, 文):
    種, _, 字串 = 線.partition(':')
    群 = 表()['線索群']
    字們 = {y for x in 字串.split() for y in (群[x[1:]] if x[0] == '@' else [x])}

    def 有(x):
        return {x.text.lower(), x.lemma_.lower(), 部._原(x.text)} & 字們
    前們 = [x for x in reversed(文[:t.i]) if x.pos_ not in ('DET', 'ADJ', 'PUNCT', 'NUM') or 有(x)][:1]
    後 = 文[t.i + 1] if t.i + 1 < len(文) else None
    if 種 == '旁':
        x = next((x for x in 文 if x.i != t.i and 有(x)), None)
        return x is not None and f'同一句有 {x.text}' or None
    if 種 == '前':
        直 = 文[t.i - 1] if t.i else None
        x = next((x for x in ([直] if 直 is not None else []) + 前們 if 有(x)), None)
        return x is not None and f'前面是 {x.text}' or None
    if 種 == '後':
        return 後 is not None and 有(後) and f'後面是 {後.text}' or None
    if 種 == '後of':
        return 後 is not None and 後.text == 'of' and '後面接 of' or None
    if 種 == '數前':
        x = next((c for c in t.children if c.dep_ == 'nummod'), None)
        return x is not None and f'前面有數量 {x.text}' or None
    if 種 == '在':
        return t.dep_ == 'pobj' and t.head.text.lower() in ('in', 'into', 'across') and (not any((c.dep_ == 'nummod' for c in t.children))) and f'{t.head.text} 那個地方' or None
    if 種 == '做':
        return t.dep_ in ('nsubj',) and 有(t.head) and f'會 {t.head.text}' or None
    if 種 == '受':
        return t.dep_ in ('dobj', 'nsubjpass') and 有(t.head) and f'被 {t.head.text}' or None
    if 種 == '連著':
        return t.i > 1 and 文[t.i - 1].text.lower() == 'a' and (文[t.i - 2].text.lower() == 'in') and (後 is None or 後.text not in ('of', 'with')) and any(({x.text.lower(), x.lemma_.lower()} & {'day', 'days', 'game', 'games', 'time', 'times', 'week', 'weeks', 'night', 'nights', 'year', 'years', 'month', 'months', 'win', 'wins'} for x in 文[:t.i])) and '幾次 in a row' or None
    if 種 == '受數':
        return 後 is not None and 後.pos_ == 'NUM' and f'後面接 {後.text} 個東西' or None
    if 種 == '被留':
        主 = next((c for c in t.children if c.dep_ in ('nsubj', 'nsubjpass')), None)
        return t.tag_ in ('VBN', 'VBD') and any((c.dep_ == 'auxpass' for c in t.children)) and (後 is not None) and (後.pos_ == 'ADP') and (主 is not None) and (主.tag_ in ('NN', 'NNP', 'PRP')) and (not any((c.pos_ == 'NUM' or c.text.lower() in ('many', 'much') for c in 主.children))) and '一樣東西被留在那裡' or None
    if 種 == '句尾有數':
        return (後 is None or 後.pos_ in ('PUNCT', 'ADP', 'ADV')) and any((x.pos_ == 'NUM' for x in 文[max(0, t.i - 3):t.i])) and (t.i > 0) and (文[t.i - 1].pos_ in ('NUM', 'NOUN')) and any((x.pos_ in ('VERB', 'AUX') for x in 文[:t.i])) and '數量後面的 left' or None
    if 種 in ('有', '主'):
        動 = t.head
        if 種 == '有' and (t.dep_ != 'dobj' or 動.lemma_ != 'have'):
            return None
        主 = 部._主詞(動)
        return 主 is not None and 主.i != t.i and set(部.型別(主.text)) & 字們 and f"主詞 {主.text} 是{'、'.join(set(部.型別(主.text)) & 字們)}" or None
    raise ValueError(f'不認得這種線索：{線}')
