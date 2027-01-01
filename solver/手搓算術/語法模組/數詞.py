# -*- coding: utf-8 -*-
from fractions import Fraction as F
個 = {'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19}
十 = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
倍 = {'hundred': 100, 'thousand': 1000, 'dozen': 12}
冠 = {'a': 1, 'an': 1}
合稱 = {'both': 2}
分母值 = {'half': 2, 'third': 3, 'quarter': 4, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}
倍數詞 = {'twice': 2, 'double': 2, 'thrice': 3, 'triple': 3, 'quadruple': 4, 'quintuple': 5, 'sextuple': 6, 'half': F(1, 2)}
次數詞 = {'once': 1, 'twice': 2, 'thrice': 3}
位名 = {'ones': 0, 'units': 0, 'unit': 0, 'one': 0, 'tens': 1, 'ten': 1, 'hundreds': 2, 'hundred': 2, 'thousands': 3, 'thousand': 3}
單位型 = {'dozen': 12, 'pair': 2, 'couple': 2, 'score': 20}
一組當一件 = ('pair',)
成組詞 = {'pair': 2, 'pairs': 2, 'couple': 2, 'score': 20, 'trio': 3, 'quartet': 4, 'quintet': 5, 'sextet': 6}
第幾 = {'first': 1, 'second': 2, **{w: v for w, v in 分母值.items() if w not in ('half', 'quarter')}}
第幾字 = ('', *第幾, 'eleventh', 'twelfth', 'thirteenth', 'fourteenth', 'fifteenth', 'sixteenth', 'seventeenth', 'eighteenth', 'nineteenth', 'twentieth')
第幾 |= {w: n for n, w in enumerate(第幾字) if n}
大分母值 = {**{w: k for k, w in enumerate(第幾字) if k > 10}, **{w[:-1] + 'ieth': v for w, v in 十.items()}, 'hundredth': 100, 'thousandth': 1000, **{f'{a}-{w}': v + k for a, v in 十.items() for k, w in enumerate(第幾字[1:10], 1)}}
分數值 = {w: F(1, v) for w, v in 分母值.items()}
分母字 = {x: v for w, v in 分母值.items() for x in (w, 'halves' if w == 'half' else w + 's')}

def 串(表) -> str:
    return '(?:' + '|'.join(sorted(表, key=len, reverse=True)) + ')'

def 說到數(文: str) -> bool:
    import re
    return bool(re.search(f'(?i)\\d|\\b(?:{串({**整數詞(), **分母字})})\\b', 文))

def 單位的字(字, 表=單位型):
    import re
    m = re.search('(?i)\\b(?:' + '|'.join(表) + ')s?\\b', 字)
    return (m.start(), m[0]) if m else None

def 一組一個價(字) -> bool:
    import re
    from 常識 import 問值
    m = re.search('(?i)\\b\\S+ (?P<組>' + '|'.join(一組當一件) + ')s? of (?P<物>[a-z]+(?: [a-z]+)??) (?:for|at|costing) \\S+(?: dollars?| cents?)? each\\b', 字)
    return bool(m) and 問值.問(m['組'], '一組幾個', m['物'].split()[-1]) != 1

def 一到(n=12, 含零=False):
    return {w: v for w, v in 個.items() if (0 if 含零 else 1) <= v <= n}

def 位詞(小數=False) -> dict:
    整 = {w: v for w, v in 整數詞(千=True, 打=False).items() if set(str(v)) <= {'1', '0'} and str(v).count('1') == 1}
    return 整 | {'unit': 1} | ({w + 'th': F(1, v) for w, v in 整.items() if v > 1} if 小數 else {})

def 整數詞(百=True, 千=False, 打=True):
    d = {**一到(19), **十}
    if 百:
        d['hundred'] = 倍['hundred']
    if 千:
        d['thousand'] = 倍['thousand']
    if 打:
        d['dozen'] = 倍['dozen']
    return d
已接 = ('英文拆接._個／_十／_倍／_分母值', '事件框架._數詞', '三線合併._數字詞', '造表線\\造表._數字', '造表線\\拆量._數字詞', '事件所求守恆._字數', '事實旁路._數字詞', '句卡模板._數詞', '句型卡.數字字', '思考迴圈._數詞', '思考迴圈_目標._分子', '改寫守恆.數字字', '數的關係._個', '標準句規則._詞', '比例句._分子', '答案規格._數詞', '英文樣板_A1三十._時詞數', '英文樣板_A1三十._詞數', '英文樣板_A1三十一._詞數', '英文樣板_A1三十三._NUMW', '英文樣板_A1三十五._個', '英文樣板_A1二九._詞數', '英文樣板_A1五十._詞數', '英文樣板_A1六十七._數詞', '英文樣板_A1四十一._分子詞', '英文樣板_A1四十七._個', '英文樣板_A1四十三._詞數', '英文樣板_A1四十二._詞數', '英文樣板_A1四十六._詞數', '英文樣板_使用者規則一._九個', '英文樣板_吐表._分子', '英文讀解._四四字數', '英文讀解._三五子', '英文讀解_A1七七._數詞', '英文讀解_A1九一._數字', '英文讀解_A1八一._字數', '英文讀解_A1八九._數字', '英文讀解_A1百二._分子', '英文讀解_事件句正規._數詞', '英文讀解_代指段._數字', '英文讀解_四八守._數詞', '英文讀解_相對量._數詞', '英文讀解_降解._數詞', '關係列._數字', '編號._第幾', '量少幾成._英分／_英數', '寫了沒讀進去._次／_分', '出口檢查._分母字／_分子字', '題面改寫（sixty-eight）', '補成整句._字數', '事實表句型._數詞')
