# -*- coding: utf-8 -*-
import 螺旋語 as 語
from 看表 import 指揮帳, 換空格
交接版 = 1

def 讀(問的: list, 行們: list, 回=None) -> list:
    數 = [d for d in 語.取欄(問的, '數') if d['值'] == 'x' and d['怎麼跟'] == '幾個']
    詞 = {d['號']: d for d in 語.取欄(問的, '詞')}
    那裡 = [詞[r['誰']] for r in 語.取欄(問的, '角') if r['角色'] == '主' and r['依據'] == '在那裡' and (r['誰'] in 詞)]
    if len(數) != 1 or 數[0]['跟'] not in 詞 or len(那裡) != 1:
        return []
    帳 = 指揮帳(行們)
    表 = [換空格(f, 帳.填) for f in 帳.事實]
    找 = lambda d: [x.號 for x in 帳.提過.values() if x.字.lower() in (d['原字'].lower(), d['原形'].lower())]
    處, 物 = (找(那裡[0]), 找(詞[數[0]['跟']]))
    if len(處) != 1 or len(物) != 1:
        return []
    處, 物 = (處[0], 物[0])
    說物 = [f for f in 表 if 物 in f[3:]]
    放 = [f for f in 表 if f[0] == '移轉' and f[4] == 處]
    if len(說物) != 1 or 說物[0][0] != '量' or len(放) != 1 or any((處 in f[3:] for f in 表 if f is not 放[0] and f[0] != '做')):
        return []
    裝 = 放[0][5]
    if 說物[0][3] != 裝 or str(放[0][6]) != '1' or 帳.提過[裝].類 != '容器' or any((裝 in f[3:] for f in 表 if f not in (放[0], 說物[0]) and f[0] != '做')):
        return []
    return [語.行('問格', 說物[0][1], '值', '整理_在哪裡')]
