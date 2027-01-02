# -*- coding: utf-8 -*-
import 拆兩句
import 接基本行
import 螺旋語 as 語
from 基本 import 查

def 拆(句: str) -> list:
    if 'belonging to ' not in 句:
        return []
    行們 = 接基本行.基本行(句)
    動, 詞 = ({d['號']: d for d in 語.取欄(行們, '動')}, {d['號']: d for d in 語.取欄(行們, '詞')})
    角 = 語.取欄(行們, '角')
    for 號, v in 動.items():
        物 = next((詞[r['誰']] for r in 角 if r['號'] == 號 and r['角色'] == '主' and (r['誰'] in 詞)), None)
        人 = next((詞[r['誰']] for r in 角 if r['號'] == 號 and r['角色'] == '到' and (r['誰'] in 詞)), None)
        if v['原形'] != 'belong' or not 物 or (not 人) or (人['型別'] != '人'):
            continue
        主動 = [k for k in 動 if any((r['號'] == k and r['角色'] == '受' and (r['誰'] == 物['號']) for r in 角))]
        起 = int(物['位'])
        if len(主動) != 1 or 查.動作類(動[主動[0]]['原形']) not in ('拿到', '交出去') or (not any((n['跟'] == 物['號'] and n['值'].isdigit() for n in 語.取欄(行們, '數')))) or 句[起 + len(物['原字']):int(v['位'])].strip():
            continue
        止 = int(人['位']) + len(人['原字'])
        return 拆兩句.寫(句, [(0, 起), 'of ', (int(人['位']), 止), "'s ", (起, 起 + len(物['原字'])), (止, len(句))])
    return []
