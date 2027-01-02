# -*- coding: utf-8 -*-
import 拆兩句
import 接基本行
import 螺旋語 as 語
from 基本.查 import 字的用處

def _只是強調(句: str, 行們: list, 數: dict, 位: int) -> bool:
    前 = 句[:位].split()[-1:]
    if 前 and (字的用處(前[0].lower().strip(',')) & {'一個都沒有', '大約', '沒做'} or 前[0].lower().endswith(('ly', 'not', 'most'))):
        return False
    角 = 語.取欄(行們, '角')
    主 = any((r['角色'] == '主' and r['誰'] == 數['跟'] and (r['依據'] != '被動的主詞') for r in 角))
    別的 = [n for n in 語.取欄(行們, '數') if n['跟'] != 數['跟'] and n['值'] not in ('1', 'all')]
    if any((d['哪種'] == '每一個' for d in 語.取欄(行們, '用處'))) and 主:
        return False
    說了怎麼算 = any((r['角色'] in ('每', '共') for r in 角))
    錢 = {d['號'] for d in 語.取欄(行們, '詞') if d['型別'] == '錢'}
    if 前 == ['and']:
        return False
    if any((r['角色'] == '處' and r['誰'] == 數['跟'] for r in 角)):
        return False
    return not 主 or not 別的 or 說了怎麼算 or all((n['跟'] in 錢 for n in 別的))

def 拆(句: str) -> list:
    if 'all ' not in 句.lower() or 句.rstrip().endswith('?'):
        return []
    行們 = 接基本行.基本行(句)
    數們 = [n for n in 語.取欄(行們, '數') if n['位']]
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    for u in 語.取欄(行們, '用處'):
        if u['哪種'] != '全部' or u['原字'].lower() != 'all' or (not u['位']):
            continue
        位, 止 = (int(u['位']), int(u['位']) + len('all '))
        數 = next((n for n in 數們 if int(n['位']) == 止 and n['值'] not in ('x', 'all')), None)
        if 數 and 數['跟'] in 詞 and (詞[數['跟']]['型別'] == '度量') and 句[:位].endswith(', '):
            return 拆兩句.寫(句, [(0, 位), 'each ', (止, len(句))])
        if 數 and _只是強調(句, 行們, 數, 位):
            return 拆兩句.寫(句, [(0, 位), (止, len(句))])
        全 = next((n for n in 數們 if int(n['位']) == 位), None)
        if 全 and 詞.get(全['跟'], {}).get('型別') == '時間' and (句[止 + len(詞[全['跟']]['原字']):].strip() == '.') and (len(數們) == 2) and (not any((r['角色'] == '每' for r in 語.取欄(行們, '角')))):
            return 拆兩句.寫(句, [(0, 位), 'in total.'])
        幾成 = 全 and any((n['跟'] == 全['跟'] and n['怎麼跟'] == '其中' and (int(n['位']) < 位) for n in 數們))
        if 幾成 and (not 數) and 句[:位].endswith(' of ') and (int(詞.get(全['跟'], {}).get('位') or -1) == 止):
            return 拆兩句.寫(句, [(0, 位), 'the ', (止, len(句))])
    return []
