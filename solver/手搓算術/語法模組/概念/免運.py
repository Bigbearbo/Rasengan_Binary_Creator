# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from functools import lru_cache
我 = '免運'
_錢 = '(?:\\$ ?(\\d+(?:\\.\\d+)?)|(\\d+(?:\\.\\d+)?) dollars?\\b)'

@lru_cache(None)
def 字表() -> dict:
    import 載入
    return {k: '(?:' + '|'.join(v) + ')' for k, v in 載入.表('概念/免運.json').items() if k != '說明'}

def _有(格: str, 文: str):
    return re.search(f'(?i)\\b{字表()[格]}\\b', 文)

def _門檻(文: str):
    表 = 字表()
    頭 = f"\\b{表['訂單']}(?: {表['是']})*"
    if (m := re.search(f"{頭} {表['比它少']} {_錢}", 文, re.I)):
        return (m[1] or m[2], '免', m.span())
    if _有('免', 文) and (m := re.search(f"{頭} (?:(?P<超>{表['超過']})|{表['滿']}) {_錢}|{頭} {_錢}(?= {表['以上']}\\b)", 文, re.I)):
        錢 = next((x for k, x in enumerate(m.groups(), 1) if x and k != m.re.groupindex['超']))
        return (錢, '加' if m['超'] else '免', m.span())
    return None

def 說門檻(句: str) -> bool:
    return bool(_有('運', 句) and _門檻(句))

def 讀(句: str, 底=None) -> list:
    import 先算再問
    import 拔問
    import 買進賣出
    import 螺旋語 as 語
    文, 找 = (' '.join(先算再問.句們(句)), 買進賣出.數在哪(句, 底))
    if 句.rstrip().endswith('?') or 拔問.是問(句):
        if re.search('\\d', 文) or _有('問別的', 文):
            return []
        問 = '還差' if _有('問還差', 文) and _有('免', 文) else '東西' if _有('問東西', 文) else '付' if _有('問付', 文) else ''
        return [語.行('求運', 問, '', '')] if 問 else []
    if not _有('運', 文) and (not re.match(f"(?i){字表()['接著說的']}\\b", 文)):
        return [語.行('背景句', '', '', '')] if re.search('\\d', 文) else []
    if _有('不碰', 文) or '%' in 文:
        return [語.行('不懂', 我, '還有打折、會員那種條件', '')]
    出 = []
    if (門 := _門檻(文)):
        出.append(語.行('門檻', 門[0], 門[1], *找(門[0])))
        文 = 文[:門[2][0]] + 文[門[2][1]:]
    if not 出 and _有('免', 文):
        return [語.行('不懂', 我, '說了免運，沒說滿多少', '')]
    們 = [a or b for a, b in re.findall(_錢, 文)]
    if len(們) > 1 or len(re.findall('\\d+(?:\\.\\d+)?', 文)) != len(們):
        return [語.行('不懂', 我, '運費說了不只一種，或有別的數', '')]
    from 基本.查 import 字式
    if 們 and re.search(f"(?i)(?:{_錢}),? (?:for |on |with )?(?:{字式('每一個')}|per|apiece)\\b", 文) and (not re.search('(?i)\\border\\b', 文)):
        return [語.行('不懂', 我, '每一個都收的費，不歸這裡', '')]
    return 出 + [語.行('運費', x, *找(x)) for x in 們]

def 補(行們: list, 回條們=()) -> list:
    import 螺旋語 as 語
    from . import 字條, 漲跌
    不懂 = lambda 因: [語.行('不懂', 我, 因, '')]
    門們, 費們, 問 = (語.取欄(行們, '門檻'), 語.取欄(行們, '運費'), 語.取欄(行們, '求運')[0]['問'])
    if len(門們) > 1 or len(費們) != 1 or (not 門們 and 問 == '還差'):
        return 不懂('滿多少、運費多少，要剛好各說一次')
    if not 語.取(行們, '背景句'):
        return 不懂('沒說買了什麼')
    總, 因 = 漲跌.問總價(字條.夾(我, 回條們))
    if 總 is None:
        return 不懂(f'缺總價：{因}')
    買, 費 = (F(總), F(費們[0]['多少']))
    if not 門們:
        return [語.行('補好', '求運', str(買 + 費 if 問 == '付' else 買), f'{買}＋{費}' if 問 == '付' else f'{買}，不算運費', 我)]
    門 = F(門們[0]['多少'])
    if 問 == '還差':
        return [語.行('補好', '求運', str(門 - 買), f'{門} − {買}', 我)] if 買 < 門 else 不懂('已經滿了')
    加 = 買 < 門 or (買 == 門 and 門們[0]['剛好'] == '加')
    return [語.行('補好', '求運', str(買 + 費 if 加 and 問 == '付' else 買), f'{買}＋{費}' if 加 and 問 == '付' else f'{買}，不加運費', 我)]

def 自己交代完(行們: list) -> bool:
    import 螺旋語 as 語
    return bool(語.取欄(行們, '補好'))
