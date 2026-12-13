# -*- coding: utf-8 -*-
import re
數 = '(?:\\d+/\\d+|\\d[\\d,]*(?:\\.\\d+)?%?)'
_量詞 = '個|隻|張|本|枝|支|顆|片|塊|位|名|人|元|塊錢|小時|分鐘|天|週|個月|年|公里|公尺|公斤|公克|公升|頁|題|次|箱|盒|包|瓶|杯|輛|間|棵|朵|條|件|雙|組'

def _數(t):
    t = t.strip()
    m = re.fullmatch('百分之\\s*(\\d+(?:\\.\\d+)?)', t)
    if m:
        return m.group(1) + '%'
    m = re.fullmatch('(\\d+)\\s*分之\\s*(\\d+)', t)
    if m:
        return f'{m.group(2)}/{m.group(1)}'
    return {'一半': '1/2', '兩倍': '2', '三倍': '3'}.get(t, t)

class 翻譯:

    def __init__(self):
        self.名, self.物 = ({}, {})

    def q(self, 名):
        名 = re.sub('\\s+', '', 名)
        return self.名.setdefault(名, f'q{len(self.名) + 1}')

    def u(self, 物):
        物 = re.sub('\\s+', '', 物) or '單位'
        n = len(self.物)
        return self.物.setdefault(物, 'kind' + (chr(97 + n // 26 - 1) if n >= 26 else '') + chr(97 + n % 26))

    def 元(self, t):
        t = t.strip()
        return _數(t) if re.fullmatch(f'{數}|百分之\\s*\\d+(?:\\.\\d+)?|\\d+\\s*分之\\s*\\d+', t) else f'the {self.q(t)}'

    def 句(self, s):
        s = s.strip().rstrip('。.？?！!').strip()
        常 = ''
        m = re.match('(?:常識|大家都知道)[:：]\\s*', s)
        if m:
            常, s = ('Common knowledge: ', s[m.end():])
        if (m := re.fullmatch('(?:問[:：]\\s*)?(.+?)占(.+?)的(?:百分之幾|幾%|百分比)', s)):
            return f'What percent of the {self.q(m.group(2))} is the {self.q(m.group(1))}?'
        if (m := re.fullmatch('(?:問[:：]\\s*)?(.+?)(?:是|有|為|等於)?(?:多少|幾)(?:個|元|人|小時|天)?', s)):
            return f'What is the {self.q(m.group(1))}?'
        if (m := re.fullmatch('(.+?)還不知道[，,]\\s*單位是(.+)', s)):
            return f'{常}The {self.q(m.group(1))} is an unknown number of {self.u(m.group(2))}.'
        if (m := re.fullmatch(f'(.+?)比(.+?)(多|少)\\s*({數})\\s*(.*)', s)):
            return f"{常}The {self.q(m.group(1))} has {m.group(4)} {('more' if m.group(3) == '多' else 'fewer')} {self.u(m.group(5))} than the {self.q(m.group(2))}."
        if (m := re.fullmatch(f'(.+?)是(.+?)(不超過|超過)\\s*({數})\\s*的部分', s)):
            return f"{常}The {self.q(m.group(1))} is the {self.q(m.group(2))} {('above' if m.group(3) == '超過' else 'up to')} {m.group(4)}."
        if (m := re.fullmatch(f'(.+?)是(.+?)的\\s*({數}|百分之\\s*\\d+(?:\\.\\d+)?|\\d+\\s*分之\\s*\\d+|一半)\\s*(倍)?', s)):
            k = _數(m.group(3))
            return f"{常}The {self.q(m.group(1))} is {k} {('times' if m.group(4) or not ('/' in k or '%' in k) else 'of')} the {self.q(m.group(2))}."
        if (m := re.fullmatch('(.+?)是(.+?(?:加上?|減去?|乘以?|除以).+)', s)):
            段 = re.split('(加上?|減去?|乘以?|除以)', m.group(2))
            op = lambda t: 'plus' if t.startswith('加') else 'minus' if t.startswith('減') else 'times' if t.startswith('乘') else 'divided by'
            return f'{常}The {self.q(m.group(1))} is {self.元(段[0])}' + ''.join((f' {op(段[i])} {self.元(段[i + 1])}' for i in range(1, len(段) - 1, 2))) + '.'
        if (m := re.fullmatch(f'(.+?)(?:是|有|為)\\s*({數})\\s*(.*)', s)):
            return f'{常}The {self.q(m.group(1))} is {m.group(2)} {self.u(m.group(3))}.'
        return None

def 翻(句們):
    T = 翻譯()
    return ([T.句(s) or s for s in 句們], T)

def 切句(文):
    return [x.strip() for x in re.findall('[^。？?！!\\n]+[。？?！!]', 文) if x.strip()]

def 讀(句們):
    from . import 正規句 as R
    英, _ = 翻(句們)
    卡 = R.讀(英)
    for s, 原 in zip(卡, 句們):
        pass
    return 卡

def 樣子說明():
    return '把題目改寫成一串「有名字的量」，一句一個。只能用下面這些句子的樣子，數字只能用題目裡出現的：\n- 甲是 N 單位。                         例：票價是 40 元。\n- 甲是乙的 K 倍。／甲是乙的 5%。／甲是乙的 3 分之 1。\n- 甲是乙加丙。／甲是乙減丙。／甲是乙乘丙。／甲是乙除以丙。   （可以連著寫：甲是乙減丙減丁）\n- 甲比乙多 N 單位。／甲比乙少 N 單位。\n- 甲是乙超過 N 的部分。／甲是乙不超過 N 的部分。\n- 甲還不知道，單位是 X。                 （題目沒給的量；同一個量說兩次就是一條等式）\n量的名字自己取，短一點，前後要一樣；用到的量都要先有一句說它是什麼。\n最後問一句：甲是多少？\u3000或\u3000甲占乙的百分之幾？\n不要自己先算：寫出來的每個數字都要是題目裡有的。需要大家都知道的事實時寫：常識：一年的月數是 12 個月。'
