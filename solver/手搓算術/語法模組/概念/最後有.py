# -*- coding: utf-8 -*-
import 螺旋語 as 語
from 基本.查 import 用處的字

def _料(句: str) -> tuple:
    import 接基本行
    行 = 接基本行.基本行(句)
    return tuple((語.取欄(行, k) for k in ('詞', '代', '動', '角', '數')))

def _尾(d: dict) -> int:
    return int(d['位']) + len(d['原字'])

def 剩下幾個(句: str) -> list:
    import 拆兩句
    if 句.rstrip().endswith('?') or not 句.isascii():
        return []
    詞們, 代們, 動們, 角們, 數們 = _料(句)
    名 = {d['號']: d for d in (*詞們, *代們)}
    if len(動們) != 1 or 動們[0]['情形'] != '發生':
        return []
    動 = 動們[0]
    角 = {(r['角色'], r['依據']): r['誰'] for r in 角們 if r['號'] == 動['號']}
    被 = 動['原形'] == 'leave' and 角.get(('受', '被動的主詞'))
    主 = 名.get(被 or (動['原形'] in 用處的字('到最後') and 角.get(('主', '主詞'))))
    物 = 名.get(角.get(('帶', 'with')))
    數 = next((n for n in 數們 if 物 and n['跟'] == 物['號'] and (n['怎麼跟'] == '幾個') and n['值'].isdigit() and (n['原字'].lower() not in ('a', 'an'))), None)
    if not 主 or not 數 or 物.get('型別') in ('人', '時間') or (not _尾(主) <= int(動['位']) < int(數['位']) < int(物['位'])):
        return []
    return 拆兩句.寫(句, [(0, _尾(主)), ' had ', (int(數['位']), _尾(物)), ' left' if 被 else '', (_尾(物), len(句))])

def 數到了(句: str) -> list:
    import 拆兩句
    詞們, _, 動們, 角們, 數們 = _料(句)
    if 句.rstrip().endswith('?') or not 動們 or 動們[0]['原形'] not in 用處的字('數到'):
        return []
    前 = {w.strip(',').lower() for w in 句[:int(動們[0]['位'])].split()}
    物 = [d for d in 詞們 if d['單複'] == '多' and int(d['位']) < int(動們[0]['位'])]
    後 = [n for n in 數們 if int(n['位']) > int(動們[0]['位'])][:1]
    if not 前 & {*用處的字('數量的名字')} or len(物) != 1 or (not 後) or (not 後[0]['值'].isdigit()) or (句[_尾(後[0]):].strip(' .').split(' ')[0].lower() not in ('', 'after')) or (_尾(物[0]) + 1 != int(動們[0]['位'])):
        return []
    return 拆兩句.寫(句, ['There were ', (int(後[0]['位']), _尾(後[0])), ' ', (int(物[0]['位']), _尾(物[0])), (_尾(後[0]), len(句))])

def 做過才有(句: str) -> list:
    import 拆兩句
    import 詞形
    逗 = 句.find(', having ')
    if 逗 < 0 or 句.rstrip().endswith('?'):
        return []
    詞們, 代們, 動們, 角們, _ = _料(句)
    名 = {d['號']: d for d in (*詞們, *代們)}
    後 = [d for d in 動們 if int(d['位']) >= 逗 + 9]
    前 = [d for d in 動們 if int(d['位']) < 逗]
    主 = {r['誰'] for r in 角們 if r['角色'] == '主' and r['號'] in {d['號'] for d in (*前, *後)}}
    if len(前) != 1 or len(後) != 1 or len(主) != 1 or (not (誰 := 名.get(主.pop()))) or (int(後[0]['位']) != 逗 + 9) or (_尾(誰) > int(前[0]['位'])):
        return []
    過 = 詞形.動詞變化(後[0]['原形']).get('過') or 後[0]['原字']
    return 拆兩句.寫(句, [(0, _尾(誰)), f' {過}', (_尾(後[0]), len(句))], [(0, 逗)])
