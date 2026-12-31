# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from functools import lru_cache
from 基本.查 import 用處的字
我 = '算利息'

@lru_cache(None)
def 字表() -> dict:
    import 載入
    return {k: v if k == '每期' else re.compile('(?i)\\b(?:' + '|'.join(v) + ')\\b') for k, v in 載入.表('概念/算利息.json').items() if k != '說明'}

def _每什麼(底: list) -> str:
    import 螺旋語 as 語
    詞 = {d['號']: d['原形'].lower() for d in 語.取欄(底, '詞') if d['型別'] == '時間'}
    們 = [字表()['每期'][w] for d in 語.取欄(底, '字') if (w := d['原形'].lower()) in 字表()['每期']] + [詞[d['誰']] for d in 語.取欄(底, '角') if d['角色'] == '每' and d['誰'] in 詞]
    return 們[0] if 們 else ''

def 讀(句: str, 底=None) -> list:
    import 拔問
    import 先算再問
    import 螺旋語 as 語
    from . import 塗掉幾成
    表, 出, 底 = (字表(), [], 底 or [])
    塗, 們 = 塗掉幾成.塗(句, 底)
    文 = ' '.join(先算再問.句們(塗))
    問 = 句.rstrip().endswith('?') or 拔問.是問(句)
    型 = '單' if 表['單利'].search(文) else '複' if 表['複利'].search(文) else ''
    if 問:
        息 = bool(表['問息'].search(表['連本帶利'].sub('', 文)))
        if not 息 and (not 表['問全'].search(文)) or 表['問別的'].search(表['連本帶利'].sub('', 文)):
            return []
        出.append(語.行('求利息', '息' if 息 else '全', 型, '', ''))
    有息 = 'interest' in 句.lower()
    if not 問 and (有息 or (型 and 表['本金'].search(文))):
        if len(們) > 1:
            return [語.行('不懂', 我, '利率說了不只一個，或沒說', '')]
        if len(們) == 1:
            值, 字, 起 = 們[0]
            出.append(語.行('利率', str(值), _每什麼(底), 型, 字.replace(' ', ''), str(起)))
        elif not re.search('(?i)dollars? of interest\\b', 文):
            return []
    if not 問 and (not 有息) and (not 出) and (len(們) == 1) and _每什麼(底):
        import 詞形
        from 基本.查 import 變哪邊
        字 = re.search('([a-z]+)(?: by)? ?$', 文[:文.find('⟨成')])
        向 = 變哪邊(詞形.動詞原形(字[1]) or 字[1]) if 字 else ''
        原 = [d for d in 語.取欄(底, '數') if re.fullmatch('\\d+(?:\\.\\d+)?', d['值']) and d['位'] != str(們[0][2]) and re.match('[\\d$]', d['原字'])]
        if 向 and len(原) == 1:
            值, 字, 起 = 們[0]
            return [語.行('本金', 原[0]['值'], 原[0]['原字'], 原[0]['位']), 語.行('利率', str(值 if 向 == '變多' else -值), _每什麼(底), '複', 字.replace(' ', ''), str(起))]
    型別 = {d['號']: (d['型別'], d['原形'].lower()) for d in 語.取欄(底, '詞')}
    幾歲 = {int(d['位']) for d in 語.取欄(底, '字') if d['原形'].lower() == 'old'}
    修們 = 語.取欄(底, '修')
    for d in 語.取欄(底, '數'):
        尾 = 句[int(d['位']) + len(d['原字']):] if d['位'].isdigit() else ''
        是錢字 = d['原字'].startswith('$') or bool(re.match('(?i)[- ]dollars?\\b', 尾))
        種, 名 = ('錢', '') if 是錢字 else 型別.get(d['跟'], ('', ''))
        if not re.fullmatch('[\\d./]+', d['值']) or 種 not in ('錢', '時間'):
            continue
        if 種 == '錢' and (not 問) and 有息 and (not 們) and re.match('(?i)(?:[- ]dollars?)? of interest\\b', 尾):
            出.append(語.行('利率', d['值'], '元', '額', d['原字'], d['位']))
        elif 種 == '錢' and (not 問) and 表['本金'].search(文) and (not 表['又動了'].search(文)):
            出.append(語.行('本金', d['值'], d['原字'], d['位']))
        elif 種 == '錢' and (出 or 有息 or 表['本金'].search(文) or 表['又動了'].search(文)):
            return [語.行('不懂', 我, f"{d['原字']} 是哪一筆，看不出來", '')]
        elif 種 == '時間' and d['原字'].lower() not in 用處的字('一個') and (not any((0 < k - int(d['位']) < 16 for k in 幾歲))) and (出 or any((a['誰'] == d['跟'] and a['角色'] in ('久', '時') for a in 語.取欄(底, '角')))):
            時單 = next((m['修'].lower() for m in 修們 if m['號'] == d['跟'] and m['修'].lower() in {'quarter', *用處的字('一段時間')}), 名) if 名 == 'term' else 名
            出.append(語.行('存多久', d['值'], 表['每期'].get(時單, 時單), d['原字'], d['位']))
    if not 問 and 表['本金'].search(文) and (not 表['又動了'].search(文)) and (not any((語.種類(x) == '本金' for x in 出))):
        for m in re.finditer('(?i)(?<!\\d)(\\d+(?:\\.\\d+)?)-dollar\\b', 文):
            出.append(語.行('本金', m[1], m[1], str(m.start(1))))
    if not any((語.種類(x) == '存多久' for x in 出)) and (m := re.search('(?i)\\b(?:for|over|in|after) (?:an? )?(\\d+(?:\\.\\d+)?)[- ](year|month|week|day|quarter)s?\\b', 文)):
        出.append(語.行('存多久', m[1], 表['每期'].get(m[2].lower(), m[2].lower()), m[1], str(m.start(1))))
    return 出

class _不會(ValueError):
    pass

def 補(行們: list, 回條們=()) -> list:
    import 螺旋語 as 語
    try:
        值, 怎 = _算(*(語.取欄(行們, k) for k in ('本金', '利率', '存多久')), 語.取欄(行們, '求利息')[0])
    except _不會 as e:
        return [語.行('不懂', 我, str(e), '')]
    return [語.行('補好', '求利息', str(值), 怎, 我)]

def _算(本們, 率們, 久們, 求) -> tuple:
    import 換成問的單位
    if len(率們) == 1 and 率們[0]['單複'] == '額' and (len(本們) == 1) and (not 久們):
        本, 息 = (F(本們[0]['多少']), F(率們[0]['幾成']))
        return (息, f'利息 {息}') if 求['問'] == '息' else (本 + 息, f'{本} + 利息 {息}')
    久們 = [d for k, d in enumerate(久們) if (d['幾'], d['什麼']) not in [(x['幾'], x['什麼']) for x in 久們[:k]]]
    for 名, 們 in (('本金', 本們), ('利率', 率們), ('存多久', 久們)):
        if 名 == '存多久' and (not 們):
            raise _不會(f"題目沒說：過了幾 {率們[0]['每'] or 'year'}")
        if len(們) != 1:
            raise _不會(f'{名}說了 {len(們)} 次')
    本, 率, 每 = (F(本們[0]['多少']), F(率們[0]['幾成']), 率們[0]['每'] or 'year')
    倍 = 1 if 久們[0]['什麼'] == 每 else 換成問的單位.倍(久們[0]['什麼'], 每)
    if 倍 is None:
        raise _不會(f"{久們[0]['什麼']} 換不成 {每}")
    期, 型們, 問 = (F(久們[0]['幾']) * F(倍), {率們[0]['單複'], 求['單複']} - {''}, 求['問'])
    if len(型們) > 1:
        raise _不會('又說單利又說複利')
    型 = ''.join(型們)
    if not 型 and 期 != 1:
        raise _不會('單利還是複利，沒說')
    if 型 == '複' and 期.denominator != 1:
        raise _不會('複利不滿一期，怎麼算沒說')
    全 = 本 * (1 + 率) ** int(期) if 型 == '複' else 本 * (1 + 率 * 期)
    return (全 - 本, f'{本} 的利息 {期} 期') if 問 == '息' else (全, f'{本} 連本帶利 {期} 期')

def 自己交代完(行們: list) -> bool:
    import 螺旋語 as 語
    return bool(語.取欄(行們, '補好'))
