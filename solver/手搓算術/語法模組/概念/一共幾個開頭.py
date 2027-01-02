# -*- coding: utf-8 -*-
import 拆兩句
import 接基本行
import 螺旋語 as 語
_一起 = 'together'
_頭 = 'A total of '

def _一起多少錢(句: str) -> list:
    行們 = 接基本行.基本行(句)
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角 = 語.取欄(行們, '角')
    共 = [r for r in 角 if r['角色'] == '共']
    主 = [r['誰'] for r in 角 if r['角色'] == '主']
    錢 = [r['誰'] for r in 角 if r['角色'] == '受' and 詞.get(r['誰'], {}).get('型別') == '錢']
    幾 = {n['跟'] for n in 語.取欄(行們, '數') if n['怎麼跟'] == '幾個' and n['值'].isdigit() and (int(n['值']) > 1)}
    字 = next((d for d in 語.取欄(行們, '字') if 共 and d['號'] == 共[0]['誰']), None)
    if len(共) != 1 or len(主) != 1 or len(錢) != 1 or (主[0] not in 幾) or (詞[主[0]]['型別'] == '人') or (not 字) or (字['原形'] != _一起) or (len(語.取欄(行們, '動')) != 1):
        return []
    起 = int(字['位'])
    止 = 起 + len(字['原字'])
    return 拆兩句.寫(句, [(0, 起 - 1), (止, len(句.rstrip(' .'))) if 止 < len(句.rstrip(' .')) else '', ' in total'])

def 拆(句: str) -> list:
    if _一起 in 句:
        return _一起多少錢(句)
    if not 句.startswith(_頭) or not 句[len(_頭):len(_頭) + 1].isdigit():
        return []
    行們 = 接基本行.基本行(句[len(_頭):])
    有數 = {n['跟'] for n in 語.取欄(行們, '數')}
    動 = min((int(v['位']) for v in 語.取欄(行們, '動') if v['位']), default=0)
    前 = {d['號'] for d in 語.取欄(行們, '詞') if d['位'] and int(d['位']) < 動}
    if not 前 or any((前 & set(p['號們'].split('、')) - 有數 for p in 語.取欄(行們, '並列'))):
        return []
    return 拆兩句.寫(句, [(len(_頭), len(句))])
