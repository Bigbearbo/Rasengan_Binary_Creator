# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from collections import namedtuple
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
東西 = namedtuple('東西', '名 樣')
一份 = namedtuple('一份', '物 每 值 號')
幾個 = namedtuple('幾個', '物 值 號 多的')

class _認不出(Exception):
    pass

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(項: str, 文: str):
    return re.search(f'(?i){字()[項]}', 文)

def _詞們(句: str) -> list:
    import 基本
    return sorted(((int(d['位']), int(d['位']) + len(d['原字']), d['原形'].lower().split()[-1], d['型別']) for d in 語.取欄(基本.讀(句), '詞') if d['位'] != ''))

@lru_cache(1)
def _數字() -> set:
    import 數詞
    return {*數詞.整數詞()}

def _樣(文: str) -> frozenset:
    return frozenset((w for w in re.findall('[a-z-]+', 文.lower()) if w not in 字()['空話'] and w not in _數字()))

def _末(名: str) -> str:
    return 名.lower().split()[-1]

def _後面的東西(句: str, 起: int, 詞們: list) -> 東西 | None:
    if _有('介', 句[起:]):
        return None
    後們 = [d for d in 詞們 if d[0] >= 起]
    for k, (位, 迄, 名, _) in enumerate(後們):
        if k + 1 < len(後們) and 後們[k + 1][0] == 迄 + 1 and (not re.match('[A-Z]|(?:all|both|each)\\b', 句[迄 + 1:])):
            continue
        if 位 >= 起:
            中 = 句[起:位]
            的 = re.match('[a-z]+ of ([a-z]+)\\b', 句[位:])
            return 東西(名, _樣(re.sub('\\d+', '', 中)) | (frozenset({_原形(的[1])}) - {'the', 'his', 'her', 'their'} if 的 else frozenset())) if re.fullmatch("(?:\\s*[\\w'-]+)*\\s*", 中) and len(中.split()) <= 4 else None
    return None

def _同(甲: 東西, 乙: 東西) -> bool:
    import 換成問的單位
    名 = 甲.名 == 乙.名 or 甲.名 + 'ling' == 乙.名 or 乙.名 + 'ling' == 甲.名 or (not (換成問的單位._單位(甲.名) and 換成問的單位._單位(乙.名)) and len(min(甲.名, 乙.名, key=len)) > 2 and (甲.名.endswith(乙.名) or 乙.名.endswith(甲.名)))
    return 名 and (not (甲.樣 and 乙.樣 and (not 甲.樣 & 乙.樣)))

def _說了幾個(底: 東西, 們: list, 這個, 問句: str) -> bool:
    return any((y is not 這個 and y.名 and _同(東西(_末(y.名), frozenset()), 底._replace(樣=frozenset())) for y in 們)) or bool(re.search(f'(?i)\\b(?:how many|number of) (?:[a-z-]+ ){{0,3}}?{re.escape(底.名)}', 問句))

def _每(文: str) -> bool:
    from 基本.查 import 用處的字
    return any((w in 用處的字('每一個') for w in 文.split()))

def _讀(題: str):
    from .認角色 import 讀數
    句們, 們, 問 = 讀數(題.replace('—', ', '))
    份們, 個們 = ([], [])
    說剩 = bool(_有('說剩的', ' '.join(句們)))
    for i, 句 in enumerate(句們):
        if (m := re.search('\\b(?:in|on) (?:only |just )?(?:one|a single)(?: of the)? ([a-z]+)\\b', 句)) and any((x.句 == i and x.起 < m.start() and (_原形(_末(x.名)) == _原形(m[1])) for x in 們 if x.名)):
            raise _認不出('one')
        甲乙 = [x for x in 們 if x.句 == i]
        if len(甲乙) == 2 and 句.startswith('There ') and _每(句[甲乙[1].迄:]) and re.fullmatch(' (?:[a-z-]+ ){1,3}and ', 句[甲乙[0].迄:甲乙[1].起]) and (not any((_原形(w) in {_原形(v) for v in 句[甲乙[1].迄:].rstrip('.').split()[-1:]} for w in 句[甲乙[0].迄:甲乙[1].起].split()))):
            raise _認不出(甲乙[0].值)
    for i, x in enumerate(們):
        句 = 句們[x.句]
        詞們, 前, 後 = (_詞們(句), 句[:x.起], 句[x.迄:])
        if any((_有('壞的', w) for w in x.串)):
            raise _認不出(x.值)
        if not x.名 and re.match(' of (?:us|you)\\b', 後):
            x = x._replace(名='person', 型='人')
        if x.名.lower() in ('', 'one', 'ones') or x.型 == '不明':
            x = _前面有過(x, 後, 份們, 個們)
        if x.名.lower().split()[-1:] and _末(x.名) in ('type', 'kind', 'sort') and (m := re.match(' of (?:this|these|that|those|the) (?:types?|kinds?|sorts?) of ([a-z]+)\\b', 後)):
            x, 後 = (x._replace(名=_原形(m[1]), 串=[]), 後[m.end():])
        沒名 = not x.名 and (_少掉(前, 後, x) or (說剩 and bool(個們)))
        if x.型 == '錢' or (not x.名 and (not 沒名) and (not _有('一包', 前))):
            raise _認不出(x.值)
        的 = re.match("(?:[ -](?!each\\b|every\\b)[a-z'-]+){0,3}? of (?!each\\b|every\\b)((?:[a-z-]+ )?[a-z-]+)", 後)
        物 = 東西(_末(x.名), _樣(' '.join(x.串)) | (frozenset((_原形(w) for w in _樣(的[1]))) if 的 else frozenset())) if x.名 else None
        同句 = [y for y in 們 if y.句 == x.句]
        上, 下 = (max((y.迄 for y in 同句 if y.起 < x.起), default=0), min((y.起 for y in 同句 if y.起 > x.起), default=len(句)))
        每 = []
        for m in re.finditer('(?i)\\b(?:each|every|per)\\b(?: of)?', 句):
            if not 上 <= m.start() < 下 or (m.start() < x.起 and re.search('[,;] (?:and |but |while )?| and (?:then )?(?:has|had|have|there|also) ', 句[m.end():x.起]) and (not re.match('(?i)\\s*(?:By|At|In|Inside|Into|Under|From|With|On|For|During)\\b', 句[:m.start()]))):
                continue
            if m.start() < x.起 and 上 and re.search(' (?:and|plus) ', 句[m.end():x.起]) and re.search('(?i)\\b(?:in|on|at|around|inside|for|by|beside|along) $', 句[上:m.start()]):
                if _每(' '.join(句.lower().split()[:1])) and (底 := _後面的東西(句, len(句.split()[0]), 詞們)):
                    每.append(底)
                continue
            if m.start() > x.迄 and re.search('[,;.]| and | but | while | as | when | because ', 句[x.迄:m.start()]):
                continue
            if re.match('(?i) [a-z]+(?: [a-z]+)? (?:has|having|have|with|gets|getting|holds|holding) (?:the|an) (?:same|equal) (?:number|amount)\\b', 句[m.end():]):
                continue
            if re.match('(?i) (?:each|every)\\b', 句[m.end():]):
                continue
            if m.start() < x.起 and re.search('(?i)\\b(?:in|of|at|on|from)(?: (?:each|every))?(?: of)?(?: the| his| her| their)? $', 句[m.end() - 3:x.起]):
                continue
            if 下 < len(句) and m.start() > x.起 and (not 句[:m.start()].lower().endswith('per ')) and (not m[0].lower().endswith('of')) and re.fullmatch('(?: (?!and\\b|but\\b)[a-z]+){1,3} ', 句[m.end():下]):
                continue
            if re.match('(?i) (?:them|us)\\b', 句[m.end():]):
                每.append(東西('person', frozenset()))
                continue
            if (底 := _後面的東西(句, m.end(), 詞們)):
                if not (物 and 底.名 == 物.名):
                    每.append(底)
            elif not re.match('[ .,?!;]*$', 句[m.end():]) and (not _有('介', 句[m.end():].lstrip(' ,'))) and (m.start() > x.迄):
                raise _認不出(m[0])
        包 = _有('一包', 前[上:])
        各 = None if 包 and x.名 and (not 每) else _有('各', 後[:下 - x.迄 if 下 < len(句) else None])
        if 各 and 下 < len(句) and re.fullmatch('(?: [a-z]+){1,3} ', 後[各.end():下 - x.迄]):
            各 = None
        各 = 各 or _有('各在前', 前[上:]) or _有('各帶著', 前[上:])
        if 各 and (not 每 or (len(每) == 1 and _有('每段時候', 每[0].名) and any((y.起 < x.起 and y.名 for y in 同句)))):
            主 = [d for d in 詞們 if d[0] < x.起]
            跟數 = [y for y in 同句 if y.起 < x.起 and y.名]
            if _有('各帶著', 前[上:]) and 跟數:
                每.append(東西(_末(跟數[-1].名), _樣(' '.join(跟數[-1].串))))
            elif _有('每個人', 前[上:]):
                每.append(東西('person', frozenset()))
            elif 跟數 and (not re.search('[;.]', 句[跟數[-1].迄:x.起])):
                y = 跟數[-1]
                每.append(東西(_末(y.名), _樣(' '.join(y.串))))
            elif re.search('(?i)\\b(?:they|we|you)\\b', 前[上:]) and len((人 := [c for c in 個們 if 們[c.號].型 in ('人', '一群人')])) == 1:
                每.append(人[0].物)
            elif 主 and 上 == 0:
                每.append(東西(主[0][2], frozenset()))
            else:
                raise _認不出(x.值)
        if not 每 and 包 and (包.start() + 上 >= 0):
            器 = 東西(_原形(包['器']), frozenset())
            每.append(器)
            if not 物 and len((前種 := {c.物.名: c.物 for c in 個們 if c.物 and c.物.名 != 器.名})) == 1:
                物 = next(iter(前種.values()))
            if not 物 or 物.名 == 器.名:
                raise _認不出(x.值)
        if not 每 and (m := _有('一份多少', 前[上:])):
            底 = _後面的東西(句, 上 + m.start() + len(m[0].split()[0]), 詞們)
            if 底 and _說了幾個(底, 們, x, 句們[-1]):
                每.append(底)
        if not 每 and (m := re.match("(?i)(?: [a-z'-]+){1,4}? (?:in|per|on|to|for) (?:a|an|one)(?= )", 後[:下 - x.迄 if 下 < len(句) else None])):
            if (底 := _後面的東西(句, x.迄 + m.end(), 詞們)) and _說了幾個(底, 們, x, 句們[-1]):
                每.append(底)
        if not 每 and 份們 and (not _剩著(後)) and (份們[-1].號 == i - 1) and (們[i - 1].句 == x.句) and re.fullmatch("(?i)(?: [a-z'-]+){1,4}(?:,|,? and|, and) ", 句[上:x.起]) and (not _每(句[上:x.起])) and (not _有('各', 句[們[i - 1].迄:x.起 + 40])) and re.search('(?i)\\b(?:each|every)\\b', 句[:們[i - 1].起]):
            每 = 份們[-1].每
        if not 每 and 同句 and (y := next((y for y in 同句 if y.迄 == 上), None)) and y.名 and re.search('(?i)\\b(?:each|every one) of (?:the |his |her |their |my |our )?$', 句[:y.起]) and (not re.search('[;.]', 句[上:x.起])):
            每 = [東西(_末(y.名), _樣(' '.join(y.串)))]
        每 = list(dict.fromkeys(每))
        if 每:
            if not 物:
                if len((前種 := {c.物.名: c.物 for c in 個們 if c.物})) != 1:
                    raise _認不出(x.值)
                物 = next(iter(前種.values()))
            份們.append(一份(物, 每, x.值, i))
        else:
            if not 物 and (not 沒名):
                raise _認不出(x.值)
            個們.append(幾個(物, x.值 * (-1 if _少掉(前[上:], 後[:下 - x.迄 if 下 < len(句) else None], x) else 1), i, bool(_有('多的', 前[上:].split(',')[-1] + ' ' + ' '.join(x.串) + ' ' + re.split('[,.;]| and ', 後)[0]))))
    _兩樣各要幾個(句們, 們, 份們, 個們)
    有過 = lambda c: any((d.號 < c.號 and d.物 and c.物 and _同(d.物, c.物) for d in (*份們, *個們)))
    個們 = [c._replace(多的=c.多的 and c.值 > 0 and (not (_有('也有', 句們[們[c.號].句][:們[c.號].起]) and (not 有過(c))))) for c in 個們]
    個們 = _接名字(們, 個們, 份們)
    if 說剩 and (not any((c.值 < 0 for c in 個們))):
        個們 = _後面的是拿掉的(句們, 們, 個們, 份們)
    份們 = _位子坐人(份們, 個們, 句們[-1])
    個們 = _多出來的(句們, 們, 份們, 個們)
    if re.search('(?i)\\bpairs?\\b', 句們[-1]):
        raise _認不出('幾對')
    份們 = [r._replace(每=[b for b in r.每 if not any((_同(t.物, a) and any((_同(b, c) for c in t.每)) for t in 份們 if t is not r for a in r.每 if a is not b))]) for r in 份們]
    份們 = _補一年幾個月(份們, 個們)
    if any((r.號 < t.號 and r.號 >= 0 and (們[r.號].句 != 們[t.號].句 or _有('拿走前', 句們[們[t.號].句][:們[t.號].起]) or _有('一個拿走', 句們[們[t.號].句][們[r.號].迄:們[t.號].起])) and _同(r.物, t.物) and any((_同(a, b) for a in r.每 for b in t.每)) and (not _有('加的字', 句們[們[t.號].句])) for r in 份們 for t in 份們)):
        raise _認不出('每份說了兩次')
    if any((c.號 >= 0 and _有('每人都', 句們[們[c.號].句][:們[c.號].起]) for c in 個們)):
        raise _認不出('each')
    人 = {c.物.名 for c in 個們 if 們[c.號].型 in ('人', '一群人')}
    if len(人) == 1 and 'person' not in 人 and (not any((b.名 == 'person' for r in 份們 for b in r.每))):
        份們 = [r._replace(物=r.物._replace(名=next(iter(人)))) if r.物.名 == 'person' else r for r in 份們]
    for c in list(個們):
        全們 = [d for d in 個們 if d is not c and d.號 < c.號 and (d.值 > c.值 > 0) and _同(d.物, c.物) and (們[d.號].句 != 們[c.號].句)]
        if c.多的 or not 全們 or ((加 := _有('加的字', 句們[們[c.號].句][:們[c.號].起])) and (not _有('裝滿那幾個', 加[0]))) or (not any((r.號 >= 0 and 們[r.號].句 == 們[c.號].句 and any((_同(b, c.物) for b in r.每)) for r in 份們))):
            continue
        if not _有('只問那幾個', 句們[-1]):
            raise _認不出('其他的沒說')
        個們 = [d for d in 個們 if d not in 全們]
    個們 = _只問這幾個(句們, 們, 份們, 個們)
    個們 = _只算他的(句們, 們, 份們, 個們)
    重 = set()
    for c in list(個們):
        x, k = (們[c.號], (c.物.名, c.值))
        if k in 重 and (x.句 == len(句們) - 1 or re.search('(?i)\\b(?:the|all|these|those|his|her|their|both) $', 句們[x.句][:x.起])):
            個們.remove(c)
        重.add(k)
    return (句們, 份們, 個們, 問, len(份們) + len(個們))

def _只問這幾個(句們: list, 們: list, 份們: list, 個們: list) -> list:
    末 = len(句們) - 1
    if _有('又發生', 句們[末]):
        return 個們
    問的 = [c for c in 個們 if c.號 >= 0 and 們[c.號].句 == 末 and (c.值 > 0) and (not c.多的) and c.物 and any((_同(b, c.物) for r in 份們 for b in r.每))]
    return [d for d in 個們 if d.號 < 0 or 們[d.號].句 == 末 or (not d.物) or (not any((_同(d.物, c.物) for c in 問的)))]

def _只算他的(句們: list, 們: list, 份們: list, 個們: list) -> list:
    import 基本
    from 基本.查 import 查行
    料們 = [查行(list(基本.讀(x))) for x in 句們]
    名們 = [{d['原形'] for d in 料.全部('詞') if d['型別'] == '人' and 料.全部('提到', 號=d['號'], 怎麼='名字')} for 料 in 料們]
    有代 = [any((料.是代(r['誰']) for r in 料.全部('角'))) for 料 in 料們]
    誰 = 名們[-1] or (set().union(*名們) if 有代[-1] else set())
    if len(誰) != 1:
        return 個們
    句 = lambda c: 們[c.號].句
    人們有 = [b for r in 份們 if r.號 >= 0 and {v['原形'] for v in 料們[句(r)].動們} <= {'have'} for b in r.每 if _是人(b.名)]
    if any((c.物 and c.值 > 1 and (們[c.號].型 in ('人', '一群人')) and _同(b, c.物) for b in 人們有 for c in 個們 if c.號 >= 0)):
        raise _認不出('只問一個人')
    同份 = lambda c: c.號 >= 0 and c.物 and (c.值 > 0) and any((_同(b, c.物) for r in 份們 for b in r.每))
    他做 = lambda k: 名們[k] == 誰 and any((料們[k].誰(v['號'], '主') and all((料們[k].字(h) in 誰 for h in 料們[k].誰(v['號'], '主'))) for v in 料們[k].動們))
    他的 = [c for c in 個們 if 同份(c) and 他做(句(c)) and (not c.多的)]
    if not 他的 or any((c.號 >= 0 and (c.值 < 0 or c.多的) and 名們[句(c)] & 誰 for c in 個們)):
        return 個們
    return [c for c in 個們 if c in 他的 or not 同份(c) or 名們[句(c)] or 有代[句(c)] or (not any((_同(c.物, d.物) for d in 他的)))]

def _少掉(前: str, 後: str, x) -> bool:
    後 = re.split('[,;.]| and | but | when | so ', 後)[0]
    return bool(_有('拿走前', 前) and (not _有('各的', 後)) or (_有('剩前', 前) and _有('剩後', 後)) or _有('剩了', 後) or _有('拿走後', 後))

def _位子坐人(份們: list, 個們: list, 問句: str) -> list:
    問字 = {_原形(w) for w in re.findall('[a-z]+', 問句.lower())}
    出 = []
    for r in 份們:
        人 = [w for w in {*r.物.樣, *(c.物.名 for c in 個們 if c.物)} & 問字 if _是人(w)] if _有('坐一個人', r.物.名) and r.物.名 not in 問字 else []
        出.append(r._replace(物=東西(人[0], frozenset())) if len(人) == 1 else r)
    return 出

def _剩著(後: str):
    段 = re.split('[,;.]| and | but | because ', 後)[0]
    return _有('剩著', 段) or _有('多出來', 段)

def _多出來的(句們: list, 們: list, 份們: list, 個們: list) -> list:
    出 = []
    for c in 個們:
        x = 們[c.號]
        多 = x.句 < len(句們) - 1 and _剩著(句們[x.句][x.迄:]) and any((_同(r.物, c.物) for r in 份們)) and (not any((d.值 > 0 and d.號 != c.號 and _同(d.物, c.物) for d in 個們)))
        if 多 and (not (_有('問全部', 句們[-1]) or (not _有('剩著', re.split('[,;.]| and ', 句們[x.句][x.迄:])[0]) and _有('問一共有', 句們[-1])))):
            if not _有('去掉的字', 句們[-1]):
                raise _認不出(c.值)
            多 = False
        出.append(c._replace(值=abs(c.值), 多的=True) if 多 else c)
    return 出

def _前面有過(x, 後: str, 份們: list, 個們: list):
    字們 = re.findall('[a-z]+', re.split('[,;.]| (?:in|inside|on|of|from|with|per|each|every|to|into|for|at|by) ', 後)[0].lower())[:4]
    if x.名 and any((_原形(w) == _末(x.名) for w in 字們)) and (x.名.lower() not in ('one', 'ones')):
        return x
    for w in 字們:
        if any((f.物 and f.物.名 == _原形(w) for f in (*份們, *個們))):
            return x._replace(名=_原形(w), 型='東西', 串=[])
    return x._replace(名='', 型='', 串=[]) if x.名.lower() in ('one', 'ones') else x

def _後面的是拿掉的(句們: list, 們: list, 個們: list, 份們: list) -> list:
    出 = []
    for c in 個們:
        x = 們[c.號]
        句 = 句們[x.句]
        點 = [0, *(m.end() for m in re.finditer('[,;] | and | but ', 句)), len(句)]
        段 = next((句[a:b] for a, b in zip(點, 點[1:]) if a <= x.起 < b))
        前 = sum((d.值 for d in 出 if _同(d.物, c.物)))
        整 = any((_同(r.物, c.物) for r in 份們 if r.號 < c.號))
        if 前 and c.值 > 0 and (x.句 != 們[出[-1].號].句) and (not c.多的) and (not _有('加的字', 段)) and (not 前 > c.值):
            raise _認不出(c.值)
        列著 = bool(出) and 們[出[-1].號].句 == x.句 and re.fullmatch(',? (?:and )?|, ', 句[們[出[-1].號].迄:x.起])
        出.append(c._replace(值=-c.值, 多的=False) if not 列著 and (前 > c.值 or (not 前 and 整)) and (not _有('加的字', 段)) else c)
    return 出

def _接名字(們: list, 個們: list, 份們: list) -> list:
    出, 改 = ([], {})
    for c in 個們:
        前們 = [d for d in 出 if d.值 > 0]
        if c.物 is None:
            if not 前們:
                raise _認不出(c.值)
            c = c._replace(物=前們[-1].物._replace(樣=frozenset()))
        elif c.值 < 0 and (not any((_同(c.物, d.物) for d in [*前們, *份們]))):
            人們 = [d for d in 前們 if 們[d.號].型 in ('人', '一群人')]
            if 們[c.號].型 not in ('人', '一群人') or len(人們) != 1:
                raise _認不出(c.值)
            改[人們[0].物.名] = c.物.名
        出.append(c)
    return [c._replace(物=c.物._replace(名=改.get(c.物.名, c.物.名))) for c in 出]

def _兩樣各要幾個(句們: list, 們: list, 份們: list, 個們: list) -> None:
    成 = []
    for c in 個們:
        x = 們[c.號]
        if c.物 and (m := _有('不同種都有', 句們[x.句][x.迄:])) and (底 := 東西(_原形(m['底']), frozenset())) and any((d.物 and 們[d.號].句 != x.句 and _同(d.物, 底) for d in 個們)):
            成.append((c, 一份(c.物, [底], abs(c.值), c.號)))
    if len(成) > 1:
        for c, r in 成:
            個們.remove(c)
            份們.append(r)

@lru_cache(512)
def _原形(w: str) -> str:
    import 詞形
    return 詞形.幹(w.lower()) or w.lower()

def _一共(物: 東西, 份們: list, 個們: list, 用: set, 走過=(), 只有一個=frozenset()) -> F | None:
    直 = [c for c in 個們 if _同(c.物, 物)]
    來 = [r for r in 份們 if _同(r.物, 物) and r not in 走過]
    if (說明 := [r for r in 來 if r.物.樣 & 物.樣]):
        來 = 說明
    if not 來:
        if not 直:
            return None
        用 |= {c.號 for c in 直}
        if (和 := sum((c.值 for c in 直))) <= 0:
            raise _認不出(和)
        return 和
    合 = F(0)
    for r in 來:
        乘 = r.值
        for 底 in r.每:
            if 底.名 == 物.名:
                raise _認不出(底.名)
            if (幾 := _一共(底, 份們, 個們, 用, (*走過, r), 只有一個)) is None:
                if 底.名 not in 只有一個:
                    raise _認不出(底.名)
                幾 = 1
            乘 *= 幾
        用.add(r.號)
        合 += 乘
    if 直:
        if not all((c.多的 or c.值 < 0 for c in 直)):
            raise _認不出(物.名)
        用 |= {c.號 for c in 直}
        合 += sum((c.值 for c in 直))
    return 合

def _一種底配一種(份們: list, 個們: list) -> bool:
    for c in 個們:
        if sum((any((_同(c.物, 底) for 底 in r.每)) for r in 份們 if not any((_同(r.物, c.物) for _ in 'x')))) > 1:
            底們 = [r for r in 份們 if any((_同(c.物, 底) for 底 in r.每))]
            if len({tuple(sorted(底.樣)) for r in 底們 for 底 in r.每 if _同(c.物, 底)}) > 1 or (len({r.物.名 for r in 底們}) == 1 and all((not r.物.樣 for r in 底們))):
                return False
    return True

def _問的(句們: list, 問: tuple, 份們: list, 個們: list):
    問句 = 句們[-1]
    m = re.search("(?i)\\b(?:how many|number of) ((?:[a-z'-]+ )*?)", 問句)
    詞們 = _詞們(問句)
    if m:
        起 = m.end()
        東 = _後面的東西(問句, 起, 詞們)
        if 東 and _單複(東.名, 份們, 個們):
            問的 = 東
        elif 份們 and (not 東 or re.match('(?i)\\s*(?:total |altogether |in all |of them )*(?:will|would|did|does|do|can|could|are|were|is|should|must)\\b', 問句[起:]) or 東.名 == 'total'):
            物們 = {r.物.名: r.物 for r in 份們 if not any((_同(r.物, 底) for s in 份們 for 底 in s.每))}
            if len(物們) != 1:
                raise _認不出('問什麼')
            問的 = 東西(next(iter(物們)), frozenset())
        else:
            raise _認不出('問什麼')
        後 = 問句[起:]
    elif (t := re.search('(?i)\\bhow (?:much time|long)\\b', 問句)):
        import 換成問的單位
        時 = [r.物 for r in 份們 if (u := 換成問的單位._單位(r.物.名)) and u.dim == '時間']
        if len(時) != 1:
            raise _認不出('問多久')
        問的, 後 = (東西(時[0].名, frozenset()), 問句[t.end():])
    else:
        raise _認不出('問什麼')
    每 = None
    if (e := re.search('(?i)\\b(?:each|every|per)\\b(?: of)?', re.split('(?i) if | when ', 後)[0])):
        位 = len(問句) - len(後) + e.end()
        每 = _後面的東西(問句, 位, 詞們)
        if not 每 and 問句[位:].strip(' ?.!'):
            raise _認不出('每個什麼')
        if not 每:
            raise _認不出('每個什麼')
    return (問的, 每)

def _單複(名: str, 份們: list, 個們: list) -> bool:
    問 = 東西(名, frozenset())
    return any((_同(問, r.物) or any((_同(問, 底) for 底 in r.每)) for r in 份們)) or any((_同(問, c.物) for c in 個們))

def _兩個人(題: str) -> bool:
    import 基本
    from .認角色 import 讀數
    句們, 們, _ = 讀數(題)
    主 = set()
    for x in 們:
        段 = re.split('[,;] |\\band\\b|\\bif\\b', 句們[x.句][:x.起])[-1]
        主 |= set([d['原字'].split("'")[0] for d in 語.取欄(基本.讀(句們[x.句]), '詞') if d['型別'] == '人' and d['原字'][:1].isupper() and re.search(f"\\b{re.escape(d['原字'])}\\b", 段)][:1])
    return len({w for w in 主 if w.lower() not in ('mr', 'mrs', 'ms', 'dr')}) > 1

def _是人(名: str) -> bool:
    import 文法部件
    return bool({'人', '一群人'} & {*文法部件.型別(名)})

def _補一年幾個月(份們: list, 個們: list) -> list:
    import 換成問的單位
    是時 = lambda 名: (u := 換成問的單位._單位(名)) and u.dim.endswith('時間') or 名 == 'quarter'
    底們 = {b.名 for r in 份們 for b in r.每 if 是時(b.名)}
    久 = [c for c in 個們 if c.物 and 是時(c.物.名)]
    if len(底們) != 1 or len(久) != 1 or 久[0].物.名 in 底們 or any((r.物.名 in 底們 for r in 份們)):
        return 份們
    底, 大 = (底們.pop(), 久[0].物.名)
    倍 = F(4) if (底, 大) == ('quarter', 'year') else F(1, 3) if (底, 大) == ('quarter', 'month') else F(52) if (底, 大) == ('week', 'year') else 換成問的單位.倍(大, 底)
    return 份們 if not 倍 else [*份們, 一份(東西(底, frozenset()), [東西(大, frozenset())], F(倍), -1)]

def _說了幾段時間(底: 東西, 份們: list, 個們: list) -> bool:
    return any((_同(c.物, 底) for c in 個們)) or any((_同(r.物, 底) for r in 份們))

def _只是做了(題: str, 句們: list, 份們: list, 個們: list) -> bool:
    import 接基本行
    import 是誰的
    from 常識 import 兩半
    底 = {b.名 for r in 份們 for b in r.每}
    們 = [c for c in 個們 if c.物.名 in 底]
    幾句 = [們句(題, x.號) for x in (*個們, *份們)]
    是做的 = lambda 行: len((動們 := [d['原形'] for d in 語.取欄(行, '動')])) == 1 and (是誰的.只是弄一弄(動們[0], 們[0].物.名) or 動們[0] in 兩半.變成())
    if len(們) > 1 and 是做的(接基本行.基本行(句們[們句(題, 們[0].號)])):
        return False
    for c in 們[1:] if len(們) > 1 else ():
        if 幾句.count((第 := 們句(題, c.號))) > 1 or 第 == len(句們) - 1 or 第 == 們句(題, 們[0].號):
            continue
        句 = 句們[第]
        行 = 接基本行.基本行(句)
        是什麼樣 = {d['原形'] for d in 語.取欄(行, '動')} == {'be'} and (not re.match('(?i)there\\b', 句))
        if (是做的(行) or 是什麼樣) and (not any((d['哪種'] == '又一份' for d in 語.取欄(行, '用處')))):
            return True
    return False

def _只問其中一次(題: str, 句們: list, 份們: list, 個們: list) -> bool:
    import 接基本行
    底 = {b.名 for r in 份們 for b in r.每}
    們 = [c for c in 個們 if c.物.名 in 底]
    動 = lambda 句: {d['原形'] for d in 語.取欄(接基本行.基本行(句), '動')} - {'do'}
    問動 = 動(句們[-1])
    if len(們) < 2 or len(問動) != 1 or 問動 & {'have', 'be', 'hold', 'contain', 'need'}:
        return False
    是 = [bool(動(句們[們句(題, c.號)]) & 問動) for c in 們]
    return any(是) and (not all(是))

def _說得準(句們: list, 份們: list, 個們: list) -> bool:
    import 換成問的單位
    問句 = re.split('(?i)\\bhow (?=many|much|long)', 句們[-1])[-1]
    全 = ' '.join(句們)
    if any(((u := 換成問的單位._單位(底.名)) and u.dim.endswith('時間') and (not _說了幾段時間(底, 份們, 個們)) for r in 份們 for 底 in r.每)) or _有('問的不能有', 問句):
        return False
    if len({m['號'] for m in re.finditer(字()['兩個代號'], 全)}) > 1 or _有('自己也算', 全):
        return False
    問字 = {_原形(w) for w in re.findall('[a-z]+', 問句.lower())}
    樣們 = [t.樣 for t in (*(底 for r in 份們 for 底 in r.每), *(c.物 for c in 個們), *(r.物 for r in 份們))]
    有 = {w for 樣 in 樣們 for w in 樣}
    提 = {w for w in 有 if w in 問字 or _原形(w) in 問字}
    物名 = {t.名 for t in (*(底 for r in 份們 for 底 in r.每), *(c.物 for c in 個們), *(r.物 for r in 份們))}
    同名 = {}
    for t in (*(底 for r in 份們 for 底 in r.每), *(c.物 for c in 個們), *(r.物 for r in 份們)):
        同名.setdefault(t.名, []).append(t.樣)
    if any((any((樣 & 提 - 物名 for 樣 in 們)) and any((樣 - 物名 and (not 樣 & 提 - 物名) for 樣 in 們)) for 們 in 同名.values())):
        return False
    if any((c.多的 for c in 個們)) and (_有('問後來的', 問句) or any((re.search(f'(?i)\\bin the {底.名}', 問句) for r in 份們 for 底 in r.每))):
        return False
    return not any((c.多的 and any((_同(c.物, r.物) for r in 份們)) for c in 個們)) or bool(_有('問一共有', 句們[-1]) or _有('問全部', 句們[-1]))

def _綁(份們: list, 個們: list) -> tuple:
    底名 = [底.名 for r in 份們 for 底 in r.每]
    if len(底名) == len(set(底名)):
        return (份們, 個們)
    份們, 個們 = (list(份們), list(個們))
    for j, r in enumerate(份們):
        for i, c in enumerate(個們):
            if c.號 == r.號 - 1 and len(r.每) == 1 and (c.物.名 == r.每[0].名) and (sum((d.物.名 == c.物.名 for d in 個們)) > 1):
                牌 = frozenset({f'#{c.號}'})
                份們[j], 個們[i] = (r._replace(每=[r.每[0]._replace(樣=牌)]), c._replace(物=c.物._replace(樣=牌)))
    return (份們, 個們)

def 們句(題: str, 號: int) -> int:
    from .認角色 import 讀數
    return 讀數(題.replace('—', ', '))[1][號].句

def _拿走說清楚(題: str, 句們: list, 份們: list, 少: list, 剩) -> bool:
    from .認角色 import 讀數
    全, 問句 = (' '.join(句們), 句們[-1])
    if _有('壞的', re.split('(?i)\\bhow (?=many|much)', 問句)[-1]):
        return False
    們 = 讀數(題.replace('—', ', '))[1]
    for i, 句 in enumerate(句們[:-1] if len(句們) > 1 else 句們):
        if _有('全用上', 句):
            continue
        點 = [0, *(m.end() for m in re.finditer('[,;] | and | but ', 句)), len(句)]
        for a, b in zip(點, 點[1:]):
            if _有('去掉的字', 句[a:b]) and a and re.match('(?:then |also )?(?:[a-z]+ed|broke|died|went|got|fell)\\b(?! (?:a|an|the|some|several|his|her|their|away|out) )', 句[a:b]) and any((們[c.號].句 == i and 們[c.號].起 < a for c in 少)):
                continue
            if _有('去掉的字', 句[a:b]) and (not any((x.句 == i and a <= x.起 < b for x in 們)) or re.search('(?i)\\b(?:1|one|some|several|a few) ', re.sub(f"(?i){字()['一些人']}", '', 句[a:b]))):
                return False
    if not 少:
        多出 = [m[0] for x in 們 if (m := _剩著(句們[x.句][x.迄:]))] if _有('問全部', 問句) else []
        for 段 in 多出:
            全 = 全.replace(段, '', 1)
        return not _有('剩字', re.sub(f"(?i){字()['剩字不算']}", '', 全)) or bool(剩)
    if _有('問拿走的', re.split('(?i) if | when ', 問句)[0]) and (not _有('剩字', 問句)) and (not re.search('(?i)\\bhow many (?:people|kids|children|friends|boxes)\\b', 問句)):
        return False
    if any((re.search(f'(?i)\\bin (?:that|this|the|one|each) (?:[a-z]+ )?{b.名}\\b', re.split('(?i)\\bhow (?=many|much)', 問句)[-1]) for r in 份們 for b in r.每)):
        return False
    return bool(_有('剩字', 全) or 剩)

def _沒用到的不相干(份們: list, 個們: list, 用: set, 句們: list, 只看份: bool) -> bool:
    名 = lambda f: {f.物.名, *(b.名 for b in getattr(f, '每', ()))}
    全 = [*份們, *個們]
    有用 = {n for f in 全 if f.號 in 用 for n in 名(f)} | {_原形(w) for w in re.findall('[a-z]+', 句們[-1].lower())}
    全文 = ' '.join(句們)
    if any((re.search(f'(?i)\\b(?:each|every|per|a) {n}\\b', 全文) for f in 個們 if f.號 not in 用 for n in 名(f))):
        return False
    return all((f.值 > 0 and (not 只看份 or f in 份們) and (not getattr(f, '多的', False)) and (not any((_同(東西(a, frozenset()), 東西(b, frozenset())) for a in 名(f) for b in 有用))) for f in 全 if f.號 not in 用))

def _同時做得完(題: str, 問的: 東西) -> bool:
    import 換成問的單位
    單 = 換成問的單位._單位(問的.名)
    return bool(單 and 單.dim == '時間' and _有('一起進行', 題))

def _閒話不看(題: str) -> str:
    段 = re.split('(?<=[.!]) (?=[A-Z])', 題)
    if not any((_有('沒數就不管', 句) for 句 in 段[:-1])):
        return 題
    from .認角色 import 讀數
    數過 = {_末(x.名) for x in 讀數(題)[1] if x.名}
    數字 = _數字() | {'half', 'both', 'some', 'several', 'all', 'another', 'double', 'twice'}
    閒 = [i for i, 句 in enumerate(段[:-1]) if _有('沒數就不管', 句) and (not _有('變了', 句)) and (not re.search('\\d', 句)) and (not 數過 & {_原形(w) for w in re.findall('[a-z]+', 句.lower())}) and (not 數字 & set(re.findall('[a-z]+', 句.lower())))]
    return ' '.join((句 for i, 句 in enumerate(段) if i not in 閒))

def _只問幾份(題: str) -> tuple:
    import 數詞
    頭, 尾 = (題[:題.rstrip().rfind('. ') + 1], 題[題.rstrip().rfind('. ') + 1:])
    if not (m := _有('只問幾份', 尾)):
        return (題, None)
    幾 = m['幾'].lower()
    值 = F(幾) if 幾.isdigit() else F(數詞.整數詞()[幾]) if 幾 in _數字() else 數詞.分數值[幾.split()[-1]]
    return (f"{頭}{尾[:m.start()]}the {m['器']}{尾[m.end():]}", (值, _原形(m['器'].lower())))

def _算(題: str) -> tuple:
    題, 只 = _只問幾份(_閒話不看(題))
    句們, 份們, 個們, 問, 共 = _讀(題)
    if 只:
        幾個盒 = [c for c in 個們 if c.物.名 == 只[1]]
        其他 = [c for c in 個們 if c.物.名 != 只[1]]
        if len(幾個盒) != 1 or len(份們) + len(其他) != 1 or (份們 and 只[1] not in {b.名 for b in 份們[0].每}):
            return (None, '')
        總份 = 幾個盒[0].值
        只幾 = 只[0] if 只[0] >= 1 else 只[0] * 總份
        if 只幾 > 總份 or 只幾.denominator != 1:
            return (None, '')
        if 其他:
            得 = 其他[0].值 / 總份 * 只幾
            問的 = {_原形(w) for w in re.findall('[a-z]+', re.split('(?i)\\bhow many ', 句們[-1])[-1].lower())}
            return (str(得), f'{其他[0].值} ÷ {總份} × {只幾}') if 得.denominator == 1 and 其他[0].物.名 in 問的 and _有('一樣大', 題) else (None, '')
        個們 = [幾個盒[0]._replace(值=只幾)]
    if any((len({b.名 for b in r.每 if _是人(b.名)}) > 1 for r in 份們)):
        return (None, '')
    if 共 < 2 or _兩個人(題) or (not _說得準(句們, 份們, 個們)) or _只是做了(題, 句們, 份們, 個們) or _只問其中一次(題, 句們, 份們, 個們):
        return (None, '')
    問的, 每 = _問的(句們, 問, 份們, 個們)
    if 每 and 每.名 not in {t.名 for t in (*(c.物 for c in 個們), *(b for r in 份們 for b in r.每))} and (len((人 := [c.物 for c in 個們 if c.物.名 == 'person'])) == 1) and _是人(每.名):
        每 = 人[0]
    if (沒 := (問的.樣 - {w for t in (*(r.物 for r in 份們), *(c.物 for c in 個們), *(底 for r in 份們 for 底 in r.每)) for w in t.樣})):
        說過 = {w for w in re.findall('[a-z-]+', ' '.join(句們 if re.search('(?i) if ', 句們[-1]) else 句們[:-1]).lower())}
        if not all((w in 說過 or any((len(v) > 3 and w.endswith(v) for v in 說過)) for w in 沒)):
            return (None, '')
        問的 = 問的._replace(樣=問的.樣 - (沒 - 說過))
    if _同時做得完(題, 問的):
        return (None, '')
    份們, 個們 = _綁(份們, 個們)
    用 = set()
    少 = [c for c in 個們 if c.值 < 0]
    問原來 = _有('問原來', 句們[-1])
    if 問原來:
        個們, 少 = ([c._replace(值=abs(c.值), 多的=c.多的 or c.值 < 0) for c in 個們], [])
    剩 = None if 問原來 else _有('問剩', re.split('(?i)\\bhow (?=many|much|long)', 句們[-1])[-1])
    if not 問原來 and (not _拿走說清楚(題, 句們, 份們, 少, 剩)):
        return (None, '')
    直 = [c for c in 個們 if _同(c.物, 問的)]
    用掉的 = [r for r in 份們 if _同(r.物, 問的)]
    if 剩 and _有('真的問剩', 句們[-1]) and (每 is None) and 用掉的 and 直 and (sum((c.值 for c in 直)) > 0) and (not any((c.多的 for c in 直))):
        if len(用掉的) != 1 or (not _有('用掉', 句們[們句(題, 用掉的[0].號)]) and _有('加的字', 句們[們句(題, 用掉的[0].號)])):
            return (None, '')
        用了 = _一共(問的, 份們, [c for c in 個們 if c not in 直], 用)
        用 |= {c.號 for c in 直}
        得, 怎麼 = (sum((c.值 for c in 直)) - 用了, '一共 − 每份幾個 × 幾份')
        if 得 < 0:
            return (None, '')
    elif 剩 and (not 少):
        return (None, '')
    elif 每 is None and any((_同(r.物, 問的) for r in 份們)):
        from .認角色 import 問的樣沒說過
        if 問的樣沒說過(句們[:-1], 句們[-1]) or not _一種底配一種(份們, 個們):
            return (None, '')
        這個 = frozenset(re.findall('(?i)\\b(?:the|this|that|his|her|their|my|our|your|a|an)(?: whole| entire| full)? ([a-z]+)\\b', 句們[-1].lower()))
        得, 怎麼 = (_一共(問的, 份們, 個們, 用, (), 這個), '每份幾個 × 幾份')
    elif 每 is None:
        底們 = [r for r in 份們 if any((_同(底, 問的) for 底 in r.每))]
        if len(底們) != 1 or len(底們[0].每) != 1 or any((_同(c.物, 問的) for c in 個們)):
            return (None, '')
        if _問的不是那些(句們) or _不知道拿哪裡的(題, 句們, 個們):
            return (None, '')
        總 = _一共(底們[0].物, [r for r in 份們 if r is not 底們[0]], 個們, 用)
        用.add(底們[0].號)
        from .認角色 import 後面只講一份
        得, 怎麼 = (None if 總 is None or 後面只講一份(題) else 總 / 底們[0].值, '一共 ÷ 每份幾個')
    elif not any((_同(r.物, 問的) and any((_同(底, 每) for 底 in r.每)) for r in 份們)):
        if not _有('一樣分', 題) and 份們:
            return (None, '')
        總, 幾 = (_一共(問的, 份們, 個們, 用), _一共(每, 份們, 個們, 用))
        from .認角色 import 分的那幾個, 只分一部分
        from .每次一樣多 import 那幾天做的
        分一部分 = 只分一部分(題) or 分的那幾個(題) or (any((那幾天做的(s) for s in 句們[:-1])) and len([c for c in 個們 if _同(c.物, 問的)]) > 1)
        分一部分 = 分一部分 or (len([c for c in 個們 if _同(c.物, 問的)]) > 1 and any((_剩的有寫幾個(s) for s in 句們[:-1])))
        得, 怎麼 = (None if 總 is None or not 幾 or 分一部分 else 總 / 幾, '一共 ÷ 幾份')
    else:
        return (None, '')
    if 得 is None or 得 < 0 or (not _沒用到的不相干(份們, 個們, 用, 句們, '幾份' in 怎麼 and '÷' in 怎麼)) or (得.denominator != 1 and 每 is None and ('÷' in 怎麼)) or ('÷ 幾份' in 怎麼 and 得.denominator != 1):
        return (None, '')
    return (str(得), 怎麼)

def _剩的有寫幾個(句: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    行 = 接基本行.基本行(句)
    有數 = {d['跟'] for d in 語.取欄(行, '數') if d['原字'][:1].isdigit()}
    return any((m['修'].lower() == 'remaining' and m['號'] in 有數 for m in 語.取欄(行, '修')))

def _問的不是那些(句們: list) -> bool:
    from 基本 import 讀
    from .認角色 import 問的樣沒說過
    行 = 讀(句們[-1])
    if any((d['情形'] in ('沒做', '不能') for d in 語.取欄(行, '動'))):
        return True
    說過 = {_原形(w) for s in 句們[:-1] for w in re.findall('[a-z]+', s.lower())}
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    問 = {d['跟'] for d in 語.取欄(行, '數') if d['值'] == 'x'}
    受 = {r['誰'] for r in 語.取欄(行, '角') if r['角色'] == '受' and r['誰'] in 詞 and (r['誰'] not in 問) and (詞[r['誰']]['單複'] == '多')}
    return any((_原形(詞[h]['原字'].lower().split()[-1]) not in 說過 for h in 受)) or bool(受 and 問的樣沒說過(句們[:-1], 句們[-1], 受詞也看=True))

def _不知道拿哪裡的(題: str, 句們: list, 個們: list) -> bool:
    from 基本 import 讀
    return any((c.值 > 0 and any((d['原形'] == 'take' and d['情形'] == '發生' for d in 語.取欄(讀(句們[k]), '動'))) for c in 個們 if (k := 們句(題, c.號)) > 0 and any((d.號 != c.號 and _同(d.物, c.物) and (們句(題, d.號) < k) for d in 個們))))

def _問哪一份(題: str) -> str:
    return re.sub(f"(?i){字()['一個裡']}", '\\g<介> each ', 題) if _有('一樣分', 題) else 題

def _沒說數的如果(題: str, 只丟否定: bool=False) -> str:
    m = re.search('\\bIf ([^,.?]+), (?=how )', 題)
    return 題 if not m or (只丟否定 and (not _有('否定', m[1]))) or re.search('\\d', m[1]) or {w for w in re.findall('[a-z]+', m[1].lower())} & (_數字() | {'some', 'half', 'twice', 'double', 'another', 'several'}) else 題[:m.start()] + 題[m.end()].upper() + 題[m.end() + 1:]

def 答(題: str) -> tuple:
    if not 題.replace('—', ', ').isascii() or not 題.rstrip().endswith('?') or _有('不碰', _沒說數的如果(_只問幾份(_閒話不看(題))[0])) or _有('放回來', 題) or _有('幾乘幾', 題):
        return (None, '')
    from .認角色 import 沒做的
    if 沒做的(題) or __import__('做幾個用掉多少').說了料可是沒做(題):
        return (None, '')
    from . import 平分
    if 平分.自己也分(題):
        return (None, '')
    try:
        return _算(_問哪一份(_沒說數的如果(題, True)))
    except _認不出:
        return (None, '')
