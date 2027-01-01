# -*- coding: utf-8 -*-
import 螺旋語 as 語
from 看表 import 指揮帳, 換空格

def _根(字: str) -> str:
    import 詞形
    w = 字.lower().split()[-1]
    return 詞形.幹(w) or w

def 補(行們: list, 問的: list) -> list:
    from 常識 import 集合
    詞 = {d['號']: d for d in 語.取欄(問的, '詞')}
    要 = [詞[d['跟']] for d in 語.取欄(問的, '數') if d['值'] == 'x' and d['跟'] in 詞]
    if len(要) != 1:
        return []
    部, 點名 = (要[0]['原形'].lower(), {_根(d['原字']) for d in 詞.values() if d is not 要[0]})
    帳 = 指揮帳(行們)
    if any((_根(x.字) == 部 for x in 帳.提過.values() if x.字)):
        return []
    表 = [換空格(f, 帳.填) for f in 帳.事實]
    種們 = list(dict.fromkeys((_根(帳.提過[h].字) for f in 表 if f[0] in ('量', '移轉') and len(f) > 4 for h in [f[4] if f[0] == '量' else f[5]] if isinstance(h, str) and h in 帳.提過)))
    種們 = [k for k in 種們 if k in 點名] or 種們
    出 = []
    for 種 in 種們:
        r = 集合.屬性(種, 部)
        if r['種'] != '答' or r.get('來源') == '候選' or r['值'].denominator != 1 or (not r['值']):
            return []
        出.append(語.行('查', 種, 部, str(r['值']), r['來源'], r['強度'], '整理_字典'))
    return 出

def 說成描述(查們: list) -> list:
    import 詞形通用
    return [f"Each {d['種']} has {d['值']} {(d['部'] if d['值'] == '1' else 詞形通用.生(d['部'], 'n', '多'))}." for d in 語.取欄(查們, '查')]
