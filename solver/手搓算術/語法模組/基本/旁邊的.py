# -*- coding: utf-8 -*-
from functools import lru_cache
import 數詞
import 文法部件
import 螺旋語 as 語
from 常識 import 平分
from 基本.共用 import 反的, 是人, 是時間, 是錢, 動們, 表
_換手 = {'拿到', '交出去', '用掉', '做出', '用錢換進來', '用錢換出去', '放', '有'}
_會改意思 = ('每一個', '又一份', '比多少', '全部', '沒有', '沒說幾個', '其餘', '另外的', '接著那段')

@lru_cache(1)
def _算法的字() -> frozenset:
    return frozenset((w for 們 in 表()['算什麼的字'].values() for w in 們))

def _沒關係(段, 動的) -> bool:
    字們 = {w for k in _會改意思 for w in 表()['用處'][k]} | {'half', 'both', 'than', 'except', 'without', 'if', 'unless', 'instead', 'until', 'same', 'amount', 'number', *數詞.倍數詞, 'times'} | _算法的字()
    return not any((平分.是平分(t.text) or t.like_num or t.pos_ in ('NUM', 'SYM') or (t.dep_ == 'neg') or (t.text in '$%') or (t.text.lower() in 字們) or 反的(t) for t in 段)) and (not any((文法部件.動型(文法部件._原(t.text))[0] in 動的 for t in 段 if t.pos_ == 'VERB')))

def 沒關係(段) -> bool:
    return _沒關係(段, _換手)

def _一段(頭) -> list:
    段 = sorted(頭.subtree, key=lambda t: t.i)
    while 段 and 段[-1].is_punct:
        段.pop()
    while 段 and 段[0].is_punct:
        段.pop(0)
    return 段 if 段 and 段[-1].i - 段[0].i == len(段) - 1 else []

def _說的是價碼(t, 文) -> bool:
    掛 = t.head.head if t.head.tag_ == 'VB' and t.dep_ == 'aux' else t.head
    v = next((a for a in [掛, *掛.ancestors] if a.pos_ in ('VERB', 'AUX')), None)
    if v is None or 掛.dep_ in ('nsubj', 'nsubjpass') or v.lemma_ in 表()['說要多少的動詞'] or ('%' in 文.text):
        return True
    數的 = [c for c in v.subtree if c.i < t.i and (是錢(c) or c.lemma_ in ('point', 'dollar', 'cent'))]
    return bool(數的) and (文法部件.動型(文法部件._原(v.text))[0] not in ('交出去', '用掉') or (t.dep_ == 'prep' and any((c.dep_ == 'pobj' and any((k.dep_ == 'det' for k in c.children)) for c in t.children))))

def 旁邊的話(句, 文, 行們):
    出 = []
    for v in 動們(文, 行們):
        if v.dep_ != 'advcl' or not (段 := _一段(v)):
            continue
        首 = 段[0].text.lower()
        if 首 in 表()['理由的字'] and 段[0].dep_ in ('mark', 'advmod') and (段[0].head == v) and any((c.dep_ in ('nsubj', 'nsubjpass') for c in v.children)) and _沒關係(段[1:], _換手) and (not (首 == 'as' and any((x.text.lower() in ('as', 'same', 'much', 'many') or x.text.lower() in 數詞.倍數詞 for x in 文[:段[0].i])))):
            出.append((段, '理由'))
        elif 首 == 'to' and v.tag_ == 'VB' and _沒關係(段[1:], {'交出去', '用錢換出去', '放'}) and (not _說的是價碼(段[0], 文)):
            出.append((段, '為了'))
    for t in 文:
        if t.dep_ == 'prep' and t.text.lower() == 'for' and (t.head.pos_ in ('VERB', 'NOUN')) and ((物 := next((c for c in t.children if c.dep_ == 'pobj'), None)) is not None) and (物.pos_ == 'NOUN') and (not 是人(物)) and (not 是時間(物)) and (not 是錢(物)) and (段 := _一段(t)) and _沒關係(段[1:], _換手) and (not _說的是價碼(t, 文)):
            出.append((段, '為了'))
    for t in 文:
        if t.text.lower() == 'after' and (t.i == 0 and t.dep_ in ('mark', 'prep', 'advmod') and (t.head.dep_ == 'ROOT') and (t.head.pos_ in ('VERB', 'AUX')) and (t.dep_ != 'prep') and (文[1].text.lower() not in ('how', 'what', 'which')) or (any((c.dep_ == 'pobj' and c.text.lower() in ('that', 'this') for c in t.children)) and t.i + 2 < len(文))):
            指 = [c for c in t.children if c.dep_ == 'pobj' and c.text.lower() in ('that', 'this')] if t.dep_ == 'prep' else []
            出.append(([t, *指], '照說的先後'))
    寫過 = {v.i for v in 動們(文, 行們)}
    for t in 文:
        if t.pos_ in ('VERB', 'AUX') and t.i not in 寫過 and ({c.dep_ for c in t.children} <= {'mark', 'nsubj', 'punct', 'advmod'}) and any((c.text.lower() in ('as', 'than') for c in t.children)) and any((c.dep_ == 'nsubj' for c in t.children)) and (not any((c.dep_ == 'neg' for c in t.children))) and (文法部件._原(t.text) == 'do' or any((文法部件._原(a.text) == 文法部件._原(t.text) for a in t.ancestors))):
            出.append(([t], '說過的動作'))
    return [語.行('旁', 句[段[0].idx:段[-1].idx + len(段[-1].text)], 段[0].idx, 說) for 段, 說 in 出]

def 分哪一種(句, 行們) -> list:
    if 句.lower().split().count('for') < 2:
        return 行們
    return [x for x in 行們 if not (語.種類(x) == '旁' and 語.取欄([x], '旁')[0]['寫的'] == '為了' and 語.取欄([x], '旁')[0]['原字'].lower().startswith('for '))]
