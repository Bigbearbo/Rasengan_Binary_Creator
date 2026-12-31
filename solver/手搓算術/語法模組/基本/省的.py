# -*- coding: utf-8 -*-
import re
from fractions import Fraction
import 螺旋語 as 語
_不算 = ('度量', '時間', '錢')
_是數 = re.compile('\\d+(?:[./]\\d+)?')

def 是什麼(行們: list) -> list:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    動 = {d['號']: d for d in 語.取欄(行們, '動')}
    角 = 語.取欄(行們, '角')
    數們 = sorted((d for d in 語.取欄(行們, '數') if d['位'] and _是數.fullmatch(d['值'])), key=lambda d: int(d['位']))
    在前 = {d['誰'] for d in 角 if d['角色'] in ('內', '處', '從')}
    做了 = lambda 號: {(動[r['號']]['原形'], '有' if r['依據'] == '那裡有' else '受' if r['角色'] == '帶' and r['依據'] == 'with' else r['角色']) for r in 角 if r['誰'] == 號 and 號 and (r['號'] in 動)}
    各 = {d['跟'] for d in 語.取欄(行們, '數') if d['值'] == 'each'}
    省做 = {r['號'] for d in 數們 if d['怎麼跟'] == '省略' for r in 角 if d['跟'] and r['誰'] == d['跟'] and (r['角色'] == '主') and (r['依據'] != '那裡有') and any((x['誰'] in 詞 and x['角色'] == '受' for x in 角 if x['號'] == r['號']))}
    出 = []
    for d in 數們:
        if d['怎麼跟'] != '省略' or d['原字'].startswith('$'):
            continue
        做 = [r for r in 角 if r['誰'] == d['跟'] and d['跟']]
        if any((r['角色'] in ('價', '時', '久', '每') or r['依據'] in ('by', 'at', 'than') for r in 做)):
            continue
        前們 = [x for x in 數們 if int(x['位']) < int(d['位']) and x['怎麼跟'] in ('幾個', '其中') and (x['跟'] in 詞) and (int(詞[x['跟']]['位']) > int(x['位']))]
        成 = '/' in d['值'] or '%' in d['原字'] or 'percent' in d['原字']
        平行 = [x for x in 前們 if 做了(x['跟']) & 做了(d['跟']) and x['原字'].lower() not in ('a', 'an')] if not 成 else []
        if 平行:
            出.append(語.行('省的', d['跟'], 平行[-1]['跟'], '另外的', 平行[-1]['原字'], d['位']))
            continue
        群們 = [x for x in 前們 if 詞[x['跟']]['型別'] not in _不算 and x['原字'].lower() not in ('a', 'an', 'one') and (x['跟'] not in 各) and (not any((r['號'] in 省做 for r in 角 if r['誰'] == x['跟'])))]
        主 = next((r for r in 做 if r['角色'] == '主' and r['依據'] != '那裡有' or r['依據'] == '被動的主詞'), None)
        if 主 and len({x['跟'] for x in 群們}) == 1 and (成 or Fraction(d['值']) <= Fraction(群們[0]['值'])) and ('內' not in {r['角色'] for r in 角 if r['號'] == 群們[0]['跟']}):
            出.append(語.行('省的', d['跟'], 群們[0]['跟'], '裡面的', 群們[0]['原字'], d['位']))
    return 出
