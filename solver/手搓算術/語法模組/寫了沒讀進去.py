# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 題文正規
_次 = {'twice': 2, 'two': 2, 'three': 3, 'four': 4, 'five': 5}
_分 = {'half': F(1, 2), 'third': F(1, 3), 'quarter': F(1, 4), 'fourth': F(1, 4), 'fifth': F(1, 5)}
_變 = '(?:increase|decrease|change|rise|drop|reduction|gain|loss)'

def _事件行(表):
    return re.findall('(?m)^t[1-9]\\d* .+$', 表)

def 比較詞當成東西(q, 問, 表, r) -> str:
    m = re.search('(?m)^名 (\\S+) = (fewer|less|more|extra|did|does|do)\\b', 表)
    if m and re.search(f'(?m)^t\\d+ .*\\b{re.escape(m[1])}\\b', 表):
        return f"把「{m[2]}」當成一種東西（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 問兩個人只算一個(q, 問, 表, r) -> str:
    m = re.search('\\b([A-Z][a-z]+) and ([A-Z][a-z]+)\\b', 問)
    if not m or not re.search('(?i)\\b(?:combined|together|altogether|total|sum|in all)\\b', 問):
        return ''
    帳 = re.search('(?m)^問 ([^.\\s@]+)\\.', 表)
    名 = 帳 and re.search(f'(?m)^名 {re.escape(帳[1])} = ([^;\\n]+?) ;', 表)
    if 名 and 名[1].strip() in m.groups():
        return f"問 {m[1]} 和 {m[2]} 合計，表只問了 {名[1].strip()}（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 連做幾次只做一次(q, 問, 表, r) -> str:
    m = re.search('(?i)\\b(?:(twice)|(two|three|four|five|\\d+) times) (?:in succession|in a row|consecutively|one after (?:the other|another))\\b', q) or re.search('(?i)\\b(two|three|four|five|\\d+) (?:successive|consecutive) (?:times|increases|decreases|discounts|rises|drops|cuts|reductions)\\b', q)
    if m:
        字 = next((g for g in m.groups() if g)).lower()
        n = _次.get(字) or int(字)
        if len(_事件行(表)) < n and (not re.search('乘方|重複', 表)):
            return f"「{m[0]}」要做 {n} 次，表裡只有 {len(_事件行(表))} 筆事件（原答 {r.get('答')}）"
    return ''

def 問變了多少卻答變成多少(q, 問, 表, r) -> str:
    if re.search(f'(?i)\\b(?:find|calculate|determine|what (?:is|was)|by how much)\\b.{{0,12}}\\b(?:total|overall|net|combined) {_變}\\b', 問) and (帳 := re.search('(?m)^問 ([^.\\s@]+)\\.([^.\\s@]+)(?:@\\S+)?\\s*$', 表)) and re.search(f'(?m)^t0 量\\({re.escape(帳[1])}, {re.escape(帳[2])}, [1-9]', 表):
        return f"問變了多少，表問的是變化後剩多少（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 分數的對象寫明了沒照用(q, 問, 表, r) -> str:
    for m in re.finditer('(?i)\\b(half|(?:a|one)[ -](?:half|third|quarter|fourth|fifth)) (?:of )?(?:the |its |that |his |her |their )?(original|initial|starting|drained|removed|added|sold|used|spent|eaten|lost|poured|given)\\b', q):
        f = _分[re.split('[ -]', m[1].lower())[-1]]
        for t, n in re.findall('(?m)^t(\\d+) 取分\\([^,]+, [^,]+, (\\d+/\\d+)\\)', 表):
            if int(t) >= 2 and F(n) == f:
                return f"「{m[0]}」不是當下剩的幾分之幾，表卻拿剩下的來乘（原答 {r.get('答')}）"
    return ''

def 便宜的錢當成加收(q, 問, 表, r) -> str:
    for s in 題文正規.切句(q)[:-1]:
        m = re.search('(?i)\\b(?:discounted|reduced|marked down|lowered|cut) by \\$?(\\d+)\\b(?!\\s*(?:%|percent))|\\$?(\\d+)(?: dollars?)? (?:off|cheaper)\\b', s)
        n = m and (m[1] or m[2])
        率 = n and re.search(f'(?m)^t\\d+ 率\\((\\S+), \\S+, \\S+, {n}\\)', 表)
        if 率 and re.search(f'(?m)^t\\d+ 加總\\([^)]*\\b{re.escape(率[1])}\\b', 表):
            return f"「{m[0]}」是減價，表卻加進總額（原答 {r.get('答')}）：{s[:80]}"
    return ''

def 全程平均少一段(q, 問, 表, r) -> str:
    if not re.search('(?i)\\baverage\\b', 問) or not re.search('(?i)\\b(?:speed|rate|pace)\\b', 問):
        return ''
    段 = re.findall('(?i)\\b(\\d+(?:\\.\\d+)?|an?|one) (?:hours?|minutes?|h|min)\\b(?! break| rest| stop)', ' '.join(題文正規.切句(q)[:-1]))
    if len(段) >= 2 and (not re.search('(?m)^t\\d+ (?:加總|移轉|率)\\(', 表)):
        return f"問全程平均，{len(段)} 段時間沒有合起來（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 收到讀成給出(q, 問, 表, r) -> str:
    m = re.search('\\b(?:did|does|will|would) ([A-Z][a-z]+)\\b', 問)
    if not m:
        return ''
    收 = re.search(f'\\b(?:gave|gives|sent|sends|handed|hands|lent|lends|passed|passes) {m[1]} (\\d+)\\b', q)
    if 收 and (名 := re.findall(f'(?m)^名 (\\S+) = (?:{m[1]}|主) ;', 表)) and any((re.search(f'(?m)^t\\d+ 移轉\\({re.escape(x)} -> [^,]+, [^,]+, {收[1]}\\)', 表) for x in 名)):
        return f"{m[1]} 是收到 {收[1]}，表卻寫成給出去（原答 {r.get('答')}）：{收[0]}"
    return ''

def 問剩下卻原封不動(q, 問, 表, r) -> str:
    if not re.search('(?i)\\b(?:left|remain(?:s|ing)?)\\b(?! over\\b| to\\b| side| turn)', 問) or _事件行(表):
        return ''
    if (帳 := re.search('(?m)^問 ([^.\\s@]+\\.[^.\\s@]+)', 表)) and re.search(f'(?m)^t0 加總\\({re.escape(帳[1])}, ', 表):
        return f"問剩下，答的是整群（原答 {r.get('答')}）：{問[:80]}"
    if any((F(n) == F(str(r.get('答'))) for n in re.findall('(?m)^t0 量\\([^,]+, [^,]+, (\\d+(?:/\\d+)?)\\)', 表))) and re.fullmatch('\\d+(?:/\\d+)?', str(r.get('答'))) and (not re.search('(?m)^t0 (?:加總|比較|率)\\(', 表)) and (len(題文正規.切句(q)) >= 2) and (len(re.findall('\\b\\d+\\b', q)) >= 2):
        return f"問剩下，答的是一開始的數，沒有任何離開的事件（原答 {r.get('答')}）：{問[:80]}"
    return ''

def _表上的數(表) -> set:
    return {F(x) for x in re.findall('(?<![\\w.])-?\\d+(?:/[1-9]\\d*|\\.\\d+)?(?![\\w./])', '\n'.join((l.split('#')[0] for l in 表.splitlines())))}

def 幾倍沒進表(q, 問, 表, r) -> str:
    值 = _表上的數(表)
    for s in 題文正規.切句(q)[:-1]:
        for m in re.finditer('(?i)\\b(?:(half|twice)|(two|three|four|five|\\d+) times) as (?:many|much|long|far|old|tall|heavy|fast|expensive)\\b', s):
            倍 = F(1, 2) if m[1] and m[1].lower() == 'half' else F(_次.get((m[1] or m[2]).lower()) or int(m[2]))
            題數 = _表上的數(q)
            答 = _表上的數(str(r.get('答') or ''))
            乘 = {v * 倍 for v in 題數 if v}
            if not {倍, 1 / 倍} & 值 and (not {v * 倍 for v in 值 if v} & 值) and (not {a - n for a in 答 for n in 題數} & 乘):
                return f"「{m[0]}」沒進表（原答 {r.get('答')}）：{s[:80]}"
    return ''

def 免費的沒扣(q, 問, 表, r) -> str:
    值 = _表上的數(表)
    for s in 題文正規.切句(q)[:-1]:
        m = re.search('(?i)\\bthe (\\d+)(?:st|nd|rd|th)\\b[^.]*\\bfree\\b|\\b(\\d+) of (?:the|them|these|those)\\b[^.]*\\bfree\\b', s)
        幾 = re.search('(?i)\\bevery (\\d+)(?:st|nd|rd|th)\\b[^.]*\\bfree\\b', s)
        for 底, 價 in re.findall('(?m)^t\\d+ 率\\(\\S+, (\\S+), \\S+, (\\d+(?:/\\d+)?)\\)', 表):
            件 = re.search(f'(?m)^量 {re.escape(底)} = (\\d+)\\s*$', 表)
            if (m or (幾 and 件 and (int(件[1]) >= int(幾[1])))) and 件 and (str(r.get('答')) == str(int(件[1]) * F(價))):
                return f"「{(m or 幾)[0]}」，答的卻是全部付錢 {件[1]}×{價}（原答 {r.get('答')}）：{s[:80]}"
        免 = (1 if m[1] else int(m[2])) if m else 0
        if m and F(m[1] or m[2]) not in 值 and (not any((v - 免 in 值 for v in 值 & _表上的數(q) if v > 免))):
            return f"「{m[0]}」沒進表，免費的沒扣（原答 {r.get('答')}）：{s[:80]}"
    return ''

def 每份加收只收一次(q, 問, 表, r) -> str:
    for s in 題文正規.切句(q)[:-1]:
        m = re.search('(?i)\\bplus (?:a |an )?\\$?(\\d+)(?:[ -]dollars?)? [^.,]*?\\b(?:fee|charge|tax|tip)s? (?:per|for each|for every|on each) (\\w+)', s)
        底們 = re.findall(f'(?m)^t\\d+ 率\\(\\S+, (\\S+), \\S+, {m[1]}\\)', 表) if m else []
        if m and (not [b for b in 底們 if b != '1' and (not re.search(f'(?m)^量 {re.escape(b)} = 1\\s*$', 表))]):
            單 = re.search(f'(?i)\\b(\\d+)(?: \\w+)? {re.escape(m[2])}(?:e?s)\\b', q)
            if 單 and int(單[1]) > 1:
                return f"「{m[0]}」每份都要加收，表裡沒有乘（原答 {r.get('答')}）：{s[:80]}"
    return ''
檢查們 = (比較詞當成東西, 問兩個人只算一個, 連做幾次只做一次, 問變了多少卻答變成多少, 分數的對象寫明了沒照用, 便宜的錢當成加收, 全程平均少一段, 收到讀成給出, 問剩下卻原封不動, 幾倍沒進表, 免費的沒扣, 每份加收只收一次)

def 交卷前(題: str, r: dict) -> dict:
    if r.get('判') != '答' or not (表 := str(r.get('表') or '')):
        return r
    問 = 題文正規.切句(題)[-1]
    事 = re.search('(?m)^t\\d+ ', 表)
    if not 事:
        表 = '\n'.join((f'量 註{i} = {n}' for i, n in enumerate(re.findall('\\d+(?:/\\d+|\\.\\d+)?', 表))))
    for 檢查 in 檢查們 if 事 else (幾倍沒進表, 免費的沒扣):
        if (因 := 檢查(題, 問, 表, r)):
            return dict(r, 判='拒', 答=None, 因=f'【規則守門】{因}', 類='規則守門', 來源=f'交卷前·{檢查.__name__}')
    return r
