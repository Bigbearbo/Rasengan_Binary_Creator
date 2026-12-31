# -*- coding: utf-8 -*-
from __future__ import annotations
import 尺寸句 as 法
import 螺旋語 as 語

def 問(行們: list) -> tuple | None:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角, 數們 = (語.取欄(行們, '角'), 語.取欄(行們, '數'))
    x們 = [n for n in 數們 if n['值'] == 'x']
    幾們 = [n for n in 數們 if n['值'].isdigit() and n['原字'].lower() not in ('a', 'an', 'one') and (n['怎麼跟'] != '修') and (n['跟'] in 詞)]
    if len(x們) != 1 or len(幾們) != 1 or 詞[幾們[0]['跟']]['單複'] != '多' or (詞[幾們[0]['跟']]['型別'] in ('度量', '錢', '時間')) or (詞[幾們[0]['跟']]['原形'] in ('side', 'edge', 'face', 'surface', 'corner')):
        return None
    們 = 幾們[0]['跟']
    種 = [法.說尺寸的字('屬')[詞[r['號']]['原形']] for r in 角 if r['誰'] == 們 and r['角色'] == '內' and (r['號'] in 詞) and (詞[r['號']]['原形'] in 法.說尺寸的字('屬'))]
    if len(種) == 1 and 種[0] in ('面積', '周長'):
        return (種[0], 詞[們], 幾們[0], None, None)
    單 = 詞.get(x們[0]['跟'])
    圍 = [詞[r['誰']] for r in 角 if 單 and r['號'] == 單['號'] and (r['角色'] == '內') and (r['誰'] in 詞) and 法.是圍物(詞[r['誰']]['原形'])]
    if 單 and 單['型別'] == '度量' and (len(圍) == 1) and any((r['角色'] == '處' and r['依據'].lower() == 'around' and (r['誰'] == 們) for r in 角)):
        return ('圍長', 詞[們], 幾們[0], 單, 圍[0])
    return None
