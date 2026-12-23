# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from collections import Counter
from fractions import Fraction as F
import 寫了沒讀進去
import 數量正規
import 題文正規
from 題面改寫 import 題面正規化
_分數分子樣 = '[-\\s]?(?:half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)\\b|/\\d'
_沒真的發生樣 = '\\b(?:would|could|should|if|unless|plans?|planned|wants?|wanted|hopes?|hoped|promised?|promises|intends?|going to|needs?|needed|expects?)\\b'

def 表上出現的數(表們) -> set:
    值 = set()
    for 表 in 表們:
        for s in re.findall('(?<![\\w.])-?\\d+(?:\\.\\d+)?(?:/\\d+)?', str(表)):
            try:
                值.add(abs(F(s)))
            except (ValueError, ZeroDivisionError):
                pass
    return 值

def 是一句題(q: str) -> bool:
    return len([s for s in 題文正規.切句(q.strip()) if s.strip()]) == 1

def 沒進表的題給數(q: str, 表們, 含問句: bool=False) -> list:
    import 每句出事實
    值 = 表上出現的數(表們)
    缺 = []
    句們 = 每句出事實._句們(題面正規化(q))
    for s in 句們 if 含問句 else 句們[:-1]:
        for x in 每句出事實._數們(s):
            if x[2] is None or re.match(_分數分子樣, s[x[1]:], re.I):
                continue
            n = abs(F(x[2]))
            百 = bool(re.match('\\s*(?:%|percent)', s[x[1]:], re.I))
            候 = {n}
            if (m分 := re.search('(\\d+)/$', s[:x[0]])) and n:
                候 |= {F(int(m分.group(1))) / n, 1 - F(int(m分.group(1))) / n}
            if 百:
                候 |= {n / 100, 1 - n / 100, 1 + n / 100} | {1 / v for v in (n / 100, 1 - n / 100, 1 + n / 100) if v}
            if not 候 & 值:
                缺.append(str(x[2]))
    return 缺

def 重讀答的要用到每個數(q: str, r: dict) -> dict:
    if r.get('判') != '答' or os.environ.get('指揮前置_回退全消費', '1') == '0':
        return r
    缺 = 沒進表的題給數(q, [r.get('表') or ''])
    if not 缺:
        return r
    return {'判': '拒', '答': None, '因': f"【回退沒消費】回退路答 {r.get('答')}，題給的數 {缺} 沒進表", '表': r.get('表') or '', '類': '回退沒消費', '來源': r.get('來源')}

def 這句一定要讀進表(s: str) -> bool:
    try:
        import 骨架 as _骨k
        for w in re.findall("(?<![A-Za-z'])[a-z]{3,}(?![A-Za-z'])", s):
            if not _骨k._已知(w):
                return True
    except Exception:
        pass
    if re.search(_沒真的發生樣, s, re.I):
        return False
    import 吸附 as _吸
    if _吸.原地動作句(s):
        return False
    if re.search('(?i)\\b\\d+(?:\\.\\d+)?%? (?:of (?:the|them|these|those|her|his|their)|out of)\\b', s):
        return True
    try:
        import 骨架
        骨 = 骨架.骨架(s)
        return bool(骨 and 骨['動義'] == '改' and 骨['數們'])
    except Exception:
        return False
_方向待定動詞快取 = None

def 是動了所問物但方向不明的句(s: str, 問句: str) -> bool:
    global _方向待定動詞快取
    import json
    from pathlib import Path
    import 骨架
    import 每句出事實
    if _方向待定動詞快取 is None:
        import 概念詞
        表 = Path(__file__).resolve().parent / '英文階梯' / '概念表_分' / '移轉_得失.jsonl'
        _方向待定動詞快取 = {w for l in open(表, encoding='utf-8') if (d := json.loads(l)).get('細類') == '移轉·方向待定' and re.fullmatch('[a-z]+', d.get('詞') or '') for w in [d['詞'], *概念詞.詞形(d['詞'])]}
    if re.search(_沒真的發生樣, s, re.I):
        return False
    try:
        骨 = 骨架.骨架(s)
    except Exception:
        return False
    if not 骨 or (骨.get('動') or '').lower() not in _方向待定動詞快取 or (not 骨.get('物')):
        return False
    物 = 每句出事實._幹(str(骨['物']).lower())
    return any((每句出事實._幹(w) == 物 for w in re.findall('[a-z]+', 問句.lower())))

def 是動了所問物的被動句(s: str, 問句: str) -> bool:
    try:
        import 骨架
        骨 = 骨架.骨架(s)
    except Exception:
        return False
    if not 骨 or not 骨.get('被動') or (not (骨.get('主體') or {}).get('數')) or (not 骨.get('物')):
        return False
    import 每句出事實
    物 = 每句出事實._幹(str(骨['物']).lower())
    return any((每句出事實._幹(w) == 物 for w in re.findall('[a-z]+', 問句.lower())))

def 沒人讀的句(q: str, 表們, 已登=frozenset()) -> str | None:
    import 每句出事實
    值 = 表上出現的數(表們)
    for i, s in enumerate(每句出事實._句們(q)[:-1]):
        數 = []
        for x in 每句出事實._數們(s):
            if (i, x[0]) in 已登:
                數.append(True)
                continue
            if x[2] is None or re.match(_分數分子樣, s[x[1]:], re.I):
                continue
            n = abs(F(x[2]))
            百 = bool(re.match('\\s*(?:%|percent)', s[x[1]:], re.I))
            數.append(n in 值 or (百 and (n / 100 in 值 or 1 - n / 100 in 值 or 1 + n / 100 in 值)))
        if 數 and (not any(數)) and 這句一定要讀進表(s):
            return s
        if 數 and (not any(數)) and 是動了所問物但方向不明的句(s, 每句出事實._句們(q)[-1]):
            return s
        if 數 and (not all(數)) and 是動了所問物的被動句(s, 每句出事實._句們(q)[-1]):
            return s
    return None

def 拿出來沒從原處扣(q: str, 表) -> str:
    import 每句出事實 as M
    句們 = M._句們(q)
    名 = {v.strip(): k for k, v in re.findall('(?m)^名 (\\S+) = ([^;\\n]+?)\\s*(?:;|$)', str(表))}
    for i, s in enumerate(句們[:-1]):
        m = re.match('(?:Then |Later,? |Next,? )?([A-Z][a-z]+) (?:takes? out|took out|removes?|removed|pulls? out|pulled out) \\d', s)
        if not m or m[1] not in 名 or re.search(f'\\b{m[1]}\\b', ' '.join(句們[:i]) + ' ' + 句們[-1]) or re.search('\\bfrom (?:his|her|their)\\b', s):
            continue
        if re.search(f'移轉\\({re.escape(名[m[1]])}(?:@\\S+)? -> 外', str(表)):
            return f'{m[1]} 是從別處拿出來的，表上沒從原處扣'
    return ''

def 把人數當成物的數量(q: str, 表) -> str:
    import 吸附 as _A
    import 每句出事實 as M
    典 = _A._詞典()
    物名 = dict(re.findall('(?m)^名 (物\\d+) = ([^;\\n]+?)\\s*(?:;|$)', str(表)))
    身 = ' '.join(M._句們(q)[:-1])
    for 物, n in re.findall('(?m)^t\\d+ 量\\([^,]+, (物\\d+), (\\d+(?:\\.\\d+)?)\\)', str(表)):
        if 物名.get(物) and re.search(f'(?<![\\w.]){re.escape(n)} (?:[a-z]+ )?{re.escape(物名[物].strip().split()[-1])}', 身):
            continue
        for m in re.finditer(f'(?<![\\w.]){re.escape(n)} ([a-z]+)\\b', 身):
            w = m.group(1).lower()
            名詞 = 物名.get(物, '').strip().lower().split()
            if '吸附·常用集體' in 典.get((w,), []) and M._幹(w) not in {M._幹(' '.join(名詞))} | ({名詞[0], M._幹(名詞[-1])} if len(名詞) == 2 else set()):
                return f'題身 {n} {w} 是人數，表上當成 {物名.get(物, 物)} 的量'
    return ''

def 有容器沒說裝幾個(表) -> bool:
    字 = str(表)
    物名們 = dict(re.findall('(?m)^名 (物\\d+) = ([^;]+?)\\s*;', 字))
    for 名 in 物名們.values():
        mo = re.match('(.+?) of (.+)$', 名)
        if mo and mo.group(2).strip() in 物名們.values() and (not re.search('(?m)^\\S*\\s*率\\(', 字)):
            return True
    return False

def 單獨答卻有數沒進表的來源(q: str, 表們) -> list:
    import 每句出事實
    答的 = [(源, 表) for 源, 表, r in 表們 if r.get('判') == '答']
    if len(答的) != 1:
        return []
    源, 表 = 答的[0]
    表數 = 表上出現的數([表])
    for s in 每句出事實._句們(q)[:-1]:
        for x in 每句出事實._數們(s):
            if x[2] is None or re.match(_分數分子樣, s[x[1]:], re.I):
                continue
            n, 百 = (abs(F(x[2])), bool(re.match('\\s*(?:%|percent)', s[x[1]:], re.I)))
            if not (n in 表數 or (百 and (n / 100 in 表數 or 1 - n / 100 in 表數 or 1 + n / 100 in 表數))):
                return [源]
    return []

def 拿掉漏讀的表(q: str, 表們, 簿) -> list:
    import 樹讀者 as _樹
    import 每句出事實
    漏源 = [源 for 源, 表, r in 表們 if r.get('判') == '答' and 有容器沒說裝幾個(表)]
    整題讀源 = {'每句出事實'} if 簿 is not None and getattr(簿, '整題讀', None) else set()
    漏源 += [源 for 源, 表, r in 表們 if r.get('判') == '答' and isinstance(表, str) and (源 not in 整題讀源 and (_樹.移轉句沒進表(q, 表) or _樹.問處帳沒事件(q, 表)) or 把人數當成物的數量(q, 表) or 每句出事實.外人當持有(q, 表) or 拿出來沒從原處扣(q, 表))]
    return [(源, 表, r) for 源, 表, r in 表們 if 源 not in 漏源]

def 物名被切斷的表(答們) -> list:
    return [x for x in 答們 if re.search('(?m)^名 物\\d+ = [-–/%.,]', x[1] or '')]

def _守門字表() -> dict:
    import 問句讀法
    return 問句讀法.載().get('樹讀者守門') or {}

def _問率卻答總量(q, 問, 表, r) -> str:
    m問 = re.search('(?m)^問 (\\w+)\\s*$', 表)
    if m問 and re.search('(?i)\\b(?:per|an?|each|every) (?:second|minute|hour|day|week|month|year)\\b|\\bhourly\\b|\\bdaily\\b', 問) and re.search(f'(?m)^t\\d+ 率\\({re.escape(m問.group(1))},', 表):
        return f"問句問率、表問的是率的總量（原答 {r.get('答')}）：{問[:80]}"
    return ''

def _把做完的工作讀成收到(q, 問, 表, r) -> str:
    詞 = _守門字表().get('剩工作問', [])
    m剩 = next((m for w in 詞 if (m := re.search(f'(?i)\\b{re.escape(w)} ([a-z]+)', 問))), None)
    if m剩 and '移轉(外 ->' in 表 and re.search(f'(?i)\\b{re.escape(m剩.group(1)[:4])}[a-z]*ed\\b', q[:len(q) - len(問)]):
        return f"問「{m剩.group(0)}」是工作剩多少，題身做了的那筆讀成收到（原答 {r.get('答')}）"
    return ''

def _問剩下卻只有得到(q, 問, 表, r) -> str:
    事行 = [L for L in 表.splitlines() if re.match('t\\d+ ', L) and (not re.match('t\\d+ (?:量|率)\\(', L))]
    剩 = (_守門字表().get('剩下問') or []) + ['remaining']
    m主 = re.search('(?m)^問 ([^.\\s@]+)\\.', 表)
    收全是主 = bool(m主) and all((re.match(f't\\d+ 移轉\\([^,]*-> {re.escape(m主.group(1))},', L) for L in 事行))
    if 剩 and 事行 and (收全是主 or all((re.match('t\\d+ 移轉\\(外 ->', L) for L in 事行))) and re.search('(?i)\\b(?:' + '|'.join(map(re.escape, 剩)) + ')\\b(?! over\\b| to\\b)', 問):
        return f"問剩下，帳上卻只有得到事件、沒有任何移出（原答 {r.get('答')}）：{問[:80]}"
    問帳 = re.search('(?m)^問 ([^.\\s@]+)\\.([^\\s@]+)', 表)
    if 剩 and 問帳 and re.search('(?i)\\b(?:remain(?:s|ing)?|left)\\b(?! over\\b| to\\b)', 問) and (not any((問帳[1] in L and 問帳[2] in L for L in 事行))):
        未知 = set(re.findall('(?m)^量 (\\S+) = \\?', 表))
        for 誰, 物, 量 in re.findall('(?m)^t0 量\\(([^,]+), ([^,]+), ([^)\\s]+)\\)', 表):
            if 量 in 未知 and any((re.match(f't\\d+ (?:移轉|取分)\\({re.escape(誰)} -> 外, {re.escape(物)},', L) for L in 事行)):
                return f"問剩下，問的那本帳沒動過，拿走的那筆沒接上（原答 {r.get('答')}）：{問[:80]}"
    return ''

def _從零個拿走一份(q, 問, 表, r) -> str:
    零 = set(re.findall('(?m)^量 (\\S+) = 0\\s*$', 表))
    for 誰, 物 in re.findall('(?m)^t\\d+ 取分\\(([^,]+) -> 外, ([^,]+),', 表):
        起 = re.search(f'(?m)^t0 量\\({re.escape(誰)}, {re.escape(物)}, ([^)\\s]+)\\)', 表)
        if 起 and 起[1] in 零 | {'0'} and (not re.search(f'(?m)^t\\d+ \\S+\\([^\\n]*-> {re.escape(誰)}, {re.escape(物)},', 表)):
            return f"拿走的那一份是從 0 個裡拿的，沒接到前面那堆（原答 {r.get('答')}）：{問[:80]}"
    return ''
_分母字 = {'half': 2, 'halves': 2, 'third': 3, 'quarter': 4, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}
_分子字 = {'a': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9}
_幾分之幾樣 = re.compile('(?i)\\b(' + '|'.join(_分子字) + '|\\d)[ -](halves|half|(?:third|quarter|fourth|fifth|sixth|seventh|eighth|ninth|tenth)s?)\\b(?= (?:of|is|are|was|were)\\b)')

def _一路上剩多少(表) -> set:
    帳, 出 = ({}, set())
    for 誰, 物, n in re.findall('(?m)^t0 量\\(([^,]+), ([^,]+), (-?\\d+(?:/\\d+)?)\\)', 表):
        帳[誰, 物] = F(n)
    for 給, 收, 物, n in re.findall('(?m)^t\\d+ 移轉\\((.+?) -> ([^,]+), ([^,]+), (\\d+(?:/\\d+)?)\\)', 表):
        for 誰, 向 in ((給, -1), (收, 1)):
            if (誰, 物) in 帳:
                帳[誰, 物] += 向 * F(n)
                出.add(帳[誰, 物])
    return 出

def _幾分之幾沒進表(q, 問, 表, r) -> str:
    值 = 表上出現的數([表])
    for s in 題文正規.切句(q)[:-1]:
        for m in _幾分之幾樣.finditer(s):
            子, 母 = (_分子字.get(m[1].lower()) or int(m[1]), _分母字[m[2].lower().removesuffix('s') if m[2].lower() != 'halves' else 'halves'])
            f = F(子, 母)
            if 子 < 母 and (not {f, 1 - f, 1 + f, 1 / f, 1 / (1 - f), F(母)} & 值) and (not {v * x for v in 值 | {F(60)} | _一路上剩多少(表) for x in (f, 1 - f) if v} & 值):
                return f"「{m[0]}」沒進表（原答 {r.get('答')}）：{s[:80]}"
    return ''

def _兩個專名併成一帳(q, 問, 表, r) -> str:
    for m併 in re.finditer('(?m)^名 \\S+ = ([a-z]+) ; (?:人|物|位置)', 表):
        w = m併.group(1)
        專 = {x.group(1) for x in re.finditer(f'\\b([A-Z][a-z]+) {w.capitalize()}s?\\b', q)}
        if len(專) >= 2:
            return f"題身兩個專名（{'／'.join(sorted(專))} {w.capitalize()}）被表併成一帳「{w}」（原答 {r.get('答')}）"
    return ''

def _容器沒接到裡面的東西(q, 問, 表, r) -> str:
    import 每句出事實
    try:
        import 教材
        容器句 = 教材.找('容器裝量')['觸發']['句型']['容器句']
    except Exception:
        容器句 = None
    if not 容器句 or re.search('(?m)^t\\d+ 率\\(', 表):
        return ''
    名表 = {m.group(2).strip(): m.group(1) for m in re.finditer('(?m)^名 (\\S+) = ([^;]+?) ; ', 表)}
    for m容 in re.finditer(容器句, q[:len(q) - len(問)], re.I):
        c, x = (每句出事實._幹(m容['c'].lower()), 每句出事實._幹(m容['x'].lower()))
        接 = any((re.search(f'\\b{re.escape(名表[c])}\\b', L) and re.search(f'\\b{re.escape(名表[x])}\\b', L) for L in 表.splitlines() if re.match('t\\d+ ', L))) if c in 名表 and x in 名表 else True
        問幹 = {每句出事實._幹(w) for w in re.findall('[a-z]+', 問.lower())}
        if x not in 問幹 or c in 問幹:
            continue
        if c != x and (not 接) and re.search(f'(?m)^t\\d+ (?:移轉|量)\\([^)]*\\b{re.escape(名表[c])}\\b', 表):
            return f"題身「{m容.group(0)}」，表上 {c} 帳沒接到 {x}（每{c}幾個{x}沒讀到）（原答 {r.get('答')}）"
    return ''

def _問兩人沒寫合計(q, 問, 表, r) -> str:
    import 教材
    if re.match('^How (?:many|much) .+? (?:do|did|will) both [A-Z][a-z]+ and [A-Z][a-z]+ ', 問) and (not 教材.規則('並列集合').合計(問)):
        return f"問 both A and B 沒寫合計詞，合計或各自分不清（原答 {r.get('答')}）"
    return ''

def _問好幾樣卻只算一樣(q, 問, 表, r) -> str:
    import 教材
    import 每句出事實
    集 = 教材.規則('並列集合').物集合(問)
    if not 集:
        return ''
    _鍵 = lambda x: ' '.join((每句出事實._幹(w) for w in x.strip().lower().split()))
    表物 = {_鍵(x) for x in re.findall('(?m)^名 \\S+ = ([^;]+?) ; ', 表)}
    if len({_鍵(w) for w in 集} & 表物) >= 2 and (not re.search('(?m)^(?:t\\d+ )?加總\\(', 表)):
        return f"問句所求是物的集合（{'、'.join(集)}），表只綁到一個物、沒有加總（原答 {r.get('答')}）"
    return ''

def _把分配詞當成持有者(q, 問, 表, r) -> str:
    非 = set(_守門字表().get('非實體首詞') or [])
    m非 = next((m for m in re.finditer('(?m)^名 \\S+ = ([^;]+?) ; (?:人|位置)', 表) if m.group(1).split()[0].lower() in 非), None)
    return f"表把分配詞「{m非.group(1)}」當成持有者（原答 {r.get('答')}）" if m非 else ''

def _期末的量讀成起始(q, 問, 表, r) -> str:
    import 每句出事實
    期 = _守門字表().get('期後狀態') or []
    if not 期 or not re.search('(?m)^t[1-9]\\d* ', 表):
        return ''
    起值 = {m.group(1) for m in re.finditer('(?m)^t0 量\\([^,]+, [^,]+, ([\\d.]+)\\)', 表)}
    for s in re.split('(?<=[.!?])\\s+', q.strip())[:-1]:
        m期 = re.match('(?i)(?:' + '|'.join(map(re.escape, 期)) + ')\\s+(?:\\S+\\s+){1,2}?[a-z]+,\\s*(.*)$', s)
        if m期 and {str(x[2]) for x in 每句出事實._數們(m期.group(1))} & 起值:
            return f"期末狀態句的量讀成起始量（原答 {r.get('答')}）：{s[:80]}"
    return ''

def _刪掉不相干的句(q: str) -> str:
    return 題文正規.屬性干擾(題文正規.住距干擾(題文正規.關係子句拆(q)))

def _一句題有數沒進表(q, 問, 表, r) -> str:
    if not (str(r.get('來源') or '').startswith('世界事實') and 是一句題(q)):
        return ''
    缺 = 沒進表的題給數(_刪掉不相干的句(q), [表], 含問句=True)
    return f"一句題的題給數 {缺[0]} 沒進世界事實表（原答 {r.get('答')}）" if 缺 else ''

def _寫兩次只進表一次的數(題, 表) -> set:
    import 每句出事實
    體計 = Counter((str(x[2]) for s in re.split('(?<=[.!?])\\s+', 題.strip())[:-1] for x in 每句出事實._數們(s)))
    表計 = Counter()
    for L in 表.splitlines():
        if (m量 := re.match('量 \\S+ = (\\d+(?:\\.\\d+)?)\\b', L)):
            表計[m量.group(1)] += 1
        elif re.match('t\\d+ ', L):
            註 = L.split('#', 1)[1] if '#' in L else ''
            表計.update([str(x[2]) for t in re.findall('"([^"]+)"', 註) for x in 每句出事實._數們(t)] + re.findall('×(\\d+(?:\\.\\d+)?)', 註) if 註 else re.findall('(?<![\\w.])(\\d+(?:\\.\\d+)?)(?=\\))', L.split('#')[0]))
    return {v for v, n in 體計.items() if n > 表計.get(v, 0)}

def _乘除過才進表(x, s, 表) -> bool:
    import 每句出事實
    return any((re.search(f'(?m)^(?:量 \\S+ = |t\\d+ [^#\\n]*\\D){re.escape(str(x[2] * y[2]))}(?![\\w./])', 表) or (y[2] and (F(x[2]) / F(y[2])).denominator == 1 and re.search('(?m)^t\\d+ 重複\\(', 表) and re.search(f'(?m)^量 \\S+ = {re.escape(str(F(x[2]) / F(y[2])))}\\s*$', 表)) for y in 每句出事實._數們(s) if y[0] != x[0]))

def _有一筆得失沒進表(q, 問, 表, r) -> str:
    import 問句讀法
    import 每句出事實
    題 = _刪掉不相干的句(q)
    缺, 少 = (沒進表的題給數(題, [表]), _寫兩次只進表一次的數(題, 表))
    if not 缺 and (not 少):
        return ''
    m問物 = re.search('(?i)\\bhow (?:many|much) ([a-z]+)', 問)
    問幹 = 每句出事實._幹(m問物.group(1)) if m問物 else None
    方向 = 每句出事實._方向()
    保管 = set((問句讀法.載().get('擁有保管') or {}).get('保管動詞') or [])
    略 = set(_守門字表().get('數後略詞') or [])
    for s in 每句出事實._句們(題面正規化(q))[:-1]:
        for x in 每句出事實._數們(s):
            後 = [w for w in re.findall('[a-z]+', s[x[1]:x[1] + 40].lower())[:3] if w not in 略][:1]
            前 = re.findall('[A-Za-z]+', s[:x[0]])[-2:]
            if (str(x[2]) in 缺 or str(x[2]) in 少) and 問幹 and 後 and (每句出事實._幹(後[0]) == 問幹) and re.fullmatch('\\d+', str(x[2])) and (str(x[2]) != str(r.get('答'))) and re.search('(?m)^t\\d+ ', 表) and any((w.lower() in 方向 for w in 前)) and (not set(map(str.lower, 前)) & 保管) and 這句一定要讀進表(s) and (not _乘除過才進表(x, s, 表)):
                return f"問的物有一筆得失 {x[2]} 沒進表（原答 {r.get('答')}）：{s[:80]}"
            if str(x[2]) in 缺 and 每句出事實._不及物向(s[x[1]:x[1] + 60].split(',')[0], 只舊=True):
                return f"不及物得失句的數 {x[2]} 沒進表（原答 {r.get('答')}）：{s[:80]}"
    return ''
_說狀況 = {'地方動': 'leave|leaves|left|enter|enters|entered|join|joins|joined|board|boards|boarded|exit|exits|exited|quit|quits|reach|reaches|reached', '代': 'them|it|him|her|us|me|they|one|another|more|some more', '丟了就不在': 'jobs?|positions?|lives|life|seats?|places?|spots?', '搭車的地方': 'station|stop|terminal|airport|platform|dock|pier|port|harbor|stand', '不是受詞': 'in|on|at|to|into|onto|from|of|off|out|away|up|down|over|back|by|with|without|for|around|through|across|after|before|during|and|but|then|now|again|home|here|there|together|early|late|today|yesterday|tomorrow|later|inside|outside|who|that|which|is|are|was|were|as|than'}

def 說自己的事(句: str, 問: str, 題: str):
    問m = re.match('(?i)how many ([a-z]+) (?:(?:are|were) (?:there )?(?:in|on|at) |(?:does|do|did) (?:the|a|an) [a-z]+ have)', 問.strip())
    m = 問m and re.match(f'^(?:Then )?(\\d+) (?:of the )?{問m[1]} ((?:are |were |also |often |always )*)([a-z]+)(?: (.+?))?[.!]?$', 句.strip())
    if not m:
        return None
    正在, 動, 後 = (m[2], m[3], m[4] or '')
    表 = _說狀況
    if re.match('(?:is|are|was|were|has|have|had)$', 動) or (正在.strip().endswith(('are', 'were')) and (not 動.endswith('ing'))):
        return None
    if re.match('to (?:another|a different|other)\\b', 後):
        return None
    來歷 = re.match('from (?:[A-Z]|other |different |the same |[a-z]+ famil)', 後) and 動 in ('come', 'comes', 'came')
    物 = re.match(f"(?:(their|his|her|its|the|a|an|some|no|new|two|\\d+) )?((?:[A-Za-z-]+ )*?)([A-Za-z]+)(?= (?:{表['不是受詞']}|last|every|each|this)\\b|$)", 後)
    if 來歷:
        return int(m[1])
    if not 物 or (re.match(f"(?:{表['不是受詞']}|every|each|last|this|next|{表['代']})\\b(?! [a-z]+s\\b)", 後) and (not 物[1])):
        return None
    頭 = 物[3].lower()
    地們 = {w.lower() for w in re.findall('(?i)\\b(?:in|on|at) (?:the |a |an )?([a-z]+)', 題)} | {w.lower() for w in re.findall('(?i)\\b(?:a|an|the) ([a-z]+) (?:has|have|had)\\b', 題)}
    if 頭 in 地們 or re.fullmatch(表['代'], 頭) or re.fullmatch(表['丟了就不在'], 頭):
        return None
    if re.fullmatch(表['地方動'], 動) and 物[1] not in ('their', 'his', 'her', 'its'):
        return None
    if 動 in ('take', 'takes', 'took', 'catch', 'catches', 'caught') and re.search('\\b(?:bus|train|taxi|plane|boat|ferry|cab)\\b', 後):
        if re.search(f"\\b(?:{表['搭車的地方']})\\b", 問.lower()) or not re.search('\\bto (?:school|work|class)\\b', 後):
            return None
    return int(m[1])

def 搭車走了(句: str, 問: str):
    m = re.match('(?:Then )?(\\d+) (?:of the )?[a-z]+ (?:take|takes|took|catch|caught|board|boarded) (?:a|an|the) (?:[a-z]+ )?(?:bus|train|taxi|plane|boat|ferry|cab)\\b', 句.strip())
    return int(m[1]) if m and re.search(f"\\b(?:in|on|at) (?:the |a )?(?:[a-z]+ )?(?:{_說狀況['搭車的地方']})\\b", 問.lower()) else None

def _把自己的事當成進出(q, 問, 表, r) -> str:
    import 每句出事實
    句們 = 每句出事實._句們(q)
    try:
        答 = F(str(r.get('答')))
    except (ValueError, ZeroDivisionError):
        return ''
    for i, s in enumerate(句們[:-1]):
        n, 走 = (說自己的事(s, 句們[-1], q), 搭車走了(s, 句們[-1]))
        if n is None and 走 is None:
            continue
        別 = [F(x[2]) for j, t in enumerate(句們[:-1]) if j != i for x in 每句出事實._數們(t)]
        if 走 is not None:
            if any((答 == b + 走 for b in 別)):
                return f"{走} 是搭車離開，不是進來（原答 {r.get('答')}）：{s[:80]}"
            continue
        真別 = [F(x[2]) for j, t in enumerate(句們[:-1]) if j != i and 說自己的事(t, 句們[-1], q) is None for x in 每句出事實._數們(t)]
        if any((答 in (a + b, a - b) for ia, a in enumerate(真別) for ib, b in enumerate(真別) if ia != ib)):
            continue
        if any((答 in (b + n, b - n) for b in 別)):
            return f"{n} 是在說那幾個自己的事，不是進來或離開（原答 {r.get('答')}）：{s[:80]}"
    return ''

def _折扣同一邊卻改了價(q, 問, 表, r) -> str:
    import 世界事實
    if 世界事實.問旁邊的東西(q):
        return '這個價錢是另一樣東西的，問的那樣沒說多少錢'
    if 世界事實.沒說是哪邊的價(q):
        return '沒說這個價錢是折扣前還是折扣後，問原價答不出來'
    邊 = 世界事實.價的兩邊(q)
    if 邊 and 邊[1] == 邊[2] and (str(邊[0]) != str(r.get('答'))):
        return f"題目給的 {邊[0]} 和問的都是折扣{邊[1]}的價錢，不該再算（原答 {r.get('答')}）"
    return ''

def _每第幾個沒進表(q, 問, 表, r) -> str:
    import 數詞
    值 = 表上出現的數([表])
    for m in re.finditer('(?i)\\bevery (?:([a-z]+)|(\\d+)(?:st|nd|rd|th)) (?!of\\b)[a-z]+', q):
        n = 數詞.分母值.get(m[1].lower()) if m[1] else int(m[2])
        句 = q[q.rfind('. ', 0, m.start()) + 1:].split('. ')[0]
        if re.search('(?i)\\b(?:pay|spend|cost)\\b', 問) and (not re.search('(?i)\\b(?:free|half|off|discount\\w*|extra|costs?|dollars?|cents?)\\b|[$%]', 句)):
            continue
        if n and m[1] != 'half' and (not {F(n), F(1, n)} & 值):
            return f"每第 {n} 個一次沒進表（原答 {r.get('答')}）：{m[0]}"
    return ''
_小檢查們 = (_每第幾個沒進表, _把自己的事當成進出, _折扣同一邊卻改了價, _問率卻答總量, _把做完的工作讀成收到, _問剩下卻只有得到, _從零個拿走一份, _幾分之幾沒進表, _兩個專名併成一帳, _容器沒接到裡面的東西, _問兩人沒寫合計, _問好幾樣卻只算一樣, _把分配詞當成持有者, _期末的量讀成起始, _一句題有數沒進表, _有一筆得失沒進表) + 寫了沒讀進去.檢查們

def 沒把題目用完就改拒(q: str, r: dict) -> dict:
    if r.get('判') != '答':
        return r
    import 每句出事實
    表 = str(r.get('表') or '')
    問 = (每句出事實._句們(q) or [q])[-1]
    for 檢查 in _小檢查們:
        if (因 := 檢查(q, 問, 表, r)):
            return {'判': '拒', '答': None, '因': f'【規則守門】{因}', '表': 表, '類': '規則守門', '來源': r.get('來源')}
    return r
_期間副詞 = {'monthly': 'month', 'weekly': 'week', 'daily': 'day', 'yearly': 'year'}
_物主動 = '(?:has|have|is|travels?|moves?|goes|runs?|drives?|holds?|weighs?|costs?)'

def 問句沒用到(q: str, 表: str) -> str:
    句們 = [s for s in 題文正規.切句(q.strip()) if s.strip()]
    if len(句們) < 2:
        return ''
    if (漏 := (_所問物只說有一些(q, 句們) or _倍數說得不準(句們) or _占比的母群沒給數(句們))):
        return 漏
    if not 表:
        return ''
    if (漏 := (_問句的數沒進表(句們, 表) or _問的期間沒換算(q, 句們[-1], 表) or _問平均卻答合計(句們[-1], 表))):
        return 漏
    return '' if '問 圖形所求' in 表 else _問的東西沒給數(句們)

def _所問物只說有一些(q, 句們) -> str:
    if not re.search('\\d', 數量正規.正規(q)[0]) and (物 := re.search('(?i)\\bhow many ([a-z]+)', 句們[-1])) and re.search(f'(?i)(?<!as )\\b(?:a few|several|some|many|a lot of|lots of|plenty of) (?:[a-z]+ )?{物[1]}\\b', ' '.join(句們[:-1])):
        return 物[1]
    return ''

def _倍數說得不準(句們) -> str:
    約 = re.search('(?i)\\b(?:about|almost|nearly|roughly|approximately|around) (?:twice|half|double|triple|\\d+ times) (?:as |the |that\\b)', ' '.join(句們[:-1]))
    return 約[0].strip() if 約 else ''

def _占比的母群沒給數(句們) -> str:
    身 = ' '.join(句們[:-1])
    占 = re.search('(?i)\\b\\d+ (?:out of|in) every \\d+ ([a-z]+)', 身)
    if not 占:
        return ''
    import 每句出事實
    幹, 餘 = (每句出事實._幹, 身.replace(占[0], ' '))
    有 = [幹(w) for m in re.finditer('(?<![\\w.])\\d[\\d,.]*((?: [a-z]+){1,3})', 餘) for w in m[1].split()]
    if 有 and 幹(占[1].lower()) not in 有 and (幹(占[1].lower()) not in [幹(w) for w in re.findall('[a-z]+', 餘.lower())]):
        return 占[1]
    return ''

def _問句的數沒進表(句們, 表) -> str:
    身, 問 = (' '.join(句們[:-1]), 句們[-1])
    數樣 = '(?<![\\w/.])\\d[\\d,]*(?:\\.\\d+)?(?![\\w/%]|[.,]\\d)'
    取 = lambda s: [(m, F(m[0].rstrip(',').replace(',', ''))) for m in re.finditer(數樣, s)]
    值, 身數 = (表上出現的數([表]), {n for _, n in 取(身)})
    for m, n in 取(問):
        if n not in 值 and n not in 身數 and (not re.search('(?i)\\b(?:the|these|those|all|both) $', 問[:m.start()])):
            return ' '.join(問[m.start():].split()[:2]).rstrip('?.,')
    return ''

def _問的期間沒換算(q, 問, 表) -> str:
    期 = '(year|month|week|day)'
    問期 = {x.lower() for x in re.findall(f'(?i)\\b(?:whole|entire|full|next|a|one|per|each|every|the) {期}\\b', 問)}
    率期 = {x.lower() for x in re.findall(f'(?i)\\b(?:per|a|each|every) {期}\\b', q)} | {_期間副詞[x.lower()] for x in re.findall('(?i)\\b(monthly|weekly|daily|yearly)\\b', q)}
    if 問期 and 率期 and (not 問期 & 率期) and ('常識：1 ' not in re.sub('常識：1 percent', '', 表)) and (not re.search('\\b(?:12|52|365|7|30)\\b', 表)):
        return next(iter(問期))
    return ''

def _問平均卻答合計(問, 表) -> str:
    所求 = re.search('^問 (\\w+)\\s*$', 表, re.M)
    return 'average' if re.search('(?i)\\b(?:average|mean)\\b', 問) and 所求 and re.search(f'加總\\({所求[1]},', 表) else ''

def _問的東西沒給數(句們) -> str:
    import 每句出事實
    幹 = lambda w: 每句出事實._幹(w.lower())
    m = re.search('\\b(?:of|does|did|do|will|is|was|can|has) the ([a-z]+)(?= (?:travel|go|drive|cover|have|need|hold|cost|weigh|run|move)\\b|\\?| in [a-z ]+\\?)', 句們[-1])
    if not m or re.search(f'\\b(?:is|was) the {m[1]} (?:cost|run|move|cover|drive|need)\\b', 句們[-1]):
        return ''
    方單 = '(?i)\\bsquare (?=(?:centi|milli|kilo)?met|inch|feet|foot|yard|mile|unit|(?:c|m|k)?m\\b)'
    x, 身 = (幹(m[1]), [re.sub(方單, '', s) for s in 句們[:-1]])
    if any(((k := re.search('\\b(?:an?|the) ([a-z]+) (?:is|equals) (?:equal to |the same as )?(?:that|the [a-z ]+?) of (?:an?|the) ([a-z]+)\\b.*\\d', s)) and 幹(k[1]) == x != 幹(k[2]) for s in 身)):
        return m[1]
    有 = [s for s in 身 if x in {幹(w) for w in re.findall('[A-Za-z]+', s)}]
    主句 = [(s, 幹(n[1])) for s in 身 if (n := re.match('(?:A|An|The) ([a-z]+) ' + _物主動 + '\\b', s))]
    if not 有:
        return m[1] if len({y for _, y in 主句}) >= 2 else ''
    if any((re.search('\\d', s) for s in 有)) or not any((re.search('\\b(?:same|equal|as)\\b', s) for s in 有)):
        return ''
    return m[1] if any((re.search('\\d', s) and y != x for s, y in 主句)) else ''
