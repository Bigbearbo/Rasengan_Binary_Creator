# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from collections import Counter
from fractions import Fraction as F
import 寫了沒讀進去
import 擋下
import 數詞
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
    return 擋下.擋(r, f'【回退沒消費】題給的數 {缺} 沒進表', '回退沒消費')

def 寫著沒發生(s: str) -> bool:
    import 螺旋語 as 語
    import 接基本行
    行 = 接基本行.基本行(s)
    況 = {d['情形'] for d in 語.取欄(行, '動')}
    如果 = re.search('(?i)\\bwould\\b', s)
    return 況 == {'沒做'} or (bool(如果) and '發生' not in 況)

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
        if 數 and (not any(數)) and 寫著沒發生(s):
            continue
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

def _題目直接說剩幾個(q, 問, r) -> bool:
    import 接基本行
    import 螺旋語 as 語
    for 句 in 題文正規.切句(q)[:-1]:
        if not re.search(f"(?<![\\d./]){re.escape(str(r.get('答')))}(?![\\d./])", 句):
            continue
        行 = 接基本行.基本行(句)
        跟 = {d['跟'] for d in 語.取欄(行, '數') if d['值'] == str(r.get('答'))}
        角 = 語.取欄(行, '角')
        if any((r['角色'] == '受' and r['誰'] in 跟 and any((x['號'] == r['號'] and x['角色'] == '剩' for x in 角)) for r in 角)):
            return True
    return False

def _問剩下卻只有得到(q, 問, 表, r) -> str:
    事行 = [L for L in 表.splitlines() if re.match('t\\d+ ', L) and (not re.match('t\\d+ (?:量|率)\\(', L))]
    剩 = (_守門字表().get('剩下問') or []) + ['remaining']
    m主 = re.search('(?m)^問 ([^.\\s@]+)\\.', 表)
    收全是主 = bool(m主) and all((re.match(f't\\d+ 移轉\\([^,]*-> {re.escape(m主.group(1))},', L) for L in 事行))
    if 剩 and 事行 and (收全是主 or all((re.match('t\\d+ 移轉\\(外 ->', L) for L in 事行))) and (not _題目直接說剩幾個(q, 問, r)) and re.search('(?i)\\b(?:' + '|'.join(map(re.escape, 剩)) + ')\\b(?! over\\b| to\\b)', 問):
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
_分母字 = {**數詞.分母值, 'halves': 2}
_分子字 = {'a': 1, **數詞.一到(9)}
_幾分之幾樣 = re.compile('(?i)\\b(' + '|'.join(_分子字) + f"|\\d)[ -](halves|half|{數詞.串((w for w in 數詞.分母值 if w != 'half'))}s?)\\b(?= (?:of|is|are|was|were)\\b)")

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

def _一層一層接得到(表: str, 甲: str, 乙: str) -> bool:
    名們 = re.findall('(?m)^名 (\\S+) = [^;]+? ; (?!人)', 表)
    組們 = [{n for n in 名們 if re.search(f'\\b{re.escape(n)}\\b', L)} for L in 表.splitlines() if re.match('t\\d+ ', L)]
    到, 舊 = ({甲}, set())
    while 到 != 舊:
        舊 = 到
        到 = 到.union(*(g for g in 組們 if g & 到))
    return 乙 in 到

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
        接 = _一層一層接得到(表, 名表[c], 名表[x]) if c in 名表 and x in 名表 else True
        問幹 = {每句出事實._幹(w) for w in re.findall('[a-z]+', 問.lower())}
        if x not in 問幹 or c in 問幹:
            continue
        if c != x and (not 接) and re.search(f'(?m)^t\\d+ (?:移轉|量)\\([^)]*\\b{re.escape(名表[c])}\\b', 表):
            return f"題身「{m容.group(0)}」，表上 {c} 帳沒接到 {x}（每{c}幾個{x}沒讀到）（原答 {r.get('答')}）"
    return ''

def _問兩人沒寫合計(q, 問, 表, r) -> str:
    import 教材
    if re.search('(?i)\\brespectively\\b', 問) and len(r.get('答們') or []) < 2:
        return f"問的是各自幾個，只交了一個數（原答 {r.get('答')}）"
    if re.match('^How (?:many|much) .+? (?:do|did|will) both [A-Z][a-z]+ and [A-Z][a-z]+ ', 問) and (not 教材.規則('並列集合').合計(問)):
        return f"問 both A and B 沒寫合計詞，合計或各自分不清（原答 {r.get('答')}）"
    return ''

def _問好幾樣卻只算一樣(q, 問, 表, r) -> str:
    import 教材
    import 每句出事實
    集 = 教材.規則('並列集合').物集合(re.sub('(?i)\\b(altogether|in total|in all) now(?=\\?$)', '\\1', 問.strip()))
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
    if m非 and (兩 := re.fullmatch('(?i)another ([a-z]+)', m非.group(1).strip())) and (not re.search('(?i)\\b(?:each|every)\\b', q)) and re.search(f'(?i)\\b(?:an?|one) {兩[1]}\\b.*\\banother {兩[1]}\\b', q, re.S) and (len(re.findall(f'(?mi)^名 \\S+ = (?:(?:an?|one|another) )?{兩[1]} ;', 表)) >= 2):
        return ''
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
        if 寫著沒發生(s) or (re.match('(?i)if\\b', s) and re.search('(?i)\\bwould\\b', q[:len(q) - len(問)])):
            continue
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
        if n is None and 走 is None or 寫著沒發生(s):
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
    值 = 表上出現的數([表])
    for m in re.finditer('(?i)\\bevery (?:([a-z]+)|(\\d+)(?:st|nd|rd|th)) (?!of\\b)[a-z]+', q):
        n = 數詞.分母值.get(m[1].lower()) if m[1] else int(m[2])
        句 = q[q.rfind('. ', 0, m.start()) + 1:].split('. ')[0]
        if re.search('(?i)\\b(?:pay|spend|cost)\\b', 問) and (not re.search('(?i)\\b(?:free|half|off|discount\\w*|extra|costs?|dollars?|cents?)\\b|[$%]', 句)):
            continue
        if n and m[1] != 'half' and (not {F(n), F(1, n)} & 值):
            return f"每第 {n} 個一次沒進表（原答 {r.get('答')}）：{m[0]}"
    return ''

def _名字夾了副詞(q, 問, 表, r) -> str:
    問物 = set(re.findall('物\\w*', ' '.join(re.findall('(?m)^問 .*$', 表))))
    for m in re.finditer('(?m)^名 (\\S+) = ((?:[A-Za-z]+[ _])+(?:also|then|now|still|only|just|already|later|even)) ; (?:人|物)', 表):
        if 問物 & set(re.findall(f'\\({re.escape(m[1])}, (物\\w*)', 表)):
            return f'把「{m[2]}」當成名字，句子切錯了'
    return ''

def _問動詞(問: str, 身: str) -> str:
    import 詞形
    if re.search('(?i)\\b(?:than|more|fewer|less|left|remaining|rest|how much)\\b', 問):
        return ''
    m = re.search("(?i)\\b(?:does|did|do|will) (?:[a-z']+ ){1,4}?([a-z]+)(?: (?:in total|in all|altogether|now))?\\?\\s*$", 問) or re.search('(?i)\\b(?:are|were|is|was) ([a-z]+)(?: (?:in total|in all|altogether))?\\?\\s*$', 問)
    v = m and m[1].islower() and 詞形.動詞原形(m[1])
    if not v or v in ('have', 'own', 'keep', 'leave', 'need', 'get', 'be', 'hold', 'contain', 'cost', 'weigh', 'remain', 'stay'):
        return ''
    return v if any((詞形.動詞原形(w) == v for w in re.findall('[a-z]+', 身.lower()))) else ''

def _問的不是做的那樣東西(q, 問, 表, r) -> str:
    import 每句出事實
    import 世界事實
    import 單位換算
    import 詞形
    身 = 單位換算.速率全名(q[:len(q) - len(問)])
    物 = re.search('(?i)\\bhow many (?:[a-z]+ )?([a-z]+) (?:does|did|do)\\b', 問)
    v = 物 and _問動詞(問, 身)
    if not v:
        return ''
    幹 = lambda w: 每句出事實._幹(w.lower())
    x = 幹(物[1])
    if x in {幹(w) for w in re.findall('[A-Za-z]+', 身)}:
        return ''
    做的 = {m[2].lower() for m in re.finditer('\\b([A-Za-z]+) \\d+(?:\\.\\d+)? ([a-z]+)\\b', 身) if 詞形.動詞原形(m[1].lower()) == v}
    if not 做的 or any((世界事實._上位含(w, 物[1]) or 世界事實._上位含(物[1], w) for w in 做的)) or any((世界事實._上位含(w, 物[1]) for w in set(re.findall('[a-z]+', 身.lower())))):
        return ''
    return f"題目說的是 {v} 幾個 {'、'.join(sorted(做的))}，沒說幾個 {物[1]}"

def _把別的動作算進去(q, 問, 表, r) -> str:
    import 每句出事實
    import 詞形
    身 = q[:len(q) - len(問)]
    v = _問動詞(問, 身)
    if not v or 每句出事實._方向().get(v) == '失':
        return ''
    原形 = lambda s: {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', s.lower())}
    數句 = {}
    for s in 題文正規.切句(身.strip()):
        字 = 原形(s)
        for n in re.findall('(?<![\\w/.])\\d+(?:\\.\\d+)?', s):
            半 = 原形(next((x for x in re.split(', (?=(?:she|he|they|then|and|but)\\b)', s) if re.search(f'(?<![\\w/.]){re.escape(n)}(?![\\w.])', x)), s))
            if v in 字 and re.search(f'(?i)(?:^|, )(?:and |but )?(?:an? |the )?{re.escape(n)} [a-z ]+(?=,|\\.|$)', s) and (not re.search(f'(?i)\\b(?:he|she|they|then)\\b[^,]*(?<![\\w/.]){re.escape(n)}(?![\\w.])', s)):
                半 = 字
            數句.setdefault(n, []).append(v not in 半 and (v in 字 or any((每句出事實._方向().get(w) == '失' for w in 半))))
    別 = {n for n, x in 數句.items() if all(x)}
    量名 = {m[1]: m[2] for m in re.finditer('(?m)^量 (\\S+) = (\\S+)', 表)}
    行 = 表.split('\n')
    留 = [L for L in 行 if not ((m := re.match('t\\d+ 移轉\\(.+ -> .+, [^,]+, ([^,)]+)\\)', L)) and 量名.get(m[1], m[1]) in 別)]
    if len(留) == len(行):
        return ''
    import 交模擬算
    新 = 交模擬算.算一張表('\n'.join((re.sub('\\s+#.*$', '', L) for L in 留 if not L.startswith('#'))))
    return f'問的是 {v}，卻把別的動作算進去' if 新.get('判') == '答' and str(新.get('值')) != str(r.get('答')) else ''

def _掉了又撿回來(q, 問, 表, r) -> str:
    if re.search('(?i)\\bdrop(?:s|ped)?\\b', q) and (m := re.search('(?i)\\bpick(?:s|ed) (?:(?:them|it|\\w+ of them) (?:all )?(?:back )?up|up (?:them|it|\\w+ of them|all of them))\\b', q)) and (not re.search('(?i)\\bdrop\\b', 問)):
        掉 = re.findall('\\b(?!(?:He|She|They|It)\\b)[A-Z][a-z]+\\b', re.split('(?i)\\bdrop(?:s|ped)?\\b', q)[0])[-1:]
        撿 = re.search('\\b(?!(?:He|She|They|It|Then)\\b)([A-Z][a-z]+) (?:(?!(?:he|she|they|then) )[a-z]+ )?$', q[:m.start()])
        if 掉 and 撿 and (撿[1] != 掉[0]) and re.search(f'\\b{掉[0]}\\b', 問) and (not re.search(f'(?i)\\b(?:{撿[1]}|they|both|together|altogether|total|all)\\b', 問)) and (not re.search('(?i)\\b(?:back to|for|returns?|returned|gives?|gave|hands?|handed)\\b', q[m.end():].replace(問, ''))):
            return ''
        量名 = {x[1]: x[2] for x in re.finditer('(?m)^量 (\\S+) = (\\S+)', 表)}
        出, 進 = ({量名.get(x, x) for x in re.findall(樣, 表)} for 樣 in ('移[轉動]\\([^\\n]+ -> 外, [^,\\n]+, ([^,)\\n]+)\\)', '移[轉動]\\(外 -> [^,\\n]+, [^,\\n]+, ([^,)\\n]+)\\)'))
        if (丟 := re.search('(?i)\\bdrop(?:s|ped)? (\\d+)\\b', q)) and 丟[1] in 出 & 進:
            return ''
        return f'「{m[0]}」撿回來的沒算進去'
    return ''

def _把沒問的人也加進去(q, 問, 表, r) -> str:
    m = re.search('(?m)^問 (\\w+)(?:\\.\\w+@t\\d+)?\\s*$', 表)
    加 = m and re.search(f'(?m)^t\\d+ 加總\\({re.escape(m[1])}(?:\\.\\w+@t\\d+)?, ([^)]*)\\)', 表)
    if not 加 or re.search('(?i)\\b(?:they|their|them|others?|rest|each|all|everyone|both|than|average)\\b', 問):
        return ''
    員 = list(dict.fromkeys((x.strip().split('.')[0] for x in 加[1].split(','))))
    名 = {k: v.strip() for k, v in re.findall('(?m)^名 (\\S+) = ([^;\\n]+?) ; (?:人|位置|物)', 表)}
    if len(員) < 2 or any((x not in 名 for x in 員)):
        return ''
    誰 = re.search('\\b(?:does|do|did|will|has|have) ((?:the |an? )?[A-Za-z]+(?:(?:, | and |, and )(?:the |an? )?[A-Za-z]+)*) [a-z]+\\b', 問)
    點 = {re.sub('^(?:the|an?) ', '', w.strip().lower()) for w in re.split(', and |, | and ', 誰[1])} if 誰 else {x.lower() for x in re.findall('\\b(?:in|on|at|inside|aboard) the ([a-z]+(?: [a-z]+)??)(?= (?:now|then)\\b|[,?])', 問)}
    有, 沒 = ([名[x] for x in 員 if 名[x].lower() in 點], [名[x] for x in 員 if 名[x].lower() not in 點])
    if not 有 or len(有) != len(點) or (not 沒) or any((re.search(f'(?i)\\b{re.escape(w)}', 問) for w in 沒)):
        return ''
    if len(有) == 1 and re.search('(?i)\\b(?:altogether|total|in all|combined)\\b', 問):
        return ''
    return f"問的是 {'、'.join(有)}，卻把 {'、'.join(沒)} 的也加進去（原答 {r.get('答')}）：{問[:80]}"

def _同一堆加了兩次(q, 問, 表, r) -> str:
    加 = [x.strip().split('.') for g in re.findall('(?m)^t\\d+ 加總\\([^,]+, ([^)]*)\\)', 表) for x in g.split(',') if '.' in x]
    名 = {k: v.strip() for k, v in re.findall('(?m)^名 (\\S+) = ([^;\\n]+?) ;', 表)}
    那 = {b.split('@')[0] for a, b in 加 if 名.get(a) == '那裡'}
    處們 = {名.get(a, '') for a, b in 加 if 名.get(a) != '那裡' and b.split('@')[0] in 那}
    if not 處們:
        return ''
    import 詞形
    身 = q[:len(q) - len(問)]
    if re.search('\\bNow,? there (?:is|are) \\d', 身):
        return f"以前有的和現在有的加在一起（原答 {r.get('答')}）：{問[:80]}"
    數過 = {詞形.幹(w.lower()) or w.lower() for w in re.findall('(?<![\\w.])\\d+ ([a-z]+)', 身)}
    for 處 in 處們:
        if re.search(f'(?i)\\b(?:an?|each|every|one) {re.escape(處)} (?:holds?|has|contains?|fits?|carries|seats) \\d', 身) and (詞形.幹(處.lower()) or 處.lower()) in 數過:
            return f"一個 {處} 裝幾個，不是另外一堆，不能再加（原答 {r.get('答')}）：{問[:80]}"
    return ''

def _問幾打卻答幾個(q, 問, 表, r) -> str:
    if re.search('(?i)\\bhow many (?:(?:more|fewer|less) )?dozens?\\b', 問) and (not 表上出現的數([表]) & {F(12), F(1, 12)}):
        return f"問的是幾打，表上沒有除以 12（原答 {r.get('答')}）：{問[:80]}"
    return ''

def _問幾吋卻答幾條(q, 問, 表, r) -> str:
    import 單位換算
    import 詞形
    問的 = re.search('(?i)\\bhow many (?:more |fewer )?([a-z]+) of (?:the )?((?:[a-z]+ )??[a-z]+?)(?: (?:are|is|was|were|do|does|did|will|can|remain|left)\\b|\\?)', 問)
    if not 問的 or not 單位換算.單位(問的[1]):
        return ''
    物 = 詞形.單(問的[2].lower()) or 問的[2].lower()
    帳 = re.search(f'(?mi)^名 (\\S+) = {re.escape(物)} ;', 表)
    數們 = re.findall(f'(?m)^t\\d+ 量\\([^,]+, {re.escape(帳[1])}, (\\d+)\\)', 表) if 帳 and re.search(f'(?m)^問 [^\\n]*\\.{re.escape(帳[1])}@', 表) else []
    字們 = [x for n in 數們 for x in (n, *(k for k, v in 數詞.整數詞().items() if str(v) == n))]
    if 字們 and re.search(f"(?i)\\b(?:{'|'.join(字們)}) {re.escape(物)}(?:s|es)\\b", q):
        return f"問的是幾{問的[1]}，題目數的是幾個 {物}（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 說除了(問: str) -> str:
    return 拿掉除了(問)[0]

def 拿掉除了(問: str) -> tuple:
    import 載入
    數 = f'(\\d+|{數詞.串(數詞.整數詞())})'
    除 = '|'.join(載入.表('休息日.json')['除外'])
    for 式, 換 in ((f'(?i)\\b(all|every) but {數} of (?=the )', '\\1 '), (f'(?i)\\b((?:all|every)(?: [a-z]+){{1,2}}),? (?:but|{除}) (?:for )?(?:the )?{數}\\b(?= (?:can|could|will|to|of them|in|on|at)\\b|[?.,]|$)', '\\1'), (f'(?i)\\b(?:{除}|(?:all|every)(?: [a-z]+){{1,2}} but|all but) (?:for )?(?:the )?{數}\\b', '')):
        if (m := re.search(式, 問)):
            字 = m[m.lastindex]
            return (字 if 字.isdigit() else str(數詞.整數詞()[字.lower()]), 問[:m.start()] + m.expand(換) + 問[m.end():] if 換 else '')
    return ('', 問)

def 除外的沒算(q: str, r: dict) -> str:
    *身, 問 = 題文正規.切句(q.strip()) or [q]
    if not (幾 := 說除了(問)):
        return ''
    行們 = [re.sub('@\\d+', '', x) for x in str(r.get('表') or '').split('\n') if '｜' not in x and (not x.startswith('(源'))]
    數 = lambda 字: {*re.findall('(?<![\\w.])\\d+(?![\\w.])', 字)}
    搬走 = set().union(*(數(x) for x in 行們 if '移轉' in x))
    總 = set().union(*(數(x.split('、')[0]) for x in 行們 if re.search('\\b量\\(|^\\(量|總共', x)))
    扣好 = {str(int(x) - int(幾)) for x in 數(' '.join(身)) if int(x) > int(幾)}
    搬走 |= set().union(*(數(x) for x in 行們 if x.startswith('(份 ') and '(性質 非)' in x))
    return '' if 幾 in 搬走 or 總 & 扣好 else f"問句說除了 {幾} 個，沒算到（原答 {r.get('答')}）：{問[:80]}"
_平常 = '(?:usual|normal|planned|expected|scheduled|average)'

def _比平常多卻沒說平常(q, 問, 表, r) -> str:
    if re.search('(?i)\\bhow (?:much|many|far|long)\\b[^?]*\\bthan ' + _平常, 問):
        return ''
    for 句 in 題文正規.切句(q.strip()):
        m = re.search('(?i)\\b\\d+(?:\\.\\d+)?%? (?:[a-z]+ ){0,2}?(?:longer|shorter|more|fewer|less|later|earlier|farther|further|faster|slower)(?: [a-z]+)? than ' + _平常 + '\\b', 句)
        if not m:
            continue
        餘 = q.replace(m[0], ' ')
        if any((re.search('(?i)\\b(?:usual(?:ly)?|normal(?:ly)?|regular(?:ly)?|typical(?:ly)?|average|planned|plan(?:s|ning)?|intend(?:s|ed)?|hope[sd]?|goal|target|expected|scheduled|supposed|each|every|daily|per|always)\\b', x) and re.search('\\d', x) for x in 題文正規.切句(餘))):
            return ''
        return f'「{m[0]}」：平常是多少沒說'
    return ''
_時段詞 = '(?:mornings?|afternoons?|evenings?|nights?|mondays?|tuesdays?|wednesdays?|thursdays?|fridays?|saturdays?|sundays?)'

def _問一段卻加了幾段(q, 問, 表, r) -> str:
    點 = {x.lower().rstrip('s') for x in re.findall(f'(?i)\\b{_時段詞}\\b', 問)}
    if len(點) != 1 or not re.search('(?m)^t\\d+ 加總\\([^,)]*, 段\\d+(?:, 段\\d+)+\\)', 表):
        return ''
    別 = {x.lower().rstrip('s') for x in re.findall(f'(?i)\\b{_時段詞}\\b', q.replace(問, ''))} - 點
    return f"只問 {min(點)}，卻把 {'、'.join(sorted(別))} 的時間也加進去" if 別 else ''

def _不含的沒算(q, 問, 表, r) -> str:
    import 字義
    m = re.search(f"(?i)\\b{字義._或(字義._詞['不含']['字'])} (?:the |his |her |any )?(\\d+)?", q[:len(q) - len(問)])
    if not m or 字義._不含旁的(q, 問) or (not re.search('(?i)\\b(?:in total|in all|altogether|total)\\b', 問)) or (m[1] and re.search(f'(?<!\\d){m[1]}(?!\\d)', 表)):
        return ''
    return f'「{m[0].strip()}」：不在裡面的那些沒算進去'

def _借的不算他的(q, 問, 表, r) -> str:
    import 開題守門
    if not (借 := 開題守門.問擁有卻只寫借還(q)):
        return ''
    m = re.search('\\b(?:does|do|did) ([A-Z][a-z]+) (?:actually |really )?own\\b', 問)
    if 借[0] and (not m or re.search(f'\\b{m[1]}\\b', 借[0].replace(問, ''))):
        return ''
    return '問自己有幾個，題目只說借來借去幾個'

def _天數是做別的事的(q, 問, 表, r) -> str:
    import 字義
    import 詞形
    句們 = 題文正規.切句(q.strip())
    if re.search('\\d', 問):
        return ''
    for i, 句 in enumerate(句們[:-1]):
        率 = re.match('^((?:(?:The|A|An) )?[A-Za-z]+) ([a-z]+) \\$?\\d[^,;]*\\b(?:every|each|per|a) (day|week|month|hour|year)\\b', 句)
        if not 率 or not (v := 詞形.動詞原形(率[2])):
            continue
        有說 = [m[1] for 後 in 句們[i + 1:-1] if (m := re.match(f'^([A-Z][a-z]+) ([a-z]+)\\b[^,;]* for \\d+ {率[3]}s\\.$', 後)) and 詞形.動詞原形(m[2]) == v]
        if any((re.search(f'\\b{x}\\b', 問) for x in 有說)):
            continue
        for 後 in 句們[i + 1:-1]:
            m = re.match(f'^({re.escape(率[1])}|He|She|They|It) ([a-z]+)\\b([^\\d,;]*) for (\\d+) {率[3]}s\\.$', 後)
            v2 = m and 詞形.動詞原形(m[2])
            if m and ' ' in 率[1] and (v2 in 字義._詞['整段期間']['機器']):
                continue
            if v2 and v2 != v and (v2 not in 字義._詞['整段期間']['字']) and re.search(f'(?<!\\d){m[4]}(?!\\d)', 表):
                return f'「{後}」是 {v2} 的時間，{v} 幾{率[3]}沒說'
    return ''

def _有筆進出只抄了數(q, 問, 表, r) -> str:
    import 字義
    名 = re.search('(?i)\\bhow many ([a-z]+)', 問)
    for x, v in re.findall('(?m)^量 (散\\d+) = (\\d+)\\s*$', 表) if 名 else ():
        if len(re.findall(f'\\b{x}\\b', 表)) == 1 and (句 := re.search(f'(?i)(?<![\\d.,]){v} (?:more |other |of the )?{名[1]} (?:{字義._進出詞()[0]})\\b[^.]*', q)):
            return f'「{句[0]}」沒有算進去'
    return ''

def _問多幾個卻只抄一個(q, 問, 表, r) -> str:
    if re.match('(?i)^how many more [a-z]+ (?:are|were) (?:there )?(?:in|on|at) the [a-z ]+\\?$', 問.strip()) and re.search(f"(?<![\\d.]){re.escape(str(r.get('答')))}(?![\\d.])", q[:len(q) - len(問)]):
        return '問多幾個，答的卻是其中一個地方有幾個'
    return ''

def 只圍幾邊(q: str) -> str:
    from 概念 import 只算幾邊
    問 = (題文正規.切句(q) or [q])[-1]
    if not 只算幾邊.圍的問句(問) or not 只算幾邊.要哪幾條(問):
        return ''
    return f'只圍其中幾邊，不是一整圈：{問}'

def 花了錢卻沒人買(q: str) -> str:
    import json
    from pathlib import Path
    import 接基本行
    import 詞形
    from 基本 import 查
    花, 買, 送 = (查.動作是('付錢'), 查.動作是('買', '付錢'), 查.動作是('送人'))
    問 = (題文正規.切句(q) or [q])[-1]
    if 問.isascii() and (not any(((詞形.動詞原形(w) or w) in 花 for w in re.findall('[a-z]+', 問.lower())))):
        return ''
    取 = lambda 行, 種: [x.split('｜') for x in 行 if x.startswith(種 + '｜')]
    問行 = 接基本行.基本行(問)
    if [(v[3] in 花, v[4] in ('發生', '沒說')) for v in 取(問行, '動')] != [(True, True)] or any((n[1] != 'x' for n in 取(問行, '數'))):
        return ''
    人們 = {x[1] for x in 取(問行, '詞') if x[2] in ('人', '一群人')} | {x[1] for x in 取(問行, '代')}
    if not any((r[2] == '主' and r[3] in 人們 for r in 取(問行, '角'))):
        return ''
    沒花 = set(json.loads(Path(查.__file__).with_name('登記.json').read_text(encoding='utf-8'))['沒花錢的動作'])
    from 概念 import 漲跌
    已選券 = any((漲跌.挑一張券(s) for s in 題文正規.切句(q)[:-1]))
    價的, 碰的 = ([], [])
    for 句 in 題文正規.切句(q[:len(q) - len(問)].strip()):
        行 = 接基本行.基本行(句)
        動, 類 = ({v[1]: v[3] for v in 取(行, '動')}, {c[1]: c[2] for c in 取(行, '類')})
        if any((v in 買 and (not (v == 'cost' and 類.get(k) == '是')) for k, v in 動.items())):
            return ''
        數的, 叫 = ({n[4] for n in 取(行, '數')}, {x[1]: x[5] for x in 取(行, '詞')})
        for _, k, 色, 誰, *_ in 取(行, '角'):
            if 色 == '受' and 誰.startswith('錢') and (類.get(k) == '是'):
                if len(動) > 1 or any((x[2] == '每' and x[3].startswith('時間') for x in 取(行, '角'))):
                    return ''
                價的 += [叫.get(x[3], '') for x in 取(行, '角') if x[1] == k and x[2] == '主'] or ['']
            elif 色 == '受' and 誰 in 數的:
                if 已選券 and 動.get(k) in 送 and 漲跌.是折扣(句) and any((a[1] == k and a[2] == '主' and 漲跌.是降的名字(叫.get(a[3], '')) for a in 取(行, '角'))):
                    continue
                碰的.append((動.get(k), 類.get(k), 叫.get(誰, '')))
    if 價的 and any((x[2] in 價的 or '' in (*價的, x[2]) for x in 碰的)) and all((v in 沒花 or v in 送 or c in ('有', '用錢換出去') for v, c, _ in 碰的)):
        return f"問花了多少，可是題目只說 {'、'.join(sorted({x[0] for x in 碰的 if x[0]}))}，沒有買也沒有付"
    return ''
_小檢查們 = (_有筆進出只抄了數, _問多幾個卻只抄一個, _不含的沒算, _借的不算他的, _天數是做別的事的, _比平常多卻沒說平常, _問一段卻加了幾段, _把沒問的人也加進去, _同一堆加了兩次, _問幾打卻答幾個, _問幾吋卻答幾條, _掉了又撿回來, _名字夾了副詞, _問的不是做的那樣東西, _把別的動作算進去, _每第幾個沒進表, _把自己的事當成進出, _折扣同一邊卻改了價, _問率卻答總量, _把做完的工作讀成收到, _問剩下卻只有得到, _從零個拿走一份, _幾分之幾沒進表, _兩個專名併成一帳, _容器沒接到裡面的東西, _問兩人沒寫合計, _問好幾樣卻只算一樣, _把分配詞當成持有者, _期末的量讀成起始, _一句題有數沒進表, _有一筆得失沒進表) + 寫了沒讀進去.檢查們

def 沒把題目用完就改拒(q: str, r: dict) -> dict:
    if r.get('判') != '答':
        return r
    import 每句出事實
    表 = str(r.get('表') or '')
    問 = (每句出事實._句們(q) or [q])[-1]
    for 檢查 in _小檢查們:
        if (因 := 檢查(q, 問, 表, r)):
            return 擋下.擋(r, f'【規則守門】{因}', 種=寫了沒讀進去.哪種(檢查.__name__))
    return r
_期間副詞 = {'monthly': 'month', 'weekly': 'week', 'daily': 'day', 'yearly': 'year'}
_物主動 = '(?:has|have|is|travels?|moves?|goes|runs?|drives?|holds?|weighs?|costs?)'

def 問句沒用到(q: str, 表: str, 算過=()) -> str:
    句們 = [s for s in 題文正規.切句(q.strip()) if s.strip()]
    if len(句們) < 2:
        return ''
    if (漏 := (_所問物只說有一些(q, 句們) or _倍數說得不準(句們) or _占比的母群沒給數(句們) or _有人進出沒算到(q, 句們, 算過) or _買了沒說多少錢(句們) or _別處的算不算在裡面(句們) or _沒說弄了幾個(句們))):
        return 漏
    if not 表:
        return ''
    if (漏 := (_收的人當成換手(句們, 表) or _變成當成多了(句們, 表) or _問句的數沒進表(句們, 表) or _問的期間沒換算(q, 句們[-1], 表) or _問平均卻答合計(句們[-1], 表))):
        return 漏
    return '' if '問 圖形所求' in 表 else _問的東西沒給數(句們)

def _沒說弄了幾個(句們) -> str:
    if ' left to ' not in 句們[-1]:
        return ''
    import 螺旋語 as 語
    import 接基本行
    from 概念 import 行成事實
    料 = 行成事實._料(句們[-1])
    if not (等 := 行成事實._留著要弄的(料)):
        return ''
    弄 = 料.動[等[1]]
    for 行 in map(接基本行.基本行, 句們[:-1]):
        類, 數的 = ({d['號']: d['類'] for d in 語.取欄(行, '類')}, {d['跟'] for d in 語.取欄(行, '數')})
        if any((d['原形'] == 弄['原形'] for d in 語.取欄(行, '動'))) or any((d['誰'] in 數的 and 類.get(d['號']) not in ('有', '是', '拿到', '用錢換進來') for d in 語.取欄(行, '角'))):
            return ''
    return 弄['原字']

def _變成當成多了(句們, 表: str) -> str:
    import 接基本行
    from 概念 import 升降
    行們 = [list(接基本行.基本行(句)) for 句 in 句們]
    列 = [d for 行 in 行們[:-1] for d in 升降.讀列(行)]
    設 = dict(re.findall('(?m)^量 (\\S+) = (\\S+)', 表))
    搬了 = {設.get(v, v) for v in re.findall('移[轉動]\\([^)\\n]*, ([^,)\\n]+)\\)', 表)}
    if (錯 := next((d for d in 列 if d['型'] in ('到', '從') and d['值'] in 搬了 and (d['值'] not in {x['值'] for x in 列 if x['型'] == '差'})), None)):
        return f"變成 {錯['值']}"
    問 = re.search('(?m)^問 (\\S+)', 表)
    if 問 and re.search(f'加總\\({re.escape(問[1])},', 表) and 升降.說變了(行們[-1]) and (not any(map(升降.說變了, 行們[:-1]))):
        return '變了多少'
    return ''

def _收的人當成換手(句們, 表: str) -> str:
    import 螺旋語 as 語
    import 接基本行
    import 移轉部件
    if '移轉(' not in 表:
        return ''
    設 = dict(re.findall('(?m)^量 (\\S+) = (\\S+)', 表))
    搬了 = {設.get(v, v) for v in re.findall('移轉\\([^)\\n]*, ([^,)\\n]+)\\)', 表)}
    問 = 接基本行.基本行(句們[-1])
    問擁有 = any((d['原形'] == 'own' for d in 語.取欄(問, '動'))) or (not 語.取欄(問, '動') and [d['原字'] for d in 語.取欄(問, '字')][-1:] == ['own'])
    for 行 in map(接基本行.基本行, 句們[:-1]):
        for d in 語.取欄(行, '動'):
            號 = 移轉部件.給了誰(list(行), d['號'])
            if not 號 and 問擁有 and 移轉部件.放在別處(list(行), d['號']):
                號 = next((r['誰'] for r in 語.取欄(行, '角') if r['號'] == d['號'] and r['角色'] == '受'))
            if 號 and any((n['跟'] == 號 and n['值'] in 搬了 for n in 語.取欄(行, '數'))):
                return d['原字']
    return ''

def _數字沒人寫(行們) -> str:
    import 螺旋語 as 語
    蓋 = {p for 種 in ('數', '詞', '代', '動', '修') for d in 語.取欄(行們, 種) for 字 in [d.get('原字') or d.get('修') or ''] if str(d.get('位', '')).isdigit() for p in range(int(d['位']), int(d['位']) + len(字))}
    return next((d['原字'] for d in 語.取欄(行們, '字') if d['級'] == '數' and str(d['位']).isdigit() and (int(d['位']) not in 蓋)), '')

def _煮的是原來的(行們, 數過的: set, 問行: list) -> str:
    import 螺旋語 as 語
    from 基本.查 import 字的用處
    from 移轉字 import 字
    詞, 修, 有數 = ({d['號']: d for d in 語.取欄(行們, '詞')}, 語.取欄(行們, '修'), {d['跟'] for d in 語.取欄(行們, '數')})
    動 = {d['號']: d['原形'] for d in 語.取欄(行們, '動')}
    又 = any(('又做一次' in 字的用處(m['修']) or m['修'] in ('新', '多') for m in 修))
    做 = {d['號'] for d in 語.取欄(行們, '類') if d['類'] == '做出'}
    受們 = [(r['號'], 詞[r['誰']]['原形'] if r['誰'] in 詞 else '') for r in 語.取欄(行們, '角') if r['角色'] == '受' and r['誰'] in 有數 and (r['號'] in 做)]
    出 = next((動[h] for h, 物 in 受們 if 動[h] in 字['煮熟種下'] and (not 又) and (物 in 數過的 or (not 物 and 數過的))), '')
    問的 = {x[4] for x in 問行 if x[0] == '數' and x[1] == 'x'}
    問物, 問人 = ({x[4] for x in 問行 if x[0] == '詞' and x[1] in 問的}, {x[4] for x in 問行 if x[0] == '詞' and x[2] == '人'})
    做的人 = {詞[r['誰']]['原字'] for r in 語.取欄(行們, '角') if r['角色'] == '主' and r['號'] in 做 and (r['誰'] in 詞)}
    出 = 出 or next((動[h] for h, 物 in 受們 if 物 and 物 not in 問物 and 問物 & 數過的 and 做的人 & 問人), '')
    種出來的 = {物 for h, 物 in 受們 if 動[h] in 字['煮熟種下']}
    數過的 |= {詞[h]['原形'] for h in 有數 if h in 詞} - 種出來的
    return 出

def _走了沒算到(行們, 問句: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    問 = 接基本行.基本行(問句)
    詞, 數的 = ({d['號']: d for d in 語.取欄(行們, '詞')}, {d['跟'] for d in 語.取欄(行們, '數')})
    if 數的 and (漏 := next((詞[d['號']]['原字'] for d in 語.取欄(行們, '沒讀') if 詞.get(d['號'], {}).get('型別') in ('車', '容器', '家具', '地方')), '')):
        return 漏
    if not any((d['號'] in {n['跟'] for n in 語.取欄(問, '數') if n['值'] == 'x'} and d['型別'] in ('人', '一群人') for d in 語.取欄(問, '詞'))):
        return ''
    走 = {d['號'] for d in 語.取欄(行們, '類') if d['類'] == '移動'}
    return next((詞[r['誰']]['原字'] for r in 語.取欄(行們, '角') if r['號'] in 走 and r['角色'] == '主' and (詞.get(r['誰'], {}).get('型別') == '人') and (r['誰'] not in 數的) and (not any((d['類'] in ('拿到', '交出去') for d in 語.取欄(行們, '類'))))), '')

def _給錢去買(行們, 問句: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    if not any((d['型別'] == '錢' for d in 語.取欄(接基本行.基本行(問句), '詞'))):
        return ''
    詞, 角 = ({d['號']: d for d in 語.取欄(行們, '詞')}, 語.取欄(行們, '角'))
    買們 = {d['號'] for d in 語.取欄(行們, '類') if d['類'] == '用錢換進來'} & {r['號'] for r in 角 if r['角色'] == '主' and r['依據'] == '接著做的'}
    給了錢 = {r['號'] for r in 角 if r['角色'] == '受' and 詞.get(r['誰'], {}).get('型別') == '錢'}
    收的人 = {詞[r['誰']]['原字'] for r in 角 if r['角色'] == '到' and r['號'] in 給了錢 and (詞.get(r['誰'], {}).get('型別') == '人')}
    return '買' if 買們 and any((w in 問句 for w in 收的人)) else ''

def _論雙又論隻(各行: list, 問行: list, 組: set) -> str:
    數的, 沒寫的 = ({}, [])
    for 行 in [*各行, 問行]:
        名, 代 = ({x[1]: x[4] for x in 行 if x[0] == '詞'}, {x[1]: x[2] for x in 行 if x[0] == '代' and x[-1] == '認量詞'})
        內 = {x[1]: 名.get(x[3], '') for x in 行 if x[0] == '角' and x[2] == '內'}
        if any((x[0] == '角' and x[2] == '主' and (代.get(x[3]) in 組 or (名.get(x[3]) in 組 and any((y[0] == '數' and y[4] == x[3] and (y[1] == 'each') for y in 行)))) for x in 行)):
            return ''
        for n in (x for x in 行 if x[0] == '數'):
            量 = 代.get(n[4]) or next((x[2] for x in 行 if x[0] == '修' and x[1] == n[4] and (x[-1] == '量詞')), '')
            if not 量:
                continue
            if (物 := (內.get(n[4]) or 名.get(n[4]))):
                數的.setdefault(物, set()).add(量)
            else:
                沒寫的.append(量)
    問的 = {x[4] for x in 問行 if x[0] == '數' and x[1] == 'x'}
    問物 = {名二 for 號 in 問的 for 名二 in [{x[1]: x[4] for x in 問行 if x[0] == '詞'}.get(next((x[3] for x in 問行 if x[:3] == ['角', 號, '內']), 號), '')] if 名二}
    for 物 in 問物:
        量們 = 數的.get(物, set())
        寫過 = set().union(*數的.values())
        量們 = 量們 | {w for w in 沒寫的 if w not in 寫過}
        if 量們 & 組 and len({w if w in 組 else '' for w in 量們}) > 1:
            return '／'.join(sorted(量們))
    return ''

def _其餘也算(描述們: list, 問行: list) -> str:
    import 接基本行
    from 常識 import 中文往上
    問的 = {x[4] for x in 問行 if x[0] == '詞' and x[1] in {y[4] for y in 問行 if y[0] == '數' and y[1] == 'x'}}
    for s in 描述們:
        行 = [x.split('｜') for x in 接基本行.基本行(s)]
        餘 = {x[1]: x[2] for x in 行 if x[0] == '代' and x[3] == '其餘'}
        是們 = {x[1]: x[3] for x in 行 if x[0] == '角' and x[2] == '主' and (x[3] in 餘)}
        名 = {x[1]: x[4] for x in 行 if x[0] == '詞'}
        if (有 := next((餘[是們[x[1]]] for x in 行 if x[0] == '角' and x[2] == '受' and (x[1] in 是們) and (x[3] in 名) and 問的 & {*中文往上.往上(名[x[3]])}), '')):
            return 有
    return ''

def 問句沒用到_照基本行(描述們: list, 問句: str) -> str:
    import 接基本行
    from 基本.中文.斷 import 表 as 中文表
    from 基本.查 import 動作是, 用處的字
    組 = set(中文表['量詞']['組'].split())

    def 收(句):
        行 = [x.split('｜') for x in 接基本行.基本行(句)]
        return ({x[4].lower() for x in 行 if x[0] == '詞' and x[2] == '時間'}, ({x[2] for x in 行 if x[0] in ('修', '代') and x[-1] in ('量詞', '認量詞')} | {x[4] for x in 行 if x[0] == '詞'}) & 組)
    時們, 組們 = (set().union(*z) for z in zip(*(收(s) for s in 描述們))) if 描述們 else (set(), set())
    問時, 問組 = 收(問句)
    問行 = [x.split('｜') for x in 接基本行.基本行(問句)]
    名 = {x[1]: x[4] for x in 問行 if x[0] == '詞' and x[2] not in ('時間', '地方')}
    from 概念.行成事實 import _登記字
    先後 = sorted(((int(x[6]), x[1], x[3]) for x in 問行 if x[0] == '動' and x[6]))
    做活動 = {k for 甲, 乙 in zip(先後, 先後[1:]) if 甲[2] in _登記字('去做一件事的去') for k in (甲[1], 乙[1])}
    if (離 := next((x[2] for x in 問行 if x[0] == '動' and x[1] not in 做活動 and (['類', x[1], '移動'] in [y[:3] for y in 問行]) and any((y[0] == '類' and y[2] in ('有', '是') for y in 問行))), '')):
        return 離
    if (漏了 := next((名[x[1]] for x in 問行 if x[0] == '沒讀' and x[1] in 名), '')):
        return 漏了
    樣 = {x[1]: x[2] for x in 問行 if x[0] == '字' and x[4] in ('不懂', '顏色樣子', '還不會的')}
    if (漏了 := next((樣[x[1]] for x in 問行 if x[0] == '沒讀' and x[1] in 樣), '')):
        return 漏了
    if (剩的 := _其餘也算(描述們, 問行)):
        return 剩的
    if (換 := _論雙又論隻([[x.split('｜') for x in 接基本行.基本行(s)] for s in 描述們], 問行, 組)):
        return 換
    from 概念 import 說到誰
    叫過, 數過的 = ({}, set())
    for s in [*描述們, 問句]:
        行 = 接基本行.基本行(s)
        if (丟 := _數字沒人寫(行)):
            return 丟
        if s != 問句 and (買 := _給錢去買(行, 問句)):
            return 買
        if s != 問句 and (熟 := _煮的是原來的(行, 數過的, 問行)):
            return 熟
        if s != 問句 and (走 := _走了沒算到(行, 問句)):
            return 走
        for 形, 全, *_ in 說到誰.看一段(行).容器:
            叫過.setdefault(形, set()).add(全)
    if (哪個 := next((形 for 形, 們 in 叫過.items() if '' in 們 and len(們) > 2), '')):
        return 哪個
    沒數的錢 = {x[1] for x in 問行 if x[0] == '詞' and x[2] == '錢'} - {x[4] for x in 問行 if x[0] == '數'}
    付 = next((x[2] for x in 問行 if x[0] == '動' and x[3] in 動作是('付錢') and any((y[:3] == ['角', x[1], '受'] and y[3] in 沒數的錢 for y in 問行))), '')
    if 付 and (not any((x[0] == '類' and x[2] in ('用錢換進來', '用掉', '交出去') for s in 描述們 for x in (y.split('｜') for y in 接基本行.基本行(s))))):
        return 付
    問的 = {x[4] for x in 問行 if x[0] == '數' and x[1] == 'x'}
    同 = 接基本行._字表()['一樣的字']
    說過 = {同.get(x[4], x[4]) for s in 描述們 for x in (y.split('｜') for y in 接基本行.基本行(s)) if x[0] == '詞'}
    不擋 = any((x[0] == '角' and x[2] == '剩' for x in 問行)) or any((x[0] == '數' and x[1] != 'x' for x in 問行))
    if not 不擋 and (沒說 := next((x[4] for x in 問行 if x[0] == '詞' and x[2] in ('地方', '容器', '家具') and (x[1] not in 問的) and (同.get(x[4], x[4]) not in 說過)), '')):
        return 沒說
    不管 = 用處的字('現在', '一開始') | (用處的字('今天') if not 時們 else set())
    if any((x[0] == '詞' and x[1] in 問的 and (x[5] == 'year') for x in 問行)):
        不管 |= {x[4] for x in 問行 if x[0] == '詞' and x[5] == 'year'}
    return next(iter(sorted(問時 - 時們 - 不管) + sorted(問組 - 組們)), '')

def _別處的算不算在裡面(句們) -> str:
    from 移轉字 import 字
    到達 = 字['到達']
    到了 = re.search('(?i)\\b(?:' + '|'.join((w.rstrip('e') for w in 到達)) + ')', ' '.join(句們[:-1]))
    if not 到了 and (not re.search("(?i)\\bnot\\b|n't\\b", 句們[-1])):
        return ''
    import 螺旋語 as 語
    import 接基本行

    def 看(句):
        行 = 接基本行.基本行(句)
        詞, 動 = ({d['號']: d for d in 語.取欄(行, '詞')}, {d['號']: d for d in 語.取欄(行, '動')})
        角, 出 = (語.取欄(行, '角'), [])
        for n in 語.取欄(行, '數'):
            物 = 詞.get(n['跟'], {}).get('原形')
            for r in (r for r in 角 if 物 and r['誰'] == n['跟'] and (r['角色'] in ('主', '受')) and (r['號'] in 動)):
                有 = r['角色'] == '受'
                處 = [詞[x['誰']] for x in 角 if x['號'] == r['號'] and x['角色'] in (('主',) if 有 else ('處',)) and (x['誰'] in 詞)]
                處 = [d['原形'] for d in 處 if d['型別'] not in ('', '時間', '人', '動物')] + [m['修'] for m in 語.取欄(行, '修') if m['號'] == r['號'] and m['修'] == 'outside']
                出.append((物, n['值'], 有, 動[r['號']], 處))
        return 出
    所問 = 看(句們[-1])
    問, 前 = ([x for x in 所問 if x[1] == 'x' and x[3]['情形'] == '沒做'], [x for s in 句們[:-1] for x in 看(s)])
    問處 = {p for x in 所問 if x[1] == 'x' and x[2] for p in x[4]}
    if 到了 and 問處 and (去 := next((動['原字'] for 物, _, 有, 動, 處 in 前 if not 有 and 動['原形'] in 到達 and 處 and (not {*處} & 問處) and any((x[0] == 物 and x[1] == 'x' for x in 所問))), '')):
        return 去
    for 物, _, _, 動, _ in 問:
        群處 = {p for 物二, _, 有, _, 處 in 前 if 有 and 物二 == 物 for p in 處}
        if 群處 and any((物二 == 物 and (not 有) and (動二['原形'] == 動['原形']) and 處 and (not {*處} & 群處) for 物二, _, 有, 動二, 處 in 前)):
            return 動['原字']
    return ''

def _寫了多少(段: str) -> bool:
    import 數
    import 數詞
    頭 = 段.split()[0].lower()
    if (頭.isdigit() or 頭 in 數詞.整數詞()) and (not re.search('(?i)\\b(?:tomorrow|next [a-z]+|later)\\b', 段)):
        return True
    from 基本.查 import 用處的字
    return 段.split()[0].lower() in 用處的字('全部', '每一個') or any((n.值 is not None and '/' in str(n.值) for n in 數.吃數(段)))

def _有人進出沒算到(q, 句們, 算過=()) -> str:
    import 字義
    問 = 句們[-1]
    頭 = re.match('(?i)((?:when|after|if|once) .+?),? (?=how many\\b)', 問)
    for s in [*句們[:-1], *([頭[1]] if 頭 else [])]:
        for 段 in re.split(f'(?:,| and| but| then|;)+ (?:then )?(?=(?:an?|another|one|they|everyone|he|she|{字義._數}|[A-Z][a-z]+) )', s.rstrip('.')):
            誰 = 段 and 字義.誰進出(段.strip(), 問, q)
            if 誰 and s in 算過 and (誰[1] is not None or _寫了多少(段)):
                continue
            if 誰 and (誰[1] is None or (not re.search('\\d', 段) and (not (誰[1] > 1 and re.match(f'{字義._數}\\b', 段.strip(), re.I))))):
                return 段.strip()[:60]
    return ''

def _買了沒說多少錢(句們) -> str:
    import 世界事實
    問 = 句們[-1]
    m = re.search('(?i)\\bhow (?:much money|many ([a-z]+)) .*?\\b(?:have|has|left|now)\\b', 問)
    if not m or (m[1] and (not str(世界事實.量綱(m[1])[0]).endswith('貨幣'))):
        return ''
    身 = ' '.join(句們[:-1])
    if m[1]:
        from 分層 import 常識工具
        外幣 = {w for x in 常識工具._知識庫() if str(x.get('語境', '')).startswith('錢') and (not x.get('多義')) and ((x.get('換算') or {}).get('單位') not in ('cent', 'dollar')) for w in x['詞']}
        異 = [w for w in re.findall('\\d ([a-z]+)', 身) if w in 外幣]
        if 異 and (not re.search('(?i)\\b(?:worth|equals?|exchang\\w+|convert\\w*|per|each|rate)\\b', 身)):
            return f'{異[0]} 換 {m[1]}'
    for x in re.finditer('(?:\\$ ?\\d[\\d,.]*|\\d dollars?)(?: worth)? of ([a-z]+)\\b', 身):
        if any((世界事實._上位含(x[1], 類) for 類 in ('food', 'artifact'))) and (not str(世界事實.量綱(x[1])[0]).endswith('貨幣')):
            return x[0]
    if re.search('\\bhas (?:\\$ ?)?\\d', 句們[0]) and (早 := re.search('\\b(?:spent|paid) (?:\\$ ?)?\\d[^.]*? (?:yesterday|ago|last (?:week|night|month|year))\\b', 身)):
        return 早[0]
    if re.search('(?i)\\b(?:spen[dt]s?|pay|pays|paid|costs?|price[ds]?|half|percent|free|worth|each|earn\\w*)\\b|%', 身):
        return ''
    if (找 := re.search('\\b(?:gets?|got|receives?|received) [^.]*?\\d[^.]*? (?:of|in) change\\b', 身)):
        return 找[0]
    買 = re.search('\\b(?:buys?|bought|purchase[sd]?|orders?|ordered|sells?|sold) (?:\\d[\\d,]*|an?|some|the|his|her) (?!dollars?\\b|cents?\\b)[a-z]+', 身)
    if not 買 or re.search('(?i)\\b(?:at first|originally|to (?:start|begin)|in the beginning|before)\\b', 問):
        return ''
    人 = re.search('\\b(?:does|do|did|has|have|will) ([A-Z][a-z]+)\\b', 問)
    句 = next((x for x in 句們[:-1] if 買[0] in x), '')
    if 人 and 人[1] not in 句 and re.match('[A-Z][a-z]+ (?:then |also |just )?(?:buys?|bought|purchase|order|sells?|sold)', 句) and (not re.match('(?:He|She|They|We|It|Then)\\b', 句)):
        return ''
    餘 = re.sub('\\b(?:has|have|had|(?:start|began|begin)\\w* (?:out )?with|with|gives?|gave|gets?|got|finds?|found|saves|saved) (?:him |her |[A-Z][a-z]+ )?(?:\\$ ?\\d[\\d,.]*|\\d[\\d,.]* (?:dollars?|cents?))', ' ', 身)
    return 買[0] if not re.search('\\$|\\b(?:dollars?|cents?)\\b', 餘) else ''

def _所問物只說有一些(q, 句們) -> str:
    import 數
    if not re.search('\\d', 數量正規.正規(q)[0]) and all((n.值 == 1 for n in 數.吃數(q.lower()))) and (物 := re.search('(?i)\\bhow many ([a-z]+)', 句們[-1])) and re.search(f'(?i)(?<!as )\\b(?:a few|several|some|many|a lot of|lots of|plenty of) (?:[a-z]+ )?{物[1]}\\b', ' '.join(句們[:-1])):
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
    前 = re.match('(?i)^(?:if|given|since|when)\\b.*, (?=(?:what|how)\\b)', 問)
    q, 問 = (q[:len(q) - len(問)] + (前[0] if 前 else ''), 問[前.end():] if 前 else 問)
    期 = '(year|month|week|day)'
    問期 = {x.lower() for x in re.findall(f'(?i)\\b(?:whole|entire|full|next|a|one|per|each|every|the) {期}\\b', 問)} | {_期間副詞[x.lower()] for x in re.findall('(?i)\\b(monthly|weekly|daily|yearly)\\b', 問)}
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
