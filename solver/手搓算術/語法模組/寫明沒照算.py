# -*- coding: utf-8 -*-
from __future__ import annotations
import functools
import itertools
import json
import re
from fractions import Fraction as F
from pathlib import Path

@functools.lru_cache(None)
def _沒照算表():
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))['條']

def 代成數(表) -> str:
    for 名, 數 in re.findall('(?m)^量 (\\S+) = (\\d+(?:/\\d+)?)(?=\\s|$)', 表):
        表 = re.sub('(?m)^(t\\d+ .*)$', lambda m: re.sub(f'(?<![\\w.]){re.escape(名)}(?![\\w.])', 數, m[1]), 表)
    return 表

def _答數(r):
    答 = str(r.get('答'))
    return F(答) if re.fullmatch('-?\\d+(?:/[1-9]\\d*|\\.\\d+)?', 答) else None

def 寫明的話沒照算(q, 問, 表, r) -> str:
    身, 表, 答 = (q[:q.rfind(問)] if 問 in q else q, 代成數(表), str(r.get('答')))
    題數 = re.findall('\\d+', q)
    for 條 in _沒照算表():
        字 = {}

        def 對(鍵, 文):
            if 鍵 not in 條:
                return True
            if (m := re.search(re.sub('<<(\\w+)>>', lambda x: re.escape(字.get(x[1], '')), 條[鍵]), 文)):
                字.update(m.groupdict())
            return bool(m)
        if not (對('問', 問) and 對('題', 身.strip()) and 對('問二', 問) and 對('表', 表)) or any((k in 條 and 對(k, 文) for k, 文 in (('問無', 問), ('題無', 身), ('表無', 表)))) or ('一次' in 條 and 題數.count(字[條['一次']]) != 1) or ('答在題' in 條 and 答 not in 題數) or ('答不在題' in 條 and 答 in 題數):
            continue
        if '答' in 條 and (not any((答 == str(eval(式, {'__builtins__': {}}, {k: F(v) for k, v in 字.items() if v and v.isdigit()})) for 式 in 條['答']))):
            continue
        return f"{條['定律']}（{條['名']}，原答 {答}）：{問[:80]}"
    return ''

def 人多卻更久(q, 問, 表, r) -> str:
    m = re.search('(?i)\\b(\\d+) (\\w+)\\b[^.?]*?\\b(?:for|in|takes?) (\\d+) (hours?|days?|minutes?|weeks?)\\b', q)
    後 = m and re.search(f'(?i)\\bhow (?:many {re.escape(m[4])}|long)\\b.*\\b(\\d+) (?:\\w+ )?{re.escape(m[2])}\\b', 問)
    if not 後 or len(re.findall('\\d+', q)) != 3 or (not re.search('(?i)\\b(?:same|enough)\\b', q)) or ((答 := _答數(r)) is None):
        return ''
    import 換成問的單位
    if 換成問的單位._單位(m[2]) or (re.search('(?i)\\bsame (?:speed|rate|pace)\\b', q) and (not re.search('(?i)\\bwork(?:ing|s)? at the same\\b', q))) or re.search(f'(?i)\\bto [a-z]+ (?:the |another )?{後[1]}\\b', 問):
        return ''
    人, 時, 改 = (int(m[1]), int(m[3]), int(後[1]))
    if (改 - 人) * (答 - 時) > 0:
        return f'{人} {m[2]} 要 {時}，{改} 個卻答 {答}：人多不會更久、人少不會更快'
    return ''

def 單位對不上(q, 問, 表, r) -> str:
    import 換成問的單位
    問的 = re.search('(?i)\\bhow many ([a-z]+)\\b', 問)
    要 = 問的 and 換成問的單位._單位(問的[1])
    答 = _答數(r)
    數們 = {F(x) for x in re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?', q)}
    if not 要 or 答 not in 數們 or len(數們) != 2:
        return ''
    for x, 字 in re.findall('(?<![\\w.])(\\d+(?:\\.\\d+)?)[ -]?([A-Za-z]*)', q):
        if F(x) == 答 and (not (有 := (字 and 換成問的單位._單位(字))) or 有.dim == 要.dim):
            return ''
    算 = {v for a, b in itertools.permutations(數們, 2) for v in (a + b, a - b, a * b, a / b if b else a)}
    if not any((答 in (v, v * 60, v / 60) for v in 算)):
        return f'問幾 {問的[1]}，{答} 在題裡是別種單位的數（原答 {答}）：{問[:80]}'
    return ''

def 幾分之一當成一個(q, 問, 表, r) -> str:
    import 數
    import 數詞
    from 讀者寫行 import 幾枚
    字, 硬幣 = (數詞.整數詞(百=False, 打=False), {n.起 for n in 數.吃數(q) if 幾枚(q, n)})
    for m in re.finditer('(?i)\\b([a-z]+|\\d+)[ -](?:half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)\\b', q):
        n = m[1].lower()
        n = n if n.isdigit() else str(字.get(n, ''))
        if n and m.start() not in 硬幣 and (not re.search(f'\\b{n}\\b', q[:m.start()] + q[m.end():])) and re.search(f'移轉\\([^)]*, {n}\\)', 代成數(表)):
            return f"「{m[0]}」是分數，表卻當成 {n} 個（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 翻倍沒進表(q, 問, 表, r) -> str:
    import 自己翻倍
    漏 = 自己翻倍.沒進表(q, 表)
    return f"「{漏}」沒算進去（原答 {r.get('答')}）" if 漏 else ''

def 休息日沒扣(q, 問, 表, r) -> str:
    import 休息日
    if f"補好｜求日量｜{r.get('答')}｜" in str(r.get('表')):
        return ''
    因 = 休息日.沒算到(q, 表)
    return f"題目說有幾天不做，{因}（原答 {r.get('答')}）" if 因 else ''

def 上下移動沒算(q, 問, 表, r) -> str:
    import 高低位置
    return 高低位置.沒動到(q, r.get('答'))

def _量們(表):
    return [(int(t), 誰, 物, F(n)) for t, 誰, 物, n in re.findall('(?m)^t(\\d+) 量\\(([^,\\s]+), ([^,\\s]+), (\\d+(?:/\\d+)?)\\)', 表)]

def 現在剩的掛錯人(q, 問, 表, r) -> str:
    表, 答 = (代成數(表), _答數(r))
    名 = {k: v.strip() for k, v in re.findall('(?m)^名 (\\S+) = ([^;\\n]+)', 表)}
    量們 = _量們(表)
    問格 = re.search('(?m)^問 (\\S+?)(?:\\.(\\S+?))?(?:\\s*@.*)?\\s*$', 表)
    if 答 is None or not 問格 or (not re.search('\\b(?:some|several|a few|\\d+) (?:\\w+ )?(?:of|from) (?:her|his|their|its|him|them)\\b', q)):
        return ''
    for _, 乙, 物, 數 in 量們:
        if not (句 := re.search(f'(?i)(?:\\bnow,? (?:he|she|they|it) (?:only )?(?:has|have|had)|\\b(?:he|she|they|it) (?:now|only) (?:has|have|had)) (?:only )?{數}\\b(?! more| fewer| less)', q)):
            continue
        for t0, 甲, 物二, 起 in 量們:
            if t0 or 甲 == 乙 or 物二 != 物 or (not 起):
                continue
            未知 = re.search(f'(?m)^t\\d+ 移轉\\({re.escape(甲)} -> {re.escape(乙)}, {re.escape(物)}, {re.escape(問格[1])}\\)', 表)
            if 未知 and 答 == 數 != 起 - 數 or (問格[1] == 甲 and 答 == 起 != 數 and re.search('(?i)\\bnow\\b', 問)):
                return f"「{句[0]}」說的可能是 {名.get(甲, 甲)}，表卻記在 {名.get(乙, 乙)} 名下（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 被拿走卻沒少(q, 問, 表, r) -> str:
    表, 答 = (代成數(表), _答數(r))
    if 答 is None or not (問格 := re.search('(?m)^問 ([^.\\s]+)\\.([^\\s@]+)', 表)):
        return ''
    甲, 物 = (問格[1], 問格[2])
    for 乙, n in re.findall(f'(?m)^t\\d+ 移轉\\(外 -> ([^,\\s]+), {re.escape(物)}, (\\d+)\\)', 表):
        if 乙 != 甲 and (句 := re.search(f"\\b{n} of (?:her|his|their|its|[A-Z][a-z]+'s?)\\b", q)) and ((0, 甲, 物, 答) in _量們(表)):
            return f"「{句[0]}」是從她那裡拿的，表卻寫成從外面來、她沒少（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 來回只算一趟(q, 問, 表, r) -> str:
    身 = q[:q.rfind(問)] if 問 in q else q
    if not re.search('(?i)\\bto\\b[^?]*\\band (?:then )?(?:back|returns?|home again)\\b|\\bround[- ]trips?\\b|\\bthere and back\\b', 問) or re.search('(?i)\\bback\\b|\\bround[- ]trips?\\b|\\breturn|\\bboth ways\\b', 身) or (答 := _答數(r)) is None:
        return ''
    import 換成問的單位
    表 = 代成數(表)
    問的 = re.search('(?i)\\bhow (?:many|much) ([a-z]+)\\b', 問)
    單 = 問的 and 換成問的單位._單位(問的[1])
    帳 = re.search('(?m)^問 [^.\\s]+\\.([^\\s@]+)', 表)
    路 = re.search('(?i)\\bhow (?:far|long)\\b', 問) or (單 and re.match('長度|時間', 單.dim)) or (帳 and re.search(f'(?m)^名 {re.escape(帳[1])} = [a-z]+ [a-z]+ ;', 表))
    數們 = {F(x) for x in re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?', 身)}
    if 路 and 答 / 2 not in 數們 and (答 in 數們 or not re.search('倍|重複|乘方|率\\(|比較\\(|加總\\(', 表)):
        return f"問的是去加回來，表只有去的那趟（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 問一類卻只算一種(q, 問, 表, r) -> str:
    from 每句出事實 import _幹 as 幹
    名 = {k: v.split() for k, v in re.findall('(?m)^名 (\\S+) = ([^;\\n]+?) ;', 表)}
    帳 = re.search('(?m)^問 ([^.\\s]+)\\.([^\\s@]+)', 表)
    問的 = re.search('(?i)\\bhow many ((?:[a-z]+ )?[a-z]+)\\b', 問)
    if not 帳 or not 問的 or len((種 := 名.get(帳[2], []))) < 2:
        return ''
    頭, 問字 = (幹(種[-1]), {幹(w) for w in re.findall('[a-z]+', 問[問的.start():].lower())})
    if 頭 not in {幹(w) for w in 問的[1].lower().split()} or 幹(種[0]) in 問字 or (not re.search(f'(?i)\\b\\d+ {re.escape(種[0])} [a-z]+', q)):
        return ''
    from 常識 import 集合
    不算 = 集合.問的是哪些(頭, [' '.join(v) for v in 名.values() if len(v) > 1 and 幹(v[-1]) == 頭])[1]
    for _, 誰, 物, _ in _量們(表):
        if 誰 == 帳[1] and 物 != 帳[2] and (' '.join(名.get(物, [])) not in 不算) and (len((別 := 名.get(物, []))) >= 2) and (頭 in map(幹, 別[1:])) and (幹(別[0]) not in 問字):
            return f"問的是 {種[-1]}，表只問了 {' '.join(種)}，漏了 {' '.join(別)}（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 換掉的也加了(q, 問, 表, r) -> str:
    from 常識 import 集合
    from 每句出事實 import _幹 as 幹
    問的 = re.search('(?i)\\bhow many ((?:[a-z]+ )?[a-z]+)\\b', 問)
    if not 問的:
        return ''
    名 = {k: v.strip() for k, v in re.findall('(?m)^名 (\\S+) = ([^;\\n]+?) ;', 表)}
    式 = ' '.join(re.findall('(?m)^問 (.+)$', 表))
    式 += ' '.join((句 for 個, 句 in re.findall('(?m)^t\\S+ 加總\\((\\w+), ([^)]*)\\)', 表) if 個 in 式))
    頭 = {幹(w) for w in 問的[1].lower().split()}
    加 = [名[k] for k in dict.fromkeys(re.findall('\\.([^\\s@,)]+)', 式)) if k in 名 and ' ' in 名[k] and (幹(名[k].split()[-1]) in 頭)]
    if len(加) < 2:
        return ''
    字 = 問的[1].lower().split()
    問名 = ' '.join([*字[:-1], 加[0].split()[-1]] if 幹(字[-1]) == 幹(加[0].split()[-1]) else [加[0].split()[-1]])
    _, 不算, 難說 = 集合.問的是哪些(問名, 加)
    return f"{'、'.join(不算 + 難說)} {('不是' if 不算 else '算不算')} {問名}，表把它也加了（原答 {r.get('答')}）" if 不算 or 難說 else ''

def 指定一個卻全加(q, 問, 表, r) -> str:
    import 字義
    from 每句出事實 import _幹 as 幹
    序 = '|'.join(字義._序裝['序'])
    帳 = re.search('(?m)^問 ([^.\\s]+)\\.', 表)
    主 = 帳 and re.search(f'(?m)^名 {re.escape(帳[1])} = ([^;\\n]+?) ;', 表)
    問的 = 主 and next((m for m in re.finditer(f'(?i)\\bthe ({序}) ([a-z]+)\\b', 問) if 幹(m[2]) == 幹(主[1].split()[-1]) and m[1].lower() not in 主[1].lower()), None)
    if not 問的:
        return ''
    import 題文正規
    進帳 = {n for 行 in 代成數(表).splitlines() if re.match(f't[1-9]\\d* 移[轉動]\\(.*\\b{re.escape(帳[1])}\\b', 行) for n in re.findall(', (\\d+(?:/\\d+)?)\\)', 行)}
    哪個 = {m[1].lower() for 句 in 題文正規.切句(q)[:-1] if 進帳 & set(re.findall('\\d+', 句)) for m in re.finditer(f'(?i)\\b(?:(?:an?|the) )?({序}|another|one|1|an?) ([a-z]+)\\b', 句) if 幹(m[2]) == 幹(問的[2])}
    if len(哪個) >= 2:
        return f"問的是 {問的[0]}，表把每一個 {問的[2]} 都加在一起（原答 {r.get('答')}）：{問[:80]}"
    return ''

def _每份說的是哪種(q):
    from 每句出事實 import _幹 as 幹
    每們 = re.findall('(?i)\\b(?:each|every|per)\\b', q)
    m = re.search("\\b(?:[Ee]ach|[Ee]very|[Aa]ll)(?: one)?(?: of)? (?:the )?(?:(?P<誰>[A-Z][a-z]+)'s? )?(?:(?P<樣>[a-z]+) )??(?P<頭>[a-z]+)(?: of (?P<的>[a-z]+))? (?P<動>[a-z]+)(?: (?:about|exactly))? \\$?(?P<數>\\d+(?:\\.\\d+)?)\\b", q) or re.search('\\b(?P<數>\\d+(?:\\.\\d+)?) [a-z]+ (?:in |per |for )(?:each |every )?(?:(?P<樣>[a-z]+) )??(?P<頭>[a-z]+)(?: of (?P<的>[a-z]+))?[.,?]', q)
    if not m or len(每們) != 1 or re.search('(?i)\\b(?:same|also|too|as well|both)\\b', q):
        return None
    哪 = {k: m[k] for k in ('誰', '樣', '的') if k in m.re.groupindex and m[k]}
    return (幹(m['頭']), 哪, F(m['數'])) if 哪 else None

def 每一份套到別種(q, 問, 表, r) -> str:
    答 = _答數(r)
    if 答 is None or not (每 := _每份說的是哪種(q)):
        return ''
    import 題文正規
    from 每句出事實 import _幹 as 幹
    頭, 哪, 每數 = 每
    是, 別 = ([], [])
    for 句 in 題文正規.切句(q):
        for m in re.finditer('\\b(\\d+) ([a-z]+)(?= ?([a-z]*) ?([a-z]*))', 句):
            if 頭 not in (幹(m[2]), m[3] and 幹(m[3])):
                continue
            名們, 緊 = (re.findall('\\b([A-Z][a-z]+)\\b', 句[:m.start()]), 幹(m[2]) == 頭)
            有 = {'樣': None if 緊 else m[2], '的': m[4] if 緊 and m[3] == 'of' else None, '誰': 名們[-1] if 名們 else None}
            比 = [有[k] and 幹(有[k].lower()) == 幹(v.lower()) for k, v in 哪.items()]
            if all(比):
                是.append(F(m[1]))
            elif any((x is False for x in 比)):
                別.append((F(m[1]), ' '.join(filter(None, (m[0], m[3], m[4])))))
    if not 別 or ('樣' in 哪 and (not 是)):
        return ''
    對的 = {每數 * sum(c) for n in range(1, len(是) + 1) for c in itertools.combinations(是, n)}
    for n in range(1, len(別) + 1):
        for c in itertools.combinations(別, n):
            if 答 in {每數 * (sum((x for x, _ in c)) + 加) for 加 in (0, sum(是))} - 對的:
                return f"每一份 {每數} 說的是「{' '.join(哪.values())}」，{c[0][1]} 也跟著乘了（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 問兩樣只答一個(q, 問, 表, r) -> str:
    if len(re.findall('(?i)\\bhow (?:many|much)\\b', 問)) >= 2 and re.search('(?i)\\bhow (?:many|much)\\b.*(?:\\band|,) (?:then )?(?:\\w+ )?how (?:many|much)\\b', 問) and (_答數(r) is not None):
        return f"問了兩樣，只答一個數（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 問這種答那種(q, 問, 表, r) -> str:
    帳 = re.search('(?m)^問 ([^.\\s@]+)\\s*$', 表)
    格 = 帳 and re.search(f'(?m)^t\\d+ 移轉\\([^,]+, ([^,\\s]+), {re.escape(帳[1])}\\)', 表)
    名 = {k: v for k, v in re.findall('(?m)^名 (\\S+) = ([^;\\n]+?) ;', 表)}
    if not 格 or 格[1] not in 名:
        return ''
    from 每句出事實 import _幹 as 幹
    問字 = [幹(w) for w in re.findall('[a-z]+', 問.lower())]
    寫在 = lambda 物: (字 := [幹(w) for w in 名[物].lower().split()]) and any((問字[i:i + len(字)] == 字 for i in range(len(問字))))
    if not 寫在(格[1]) and (真 := next((x for x in 名 if x != 格[1] and len(名[x].split()) >= 2 and (名[x].split()[-1] == 名[格[1]].split()[-1]) and 寫在(x)), None)):
        return f"問的是 {名[真]}，表答的是 {名[格[1]]}（原答 {r.get('答')}）：{問[:80]}"
    return ''

@functools.lru_cache(4096)
def _動作們(句: str):
    import 基本
    import 螺旋語
    try:
        return tuple(((d['原字'], d['原形'], d['情形'], int(d['位'])) for d in 螺旋語.取欄(基本.讀(句), '動')))
    except Exception:
        return ()

def _沒做的(句: str):
    import 寫了沒讀進去
    if re.search("(?i)\\b(?:if|not|never|\\w+n't)\\b", 句):
        return []
    動們, 出 = (sorted(_動作們(句), key=lambda x: x[3]), [])
    for k, (字, 形, 況, 位) in enumerate(動們):
        前 = 動們[k - 1] if k else None
        緊 = not 前 or (前[1] != 'go' and re.search(f'\\b{re.escape(前[0])} to {re.escape(字)}\\b', 句))
        if 形 != 'be' and (況 in ('沒做', '打算') or (況 in ('還沒', '不知道') and 緊)) and (not any((f == 形 and c == '發生' for _, f, c, _ in 動們))):
            段 = 句[位 + len(字):動們[k + 1][3] if k + 1 < len(動們) else None]
            出 += [(字, 形, n) for n in 寫了沒讀進去._句數(段)]
    return 出

def 沒發生卻算了(q, 問, 表, r) -> str:
    if re.search('(?i)\\b(?:will|would|going to|need|needs|must|should|if|cost|costs|spend|pay|more|fewer|less)\\b', 問) or (答 := _答數(r)) is None:
        return ''
    import 寫了沒讀進去
    import 題文正規
    句們 = 題文正規.切句(q.strip())[:-1]
    事 = '\n'.join(re.findall('(?m)^t\\d+ .*', re.sub('#[^\\n]*', '', 代成數(表))))
    表數 = {F(x) for x in re.findall('(?<![\\w@.])\\d+(?:/[1-9]\\d*)?(?![\\w.])', 事)}
    表數 -= {F(x) for x in re.findall('(?m)^量 計\\d+ = (\\d+(?:/[1-9]\\d*)?)\\s*$', 表)}
    搬數 = {F(x) for x in re.findall('(?m)^t[1-9]\\d* 移[轉動]\\(.*, (\\d+(?:/[1-9]\\d*)?)\\)', 事)}
    問動 = None
    for i, 句 in enumerate(句們):
        if not 表數 & set(寫了沒讀進去._句數(句)) or not re.search('(?i)\\b(?:to|of|about|that|on|almost|nearly|might|may|\\w+ing)\\b', 句):
            continue
        別句 = [x for j, x in enumerate(句們) if j != i and 寫了沒讀進去._句數(x)]
        別數 = {n for x in 別句 for n in 寫了沒讀進去._句數(x)}
        for 字, 形, 數 in _沒做的(句):
            if 數 not in 表數 or 答 == 數 or (答 in 別數 and (數 in 別數 or (len(別句) == 1 and len(別數) == 1))):
                continue
            問動 = 問動 if 問動 is not None else _動作們(問)
            做過 = {f for _, f, 況, _ in 問動 if 況 == '發生'}
            只有這句 = all((re.search('(?i)\\b(?:each|every|per)\\b', x) for x in 別句))
            剩 = re.search('(?i)\\b(?:left|remain\\w*)\\b', 問) and (not 字.lower().endswith('ing'))
            if 形 in 做過 and 只有這句 or (做過 & {'have', 'be'} and 數 in 搬數 and (not 剩)):
                return f"「{字} {數}」沒有真的發生，表卻算進去了（原答 {r.get('答')}）：{句.strip()[:60]}"
    return ''

def 現在有幾個寫了(q, 問, 表, r) -> str:
    if (答 := _答數(r)) is None:
        return ''
    import 基本
    import 螺旋語 as 語
    import 題文正規
    from 基本.查 import 用處的字
    from 讀者寫行 import 字表
    if not {*re.findall('[a-z]+', q.lower())} & {*用處的字('現在')}:
        return ''
    句們 = 題文正規.切句(q.strip())[:-1]
    try:
        行們 = [基本.讀(s) for s in (*句們, 問)]
    except Exception:
        return ''

    def 有幾個(行):
        叫 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(行, 種)}
        字 = {d['號']: d['原字'].lower() for d in 語.取欄(行, '字')}
        角, 有 = (語.取欄(行, '角'), {d['號'] for d in 語.取欄(行, '類') if d['類'] == '有'})
        動 = [d for d in 語.取欄(行, '動') if d['號'] in 有 and d['時態'] == '現在' and (d['情形'] == '發生')]
        if len(動) != 1 or len(語.取欄(行, '動')) != 1:
            return None
        取 = lambda 色: [r['誰'] for r in 角 if r['號'] == 動[0]['號'] and r['角色'] == 色]
        數 = [d for d in 語.取欄(行, '數') if d['跟'] in 取('受') and d['怎麼跟'] == '幾個']
        if len(數) != 1 or len(取('主')) != 1 or 取('主')[0] not in 叫 or (數[0]['跟'] not in 叫) or any((x['號'] == 數[0]['跟'] and x['角色'] == '內' for x in 角)) or (語.取欄(行, '用處') and any((d['哪種'] in ('比多少', '又一份', '其餘') for d in 語.取欄(行, '用處')))):
            return None
        時 = {字.get(x, '') for x in 取('時')} | {m['修'].lower() for m in 語.取欄(行, '修') if m['號'] == 動[0]['號']}
        return (叫[取('主')[0]]['原字'], 叫[數[0]['跟']].get('原形'), 數[0]['值'], bool(時 & {*用處的字('現在')}))
    問的 = 有幾個(行們[-1])
    if not 問的 or 問的[2] != 'x':
        return ''
    for k, 行 in enumerate(行們[:-1]):
        說 = 有幾個(行)
        if not 說 or not 說[3] or 說[1] != 問的[1] or (說[0] != 問的[0] and 問的[0].lower() not in ('he', 'she', 'they', 'it')):
            continue
        後 = [d for x in 行們[k + 1:-1] for d in 語.取欄(x, '動')]
        又 = any((d['原字'].lower() in ('more', 'another') for x in 行們[k + 1:-1] for d in 語.取欄(x, '字'))) or any((m['修'].lower() in ('more', 'another') for x in 行們[k + 1:-1] for m in 語.取欄(x, '修')))
        接著 = {*用處的字('往後'), *字表()['接著做的字']}
        又 = 又 or any((r['角色'] == '時' and x字.get(r['誰']) in 接著 for x in 行們[k + 1:-1] for x字 in [{d['號']: d['原字'].lower() for d in 語.取欄(x, '字')}] for r in 語.取欄(x, '角')))
        if 後 and (not 又) and all((d['時態'] == '過去' and d['情形'] == '發生' for d in 後)) and str(說[2]).replace('/', '').isdigit() and (F(說[2]) != 答):
            return f"題目寫了現在有 {說[2]} 個，後面的事都是以前的，不能再加減一次（原答 {r.get('答')}）：{句們[k][:80]}"
    return ''

def 本來有的沒加(q, 問, 表, r) -> str:
    if (答 := _答數(r)) is None or 答.denominator != 1 or len((數們 := re.findall('\\d+', q))) != 2 or (str(答) != 數們[-1]):
        return ''
    import 事實_做量
    import 基本
    import 螺旋語 as 語
    import 題文正規
    try:
        行們 = [基本.讀(s) for s in (*題文正規.切句(q.strip())[:-1], 問)]
    except Exception:
        return ''
    有的, 得的 = ([], [])
    for k, 行 in enumerate(行們):
        叫 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(行, 種)}
        類 = {d['號']: d['類'] for d in 語.取欄(行, '類')}
        動, 角, 數 = (語.取欄(行, '動'), 語.取欄(行, '角'), [d for d in 語.取欄(行, '數') if d['怎麼跟'] == '幾個'])
        if len(動) != 1 or len(數) != 1 or 動[0]['情形'] != '發生' or (數[0]['跟'] not in 叫):
            if k == len(行們) - 1 or 語.取欄(行, '數'):
                return ''
            continue
        if any((x['號'] == 數[0]['跟'] and x['角色'] == '內' for x in 角)):
            return ''
        主 = [叫[x['誰']]['原字'].lower() for x in 角 if x['角色'] == '主' and x['號'] == 動[0]['號'] and (x['誰'] in 叫)]
        一筆 = (主[0] if len(主) == 1 else '', 叫[數[0]['跟']].get('原形'), 數[0]['值'])
        是得 = 類.get(動[0]['號']) == '拿到' or 事實_做量._是得到(動[0]['原形'])
        if 類.get(動[0]['號']) == '有':
            有的.append((k, *一筆))
        elif 是得:
            得的.append((k, *一筆))
        else:
            return ''
    末 = len(行們) - 1
    if len(有的) != 2 or len(得的) != 1 or 有的[1][0] != 末 or (有的[1][3] != 'x') or (not 有的[0][0] < 得的[0][0]) or (len({x[2] for x in 有的 + 得的}) != 1):
        return ''
    本, 得 = (有的[0], 得的[0])
    if len({w for w in (本[1], 得[1], 有的[1][1]) if w not in ('he', 'she', 'it', 'they')}) != 1 or not (本[3] + 得[3]).replace('/', '').isdigit():
        return ''
    if F(得[3]) == 答 != F(本[3]) and F(本[3]) > 0:
        return f"本來就有 {本[3]} 個，答案只算了後來的 {得[3]}（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 一個的一半當成全部的一半(q, 問, 表, r) -> str:
    import 數
    們, 答 = (數.吃數(q), _答數(r))
    if sum((n.值 < 1 and re.match('(?i) of (?:an?|one) [a-z]+\\b', q[n.迄:]) is not None for n in 們)) > 1:
        return ''
    for n in 們:
        m = re.match('(?i) of (?:an?|one) ([a-z]+)\\b', q[n.迄:]) if 答 is not None and n.值 < 1 else None
        if m and any((k.值 > 1 and re.match(f'(?i) (?:[a-z]+ )?{m[1]}e?s\\b', q[k.迄:]) and (答 in (k.值 * n.值, k.值 * (1 - n.值))) for k in 們)):
            return f"「{n.字}{m[0]}」說的是一個 {m[1]} 的 {n.值}，不是全部的（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 只說裝得下(q, 問, 表, r) -> str:
    if (答 := _答數(r)) is None or not re.search('\\bcan\\b', q) or re.search('(?i)\\b(?:full|filled|fills?|capacity|empty|\\d+%)\\b', q):
        return ''
    import 基本
    import 螺旋語 as 語
    import 題文正規
    try:
        *描, 問行 = [基本.讀(s) for s in (*題文正規.切句(q.strip())[:-1], 問)]
    except Exception:
        return ''
    能 = lambda 行: any((d['情形'] == '能' for d in 語.取欄(行, '動')))
    數們 = lambda 行: [d['值'] for d in 語.取欄(行, '數') if d['值'].isdigit() and d['原字'].lower() not in ('a', 'an')]
    裝得下, 其他 = ([v for 行 in 描 if 能(行) for v in 數們(行)], [v for 行 in 描 if not 能(行) for v in 數們(行)])
    if not {d['原形'] for d in 語.取欄(問行, '動')} <= {'be', 'have'} or 能(問行) or 語.取欄(問行, '比') or (len(裝得下) != 1) or (len(其他) > 1) or (not any((d['值'] == 'x' for d in 語.取欄(問行, '數')))):
        return ''
    物 = lambda 行: {d['原形'] for d in 語.取欄(行, '詞') if d['號'] in {n['跟'] for n in 語.取欄(行, '數') if n['值'] in ('x', 裝得下[0])}}
    if 答 == F(裝得下[0]) * F((其他 or ['1'])[0]) and 物(問行) & {w for 行 in 描 if 能(行) for w in 物(行)}:
        return f"只說裝得下 {裝得下[0]}，沒說現在有幾個（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 新版不會換說法(題: str, 看了哪一刻: bool=False, 看了哪幾天: bool=False) -> str:
    import 休息日
    import 問到哪一刻
    return '哪幾天做、問到哪一刻，描述入口還不會看' if not 看了哪幾天 and 休息日.照題(題)[0] != 題 or (not 看了哪一刻 and 問到哪一刻.照題(題) != 題) else ''
檢查們 = (寫明的話沒照算, 只說裝得下, 問一類卻只算一種, 換掉的也加了, 指定一個卻全加, 每一份套到別種, 問兩樣只答一個, 問這種答那種, 沒發生卻算了, 人多卻更久, 單位對不上, 幾分之一當成一個, 翻倍沒進表, 休息日沒扣, 上下移動沒算, 現在剩的掛錯人, 被拿走卻沒少, 來回只算一趟, 現在有幾個寫了, 本來有的沒加, 一個的一半當成全部的一半)
