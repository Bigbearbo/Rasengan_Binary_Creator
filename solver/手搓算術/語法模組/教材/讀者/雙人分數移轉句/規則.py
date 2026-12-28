# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
import 子表
import 教材
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = _表['名']
_給詞 = _表['動詞表']['給出']
_分子 = _表['分子詞']
_分母 = _表['分母詞']
_整數 = _表['整數詞']

def _詞正(詞們: list[str]) -> str:
    return '(?:' + '|'.join((re.escape(w) for w in sorted(詞們, key=len, reverse=True))) + ')'
_V_GIVE = _詞正(_給詞)
_NUM_W = _詞正(list(_分子.keys()))
_DEN_W = _詞正(list(_分母.keys()))
_INT_W = _詞正(list(_整數.keys()))
_FRAC_PAT = f'(?:(?P<fnum>\\d+)\\s*/\\s*(?P<fden>\\d+)|(?P<pct_n>\\d+(?:\\.\\d+)?)\\s*(?:%|percent)|(?P<pct_w>{_INT_W})\\s*(?:%|percent)|(?P<wnum>{_NUM_W})[\\s-]+(?P<wden>{_DEN_W})|(?P<bare_half>half))'
_RE_雙人分移 = re.compile(f'^(?:(?:Then|Next|Later|After\\s+that|Afterwards|Finally|Now),?\\s+)?(?P<donor>[A-Z][a-z]+)\\s+(?P<verb>{_V_GIVE})\\s+(?P<frac>{_FRAC_PAT})\\s+of\\s+(?:(?:his|her|their|the)\\s+)?(?:(?P<rem>remaining|leftover)\\s+)?(?P<obj>them|the\\s+rest|the\\s+remaining|[a-z]+)\\s+to\\s+(?P<recip>[A-Z][a-z]+)\\.?\\s*$', re.I)

def _解分數(m: re.Match) -> F | None:
    if m.group('fnum') and m.group('fden'):
        d = int(m.group('fden'))
        if d == 0:
            return F(0)
        return F(int(m.group('fnum')), d)
    if m.group('pct_n'):
        return F(m.group('pct_n')) / 100
    if m.group('pct_w'):
        return F(_整數[m.group('pct_w').lower()], 100)
    if m.group('wnum') and m.group('wden'):
        return F(_分子[m.group('wnum').lower()], _分母[m.group('wden').lower()])
    if m.group('bare_half'):
        return F(1, 2)
    return None

def _解物品(讀者, obj_raw: str, 給方: str, M) -> str | None:
    low = re.sub('\\s+', ' ', obj_raw.strip().lower())
    if low in ('them', 'the rest', 'the remaining'):
        items = [w for p, w in 讀者.見 if p == 給方]
        if len(items) == 1:
            return items[0]
        if 讀者.物最近 and (給方, 讀者.物最近) in 讀者.見:
            return 讀者.物最近
        return None
    w = M._幹(low)
    if (給方, w) in 讀者.見:
        return w
    return w

def 讀句(讀者, 句號: int, 句: str):
    import 每句出事實 as M
    s = 句.strip()
    m = _RE_雙人分移.match(s)
    if not m:
        return '不歸：不是雙人分數移轉句'
    收方原 = m.group('recip').strip()
    if not re.fullmatch('[A-Z][a-z]+', 收方原):
        return '不歸：接收方非具名對象'
    if 收方原.lower() in ('him', 'her', 'them', 'it', 'everyone', 'charity', 'school', 'store', 'shop'):
        return '不歸：接收方非獨立具名人物'
    frac = _解分數(m)
    if frac is None:
        return '不歸：分數片語無法解析'
    if frac <= 0 or frac > 1:
        return f'【規則守門】雙人分數移轉比例（{frac}）不在 (0, 1] 範圍內，拒答'
    給方 = 讀者.主(m.group('donor'))
    if not 給方:
        return '【規則守門】雙人分數移轉的給出方無法對應唯一帳主，不猜'
    收方 = 讀者.主(收方原) or 收方原
    if 收方 == 給方:
        return '【規則守門】雙人分數移轉的給出方與接收方為同一人，拒答'
    物幹 = _解物品(讀者, m.group('obj'), 給方, M)
    if not 物幹 or (給方, 物幹) not in 讀者.見:
        return f'【規則守門】雙人分數移轉給出方（{給方}）沒有對應物品帳目，不猜'
    簿 = 讀者.簿
    人給 = 簿.人號(給方)
    人收 = 簿.人號(收方)
    物號 = 簿.物號(物幹)
    t_prev = 讀者.t
    if (收方, 物幹) not in 讀者.見:
        讀者.見.add((收方, 物幹))
        提過 = re.search('\\b' + re.escape(收方) + "\\b(?:'s [a-z]+)? (?:has|had|have|owns|owned|keeps|kept|holds|held|saved|starts? with|started with)\\b", re.sub('[^.!?]*\\?', '', getattr(讀者, '原文', '') or ''))
        名0 = 簿.新量名('x')
        簿.量名[名0] = None
        簿.事實.append(('量', f'S{句號}.0', 0, 人收, 物號, 名0))
        簿.量角色[名0] = {'句': 句號, '文': '', '角色': '起始', '由': [], '預設候選': not 提過}
    g = 簿.新量名('分移')
    簿.量名[g] = None
    讀者.t += 1
    t_now = 讀者.t
    id_cmp = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', id_cmp, t_now, g, f'{人給}.{物號}@t{t_prev}', 物號, '倍', frac))
    id_mv = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('移轉', id_mv, t_now, 人給, 人收, 物號, g))
    數們 = M._數們(s)
    if 數們:
        for idx_x, x in enumerate(數們):
            讀者.登記(句號, x, f'比較@t{t_now}', 給方, 物幹, '分數移轉比例', id_cmp if idx_x == 0 else id_mv)
    else:
        簿.行角色[id_cmp] = f'''角色=分數移轉比例 句{句號} "{m.group('frac')}"'''
        簿.行角色[id_mv] = f'角色=分數移轉 句{句號} "{s}"'
    表 = 子表.取(簿)
    表.記('雙人分數移轉', ('人', 人收), '收到量', g, 句號, 物號=物號, 註=f'{給方}->{收方}')
    既有 = 表.查('雙人分數移轉', ('人', 人收), '收到量')
    收名正 = re.escape(收方)
    問型 = [f'\\b(?:does|did)\\s+{收名正}\\s+(?:receive|get)\\b']
    標們 = list(getattr(讀者, '教材問標', None) or [])
    if len(既有) == 1:
        標們.append({'問型': 問型, '量': g})
    else:
        標們 = [項 for 項 in 標們 if 項.get('問型') != 問型]
        標們.append({'問型': 問型, '拒因': f'【規則守門】{收方} 有多筆分數移轉收入，未指明問哪一筆'})
    讀者.教材問標 = 標們
    教材.註(簿, id_cmp, _名)
    教材.註(簿, id_mv, _名)
    讀者.末名 = 給方
    讀者.次名 = 收方
    讀者.物最近 = 物幹
    return None
