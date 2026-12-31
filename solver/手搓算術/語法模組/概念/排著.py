# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本.查 import 字的用處
from . import 大小
from .傳行 import 清憑
from .數之間 import 片們
我 = '排著'

@lru_cache(1)
def 字表() -> dict:
    return {k: frozenset(v) for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if isinstance(v, list)}

def _單位(字: str) -> tuple:
    import 單位換算
    from 基本.查 import 查行
    u = 單位換算.單位(字)
    if not u or not (類 := 查行.量什麼(單位換算.數後單位(字) or 字)):
        return ('', '')
    return (類, u.english[0] if isinstance(u.english, tuple) else u.english)

class _句:

    def __init__(self, 底: list):
        self.底, self.片 = (底, 片們(底))
        self.原 = {p.原 for p in self.片} | {p.字 for p in self.片}
        self.中間 = any((d['依據'] == 'between' for d in 語.取欄(底, '角')))
        self.沒 = bool(self.原 & 字表()['沒有']) or any((d['值'] in 字表()['沒有'] for d in 語.取欄(底, '數')))
        self.數 = [k for k, p in enumerate(self.片) if p.種 == '數' and p.值 != 'x' and (p.字 not in ('a', 'an'))]

    def 有(self, 類: str) -> set:
        出 = self.原 & 字表()[類]
        if 類 == '切':
            from . import 接和剪
            出 |= {d['原形'] for d in 語.取欄(self.底, '動') if 接和剪.是在剪(d['原形'])}
        return 出

    def 隔著(self) -> bool:
        return bool(self.有('隔著')) or self.中間 or any((k and self.片[k - 1].原 in 字表()['每一'] and (k + 1 < len(self.片)) and _單位(self.片[k + 1].原)[0] for k in self.數))

    def 頭尾(self) -> bool:
        return {'first', 'last'} <= self.原

    def 切成段(self) -> bool:
        return bool(self.有('切') and self.有('切出來的')) and any((d['依據'] == 'into' for d in 語.取欄(self.底, '角')))

    def 在說(self, k: int, 們) -> bool:
        for 片們 in (self.片[k + 1:], self.片[:k][::-1]):
            for p in 片們:
                if p.種 == '數' or (p.種 == '動' and p.原 != 'be'):
                    break
                if p.原 in 們:
                    return True
        return False

    def 接(self, k: int) -> object:
        return self.片[k + 1] if k + 1 < len(self.片) else None

    def 附近(self, k: int) -> set:
        前 = max((j for j in self.數 if j < k), default=-1)
        後 = min((j for j in self.數 if j > k and self.片[j].字 != 'pair'), default=len(self.片))
        return {x for p in self.片[前 + 1:後] for x in (p.原, p.字)}

def _哪種(句: _句, k: int) -> tuple:
    表, 片, 前, 後 = (字表(), 句.片, 句.片[k - 1].原 if k else '', 句.接(k))
    if 後 is None:
        return ('', '', '')
    類, 單 = _單位(後.原)
    if 類:
        if any((p.原 == 'cut' and j and (片[j - 1].原 in (*表['每一'], 'one', 'a', 'per')) for j, p in enumerate(片))) and 類 != '長度':
            return ('一刀', '', 單)
        if 類 not in ('長度', '時間'):
            return ('', '', '')
        if 類 == '長度' and 句.切成段():
            return ('一段長' if 句.在說(k, 表['切出來的']) else '全', '', 單)
        接著 = 片[k + 2].原 if k + 2 < len(片) else ''
        if 前 == 'each' and 接著 in 表['數後面說多長']:
            return ('', '', '')
        if 前 in 表['每一'] or (len(片) > 1 and 片[0].原 in (*表['每一'], 'one', 'all', 'the') and (片[1].原 in 表['段'])):
            return ('距', '', 單)
        if 句.頭尾() or 接著 in 表['數後面說多長'] | 表['一長條']:
            return ('全', '', 單)
        if 接著 in 表['每一'] and (not 句.有('隔著') - {'consecutive', 'next'}):
            return ('', '', '')
        近 = 句.附近(k)
        return ('距' if 近 & 表['隔著'] or (句.中間 and (not 近 & 表['一長條'])) else '全' if 近 & 表['一長條'] else '', '', 單)
    if 句.有('切') and (後.原 in 表['切出來的'] or (後.原 in 表['一樣大'] and k + 2 < len(片) and (片[k + 2].原 in 表['切出來的']))):
        return ('切段', '', '')
    名 = next((p for p in 片[k + 1:k + 4] if p.種 == '詞' and p.字 != p.原), None)
    return ('段' if 名.原 in 表['段'] else '個', 名.原, '') if 名 else ('', '', '')

def 讀(句: str, 底: list) -> list:
    這 = _句(底)
    if 'ago' in 這.原:
        return []
    if 句.endswith('?'):
        return _讀問(這)
    if {'one', 'fewer'} <= 這.原 and 這.有('段'):
        return [語.行('間隔樣', '少一段', '1', ' '.join((str(p.位) for p in 這.片 if p.字 == 'one')))]
    if (怪 := 這.有('看不懂')):
        return [語.行('不懂', 我, f'{怪.pop()} 不會排', '')] if 這.有('排著') and 這.隔著() else []
    行們, 旁 = ([], [])
    for k in 這.數:
        p, 後 = (這.片[k], 這.接(k))
        if p.字 == 'pair' or (p.字 == 'one' and (後 is None or 後.原 in 字表()['每一'] | {'at', 'on', 'end'})):
            旁.append(p)
            continue
        if p.值 == 2 and 後 is not None and 這.附近(k) & {'neighboring', 'neighbouring', 'adjacent'}:
            行們.append(語.行('間隔', '相鄰', '2', '', '', '2', p.位))
            continue
        種, 名, 單 = _哪種(這, k)
        if not 種:
            return []
        行們.append(語.行('間隔', 種, p.值, 名, 單, p.值, p.位))
    if len((段長 := [x for x in 行們 if 語.拆(x)[1]['種'] == '一段長'])) == 2:
        塊位 = [int(p.位) for p in 這.片 if p.原 in 字表()['切出來的']]
        遠 = max(段長, key=lambda x: min((abs(int(語.拆(x)[1]['位']) - b) for b in 塊位)))
        行們[行們.index(遠)] = 語.改(遠, 種='全')
    種們 = {語.拆(x)[1]['種']: x for x in 行們}
    if {*種們} == {'個', '距'} and 語.拆(種們['個'])[1]['值'] == '2' and (not 這.有('每一')):
        行們 = [語.改(種們['距'], 種='全'), 語.改(種們['個'], 種='相鄰')]
    頭 = ''
    if 這.有('頭尾'):
        頭 = '只有一頭' if 'only' in 這.原 else '兩頭都沒有' if 這.沒 else '兩頭都有'
    elif '距' in 種們 and 這.中間 and ('every' in 這.原) and ('them' in 這.原):
        頭 = '兩頭都沒有'
    東西們 = {d['號'] for d in 語.取欄(底, '詞')}
    形容 = {m['修'].lower() for m in 語.取欄(底, '修') if m['號'] in 東西們}
    圈 = {'circle', 'loop'} & 這.原 or {'circular', 'closed'} & 形容 or ('around' in 這.原 and 這.有('圍著的東西'))
    邊號 = {d['號'] for d in 語.取欄(底, '詞') if d['原形'] in 字表()['邊側']}
    兩排 = any((d['跟'] in 邊號 and d['原字'].lower() in 字表()['雙方'] for d in 語.取欄(底, '數')))
    if '個' in 種們 and '距' in 種們 and 這.有('每一') and 這.有('組成') and 這.有('接塊'):
        行們[行們.index(種們['個'])] = 語.改(種們['個'], 種='段')
    樣 = [*(['雙排'] if 兩排 else []), *(['排著'] if 這.有('排著') else []), *(['一圈'] if 圈 else []), *(['隔著'] if 這.隔著() else []), *([頭] if 頭 else [])]
    if not {*樣} - {'兩頭都有', '兩頭都沒有', '只有一頭'} and (not {*種們} - {'個', '相鄰'}):
        return []
    讀過 = sorted({w for 類 in ('排著', '隔著', '頭尾', '沒有', '圍一圈') for w in 這.有(類)})
    單位們 = {str(這.片[k + 1].位) for k in 這.數 if k + 1 < len(這.片)}
    單號 = {d['號'] for d in 語.取欄(底, '詞') if d['型別'] == '度量' and d['位'] in 單位們}
    清 = [x for d in 語.取欄(底, '疑') if '相鄰' in 種們 or 頭 == '兩頭都沒有' or (d['號'] in 單號 and d['為什麼'] == 大小.兩次不同) for x in 清憑(底, d, 我)]
    return [*行們, *清, 語.行('間隔樣', ' '.join([*樣, *讀過]), ' '.join((str(p.值) for p in 旁)), ' '.join((str(p.位) for p in 旁)))]

def _讀問(這: _句) -> list:
    表, 片 = (字表(), 這.片)
    if [k for k in 這.數 if 片[k].字 not in ('one', 'two')]:
        return []
    if any((p.原 in 表['每一'] and q.原 in 表['邊側'] for p, q in zip(片, 片[1:]))):
        return [語.行('求間隔', '每排個', '', '', '', '')] if 片[0].字 == 'how many' else []
    if any((p.原 in 表['每一'] and k + 1 < len(片) and (片[k + 1].種 == '詞') for k, p in enumerate(片))) and (not 這.隔著()) and (not 這.頭尾()):
        return []
    首 = 片[0].字 if 片 else ''
    名 = next((p for p in 片[1:4] if p.種 == '詞' and p.字 != p.原), None) if 首 == 'how many' else None
    類, 單 = _單位(名.原) if 名 else ('', '')
    多長 = bool(這.有('問多長')) or 類 in ('長度', '時間')
    if 多長 and 這.有('每一') and (not 這.隔著()) and (not 這.頭尾()):
        return []
    if 這.頭尾() and (多長 or 'apart' in 這.原):
        種 = '全' if not {'middle', 'back'} & 這.原 else '半' if 'middle' in 這.原 else '來回'
    elif 'middle' in 這.原 and 多長:
        種 = '半'
    elif 名 is not None and 名.原 == 'cut':
        種 = '刀'
    elif 'apart' in 這.原 or (這.中間 and 多長):
        種 = '距'
    elif 多長 and any(('每一個' in 字的用處(w) for w in 這.原)):
        return []
    elif 多長 or (首 == 'how much' and 'take' in 這.原):
        種 = '全'
    elif 名 is not None:
        種 = '個'
    else:
        return []
    return [語.行('求間隔', 種, 名.原 if 名 is not None and (not 類) else '', 單, '', '')]

def 補(行們: list, 回條們=()) -> list:
    from 事實種類 import 題目沒說
    求, 樣 = (語.取欄(行們, '求間隔')[0], {w for d in 語.取欄(行們, '間隔樣') for w in d['樣'].split()})
    有, 單 = ({}, {})
    不會 = lambda 因: [語.行('不懂', 我, 因, '')]
    for d in 語.取欄(行們, '間隔'):
        if d['種'] == '相鄰':
            continue
        if 有.setdefault(d['種'], F(d['值'])) != F(d['值']):
            return 不會('同一種數說了兩個')
        單[d['種']] = d['單']

    def 好(值, 怎) -> list:
        return [語.行('補好', '求間隔', str(值), 怎, 我)] if 值 > 0 or (值 == 0 and 問 == '刀') else 不會('算出來不是正的')
    問 = 求['問']
    if '一段長' in 有 and '切段' not in 有 and ('全' in 有) and (問 == '刀' or (問 == '全' and '一刀' in 有)):
        if 單['一段長'] != 單['全']:
            return 不會('單位不一樣')
        if (段 := (有['全'] / 有['一段長'])).denominator != 1:
            return 不會('剪不剛好，剩下那截算不算，沒說')
        有 = {'切段': 段, **({'一刀': 有['一刀']} if 問 == '全' else {})}
    if '切段' in 有:
        刀 = 有['切段'] - (0 if '一圈' in 樣 else 1)
        if 問 == '刀' and {'切段'} <= set(有) <= {'切段', '全'}:
            return 好(刀, f"{有['切段']} 段要切 {刀} 刀")
        if 問 == '全' and set(有) == {'切段', '一刀'} and (求['單'] in ('', 單['一刀'])):
            return 好(刀 * 有['一刀'], f"{刀} 刀 × {有['一刀']}")
        return 不會('切開的，還要別的才會算')
    if '一刀' in 有 or 問 == '刀':
        return 不會('沒說切成幾段')
    if not 樣 & {'排著', '一圈', '隔著'}:
        return 不會('沒說是排著的')
    長單 = {單[k] for k in ('距', '全') if k in 有}
    if len(長單) > 1 or (求['單'] and 長單 and (求['單'] not in 長單)):
        return 不會('單位不一樣')
    差 = 0 if {'一圈', '只有一頭'} & 樣 else -1 if '兩頭都沒有' in 樣 else 1
    if {'段', '個'} <= 有.keys() and (有['個'] - 有['段'] not in (-1, 0, 1) or (樣 & {'兩頭都有', '兩頭都沒有', '只有一頭', '一圈'} and 有['個'] - 有['段'] != 差)):
        return 不會('段數和個數對不起來')
    段 = 有.get('段') or (有['個'] - 差 if '個' in 有 else None)
    if 問 == '全' and '全' in 有:
        return 不會('全長題目自己說了，不用算')
    if 問 in ('全', '半', '來回'):
        if 段 is None or '距' not in 有 or '全' in 有:
            return 不會('段數或一段多長，沒說')
        if 問 == '半' and 段 % 2:
            return 不會('沒有剛好在中間的那一個')
        倍 = {'全': F(1), '半': F(1, 2), '來回': F(2)}[問]
        return 好(段 * 倍 * 有['距'], f"{段 * 倍} 段 × {有['距']}")
    if 問 == '距':
        if 段 is None or '全' not in 有 or '距' in 有 or (段 < 1):
            return 不會('段數或全長，沒說')
        return 好(有['全'] / 段, f"{有['全']} ÷ {段} 段")
    if '雙排' in 樣 and '一圈' in 樣:
        return 不會('兩圈的周長是不是一樣沒說')
    if '個' in 有 or '全' not in 有 or '距' not in 有:
        return 不會('要全長和間距才知道有幾個')
    段 = 有['全'] / 有['距']
    if 段.denominator != 1:
        return 不會('全長不是剛好幾段')
    if not 樣 & {'一圈', '只有一頭', '兩頭都沒有', '兩頭都有'}:
        return [語.行('不懂', 我, 題目沒說('題目沒說兩頭有沒有'), '')]
    if '雙排' in 樣 and 問 == '個':
        return 好((段 + 差) * 2, f'每排 {段} 段，兩頭調整 {差} 個，共兩排')
    return 好(段 + 差, f"{段} 段，{('兩頭都有，多一個' if 差 == 1 else '兩頭都沒有，少一個' if 差 else '圍一圈（只有一頭），剛好')}")
