# -*- coding: utf-8 -*-
from __future__ import annotations
import functools
import itertools
import json
import re
import 題文正規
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
    if (m := re.search('(?i)\\bnumber of ([a-z]+)', 問)) and (not re.search('(?i)\\bhow\\b', 問)):
        return [m[1].lower()]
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

@functools.lru_cache(4096)
def _都用上(數們: tuple) -> frozenset:
    if len(數們) == 1:
        return frozenset(數們)
    出 = set()
    for k in range(1, len(數們) // 2 + 1):
        for 選 in itertools.combinations(range(len(數們)), k):
            甲們, 乙們 = (_都用上(tuple((數們[i] for i in 選))), _都用上(tuple((x for i, x in enumerate(數們) if i not in 選))))
            for a in 甲們:
                for b in 乙們:
                    出 |= {a + b, a - b, b - a}
                    if 1 not in (a, b) and a and b:
                        出 |= {a * b, a / b, b / a}
    return frozenset(出)

def _有算進(答, 身: list, 那筆, 換成=None) -> bool:
    數 = [n for s in 身 for n, *_ in _數列(s)] + [F(1, 2) for s in 身 for _ in re.findall('(?i)\\bhalf (?!an?\\b)', s)]
    餘 = list(數)
    if 那筆 in 餘:
        餘.remove(那筆)
    elif (乘 := next((p for p in itertools.combinations(餘, 2) if p[0] * p[1] == 那筆), None)):
        餘.remove(乘[0])
        餘.remove(乘[1])
    全 = 餘 + [那筆 if 換成 is None else 換成]
    return len(全) <= 5 and 答 in _都用上(tuple(sorted(全))) and (not (餘 and 答 in _都用上(tuple(sorted(餘)))))

def _其他數(身: list, *用過) -> list:
    餘 = [n for s in 身 for n, *_ in _數列(s)]
    for x in 用過:
        if x in 餘:
            餘.remove(x)
    return 餘[:5]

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
    if r.get('先讀一個'):
        return ''
    用, 漏 = 連到(表)
    全 = _全部數(表)
    for n, 包, k, 物, i in _幾包幾個(身):
        問全部盒子 = _有('問一共', 問) and re.search(f'(?i)\\b(?:in|inside|across) (?:all )?(?:the |these |those )?{包}\\b', 問) and 包.endswith('s')
        if k <= 1 or not any((_同種(w, 頭[-1]) for w in 物)) or (_根(包) in {_根(h) for h in re.findall('[a-z]+', 問.lower())} and (not 問全部盒子)) or _有('只問一個', 問):
            continue
        if n is None:
            if k in 用 and (not re.search(f'(?i)\\b\\d+ {包}\\b', ' '.join(身))):
                return f'{包} 有幾個沒說，只算了 {k}{_原(r)}：{問[:80]}'
            continue
        if n > 1 and n not in 用 and (k in 用) and (n * k not in 全) and (n != k) and 答 % (n * k) and (not _有算進(答, 身, n)):
            if __import__('看表').只問一處(表.split('\n'), n):
                continue
            if __import__('概念.整盒沒了', fromlist=['只看那幾盒']).只看那幾盒(q) or any((re.search(f'(?i)\\b(?:to|into|in|from|out of) each {_根(包)}', s) and any((答 in (n * (k + d[2]), n * (k - d[2])) for d in _動數(s))) for s in 身[i + 1:])):
                continue
            return f'{n} {包} 每一份 {k} 個，只算了一份{_原(r)}：{問[:80]}'
        if n > 1 and n == k and 全 & {n} and (n * k not in 全) and re.search(f'(?m)^t0 量\\([^,]+, [^,]+, {n}\\)', 表) and (答 < n):
            return f'{n} {包} 每一份 {k} 個，只算了一份{_原(r)}：{問[:80]}'
        號 = {'失': -1, '得': 1}
        換好 = sum((號.get(_向(d[0]), 0) * d[2] * (k if any((_根(w) == _根(包) for w in d[3][:2])) else 1) for s in 身[i + 1:] for d in _動數(s)))
        for s in 身[i + 1:]:
            for m in re.finditer(f'(?i)({_數樣}) (?:(?:full|whole|more|of the|of his|of her) )*([a-z]+)\\b', s):
                數 = _值(m[1])
                if _根(m[2].lower()) == _根(包) and 答 == n * k and (sum((_根(b) == _根(包) for _, b, *_ in _幾包幾個(身))) == 1) and re.search('(?i)\\b(?:left|remain|remains|remaining)\\b', 問) and any((d[2] == 數 and d[0] in _字()['弄光'] for d in _動數(s))):
                    return f'「{m[0]}」用掉了，沒有扣{_原(r)}：{問[:80]}'
                if _根(m[2].lower()) != _根(包) or (數 > 1 and 數 * k in 全) or 答 == n * k + 換好 or ((各 := re.match(f' with ({_數樣}) ', s[m.end():])) and 答 == n * k + 數 * _值(各[1])) or (not ({'失', '得'} & {_向(d[0]) for d in _動數(s) if d[2] == 數} or re.search('(?i)\\b(?:gives?|gave) away\\b', s))):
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
    頭是錢 = bool(re.search('(?i)\\b(?:dollars?|money|cents)\\b', 問))
    for s in 身[1:]:
        m = re.search(f"(?i){放} (?:the )?({_數樣}|them|these|those|it|all of them)\\b([^.]*?) {處}{('(?:his |her |their |its )?' if 一共 else '')}{誰的}", s)
        m = m or (頭是錢 and re.search(f'(?i){放} \\$? ?({_數樣})\\b([^.]*?) (?:on|onto) (?:the |a |an |his |her ){誰的}', s))
        if m and 頭是錢 and (not 一共) and (not re.search(f'(?i)\\b(?:his|her|their|its) (?:own )?{re.escape(m[3])}', m[0])) and (not _是桌椅(m[3].split()[-1])):
            continue
        if not m or re.search("[A-Z][a-z]+'s\\b", s[m.end(1):]) or _是活的或團體(m[3].split()[-1]) or (not 一共 and re.search('(?i)\\bfrom\\b', m[2])):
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

@functools.lru_cache(4096)
def _是桌椅(w: str) -> bool:
    from 詞網帳 import wn
    return any((h.name() in ('furniture.n.01', 'horizontal_surface.n.01', 'shelf.n.01') for s in wn.synsets(w, 'n')[:3] for p in s.hypernym_paths() for h in p))

@functools.lru_cache(None)
def _放們() -> tuple:
    import 詞形
    return tuple(sorted({x for w in _字()['放'] for x in 詞形.詞形們(w) | {w}}, key=len, reverse=True))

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
            if 出去 and _有('要點頭的', m[2]) and _有('不收', 後) and (_答(r) not in _湊(_其他數(身, _值(m[3]))) - {0}):
                return f'「{m[0]}」他沒收，卻扣掉{_原(r)}：{問[:80]}'
            continue
        if re.search(f"\\bby {_問誰(問) or '-'}\\b", s):
            continue
        本 = re.match(f' *(?:He|She|They|{m[1]}) had \\$? ?({_數樣})', s[m.end():].partition('.')[2] + ' ' + (身[i + 1] if i + 1 < len(身) else ''))
        if 本 and _答(r) == _值(本[1]):
            return f'「{本[0].strip()}」是本來的，沒有加上收到的{_原(r)}：{問[:80]}'
        n = _值(m[3])
        問人 = re.search('\\b(?:does|do|did|has|have|will) ([A-Z][a-z]+|he|she|they)\\b', 問)
        餘 = [x for x, *_ in _數列(' '.join(身))]
        餘.remove(n)
        if _答(r) is not None and 餘 and (len(餘) < 6) and (_答(r) >= n) and (_答(r) - n in _都用上(tuple(sorted(餘)))):
            continue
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
    數, 答 = (_其他數(_身(q, 問)), _答(r))
    if 答 is not None and re.search('(?i)\\bhalf\\b', 身) and any((答 - x / 2 in _湊(數) - {0} and 答 > x / 2 for x in 數)):
        return ''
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
    if re.search('(?i)\\bbefore\\W*$', 問) and (先 := re.search(f'(?:^|\\. )(?:Before|before) [^,.]*, (he|she|they|it|[A-Z][a-z]+) (?:already )?had \\$? ?({_數樣})', 文)) and (答 != _值(先[2])) and (not _問誰(問) or 先[1] in (_問誰(問), 'he', 'she', 'they', 'it')) and _問頭(問) and _跟著(re.findall('[a-z]+', 文[先.end():])[:3] or [_問頭(問)[-1]], _問頭(問)[-1]):
        return f"「{先[0].strip('. ')[:60]}」已經說了以前有 {先[2]}{_原(r)}：{問[:80]}"
    if _問有幾個(問) and (not _有('問原來', 問)) and (not re.search('(?i)\\bbefore\\b', 問)):
        先 = re.search(f'(?:^|\\. |, )(?:Before|before) [^,.]*?({_數樣})[^,.]*, (?:he|she|they|it|the [a-z]+|[A-Z][a-z]+) (?:already )?had \\$? ?({_數樣})', 文)
        if 先 and 答 == _值(先[2]):
            return f'「{先[0][:60]}」是以前的，後來那 {先[1]} 沒有算{_原(r)}：{問[:80]}'
        for s in 身[1:]:
            早 = re.search(f'(?i)^(?:earlier|previously)\\b[^.]*?\\bhad (?:already )?[a-z]+ \\$? ?({_數樣})', s)
            if 早 and _數列(身[0]) and (_值(早[1]) in 連到(表)[0]) and (答 > _數列(身[0])[0][0]):
                return f'「{早[0][:60]}」是更早的事，又加了一次{_原(r)}：{問[:80]}'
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
    if not 問人 and len(進) == 1 and (答 in (今數 + 進[0][1], 今數 - 進[0][1])) and re.search(f'\\b[A-Z][a-z]+ {_給()} [^.]*\\bto [A-Z][a-z]+\\b', 文):
        return ''
    得, 失 = (sum((n for v, n in 進 if v == '得')), sum((n for v, n in 進 if v == '失')))
    幾倍 = next((k for w, k in _字()['變幾倍'].items() if re.search(f'(?i)\\b{w}\\b', 文)), 1)
    if 幾倍 > 1 and 答 in ((今數 + 失 - 得) / 幾倍, F(今數) / 幾倍 + 失 - 得):
        return ''
    if 進 and len(進) == len(動) and (答 == 今數 and 得 != 失 or (not 得 and 答 < 今數) or (not 失 and 答 > 今數)):
        return f'「{今[0]}」是後來的，沒有往回推{_原(r)}：{問[:80]}'
    return ''

def 別的動作也加進去(q, 問, 表, r) -> str:
    m = re.search('(?i)\\b(?:does|do|did) (?:[A-Z][a-z]+|he|she|they|it|the [a-z]+) ([a-z]+)', 問)
    答, 頭 = (_答(r), _問頭(問))
    身 = _身(q, 問)
    if not m or re.match('(?i)by how (?:many|much)\\b', 問) or m[1].lower() in _字()['不是動作'] or (答 is None) or (not 頭) or _有('跟別的比', ' '.join(身)) or re.search('(?i)\\b(?:each|every|per|more|before|after)\\b', ' '.join(身) + 問):
        return ''
    import 詞形
    動 = 詞形.動詞原形(m[1].lower())
    對 = [d for s in 身 for d in _動數(s) if _跟著(list(d[3]), 頭[0])]
    自, 別 = ([d[2] for d in 對 if d[0] == 動], [d for d in 對 if d[0] != 動])
    if _向(動) == '得' and (問人 := _問誰(問)) and any((re.search(f'\\b(?!{問人}\\b)[A-Z][a-z]+ {_給()} (?:(?:{問人}|him|her) |[^.]*\\bto (?:{問人}|him|her)\\b)', s) for s in 身)):
        return ''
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
    from 換成問的單位 import 倍, 是硬幣
    頭, 答 = (_問頭(問), _答(r))
    if not 頭 or 答 is None or 是硬幣(頭[0]) or re.search('(?i)\\b(?:each|every|per|an?) (?:hour|minute|day|liter|second)\\b|\\d/\\d| at \\d', ' '.join((身 := _身(q, 問)))):
        return ''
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
    問數 = [n * 倍(字[0], 頭[0]) for n, 字, _ in _數列(問) if 字 and 倍(字[0], 頭[0])]
    if 答 in _湊(合) - {0} or (問數 and 答 in _湊((合 + 問數)[:6]) - {0}):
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

def _走來(s: str) -> tuple:
    走來 = [('走' if re.search(f"(?i)\\boff$|^{_或('走了')}\\b", x[2]) else '來', '', _值(x[0]), (x[1].lower(),)) for x in re.findall(f"({_數樣}) (?:more |new )?([a-z]+) ((?:get|gets|got) off\\b|{_或('走了')}\\b|{_或('來了')}\\b)", s)]
    有 = {x[2] for x in 走來}
    return tuple((d for d in _動數(s) if d[2] not in 有)) + tuple(走來)

def _別人得到的(s: str, 誰: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    try:
        行 = 接基本行.基本行(s)
    except Exception:
        return False
    人 = {d['號']: d['原字'] for d in 語.取欄(行, '詞') if d['型別'] == '人' and d['原字'][:1].isupper()}
    主 = {r['誰'] for r in 語.取欄(行, '角') if r['角色'] == '主'}
    return bool(主) and 主 <= {*人} and (誰 not in 人.values()) and (not 語.取欄(行, '代'))

def 裡面的走了卻沒算(q, 問, 表, r) -> str:
    from 換成問的單位 import 倍
    from 換成元 import _值多少
    身, 頭, 答 = (_身(q, 問), _問頭(問), _答(r))
    if not 頭 or 答 is None or (not (_有('問現在', 問) or re.search('(?i)\\b(?:in|on|at) the [a-z]+\\?', 問))) or _有('問原來', 問):
        return ''
    全, 漏 = (_全部數(表), 連到(表)[1])
    處 = re.search('(?i)\\b(?:in|on|at) the ([a-z]+(?: (?!now\\b)[a-z]+)?)(?: now)?\\?', 問)
    for s in 身[1:]:
        m = 處 and re.search(f"(?i)({_數樣}) (?:[a-z]+ )*?(?:were|was|are|is) (?:then |later )?{_或('放進去的')} (?:back )?(?:in|into|onto|to) (?:the )?{re.escape(處[1])}\\b", s)
        if m and re.search(f'(?m)^t\\d+ 移[轉動]\\((?!外)[^,]+ -> 外, [^,]+, {_值(m[1])}\\)', _代數(表)) and (答 - _值(m[1]) not in _湊(_其他數(身, _值(m[1]))) - {0}):
            return f'「{m[0]}」是放進去，卻扣掉{_原(r)}：{問[:80]}'
    問字 = {_根(w) for w in re.findall('[a-z]+', 問.lower())}
    if _問一種(問, 頭[-1], 身) or re.search('(?i)\\bthan (?:he|she|they|it) (?:has|have|had) left\\b', 問):
        return ''
    進出 = [_走來(s) for s in 身]
    誰 = _問誰(問)
    for i, s in enumerate(身[1:], 1):
        if 誰 and _別人得到的(s, 誰) and all((_向(x[0]) == '得' for x in 進出[i])):
            continue
        共 = sum((-n if 原形 == '走' or _向(原形) == '失' or 原形 in _字()['從那裡拿'] else n for x in 進出[i:] for 原形, _, n, 後 in x if 原形 in ('走', '來', *_字()['從那裡拿']) or _向(原形)))
        if 共 and 答 - 共 in _湊(_其他數(身[:i])) - {0}:
            continue
        for 原形, 字, n, 後 in 進出[i]:
            if 原形 not in ('走', '來', *_字()['從那裡拿']) and (not _向(原形)) or not 後 or 後[0].startswith('-') or (後[0] in ('more', 'other') and len(後) < 2):
                continue
            種 = [w for w in 後 if w not in ('more', 'other', 'new', 'of', 'the', 'and', 'to', 'from')][:2]
            if 種 and 數詞.單位的字(種[0]):
                continue
            小 = next((k for k in range(len(種), 0, -1) if re.search(f"(?i)({_數樣})(?: of (?:them|which|whom|these|those) (?:are|were|is))? {' '.join(map(re.escape, 種[:k]))}s?\\b", ' '.join(身[:i]))), 0)
            if not 小 and 原形 not in ('走', '來') and (_根(後[0]) != _根(頭[-1])) and _同種(後[0], 頭[-1]):
                種, 小 = ([後[0]], 1)
            if not 小 or {_根(w) for w in 種[:小]} <= 問字 or n in _數們(' '.join(身[:i])) or (倍(種[0], 頭[-1]) is not None):
                continue
            種名 = 種[:小]
            if _根(種名[-1]) == _根(頭[-1]) and 小 == 1:
                continue
            if 頭[-1] == 'money' and _值多少(種名[-1]):
                continue
            if (幣 := _值多少(種名[-1])) and (元 := _值多少(頭[-1])) and (幣 != 元):
                continue
            前文 = ' '.join(身[:i])
            if 0 < n < 1 and 答 in {總 + 份 * n * 號 for 總 in _數們(前文) for 份 in _數們(前文) for 號 in (1, -1) if 份 < 總}:
                continue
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
    if not 處 or 處[1].split()[-1].lower() in _字()['時候'] or re.search('(?i)\\bhow (?:many|much) (?:times )?(?:more|fewer|less)\\b', 問):
        return ''
    用 = 連到(表)[0]
    數 = re.findall(f'\\$? ?({_數樣})(?: [a-z]+){{0,2}} (?:in|on) (?:his|her|the|their) ((?:[a-z]+ )?(?!and\\b|or\\b)[a-z]+)', 文)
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
    if 頭 == ['dollar'] or (頭 and _根(頭[0]) == _根('dollars')):
        首 = _數列(身[0])
        for s in 身[1:] if 首 and _問有幾個(問) and (not _有('問原來', 問)) else ():
            m = re.search(f'(?i)\\b([a-z]+) (?:\\$ ?({_數樣})|({_數樣}) dollars) (?:on|for) (?:an?|the|his|her|some) (?!(?:street|ground|floor|table|desk|sidewalk|road|bed|shelf|counter)\\b)[a-z]+', s)
            if m and _值(m[2] or m[3]) not in 全 and (_向((形 := _原形(m[1]))) != '得') and any((形 == d[0] for d in _動數(s))) and (not re.search('(?i)\\bto $', s[:m.start()])) and (形 not in _字()['放'] + _字()['不是動作'] + _字()['留著'] + ['save']) and (not _有算進(答, 身, _值(m[2] or m[3]))) and (not _沒做的(s)) and (not re.search("(?i)\\b(?:if|not|never|almost|will|wants?|plans?|\\w+n't)\\b", s)):
                return f'「{m[0]}」沒有扣{_原(r)}：{問[:80]}'
    if 頭 and (剩 or re.search('(?i)\\bnow\\b', 問)):
        for 前, s in zip(身, 身[1:]):
            m = re.search(f'(?i)\\b([a-z]+) (twice|{_數樣} times) as (?:many|much)(?= on\\b| in\\b| the\\b| that\\b|\\.?$)', s)
            幾種 = [d for d in _動數(前) if m and d[0] == _原形(m[1])]
            if m and len(幾種) >= 2 and any((_跟著(list(d[3]), 頭[0]) for d in 幾種)) and ((幾倍 := F(數詞.倍數詞.get(m[2].lower()) or _值(m[2].split()[0]))) not in 用) and (答 not in {n - d[2] * (1 + 幾倍) for d in 幾種 if _跟著(list(d[3]), 頭[0]) for n in _數們(文)}):
                return f'「{m[0]}」每一種都要算，{頭[0]} 沒有算到{_原(r)}：{問[:80]}'
    if re.search('(?i)\\bnow\\b', 問) and (首 := _數列(身[0])) and (答 == 首[0][0]):
        for d in (d for s in 身[1:] if not _沒做的(s) for d in _動數(s)):
            if d[0] == 'add' and d[2] in 漏:
                return f"加了 {d[2]} {' '.join(d[3])} 沒有算進去{_原(r)}：{問[:80]}"
    if _有('問一共', 問) or re.search('(?i)\\bnow\\b', 問):
        for m in re.finditer(f'(?i)\\band (?:then )?([a-z]+) ({_數樣}) more(?=[.,]|$)', 文):
            if _值(m[2]) in 漏 and _向(_原形(m[1])) == '得' and (not (答 - _值(m[2]) in ((6,) if 'half a dozen' in 文 else (12,) if 'a dozen' in 文 else ()) or _有算進(答, 身, _值(m[2])))):
                return f'「{m[0]}」沒有加{_原(r)}：{問[:80]}'
    for m in re.finditer(f'(?i)\\b([a-z]+) (twice|half|{_數樣} times) as (?:many|much) [a-z]+ as (?:he|she|it|they|[A-Z][a-z]+)\\b', 文):
        倍 = F(數詞.倍數詞.get(m[2].lower()) or _值(m[2].split()[0]))
        題數 = _數們(文)
        if _向(_原形(m[1])) and 倍 not in 全 and (1 / 倍 not in 全) and (not {倍 * n for n in 題數 | 全 if n} & 全) and (答 in _湊(sorted(題數)[:5])) and (not any((答 - 倍 * n in _都用上(tuple(sorted(題數)[:5])) for n in 題數))):
            return f'「{m[0]}」沒有算進去{_原(r)}：{問[:80]}'
    份們 = [(m[0], F(int(m[1]), int(m[2]))) for s in 身 for m in re.finditer('(?<![\\w./])(\\d+)/([1-9]\\d*)(?= of\\b)', s) if int(m[1]) < int(m[2])]
    if 剩 and len({f for _, f in 份們}) >= 2:
        for 字, f in 份們:
            if f'少 {字}' not in 表 and (not {f, 1 - f} & 全) and (not {f * n for n in _數們(文) if n > 1} & 全) and (答 not in {n * (1 - sum((g for _, g in 份們))) for n in _數們(文) if n > 1}):
                return f'「{字}」那一份沒有扣{_原(r)}：{問[:80]}'
    return ''

def 加收的沒算(q, 問, 表, r) -> str:
    文, 全 = (' '.join(_身(q, 問)), _全部數(表))
    if (答 := _答(r)) is None:
        return ''
    m = re.search(f"(?i)(\\d+(?:\\.\\d+)?)(?:%| percent) (?:[a-z]+ )?{_或('加收')}\\b", 文)
    if m and re.search('(?i)\\b(?:pay|cost|spend|total|bill)\\b', 問) and (not re.search('(?i)\\bbefore\\b|\\bwithout\\b|\\bhow much (?:is|was) the (?:tip|tax)\\b', 問)):
        p = F(m[1]) / 100
        幾成 = sum((F(x) for x in re.findall('(\\d+(?:\\.\\d+)?)(?:%| percent)', 文))) / 100
        題數 = [n for n, *_ in _數列(文)]
        if 答 in {v * (1 + 幾成) for v in 題數 + [a * b for a, b in itertools.combinations(題數, 2)]}:
            return ''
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
    if not {12, n * 12, F(1, 12), 1 / (n * 12)} & 全 and _答(r) != n * 12 and (not _有算進(_答(r), _身(q, 問) + [問], n, n * 12)) and (not any((v and v % (n * 12) == 0 and (v not in _數們(' '.join(_身(q, 問)))) for v in 全))):
        return f'「{m[0]}」沒有換成 {n * 12} 個{_原(r)}：{問[:80]}'
    return ''

def 第二段路沒算(q, 問, 表, r) -> str:
    段 = set(re.findall('(?m)^量 (段\\d+時) = \\?', 表))
    問行 = re.search('(?m)^問 (.+)$', 表)
    數 = _其他數(_身(q, 問))
    if len(數) == 4 and all(數[1::2]) and (_答(r) == 數[0] / 數[1] + 數[2] / 數[3]):
        return ''
    if _有('問一共', 問) and len(段) >= 2 and 問行 and (len({x for x in 段 if x in 問行[1]}) == 1) and (not re.search('(?m)^t\\d+ 加總\\(', 表)):
        return f'有 {len(段)} 段路，只算了一段的時間{_原(r)}：{問[:80]}'
    return ''

def 過了一天(q, 問, 表, r) -> str:
    from 換成問的單位 import 倍
    m = re.search('(?i)\\bhow (?:many|much) ([a-z]+) (?:after|past) (midnight|noon|midday)\\b', 問)
    if m and (答 := _答(r)) is not None and (一天 := 倍('day', m[1])) and (答 >= 一天):
        return f'{答} {m[1]} 超過一天了，沒有換日{_原(r)}：{問[:80]}'
    return ''

def _名們(表: str) -> dict:
    return {k: v.strip() for k, v in re.findall('(?m)^名 (\\S+) = ([^;\\n]+?) ;', 表)}

def _問有幾個(問: str) -> bool:
    return bool(re.search('(?i)\\b(?:now|left|remain|remains|remaining|still|have|has|had|total|altogether|in all)\\b', 問))

def 一串每沒有全部乘(q, 問, 表, r) -> str:
    身, 頭, 答 = (_身(q, 問), _問頭(問), _答(r))
    文 = ' '.join(身)
    if 答 is None or not 答 or re.search('(?i)\\b(?:half|twice|once|double|triple|third|quarter|than|more|less|fewer)\\b|%', q):
        return ''
    數 = [n for n, *_ in _數列(文)]
    if 頭 and len(數) >= 3 and (not re.search('\\d', 問)):
        段 = [(_值(n), 甲.lower(), 乙.lower()) for n, 甲, 乙 in re.findall(f'(?i)({_數樣}) ([a-z]+) (?:per|an?|each|every|in each) ([a-z]+)', 文)] + [(_值(n), 甲.lower(), 乙.lower()) for 乙, n, 甲 in re.findall(f'(?i)\\b(?:each|every) ([a-z]+) (?:has|contains|holds) ({_數樣}) ([a-z]+)', 文)]
        現, 積, 走 = (頭[0], F(1), [])
        while len((對 := [x for x in 段 if x not in 走 and _根(x[1]) == _根(現)])) == 1:
            走.append(對[0])
            積, 現 = (積 * 對[0][0], 對[0][2])
        幾 = [n for n, 字, _ in _數列(文) if 字 and _根(字[0]) == _根(現) and (not any((n == x[0] and x[1] == 字[0] for x in 走)))]
        if len(走) >= 2 and len(幾) == 1 and (len(走) + 1 == len(數)) and (答 != 積 * 幾[0]):
            return f"{'×'.join((str(x[0]) for x in 走))}×{幾[0]} 沒有全部乘{_原(r)}：{問[:80]}"
    m = re.search(f'(?i)\\b(?:an?|each|every|one) ([a-z]+) for (?:\\$ ?{_數樣}|{_數樣} dollars)', 文)
    if m and _有('問一共', 問) and re.search('(?i)\\b(?:profit|earn|make|money|cost|pay|spend|revenue)\\b', 問):
        個 = [d[2] for s in 身 for d in _動數(s) if d[3] and _根(d[3][0]) == _根(m[1].lower()) and _向(d[0])]
        if len(個) == 1 and 個[0] > 1 and (答 in _湊([x for x in 數 if x != 個[0]][:4])):
            return f'只算了一個 {m[1]}，沒有乘 {個[0]}{_原(r)}：{問[:80]}'
    return ''

def 同一種單位分成兩格(q, 問, 表, r) -> str:
    from 換成問的單位 import 倍, 是硬幣
    名, 代 = (_名們(表), _代數(表))
    問行 = re.search('(?m)^問 ([^.\\s@]+)\\.([^.\\s@]+)', 代)
    if 問行 and 問行[2] in 名 and (not 是硬幣(名[問行[2]])):
        誰, 物 = (問行[1], 問行[2])
        列 = re.findall('(?m)^t\\d+ .+$', re.sub('#[^\\n]*', '', 代))
        for 別 in (k for k, v in 名.items() if k != 物 and 倍(v, 名[物]) is not None):
            那格 = [x for x in 列 if re.search(f'(?<![\\w·]){re.escape(別)}(?![\\w·])', x)]
            if any((re.search(f'(?<![\\w·]){re.escape(誰)}(?![\\w·])', x) for x in 那格)) and (not any((re.search(f'(?<![\\w·]){re.escape(物)}(?![\\w·])', x) for x in 那格))):
                if (數 := {_值(n) for x in 那格 for n in re.findall(', (\\d+(?:/\\d+)?)\\)', x)}) and 數 <= 連到(表)[0]:
                    continue
                if (答 := _答(r)) is not None and any((答 in (n * 倍(名[別], 名[物]), n * 倍(名[別], 名[物]) + sum(這格), sum(這格) - n * 倍(名[別], 名[物])) or _有算進(答, _身(q, 問), n, n * 倍(名[別], 名[物])) for 這格 in [[_值(n) for x in 列 if re.search(f'(?<![\\w·]){re.escape(物)}(?![\\w·])', x) for n in re.findall(', (\\d+(?:/\\d+)?)\\)', x)]] for n in 數 if n)):
                    continue
                return f'{名[別]} 和 {名[物]} 是同一種量，表記成兩格，只算了一格{_原(r)}：{問[:80]}'
    for 甲, 乙, 物, 換 in re.findall('(?m)^t\\d+ 比較\\((\\w+), (\\w+), (\\w+), 倍 (\\d+(?:/\\d+)?)\\)', 代):
        前 = re.search(f'(?m)^t\\d+ (?:比較\\([^\\n]*, (\\w+), 倍 {甲}\\)|率\\({甲}, \\w+, (\\w+), [^\\n]+\\))', 代)
        從 = 前 and 名.get(前[1] or 前[2])
        if 換 == '1' and 從 and (物 in 名) and (倍(從, 名[物]) not in (None, 1)) and re.search(f'(?m)^問 {乙}\\s*$', 代) and (not any((_有算進(_答(r), _身(q, 問), n, n * 倍(從, 名[物])) for n in _數們(' '.join(_身(q, 問)))))):
            return f'{從} 當成 {名[物]}，沒有換{_原(r)}：{問[:80]}'
    return ''

@functools.lru_cache(4096)
def _會做出東西(原形: str) -> bool:
    from 詞網帳 import wn
    return any((h.name() in ('make.v.03', 'create_from_raw_material.v.01', 'create_by_mental_act.v.01') for s in wn.synsets(原形, 'v')[:3] for p in s.hypernym_paths() for h in p))

@functools.lru_cache(4096)
def _是作品(物: str) -> bool:
    from 詞網帳 import wn
    return any((h.name() in ('creation.n.02', 'communication.n.02', 'representation.n.02') for s in wn.synsets(物, 'n')[:3] for p in s.hypernym_paths() for h in p))

def 沒多沒少卻當成多了(q, 問, 表, r) -> str:
    身, 頭, 答 = (_身(q, 問), _問頭(問), _答(r))
    if 答 is None or not 頭 or (not _問有幾個(問)) or _有('問原來', 問) or re.search('(?i)\\b(?:did|does|do) (?:[A-Z][a-z]+|he|she|they|it) (?!have\\b|own\\b)[a-z]+ (?:in|al|to)', 問):
        return ''
    代, 數 = (_代數(表), [n for s in 身 for n, *_ in _數列(s)])
    有過 = False
    for s in 身:
        for 原形, 字, n, 後 in _動數(s):
            是它 = _跟著(list(後), 頭[-1])
            if 有過 and 是它 and (原形 in _字()['弄一弄']) and (not re.search('(?i)\\b(?:not|never|without)\\b', s)) and (數.count(n) == 1) and (後[0] not in ('more', 'additional', 'extra', 'new', 'other', 'another')) and (not (_會做出東西(原形) and _是作品(頭[-1]))) and re.search(f'(?m)^t[1-9]\\d* 移[轉動]\\(外 -> [^,]+, [^,]+, {n}\\)', 代) and any((k and 答 - n in _都用上(選) for k in range(len(數)) for 選 in itertools.combinations(sorted(數[:數.index(n)] + 數[數.index(n) + 1:])[:5], k))):
                return f"「{字} {n} {' '.join(後[:2])}」是對手上的做事，沒有多{_原(r)}：{問[:80]}"
            有過 = 有過 or 是它
    if _問一種(問, 頭[0], 身):
        return ''
    for i, s in enumerate(身):
        for m in re.finditer('(?i)\\b([a-z]+) (?:them|these|those)\\b(?! [a-z]+s\\b)', s):
            前 = [x for x in _數列(' '.join(身[max(0, i - 1):i] + [s[:m.start()]]))] if _向(_原形(m[1])) == '失' and _原形(m[1]) not in _字()['放'] else []
            進出 = 前 and all((re.search(f'(?m)^t[1-9]\\d* 移[轉動]\\({式}, [^,]+, {前[-1][0]}\\)', 代) for 式 in ('外 -> [^,]+', '(?!外 ->)[^,]+ -> [^,]+')))
            if 前 and (not (答 == 數[0] and 進出)) and (len(數) == 2) and (前[-1][0] == 數[-1] != 數[0]) and (答 in (數[0], 數[0] + 數[1])) and _跟著(前[-1][1], 頭[-1]) and (數[-1] < 數[0]) and (not re.search("(?i)\\b(?:if|not|never|without|instead|wants?|plans?|will|almost|\\w+n't)\\b", s)) and (not re.search(f"(?i)\\bto {_問誰(問) or '-'}\\b", s[m.end():])):
                return f'「{m[0]}」是賣掉那 {數[-1]} 個，沒有扣{_原(r)}：{問[:80]}'
    return ''

def 沒忘記就是做了(q, 問, 表, r) -> str:
    身, 答, 全 = (_身(q, 問), _答(r), _全部數(表))
    if 答 is None:
        return ''
    不 = "(?i)\\b(?:not|never|\\w+n't) "
    for s in 身:
        m = re.search(f"{不}{_或('忘了')} to ([a-z]+) (?:the |another |an extra )?({_數樣})", s)
        if m and _值(m[2]) not in 全 and _向(_原形(m[1])) and (not _有算進(答, 身, _值(m[2]))):
            return f'「{m[0]}」是有做，沒有算{_原(r)}：{問[:80]}'
        m = re.search(f'{不}([a-z]+) ({_數樣}) of (?:them|these|those|the [a-z]+)\\b', s)
        if m and _向(_原形(m[1])) and re.search('(?i)\\b(?:left|remain|remains|remaining|unsold)\\b', 問) and (答 > _值(m[2])):
            return f'「{m[0]}」，剩的不會比 {m[2]} 多{_原(r)}：{問[:80]}'
    return ''

def _幾種合起來(q, 問, 答) -> list:
    import 基本
    import 螺旋語 as 語
    import 題文正規
    取 = lambda 行, 種: 語.取欄(行, 種)
    *前們, 問行 = [list(基本.讀(x)) for x in 題文正規.切句(q)] or [[]]
    問詞 = {d['號']: d['原形'] for d in 取(問行, '詞')}
    問的 = {問詞.get(d['什麼'], '') for d in 取(問行, '問')}
    for i, 行 in enumerate(前們):
        詞 = {d['號']: d['原形'] for d in 取(行, '詞')}
        合 = [n for n in 取(行, '數') if n['怎麼跟'] == '合起來' and str(答) == n['值']]
        名 = [詞.get(n['跟'], '') for n in 合]
        if len({n['位'] for n in 合}) != 1 or len(問的 & {*名}) != 1 or len({*名} & {*問詞.values()}) > 1:
            continue
        別句 = [(d['怎麼跟'], {x['號']: x['原形'] for x in 取(y, '詞')}.get(d['跟'], '')) for j, y in enumerate(前們) for d in 取(y, '數') if j != i and d['值'] not in ('1', 'each', 'every')]
        if not 別句:
            return 名
    return []

def 問的那種沒說幾個(q, 問, 表, r) -> str:
    答, 頭 = (_答(r), _問頭(問))
    if 答 is None or not 頭:
        return ''
    前文 = q[:m.start()] if (m := re.search('(?i)\\bhow (?:many|much)\\b', q)) else ''
    問後 = 問[m.start():] if (m := re.search('(?i)\\bhow (?:many|much)\\b', 問)) else 問
    名們 = re.findall('(?:\\b(?:in|at|does|do|did|has|have|and|for) )([A-Z][a-z]+(?: [A-Z][a-z]+)*)', 問後)
    if 名們 and 答 in _數們(前文) and (not re.search('(?i)\\b(?:than|as|if|same|both|all|each|every)\\b|\\d', 問後)) and re.search('[A-Z][a-z]+', 前文[1:]) and (not any((re.search(f'\\b{re.escape(x)}\\b', 前文) for x in 名們))) and (not re.search('(?i)\\b(?:each|every|same|all)\\b', 前文)):
        return f"{'、'.join(名們)} 有幾個，題目沒說{_原(r)}：{問[-80:]}"
    文 = ' '.join(_身(q, 問)).lower()
    if not 文:
        return ''
    if ' and ' in 文 and (幾種 := _幾種合起來(q, 問, 答)):
        return f"{'、'.join(幾種)} 合起來 {答}，各有幾個題目沒說{_原(r)}：{問[-80:]}"
    有 = {_根(w) for w in re.findall('[a-z]+', 文)}
    if len(頭) == 2 and _根(頭[1]) not in 有 and (not __import__('補空格').剛說的那幾樣(問, 頭[1])):
        裝 = [w for w in re.findall('\\b(?:full|liters?|gallons?|cups?|ml|milliliters?|ounces?|pounds?|kilograms?|grams?|pints?|quarts?|tons?|bottles?|glass(?:es)?) of ([a-z]+(?: [a-z]+)?)', 文)]
        from 混合的說法 import 是混好的
        if 裝 and (not any((_同種(w, 頭[1]) or _同種(頭[1], w) for x in 裝 for w in x.split()))) and (not (len(裝) > 1 and 是混好的(頭[1], 文))):
            return f'題目只說 {裝[0]}，沒說過 {頭[1]}{_原(r)}：{問[:80]}'
    m = re.search('(?i)\\bhow many ([a-z]+) ([a-z]+)\\b(?=\\?| (?:are|is|were|was|does|do|did|in|on|at)\\b)', 問)
    import 份與整體
    if not m or _根(m[2].lower()) != _根(頭[-1]) or m[1].lower() in 份與整體._詞['名停'] + ['more', 'other', 'total', 'of', 'different', 'new', 'fewer', 'whole', 'extra', 'additional', 'full', 'remaining', 'such']:
        return ''
    樣, 物 = (m[1].lower(), re.escape(m[2].lower()))
    整 = [_值(n) for n in re.findall(f'({_數樣}) {物}\\b', 文)]
    if len(整) != 1 or 答 != 整[0] or re.search('\\bnone\\b', 文) or (re.search(f'\\b(?:all|every|each|only|both)\\b[^.]*\\b{樣}\\b(?! or| and)', 文) and (not re.search(f'\\b{樣} or \\w+|\\w+ or {樣}\\b', 文))):
        return ''
    if re.search(f'\\b{樣} or [a-z]+|[a-z]+ or {樣}\\b', 文) or (_根(樣) not in 有 and _是樣子(樣)):
        return f'{樣} {m[2]} 有幾個沒說，拿全部的 {答} 來答{_原(r)}：{問[:80]}'
    return ''

@functools.lru_cache(4096)
def _是樣子(w: str) -> bool:
    from 詞網帳 import wn
    return bool(wn.synsets(w, 'a')) and (not wn.synsets(w, 'n')[:1]) or (bool(wn.synsets(w, 'a')) and w.endswith('en'))

def 有一份多少沒說(q, 問, 表, r) -> str:
    身, 頭, 答 = (_身(q, 問), _問頭(問), _答(r))
    if 答 is None or not 身:
        return ''
    文 = ' '.join(身)
    數 = [n for n, *_ in _數列(文)]
    if _有('問一共', 問) and 答 in 數:
        for s in 身:
            if (m := re.search('(?i)\\b(?:has|have|had|owns?|owned|got) (?:more|fewer|less) (?:[a-z]+ )?than\\b', s)) and (not re.search('\\d', s)) and (len(數) == 1):
                return f'「{s[:60]}」沒說幾個{_原(r)}：{問[:80]}'
    if not 頭:
        return ''
    if len(數) == 1 and 答 == 數[0] and _有('問一共', 問) and (m := re.match(f'(?i)\\W*(?:then,? |later,? |also,? )?({_數樣}) more ([a-z]+)(?![^.]*\\bthan\\b)', 文)) and _同種(m[2], 頭[-1]):
        return f'「{m[0].strip()}」以前有幾個沒說{_原(r)}：{問[:80]}'
    if re.search('(?i)\\b(?:now|left|remain|remains|remaining|still)\\b', 問) and (not _有('問原來', 問)):
        for i, s in enumerate(身):
            m = re.search(f'(?i)\\b([a-z]+) ({re.escape(頭[-1])})(?=,? and [a-z]+ {_數樣}|\\.?$)', s)
            if m and i and (_向((形 := _原形(m[1]))) or 形 in _字()['從那裡拿']) and (not re.search("(?i)\\b(?:if|not|never|wants?|plans?|will|likes?|loves?|to|\\w+n't)\\b", s[:m.end()])) and (not re.search(f'(?i)(?:{_數樣}|\\b(?:the|his|her|their|all|these|those)) {m[1]}$', s[:m.end(1)])) and (not any((_原形(d[1]) == 形 for x in 身 for d in _動數(x)))) and _數列(' '.join(身[:i])):
                return f'「{m[0]}」沒說幾個{_原(r)}：{問[:80]}'
    積 = functools.reduce(lambda a, b: a * b, 數, F(1))
    if re.search('(?i)\\bleft\\b', 問) and len(數) == 2 and (答 == 積) and re.search('(?i)\\b(?:each|every|per)\\b', 文) and (not any((_向(_原形(w)) == '失' for w in set(re.findall('[a-z]+', 文))))) and (not re.search('(?i)\\b(?:after|to)\\b', 問)):
        return f'問剩幾個，題目沒說拿走多少{_原(r)}：{問[:80]}'
    return ''

def 公升的蛋(q, 問, 表, r) -> str:
    頭, 文 = (_問頭(問), ' '.join(_身(q, 問)))
    if len(頭) != 1 or _答(r) is None or (not re.search('(?i)\\bhow many\\b', 問)):
        return ''
    import 文法部件
    from 換成問的單位 import _單位
    if _單位(頭[0]):
        return ''
    代 = _代數(表)
    for n, 單, 物 in re.findall(f'(?i)({_數樣}) ([a-z]+) of (?:the |his |her )?([a-z]+)', 文):
        u = _單位(單)
        if u and u.dim != '個數' and ('貨幣' not in u.dim) and ('容器' not in 文法部件.型別(單)) and (_根(物) == _根(頭[0])) and re.search(f'(?m)^t\\d+ (?:量|移轉|移動)\\([^\\n]*, {_值(n)}\\)', 代):
            return f'{n} {單} 不是 {n} 個 {物}{_原(r)}：{問[:80]}'
    return ''

def 一個比全部多(q, 問, 表, r) -> str:
    身, 答, 問人 = (_身(q, 問), _答(r), _問誰(問))
    if 答 is None:
        return ''
    文 = ' '.join(身)
    m = re.search(f'(?<![Bb]oth )\\b(?<!, )((?:[A-Z][a-z]+, )*(?!Both )[A-Z][a-z]+,? and [A-Z][a-z]+) (?:have |had )?(?:together )?(?!(?:are|were|is|was|both) )[a-z]+ (?:a total of )?\\$? ?({_數樣})(?! (?:[a-z]+ )?each\\b)', 文)
    if m and 問人 and re.search(f'\\b{問人}\\b', m[1]) and (答 > _值(m[2])) and (not re.search('(?i)\\b(?:each|every|more|after|before|now)\\b', 文 + 問)) and (not re.search(f"\\b(?:{'|'.join(re.findall('[A-Z][a-z]+', m[1]))})\\b[^.]*\\b(?:then|later)\\b", 文)):
        return f'「{m[0]}」，{問人} 一個人不會有 {答}{_原(r)}：{問[:80]}'
    from 換成問的單位 import 倍
    頭 = _問頭(問)
    m = re.search(f"(?i)^(?:an?|the|his|her|their|[a-z]+'s) (?:[a-z]+ ){{0,3}}?([a-z]+) (?:can hold|holds?|has a capacity of|can contain) (?:up to |at most )?({_數樣}) ([a-z]+)", 身[0]) if 身 else None
    if m and 頭 and (倍(m[3], 頭[0]) == 1 or (_根(m[3]) == _根(頭[0]) and re.search('(?i)\\bcan (?:hold|contain)\\b|\\bcapacity\\b', m[0]))) and re.search(f'(?i)\\b{re.escape(m[1])}\\b', 問) and (答 > _值(m[2])) and (not re.search(f'(?i)\\b(?:each|every)\\b|{_數樣} {re.escape(m[1])}s', 文)):
        return f'「{m[0]}」，裡面不會有 {答}{_原(r)}：{問[:80]}'
    人 = [v for v in _名們(表).values() if re.fullmatch('[A-Za-z]+(?: [A-Za-z]+)?', v)]
    if (_有('問一共', 問) or re.search('\\bthey\\b', 問)) and 答 in (題數 := _數們(文)) | {a * b for a in 題數 for b in 題數 | {F(2), F(1, 2)}} and (雙 := next(((a, b) for a in 人 for b in 人 if b.lower().startswith(a.lower() + ' ') and re.search(f'\\b{a.title()} {b.split()[1].title()}\\b', 文)), None)):
        return f'{雙[1]} 和 {雙[0]} 是同一個人，表當成兩個{_原(r)}：{問[:80]}'
    return ''

def 剩下的那批算錯(q, 問, 表, r) -> str:
    身 = _身(q, 問)
    文 = ' '.join(身)
    m = re.search(f'(?i)\\bthe (?:rest|remaining(?: ones)?|others?)\\b((?: (?!for\\b)[a-z]+){{0,5}}) (?:for|at) (?:\\$ ?)?({_數樣})', 文)
    if m and _答(r) is not None:
        前文 = 文[:m.start()]
        個 = [n for n, 字, 位 in _數列(前文) if not (字 and 字[0] in ('dollar', 'dollars', 'cents')) and (not re.search('\\$ ?$', 前文[:位]))]
        動過 = re.search('(?i)\\d+(?:/\\d+|%| percent)|\\b(?:half|third|quarter|some|broke|spoiled|except)\\b', 前文) or any((_向(_原形(w)) == '失' for w in re.findall('[a-z]+', 前文)))
        if len(個) == 1 and (not 動過):
            return f'「{m[0].strip()[:50]}」是哪些沒說{_原(r)}：{問[:80]}'
        差錢, 單 = ((個[0] - 個[1]) * _值(m[2]) if len(個) == 2 else 0, [n for n, 字, 位 in _數列(前文) if n not in 個] + [0])
        if len(個) == 2 and 個[0] - 個[1] not in (個[1], 0) and (_答(r) not in {差錢 + 個[1] * x - 個[0] * y for x in 單 for y in 單}) and re.search(f'(?m)^t\\d+ 率\\([^,]+, {個[1]}, [^,]+, {_值(m[2])}\\)', _代數(表)):
            return f'「{m[0].strip()[:50]}」是 {個[0]}-{個[1]} 個，表用 {個[1]} 個{_原(r)}：{問[:80]}'
    m = re.search(f"(?i)\\d+(?:%| percent) of (?:the|his|her|its) ({_或('別的費用')}) (?:cost|price|fee|charge)s?\\b", 文)
    if m and len(re.findall(f'(?i)\\b{m[1]}\\b', 文)) == 1 and (_答(r) is not None):
        return f'「{m[0]}」，{m[1]} 多少沒說{_原(r)}：{問[:80]}'
    return ''

def 那幾個不能照算(q, 問, 表, r) -> str:
    身, 答 = (_身(q, 問), _答(r))
    if 答 is None:
        return ''
    文 = ' '.join(身)
    m = re.search(f'(?i)({_數樣}) (?:[a-z]+ )?(?:(?:are|were|is|was|have to|had to|must) )?(?:stand|standing)\\b', 文)
    人 = re.search(f'(?i)(?<!more )\\b({_數樣}) (?:people|passengers?|students|children|riders|persons|adults) (?:are|were) (?:already |now )?(?:in|on|aboard|inside)\\b|\\bcarr(?:ies|ied|ying) ({_數樣})\\b', 文)
    if m and 人 and re.search('(?i)\\b(?:seats?|chairs?)\\b.*\\b(?:empty|free|available|unoccupied|vacant|open)\\b|\\b(?:empty|free|available|unoccupied|vacant|open) (?:seats?|chairs?)\\b', 問):
        車, 站 = (_值(人[1] or 人[2]), _值(m[1]))
        if any((答 == n - 車 for n in _數們(文))) and 站:
            return f'「{m[0]}」沒占座位，沒有扣掉{_原(r)}：{問[:80]}'
    m = re.search(f'(?i)({_數樣}) [a-z]+ of ([a-z]+) (?:is|are|was|were) (?:then )?(?:added|poured)\\b', 文)
    頭 = _問頭(問) or [w.lower() for w in re.findall('(?i)\\bhow much ([a-z]+)', 問)]
    成 = m and re.search('(?i)(\\d+)(?:%| percent) ([a-z]+)', 文[:m.start()])
    if 成 and any((_根(h) == _根(m[2]) for h in re.findall('[a-z]+', 問.lower()))) and (_根(成[2]) != _根(m[2])) and (答 == _值(m[1])) and (0 < int(成[1]) < 100) and (not re.search('(?i)\\badded\\b', 問)):
        return f'本來就有的 {m[2]} 沒有算{_原(r)}：{問[:80]}'
    if re.search('(?i)\\bspeed\\b|\\bhow fast\\b', 問):
        from 換成問的單位 import _單位
        類 = {'時間': set(), '長度': set()}
        動們 = [d for s in 身 for d in _動數(s) if d[3] and (u := _單位(d[3][0]))]
        for d in 動們:
            for k in 類:
                if _單位(d[3][0]).dim.startswith(k):
                    類[k].add(d[0])
        if len(動們) == 2 and 類['時間'] and 類['長度'] and (not 類['時間'] & 類['長度']) and all((_走法(x) for v in 類.values() for x in v)):
            return f"時間是 {'、'.join(類['時間'])} 的，距離是 {'、'.join(類['長度'])} 的，不是同一段{_原(r)}：{問[:80]}"
    import 答案規格
    m = re.search('(?i)\\bnearest ([a-z]+(?: number)?)\\b', q)
    位 = 答案規格._讀位(m[1]) if m else None
    if 位 is not None and 答案規格.開() and ((答案規格.規格(None, q)['取捨'] or {}).get('來源') == '明示'):
        return ''
    if 位 is not None and (答 * F(10) ** 位).denominator != 1:
        return f'「{m[0]}」沒有照著取{_原(r)}：{問[:80]}'
    return ''

@functools.lru_cache(4096)
def _走法(原形: str) -> bool:
    from 詞網帳 import wn
    return any((h.name() == 'travel.v.01' for s in wn.synsets(原形, 'v')[:3] for p in s.hypernym_paths() for h in p))

def 給他的也是他得到(q, 問, 表, r) -> str:
    身, 頭, 答 = (_身(q, 問), _問頭(問), _答(r))
    問得 = re.search(f"\\b(?:does|do|did|has|have|will) ([A-Z][a-z]+) (?:now |then )?{_或('收到的')}\\b", 問)
    if not 問得 or not 頭 or 答 is None or re.search('(?i)\\bfrom\\b', 問):
        return ''
    人, 有事, 用, 前 = (問得[1], re.search('(?m)^t\\d+ ', 表), 連到(表)[0], '')
    for s in 身:
        m = re.search(f'\\b(?!{人}\\b)(?:[A-Z][a-z]+|He|She|They|[a-z]+) (?:then |later |also )?{_給()} (?:({人}|him|her|them) (?:another |an extra )?\\$? ?({_數樣})((?: [a-z]+){{0,3}})|(?:another )?\\$? ?({_數樣})((?: [a-z]+){{0,3}}?) to {人}\\b)', s)
        if m and _跟著((m[3] or m[5] or '').split(), 頭[-1]) and (m[1] in (None, 人) or (re.match(f'{人}\\b', 前) and 人 not in s)):
            n = _值(m[2] or m[4])
            if _有算進(答, 身, n) or (re.search('(?i)\\beach\\b', s) and 答 > n and (答 % n == 0)):
                continue
            if n not in 用 if 有事 else 答 != n and 答 in _數們(' '.join(身)):
                return f'「{m[0]}」也是 {人} 得到的，沒有加{_原(r)}：{問[:80]}'
        前 = s
    return ''

def 說了不平均卻平分(q, 問, 表, r) -> str:
    文, 答 = (' '.join(_身(q, 問)), _答(r))
    m = re.search(f"(?i)\\b{_或('不平均')}\\b", q)
    if not m or 答 is None or (not re.search('(?i)\\b(?:each|every|per|apiece|one)\\b', 問)) or (答 not in {a / b for a in _數們(文) for b in _數們(文) if b}):
        return ''
    return f'「{m[0]}」，卻平均分{_原(r)}：{問[:80]}'

def 只說了其中一個(q, 問, 表, r) -> str:
    身, 答 = (_身(q, 問), _答(r))
    for s in 身 if 答 is not None and (not re.search('(?i)\\b(?:each|every|same|identical|equal|equally|other|others|another|rest)\\b', ' '.join(身))) else []:
        幾 = re.search(f'(?i)\\bone of (?:the|his|her|their|its|these|those) ({_數樣}) ([a-z]+) (?:has|have|had|contains?|contained|holds?|held) (?:only )?({_數樣})\\b', s)
        if 幾 and (問幾 := re.search(f'(?i)\\b(?:all|the|these|those|all the) ({_數樣}) {幾[2]}\\b', 問)) and (_值(問幾[1]) == _值(幾[1])) and (答 in (_值(幾[3]), _值(幾[1]) * _值(幾[3]))):
            return f'「{幾[0]}」只說了一個，別的有幾個沒說{_原(r)}：{問[:80]}'
    if 答 is None or re.search(f'(?i){_數樣}|\\b(?:each|every|per)\\b', 問) or re.search('(?i)\\b(?:each|every|per|same|all|apiece|identical|equal|equally|other|others|another|rest)\\b', ' '.join(身)):
        return ''
    for i, s in enumerate(身):
        幾 = re.search(f'(?i)\\bone of (?:the|his|her|their|its|these|those) ({_數樣}) ([a-z]+) (?:has|have|had|contains?|contained|holds?|held) (?:only )?({_數樣})\\b', s)
        if 幾 and _有('問一共', 問) and (答 in (_值(幾[3]), _值(幾[1]) * _值(幾[3]))):
            return f'「{幾[0]}」只說了一個，別的有幾個沒說{_原(r)}：{問[:80]}'
        m = re.search(f'(?i)(?:^|\\band |, )(?:(one) ([a-z]+)|(?:only )?(?:one of|the [a-z]+ one of) (?:the|his|her|their|its|these|those) ([a-z]+)) (?:has|have|had|contains?|contained) (?:only )?({_數樣}) ([a-z]+)', s)
        if not m:
            continue
        包 = (m[2] or m[3]).lower()
        前 = [n for n, 字, _ in _數列(' '.join(身[:i])) if 字 and _根(字[0]) == _根(包)]
        if len(前) == 1 and 前[0] > 1 and (答 == 前[0] * _值(m[4])):
            return f"「{m[0].strip(' ,')}」只說了一個，卻當成 {前[0]} 個都一樣{_原(r)}：{問[:80]}"
    return ''

def 變幾倍沒算(q, 問, 表, r) -> str:
    身, 頭, 答, 問人 = (_身(q, 問), _問頭(問), _答(r), _問誰(問))
    if 答 is None or not 頭 or (not _問有幾個(問)) or _有('問原來', 問) or re.search('(?i)\\bbefore\\b', 問):
        return ''
    代, 全 = (re.sub('#[^\\n]*', '', 表) if re.search('(?m)^t\\d+ ', 表) else 表, _全部數(表))
    物 = '(?:' + '|'.join(sorted({re.escape(頭[-1]), _根(頭[-1]) + '[a-z]*'} | ({'money'} if 頭[-1] in ('dollar', 'dollars', 'money') else set()))) + ')'
    變, 共乘 = (f"(?i)\\b({'|'.join(_字()['變幾倍'])})\\b", F(1))
    for w in re.findall(變, ' '.join(身)):
        共乘 *= _字()['變幾倍'][w.lower()]
    for s in 身:
        for m in re.finditer(變, s):
            倍 = _字()['變幾倍'][m[1].lower()]
            if 倍 in 全 or _有算進(答, 身, 共乘) or re.search(f'取分\\(外 -> [^,]+, [^,]+, {倍 - 1}\\)|倍 {倍}\\)', 代) or re.search("(?i)\\b(?:if|not|never|will|would|wants?|wanted|plans?|almost|to|\\w+n't)\\b", s[:m.start()].split(',')[-1]):
                continue
            後, 前 = (s[m.end():], s[:m.start()])
            做 = re.match(f'(?i) (?:them\\b|what (?:he|she|it|they) |(?:his|her|its|their|the) (?:(?!score)[a-z]+ ){{0,3}}?{物}\\b)', 後)
            自己變 = not 做 and re.match('(?i) *(?:[.,]|$|and\\b|over\\b|in\\b)', 後 or '.') and re.search(f'(?i)\\b{物}\\b', 前)
            主 = re.search('([A-Za-z]+) (?:then |later |also )?$', 前)
            別人 = [w for w in re.findall('\\b[A-Z][a-z]+\\b', 前 + 後) if w not in ('Then', 'He', 'She', 'It', 'They', 'Later', 'After', 'The', 'Next', 'Finally', 問人)]
            if (自己變 or (做 and 主 and (主[1].lower() in ('he', 'she', 'it', 'they', 'and', 'then', (問人 or '').lower())))) and (not (問人 and 別人)):
                return f'「{(前[-30:] + m[0] + 後[:20]).strip()}」沒有乘 {倍}{_原(r)}：{問[:80]}'
    return ''

@functools.lru_cache(4096)
def _做出來的(原形: str, 物: str) -> bool:
    from 詞網帳 import wn
    有上位 = lambda 們, 名: any((h.name() in 名 for s in 們 for p in s.hypernym_paths() for h in p))
    做 = ('make.v.03', 'create_from_raw_material.v.01', 'create_by_mental_act.v.01')
    return _會做出東西(原形) and (_是作品(物) or (有上位(wn.synsets(原形, 'v')[:1], 做) and 有上位(wn.synsets(物, 'n')[:1], ('artifact.n.01',))))

def 做出來的沒有加(q, 問, 表, r) -> str:
    身, 頭, 答, 問人 = (_身(q, 問), _問頭(問), _答(r), _問誰(問))
    if 答 is None or not 頭 or (not re.search('(?i)\\b(?:now|have|has)\\b', 問)) or _有('問原來', 問):
        return ''
    全, 有過 = (_全部數(表), False)
    for s in 身:
        for 原形, 字, n, 後 in _動數(s):
            是它 = _跟著(list(後), 頭[-1])
            if 有過 and 是它 and (n not in 全) and (not _有算進(答, 身, n)) and (not ('more' in 後 and ' than ' in s and ((答 - n) / 2 in _湊([x for x, *_ in _數列(' '.join(身)) if x != n])))) and _做出來的(原形, 頭[-1]) and re.search(f"\\b(?:He|She|They|It|and|then|{問人 or '-'}) (?:then |also |later )?{字}\\b", s) and (not re.search("(?i)\\b(?:if|not|never|will|wants?|wanted|plans?|almost|for|\\w+n't)\\b", s)):
                return f"「{字} {n} {' '.join(後[:1])}」是做出來的，沒有加{_原(r)}：{問[:80]}"
            有過 = 有過 or 是它
    return ''

def 盒子裡的當成他的(q, 問, 表, r) -> str:
    身, 頭, 答 = (_身(q, 問), _問頭(問), _答(r))
    m = re.search('\\b(?:does|do|did) ([A-Z][a-z]+|he|she) (?:still |now )?have\\b', 問)
    if not 身 or not 頭 or 答 is None or (not m) or re.search('(?i)\\b(?:left|remain|remaining|in|before)\\b', 問):
        return ''
    前 = _數列(身[0])
    if len(前) != 1 or not _跟著(前[0][1], 頭[-1]) or re.search('\\b[A-Z][a-z]+\\b', 身[0][1:]) or (not re.match('(?:An?|The|There (?:is|are|was|were)) ', 身[0])) or (not (有 := re.search('(?i)^(?:an?|the) ([a-z ]+?) (?:has|have|had|holds?|held|contains?|contained)\\b|\\bin (?:an?|the) ([a-z ]+?)\\W*$', 身[0]))) or _是活的或團體((有[1] or 有[2]).split()[-1]):
        return ''
    後文 = ' '.join(身[1:])
    動 = [d for s in 身[1:] for d in _動數(s)]
    if not 動 or not all((d[0] in _字()['吃掉'] for d in 動)) or re.search('(?i)\\b(?:his|her|hers|had|has|have|buys?|bought|takes?|took|gets?|got|owns?|owned)\\b', 後文):
        return ''
    if 答 in {前[0][0] - x for x in _湊([d[2] for d in 動][:5])}:
        return f'「{身[0][:50]}」是盒子裡的，不是 {m[1]} 的{_原(r)}：{問[:80]}'
    return ''

def _是活的或團體(字: str) -> bool:
    from 詞網帳 import wn
    們 = wn.synsets(_根(字), 'n')[:1] or wn.synsets(字, 'n')[:1]
    return any((h.name() in ('person.n.01', 'animal.n.01', 'social_group.n.01') for s in 們 for p in s.hypernym_paths() for h in p))

def 滿和空沒照說的算(q, 問, 表, r) -> str:
    文, 答 = (' '.join(_身(q, 問)), _答(r))
    份 = f"(?:(half)|(\\d+)/(\\d+)|(\\d+)[ -]({'|'.join(數詞.分母值)})s?|([a-z]+)[ -]({'|'.join(數詞.分母值)})s?|({_數樣})(?:%| percent))"
    m = re.search(f"(?i)\\b(?:({_或('不是剛好')}) )?(?:an? )?{份} (full|empty)\\b", 文)
    if 答 is None or not m or (not re.search('(?i)\\bhow (?:many|much)\\b', 問)) or re.search(f"(?i)\\b(?:least|most|minimum|maximum|{_或('不是剛好')})\\b", 問):
        return ''
    母 = 數詞.分母值
    f = F(1, 2) if m[2] else F(int(m[3]), int(m[4])) if m[3] and int(m[4]) else F(int(m[5]), 母[m[6].lower()]) if m[5] else F(數詞.個.get(m[7].lower(), 1), 母[m[8].lower()]) if m[7] else _值(m[9]) / 100 if m[9] else None
    數 = [n for n, 字, 位 in _數列(文[:m.start()])]
    if f is None or not 0 < f < 1 or (not 數):
        return ''
    if m[1]:
        if any((答 in (n * f, n - n * f) for n in 數)):
            return f'「{m[0]}」不是剛好，不知道有幾個{_原(r)}：{問[:80]}'
        return ''
    if m[10].lower() == 'full':
        return ''
    空, 餘 = (bool(re.search('(?i)\\b(?:empty|vacant|available|open|unoccupied|free|more)\\b', 問)), _湊(_其他數([文[:m.start()] + 文[m.end():]], 數[-1])))
    對 = 數[-1] * (f if 空 else 1 - f)
    if 答 - 對 not in 餘 and any((字 and _問頭(問) and _跟著(字, _問頭(問)[-1]) for _, 字, _ in _數列(文[:m.start()]))) or (re.search('(?i)\\bseats?\\b', 問) and 對.denominator != 1):
        return f"「{m[0]}」，{('空的' if 空 else '不空的')}不是 {答}{_原(r)}：{問[:80]}"
    return ''

def _問誰做(問: str, 動們) -> tuple:
    m = re.search(f"(?i)\\b(?:does|did|do) ((?:[a-z']+ ){{1,3}}?)({'|'.join(動們)})\\b([^?]*)", 問)
    return (m[2].lower(), m[1].strip().lower(), m[3].strip().lower()) if m else ('', '', '')

def _詞根們(身: list) -> set:
    return {x for w in re.findall('[a-z]+', ' '.join(身).lower()) for x in (w, _根(w))}

def 給的人沒提過(q, 問, 表, r) -> str:
    身, 答, 後 = (_身(q, 問), _答(r), _問誰做(問, _字()['給別人'])[2])
    m = re.match("(?:to |for )?(?:his|her|their|its) (?:own )?([a-z]+)(?: ([a-z]+))?\\b(?!')", 後)
    誰 = m and next((w for w in (m[2], m[1]) if w and (_是活的或團體(_根(w)) or _是一群人(w))), '')
    if 答 is not None and 誰 and (not any((w == _根(誰) or w in _同義人(_根(誰)) or _根(誰) in _同義人(w) for w in _詞根們(身)))):
        return f'{後[:30]} 題目沒提過{_原(r)}：{問[:80]}'
    return ''

@functools.lru_cache(4096)
def _是一群人(w: str) -> bool:
    from 詞網帳 import wn
    return any((h.name() == 'social_group.n.01' for s in wn.synsets(w, 'n')[:1] for p in s.hypernym_paths() for h in p))

@functools.lru_cache(4096)
def _同義人(w: str) -> frozenset:
    from 詞網帳 import wn
    義 = wn.synsets(w, 'n')[:2]
    return frozenset((n.lower() for s in 義 + [h for s in 義 for h in s.hypernyms()] for n in s.lemma_names()))

def 賺來的當成付出去(q, 問, 表, r) -> str:
    import 詞形
    from 基本 import 查
    身, 答, (原, 主, _) = (_身(q, 問), _答(r), _問誰做(問, _字()['付錢']))
    if not 答 or not 原:
        return ''
    代, 進 = (('he', 'she', 'it', 'they'), [])
    for s in 身:
        動 = {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', s.lower())}
        if 動 & set(_字()['付錢']) or any((w in 查.動作是('買') for w in 動)):
            return ''
        if any((w in 查.動作是('賣') for w in 動)):
            頭 = {_根(w) for w in re.findall('[a-z]+', s.lower())[:3]}
            if 主 not in 代 and (not 頭 & {*代, *(_根(w) for w in 主.split() if w != 'the')}):
                return ''
            進 += [_值(m[1]) * _值(m[2]) for m in re.finditer(f'({_數樣}) (?:[a-z]+ ){{1,4}}?(?:for|at) \\$? ?({_數樣})(?: dollars?)? (?:each|apiece|per|an?)\\b', s)]
    if 進 and 答 in {x for x in _湊(進[:5]) if x > 0}:
        return f'{答} 是賣東西收到的，不是 {原} 出去的{_原(r)}：{問[:80]}'
    return ''

@functools.lru_cache(None)
def _那天() -> frozenset:
    from 讀者寫行 import 字表
    return frozenset((d for 排 in 字表()['先後的日子'] for d in 排 if d.isascii()))

def _是一句話(主: str, 動: str) -> bool:
    import 詞形
    from 讀者寫行 import 字表
    return bool(主) and bool(詞形.動詞原形(動)) and (主 in 字表()['代名詞'] or (詞形.幹(主) or 主) != 主)

def _問前後(問: str) -> tuple:
    事 = '(before|after) (?!(?:this|that|these|those|all|both)\\b)(?:(the|his|her|their|its|an?) )?(?:([a-z]+) )??([a-z]+)'
    m = re.search(f'(?i)\\b{事}\\s*[?.]\\s*$', 問) or re.match(f'(?i){事}, how\\b', 問)
    return (m[1].lower(), m[4].lower(), (m[2] or '').lower()) if m and (not _是一句話((m[3] or '').lower(), m[4].lower())) else ('', '', '')

def 前後答成別的(q, 問, 表, r) -> str:
    from 看表 import _比較早
    身, 頭, 答, (邊, 點, _) = (_身(q, 問), _問頭(問), _答(r), _問前後(問))
    文 = ' '.join(身)
    if 答 is None or not 邊 or (not 頭) or (not re.search('(?i)\\b(?:did|does|do|was|were)\\b', 問)) or re.search('(?i)\\b(?:have|has|had|left|remain|there|own|in|more|fewer|less|than|if)\\b', 問) or _有('跟別的比', 文) or _有('只問一個', 文) or re.search('(?i)\\bboth\\b', 文):
        return ''
    裡, 外 = ([], [])
    for s in 身:
        數 = [(n, 位) for n, 字, 位 in _數列(s) if _跟著(字, 頭[-1]) or not 字 or 字[0] in ('before', 'after', 'on', 'in', 'at', 'and')]
        時 = [(m.start(), (m[1] or '').lower(), m[2].lower()) for m in re.finditer('(?i)\\b(?:(before|after) (?:(?:the|his|her|their) )?)?([a-z]+)\\b', s) if m[2].lower() == 點 or m[2].lower() in _那天()]
        for i, (n, 位) in enumerate(數):
            下 = 數[i + 1][1] if i + 1 < len(數) else len(s)
            那 = next((t for t in 時 if 位 < t[0] < 下), None) or next((t for t in reversed(時) if t[0] < 位), None)
            if not 那 or (那[2] != 點 and (那[1] or not (_比較早(那[2], 點) or _比較早(點, 那[2])))):
                return ''
            是 = 那[1] == 邊 if 那[2] == 點 else _比較早(那[2], 點) if 邊 == 'before' else _比較早(點, 那[2])
            (裡 if 是 else 外).append(n)
    if 外 and 答 != sum(裡) and (答 in {sum(c) for k in range(1, len(裡 + 外) + 1) for c in itertools.combinations((裡 + 外)[:8], k)}):
        return f"問 {邊} {點}，那一邊{('是 ' + str(sum(裡)) if 裡 else '沒有說')}，不是 {答}{_原(r)}：{問[:80]}"
    return ''

@functools.lru_cache(4096)
def _是一件事(名: str, 光: bool) -> bool:
    from 詞網帳 import wn
    要 = {'event.n.01', 'meal.n.01', 'physical_phenomenon.n.01'} | ({'institution.n.01', 'gathering.n.01'} if 光 else set())
    return any((h.name() in 要 for s in wn.synsets(名, 'n')[:4] for p in s.hypernym_paths() for h in p))

@functools.lru_cache(4096)
def _事的動作(名: str) -> frozenset:
    from 詞網帳 import wn
    義 = wn.synsets(名, 'n')[:6]
    出 = {x.name().lower() for s in 義 + [h for s in 義 for h in s.hypernyms()] for l in s.lemmas() for x in l.derivationally_related_forms() if x.synset().pos() == 'v'}
    return frozenset(出 | {n.lower() for w in 出 for s in wn.synsets(w, 'v')[:2] for n in s.lemma_names()})

@functools.lru_cache(None)
def _名詞事件() -> dict:
    return json.loads((Path(__file__).parent / '前後帳.json').read_text(encoding='utf-8'))['名詞事件']

def 沒提過的事以後(q, 問, 表, r) -> str:
    import 詞形
    身, 答, (邊, 點, 冠) = (_身(q, 問), _答(r), _問前後(問))
    if 答 is None or not 邊 or 點 in _那天() or (not _是一件事(點, not 冠)):
        return ''
    提過 = _詞根們(身)
    動 = {詞形.動詞原形(w) or w for w in 提過}
    if any((w == _根(點) or w.startswith(點) for w in 提過)) or 點 in _名詞事件() or _事的動作(點) & 動 or (冠 and _有('吃的事', 點) and 動 & set(_字()['吃掉'])):
        return ''
    import 漲跌讀者
    for 向 in ('漲', '跌'):
        字 = 漲跌讀者._表()[向]
        if ({點} | _事的動作(點)) & set(字) and any((set(x.split()) <= 動 | 提過 | set(' '.join(身).lower().split()) for x in 字)):
            return ''
    from 概念.價錢 import 向 as 價向
    點向 = 價向(點) or 價向(詞形.幹(點) or 點)
    if 點向 and any((價向(w) == 點向 for w in 提過)):
        return ''
    return f'{邊} {點} 是哪件事，題目沒提過{_原(r)}：{問[:80]}'

def 大小拿去除(q, 問, 表, r) -> str:
    身, 答 = (_身(q, 問), _答(r))
    for m in re.finditer(f'(?i)\\b(?:an?|one|each|every) ({_數樣})[ -]([a-z]+)(?:[ -]([a-z]+))?(?: of (?:[a-z]+ )?[a-z]+)? (?:costs?|weighs?|is|was|(?:sells|sold) for|takes|uses|needs|has|holds) \\$? ?({_數樣})', ' '.join(身)) if 答 else ():
        大小, 物, 價 = (_值(m[1]), (m[3] or m[2]).lower(), _值(m[4]))
        if 大小 == 1 or _根(物) != 物 or (m[3] and re.search(f'(?i)\\b{m[2]}s?\\b', 問)):
            continue
        for n in {n for 句 in (問, *身) for n, 字, _ in _數列(句) if 字 and _根(字[0]) == 物 and (n > 0)}:
            if 答 == n * 價 / 大小 and 答 != n * 價:
                return f'「{m[0][:40]}」的 {m[1]} {m[2]} 是大小，不是幾個，不能拿去除{_原(r)}：{問[:80]}'
    return ''

@functools.lru_cache(4096)
def _是活的(w: str) -> bool:
    from 詞網帳 import wn
    return any((h.name() in ('person.n.01', 'animal.n.01') for s in wn.synsets(w, 'n')[:1] for p in s.hypernym_paths() for h in p))

def 姊妹的當成他的(q, 問, 表, r) -> str:
    身, 頭, 答 = (_身(q, 問), _問頭(問), _答(r))
    問主 = re.search('(?i)\\b(?:does|do|did) ([a-z ]+?) (?:now |still )?(?:have|own)\\b', 問)
    if 答 is None or not 頭 or (not 問主):
        return ''
    for i, s in enumerate(身):
        m = re.search(f'(?i)\\b(?:an?|each|every|one)(?: of (?:the|his|her|their|these|those))? ([a-z]+) (?:has|have|had|owns?|owned) ({_數樣}) ((?:[a-z]+ ){{0,2}}[a-z]+)', s)
        if not m or not _是活的(_根(m[1].lower())) or (not _跟著(m[3].lower().split(), 頭[-1])) or {_根(w) for w in 問主[1].lower().split()} & {_根(m[1].lower()), 'they'}:
            continue
        幾 = [n for n, 字, _ in _數列(' '.join(身[:i])) if _跟著(字, m[1].lower())]
        他 = _其他數(身, 幾[0], _值(m[2])) if len(幾) == 1 else []
        if len(幾) == 1 and 答 not in 他 and (答 - 幾[0] * _值(m[2]) in _湊(他)):
            return f'「{m[0][:40]}」是 {m[1]} 的，不是 {問主[1]} 的{_原(r)}：{問[:80]}'
    return ''

def 還能裝的比裝得下的多(q, 問, 表, r) -> str:
    身, 答 = (_身(q, 問), _答(r))
    if 答 is None or not re.search('(?i)\\bhow many more [a-z ]+? (?:can|could)\\b', 問):
        return ''
    文 = ' '.join(身)
    m = re.search(f"(?i)\\b(?:each|every|a|an|one) ([a-z]+(?: [a-z]+)?) (?:can )?{_或('裝得下')} ({_數樣})\\b", 文)
    幾 = [n for n, 字, _ in _數列(文[:m.start()]) if _跟著(字, m[1].split()[-1].lower())] if m else []
    if len(幾) == 1 and 答 > 幾[0] * _值(m[2]) and (答 - 幾[0] * _值(m[2]) in _其他數(身, 幾[0], _值(m[2]))):
        return f'全部只裝得下 {幾[0] * _值(m[2])}，還能裝的不會是 {答}{_原(r)}：{問[:80]}'
    return ''

def 給的人本來有幾個沒說(q, 問, 表, r) -> str:
    身, 答, 頭 = (_身(q, 問), _答(r), _問頭(問))
    if 答 is None or not 頭 or (not re.search('(?i)\\bthey\\b[^?]*\\bhave\\b', 問)) or (not _有('問一共', 問)):
        return ''
    for i, s in enumerate(身):
        for m in re.finditer('\\b([A-Z][a-z]+) (?:then |later |also )?([a-z]+)\\b', s):
            數 = [n for n, 字, _ in _數列(s[m.end():]) if _跟著(字, 頭[-1])]
            別處 = ' '.join(身[:i] + [s[:m.start()], s[m.end():]] + 身[i + 1:])
            if m[1] not in ('She', 'He', 'They', 'It') and _原形(m[2]) in _字()['給別人'] and 數 and (not re.search(f'\\b{m[1]}\\b|(?i:\\b(?:each|both|they|everyone)\\b)', 別處)):
                return f'{m[1]} 給出去 {數[0]} 個，本來有幾個沒說{_原(r)}：{問[:80]}'
    return ''

def 做過的當成手上有的(q, 問, 表, r) -> str:
    頭 = _問頭(問)
    if _答(r) is None or not 頭 or (not re.search('(?i)\\b(?:do|does) [^?]*\\bhave(?: now)?\\s*\\?$', 問)) or re.search('(?i)\\b(?:has|have|had|gets?|got|given|gives?|gave|earn(?:s|ed)?|buys?|bought|collect(?:s|ed)?|left|sav(?:es?|ed))\\b', ' '.join(_身(q, 問))):
        return ''
    from 世界事實 import 量綱
    from 尺寸相比 import _形
    if not (量綱(頭[0]) or ('',))[0].startswith(('長度', '時間')):
        return ''
    if re.search(f"\\b{頭[0]} (?:{'|'.join(_形)})\\b", (文 := ' '.join(_身(q, 問)))):
        漏 = [n for n in re.findall(f'(?<![\\w.])(\\d+(?:\\.\\d+)?) {頭[0]}\\b', 文) if not re.search(f'(?<![\\w.]){re.escape(n)}(?![\\w.])', 表)]
        return f"{'、'.join(漏)} {頭[0]} 沒算進去{_原(r)}：{問[:80]}" if 漏 else ''
    else:
        return f'{頭[0]} 是做過的，不是手上有的{_原(r)}：{問[:80]}'
    return ''

def 其餘沒扣比出來的那群(q, 問, 表, r) -> str:
    身, 答 = (_身(q, 問), _答(r))
    餘 = re.search('(?i)\\b(?:the )?(?:rest|others|remaining(?: ones)?)(?: of them)? (?:is|are|was|were) ([a-z]+)', ' '.join(身))
    比 = [s for s in 身 if re.search(f'(?i)\\b{_數樣} (?:more|fewer|less) [^.]*\\bthan\\b|\\b(?:twice|{_數樣} times) as many\\b', s)]
    if 答 is None or not 餘 or (not 比) or (not re.search(f'(?i)\\b{餘[1]}\\b', 問)):
        return ''
    數 = sorted((n for s in 身 if s not in 比 for n in _數們(s)))
    if len(數) >= 2 and 答 == 數[-1] - sum(數[:-1]):
        return f'其餘的沒扣掉「{比[0][:50]}」那一份{_原(r)}：{問[:80]}'

def _成數(s: str) -> str:
    字 = 數詞.整數詞(百=False, 打=False)
    多字 = '|'.join((w for w in 字 if w != 'one'))
    return re.sub(f'(?i)\\b(?:{多字})\\b', lambda m: str(字[m[0].lower()]), s)

def 問的那幾個跟前面不一樣多(q, 問, 表, r) -> str:
    m = re.search('(?i)\\b(?:the|these|those) (\\d+) ([a-z]+s|children|people|men|women)\\b', _成數(問))
    if not m or re.search('(?i)\\b(?:another|more|new|left|leaves?|leaving|joins?|joined|one of|of (?:the|these|them)|comes?|came|arrives?|arrived|away|lost|loses?|breaks?|broke|broken|dies|died|sold|sells|gone|rest|others?)\\b', q):
        return ''
    前 = ' '.join(_身(q, 問))
    幾們 = re.findall(f'(?i)\\b(\\d+) (?:[a-z]+ )?{re.escape(m[2])}\\b', 前)
    import 詞形
    if re.search(f'(?i)(?<!\\beach )(?<!\\bevery )\\b{re.escape(詞形.幹(m[2]))}\\b', 前):
        return ''
    if len(幾們) == 1 and 幾們[0] != m[1]:
        return f"前面說 {幾們[0]} 個 {m[2]}，問的是 {m[1]} 個（原答 {r.get('答')}）：{問[:80]}"
    import 詞形
    全 = sum(map(int, 幾們))
    if len(幾們) == 2 and 幾們.count(m[1]) == 1 and (每 := re.findall(f'(?i)\\b(?:each|every) {re.escape(詞形.幹(m[2].lower()) or m[2])}\\b [a-z]+ (\\d+)\\b', _成數(前))) and (str(r.get('答')) == str(全 * int(每[0]))):
        return f"問的是那 {m[1]} 個 {m[2]}，{全} 個都算了（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 兩個每只乘一個(q, 問, 表, r) -> str:
    if re.search('(?i)\\b(?:each|every|per)\\b', 問) or not re.search('(?i)\\bhow (?:many|much)\\b', 問):
        return ''
    import 詞形
    for 句 in _身(q, 問):
        m = re.search('(?i)\\b(?:each|every) (?:of (?:the |his |her |their )?)?(?:\\d+ )?([a-z]+)\\b(?: [a-z]+){1,3} \\$?(\\d+)\\b[^,.;]*?\\b(?:to|in|into|for|from|on) (?:each|every) (?:of (?:the |his |her |their )?)?(?:\\d+ )?([a-z]+)', 句)
        if not m:
            continue
        幹 = lambda w: 詞形.幹(w.lower()) or w.lower()
        幾 = [n for n, w in re.findall('\\b(\\d+) (?:[a-z]+ )?([a-z]+)\\b', _成數(q)) if 幹(w) == 幹(m[1])]
        if str(r.get('答')) in {str(int(n) * int(m[2])) for n in 幾}:
            return f"每個 {m[1]}、每個 {m[3]}，只乘了一邊（原答 {r.get('答')}）：{句[:80]}"
    return ''

def 散的以外還有整盒(q, 問, 表, r) -> str:
    答, 問物 = (_答(r), re.search('(?i)\\bhow many ([a-z]+(?: [a-z]+)*?) (?:does|do|did|are|is|were|was|has|have|had|can|will)\\b', 問))
    if 答 is None or not 問物 or re.search(f'(?i)\\b(?:{_散})\\b', 問):
        return ''
    import 文法部件
    文, 名 = (_成數(' '.join(_身(q, 問))), _根(問物[1].split()[-1].lower()))
    for m in re.finditer(f'(?i)\\b(\\d+) ([a-z]+) and (\\d+) (?:{_散}|more|additional) ([a-z]+)\\b|\\b(\\d+) ([a-z]+)\\. (?:Then|Later),? [a-z]+ [a-z]+ (\\d+) (?:{_散}|more|additional) ([a-z]+)\\b', 文):
        盒, 散, 物 = (m[2], m[3], m[4]) if m[1] else (m[6], m[7], m[8])
        if _根(物.lower()) == 名 and _根(盒.lower()) != 名 and (答 == F(散)) and ('容器' in 文法部件.型別(盒.lower()) or re.search(f'(?i)\\b(?:an?|one|each|every|per) {re.escape(_根(盒.lower()))}\\b', 文)):
            return f'「{m[0]}」只算了散的 {散} 個，{盒} 裡面的沒算{_原(r)}：{問[:80]}'
    return ''
_散 = 'single|loose|extra|separate|individual|unpacked'

def 別的盒子裝幾個沒說(q, 問, 表, r) -> str:
    if _答(r) is None:
        return ''
    from 基本 import 查
    文, 別 = (_成數(' '.join(_身(q, 問))), '|'.join(sorted(查.用處的字('另外的') - {'another'})))
    for m in re.finditer(f'(?i)\\b(?:an?|one) ([a-z]+) (?:has|holds|contains) (\\d+) ([a-z]+)\\b', 文):
        盒, 物 = (_根(m[1].lower()), _根(m[3].lower()))
        後 = re.search(f'(?i)\\b(\\d+) (?:{別}) {re.escape(盒)}(?:e?s)?\\b(?! (?:of|with|that|which|has|have|each)\\b)', 文[m.end():])
        if 後 and re.search(f'(?i)\\bhow many (?:[a-z]+ )?{re.escape(物)}(?:e?s)?\\b', 問) and (not re.search(f'(?i)\\b(?:each|every|all|per) (?:[a-z]+ )?{re.escape(盒)}|\\b(?:each|other {re.escape(盒)}(?:e?s)?) (?:has|have|holds?|contains?)\\b', 文 + ' ' + 問)):
            return f'「{後[0]}」說的是別的，裡面幾個沒說{_原(r)}：{問[:80]}'
    return ''

def _那句(q, 話) -> str:
    return next((x for x in 題文正規.切句(_成數(q)) if 話 in x), '')

def 問的時刻在中間(q, 問, 表, r) -> str:
    if _答(r) is None or r.get('看了時候') or (not (m := re.search('(?i)\\b(?:have|has|there|left|(?:were|was|are|is) (?:in|on|inside))\\b[^?]*? (?:at|during|in the|on (?:his|her|their)) (birthday|noon|midnight|midday|breakfast|lunch|dinner|recess|school|work|practice|morning|afternoon|evening)\\?', 問))) or re.search(_數樣, 問):
        return ''
    文, 時 = (' '.join(_身(q, 問)), m[1])
    if not re.search(f'(?i)\\b{時}\\b', 文) and 時 not in ('afternoon', 'evening') and (not (時 in ('noon', 'midday') and re.search('(?i)\\bmorning\\b', 文) and (not re.search('(?i)\\b(?:afternoon|evening|night)\\b', 文)))) and (時 != 'morning' or _答(r) not in _數們(_成數(文))):
        return f'問 {時} 有幾個，題目沒說到 {時}{_原(r)}：{問[:80]}'
    if re.search(f'(?i)\\bbefore (?:the |his |her |their )?{時}\\b', 文) and re.search(f'(?i)\\bafter (?:the |his |her |their )?{時}\\b', 文):
        數們, 前們 = ([F(x) for x in re.findall('\\d+', _成數(文))], re.findall(f'(?i)\\b(\\d+)\\b[^.\\d]*? before (?:the |his |her |their )?{時}\\b', _成數(文)))
        if len(前們) != 1 or _答(r) not in (數們[0] - F(前們[0]), 數們[0] + F(前們[0])):
            return f'{時} 之前、之後各有一筆，問的是中間那時候{_原(r)}：{問[:80]}'
    那時 = re.search(f'(?i)\\b(\\d+) [a-z ]+ (?:at|during|in the) {時}\\b', _成數(文))
    先前 = re.findall('\\d+', _成數(文))
    if not 那時 and len(先前) == 2 and re.search(f'(?i)\\bafter (?:the |his |her |their )?{時}\\b', 文) and (not re.search(f'(?i)\\bbefore\\b', 文)) and (_答(r) != F(先前[0])) and re.search('(?i)\\b(?:had|has|have|there (?:were|was|are|is)) (?:\\w+ )??' + 先前[0] + '\\b', _成數(文)):
        return f'{時} 之後才有的那一筆，不算進去{_原(r)}：{問[:80]}'
    if not 那時 and re.search('(?i)\\bat \\w+\\?', 問) and re.search(f'(?i)\\bafter (?:the |his |her |their )?{時}\\b', 文) and (not re.search(f'(?i)\\bbefore (?:the |his |her |their )?{時}\\b', 文)) and (_答(r) not in _數們(_成數(文))):
        return f'{時} 以後的事也算進去了{_原(r)}：{問[:80]}'
    if 那時 and re.search(f'(?i)\\bafter (?:the |his |her |their )?{時}\\b', 文) and (_答(r) != F(那時[1])):
        return f'「{那時[0]}」，後來的事不算進去{_原(r)}：{問[:80]}'
    return ''

def 站著的也占了位子(q, 問, 表, r) -> str:
    身, 答 = (_身(q, 問), _答(r))
    if 答 is None or not re.search('(?i)\\b(?:empty|free|available|vacant|unoccupied|left|open)\\b', 問) or (not re.search('(?i)\\b(?:seat|chair|bench)', 問)):
        return ''
    站 = [s for s in 身 if re.search('(?i)\\b(?:and|to|remain|remained|stay|stayed|are|is|were|was|while|,) (?:stand|stood|standing)\\b(?! up)|\\bstanding\\b(?! up)', s)]
    數 = sorted((n for s in 身 for n in _數們(s)))
    for s in 站:
        if len(數) >= 3 and len((個 := _數們(s))) == 1 and (答 == 數[-1] - sum(數[:-1])):
            return f'站著的 {min(個)} 個也被算成占了座位{_原(r)}：{s[:60]}'
    return ''

def 別的錢換成硬幣(q, 問, 表, r) -> str:
    from 換成問的單位 import 倍, 是硬幣
    頭, 答, 身 = (_問頭(問), _答(r), _身(q, 問))
    if not 頭 or 答 is None or (not 是硬幣(頭[0])) or _有('換錢', 問):
        return ''
    枚, 別 = ([], [])
    for s in 身:
        錢 = [(n, _同種(字[0], 頭[0]), 倍(字[0], 頭[0])) for n, 字, _ in _數列(s) if 字]
        換 = _有('換錢', s)
        if 換 and 答 in _湊(枚) and (not any((同 for _, 同, _ in 錢))) and re.search(f'(?i)\\b(?:for|into) (?:[a-z]+ )?{re.escape(頭[0])}\\b', s):
            return f'換來的 {頭[0]} 沒算進去{_原(r)}：{s[:80]}'
        if 換 and (not any((k and (not 同) for _, 同, k in 錢))):
            return ''
        枚 += [n if 同 else n * k for n, 同, k in 錢 if 同 or (k and 換)]
        別 += [n * k for n, 同, k in 錢 if k and (not 同) and (not 換)]
    if 枚 and 別 and (len(枚 + 別) <= 6) and (答 not in _湊(枚)) and (答 in _湊(枚 + 別)):
        return f'把別的錢換成 {頭[0]} 加進去了{_原(r)}：{問[:80]}'
    return ''

def 問的那段時間沒提過(q, 問, 表, r) -> str:
    時 = _或('過去的一段時間')
    m = re.search(f"(?i)\\bdid\\b (?!.*\\b(?:have|own|cost|weigh|need|be)\\b).*?\\b({時})\\b(?!['’]s)", 問)
    if _答(r) is None or not m:
        return ''
    別處 = ' '.join(_身(q, 問)) + ' ' + 問[:m.start()] + 問[m.end():]
    if re.search(f"(?i)\\b{re.escape(m[1])}\\b(?!['’]s)", 別處) or re.search('(?i)\\b(?:each|every|per|always|usually|daily|weekly|monthly)\\b', 別處):
        return ''
    from 概念 import 一列數第幾個
    if (那格 := 一列數第幾個.說得出那格(q)) and str(r.get('答')) == 那格:
        return ''
    return f'問的是 {m[1]}，題目沒說那時候的事{_原(r)}：{問[:80]}'

def 後來變的沒算進去(q, 問, 表, r) -> str:
    表 = str(r.get('表') or '')
    if (末 := re.findall('(?m)^問 (\\S+)\\s*$', 表)) == [] or _答(r) is None:
        return ''
    寫過 = {F(n) for n in re.findall('(?<![\\w./])\\d+(?:\\.\\d+)?(?![\\w/])', q.replace(',', ''))}
    if _答(r) not in 寫過:
        return ''
    值 = re.search(f'(?m)^量 {re.escape(末[-1])} = (\\S+)', 表)
    try:
        if F(值[1] if 值 else 末[-1]) != _答(r):
            return ''
    except (ValueError, ZeroDivisionError):
        return ''
    if re.search('\\(價 \\S+ \\S+ \\S+ -?x \\(性質[^()]*何時 ', 表):
        return ''
    if re.search(f'\\(價 \\S+ \\S+ \\S+ {re.escape(str(_答(r)))} \\(性質 那時 現', 表):
        return ''
    變們, 乘 = (re.findall('(?m)^\\(變價 \\S+ \\S+ \\S+ (\\S+) ([^ )]+)', 表), F(1))
    變們 += [('多成' if 向 == '升' else '少成', 幾) for 向, 幾 in re.findall('(?m)^\\(升降 \\S+ \\S+ \\S+ \\S+ (升|降) 成 \\S+ ([^ )]+)', 表)]
    for 型, 幾 in 變們:
        乘 = 乘 * (1 + F(幾) if 型 == '多成' else 1 - F(幾)) if 型 in ('多成', '少成') and re.fullmatch('\\d+(?:/\\d+)?', 幾) else F(0)
    if 變們 and 乘 == 1:
        return ''
    import 問哪個價
    說的 = {x for x in 變們 if 'x' not in x[1]}
    if len(說的) == 1 and 變們[0][0] in ('多成', '少成') and re.fullmatch('\\d+(?:/\\d+)?', 變們[0][1]) and (看 := 問哪個價.讀(問)) and (看.哪 == '差') and any((p * n * F(變們[0][1]) == _答(r) for p in 寫過 for n in {F(1)} | 寫過 - {p})):
        return ''
    if '\n(變價 ' in 表 and (not re.search('(?i)\\b(?:original|originally|before|without|excluding|initial|initially|old|first)\\b', 問)):
        return f'題目說後來漲跌了，答的還是原來那個數{_原(r)}：{問[:80]}'
    if re.search('(?i)\\bif\\b', 問) and any((F(n) != _答(r) for n in re.findall('(?<![\\w./])\\d+(?:\\.\\d+)?(?![\\w/])', 問.replace(',', '')))):
        return f'問句裡的數沒有用到{_原(r)}：{問[:80]}'
    return ''
不看表的 = (後來變的沒算進去, 以前的當成現在, 別的動作也加進去, 兩種單位沒換成一種, 平均和總數弄混, 全部弄光卻還在, 換地方放卻算少了, 差幾個當成另一個, 剩下的那份答成別的, 空的也算進去, 過了一天, 加收的沒算, 一打沒換成十二, 一串每沒有全部乘, 沒忘記就是做了, 問的那種沒說幾個, 有一份多少沒說, 一個比全部多, 剩下的那批算錯, 那幾個不能照算, 給他的也是他得到, 說了不平均卻平分, 只說了其中一個, 變幾倍沒算, 做出來的沒有加, 盒子裡的當成他的, 滿和空沒照說的算, 給的人沒提過, 賺來的當成付出去, 前後答成別的, 沒提過的事以後, 大小拿去除, 姊妹的當成他的, 還能裝的比裝得下的多, 給的人本來有幾個沒說, 做過的當成手上有的, 其餘沒扣比出來的那群, 散的以外還有整盒, 別的盒子裝幾個沒說, 問的時刻在中間, 站著的也占了位子, 別的錢換成硬幣, 問的那段時間沒提過)
檢查們 = 不看表的 + (兩個每只乘一個, 問的那幾個跟前面不一樣多, 整包沒換成個數, 每人一份沒乘對, 別人給他的卻沒加, 收的人反而少了, 本來有幾個沒說, 裡面的走了卻沒算, 別處的也加進去, 有一筆沒加減, 第二段路沒算, 同一種單位分成兩格, 沒多沒少卻當成多了, 公升的蛋)
