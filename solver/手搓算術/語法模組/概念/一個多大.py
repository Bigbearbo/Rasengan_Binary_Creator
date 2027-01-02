# -*- coding: utf-8 -*-
import 單位換算
import 帶多大
import 拆兩句
import 接基本行
import 螺旋語 as 語
import 詞形
import 詞形通用
from 基本.查 import 字的用處

def _怎麼說(單: str, 物: str) -> tuple | None:
    u = 單位換算.單位(詞形.單(單))
    if u and u.dim.startswith('重量'):
        return ('weighs', '')
    if u and u.dim.startswith('長度') and 帶多大.是長條的(物):
        return ('is', ' long')
    return None

def _修飾頭(行們: list, d: dict) -> int:
    return min([int(d['位']), *(int(m['位']) for m in 語.取欄(行們, '修') if m['號'] == d['號'] and m['位'] and (int(m['位']) < int(d['位'])))])

def _每個多大(句: str, 行們: list, 詞: dict, 數們: list) -> list:
    for 幾 in 數們:
        d = 詞.get(幾['跟'])
        if not d or 幾['怎麼跟'] != '幾個' or (not 幾['值'].isdigit()) or (int(幾['值']) < 2) or (not 幾['位']) or any((r['號'] == d['號'] and r['角色'] == '內' for r in 語.取欄(行們, '角'))):
            continue
        起, 止, 名 = (int(幾['位']) + len(幾['原字']) + 1, int(d['位']), 詞形.單(d['原字']))
        大們 = [n for n in 數們 if n is not 幾 and n['位'] and (起 <= int(n['位']) < 止) and n['值'].replace('.', '', 1).isdigit()]
        if len(大們) != 1:
            continue
        大 = 大們[0]
        後 = 句[int(大['位']) + len(大['原字']):止]
        字們 = 後.replace('-', ' ').split()
        if not 後.startswith('-') or not 字們:
            continue
        尾 = 句.index(字們[-1], int(大['位'])) + len(字們[-1])
        單 = (int(大['位']) + len(大['原字']) + 1, int(大['位']) + len(大['原字']) + 1 + len(字們[0]))
        複 = 詞形通用.生(句[slice(*單)], 'n', '複') if 大['值'] != '1' else 句[slice(*單)]
        數 = (int(大['位']), int(大['位']) + len(大['原字']))
        前 = [(0, int(大['位'])), (尾 + 1, len(句))]
        if len(字們) == 1 and (說 := _怎麼說(字們[0], 名)):
            return 拆兩句.寫(句, 前, [f'Each {名} {說[0]} ', 數, f' {複}{說[1]}.'])
    return []

def _那個多大(句: str, 行們: list, 詞: dict, 數們: list) -> list:
    角 = 語.取欄(行們, '角')
    for r in 角:
        物, 量 = (詞.get(r['號']), 詞.get(r['誰']))
        if r['角色'] != '內' or r['依據'] != 'of' or (not 物) or (not 量) or (量['型別'] != '度量') or any((q['號'] == 量['號'] and q['角色'] == '內' for q in 角)):
            continue
        幾 = [n for n in 數們 if n['跟'] == 量['號'] and n['怎麼跟'] == '幾個' and n['值'].replace('.', '', 1).isdigit()]
        一 = [n for n in 數們 if n['跟'] == 物['號'] and n['值'] == '1' and n['位']]
        說 = _怎麼說(量['原形'], 物['原形'])
        if len(幾) != 1 or len(一) != 1 or (not 說) or (not any((q['角色'] == '比' and q['誰'] == 物['號'] for q in 角))):
            continue
        頭, 物止, 量止 = (_修飾頭(行們, 物), int(物['位']) + len(物['原字']), int(量['位']) + len(量['原字']))
        return 拆兩句.寫(句, [(0, 物止), (量止, len(句))], ['The ', (頭, 物止), f' {說[0]} ', (int(幾[0]['位']), 量止), f'{說[1]}.'])
    return []

def _後面各多長(句: str, 行們: list, 詞: dict, 數們: list) -> list:
    for 數 in 數們:
        量 = 詞.get(數['跟'])
        各 = next((n for n in 數們 if n['跟'] == 數['跟'] and {'每一個', '全部'} & 字的用處(n['值']) and n['位']), None)
        if not 量 or 量['型別'] != '度量' or (not 各) or (not 數['位']) or (int(數['位']) != int(各['位']) + len(各['原字']) + 1) or (not 句[:int(各['位'])].endswith(', ')):
            continue
        後 = 句[int(量['位']) + len(量['原字']):].strip(' .')
        u = 單位換算.單位(詞形.單(量['原字']))
        裝的 = {r['誰'] for r in 語.取欄(行們, '角') if r['角色'] == '內'}
        數過 = [詞[n['跟']] for n in 數們 if n['怎麼跟'] == '幾個' and n['值'].isdigit() and (int(n['值']) > 1) and (n['跟'] in 詞) and (int(詞[n['跟']]['位']) < int(各['位'])) and (n['跟'] not in 裝的)]
        if not u or not u.dim.startswith('長度') or len(後.split()) != 1 or (not 後.isalpha()) or (len(數過) != 1):
            continue
        return 拆兩句.寫(句, [(0, int(各['位']) - 2)], [f"Each {詞形.單(數過[0]['原字'])} is ", (int(數['位']), len(句))])
    return []

def _量的名字在後面(句: str, 行們: list, 詞: dict) -> list:
    from 詞網帳 import wn
    角 = 語.取欄(行們, '角')
    是 = [r for r in 角 if r['角色'] == '主' and r['寫的'] == '是什麼樣' and any((q['號'] == r['號'] and q['角色'] == '樣' and (詞.get(q['誰'], {}).get('型別') in ('度量', '時間')) for q in 角))]
    for r in 是:
        名 = 詞.get(r['誰'])
        前 = next((m for m in 語.取欄(行們, '修') if 名 and m['號'] == 名['號'] and m['位'] and (int(m['位']) + len(m['修']) + 1 == int(名['位']))), None)
        if not 前 or 'measure' not in 名['屬於'].split() or wn.synsets(前['修'], 'a') or (not wn.synsets(前['修'], 'n')) or (句[:int(前['位'])] != 'The '):
            continue
        甲 = (int(前['位']), int(前['位']) + len(前['修']))
        乙 = (int(名['位']), int(名['位']) + len(名['原字']))
        return 拆兩句.寫(句, ['The ', 乙, ' of the ', 甲, (乙[1], len(句))])
    return []

def 拆(句: str) -> list:
    if 句.rstrip().endswith('?'):
        return []
    if not any((c.isdigit() for c in 句)) or 'x' in 句.split():
        行們 = 接基本行.基本行(句)
        return _量的名字在後面(句, 行們, {d['號']: d for d in 語.取欄(行們, '詞') if d['位']})
    行們 = 接基本行.基本行(句)
    詞, 數們 = ({d['號']: d for d in 語.取欄(行們, '詞') if d['位']}, 語.取欄(行們, '數'))
    return _後面各多長(句, 行們, 詞, 數們) or _每個多大(句, 行們, 詞, 數們) or _那個多大(句, 行們, 詞, 數們) or _量的名字在後面(句, 行們, 詞)
