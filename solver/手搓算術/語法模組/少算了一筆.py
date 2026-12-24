# -*- coding: utf-8 -*-
from __future__ import annotations
import functools
import itertools
import json
import re
from fractions import Fraction as F
from pathlib import Path
import 數詞
from 問的跟算的 import _全部數, _同種, _數們, _數樣, _根, _值, _身, 連到

@functools.lru_cache(None)
def _字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

@functools.lru_cache(None)
def _或(鍵: str) -> str:
    return '(?:' + '|'.join(sorted(_字()[鍵], key=len, reverse=True)) + ')'

def _有(鍵: str, 文: str) -> bool:
    return bool(re.search(f'(?i)\\b{_或(鍵)}\\b', 文))

def _答(r):
    a = str(r.get('答'))
    return F(a) if re.fullmatch('-?\\d+(?:/\\d+|\\.\\d+)?', a) else None

def _問頭(問: str) -> list:
    if re.search('(?i)\\bhow much (?:money|does|did|do|will|is|are|change)\\b', 問):
        return ['dollar']
    m = re.search('(?i)\\bhow (?:many|much) (?:(?:more|fewer|less|other|total) )?((?:[a-z-]+ ){0,4}?[a-z-]+?)(?= (?:are|is|was|were|do|does|did|has|have|had|will|would|can|could|should|in|on|at|after|before|remain|remained|left|get|got|stay|still)\\b|\\?)', 問)
    return [x.split()[-1].lower() for x in re.sub('(?i)^of (?:the |his |her |their )?', '', m[1]).split(' of ') if x.split()] if m else []

def _數列(s: str) -> list:
    出 = []
    for m in re.finditer(f'(\\$ ?)?({_數樣})((?:[ -][A-Za-z-]+){{0,3}})', s):
        出.append((_值(m[2]), (['dollar'] if m[1] else []) + [w.lower() for w in m[3].split()], m.start(2)))
    return 出

def _跟著(字: list, 物: str) -> bool:
    for w in 字:
        if _同種(w, 物):
            return True
        if w in ('a', 'an', 'and', 'the', 'of', 'in', 'on', 'at', 'to', 'from', 'for', 'with', 'per', 'each', 'every', 'is', 'are', 'was', 'were', 'than'):
            return False
    return False

@functools.lru_cache(4096)
def _動數(s: str) -> tuple:
    from 寫明沒照算 import _動作們
    動 = sorted(_動作們(s), key=lambda x: x[3])
    出 = []
    for n, 字, 位 in _數列(s):
        前 = [d for d in 動 if d[3] < 位]
        if 前:
            出.append((前[-1][1], 前[-1][0], n, tuple(字)))
    return tuple(出)

def _向(原形: str) -> str:
    from 每句出事實 import _方向
    return _方向().get(原形) or ''

def _湊(項們, 必=()) -> set:
    底 = sum(必, F(0))
    return {底 + sum((k * x for k, x in zip(號, 項們)), F(0)) for 號 in itertools.product((0, 1, -1), repeat=len(項們))}

def _問誰(問: str) -> str:
    m = re.search('\\b(?:does|do|did|has|have|had|will|can|is|was) ([A-Z][a-z]+)\\b', 問)
    return m[1] if m else ''

@functools.lru_cache(None)
def _給() -> str:
    import 詞形
    return '(?:' + '|'.join(sorted({x for w in _字()['給別人'] for x in 詞形.詞形們(w) | {w}}, key=len, reverse=True)) + ')'

def _問一種(問: str, 物: str, 身: list) -> bool:
    m = re.search(f'(?i)\\bhow (?:many|much) ((?:[a-z]+ )*?){re.escape(物)}\\b', 問)
    return bool(m and any((re.search(f'(?i)\\b{w}\\b', ' '.join(身)) for w in m[1].split() if w.lower() not in ('more', 'of', 'the', 'ml'))))

def _原(r) -> str:
    return f"（原答 {r.get('答')}）"

def _幾包幾個(身: list) -> list:
    出 = []
    for i, s in enumerate(身):
        for m in re.finditer(f"(?i)(?:({_數樣})|\\b{_或('沒說幾個')}) ([a-z]+) (?:of|with|containing|holding) ({_數樣}) ([a-z]+(?: [a-z]+)?)", s):
            if re.fullmatch('(?i)percent|per|cent|hal(?:f|ves)|(?:third|quarter|fourth|fifth|sixth|eighth|tenth)s?|out', m[2]):
                continue
            出.append((_值(m[1]) if m[1] else None, m[2].lower(), _值(m[3]), m[4].lower().split(), i))
        for m in re.finditer(f'(?i)({_數樣}) (pairs) of ([a-z]+)', s):
            出.append((_值(m[1]), 'pairs', F(2), [m[3].lower()], i))
    return 出

def 整包沒換成個數(q, 問, 表, r) -> str:
    身, 頭, 答 = (_身(q, 問), _問頭(問), _答(r))
    if not 頭 or 答 is None:
        return ''
    用, 漏 = 連到(表)
    全 = _全部數(表)
    for n, 包, k, 物, i in _幾包幾個(身):
        if k <= 1 or not any((_同種(w, 頭[-1]) for w in 物)) or _根(包) in {_根(h) for h in re.findall('[a-z]+', 問.lower())} or _有('只問一個', 問):
            continue
        if n is None:
            if k in 用 and (not re.search(f'(?i)\\b\\d+ {包}\\b', ' '.join(身))):
                return f'{包} 有幾個沒說，只算了 {k}{_原(r)}：{問[:80]}'
            continue
        if n > 1 and n not in 用 and (k in 用) and (n * k not in 全) and (n != k) and 答 % (n * k):
            return f'{n} {包} 每一份 {k} 個，只算了一份{_原(r)}：{問[:80]}'
        if n > 1 and n == k and 全 & {n} and (n * k not in 全) and re.search(f'(?m)^t0 量\\([^,]+, [^,]+, {n}\\)', 表) and (答 < n):
            return f'{n} {包} 每一份 {k} 個，只算了一份{_原(r)}：{問[:80]}'
        for s in 身[i + 1:]:
            for m in re.finditer(f'(?i)({_數樣}) (?:(?:full|whole|more|of the|of his|of her) )*([a-z]+)\\b', s):
                數 = _值(m[1])
                if _根(m[2].lower()) == _根(包) and 答 == n * k and re.search('(?i)\\b(?:left|remain|remains|remaining)\\b', 問) and any((d[2] == 數 and d[0] in _字()['弄光'] for d in _動數(s))):
                    return f'「{m[0]}」用掉了，沒有扣{_原(r)}：{問[:80]}'
                if _根(m[2].lower()) != _根(包) or (數 > 1 and 數 * k in 全) or (not ({'失', '得'} & {_向(d[0]) for d in _動數(s) if d[2] == 數} or re.search('(?i)\\b(?:gives?|gave) away\\b', s))):
                    continue
                包名 = {x for x, 字 in re.findall('(?m)^名 (\\S+) = ([^;\\n]+?) ;', 表) if _根(字.split()[-1].lower()) == _根(包)}
                接 = any((re.search(f'(?m)^t\\d+ (?:率|比較|加總)\\([^\\n]*{re.escape(x)}(?![\\w·])', 表) for x in 包名))
                移 = re.search(f'(?m)^t\\d+ 移[轉動]\\([^,]+, ([^,]+), {數}\\)', _代數(表))
                if 移 and (not 接):
                    return f'「{m[0]}」是 {數}×{k} 個，沒有換{_原(r)}：{問[:80]}'
    return ''

def _代數(表: str) -> str:
    from 寫明沒照算 import 代成數
    return 代成數(表)

def 每人一份沒乘對(q, 問, 表, r) -> str:
    身, 答 = (_身(q, 問), _答(r))
    if 答 is None or re.search('(?i)\\b(?:each|every|per|average)\\b', 問):
        return ''
    全 = _全部數(表)
    for s in 身:
        m = re.search(f'(?i)\\beach of (?:the |his |her |their )?({_數樣}) ([a-z]+) [a-z]+ (?:[a-z]+ )?\\$? ?({_數樣})', s)
        if m and _值(m[1]) > 1 and _有('問一共', 問) and (答 == _值(m[3])):
            return f'「{m[0]}」沒有乘 {m[1]}{_原(r)}：{問[:80]}'
        m = re.search(f'(?i)({_數樣}) (?:[a-z]+ )?([a-z]+) each ([a-z]+)', s)
        if not m or _值(m[1]) <= 1:
            continue
        n, 份 = (_值(m[1]), [x for x, *_ in _數列(s[m.end(2):])])
        if not 份:
            continue
        if n not in 全 and (not {n * x for x in 份} & 全) and (答 in (sum(份), *份)) and _有('問一共', 問):
            return f'「{m[0]}」沒有乘 {n}{_原(r)}：{問[:80]}'
        積 = n * functools.reduce(lambda a, b: a * b, 份)
        if len(份) >= 2 and len(set(_數們(' '.join(身)))) == len(份) + 1 and (答 in {積 * x for x in (n, *份) if x > 1}):
            return f'「{m[0]}」有一個數乘了兩次{_原(r)}：{問[:80]}'
    return ''

def 換地方放卻算少了(q, 問, 表, r) -> str:
    身, 答 = (_身(q, 問), _答(r))
    一共 = re.search('(?i)\\b(?:in total|altogether|in all|total|own)\\b', 問)
    if 答 is None or not re.search('(?i)\\b(?:does|do|did) (?:[A-Z][a-z]+|he|she|they|the [a-z]+) (?:now |still )?(?:have|own)\\b', 問) or (not (一共 or re.search('(?i)\\bnow\\b', 問))) or re.search('(?i)\\b(?:in|on|at|left)\\b(?! (?:total|all)\\b)', 問):
        return ''
    全 = [n for s in 身 for n, *_ in _數列(s)]
    if any((n.denominator > 1 for n in 全)) or len(全) > 5:
        return ''
    處 = '(?:in|into|inside|on|onto|to) (?:the |a |an |another )?' if 一共 else '(?:in|into|inside|on|onto) (?:his|her|their|its) (?:own )?'
    誰的 = '(?!him\\b|her\\b(?! [a-z])|them\\b|me\\b)((?:[a-z]+ ){0,2}[a-z]+)'
    放 = f"\\b{'(?:' + '|'.join(_放們()) + ')'}"
    for s in 身[1:]:
        m = re.search(f"(?i){放} (?:the )?({_數樣}|them|these|those|it|all of them)\\b([^.]*?) {處}{('(?:his |her |their |its )?' if 一共 else '')}{誰的}", s)
        if not m or re.search("[A-Z][a-z]+'s\\b", s[m.end(1):]) or _是人(m[3].split()[-1]) or (not 一共 and re.search('(?i)\\bfrom\\b', m[2])):
            continue
        if re.fullmatch(_數樣, m[1]):
            n = _值(m[1])
            餘 = sum(全) - n
            壞 = 答 in (餘 - n, 餘 + n) and 答 != 餘
        else:
            數 = [x for x, *_ in _數列(s[:m.start()])]
            壞 = len(數) == 1 and 答 == sum(全) - 數[0] and any((_向(d[0]) == '得' for d in _動數(s[:m.start()])))
        if 壞 and (not (len(身) > 2 and any((_向(d[0]) for x in 身 if x != s for d in _動數(x))))):
            return f'「{m[0]}」還是自己的，卻加減了{_原(r)}：{問[:80]}'
    return ''

@functools.lru_cache(None)
def _放們() -> tuple:
    import 詞形
    return tuple(sorted({x for w in _字()['放'] for x in 詞形.詞形們(w) | {w}}, key=len, reverse=True))

@functools.lru_cache(4096)
def _是人(w: str) -> bool:
    from 詞網帳 import wn
    return any((h.name() == 'person.n.01' for s in wn.synsets(w, 'n')[:1] for p in s.hypernym_paths() for h in p))

def 別人給他的卻沒加(q, 問, 表, r) -> str:
    身 = _身(q, 問)
    if not re.search('(?i)\\b(?:now|left|have)\\b', 問) or _有('問原來', 問):
        return ''
    帳 = re.search('(?m)^問 ([^.\\s@]+)\\.', 表)
    漏 = 連到(表)[1]
    for i, s in enumerate(身):
        m = re.search(f"\\b(He|She|They|[A-Z][a-z]+) (?:was|were|got|gets|is|are|has been|had been) (?:then |later |also )?({_或('收得到')}) (?:an? extra |another )?\\$? ?({_數樣})", s)
        if not m:
            continue
        後 = s[m.end():] + ' ' + (身[i + 1] if i + 1 < len(身) else '')
        出去 = 帳 and re.search(f'(?m)^t\\d+ 移[轉動]\\({re.escape(帳[1])} -> [^,]+, [^,]+, {_值(m[3])}\\)', _代數(表))
        if _有('要點頭的', m[2]) and (not _有('點頭', 後)) or _有('搖頭', 後):
            if 出去 and _有('要點頭的', m[2]) and _有('不收', 後):
                return f'「{m[0]}」他沒收，卻扣掉{_原(r)}：{問[:80]}'
            continue
        if re.search(f"\\bby {_問誰(問) or '-'}\\b", s):
            continue
        本 = re.match(f' *(?:He|She|They|{m[1]}) had \\$? ?({_數樣})', s[m.end():].partition('.')[2] + ' ' + (身[i + 1] if i + 1 < len(身) else ''))
        if 本 and _答(r) == _值(本[1]):
            return f'「{本[0].strip()}」是本來的，沒有加上收到的{_原(r)}：{問[:80]}'
        n = _值(m[3])
        問人 = re.search('\\b(?:does|do|did|has|have|will) ([A-Z][a-z]+|he|she|they)\\b', 問)
        if (n in 漏 or n not in _全部數(表) or 出去) and (m[1] in ('He', 'She', 'They') or (問人 and 問人[1] == m[1])):
            return f'「{m[0]}」是他收到的，沒有加上去{_原(r)}：{問[:80]}'
    return ''

def 收的人反而少了(q, 問, 表, r) -> str:
    帳 = re.search('(?m)^問 ([^.\\s@]+)\\.', 表)
    名 = 帳 and re.search(f'(?m)^名 {re.escape(帳[1])} = ([A-Z][a-z]+) ;', 表)
    if not 名 or not re.search('(?i)\\bnow\\b|\\bin (?:total|all)\\b', 問) or (not re.search(f'\\b{名[1]}\\b', 問)):
        return ''
    身 = ' '.join(_身(q, 問))
    收 = re.search(f'(?i)\\b(?:gives?|gave|hands?|handed|sends?|sent|passes|passed|lends?|lent|donates?|donated) (?!back)[^.]*? to {名[1]}\\b', 身)
    出去 = re.search(f'(?m)^t\\d+ (?:移轉|取分)\\((?:{re.escape(帳[1])} -> |[^,]+ -> 外,)', 表)
    進來 = re.search(f'(?m)^t\\d+ [^\\n(]*\\([^,]*-> {re.escape(帳[1])}[,)]', 表)
    if 收 and 出去 and (not 進來) and (not re.search(f'\\b{名[1]}(?: then| later)? (?!who\\b|already\\b|had\\b|has\\b)[a-z]+', 身[收.end():])):
        return f'「{收[0][:60]}」是 {名[1]} 收到，表卻沒有加給他{_原(r)}：{問[:80]}'
    return ''

def 本來有幾個沒說(q, 問, 表, r) -> str:
    帳 = re.search('(?m)^問 ([^.\\s@]+)\\.([^.\\s@]+)', 表)
    名 = 帳 and re.search(f'(?m)^名 {re.escape(帳[1])} = ([A-Z][a-z]+) ;', 表)
    if not 名 or not re.search(f'(?i)\\bdoes {名[1]} have\\b', 問):
        return ''
    借 = re.search(f'(?i)\\b(?:lends?|lent|loans?|loaned) [^.]*\\bto {名[1]}\\b|\\b{名[1]} (?:borrows?|borrowed)\\b', (身 := ' '.join(_身(q, 問))))
    還 = 借 and re.search(f"(?i)\\b(?:{名[1]}|he|she|they) (?:then |later )?{_或('還的')}\\b", 身[借.end():])
    if 還 and re.search(f'(?m)^t0 量\\({re.escape(帳[1])}, {re.escape(帳[2])}, 0\\)', _代數(表)) and (not re.search(f'\\b{名[1]} (?:has|had|have|owns?|owned)\\b', 身)) and (not re.search("(?i)\\b(?:of|from) (?:the|[A-Z][a-z]+'s)\\b", 問)):
        return f'{名[1]} 自己本來有幾個沒說，當成 0{_原(r)}：{問[:80]}'
    return ''

def 全部弄光卻還在(q, 問, 表, r) -> str:
    身, 答 = (_身(q, 問), _答(r))
    if 答 is None or _有('問原來', 問) or (not re.search('(?i)\\b(?:have|has|left|remain|remains|remaining|now|(?:are|is) there)\\b', 問)):
        return ''
    import 詞形
    文 = ' '.join(身)
    全的 = f'(?:all|every one|every last one|each one) of (?:them|it|these|those|(?:his|her|their|the) (?:{_數樣} )?[a-z]+)|all (?:his|her|their|the) (?:{_數樣} )?[a-z]+|everything|(?:them|it) all'
    if 答 == 0 and (m := re.search(f"(?i)\\b{_或('留著')} (?:{全的})\\b|\\b(?:gave|gives|ate|eats|sold|sells|lost|loses|used|uses) none\\b(?! left)", 文)) and _數們(文):
        return f'「{m[0]}」是沒有動，卻變成 0{_原(r)}：{問[:80]}'
    for i, s in enumerate(身):
        for m in re.finditer(f'(?i)\\b([a-z]+) (?:up |away )?(?:{全的})\\b(?! (?:but|except))', s):
            形 = 詞形.動詞原形(m[1].lower())
            if 形 not in _字()['弄光'] or re.search("(?i)\\b(?:not|never|n't|if|will|wants?|plans?)\\b", s[:m.start()]):
                continue
            收 = re.match('[^.]*? to ([A-Z][a-z]+)\\b', s[m.end():])
            if 收 and re.search(f'\\b{收[1]}\\b', 問):
                continue
            本 = re.match(f'(?:She|He|They) had \\$? ?({_數樣}) [a-z]+\\.?$', 身[i + 1]) if i + 1 == len(身) - 1 else None
            if 本 and (not _數列(' '.join(身[:i + 1]))) and (答 == _值(本[1])) and re.search('(?i)\\bleft\\b', 問):
                return f'「{m[0]}」已經沒了，答成本來的{_原(r)}：{問[:80]}'
            前 = [n for x in 身[:i] for n, *_ in _數列(x)] + [n for n, *_ in _數列(s[:m.end()])]
            後 = [n for n, *_ in _數列(s[m.end():])] + [n for x in 身[i + 1:] for n, *_ in _數列(x)]
            if 前 and 後 and (答 == sum(前) + sum(後)) and sum(前):
                return f'「{m[0]}」已經沒了，還是加進去{_原(r)}：{問[:80]}'
    return ''

def 以前的當成現在(q, 問, 表, r) -> str:
    身, 答 = (_身(q, 問), _答(r))
    if 答 is None:
        return ''
    文 = ' '.join(身)
    前, 今 = (re.search(f"(?i)\\b{_或('以前有')} (?:about )?\\$? ?({_數樣})", 文), re.search(f'(?i)\\bnow,? [^.]*?({_數樣})|({_數樣})[^.]*? now\\b', 文))
    if 前 and 今 and (len(_數列(文)) == 2) and re.match('(?i)how (?:many|much) .*\\b(?:did|has|have)\\b', 問) and (not re.search('(?i)\\b(?:have|had|own)\\b(?! (?:lost|given|sold))', 問)):
        甲, 乙 = (_值(前[1]), _值(今[1] or 今[2]))
        if 甲 != 乙 and 答 in (甲, 乙) and (abs(甲 - 乙) != 答):
            return f'以前 {甲}、現在 {乙}，問的是差多少{_原(r)}：{問[:80]}'
    問人 = _問誰(問)
    if re.search('(?i)\\bthan\\b', 問) or (問人 and any((re.search(f'\\b(?:[A-Z][a-z]+|He|She|They) {_給()} (?:[^.]*\\bto )?{問人}\\b', s) for s in 身))):
        return ''
    if not (_有('問原來', 問) or re.search('(?i)\\bhave before\\b|\\b(?:in|on|at) the [a-z]+ before\\b', 問)):
        return ''
    今 = re.search(f"(?i)\\b{_或('現在有')} \\$? ?({_數樣})[^.]*? (?:now|left)\\b|\\bnow,? (?:[A-Za-z]+ ){{1,3}}?{_或('現在有')} \\$? ?({_數樣})", 文)
    if not 今:
        return ''
    今數 = _值(今[1] or 今[2])
    動 = [d for s in 身 for d in _動數(s) if d[0] not in _字()['不是動作']]
    進 = [('失' if not 問人 and d[0] in _字()['從那裡拿'] else _向(d[0]), d[2]) for d in 動 if _向(d[0]) or d[0] in _字()['從那裡拿']]
    得, 失 = (sum((n for v, n in 進 if v == '得')), sum((n for v, n in 進 if v == '失')))
    if 進 and len(進) == len(動) and (答 == 今數 and 得 != 失 or (not 得 and 答 < 今數) or (not 失 and 答 > 今數)):
        return f'「{今[0]}」是後來的，沒有往回推{_原(r)}：{問[:80]}'
    return ''

def 別的動作也加進去(q, 問, 表, r) -> str:
    m = re.search('(?i)\\b(?:does|do|did) (?:[A-Z][a-z]+|he|she|they|it|the [a-z]+) ([a-z]+)', 問)
    答, 頭 = (_答(r), _問頭(問))
    身 = _身(q, 問)
    if not m or m[1].lower() in _字()['不是動作'] or 答 is None or (not 頭) or _有('跟別的比', ' '.join(身)) or re.search('(?i)\\b(?:each|every|per|more|before|after)\\b', ' '.join(身) + 問):
        return ''
    import 詞形
    動 = 詞形.動詞原形(m[1].lower())
    對 = [d for s in 身 for d in _動數(s) if _跟著(list(d[3]), 頭[0])]
    自, 別 = ([d[2] for d in 對 if d[0] == 動], [d for d in 對 if d[0] != 動])
    if len(自) and 別 and (答 != sum(自)) and (not any((_動同類(d[0], 動) for d in 別))) and (答 in _湊([d[2] for d in 別], 自)):
        return f'問的是 {動}，把 {別[0][0]} 的 {別[0][2]} 也算進去{_原(r)}：{問[:80]}'
    return ''

@functools.lru_cache(4096)
def _動同類(甲: str, 乙: str) -> bool:
    from 詞網帳 import wn
    a, b = (wn.synsets(甲, 'v')[:6], wn.synsets(乙, 'v')[:6])
    上 = lambda xs: {h for s in xs for p in s.hypernym_paths() for h in p[-3:]} if xs else set()
    return bool(set(a) & 上(b) or set(b) & 上(a))

def 兩種單位沒換成一種(q, 問, 表, r) -> str:
    頭, 答 = (_問頭(問), _答(r))
    if not 頭 or 答 is None or re.search('(?i)\\b(?:each|every|per|an?) (?:hour|minute|day|liter|second)\\b|\\d/\\d| at \\d', ' '.join((身 := _身(q, 問)))):
        return ''
    from 換成問的單位 import 倍
    項, 生 = ([], [])
    for s in 身:
        for n, 字, 位 in _數列(s):
            k = 倍(字[0], 頭[0]) if 字 else None
            if k is None:
                return ''
            接 = 項 and re.search(f'(?i)^{項[-1][2]} [a-z]+ and $', s[項[-1][3]:位]) if 項 and 項[-1][4] == s else False
            項.append([n * k, k, re.escape(str(n)), 位, s, bool(接)])
            生.append(n)
    if len(項) < 2 or len(項) > 5 or len({x[1] for x in 項}) < 2:
        return ''
    合 = []
    for x in 項:
        if x[5] and 合:
            合[-1] += x[0]
        else:
            合.append(x[0])
    if 答 in _湊(合) - {0}:
        return ''
    if 答 in _湊([x[0] for x in 項] + 生) - {0} or not re.search('(?i)\\b(?:half|third|quarter|twice|double|triple|times|percent|average|each|every|per|same|equally|than|more|less|fewer|longer|shorter|heavier|lighter|taller)\\b|%', q):
        return f'兩種單位沒有換成一種再合起來{_原(r)}：{問[:80]}'
    return ''

def 平均和總數弄混(q, 問, 表, r) -> str:
    文, 答 = (' '.join(_身(q, 問)), _答(r))
    數 = [n for n, *_ in _數列(文)]
    if 答 is None or len(數) != 2:
        return ''
    問平均 = re.search('(?i)\\b(?:average|mean)\\b', 問)
    m = re.search(f'(?i)\\b(?:sum|total)(?: [a-z]+)? of (?:the |all )?({_數樣}) [a-z]+(?: [a-z]+){{0,3}} (?:is|was|equals) \\$? ?({_數樣})', 文)
    if m and 問平均 and _值(m[1]) and (答 != _值(m[2]) / _值(m[1])):
        return f'「{m[0]}」的平均要用總數除以幾個{_原(r)}：{問[:80]}'
    m = re.search(f'(?i)\\b(?:average|mean)(?: [a-z]+){{0,2}} (?:of|for) (?:the |all )?({_數樣}) [a-z]+(?: [a-z]+)? (?:is|was|equals) \\$? ?({_數樣})', 文)
    if m and (not 問平均) and _有('問一共', 問) and (_值(m[1]) > 1) and (答 == _值(m[2])):
        return f'{答} 是平均一個的，問的是一共{_原(r)}：{問[:80]}'
    return ''

def 裡面的走了卻沒算(q, 問, 表, r) -> str:
    身, 頭, 答 = (_身(q, 問), _問頭(問), _答(r))
    if not 頭 or 答 is None or (not (_有('問現在', 問) or re.search('(?i)\\b(?:in|on|at) the [a-z]+\\?', 問))) or _有('問原來', 問):
        return ''
    全, 漏 = (_全部數(表), 連到(表)[1])
    處 = re.search('(?i)\\b(?:in|on|at) the ([a-z]+(?: (?!now\\b)[a-z]+)?)(?: now)?\\?', 問)
    for s in 身[1:]:
        m = 處 and re.search(f"(?i)({_數樣}) (?:[a-z]+ )*?(?:were|was|are|is) (?:then |later )?{_或('放進去的')} (?:back )?(?:in|into|onto|to) (?:the )?{re.escape(處[1])}\\b", s)
        if m and re.search(f'(?m)^t\\d+ 移[轉動]\\((?!外)[^,]+ -> 外, [^,]+, {_值(m[1])}\\)', _代數(表)):
            return f'「{m[0]}」是放進去，卻扣掉{_原(r)}：{問[:80]}'
    問字 = {_根(w) for w in re.findall('[a-z]+', 問.lower())}
    if _問一種(問, 頭[-1], 身):
        return ''
    for i, s in enumerate(身[1:], 1):
        for 原形, 字, n, 後 in _動數(s) + tuple((('走' if re.search(f"(?i)^{_或('走了')}\\b", x[2]) else '來', '', _值(x[0]), (x[1].lower(),)) for x in re.findall(f"({_數樣}) (?:more |new )?([a-z]+) ({_或('走了')}\\b|{_或('來了')}\\b)", s))):
            if 原形 not in ('走', '來', *_字()['從那裡拿']) and (not _向(原形)) or not 後 or 後[0].startswith('-') or (後[0] in ('more', 'other') and len(後) < 2):
                continue
            種 = [w for w in 後 if w not in ('more', 'other', 'new', 'of', 'the', 'and', 'to', 'from')][:2]
            小 = next((k for k in range(len(種), 0, -1) if re.search(f"(?i)({_數樣})(?: of (?:them|which|whom|these|those) (?:are|were|is))? {' '.join(map(re.escape, 種[:k]))}s?\\b", ' '.join(身[:i]))), 0)
            if not 小 and 原形 not in ('走', '來') and (_根(後[0]) != _根(頭[-1])) and _同種(後[0], 頭[-1]):
                種, 小 = ([後[0]], 1)
            if not 小 or {_根(w) for w in 種[:小]} <= 問字 or n in _數們(' '.join(身[:i])):
                continue
            種名 = 種[:小]
            if _根(種名[-1]) == _根(頭[-1]) and 小 == 1:
                continue
            前文 = ' '.join(身[:i])
            屬 = _同種(種名[-1], 頭[-1]) or re.search(f'(?i)\\b(?:including|of (?:them|which|whom|these|those)) (?:are |were )?(?:{_數樣} )?(?:are )?{re.escape(種名[0])}', 前文) or (not re.search(f'(?i)\\b{re.escape(頭[-1])}\\b', 前文))
            if 屬 and (n in 漏 or n not in 全):
                return f"「{s[:60]}」的 {n} 個 {' '.join(種名)} 沒有算到整群{_原(r)}：{問[:80]}"
    return ''

def 空的也算進去(q, 問, 表, r) -> str:
    if not _有('算人數', 問):
        return ''
    身, 答 = (_身(q, 問), _答(r))
    文 = ' '.join(身)
    m = re.search(f"(?i)\\b(?:the (?:first|last|top|bottom|middle|back|front|second|third)|one|1)(?: of the)? ([a-z]+?)s? (?:is|are|was|were) (?:completely )?{_或('空的')}\\b", 文)
    n = m and next((_值(x[1]) for x in re.finditer(f'({_數樣}) ([a-z]+)', 文) if _根(x[2].lower()) == _根(m[1].lower())), None)
    if n and 答 is not None and (答 in {n * k for k in _數們(文)}):
        return f'「{m[0]}」沒有扣掉{_原(r)}：{問[:80]}'
    return ''

def 剩下的那份答成別的(q, 問, 表, r) -> str:
    文, 答 = (' '.join(_身(q, 問)), _答(r))
    m = re.search(f'(?i)\\bthe (?:rest|remaining|remainder) of (?:the|his|her|their|a) ({_數樣}|\\d+)[- ]([a-z]+)([^.]*)', 文)
    if not m or 答 is None:
        return ''
    總, 尾 = (_值(m[1]), {w.lower() for w in re.findall('[A-Za-z]{4,}', m[3])})
    別 = [n for n, *_ in _數列(文[:m.start()])]
    if 別 and 答 == sum(別) != 總 - sum(別) and 尾 & {w.lower() for w in re.findall('[A-Za-z]{4,}', 問)}:
        return f'「{m[0][:50]}」是 {總} 扣掉前面的，答成前面的{_原(r)}：{問[:80]}'
    return ''

def 別處的也加進去(q, 問, 表, r) -> str:
    身 = _身(q, 問)
    文 = ' '.join(身)
    處 = re.search('(?i)\\b(?:in|on) (?:his|her|the|their) ((?:[a-z]+ ){0,2}[a-z]+?)(?: now)?\\?$', 問.strip())
    if _有('問一共', 問) and (m := re.search('(?i)\\band (?:some|a few|several) (?:more |other )?([a-z]+) (?:in|on|at) (?:the|his|her|their|a) [a-z]+', 文)) and (_答(r) is not None):
        頭 = _問頭(問)
        if 頭 and (_同種(m[1], 頭[-1]) or (頭[-1] == 'dollar' and m[1] in ('money', 'cash', 'dollars'))) and (not re.search('(?i)\\b(?:total|altogether|in all)\\b', 文)):
            return f'「{m[0]}」有多少沒說{_原(r)}：{問[:80]}'
    if not 處 or 處[1].split()[-1].lower() in _字()['時候']:
        return ''
    用 = 連到(表)[0]
    數 = re.findall(f'\\$? ?({_數樣})(?: [a-z]+){{0,2}} (?:in|on) (?:his|her|the|their) ((?:[a-z]+ )?[a-z]+)', 文)
    自 = [_值(n) for n, p in 數 if p.lower() == 處[1].lower()]
    for n, p in 數:
        if 自 and p.lower() != 處[1].lower() and (_值(n) not in 自) and (_值(n) in 用) and (_答(r) is not None) and (_答(r) in _湊([x for x in map(lambda y: y[0], _數列(文)) if x != _值(n)][:5], [_值(n)])) and (not re.search(f'(?i)\\b(?:move|transfer|put|add|pour|deposit|take|took|carr)\\w*\\b[^.]*\\b(?:to|into|from) (?:his|her|the|their) {re.escape(p)}\\b', 文)):
            return f'{n} 是 {p} 的，問的是 {處[1]}{_原(r)}：{問[:80]}'
    return ''

def 差幾個當成另一個(q, 問, 表, r) -> str:
    文, 答 = (' '.join(_身(q, 問)), _答(r))
    if 答 is None or not _有('問一共', 問) or re.search('(?m)^t\\d+ 比較\\([^\\n]*, 差 ', 表):
        return ''
    數 = [n for n, *_ in _數列(文)]
    比 = re.findall(f"(?i)({_數樣}) (?:[a-z]+ )?(?:[a-z]+ )?{_或('比多少')}(?: [a-z]+)? than\\b", 文)
    if 比 and 2 <= len(數) <= 4 and (答 == sum(數)):
        if len(數) == 2 and len(比) == 1:
            底, 差 = ([n for n in 數 if n != _值(比[0])] or [數[0]], _值(比[0]))
            多 = not re.search('(?i)\\b(?:less|fewer|shorter|younger|lighter|slower|smaller|lower|cheaper)\\b[^.]* than\\b', 文)
            if 答 == 2 * 底[0] + (差 if 多 else -差):
                return ''
        return f'「{比[0]}」是差多少，被當成另一個有幾個{_原(r)}：{問[:80]}'
    return ''

def 有一筆沒加減(q, 問, 表, r) -> str:
    身, 答, 頭 = (_身(q, 問), _答(r), _問頭(問))
    if 答 is None or not 身:
        return ''
    from 寫明沒照算 import _沒做的
    文, (用, 漏), 全 = (' '.join(身), 連到(表), _全部數(表))
    剩 = re.search('(?i)\\b(?:left|remain|remains|remaining)\\b', 問)
    if 剩 and 頭 and (not _問一種(問, 頭[0], 身)) and (not _有('問原來', 問)) and (首 := [n for n, *_ in _數列(身[0])]) and (答 == 首[0]):
        問人 = _問誰(問)
        for s in 身[1:]:
            誰 = re.match('([A-Z][a-z]+) [a-z]+', s)
            if 問人 and 誰 and (誰[1] != 問人) and (誰[1] not in ('He', 'She', 'They', 'It', 'Then', 'Later')):
                continue
            數 = {d[2] for d in _動數(s) if _向(d[0]) == '失' and any((_跟著(list(d[3]), h) for h in 頭))}
            if 數 and (not 數 & 用) and (not _沒做的(s)) and (not re.search("(?i)\\b(?:if|not|never|almost|will|wants?|plans?|\\w+n't)\\b", s)):
                return f'「{s[:60]}」沒有扣{_原(r)}：{問[:80]}'
    if re.search('(?i)\\bnow\\b', 問) and (首 := _數列(身[0])) and (答 == 首[0][0]):
        for d in (d for s in 身[1:] if not _沒做的(s) for d in _動數(s)):
            if d[0] == 'add' and d[2] in 漏:
                return f"加了 {d[2]} {' '.join(d[3])} 沒有算進去{_原(r)}：{問[:80]}"
    if _有('問一共', 問) or re.search('(?i)\\bnow\\b', 問):
        for m in re.finditer(f'(?i)\\band (?:then )?([a-z]+) ({_數樣}) more(?=[.,]|$)', 文):
            if _值(m[2]) in 漏 and _向(_原形(m[1])) == '得':
                return f'「{m[0]}」沒有加{_原(r)}：{問[:80]}'
    for m in re.finditer(f'(?i)\\b([a-z]+) (twice|half|{_數樣} times) as (?:many|much) [a-z]+ as (?:he|she|it|they|[A-Z][a-z]+)\\b', 文):
        倍 = F(數詞.倍數詞.get(m[2].lower()) or _值(m[2].split()[0]))
        題數 = _數們(文)
        if _向(_原形(m[1])) and 倍 not in 全 and (1 / 倍 not in 全) and (not {倍 * n for n in 題數 | 全 if n} & 全) and (答 in _湊(sorted(題數)[:5])):
            return f'「{m[0]}」沒有算進去{_原(r)}：{問[:80]}'
    份們 = [(m[0], F(int(m[1]), int(m[2]))) for s in 身 for m in re.finditer('(?<![\\w./])(\\d+)/([1-9]\\d*)(?= of\\b)', s) if int(m[1]) < int(m[2])]
    if 剩 and len({f for _, f in 份們}) >= 2:
        for 字, f in 份們:
            if not {f, 1 - f} & 全 and (not {f * n for n in _數們(文) if n > 1} & 全):
                return f'「{字}」那一份沒有扣{_原(r)}：{問[:80]}'
    return ''

def 加收的沒算(q, 問, 表, r) -> str:
    文, 全 = (' '.join(_身(q, 問)), _全部數(表))
    if (答 := _答(r)) is None:
        return ''
    m = re.search(f"(?i)(\\d+(?:\\.\\d+)?)(?:%| percent) (?:[a-z]+ )?{_或('加收')}\\b", 文)
    if m and re.search('(?i)\\b(?:pay|cost|spend|total|bill)\\b', 問) and (not re.search('(?i)\\bbefore\\b|\\bwithout\\b|\\bhow much (?:is|was) the (?:tip|tax)\\b', 問)):
        p = F(m[1]) / 100
        if p and (not {p, p * 100, 1 + p, 1 / (1 + p), 100 + p * 100} & 全) and (not any((v * (1 + p) == 答 or v * p in 全 or v * p == 答 for v in 全 if v))):
            return f'「{m[0]}」沒有加{_原(r)}：{問[:80]}'
    return ''

def _原形(w: str) -> str:
    import 詞形
    return 詞形.動詞原形(w.lower()) or w.lower()

def 一打沒換成十二(q, 問, 表, r) -> str:
    m = re.search(f'(?i)\\b(?:({_數樣})|half a|a|half) dozen\\b', ' '.join(_身(q, 問)))
    if not m or re.search('(?i)\\bdozens?\\b', 問) or _答(r) is None:
        return ''
    物 = re.match(' (?:of )?([a-z]+)', (文 := ' '.join(_身(q, 問)))[m.end():])
    別 = [字[0] for _, 字, 位 in _數列(文) if 字 and (not m.start() <= 位 < m.end())]
    if not 物 or not any((_同種(物[1], w) for w in 別 + _問頭(問))):
        return ''
    n, 全 = (_值(m[1]) if m[1] else F(1, 2) if m[0].lower().startswith('half') else F(1), _全部數(表))
    if not {12, n * 12, F(1, 12), 1 / (n * 12)} & 全 and (not any((v and v % (n * 12) == 0 and (v not in _數們(' '.join(_身(q, 問)))) for v in 全))):
        return f'「{m[0]}」沒有換成 {n * 12} 個{_原(r)}：{問[:80]}'
    return ''

def 第二段路沒算(q, 問, 表, r) -> str:
    段 = set(re.findall('(?m)^量 (段\\d+時) = \\?', 表))
    問行 = re.search('(?m)^問 (.+)$', 表)
    if _有('問一共', 問) and len(段) >= 2 and 問行 and (len({x for x in 段 if x in 問行[1]}) == 1) and (not re.search('(?m)^t\\d+ 加總\\(', 表)):
        return f'有 {len(段)} 段路，只算了一段的時間{_原(r)}：{問[:80]}'
    return ''

def 過了一天(q, 問, 表, r) -> str:
    from 換成問的單位 import 倍
    m = re.search('(?i)\\bhow (?:many|much) ([a-z]+) (?:after|past) (midnight|noon|midday)\\b', 問)
    if m and (答 := _答(r)) is not None and (一天 := 倍('day', m[1])) and (答 >= 一天):
        return f'{答} {m[1]} 超過一天了，沒有換日{_原(r)}：{問[:80]}'
    return ''
不看表的 = (以前的當成現在, 別的動作也加進去, 兩種單位沒換成一種, 平均和總數弄混, 全部弄光卻還在, 換地方放卻算少了, 差幾個當成另一個, 剩下的那份答成別的, 空的也算進去, 過了一天, 加收的沒算)
檢查們 = 不看表的 + (整包沒換成個數, 每人一份沒乘對, 別人給他的卻沒加, 收的人反而少了, 本來有幾個沒說, 裡面的走了卻沒算, 別處的也加進去, 有一筆沒加減, 一打沒換成十二, 第二段路沒算)
