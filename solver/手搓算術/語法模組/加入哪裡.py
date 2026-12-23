# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '加入哪裡.json').read_text(encoding='utf-8'))
_成 = '(?:\\d+(?:\\.\\d+)?(?: ?%| percent)|\\d+/\\d+|(?:a|an|one|two|three|\\d)[ -](?:half|third|quarter|fourth|fifth|sixth|eighth|tenth)s?|half|\\d+)'
_冠 = {'the', 'a', 'an', 'their', 'his', 'her', 'its', 'school', "school's"}

def _單(w: str) -> str:
    import 詞形
    return 詞形.幹(w.lower()) or w.lower()

@lru_cache(maxsize=1)
def _動() -> str:
    import 概念詞
    出 = set()
    for v in _表['歸組']:
        頭, _, 尾 = v.partition(' ')
        出 |= {f'{w} {尾}'.strip() for w in {頭, *概念詞.詞形(頭)}}
    return '(?:' + '|'.join(sorted(map(re.escape, 出), key=len, reverse=True)) + ')'

def _量(s: str, 底: F) -> F:
    s = s.replace('-', ' ')
    if re.fullmatch('\\d+', s):
        return F(s)
    if s[0].isdigit() and ('%' in s or 'percent' in s):
        return 底 * F(re.match('[\\d.]+', s)[0]) / 100
    if '/' in s:
        return 底 * F(s)
    import 量少幾成
    詞 = s.split()
    return 底 * (F(詞[0]) * 量少幾成._英分[詞[1].rstrip('s')] if 詞[0].isdigit() else 量少幾成._值(s))

def _組名(s: str) -> frozenset:
    s = re.split('\\b(?:on|in|at|this|last|for|after|before|during|and|while|when|because)\\b|[,.;]', s)[0]
    return frozenset((_單(w) for w in re.findall('[a-z]+', s) if w not in _冠))

def 算(題: str):
    低 = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', re.sub('\\s+', ' ', 題.strip())).lower()
    低 = re.sub('^if (?=' + _成 + ' of the \\d)', '', 低)
    if not 低.endswith('?') or not re.search(f'\\b{_動()}\\b', 低) or re.search('\\b(?:new|leave|leaves|left the|quit|quits|transfer\\w*|graduate\\w*|if|would|also|both|each|every|per)\\b', 低):
        return None
    低 = re.sub(', (how many )', '. \\1', 低) if '.' not in 低 else 低
    句們 = re.split('(?<=[.?!]) ', 低)
    問 = 句們[-1]
    首 = re.sub('^(?:after|when|once|if) ', '', 句們[0])
    if (m := (re.fullmatch(f'of the (\\d+) ([a-z]+)((?: (?:at|in|on) (?:an?|the) [a-z ]+)?), ({_成}) (.+)', 首) or None)):
        句們[:1] = [f'there are {m[1]} {m[2]}{m[3]}.', f'{m[4]} of the {m[2]} {m[5]}']
    elif (m := re.fullmatch(f'({_成}) of the (\\d+) ([a-z]+)((?: (?:at|in|on) (?:an?|the) [a-z]+(?: [a-z]+)??)?) ({_動()} .+)', 首)):
        句們[:1] = [f'there are {m[2]} {m[3]}{m[4]}.', f'{m[1]} of the {m[3]} {m[5]}']
    if len(句們) < 3 or re.search('\\d', 問):
        return None
    頭 = re.fullmatch('(?:(?:an?|the|there (?:are|were)|[a-z]+) )?.*?(?<![\\d.])(\\d+) ([a-z]+)(?: [a-z ]+)?\\.', 句們[0])
    if not 頭 or len(re.findall('\\d+', 句們[0])) != 1:
        return None
    T, 人 = (F(頭[1]), _單(頭[2]))
    地 = {_單(w) for w in re.findall('[a-z]+', 句們[0])} - {人} - {_單(w) for w in 'a an the there are were is has have had at in on of'.split()}
    餘, 組們, 全剩 = (T, [], True)
    子句們 = [p for s in 句們[1:-1] for p in re.split('(?:,|;)? (?:and|while|but) (?=(?:then )?' + _成 + ' of\\b)|(?<=\\.) ', s.rstrip('.'))]
    for p in 子句們:
        p = re.sub('^(?:then|later|next|after that|this year|afterwards?),? ', '', p.strip())
        if (k := re.fullmatch(f'(.+?) (?:is|was|are|were) ({_動()}) by ({_成} of .+)', p)):
            p = f'{k[3]} {k[2]} {k[1]}'
        m = re.fullmatch(f'(?P<q>{_成}) of (?:(?P<剩>the (?:remaining|other|rest of the)|the rest)(?: (?P<人1>[a-z]+))?|(?:the|these|its|his|her|their) (?P<人2>[a-z]+)|them|those) (?:then |decide to |choose to |want to )?(?:{_動()}) (?P<組>.+)', p)
        if not m:
            return None
        if (w := (m['人1'] or m['人2'])) and _單(w) != 人:
            return None
        if m['剩'] and (not 組們):
            return None
        if 組們 and (not m['剩']):
            全剩 = False
        值 = _量(m['q'], 餘 if m['剩'] else T)
        名 = _組名(m['組'])
        if 名 & 地 or re.search('\\b(?:another|other|different|elsewhere)\\b', m['組']):
            return None
        if not 名 or 值.denominator != 1 or 值 > (餘 if 全剩 else T) or any((名 == g for g, _ in 組們)):
            return None
        組們.append((名, 值))
        餘 -= 值
    if not 組們:
        return None
    k = re.match('(?:.*, )?how many (?:of the )?([a-z]+)\\b(.*)\\?$', 問)
    if not k or _單(k[1]) != 人:
        return None
    尾 = re.sub('\\b(?:after|once|when|now that)\\b.*$', '', k[2])
    尾詞 = {_單(w) for w in re.findall('[a-z]+', 尾)}
    否 = re.search("\\bnot\\b|n't\\b|\\bneither\\b|\\bno\\b|\\bwithout\\b", 尾)
    if any((w in 尾 for w in _表['一組都沒'])) or (否 and len(組們) == 1):
        if not 全剩 or not (否 or 'none' in 尾):
            return None
        return (餘, f'{T} 人，扣掉歸組的 {T - 餘}')
    配 = [(名, v) for 名, v in 組們 if 名 <= 尾詞 or (名 - {'club', 'team', 'class'} and 名 - {'club', 'team', 'class'} <= 尾詞)]
    if len(配) == 1 and (not 否):
        return (配[0][1], f"{T} 人裡歸到 {'、'.join(sorted(配[0][0]))} 的")
    if 配 or 否 or re.search(f'\\b{_動()}\\b', 尾) or re.search('\\b(?:club|team|remain|remaining|left)\\b', 尾):
        return None
    處 = {_單(w) for w in re.findall('[a-z]+', 句們[0])} - {人}
    問處 = 尾詞 - {_單(w) for w in 'are is there in at the does do have has now altogether total all were did still this of on'.split()}
    if not 問處 or not 問處 <= 處:
        return None
    return (T, f'歸組的還在原來的地方，還是 {T} 人')

def _人走了(題: str) -> bool:
    m = re.search(f'\\b{_成} of (?:the|them|its|their)\\b[^.,;?]*?\\b{_動()} (from\\b|[^.?]+)', 題, re.I)
    if not m:
        return False
    地 = {_單(w) for w in re.findall('[a-z]+', re.split('[.?] ', 題)[0].lower()) if len(w) > 2} - {'the', 'there', 'are', 'has', 'have'}
    return m[1] == 'from' or bool(re.match('(?:an?|the)? ?(?:another|other|different|new)\\b', m[1], re.I) or _組名(m[1].lower()) & 地)

def 接(題: str):
    得 = 算(題)
    if not 得:
        if _人走了(題):
            return {'判': '拒', '答': None, '因': '【漏讀】有一部分人換到別的地方（或從別處來），留在原處的有幾個沒說清楚', '表': '', '類': '漏讀', '來源': '加入哪裡'}
        return None
    import 共用線
    return 共用線._成({'判': '答', '類': '答', '因': '', '表': 得[1]}, 得[0], '加入哪裡', 得[1])
自測例 = [('A school has 720 students. One quarter of the students join the art club. How many students are in the school altogether after they join the club?', 720), ('A school has 720 students. One quarter of the students join the art club, and 20% of the remaining students join the chess club. How many students join the chess club?', 108), ('Of the 360 children at a camp, 1/3 signed up for archery. How many children are at the camp?', 360), ('A camp has 360 children. Archery was chosen by 1/3 of the children. How many children chose archery?', 120), ('A camp has 360 children. 40 of the children join another camp. How many children are at the camp?', None), ('A school has 720 students. 30 new students join the school. How many students are in the school now?', None), ('A camp has 360 children. 1/3 of the children signed up for archery and 25% of the children signed up for swimming. How many children signed up for neither?', None)]
if __name__ == '__main__':
    壞 = [(q, 期, 得) for q, 期 in 自測例 if ((得 := 算(q)) and 得[0]) != 期]
    print(*壞, sep='\n') if 壞 else None
    print(f'加入哪裡 {len(自測例) - len(壞)}/{len(自測例)}')
    raise SystemExit(1 if 壞 else 0)
