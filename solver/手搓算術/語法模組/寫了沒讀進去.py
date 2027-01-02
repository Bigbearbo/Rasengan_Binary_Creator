# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 全部的說法
import 寫明沒照算
import 擋下
import 數詞
import 問的跟算的
import 少算了一筆
import 詞形
import 題文正規
_幾 = {w: v for w, v in 數詞.一到(12).items() if v > 1}
_次 = {'twice': 2, **_幾}
_分 = 數詞.分數值
_變 = '(?:increase|decrease|change|rise|drop|reduction|gain|loss)'

def _事件行(表):
    return re.findall('(?m)^t[1-9]\\d* .+$', 表)

def 比較詞當成東西(q, 問, 表, r) -> str:
    m = re.search('(?m)^名 (\\S+) = (fewer|less|more|extra|did|does|do)\\b', 表)
    if m and re.search(f'(?m)^t\\d+ .*\\b{re.escape(m[1])}\\b', 表):
        return f"把「{m[2]}」當成一種東西（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 問兩個人只算一個(q, 問, 表, r) -> str:
    m = re.search('\\b([A-Z][a-z]+)(?:, ([A-Z][a-z]+))*,? and ([A-Z][a-z]+)\\b', 問)
    們 = re.findall('[A-Z][a-z]+', m[0]) if m else []
    if not m or not re.search('(?i)\\b(?:combined|together|altogether|total|sum|in all)\\b', 問):
        return ''
    帳 = re.search('(?m)^問 ([^.\\s@]+)\\.', 表)
    名 = 帳 and re.search(f'(?m)^名 {re.escape(帳[1])} = ([^;\\n]+?) ;', 表)
    if 名 and 名[1].strip() in 們:
        return f"問 {'、'.join(們)} 合計，表只問了 {名[1].strip()}（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 連做幾次只做一次(q, 問, 表, r) -> str:
    m = re.search(f'(?i)\\b(?:(twice)|({數詞.串(_幾)}|\\d+) times) (?:in succession|in a row|consecutively|one after (?:the other|another))\\b', q) or re.search(f'(?i)\\b({數詞.串(_幾)}|\\d+) (?:successive|consecutive) (?:times|increases|decreases|discounts|rises|drops|cuts|reductions)\\b', q)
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
    for m in re.finditer(f'(?i)\\b(half|(?:a|one)[ -]{數詞.串(_分)}) (?:of )?(?:the |its |that |his |her |their )?(original|initial|starting|drained|removed|added|sold|used|spent|eaten|lost|poured|given)\\b', q):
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
    表 = 寫明沒照算.代成數(表)
    if (帳 := re.search('(?m)^問 ([^.\\s@]+\\.[^.\\s@]+)', 表)) and re.search(f'(?m)^t0 加總\\({re.escape(帳[1])}, ', 表):
        return f"問剩下，答的是整群（原答 {r.get('答')}）：{問[:80]}"
    if any((F(n) == F(str(r.get('答'))) for n in re.findall('(?m)^t0 量\\([^,]+, [^,]+, (\\d+(?:/\\d+)?)\\)', 表))) and re.fullmatch('\\d+(?:/\\d+)?', str(r.get('答'))) and (not re.search('(?m)^t0 (?:加總|比較|率)\\(', 表)) and (len(題文正規.切句(q)) >= 2) and (len(re.findall('\\b\\d+\\b', q)) >= 2) and (F(str(r['答'])) in {F(n) for n, *_ in 少算了一筆._數列(q)}):
        return f"問剩下，答的是一開始的數，沒有任何離開的事件（原答 {r.get('答')}）：{問[:80]}"
    return ''

def _表上的數(表) -> set:
    return {F(x) for x in re.findall('(?<![\\w.])-?\\d+(?:/[1-9]\\d*|\\.\\d+)?(?![\\w./])', '\n'.join((l.split('#')[0] for l in 表.splitlines())))}

def 幾倍沒進表(q, 問, 表, r) -> str:
    值 = _表上的數(表)
    for s in 題文正規.切句(q)[:-1]:
        for m in re.finditer(f'(?i)\\b(?:(half|twice)|({數詞.串(_幾)}|\\d+) times) as (?:many|much|long|far|old|tall|heavy|fast|expensive)\\b|(?<!than )\\b(half|twice|double|triple) (?:that|the [a-z]+) of (?=the|[A-Z]|his|her|their|its)', s):
            倍 = F(數詞.倍數詞[m[3].lower()]) if m[3] else F(1, 2) if m[1] and m[1].lower() == 'half' else F(_次.get((m[1] or m[2]).lower()) or int(m[2]))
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

def _數字詞():
    return '|'.join((w for w in 數詞.整數詞(百=False, 打=False) if w != 'one'))
_多字 = _數字詞()

def _句數(s):
    字 = 數詞.整數詞(百=False, 打=False)
    return [F(字[x.lower()]) if x.lower() in 字 else F(x.rstrip(',').replace(',', '')) for x in re.findall('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?(?![\\w%])|\\b[A-Za-z]+\\b', s) if x[0].isdigit() or (x.lower() in 字 and x.lower() != 'one')]

def _有乘(表) -> bool:
    return bool(re.search('(?m)^t\\d+ (?:率|重複|乘方|取分)\\(|倍 |\\d\\*', 表))

def 每一份只加一次(q, 問, 表, r) -> str:
    for s in 題文正規.切句(q):
        for m in re.finditer("(?i)\\beach of (?:his|her|its|their|[A-Z][a-z]+'s) (?!\\d)(?:[a-z]+ )??([a-z]+s)\\b", s):
            if re.search(f'(?i)\\b(?:one|1) (?:[a-z]+ )?{m[1][:-1]}\\b', q) and re.search('(?m)^t\\d+ (?:率|重複)\\(', 表) and re.search('(?m)^量 \\w+ = 1$|= 1(?: |$)', 表):
                return f"「{m[0]}」不只一個，不能只算 1 個（原答 {r.get('答')}）：{s[:80]}"
            半 = next((x for x in re.split(',|\\band (?=\\d|(?:he|she|it|they) )', s) if m[0] in x), s)
            for n in _句數(半):
                if len(re.findall(f'(?m)^t\\d+ (?:量|移轉)\\([^\\n]*, {n}\\)', 表)) == 1 and (not re.search(f'(?m)^t\\d+ 率\\([^\\n]*\\b{n}\\b|\\b{n}\\*|\\*{n}\\b', 表)):
                    return f"「{m[0]}」每個都有 {n}，表只加了一次（原答 {r.get('答')}）：{s[:80]}"
        m = re.search('(?i)\\b(?:every|each) ([a-z]+) (?:has|have|brings?|gets?) (an? [a-z]+(?:,? and an? [a-z]+)*)|\\b([a-z]+s),? who each (?:has|have|brings?|gets?) (an? [a-z]+(?:,? and an? [a-z]+)*)', s)
        if m and (not _有乘(表)) and re.search('(?i)\\b(?:total|altogether|in all|people|how many)\\b', 問):
            return f"「{m[0]}」要乘人數，表裡沒有乘（原答 {r.get('答')}）：{s[:80]}"
    return ''

def 兩種每一份加成一種(q, 問, 表, r) -> str:
    身 = ' '.join(題文正規.切句(q))
    處 = {x.lower() for x in re.findall('(?i)\\b(?:each|every|per) ([a-z]+)\\b', 身)}
    if len(處) < 2:
        return ''
    import 標準說法
    數 = set(_句數(身)) | set(_句數(標準說法.照題(q)))
    for n in {F(x) for x in re.findall('(?m)^t\\d+ 率\\([^\\n]*, (\\d+(?:/\\d+)?)\\)', 表)} - 數:
        if any((a != n - a and n - a in 數 for a in 數)):
            return f"每份 {n} 是兩種每一份加起來的（{'、'.join(sorted(處))}），題目沒有這個數（原答 {r.get('答')}）"
    return ''

def 加幾成加到時數上(q, 問, 表, r) -> str:
    for s in 題文正規.切句(q):
        m = re.search('(?i)\\b(?:hourly [a-z]+|(?:pay|wage|rate|salary|earnings|price|speed)s?)\\b[^.,]*?\\b(\\d+)(?:%| percent) (higher|more|lower|less)\\b', s)
        if m:
            倍 = 1 + (1 if m[2].lower() in ('higher', 'more') else -1) * F(int(m[1]), 100)
            for t in re.findall('(?i)\\b(\\d+) (?:hours?|days?|weeks?|minutes?)\\b', s):
                if re.search(f'(?m)^t\\d+ 量\\([^\\n]*, {F(t) * 倍}\\)', 表):
                    return f"「{m[0]}」漲的是錢，表卻把 {t} 小時改成 {F(t) * 倍}（原答 {r.get('答')}）：{s[:80]}"
    return ''

def 每天一段當成整天(q, 問, 表, r) -> str:
    日 = re.findall('(?m)^量 (\\S+) = \\d+ ; 常識：1 (?:day|week|month) = \\d+ (?:second|minute|hour)\\b', 表)
    日 = [k for k in 日 if not re.search(f'(?m)^t\\d+ 率\\([^\\n]*/{re.escape(k)}\\b', 表)]
    if not 日 or not any((re.search(f'(?m)^t\\d+ 加總\\([^\\n]*\\d\\*{re.escape(k)}\\b', 表) for k in 日)):
        return ''
    段 = '(?:\\d+(?:\\.\\d+)?|an?|half an) (?:hours?|minutes?)\\b'
    for s in 題文正規.切句(q):
        m = re.search(f'(?i)\\b(?:every|each) (?:day|night|morning)\\b[^.]*?\\b{段}|{段}[^.]*?\\b(?:(?:every|each|per|a) (?:day|night|morning)|daily|on each of \\S+ days)\\b', s)
        if m:
            return f"「{m[0]}」每天只有一段時間，表把整天都算進去（原答 {r.get('答')}）：{s[:80]}"
    return ''

def 再做一次沒算(q, 問, 表, r) -> str:
    句們 = 題文正規.切句(q)
    for i, s in enumerate(句們):
        m = re.search('(?i)\\brepeat(?:s|ed)? (?:this|that|the|it)\\b[^.]*?\\b(?:a second time|again|once more|one more time)\\b', s) or re.search('(?i)\\b(?:returns?|returned|goes back|went back|c[oa]mes? back|walk(?:s|ed) back|drove back)\\b[^.]*?\\b(?:as (?:he|she|they|it) (?:had )?c[oa]me|the same (?:way|route|path|road)|of equal length)\\b', s)
        if not m:
            continue
        import 長方水箱
        數 = _句數(長方水箱.寫成數(s[:m.start()])) or next((x for t in reversed(句們[:i]) if (x := _句數(長方水箱.寫成數(t)))), [])
        值 = _表上的數(表)
        if any((re.search(f'(?m)^t\\d+ 加總\\([^\\n]*\\b{re.escape(k)}\\b[^\\n]*\\b{re.escape(k)}\\b', 表) for k, n in re.findall('(?m)^量 (\\S+) = (\\d+)\\b', 表) if int(n) in 數)):
            continue
        積 = [數[0] * 數[1]] if len(數) == 2 else []
        if 數 and (not any((2 * n in 值 or str(r.get('答')) == str(2 * n) or len(re.findall(f'(?m)(?:^t\\d+ .*[ (]|^量 \\S+ = ){n}\\b', 表)) > 1 for n in [*數, sum(數), *積]))) and (not re.search('(?m)^t\\d+ 重複\\(|倍 2\\)|2\\*', 表)):
            return f"「{m[0]}」要再算一次，表只算一次（原答 {r.get('答')}）：{s[:80]}"
    return ''

def 給了別人自己沒少(q, 問, 表, r) -> str:
    if not re.search('(?i)\\b(?:keep|keeps|kept|left|remain\\w*|still have)\\b', 問):
        return ''
    給 = re.search('(?i)\\b(?:shared|shares|gave|gives|distributed|distributes|handed out|divided|split) (?:some|part|a few|several)\\b[^.]*?\\b(?:to|with|among|between)\\b', q)
    帳 = re.search('(?m)^問 ([^.\\s@]+)\\.(\\S+?)(?:@\\S+)?\\s*$', 表)
    if 給 and 帳:
        人 = re.escape(帳[1])
        if not re.search(f'(?m)^t\\d+ (?:移轉|移動|取分)\\({人} ->', 表) and re.search(f'(?m)^t\\d+ (?:移轉|移動)\\(外 -> (?!{人}\\b)', 表):
            return f"「{給[0]}」給出去的沒有從自己扣（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 原本答成後來的(q, 問, 表, r) -> str:
    if not re.search('(?i)\\b(?:at first|originally|initially|to (?:start|begin) with|in the beginning|at the (?:start|beginning))\\b', 問):
        return ''
    import 切先後
    句們 = [x for x in 題文正規.切句(q.strip()) if x.strip()][:-1]
    給過 = [x for y in 句們 for x in re.split(',? and |, ', y) if 切先後._拿出去(x) and any(((v := 切先後._動(w)) and v[1] == '過' for w in re.findall('[a-z]+', x)))]
    for x in 句們 if 給過 else ():
        m = re.search('\\b(kept|keeps|has|have) (\\d[\\d,]*) ', x)
        if m and str(r.get('答')) == m[2].replace(',', ''):
            return f"「{m[0].strip()}」是後來的，不是原本的（原答 {r.get('答')}）：{問[:60]}"
    return ''

def _從現在推回去(句們) -> str:
    import 切先後
    有數 = [(x, _句數(x)) for x in 句們 if _句數(x)]
    現 = [x for x, _ in 有數 if re.search('\\b(?:has|have|there are|there is)\\b', x)]
    if len(現) != 1 or len(有數) < 2 or any((len(n) != 1 for _, n in 有數)):
        return ''
    return str(sum(((1 if x in 現 or 切先後._拿出去(x) else -1) * next(iter(n)) for x, n in 有數)))

def 換了類卻沒搬(q, 問, 表, r) -> str:
    import 詞形, 數詞
    數字 = 數詞.整數詞(百=False, 打=False)
    句們 = 題文正規.切句(q.strip())[:-1]
    字們 = [[str(數字[w]) if w in 數字 else 詞形.幹(w) or w for w in re.findall('[a-z]+|\\d[\\d,]*', x.lower())] for x in 句們]
    for i, 字 in enumerate(字們):
        種 = [(int(n.replace(',', '')), 甲, 物) for n, 甲, 物 in zip(字, 字[1:], 字[2:]) if n[0].isdigit() and 甲.isalpha() and 物.isalpha()]
        for (n甲, 甲, 物), (n乙, 乙, 物乙) in ((x, y) for x in 種 for y in 種 if x[1] != y[1]):
            if 物 != 物乙:
                continue
            for 後 in 字們[i + 1:]:
                位 = next((k for k in range(len(後) - 1) if 後[k] == 甲 and 後[k + 1] == 物), None)
                if 位 is None or not any((w[0].isdigit() for w in 後[:位])) or 乙 not in 後[位 + 2:] or {'than', 'as', 'and', 'or', 'not'} & set(後) or (f'{乙} {物}' in ' '.join(後)):
                    continue
                問字 = ' '.join((詞形.幹(w) or w for w in re.findall('[a-z]+', 問.lower())))
                if str(r.get('答')) in {str(n) for n, x in ((n甲, 甲), (n乙, 乙)) if f'{x} {物}' in 問字}:
                    return f"有幾個 {甲} {物} 變成 {乙} 了，答案還是原來的數（原答 {r.get('答')}）"
    return ''

def 每一個都拿卻只拿一次(q, 問, 表, r) -> str:
    for x in 題文正規.切句(q.strip())[:-1]:
        if re.search('(?i)\\bfrom (?:each|every)\\b', x) and re.search('(?m)^t\\d+ 率\\(', 表):
            for n in _句數(x):
                if re.search(f'(?m)^t\\d+ 移轉\\([^)]*, {re.escape(str(n))}\\)', 表):
                    return f"從每一個都拿走 {n}，只算了一次（原答 {r.get('答')}）：{x[:60]}"
    return ''

def 一進一出卻加起來(q, 問, 表, r) -> str:
    if '加總(' not in 表 or len(re.findall('(?m)^t\\d+ 率\\(', 表)) < 2 or re.search('(?i)\\b(?:total|altogether|in all)\\b', 問):
        return ''
    import 切先後, 字組
    流出 = {v[0] for w in 字組.字('流出動詞') if (v := 切先後._動(w))}
    去名 = lambda y: re.sub('(?i)\\b(an?|the|each|every|\\d+) [a-z]+', '\\1', y)
    往外 = lambda y: 切先後._拿出去(去名(y)) or any(((v := 切先後._動(w)) and v[0] in 流出 for w in re.findall('[a-z]+', 去名(y).lower())))
    for x in 題文正規.切句(q.strip()):
        段 = [y for y in re.split('(?i),? \\b(?:and|but|while)\\b |, ', x) if re.search('\\d', y) and re.search('(?i)\\b(?:per|each|every|an?) \\w+', y)]
        率們 = [_句數(y)[0] for y in 段 if _句數(y)]
        數 = {0, *(n for y in 題文正規.切句(q.strip()) for n in _句數(y))}
        try:
            加了 = any(((float(r.get('答')) - float(n)) / float(sum(率們)) in {float(m) for m in 數} for n in 數))
        except (TypeError, ValueError, ZeroDivisionError):
            加了 = True
        if len({往外(y) for y in 段}) == 2 and 加了:
            return f"一個進一個出，卻加起來了（原答 {r.get('答')}）：{x[:60]}"
    return ''

def 每週都花卻只花一次(q, 問, 表, r) -> str:
    if '重複(' not in 表:
        return ''
    值 = dict(re.findall('(?m)^量 (\\S+) = (\\S+)', 表))
    一次 = {值.get(v, v) for v in re.findall('(?m)^t\\d+ 移轉\\([^()]*, (\\S+?)\\)', 表)}
    for x in 題文正規.切句(q.strip()):
        for m in re.finditer('(?i)\\$?(\\d+(?:\\.\\d+)?)(?: [a-z]+){0,3} (?:an?|per|each|every) (second|minute|hour|day|week|month|year)\\b[^,.]*? for \\S+ \\2s\\b', x):
            if m[1] in 一次:
                return f"每 {m[2]} 都有，卻只算一次（{m[1]}，原答 {r.get('答')}）：{x[:60]}"
    return ''

def 兩段只加一段(q, 問, 表, r) -> str:
    if not re.search('(?i)\\b(?:total|altogether|in all|combined|both|two (?:days|nights|weeks))\\b', 問):
        return ''
    if any((w in 問 and re.search(f'\\b{w}\\b', q[:-len(問)]) for w in re.findall('\\b[A-Z][a-z]+day\\b', 問))):
        return ''
    寫的 = re.sub('#[^\\n]*', '', 表)
    們 = {}
    for 名, 根, n in re.findall('(?m)^量 (([^\\W\\d]+)\\d+) = (\\d\\S*)', 寫的):
        if 根 != 'x':
            們.setdefault(根, []).append((len(re.findall(f'(?<!\\w){re.escape(名)}(?!\\w)', 寫的)), n))
    import 切先後
    from 基本 import 換寫
    動們 = lambda y: {v[0] for w in re.findall('[a-z]+', y.lower()) if (v := 切先後._動(w)) and v[1] != '助'}
    人們 = lambda y: {w for w in re.findall('\\b[A-Z][a-z]+\\b', y) if not w.endswith('day') and w not in ('How', 'Then', 'After', 'Before', 'He', 'She', 'They', 'In', 'On', 'The')}
    問人, 問動 = (人們(問), 動們(問))

    def 同一件(n) -> bool:
        for x in 題文正規.切句(q.strip())[:-1]:
            for y in re.split('(?i), | and (?=[a-z]+ed\\b|[a-z]+ for\\b)', x):
                if n in {str(m) for m in _句數(y)}:
                    return not (問人 and 人們(y) - 問人) and (not (問動 and 動們(y) and (not 動們(y) & 問動)))
        return True
    for 根, 群 in 們.items():
        漏 = [n for 次, n in 群 if 次 == 1 and 同一件(n)]
        if 漏 and len(漏) < len(群):
            return f"一共只加了一部分，沒加 {'、'.join(漏)}（原答 {r.get('答')}）"
    return ''

def 拿走一個卻沒扣(q, 問, 表, r) -> str:
    m = re.search('(?i)\\bhow many ([a-z ]+?) (?:is|are|was|were|does|do|did|has|have|will|remain|can)\\b', 問)
    if not m or re.search('(?i)(?<!\\bthe )\\bfirst\\b|\\b(?:before|begin|start|beginning|originally)\\b', q):
        return ''
    import 切先後, 同名, 詞形
    from 移轉讀者 import 動詞表
    根 = lambda w: 詞形.幹(w) or w
    物 = 根(m[1].lower().split()[-1])
    號們 = [h for h, 名 in re.findall('(?m)^名 (\\S+) = ([^;\\n]+?) ;', 表) if 根(名.lower().split()[-1]) == 物]
    誰 = re.search('(?m)^問 ([^.\\s@]+)\\.', 表)
    if any((re.search(f"移轉\\([^,\\n]*{(re.escape(誰[1]) if 誰 else '')}[^,\\n]*, {re.escape(h)}, ", 表) for h in 號們)):
        return ''
    句們 = 題文正規.切句(q.strip())
    for i, x in enumerate(句們[:-1]):
        if not i or re.search('(?i)\\b(?:each|every)\\b', x) or re.search("(?i)\\b(?:not|never|refus\\w+|forg\\w+|wants?|n't)\\b|n't", x) or (str(r.get('答')) not in {str(n) for y in 句們[:i] for n in _句數(y)}):
            continue
        for 件 in re.finditer(f"(?i)\\b(?:an?|one|the (?:{'|'.join(同名.第幾)})) ((?:[a-z]+ ){{0,2}}?)([a-z]+)\\b", x):
            動們 = [v[0] for w in re.findall('[a-z]+', x[:件.start()].lower()) if (v := 切先後._動(w)) and v[1] != '助']
            if 根(件[2].lower()) == 物 and 動們 and any((k == 動們[-1] or k.startswith(動們[-1] + ' ') for k in 動詞表())):
                return f"「{件[0]}」是 1 個，表裡沒有這件事（原答 {r.get('答')}）：{x[:60]}"
    return ''

def 兩批袋子乘了兩次(q, 問, 表, r) -> str:
    if sum((bool(re.search('(?i)\\b(?:each|every|per)\\b', x)) for x in 題文正規.切句(q.strip())[:-1])) < 2:
        return ''
    堆 = {}
    for 底, 物, 裡 in re.findall('(?m)^t\\d+ 重複\\(([^.\\s@]+)\\.([^\\s@,]+)@\\S+, 移轉\\([^,]+, ([^,]+), [^)]*\\)\\)', 表):
        堆.setdefault((底, 物, 裡), []).append(1)
    for (人, 物, _), 次 in 堆.items():
        if len(次) > 1 and re.search(f'(?m)^t\\d+ 移轉\\([^,\\n]* -> {re.escape(人)}, {re.escape(物)}, ', 表):
            return f"兩批合成一堆，每個都乘了 {len(次)} 次（原答 {r.get('答')}）：{q[:60]}"
    return ''

def 代號丟了(q, 問, 表, r) -> str:
    import 具名實體
    類們 = {}
    for _, _, 類, 號 in 具名實體.找(q):
        類們.setdefault(類, set()).add(號)
    for 名 in re.findall('(?m)^名 \\S+ = ([^;\\n]+?) ;', 表):
        if len(類們.get(名.strip().lower(), ())) > 1:
            return f"{名.strip()} 有 {'、'.join(sorted(類們[名.strip().lower()]))}，表裡沒分開（原答 {r.get('答')}）"
    return ''

def 除了的沒扣(q, 問, 表, r) -> str:
    除 = '(?:except(?: for)?|but|other than|apart from)'
    from 基本 import 換寫
    import 切先後
    動們 = lambda y: {v[0] for w in re.findall('[a-z]+', y.lower()) if (v := 切先後._動(w)) and v[1] != '助' and (v[0] not in ('have', 'be'))}
    句們 = 題文正規.切句(q.strip())[:-1]
    for x in 句們:
        m = re.search(f'(?i)\\b(?:all|every one|each)\\b[^.,]*?\\b{除} (\\d+)\\b', x)
        if m and str(r.get('答')) == m[1] and 動們(' '.join(re.findall('(?i)\\b(?:did|does|do|will)\\b(.*)', 問))) & 動們(x) and (not re.search("(?i)\\b(?:left|remain\\w*|still|not|have|has|there)\\b|n't", 問)):
            return f"除外的 {m[1]} 個當成答案（原答 {r.get('答')}）：{x[:60]}"
        m = re.search(f'(?i)\\bevery day {除}(?: on)? [A-Z][a-z]+days?\\b', x)
        if m and str(r.get('答')) in {str(n * 7 * w) for n in _句數(x) for w in {1, *(k for y in [*句們, 問] for k in _句數(y))}}:
            return f"休息的那天也算進去了（原答 {r.get('答')}）：{x[:60]}"
        m = re.search(f'\\b(?i:(?:each|every)(?: one)?(?: of)?(?: the)? [a-z]+|everyone|everybody)(?: {除}|[^.,]*? except(?: for)?) (?!.*day\\b)', x)
        if m and str(r.get('答')) in {str(a * b) for a in _句數(x) for y in [*句們, 問] if y != x for b in _句數(y)}:
            return f"除外的那幾個也算進去了（原答 {r.get('答')}）：{x[:60]}"
    return ''

def 拿走一份卻沒扣(q, 問, 表, r) -> str:
    句們 = 題文正規.切句(q.strip())[:-1]
    for i, x in enumerate(句們):
        m = re.search('(?i)\\b(\\d+) ([a-z]+) (?:with|of|(?:each )?(?:has|have|holds?|contains?)) (\\d+) (?:[a-z]+ )?(?!in\\b|on\\b)([a-z]+)(?: (?:(?:in|on) )?(?:each|every)\\b|[.])', x)
        if not m or str(r.get('答')) != str(int(m[1]) * int(m[3])):
            continue
        import 切先後
        import 詞形
        from 移轉讀者 import 動詞表
        根 = lambda w: 詞形.幹(w) or w
        for y in 句們[i + 1:]:
            for 件 in re.finditer('(?i)\\b(?:an?|one|another) (?:[a-z]+ )?([a-z]+)\\b', y):
                動們 = [v[0] for w in re.findall('[a-z]+', y[:件.start()].lower()) if (v := 切先後._動(w)) and v[1] != '助']
                if 根(件[1].lower()) in (根(m[2].lower()), 根(m[4].lower())) and 動們 and any((k == 動們[-1] or k.startswith(動們[-1] + ' ') for k in 動詞表())) and (not re.search("(?i)\\b(?:not|never|each|every)\\b|n't", y)):
                    return f"「{件[0]}」走了或來了，表裡沒有（原答 {r.get('答')}）：{y[:60]}"
    return ''

def _整個走的容器(q: str) -> tuple:
    句們 = 題文正規.切句(q.strip())
    if len(句們) < 3 or not re.search('(?i)\\bhow many\\b', 句們[-1]):
        return None
    import 基本
    import 螺旋語 as 語
    from 概念 import 放在一起, 每一個裡面
    底 = [基本.讀(x) for x in 句們[:-1]]
    詞 = {f"{d['號']}@{k}": d for k, y in enumerate(底, 1) for d in 語.取欄(y, '詞')}
    裝 = [(詞[x['在哪']]['原形'], 詞[m]['原形'], x['在哪']) for x in 語.取欄(放在一起.讀全(底), '集') for m in x['成員'].split() if x['在哪'] in 詞 and m in 詞]
    裝 += [(x['底'], x['物'], x['底號']) for x in 語.取欄(每一個裡面.讀全(底), '每份') if x['底幾個'] == '1']
    for k, y in enumerate(底[1:], 2):
        類 = {d['號']: d['類'] for d in 語.取欄(y, '類')}
        發生 = {d['號'] for d in 語.取欄(y, '動') if d['情形'] == '發生'}
        前面的 = {d['號'] for d in 語.取欄(y, '提到') if d['怎麼'] == '前面的'}
        切開 = {d['跟'] for d in 語.取欄(y, '數') if not re.fullmatch('\\d+', d['值']) or d['怎麼跟'] != '幾個'}
        for a in 語.取欄(y, '角'):
            種 = 類.get(a['號'], '')
            if a['角色'] != '受' or a['誰'] in 切開 or a['號'] not in 發生 or (f"{a['誰']}@{k}" not in 詞) or (not (種 in ('移動', '用掉', '交出去', '用錢換出去') or (種 in ('拿到', '用錢換進來') and a['誰'] in 前面的))):
                continue
            箱 = 詞[f"{a['誰']}@{k}"]['原形']
            if (內 := {物 for 底名, 物, 在 in 裝 if 底名 == 箱 and int(在.rsplit('@', 1)[-1]) < k}):
                return (句們[k - 1], 內, {x[0] for x in 裝} - {底名 for 底名, 物, _ in 裝 if 物 == 箱})
    return None

def 容器走了裡面沒動(q, 問, 表, r) -> str:
    if re.search('(?:移轉|移動)\\(', 表) or not (走 := _整個走的容器(q)):
        return ''
    句, 內, 箱們 = 走
    import 基本
    import 螺旋語 as 語
    y = 基本.讀(問)
    詞們 = 語.取欄(y, '詞')
    問號 = {n['跟'] for n in 語.取欄(y, '數') if n['值'] == 'x'}
    if any((d['號'] not in 問號 and d['原形'] in 箱們 and (d['單複'] != '多') for d in 詞們)):
        return ''
    return f"整個容器動了，裡面的 {'、'.join(sorted(內))} 有沒有跟著走，表裡沒寫（原答 {r.get('答')}）：{句[:60]}" if {d['原形'] for d in 詞們 if d['號'] in 問號} & 內 else ''

def 賣了幾盒裡面沒少(q, 問, 表, r) -> str:
    帳 = re.search('(?m)^問 ([^.\\s@]+)\\.([^.\\s@]+)', 表)
    名 = dict(re.findall('(?m)^名 (\\S+) = ([^;\\n]+?) ;', 表))
    走 = {m[1] for m in re.finditer('(?m)^t\\d+ (?:移轉|用掉)\\([^,\\n]+, ([^,\\s]+), ', 表)}
    if not 帳 or not 走 or 帳[2] in 走 or (帳[2] not in 名):
        return ''
    身 = q[:len(q) - len(問)]
    for 箱 in {名[x] for x in 走 if x in 名}:
        放 = re.search(f'(?i)\\b(?:{re.escape(名[帳[2]])}\\w*|them|it)\\b[^.]*\\b(?:in|into|inside|among|between)\\b[^.]*\\b{re.escape(箱)}(?:e?s)?\\b', 身)
        if 放 and re.search(f'(?i)\\b{re.escape(箱)}(?:e?s)?\\b', 身[放.end():]) and (not re.search(f'(?i)\\bempty {re.escape(箱)}', 身)):
            return f"走的是 {箱}，裝在裡面的 {名[帳[2]]} 沒有跟著少（原答 {r.get('答')}）：{身[放.start():][:70]}"
    return ''

def 每包幾個都沒用到(q, 問, 表, r) -> str:
    物 = re.search('(?i)\\bhow many (?:more |other )?([a-z]+)', 問)
    if not 物 or not (上 := _表上的數(表)):
        return ''
    根 = re.escape(re.sub('(?:ies|es|s)$', '', 物[1].lower()) or 物[1].lower())
    每 = {int(m[1] or m[2]) for m in re.finditer(f'(?i)(?<![\\d.,])(\\d+) {根}\\w* (?:in|per|inside|on) (?:each|every)\\b|\\b(?:each|every) [a-z]+ (?:has|had|holds?|held|contains?|contained) (\\d+) {根}', q[:len(q) - len(問)])}
    題數 = {int(x) for x in re.findall('(?<![\\d.])\\d+(?![\\d.])', q)}
    if {a * b for a in 每 for b in 題數} - 題數 & {int(x) for x in 上 if x == int(x)}:
        return ''
    全 = {int(n) for n in re.findall('\\b\\d+\\b', q)}
    if any((每個 * 幾 in 上 for 每個 in 每 for 幾 in 全 - {0, 1})):
        return ''
    if r.get('共用線') == '盡量裝滿':
        for 總, 容, 份, 餘 in re.findall('(?m)^# 共用線·盡量裝滿：.*?→ (\\d+)，一份 (\\d+)，拿得到 (\\d+) 份，剩下的 → (\\d+)$', 表):
            if 每 == {int(容)} and int(容) > 0 and (divmod(int(總), int(容)) == (int(份), int(餘))) and (餘 == str(r.get('答'))):
                return ''
    if (除 := re.search('餘數：.*?每 \\S+ (\\d+) 個', 表 + str(r.get('來源')))) and int(除[1]) in 每:
        return ''
    return f"每包 {'、'.join(map(str, sorted(每)))} 個都沒用到（原答 {r.get('答')}）：{問[:60]}" if 每 and 1 not in 每 and (not 每 & {int(x) for x in 上 if x == int(x)}) else ''

def 比價錢方向反了(q, 問, 表, r) -> str:
    m = re.search('(?i)\\bhow (?:much|many) more (?:[a-z]+ )?(?:does|do|did) ([A-Z][a-z]+) have than the ([a-z]+) costs?\\b', 問)
    有, 價 = (re.search(f'\\b{m[1]} (?:has|had) \\$?(\\d+)', q), re.search(f'(?i)\\b(?:the|an?) {m[2]} (?:costs?|is) \\$?(\\d+)', q)) if m else (None, None)
    return f"{m[1]} 的 {有[1]} 沒有比價錢 {價[1]} 多（原答 {r.get('答')}）" if 有 and 價 and (int(有[1]) < int(價[1])) else ''

def 又來一個沒加(q, 問, 表, r) -> str:
    import 詞形
    m = re.search('(?i)\\bhow many ([a-z ]+?) (?:is|are|was|were|does|do|did|has|have|will)\\b.*\\b(?:now|altogether|in all|in total)\\b', 問)
    if not m or '移轉(' in 表:
        return ''
    根 = lambda w: 詞形.幹(w) or w
    物 = 根(m[1].lower().split()[-1])
    句們 = 題文正規.切句(q.strip())
    for i, x in enumerate(句們[1:-1], 1):
        件 = re.search('(?i)\\b(?:another|one more)((?: [a-z]+){1,2})\\b', x)
        if 件 and 物 in {根(w) for w in 件[1].lower().split()} and (not [n for n in _句數(x) if n != 1]) and (str(r.get('答')) in {str(n) for y in 句們[:i] for n in _句數(y)}):
            return f"「{件[0]}」又來 1 個，表裡沒有（原答 {r.get('答')}）：{x[:60]}"
    return ''

def 問一份卻答全部(q, 問, 表, r) -> str:
    m = re.search('(?i)\\bhow many ([a-z]+) (?:are|is|were|does|do|did)\\b.*?\\b(?:in|on|per|for) (?:an?|each|every|one|1|the (?:first|second|third|last|top|bottom|middle)) ([a-z]+)\\b', 問)
    if not m:
        return ''
    文 = ' '.join(題文正規.切句(q.strip())[:-1])
    數 = {int(n) for x in 題文正規.切句(q.strip())[:-1] for n in _句數(x) if float(n).is_integer()}
    物, 裝 = (re.escape(m[1]), re.escape(m[2]))
    for 份 in re.finditer(f'(?i)\\b(\\d+) (?:[a-z]+ )?{物} (?:in|on|per|for) (?:each|every)(?: of the)? {裝}\\b|\\b{裝}(?:e?s)? (?:with|(?:has|have|holds?|contains?)) (\\d+) (?:[a-z]+ )?{物} each\\b|\\b(?:each|every) (?:{裝}|of (?:the )?\\d+ (?:[a-z]+ )?{裝}(?:e?s)) (?:has|holds|contains) (\\d+) (?:[a-z]+ )?{物}\\b', 文):
        n = int(份[1] or 份[2] or 份[3])
        if str(r.get('答')) != str(n) and str(r.get('答')) in {str(n * k) for k in 數 if k > 1}:
            return f"問的是一個 {m[2]}，答的是全部（原答 {r.get('答')}）：{問[:60]}"
    return ''

def 每一個管錯了範圍(q, 問, 表, r) -> str:
    m = re.search('(?i)^how many [a-z ]+? (?:do|did|does|will|have) the ([a-z]+) \\w+', 問.strip())
    import 詞形
    根 = lambda w: 詞形.幹(w.lower()) or w.lower()
    身, 問的 = (q[:len(q) - len(問)], 根(m[1]) if m else '')
    幾 = {根(b): int(a) for a, b in re.findall('(?i)\\b(\\d+) ([a-z]+)\\b', 身)}
    句 = [(前.lower().split()[-1] if 前.lower().startswith('one') else 前.lower(), 根(w), int(k)) for 前, w, k in re.findall('(?i)\\b((?:not |almost |nearly )?(?:each|every)(?: other)?|one) ([a-z]+) (?:[a-z]+ ){1,2}?(\\d+)\\b', 身)]
    try:
        答 = float(r.get('答'))
    except (TypeError, ValueError):
        return ''
    for 前, w, k in 句:
        if (w == 問的 or 前 != 'one') and 前 not in ('each', 'every') and (w in 幾) and (答 == 幾[w] * k):
            return f"「{前} {w}」不是每一個都這樣，卻乘了 {幾[w]}（原答 {r.get('答')}）"
    每 = [(w, k) for 前, w, k in 句 if 前 in ('each', 'every') and w in 幾]
    自己, 全 = (sum((幾[w] * k for w, k in 每 if w == 問的 or not 只)) for 只 in (True, False))
    if 問的 and 自己 and (自己 != 全) and (答 != 自己) and (len({w for w, _ in 每}) > 1) and ('剩' not in 表):
        return f"問的是 {m[1]}，把別的那一群也算進去了（原答 {r.get('答')}）" if 答 == 全 else ''
    return ''

def 要買的沒說價錢(q, 問, 表, r) -> str:
    m = re.search('(?i)\\bneeds? to (?:buy|get|purchase) (?:an?|the|one|\\d+) ([a-z]+)\\s*\\?\\s*$', 問)
    if not m:
        return ''
    import 詞形
    根 = lambda w: 詞形.幹(w) or w
    物 = 根(m[1].lower())
    if 物 in {'item', 'one', 'thing'} or any((根(w) == 物 for w in re.findall('[a-z]+', q[:len(q) - len(問)].lower()))):
        return ''
    return f"要買的 {m[1]}，題目沒說多少錢（原答 {r.get('答')}）：{問[:60]}"

def 問另一個卻答這一個(q, 問, 表, r) -> str:
    m = re.search('(?i)\\bthe other ([a-z]+)\\b', 問)
    if not m:
        return ''
    句們 = 題文正規.切句(q.strip())[:-1]
    全 = {float(n) for x in 句們 for n in _句數(x)}
    for x in 句們:
        if re.search(f'(?i)\\bone (?:of the )?{re.escape(m[1])}', x):
            for n in _句數(x):
                if str(n) == str(r.get('答')) and n != 1 and (2 * float(n) not in 全):
                    return f"問的是另一個 {m[1]}，答的是這一個（原答 {r.get('答')}）：{x[:60]}"
    return ''

def 兩家的人當成一個(q, 問, 表, r) -> str:
    家 = {}
    for 主, k in re.findall("\\b([A-Z][a-z]+)'s ([a-z]+)\\b", q):
        家.setdefault(k, set()).add(主)
    for k, 主們 in 家.items():
        if len(主們) > 1 and len(re.findall(f'(?m)^名 \\S+ = [^;\\n]*\\b{k}\\b[^;\\n]* ; 人', 表)) == 1:
            return f"{'、'.join(sorted(主們))} 的 {k} 是不同的人，表裡只有一個（原答 {r.get('答')}）"
    return ''

def 沒做卻當成做了(q, 問, 表, r) -> str:
    沒 = "(?i)\\b(?:(?:did|does|do|was|were|has|have|had|could|would)(?: not|n't)|never|(?:refused|refuses|forgot|forgets|failed|fails|declined|declines|decided not|chose not) to)\\b"
    import 切先後
    寫的 = re.sub('(?m)#[^\\n]*|^\\(源 .*$|^\\(.*\\(性質 沒發生\\).*$|^[一-龥]{1,3}｜.*$', '', 表)
    for x in 題文正規.切句(q.strip())[:-1]:
        for m in re.finditer(沒, x):
            後 = re.split('(?i),|;|\\b(?:but|and|so|instead|because|until|than)\\b', x[m.end():])[0]
            動 = next((v[0] for w in re.findall('[a-z]+', 後.lower()) if (v := 切先後._動(w)) and v[1] != '助'), '')
            if re.search('(?i)\\b[\\w,]+ of (?:them|the|his|her|their|its)\\b', 後):
                continue
            if not 動 or any(((v := 切先後._動(w)) and v[0] == 動 for w in re.findall('[a-z]+', 問.lower()))):
                continue
            for n in _句數(後):
                if re.search(f'(?<![\\w.@]){re.escape(str(n))}(?![\\w.])', 寫的):
                    return f"沒做的事當成做了（{動} {n}，原答 {r.get('答')}）：{x[:60]}"
    return ''

def 問那幾個卻只算第一個(q, 問, 表, r) -> str:
    for m in re.finditer('(?m)^名 \\S+ = second (\\w+) ;', 表):
        import 詞形
        字們 = re.findall('[a-z]+', 問.lower())
        群 = any((w != m[1] and 詞形.幹(w) == m[1] for w in 字們))
        比 = any((w in ('more', 'fewer', 'less', 'difference') for w in 字們)) and ' than ' not in f' {問.lower()} '
        if (群 or 比) and str(r.get('答')) in {str(n) for x in 題文正規.切句(q.strip())[:-1] for n in _句數(x)}:
            return f"有兩個 {m[1]}，只算了一個（原答 {r.get('答')}）：{問[:60]}"
    return ''

def 還沒到卻先算了(q, 問, 表, r) -> str:
    import 字義
    還沒 = f"(?i)\\b(?:{'|'.join(map(re.escape, 字義._單['還沒到的時候']))})\\b"
    if re.search(還沒, 問) or not re.search('(?i)\\b(?:now|currently|at the moment|does|do|is|are)\\b', 問) or re.search('(?i)\\b(?:will|would|going to|need|needs|have to|has to|must|should|plan|plans|want|wants)\\b', 問):
        return ''
    import 切先後
    import 接基本行
    import 螺旋語 as 語
    from 移轉讀者 import 動詞表
    表們 = 動詞表()
    表數 = set(re.findall('(?<![\\w@.])\\d+(?:/\\d+)?(?![\\w.])', re.sub('#[^\\n]*', '', 表)))
    for x in 題文正規.切句(q.strip())[:-1]:
        字 = re.findall('[a-z]+', x.lower())
        數 = {str(y) for y in _句數(x)} | ({'1'} if re.search('(?i)\\b(?:an?|another)\\b', x) else set())
        if 表 and 數 and (not 數 & 表數):
            continue
        if any((str(y).startswith('丟｜' + x.strip()) for y in r.get('行們') or ())):
            continue
        if (動 := [d for d in 語.取欄(接基本行.誰是誰(x), '動') if d['原形'] != 'be']) and all((d['時態'] == '過去' and d['情形'] == '發生' for d in 動)):
            continue
        if re.search(還沒, re.sub('(?i)\\bas soon as\\b', '', x)) and any(((v := 切先後._動(w)) and v[1] != '助' and (v[0] in 表們 or any((f'{v[0]} {y}' in 表們 for y in 字))) for w in 字)):
            return f"「{x.strip()[:60]}」還沒發生，問的是現在（原答 {r.get('答')}）"
    return ''

def 剩的把拿走的加回來(q, 問, 表, r) -> str:
    餘 = re.search('(?i)\\b(?:the )?(?:remaining|rest|others?)\\b[^.]*?\\b(?:is|are|was|were)\\b(?: colou?r(?:ed)?)? ([a-z]+)\\s*\\.', q)
    if not re.search('(?i)\\b(?:left|remain(?:s|ing)?|rest)\\b', 問) and (not (餘 and re.search(f'\\b{re.escape(餘[1])}\\b', 問))):
        return ''
    if 餘 and re.search('(?i)%|\\bpercent\\b|\\b(?:half|thirds?|quarters?|fourths?|fifths?)\\b', q):
        return ''
    m = re.search('(?m)^問 (\\S+)\\s*$', 表)
    加 = m and re.search(f'(?m)^t\\d+ 加總\\({re.escape(m[1])}, ([^\\n]+)\\)', 表)
    try:
        大 = F(str(r.get('答'))) >= max(_句數(q))
    except (ValueError, ZeroDivisionError):
        return ''
    誰的 = {x.lower() for x in re.findall('(?i)\\b(?:does|do|did) ([a-z]+)\\b', 問)}
    問的人 = {m[1] for m in re.finditer('(?m)^名 (\\S+) = ([^;\\n]+?) ;', 表) if m[2].strip().lower() in 誰的 or 'they' in 誰的}
    if 加 and 大 and (餘 or any((x not in 問的人 and re.search(f'(?<!\\S){re.escape(x)}\\.', 加[1]) for x in re.findall('(?m)^t[1-9]\\d* .*?(?:移轉|移動)\\(外 -> ([^,\\s]+),', 表)))):
        return f"問剩下，表把拿走的也加進去（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 拿走幾成卻變多(q, 問, 表, r) -> str:
    if not (m := re.search('(?i)\\b([a-z]+) (\\d+)(?:%| percent) of (?:them|these|those|it|the)\\b', q)) or int(m[2]) in (0, 100):
        return ''
    for 處, 物, y, 倍 in re.findall('(?m)^t\\d+ 比較\\(([^.\\s]+)\\.([^@\\s,]+)@\\S+, ([^,\\s]+), [^,]+, 倍 (\\d+(?:/\\d+)?)\\)', 表):
        if F(倍) == F(100, int(m[2])) and re.search(f'(?m)^t\\d+ (?:移轉|移動)\\(外 -> {re.escape(處)}, {re.escape(物)}, {re.escape(y)}\\)', 表):
            return f"「{m[0]}」是從裡面拿的，表卻加進去（原答 {r.get('答')}）"
    return ''

def 送到哪裡讀反了(q, 問, 表, r) -> str:
    for m in re.finditer('(?i)\\b(\\d[\\d,]*) (?:[a-z]+ ){1,3}(?:is|are|was|were) (?:delivered|brought|shipped|sent|added|donated|returned) (?:back )?to (?:the|its|his|her|their) ([a-z]+)', q):
        if re.search(f'(?i)\\b{m[2]} (?:has|had|starts?|started|begins?|began|owns?)\\b', q[:m.start()]) and re.search(f"(?m)^t\\d+ (?:移轉|移動)\\([^\\n]+ -> 外, [^,\\n]+, {m[1].replace(',', '')}\\)", 表):
            return f"「{m[0]}」是送進來的，表卻扣掉（原答 {r.get('答')}）"
        if not re.search(f'(?i)\\b{m[2]}\\b', q[:m.start()] + 問) and re.search('(?i)\\bthe ([a-z]+)\\b', 問) and re.search(f"(?m)^t\\d+ (?:移轉|移動)\\(外 -> [^,\\n]+, [^,\\n]+, {m[1].replace(',', '')}\\)", 表):
            return f"「{m[0]}」是送去別處，表卻加進來（原答 {r.get('答')}）"
    return ''

def 做完還要多久沒看全部(q, 問, 表, r) -> str:
    if not re.search('(?i)\\bhow (?:many more|much longer|much more)\\b.*\\b(?:finish|complete|be done)', 問):
        return ''
    for 帳, 物, n in re.findall('(?m)^t0 量\\(([^,\\n]+), ([^,\\n]+), (\\d+(?:/\\d+)?)\\)', 表):
        if len(re.findall(f'{re.escape(帳)}(?:\\.{re.escape(物)}\\b|, {re.escape(物)},| ->)', 表)) == 1:
            return f"問還要多久做完，全部的 {n} 沒有用到（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 平分卻沒有除(q, 問, 表, r) -> str:
    m = re.search('(?i)\\b(?:shared?|split|divided?) (?:(?:them|it|the [a-z]+) )?(?:equally|evenly)\\b', 問)
    if m and (not re.search('(?m)^t\\d+ (?:率|取分|平分|重複)\\(|1/\\d|/\\d', 表)) and (y := re.search('(?m)^問 (\\S+)\\s*$', 表)) and re.search(f'(?m)^t\\d+ 加總\\({re.escape(y[1])}, ', 表):
        return f"「{m[0]}」要除人數，表只有合計（原答 {r.get('答')}）：{問[:80]}"
    return ''

def _所問(表):
    m = re.search('(?m)^問 (\\S+)\\s*$', 表)
    if not m:
        return ''
    同 = re.search(f'(?m)^t\\d+ 比較\\((\\S+), {re.escape(m[1])}, [^,]+, 倍 (?:換|1)\\)', 表)
    return 同[1] if 同 and ('倍 1)' in 同[0] or re.search('(?m)^量 換 = 1\\s*$', 表)) else m[1]

def 問差多少卻答合計(q, 問, 表, r) -> str:
    m = re.search("(?i)\\bdifference (?:in [a-z ]+? )?between\\b|\\bexceed(?:s|ed)?\\b|\\bto (?:match|equal)\\b|\\b(?:matches|equals) (?=(?-i:[A-Z][a-z]+'s)\\b|his\\b|her\\b|their\\b|that of\\b)|\\b(?:earn|make) the same as\\b", 問)
    x = m and _所問(表)
    if x and (加 := re.search(f'(?m)^t\\d+ 加總\\({re.escape(x)}, ([^)]*,[^)]*)\\)', 表)) and ('-' not in 加[1]) and ('差 ' not in 表):
        return f"問「{m[0]}」，表卻把兩邊加起來（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 問他們卻只算一個(q, 問, 表, r) -> str:
    if not re.search('(?i)\\b(?:do|did|will) (?:they|both|the (?:two|three|four))\\b', 問) or not re.search('(?i)\\b(?:altogether|in all|in total|total|combined|together)\\b', 問):
        return ''
    帳 = re.search('(?m)^問 ([^.\\s@]+)\\.([^.\\s@]+)', 表)
    名 = 帳 and re.search(f'(?m)^名 {re.escape(帳[1])} = ([^;\\n]+?) ;', 表)
    if not 名 or re.search('(?i)\\b(?:and|they|them|both|all|total|together)\\b', 名[1]):
        return ''
    另 = [m[1] for m in re.finditer(f'(?m)^t0 量\\(([^,]+), {re.escape(帳[2])}, ([^)\\s]+)\\)', 表) if m[1] != 帳[1] and m[2] not in ('0', '空1')]
    return f"問他們一共，表只問了一個，另外還有人有（原答 {r.get('答')}）：{問[:80]}" if 另 and (not re.search('(?m)^t\\d+ (?:移轉|移動|加總)\\(', 表)) else ''

def 合計漏了一個(q, 問, 表, r) -> str:
    if not re.search('(?i)\\b(?:they|the three|all three|the four)\\b', 問) or not re.search('(?i)\\b(?:altogether|in all|in total|total|combined|together)\\b', 問):
        return ''
    加 = re.search(f"(?m)^t\\d+ 加總\\({re.escape(_所問(表) or '無')}, ([^\\n]+)\\)", 表)
    if not 加 or not (物 := re.search('\\.([^\\s@,.]+)', 加[1])):
        return ''
    有 = set(re.findall(f'([^\\s,.(]+)\\.{re.escape(物[1])}\\b', 加[1]))
    人 = set(re.findall(f'(?m)^t0 比較\\(([^\\s,.(]+)(?:\\.{re.escape(物[1])}(?:@t0)?)?, [^\\n]*\\b{re.escape(物[1])}\\b', 表))
    if len(有) >= 2 and (漏 := {x for x in 人 - 有 if re.search(f'(?m)^名 {re.escape(x)} = ', 表)}):
        名 = re.search(f'(?m)^名 {re.escape(sorted(漏)[0])} = ([^;\\n]+?) ;', 表)
        return f"問他們一共，{(名[1] if 名 else 漏)} 沒有加進去（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 兩人合起來當一人(q, 問, 表, r) -> str:
    for m in re.finditer('\\b([A-Z][a-z]+) and ([A-Z][a-z]+) (?:have |has |had |scored |did )?(?:combined|together|put together)\\b|\\bcombined [a-z]+ of ([A-Z][a-z]+) and ([A-Z][a-z]+)\\b', q[:len(q) - len(問)]):
        前 = re.search('(?i)\\b(?:(?:more|fewer|less) [a-z ]*than|(?:times|twice|half|double|triple)\\b[^.,]*)\\s*(?:the )?$', q[:m.start()])
        甲乙 = [x for x in m.groups() if x]
        號 = [n[1] if (n := re.search(f'(?m)^名 (\\S+) = {x} ;', 表)) else '' for x in 甲乙]
        if not 前 or not all(號):
            continue
        a, b = (re.escape(x) for x in 號)
        兩個 = [行 for 行 in re.findall('(?m)^t\\d+ 加總\\(([^\\n]+)\\)', 表) if re.search(f'\\b{a}\\.', 行) and re.search(f'\\b{b}\\.', 行) and (len([x for x in 行.split(', ')[1:]]) == 2)]
        if not 兩個 and re.search(f'(?m)^t\\d+ 比較\\([^,]+, (?:{a}|{b})\\b', 表):
            return f"「{m[0]}」要先加起來再比，表只拿一個人的（原答 {r.get('答')}）"
    return ''

def 地方當成東西(q, 問, 表, r) -> str:
    for m in re.finditer('(?i)\\b(\\d+|[a-z]+) (?:in|on|at|inside|under) (?:the|his|her|their|a|an|my) ([a-z]+)\\b', q):
        物 = re.search(f'(?m)^名 (\\S+) = {re.escape(m[2].lower())} ;', 表)
        n = _句數(m[1])
        if 物 and n and (not re.search(f'(?i)\\b(?:\\d+|[a-z]+ed|how many|{_多字}) {re.escape(m[2])}(?:e?s)?\\b', q)) and re.search(f'(?m)^t\\d+ 量\\([^,\\n]+, {re.escape(物[1])}, {n[0]}\\)', 表):
            return f"「{m[0]}」是放的地方，表當成有 {n[0]} 個 {m[2]}（原答 {r.get('答')}）"
    return ''

def 每本的錢只算一筆(q, 問, 表, r) -> str:
    for m in re.finditer('(?i)\\b(?:each|every) ([a-z]+) (?:costs?|is|was|weighs?|sells for|sold for) \\$?(\\d+)\\b', q):
        筆 = [_句數(x)[0] for x in re.findall(f'(?i)\\b(\\d+|{_多字}) {re.escape(m[1])}s? (?=(?:about|of|for|with|on|from|in|to)\\b)', q) if _句數(x)]
        率 = re.findall(f'(?m)^t\\d+ 率\\([^,\\n]+, ([^,\\n]+), [^,\\n]+, {m[2]}\\)', 表)
        if len(筆) < 2 or len(率) != 1:
            continue
        底 = re.search(f'(?m)^量 {re.escape(率[0])} = (\\d+)\\s*$', 表)
        if 底 and F(底[1]) in 筆 and (F(底[1]) != sum(筆)):
            return f"{m[1]} 有 {len(筆)} 筆，每個 {m[2]} 只乘了 {底[1]}（原答 {r.get('答')}）：{m[0]}"
    return ''

def 比例沒用到(q, 問, 表, r) -> str:
    項 = re.findall('(?m)^量 (比項\\S+) = ', 表)
    if 項 and (not re.search('(?m)^t\\d+ (?:加總|比較|率|取分)\\(', 表)) and (_表上的數(str(r.get('答'))) <= set(_句數(q))) and (not any((len(re.findall(f'\\b{re.escape(x)}\\b', 表)) > 1 for x in 項))):
        return f"比例記下來了但沒有用到（原答 {r.get('答')}）：{問[:80]}"
    from 每句出事實 import _幹 as 幹
    for m in re.finditer('(?i)\\b(\\d+) ([a-z]+) for (?:each|every) ([a-z]+)\\b', q):
        for 名, 物 in re.findall('(?m)^名 (\\S+) = ([a-z ]+?) ;', 表):
            if 幹(物) == 幹(m[3].lower()) and re.search(f'(?m)^t0 量\\([^,\\n]+, {re.escape(名)}, {m[1]}\\)', 表):
                return f"「{m[0]}」的 {m[1]} 是 {m[2]} 的，表記成 {m[3]}（原答 {r.get('答')}）"
    return ''

def 放進自己的當成沒了(q, 問, 表, r) -> str:
    m = re.search('(?i)\\bputs? (?:\\d+ [a-z]+ |them |all of them |it )?(?:in|into|inside) (?:his|her|the|their) ([a-z]+)\\b', q)
    if m and re.search(f'(?i)\\b(?:has|have|had) [^.]*\\bin (?:his|her|the|their) {m[1]}\\b', q[:m.start()]) and re.search('(?m)^名 (\\S+) = put_', 表) and re.search('(?m)^名 \\S+ = left_', 表):
        return f"「{m[0]}」還是自己的，表卻扣掉（原答 {r.get('答')}）"
    return ''

def 問的地方沒說過(q, 問, 表, r) -> str:
    import 基本
    import 螺旋語 as 語
    from 大類小類 import _是一種
    if r.get('放在別處') or re.search('\\(源 [^\\n]*·(?:存|提|搬|用戶頭) ', str(r.get('表') or '')):
        return ''
    問的 = 基本.讀(問)
    if re.search('\\d', 問) or any((d['角色'] == '剩' for d in 語.取欄(問的, '角'))):
        return ''
    詞, 角, 類 = ({d['號']: d for d in 語.取欄(問的, '詞')}, 語.取欄(問的, '角'), {d['號']: d['類'] for d in 語.取欄(問的, '類')})
    誰 = lambda 動, 色: [d['誰'] for d in 角 if d['號'] == 動 and d['角色'] == 色]
    人 = {d['號'] for d in 語.取欄(問的, '代') if '人' in d['線索']} | {k for k, d in 詞.items() if d['型別'] == '人'}
    問幾個 = {d['跟'] for d in 語.取欄(問的, '數') if d['值'] == 'x'}
    for 動 in (k for k, v in 類.items() if v == '有'):
        裡 = [d['誰'] for d in 角 if d['號'] == 動 and d['角色'] == '處' and (d['依據'] in ('in', 'on', 'inside', 'under'))]
        for 處 in (詞[x] for x in 裡 if x in 詞 and 詞[x]['型別'] not in ('時間', '人')):
            if not 問幾個 & {*誰(動, '受')} or not 人 & {*誰(動, '主')}:
                continue
            說過, 裡面有, 手上有 = (False, False, False)
            for s in 題文正規.切句(q)[:-1]:
                行 = 基本.讀(s)
                號們 = {d['號'] for d in 語.取欄(行, '詞') if d['原形'] == 處['原形'] or _是一種(d['原形'], 處['原形']) or _是一種(處['原形'], d['原形'])}
                說過 = 說過 or bool(號們)
                裡面有 = 裡面有 or (bool(號們) and (not any((d['類'] == '放' for d in 語.取欄(行, '類')))))
                手上有 = 手上有 or (not 號們 and any((d['類'] == '有' for d in 語.取欄(行, '類'))))
            if not 裡面有 and (手上有 or not 說過):
                return f"問的是 {處['原字']} 那裡有幾個，{('只說放進去，答的不是那裡的' if 說過 else '前面沒說過那裡')}（原答 {r.get('答')}）"
    return ''

def 小孩也是人(q, 問, 表, r) -> str:
    if not re.search('(?i)^how many people\\b.*\\b(?:in total|in all|altogether|total)\\b', 問) or re.search('(?i)\\b(?:of (?:them|whom|the people)|who are|including)\\b', q):
        return ''
    m = re.search('(?m)^問 ([^.\\s@]+)\\.([^.\\s@]+)', 表)
    if not m or re.search('(?m)^t\\d+ (?:加總|移轉|移動)\\(', 表):
        return ''
    from 常識 import 集合
    for 物, 字 in re.findall('(?m)^名 (\\S+) = ([a-z]+) ;', 表):
        if 物 != m[2] and re.search(f'(?m)^t0 量\\([^,\\n]+, {re.escape(物)}, \\S+\\)', 表) and (集合.屬於(字, 'person', 用候選=False).get('值') == 1):
            return f"{字} 也是人，沒有加進去（原答 {r.get('答')}）：{問[:80]}"
    for 物, 字 in re.findall('(?m)^名 (\\S+) = ([a-z]+)_person ;', 表):
        if 物 != m[1] and re.search(f'(?m)^t0 量\\({re.escape(物)}, ', 表) and (集合.屬於(字, 'person', 用候選=False).get('值') == 1):
            return f"{字} 也是人，沒有加進去（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 零下讀成零上(q, 問, 表, r) -> str:
    for n in re.findall('(?<![\\w$).,-])(?<!\\d )-(\\d+(?:\\.\\d+)?) [a-z]+\\b', q):
        if -F(n) not in (值 := _表上的數(表)):
            if F(n) not in 值 and re.search('(?m)^t\\d+ ', 表) and re.search(f'-{re.escape(n)} (?:degrees?)\\b', q):
                continue
            return f"「-{n}」讀成 {n}（原答 {r.get('答')}）"
    return ''

def 回家那段沒走(q, 問, 表, r) -> str:
    去 = re.search('(?i)\\b(\\d+(?:\\.\\d+)?) [a-z]+ from (?:his|her|the|their) ([a-z]+) to \\w+', q)
    if not 去 or not re.search(f'(?i)\\b(?:comes?|came|goes|went|gets?|got|walks?|walked|returns?|returned|drives?|drove) (?:back )?(?:to )?(?:his|her|the|their )?\\s*(?:{去[2]}|home)\\b', q[去.end():]):
        return ''
    for 全 in re.findall('(?i)(\\d+(?:\\.\\d+)?) [a-z]+ (?:in total|in all|altogether)\\b', q[去.end():]):
        if F(str(r.get('答'))) == F(全) - F(去[1]) and re.search('(?i)\\b(?:distance|how far|how many)\\b', 問):
            return f"去 {去[1]} 又回到 {去[2]}，回來那段沒算（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 共同的沒扣(q, 問, 表, r) -> str:
    m = re.search('(?i)\\b(?:they|both|[A-Z][a-z]+ and [A-Z][a-z]+) (?:share|have) (\\d+) (?:of the same |mutual |common )?([a-z]+)(?: in common)?\\.', q)
    if not m or not re.search('(?i)\\bshare\\b|\\bcommon\\b|\\bsame\\b|\\bmutual\\b', m[0]) or (not re.search('(?i)\\b(?:total|combined|altogether|in all|different)\\b', 問)):
        return ''
    if len(set(re.findall('\\d+', q))) > 2:
        return f"共同的 {m[1]} 個 {m[2]} 沒有扣掉一次（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 其他人卻加進來(q, 問, 表, r) -> str:
    if re.search('(?i)\\bthe (?:others|other [a-z]+s|rest)\\b', 問) and (not re.search('(?i)\\b(?:total|altogether|in all|combined|and)\\b', 問)) and (m := re.search("(?i)\\b([A-Z][a-z]+)'s (?:team|family|class|group|club|crew)\\b", q)) and re.search(f'(?m)^t\\d+ 加總\\([^\\n]*處1\\.|^t\\d+ 加總\\([^\\n]*人集合A\\.', 表) and re.search(f'\\b{m[1]} [a-z]+ \\d', q) and (not re.search(f'\\b(?:the others|the rest) [a-z]+ \\d', q)):
        return f"問其他人，卻把 {m[1]} 自己也加進去（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 關掉的沒扣(q, 問, 表, r) -> str:
    m = re.search('(?i)\\b(?:the (?:final|last|top|first|bottom|ground|second|third)|one(?: of the)?) ([a-z]+) (?:is|are|was|were) (?:off-limits|off limits|closed|shut|unavailable|out of order|blocked)\\b', q)
    if not m or not re.search('(?i)\\b(?:could|can|available|open|usable|be used)\\b', 問):
        return ''
    from 每句出事實 import _幹 as 幹
    for 數, 物 in re.findall('\\b(\\d+) ([a-z]+)\\b', q[:m.start()]):
        if 幹(物) == 幹(m[1].lower()) and F(str(r.get('答'))) % int(數) == 0 and re.search(f'(?i)\\b(?:each|every|per) {幹(物)}', q):
            return f"「{m[0]}」沒有扣掉，還是用 {數} {物} 算（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 問差多少只答一邊(q, 問, 表, r) -> str:
    m = re.search('(?i)\\bhow many (?:more|fewer) (?!.*\\bthan\\b)[a-z ]+? (?:is|are|does|do|did) ', 問)
    if not m or re.search('(?i)\\b(?:need|still|must|to|left|if)\\b', 問):
        return ''
    from 概念 import 兩邊各問
    if len(兩邊各問.兩個誰(q)) != 2:
        return ''
    import 指揮
    一邊 = 指揮.走舊路(re.sub('(?i)\\b(how many) (?:more|fewer) (?=[^?]*\\?$)', '\\1 ', q))
    if 一邊.get('判') == '答' and str(一邊['答']) == str(r.get('答')) and (not re.search('(?i)\\b(?:0|zero|no|none)\\b', q)):
        return f"問的是多幾個，答的是一邊自己有幾個，另一邊沒算（原答 {r.get('答')}）：{問[:80]}"
    return ''

def _弄壞(字: str) -> bool:
    wn, 原 = (詞形._wn(), 詞形.動詞原形(字.strip('.,')))
    return bool(wn and 原) and any((h.name() in ('break.v.02', 'break.v.05', 'destroy.v.01') for x in wn.synsets(原, 'v')[:2] for p in x.hypernym_paths() for h in p))

def 沒懂的那句動到所問(題, r) -> dict:
    表, 問 = (str(r.get('表') or ''), 題文正規.切句(題)[-1])
    if (漏 := _拿走整堆沒算到(題, 問, r)):
        return 擋下.擋(r, f"【規則守門】這句拿走了問的那種東西，幾個沒說，答案沒算進去（原答 {r['答']}）：{漏[-80:]}", 來源='交卷前·沒懂的那句動到所問')
    句 = re.search('沒讀懂[^：]*：\\s*(?:an?|one|another)\\s+(.+)', str((r.get('新路') or {}).get('因') or ''), re.I)
    物 = re.search('(?i)\\bhow many ([a-z]+)', 問)
    if r.get('判') != '答' or not 句 or (not 物) or _事件行(表) or re.search('(?i)\\b(?:at first|originally|to begin with|to start with|in the beginning|initially)\\b', 問):
        return r
    import 每句出事實
    頭 = 句[1].lower().split()[:5]
    if re.fullmatch('\\d+(?:/\\d+)?', str(r['答'])) and F(str(r['答'])) in _表上的數(表) and any((詞形.同幹(物[1].lower(), w.strip('.,')) for w in 頭)) and (not re.search('(?i)\\btomorrow\\b|\\bnext \\w+', 句[1])) and ('失' in 每句出事實._不及物向(句[1]) or any(map(_弄壞, 頭))):
        return 擋下.擋(r, f"【規則守門】沒讀懂的那句講的是其中一個{物[1]}，答的還是原來的數（原答 {r['答']}）：{句[0][-80:]}", 來源='交卷前·沒懂的那句動到所問')
    return r

def _拿走整堆沒算到(題, 問, r) -> str:
    if r.get('判') == '答' and (走光 := 全部的說法.走光的句(題, 問)):
        import 指揮
        少 = 指揮.走舊路(題.replace(走光, '', 1).replace('  ', ' '))
        if 少.get('判') == '答' and str(少['答']) == str(r['答']):
            return 走光
    因 = str((r.get('新路') or {}).get('因') or '')
    m = re.search('沒讀懂.*?：\\s*([A-Z][^：]*[.!])$', 因)
    if r.get('判') != '答' or not m or m[1] not in 題 or re.search('(?i)\\bdid\\b|\\b(?:at first|originally|to begin with|to start with|in the beginning|initially|before)\\b', 問):
        return ''
    from 概念 import 行成事實
    物 = 行成事實.拿走前面那些(m[1])
    if not 物 or not any((詞形.同幹(w.lower(), x) for x in 物 for w in re.findall('[A-Za-z]+', 問))):
        return ''
    import 指揮
    少 = 指揮.走舊路(題.replace(m[1], '', 1).replace('  ', ' '))
    return m[1] if 少.get('判') == '答' and str(少['答']) == str(r['答']) else ''

def 問一共卻只算一邊(q, 問, 表, r) -> str:
    if not re.search('(?i)\\bare there (?:now )?(?:in total|altogether|in all|total)(?: now)?\\s*\\?\\s*$', 問):
        return ''
    y = re.search('(?m)^問 ([^.\\s@]+)\\.([^.\\s@]+)', 表)
    if y and (m := re.search(f'(?m)^t\\d+ (?:移轉|移動)\\((?:{re.escape(y[1])} -> (?!外)[^,]+|(?!外)\\S+ -> {re.escape(y[1])}), {re.escape(y[2])}, ', 表)):
        return f"問一共有幾個，東西換手的兩邊只算了一邊（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 裝的不一樣多卻照舊乘(q, 問, 表, r) -> str:
    句們 = 題文正規.切句(q.strip())[:-1]
    for i, 句 in enumerate(句們):
        m = re.search('(?i)\\b(?:different|unknown|varying) (?:numbers?|amounts?|quantit(?:y|ies)) of ([a-z]+)|\\bnot (?:all )?(?:have|hold|contain|has) the same (?:number|amount) of ([a-z]+)', 句)
        if not m or re.search('(?m)^量 k\\d+ = \\?', 表):
            continue
        根 = re.sub('(?:ies|es|s)$', '', (m[1] or m[2]).lower())
        下 = 句們[i + 1] if i + 1 < len(句們) else ''
        說了 = _句數(句[m.end():]) or (re.search('(?i)\\b(?:first|second|one of|the other|these|those|they|each)\\b', 下) and _句數(下))
        if not 說了 and re.search(f'(?i)\\bhow many (?:[a-z]+ ){{0,2}}{re.escape(根)}', 問):
            return f"{m[0]}，幾個沒說（原答 {r.get('答')}）：{句[:70]}"
    return ''

def 分給幾個人卻沒分(q, 問, 表, r) -> str:
    句們 = 題文正規.切句(q.strip())
    名 = '[A-Z][a-z]+'
    列 = f'({名}(?:, {名})*,? and {名})'
    for i, 句 in enumerate(句們[:-1]):
        甲 = re.match(f'{列} (?:divide|split|share)d? (\\d+) [a-z ]+? (?:equally|evenly)\\b', 句)
        乙 = re.match(f'({名}) (?:divide|split|share|give)s? (them|\\d+) ?[a-z ]*? ?(?:equally|evenly) (?:between|among|to) {列}\\b', 句)
        if not 甲 and (not 乙):
            continue
        收 = re.findall(名, (甲 or 乙)[1 if 甲 else 3])
        收 = [x for x in 收 if x != 'And']
        問人 = [x for x in re.findall(名, 問) if x != 'How']
        全 = [int(甲[2])] if 甲 else [int(乙[2])] if 乙[2].isdigit() else [int(x) for x in re.findall('\\b\\d+\\b', ' '.join(句們[:i]))]
        分的人剩 = 乙 and 乙[2] == 'them' and (len(問人) == 1) and (問人[0] not in 收)
        if len(問人) != 1 or not (問人[0] in 收 or 分的人剩):
            continue
        有 = _表上的數(表) - {F(x) for x in re.findall('\\b\\d+\\b', q)}
        if 全 and (not any((F(n, len(收)) in 有 for n in 全))) and (str(r.get('答') or '').split()[:1] not in (['0'], *([str(F(n, len(收)))] for n in 全))):
            return f"{'、'.join(收)} 平分，一份多少沒算到（原答 {r.get('答')}）：{句[:70]}"
    return ''

def 說的是原本那幾個(q, 問, 表, r) -> str:
    份 = f'(?:half|{數詞.串({**數詞.冠, **數詞.一到(9)})}[- ]{數詞.串(_分)}s?|\\d+/\\d+|\\d+(?:\\.\\d+)?(?:%| percent))'
    句們 = 題文正規.切句(q.strip())
    for i, 句 in enumerate(句們):
        for m in re.finditer(f'(?i)\\b{份} of (?:the|his|her|their|those) (?:original |initial |first )?(\\d+) ([a-z]+)', 句):
            有 = [j for j, 前 in enumerate(句們[:i]) if re.search(f'\\b{m[1]}\\b', 前)]
            if 有 and i - 有[-1] > 1:
                return f"說的是原本的 {m[1]} {m[2]}，不是那時候剩下的（原答 {r.get('答')}）：{句[:70]}"
    return ''

def 每段時間卻只算一次(q, 問, 表, r) -> str:
    from 讀者寫行 import 字表
    時 = '(days?|weeks?|months?|years?|hours?|minutes?|mornings?|evenings?|afternoons?|nights?)'
    if re.search('(?i)\\b(?:per|each|every|more|fewer|less|than)\\b', 問):
        return ''
    答 = str(r.get('答') or '').split()[:1]
    for 句 in 題文正規.切句(q.strip())[:-1]:
        m = re.search(f'(?i)\\b(\\d+(?:\\.\\d+)?) ([a-z]+)\\b[^,;]*? (?:every|each|per|a|an) {時}(?: for (\\d+) {時})?\\b', 句)
        if not m or not re.search(f'(?i)\\bhow (?:many|much)\\b.*\\b{re.escape(m[2])}\\b', 問):
            continue
        if m[4] and int(m[4]) > 1 and (答 == [m[1]]):
            return f"每 {m[3]} {m[1]}，做了 {m[4]} {m[5]} 沒算到（原答 {r.get('答')}）：{句[:70]}"
        久 = re.search(f'(?i)\\b(?:in|for) (\\d+) {時}', 問)
        幾, 單 = (m[4], m[5]) if m[4] else (久[1], 久[2]) if 久 else ('', '')
        if 單[:4].lower() in ('hour', 'minu') and m[3][:4].lower() not in ('hour', 'minu') and (not re.search(f"(?i)\\b(?:{'|'.join(字表()['整天不停的東西'])})s?\\b", 句)) and (答 == [str(F(m[1]) * int(幾) / (24 if 單[:4].lower() == 'hour' else 1440))]):
            return f"每 {m[3]} {m[1]}，只做 {幾} {單}，不到一天做多少沒說（原答 {r.get('答')}）：{句[:70]}"
    return ''

def 只有那種才有卻算全部(q, 問, 表, r) -> str:
    句們 = 題文正規.切句(q.strip())
    for i, 句 in enumerate(句們[:-1]):
        m = re.match('(?i)each ([a-z]+) ([a-z]+) (?:has|holds|contains) (\\d+)\\b', 句)
        if not m or m[1].lower() not in _那種的字():
            continue
        別句 = ' '.join(句們[:i] + 句們[i + 1:-1])
        根 = re.escape(re.sub('(?:es|s)$', '', m[2]))
        全 = [int(x) for x in re.findall(f'(?i)\\b(\\d+) {根}(?:es|s)?\\b', 別句)]
        那種 = [int(x) for x in re.findall(f'(?i)\\b(\\d+) {m[1]} {根}', 別句) + re.findall(f'(?i)\\b(\\d+)(?: {根}(?:es|s)?| of (?:them|the {根}(?:es|s)?))? (?:is|are|were|was) {m[1]}\\b', 別句)]
        答 = re.match('\\d+', str(r.get('答') or ''))
        if 全 and 答 and (那種 or not re.search(f'(?i)\\b{m[1]}\\b', 別句)) and (int(答[0]) in {n * int(m[3]) for n in (*全, sum(全))} | {*那種}) and (int(答[0]) not in {n * int(m[3]) for n in 那種}):
            return f"只有 {m[1]} 的 {m[2]} 才有 {m[3]} 個，{('那種有 ' + str(那種[0]) + ' 個' if 那種 else '那種有幾個沒說')}（原答 {r.get('答')}）：{句[:70]}"
    return ''

def _那種的字() -> set:
    import 份與整體
    return {'full', 'empty', *份與整體._詞['互斥組']['色']}
檢查們 = (每段時間卻只算一次, 只有那種才有卻算全部, 說的是原本那幾個, 分給幾個人卻沒分, 裝的不一樣多卻照舊乘, 問的地方沒說過, 問一共卻只算一邊, 問他們卻只算一個, 原本答成後來的, 還沒到卻先算了, 換了類卻沒搬, 每一個都拿卻只拿一次, 一進一出卻加起來, 拿走一個卻沒扣, 拿走一份卻沒扣, 容器走了裡面沒動, 賣了幾盒裡面沒少, 每包幾個都沒用到, 比價錢方向反了, 兩批袋子乘了兩次, 代號丟了, 除了的沒扣, 又來一個沒加, 問一份卻答全部, 要買的沒說價錢, 每一個管錯了範圍, 問另一個卻答這一個, 兩家的人當成一個, 沒做卻當成做了, 問那幾個卻只算第一個, 每週都花卻只花一次, 兩段只加一段, 其他人卻加進來, 回家那段沒走, 共同的沒扣, 關掉的沒扣, 問差多少只答一邊, 問差多少卻答合計, 合計漏了一個, 兩人合起來當一人, 地方當成東西, 每本的錢只算一筆, 比例沒用到, 放進自己的當成沒了, 小孩也是人, 零下讀成零上, 每一份只加一次, 兩種每一份加成一種, 加幾成加到時數上, 每天一段當成整天, 再做一次沒算, 給了別人自己沒少, 剩的把拿走的加回來, 拿走幾成卻變多, 送到哪裡讀反了, 做完還要多久沒看全部, 平分卻沒有除, 比較詞當成東西, 問兩個人只算一個, 連做幾次只做一次, 問變了多少卻答變成多少, 分數的對象寫明了沒照用, 便宜的錢當成加收, 全程平均少一段, 收到讀成給出, 問剩下卻原封不動, 幾倍沒進表, 免費的沒扣, 每份加收只收一次, *寫明沒照算.檢查們, *問的跟算的.檢查們, *少算了一筆.檢查們)
真正的擋 = frozenset(('裝的不一樣多卻照舊乘', '問的地方沒說過', '要買的沒說價錢', '沒說多少的進出', '問的動作沒人做', '分不清是誰做的', '問的那種沒說幾個', '有一份多少沒說', '說了不平均卻平分', '只說了其中一個', '盒子裡的當成他的', '滿和空沒照說的算', '給的人沒提過', '沒提過的事以後', '姊妹的當成他的', '給的人本來有幾個沒說', '做過的當成手上有的', '別的盒子裝幾個沒說', '問的那幾個跟前面不一樣多', '本來有幾個沒說', '公升的蛋', '空的也算進去', '休息日沒扣', '上下移動沒算', '賺來的當成付出去', '問的跟算的不是同一個', '問的那段時間沒提過'))
新路還沒學會 = frozenset(('問一部分卻答整群', '整包沒換成個數', '散的以外還有整盒', '說的是原本那幾個', '每一份套到別種', '例外的套到每一個', '一個的一半當成全部的一半', '別的錢換成硬幣', '後來變的沒算進去'))
assert 真正的擋 | 新路還沒學會 <= {c.__name__ for c in 檢查們}, (真正的擋 | 新路還沒學會) - {c.__name__ for c in 檢查們}

def 哪種(名: str) -> str:
    return '真正的' if 名 in 真正的擋 else '臨時'

def 交卷前(題: str, r: dict, 新路=False) -> dict:
    if r.get('判') != '答' or not (表 := str(r.get('表') or '')):
        return r
    問 = 題文正規.切句(題)[-1]
    事 = re.search('(?m)^t\\d+ ', 表)
    if not 事:
        表 = '\n'.join((f'量 註{i} = {n}' for i, n in enumerate(re.findall('\\d+(?:/\\d+|\\.\\d+)?', 表))))
    記 = []
    for 檢查 in 檢查們 if 事 else (幾倍沒進表, 免費的沒扣, *寫明沒照算.檢查們, *問的跟算的.不看表的, *少算了一筆.不看表的):
        if (因 := 檢查(題, 問, 表, r)):
            種 = 哪種(檢查.__name__)
            if 新路 and 種 == '臨時' and (檢查.__name__ not in 新路還沒學會):
                記.append(f'{檢查.__name__}：{因}')
                continue
            return 擋下.擋(r, f'【規則守門】{因}', 來源=f'交卷前·{檢查.__name__}', 種=種)
    return dict(r, 會擋=記) if 記 else r
