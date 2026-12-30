# -*- coding: utf-8 -*-
import re
import 補空格
import 骨架
from 基本.剖 import 剖
from 讀者寫行 import 一句, 字表
_助 = {'did', 'does', 'do', 'can', 'could', 'will', 'would', 'is', 'are', 'was', 'were', 'has', 'have', 'had'}
_不實 = {'not', "n't", 'never', 'will', 'would', 'might', 'may', 'could', 'can', 'must', 'should'}
_其中 = {'some', 'others', 'other', 'both', 'all', 'many', 'most', 'few', 'several', 'one', 'ones', 'another', 'none', 'neither', 'either', 'each'}
_沒指誰 = {'nobody', 'somebody', 'someone', 'everyone', 'everybody', 'anyone', 'nothing', 'something', 'everything'}

def _塊(t) -> tuple:
    t = _一群(t)
    前 = [c for c in t.children if c.i < t.i and c.dep_ in ('compound', 'amod')]
    return (min([c.idx for c in 前] + [t.idx]), t.idx + len(t.text.rstrip('.')))

def _一群(t):
    if t.text.lower() in 字表()['一群的字']:
        for of in (c for c in t.children if c.text == 'of'):
            if (受 := next((c for c in of.children if c.dep_ == 'pobj' and c.pos_ == 'NOUN'), None)):
                return 受
    return t

def _連(t) -> list:
    出 = [t]
    for c in t.children:
        if c.dep_ == 'conj' and c.pos_ in ('NOUN', 'PROPN', 'PRON', 'ADJ'):
            出 += _連(c)
    return 出

def _格(筆, t, 主: bool):
    if (舊 := next((代 for 代, 名 in 筆._空們.items() if 名 and 名.位 == t.idx), None)):
        return 舊
    字 = t.text.lower()
    if 字 in _沒指誰:
        return '無'
    if 字 == 'more' and (not 主):
        return 筆.空('東西', t.idx, t.text)
    冠 = next((c for c in t.children if c.i < t.i and c.text.lower() == 'the'), None)
    if 字 in ('others', 'other', 'rest', 'former', 'latter') and 冠 is not None:
        return 筆.空('誰或什麼', 冠.idx, 筆.句[冠.idx:t.idx + len(t.text)])
    of = next((c for c in t.children if c.text == 'of' and c.i > t.i), None)
    if 字 in _其中 and of is None:
        return 筆.空('誰或什麼', t.idx, t.text)
    if t.pos_ == 'NUM' and 字 not in _其中 and (of is None) and 主:
        return 筆.空('誰或什麼', t.idx, t.text)
    if 字 in _其中:
        受 = _受詞(of)
        if 受 is not None and 受.text.lower() == 'them':
            return 筆.空('誰或什麼', t.idx, 筆.句[t.idx:受.idx + 4])
        return _格(筆, 受, 主) if 字 in ('each', 'both', 'all') and 受 is not None else None
    if 字 in 字表()['代名詞']:
        代 = 字表()['代名詞'][字]
        return 筆.空('人' if '性別' in 代 and 字 != 'hers' else '誰或什麼', t.idx, t.text)
    return 筆.名(*_塊(t)) if t.pos_ in ('NOUN', 'PROPN', 'ADJ') else None

def _大類(字: str, 性: str, 類: str) -> bool:
    from 詞網帳 import wn
    return any((s.lexname() == 類 for s in wn.synsets(字, 性)[:1]))

def _受詞(t):
    return next((p for p in t.children if p.dep_ == 'pobj'), None)

def 讀(句: str) -> list:
    筆 = 一句(句, '做了讀者')
    if 句.rstrip().endswith('?') or re.search('\\bx\\b', 句):
        return []
    if (m := re.match('It (was|is) (?:an? )?(?:[a-z]+ )*?([a-z]+)\\.?$', 句)):
        if _大類(m[2], 'n', 'noun.time'):
            筆.寫('做', '無', 筆.名(*m.span(1)), '無', '無', 角色='做了')
            return 筆.行們
    主們, 文 = ({}, 骨架._剖(句))
    if not any((t.pos_ in ('VERB', 'AUX') for t in 文)):
        文 = 剖(句)
    for 動 in 文:
        if 動.dep_ == 'poss' and 動.text.lower() in 字表()['代名詞'] and (動.head.i > 動.i):
            筆.寫('做', _格(筆, 動, True), '的', 筆.名(*_塊(動.head)), '無', 角色='誰的')
            continue
        if 動.pos_ not in ('VERB', 'AUX') or 動.dep_ not in ('ROOT', 'conj', 'advcl', 'ccomp', 'relcl', 'xcomp'):
            continue
        子 = {c.dep_: c for c in 動.children}
        否 = [c for c in 動.children if c.text.lower() in _不實]
        主 = 子.get('nsubj') or 子.get('expl')
        if 主 is None and 動.dep_ in ('conj', 'xcomp') and ('nsubjpass' not in 子):
            主 = 主們.get(動.head.i)
        主們[動.i] = 主
        質 = '沒發生' if 否 or (動.dep_ == 'xcomp' and 補空格.動詞原形(動.head.text) in 字表()['還沒做的動作']) or 動.text.lower() in _不實 else ''
        樣 = 子.get('acomp') if 動.pos_ == 'AUX' else None
        名動 = 筆.名(樣.idx, 樣.idx + len(樣.text)) if 樣 is not None else 筆.名(動.idx, 動.idx + len(動.text))
        if 主 is not None and 主.text.lower() == 'it' and _大類(補空格.動詞原形(動.text), 'v', 'verb.weather'):
            筆.寫('做', '無', 名動, '無', '無', 角色='做了')
            continue
        其餘 = [c for c in 動.children if (主 is None or c.i != 主.i) and c.pos_ not in ('PUNCT', 'CCONJ', 'SCONJ', 'PART') and (c.dep_ != 'conj') and (c.text.lower() not in ('too', 'also', 'either', 'neither', 'so', 'but', *_助))]
        倒 = re.match(f"(?:So|Neither|Nor) (?:{'|'.join(_助)}) ", 句)
        if 動.text.lower() in _助 and 主 is not None and (not 其餘):
            for t in _連(主):
                if (誰 := _格(筆, t, True)) is not None:
                    筆.寫('做', 誰, 筆.空('做的事', 動.idx, 動.text), '無', '無', 角色='做了', 性質=質 if not 倒 else '')
            continue
        受, 對 = (子.get('nsubjpass') or 子.get('dobj'), 子.get('dative'))
        介 = [c for d in [動, *(c for c in 動.children if c.dep_ in ('advmod', 'prt'))] for c in d.children if c.dep_ == 'prep']
        if 對 is not None and 對.pos_ == 'ADP':
            對 = _受詞(對)
        if 'nsubjpass' in 子:
            主 = _受詞(子['agent']) if 'agent' in 子 else None
        elif 受 is None and (緊 := next((c for c in 介 if c.i == 動.i + 1 and c.text.lower() not in ('to', 'with', 'for')), None)):
            受 = _受詞(緊)
        if 對 is None:
            對 = next((p for c in 介 if (p := _受詞(c)) is not None and (受 is None or p.i != 受.i) and (not _大類(p.text.lower(), 'n', 'noun.time'))), None)
        if 受 is None and 'ccomp' in 子 and ((受幫 := next((c for c in 子['ccomp'].children if c.dep_ == 'nsubj' and c.text.lower() in ('him', 'her', 'them', 'it')), None)) is not None):
            受 = 受幫
        if 主 is None and 受 is None:
            continue
        缺受 = 動.pos_ == 'VERB' and 補空格.動詞原形(動.text) in {*補空格.配類表()['受']} - {*補空格.配類表()['主']['東西']}
        誰們 = [_格(筆, t, True) for t in _連(主)] if 主 is not None else [筆.空('人')]
        物們 = [_格(筆, t, False) for t in _連(受)] if 受 is not None else [筆.空('東西') if 缺受 else '無']
        對格 = _格(筆, 對, False) if 對 is not None else '無'
        for 誰 in 誰們:
            for 物 in 物們:
                if 誰 is not None and 物 is not None:
                    筆.寫('做', 誰, 名動, 物, 對格 or '無', 角色='做了', 性質=質)
    筆.行們 = [re.sub('^(\\(做 \\d+ \\S+ (?:"[^"]*"|\\S+)) "([^"]*)"', '\\1 \\2', x) for x in 筆.行們]
    用 = ' '.join((x for x in 筆.行們 if x.startswith('(做')))
    筆.行們 = [x for x in 筆.行們 if not x.startswith('空｜') or re.search(f"\\b{x.split('｜')[1]}\\b", 用)]
    return 筆.行們 if 用 else []
讀.__name__ = '做了讀者'
