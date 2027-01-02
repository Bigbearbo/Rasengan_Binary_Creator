# -*- coding: utf-8 -*-
import 螺旋語 as 語
from 看表 import 指揮帳, 換空格
交接版 = 1

def 讀(問的: list, 行們: list, 回=None) -> list:
    from 基本.查 import 字的用處
    數 = [d for d in 語.取欄(問的, '數') if d['值'] == 'x' and d['怎麼跟'] == '幾個']
    詞 = {d['號']: d for d in 語.取欄(問的, '詞')}
    角 = 語.取欄(問的, '角')
    動 = [d for d in 語.取欄(問的, '動') if '說要幾個' in 字的用處(d['原形'])]
    if len(數) != 1 or len(動) != 1 or 數[0]['跟'] not in 詞:
        return []
    物 = 數[0]['跟']
    誰 = [r['誰'] for r in 角 if r['號'] == 動[0]['號'] and r['角色'] == '主' and (r['誰'] in 詞)]
    if not any((r['號'] == 動[0]['號'] and r['角色'] == '受' and (r['誰'] == 物) for r in 角)) or any((d['哪種'] in ('又一份', '其餘', '剩下來') for d in 語.取欄(問的, '用處'))):
        return []
    帳 = 指揮帳(行們)
    表 = [換空格(f, 帳.填) for f in 帳.事實]
    名 = lambda d: {d['原字'].lower(), d['原形'].lower()}
    裝 = [詞[r['誰']] for r in 角 if r['號'] == 物 and r['角色'] == '內' and (r['誰'] in 詞)]

    def 是它(號):
        前, _, 後 = 帳.提過[號].字.lower().partition(' of ') if 號 in 帳.提過 else ('', '', '')
        return 前 in 名(詞[物]) and (not 裝 or 後 in 名(裝[0]))
    要 = [f for f in 表 if f[0] == '目標' and 是它(f[4])]
    if len(要) != 1 or any((f is not 要[0] and any((isinstance(x, str) and 是它(x) for x in f[3:])) for f in 表)):
        return []
    if 誰 and (要[0][3] not in 帳.提過 or 帳.提過[要[0][3]].字.lower() not in 名(詞[誰[0]])):
        return []
    return [語.行('問格', 要[0][1], '值', '整理_要幾個')]
