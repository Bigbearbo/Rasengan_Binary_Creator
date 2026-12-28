# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from functools import lru_cache
我 = '平分再付'
_元 = '(?:\\$ ?(?P<甲>\\d+(?:\\.\\d+)?)|(?P<乙>\\d+(?:\\.\\d+)?)[- ]dollars?\\b)'
_成 = '⟨\\d+⟩'

@lru_cache(None)
def 字表() -> dict:
    import 載入
    return {k: '(?:' + '|'.join(v) + ')' for k, v in 載入.表('概念/平分再付.json').items() if k != '說明'}

def 讀(句: str, 底=None) -> list:
    import 先算再問
    import 拔問
    import 螺旋語 as 語
    from . import 何時一樣, 塗掉幾成
    塗, 成們 = 塗掉幾成.塗(句, 底)
    號 = iter(range(len(成們)))
    文 = re.sub(塗掉幾成.記號, lambda m: f'⟨{next(號)}⟩', ' '.join(先算再問.句們(塗))).strip().rstrip('. ')
    表, 名們 = (字表(), 何時一樣.名們(底))
    if 句.rstrip().endswith('?') or 拔問.是問(句):
        m = re.fullmatch(f"(?i)(?:how much|what)(?: money)? (?:does|did|will|must|should) (?P<誰>that [a-z]+|he|she|[A-Z][a-z]+) {表['問那人']}\\??", 文)
        return [語.行('求那人', _誰(m['誰'], 名們))] if m else []
    if not re.search('\\d|⟨', 文):
        return []
    人們 = {d['原字'].lower() for d in 語.取欄(底 or [], '詞') if d['型別'] == '人'}
    出, 餘 = ([], re.sub('^([A-Z][a-z]+) and (?:(?:his|her) )?(\\d+) ([a-z]+)\\b', lambda m: f'{int(m[2]) + 1} {m[3]}' if m[3] in 人們 else m[0], 文))
    文 = 餘
    分 = re.match(f"(?i)(?:the |an? )?(?:[a-z]+ )*?(?:bill|check|tab|cost|total|receipt)(?: of {_元}| for {_元.replace('甲', '甲二').replace('乙', '乙二')})? (?:is|was|gets) {表['平分']} {表['一樣多']} (?:among|between|by) (?P<幾>\\d+) [a-z]+|(?P<群>[a-z]+ )?(?:(?P<幾二>\\d+) )?(?:[a-z]+ )?[a-z]+ (?:{表['一樣多']} )?{表['平分']} (?:the |an? )?(?:(?:[a-z]+ )*?(?:bill|check|tab|cost) (?:of|for) )?{_元.replace('甲', '甲三').replace('乙', '乙三')}(?: [a-z]+){{0,3}}(?: {表['一樣多']})?", 文)
    if 分 and re.search(f"(?i)\\b{表['一樣多']}\\b", 分[0]):
        d = 分.groupdict()
        多少 = next((d[k] for k in ('甲', '乙', '甲二', '乙二', '甲三', '乙三') if d[k]), '')
        出.append(語.行('平分帳', 多少, d['幾'] or d['幾二'] or ''))
        餘 = re.sub('(?i)^,? (?:and|but|then) ', '', 文[分.end():])
    if 餘 and (m := re.fullmatch(f"(?i)(?P<誰>one [a-z]+|he|she|[A-Z][a-z]+|one of (?:them|the [a-z]+)) (?:also |then |alone )*{表['再付']} (?:an? |the )?(?:extra |additional )?(?:{_元}|(?P<成>{_成}))(?: extra)? (?:[a-z]+ )?{表['多付的']}(?P<尾>(?: (?:on|of) (?P<照>[a-z ]+?))?(?: (?:by (?:himself|herself|themselves)|alone|on behalf of the group|for the (?:group|table)|for everyone))?)", re.sub('\\b1 (?=[a-z])', 'one ', 餘))):
        if m['成'] and m['照'] and (not re.fullmatch(f"(?i)(?:the )?{表['照全部']}", m['照'].strip())):
            return [語.行('不懂', 我, '小費照哪一筆算，看不出來', '')]
        值 = str(成們[int(m['成'][1:-1])][0]) if m['成'] else m['甲'] or m['乙']
        出.append(語.行('另外付', '成' if m['成'] else '元', 值, _誰(m['誰'], 名們)))
        餘 = ''
    if 出 and (not re.search('\\d|⟨', 餘)):
        return 出
    return [語.行('不懂', 我, '有一個數不知道是平分的還是多付的', '')]

def _誰(字: str, 名們: list) -> str:
    return 字 if 字 in 名們 or (字[:1].isupper() and (not re.match('(?:One|He|She|That)\\b', 字))) else '那個'

class _不會(ValueError):
    pass

def 補(行們: list, 回條們=()) -> list:
    import 螺旋語 as 語
    try:
        值, 怎 = _算(*(語.取欄(行們, k) for k in ('平分帳', '另外付')), 語.取欄(行們, '求那人')[0]['誰'])
    except _不會 as e:
        return [語.行('不懂', 我, str(e), '')]
    return [語.行('補好', '求那人', str(值), 怎, 我)]

def _算(帳們: list, 另們: list, 問誰: str) -> tuple:
    if len(帳們) != 1 or len(另們) != 1:
        raise _不會('平分多少、誰多付多少，沒有剛好說清楚')
    帳, 另 = (帳們[0], 另們[0])
    if not 帳['幾人'] or not 帳['多少']:
        raise _不會('題目沒說幾個人分，或帳單多少')
    全, 人 = (F(帳['多少']), F(帳['幾人']))
    份 = 全 / 人
    加 = F(另['多少']) * (全 if 另['元或成'] == '成' else 1)
    if 問誰 == 另['誰'] or '那個' in (問誰, 另['誰']):
        return (份 + 加, f'{全} ÷ {人} + {加}')
    return (份, f'{全} ÷ {人}')

def 自己交代完(行們: list) -> bool:
    import 螺旋語 as 語
    return bool(語.取欄(行們, '補好'))
