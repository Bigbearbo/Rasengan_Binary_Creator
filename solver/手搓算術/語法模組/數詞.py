# -*- coding: utf-8 -*-
from fractions import Fraction as F
個 = {'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19}
十 = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
倍 = {'hundred': 100, 'thousand': 1000, 'dozen': 12}
冠 = {'a': 1, 'an': 1}
合稱 = {'both': 2}
分母值 = {'half': 2, 'third': 3, 'quarter': 4, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}
倍數詞 = {'twice': 2, 'double': 2, 'thrice': 3, 'triple': 3, 'quadruple': 4, 'half': F(1, 2)}
次數詞 = {'once': 1, 'twice': 2, 'thrice': 3}
成組詞 = {'pair': 2, 'pairs': 2, 'couple': 2, 'score': 20}

def 一到(n=12, 含零=False):
    return {w: v for w, v in 個.items() if (0 if 含零 else 1) <= v <= n}

def 整數詞(百=True, 千=False, 打=True):
    d = {**一到(19), **十}
    if 百:
        d['hundred'] = 倍['hundred']
    if 千:
        d['thousand'] = 倍['thousand']
    if 打:
        d['dozen'] = 倍['dozen']
    return d
已接 = ('英文拆接._個／_十／_倍／_分母值', '事件框架._數詞', '三線合併._數字詞', '造表線\\造表._數字', '造表線\\拆量._數字詞', '事件所求守恆._字數', '事實旁路._數字詞', '句卡模板._數詞', '句型卡.數字字', '思考迴圈._數詞', '思考迴圈_目標._分子', '改寫守恆.數字字', '數的關係._個', '標準句規則._詞', '比例句._分子', '答案規格._數詞', '英文樣板_A1三十._時詞數', '英文樣板_A1三十._詞數', '英文樣板_A1三十一._詞數', '英文樣板_A1三十三._NUMW', '英文樣板_A1三十五._個', '英文樣板_A1二九._詞數', '英文樣板_A1五十._詞數', '英文樣板_A1六十七._數詞', '英文樣板_A1四十一._分子詞', '英文樣板_A1四十七._個', '英文樣板_A1四十三._詞數', '英文樣板_A1四十二._詞數', '英文樣板_A1四十六._詞數', '英文樣板_使用者規則一._九個', '英文樣板_吐表._分子', '英文讀解._四四字數', '英文讀解._三五子', '英文讀解_A1七七._數詞', '英文讀解_A1九一._數字', '英文讀解_A1八一._字數', '英文讀解_A1八九._數字', '英文讀解_A1百二._分子', '英文讀解_事件句正規._數詞', '英文讀解_代指段._數字', '英文讀解_四八守._數詞', '英文讀解_相對量._數詞', '英文讀解_降解._數詞', '關係列._數字')
