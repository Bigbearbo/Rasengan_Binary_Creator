# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = _表['名']

def _判向(verb: str) -> str | None:
    v = verb.lower()
    vt = _表['動詞表']
    if v in vt['得']:
        return '得'
    if v in vt['失']:
        return '失'
    return None

def _單數單位(u: str) -> str:
    s = u.strip().lower()
    return s[:-1] if s.endswith('s') else s

def _解主詞(讀者, raw_a: str, 物幹: str | None=None) -> str | None:
    if raw_a.lower() not in set(_表.get('代詞表') or []):
        return raw_a
    if 物幹:
        候 = sorted({p for p, w in getattr(讀者, '見', set()) if w == 物幹 and p})
        if len(候) == 1:
            return 候[0]
    全人 = sorted({p for p, _ in getattr(讀者, '見', set()) if p})
    if len(全人) == 1:
        return 全人[0]
    return None

def _保起帳(讀者, 句號: int, 主: str, 物幹: str):
    import 教材
    if (主, 物幹) in 讀者.見:
        return
    讀者.見.add((主, 物幹))
    簿 = 讀者.簿
    提過 = re.search('\\b' + re.escape(主) + "\\b(?:'s [a-z]+)? (?:has|had|have|owns|owned|keeps|kept|holds|held|saved|starts? with|started with)\\b", re.sub('[^.!?]*\\?', '', getattr(讀者, '原文', '') or ''))
    xm = 簿.新量名('x')
    簿.量名[xm] = None
    id0 = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('量', id0, 0, 簿.人號(主), 簿.物號(物幹), xm))
    簿.量角色[xm] = {'句': 句號, '文': '', '角色': '起始', '由': [], '預設候選': not 提過}
    教材.註(簿, id0, _名)

def _寫週期率移轉(讀者, 句號: int, 主: str, 物幹: str, 向: str, x_n, x_m, 句_n: int):
    import 教材
    _保起帳(讀者, 句號, 主, 物幹)
    簿 = 讀者.簿
    物號 = 簿.物號(物幹)
    總 = 簿.新量名('總')
    簿.量名[總] = None
    id_r = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('率', id_r, 讀者.t, 總, x_m[2], 物號, x_n[2]))
    讀者.登記(句_n, x_n, 總, 主, 物幹, '週期率', id_r)
    讀者.登記(句號, x_m, 總, 主, 物幹, '持續時長', id_r)
    教材.註(簿, id_r, _名)
    讀者.t += 1
    人號 = 簿.人號(主)
    a, b = ('外', 人號) if 向 == '得' else (人號, '外')
    id_mv = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('移轉', id_mv, 讀者.t, a, b, 物號, 總))
    簿.行角色[id_mv] = f'''角色={('收到' if 向 == '得' else '給出')} 句{句號} "{總}"'''
    教材.註(簿, id_mv, _名)
    讀者.物最近 = 物幹

def 讀句(讀者, 句號: int, 句: str):
    import 教材
    import 每句出事實 as M
    s = 句.strip()
    正則 = _表['正則']
    if re.match(正則['模糊時長守門'], s, re.I):
        return '【規則守門】時間片語缺少明確時長數量（如 several / some），不猜數值'
    m = re.match(正則['週期率同句'], s)
    if m:
        向 = _判向(m.group('v'))
        if 向:
            u1, u2 = (_單數單位(m.group('u1')), _單數單位(m.group('u2')))
            if u1 != u2:
                return f'【規則守門】週期單位（{u1}）與持續時長單位（{u2}）不一致，不猜換算'
            數們 = M._數們(s)
            if len(數們) != 2:
                return '不歸：週期率同句要恰好兩個數'
            物幹 = M._幹(m.group('item'))
            主 = _解主詞(讀者, m.group('a'), 物幹)
            if not 主:
                return '【規則守門】週期率句的代詞主詞無法對應唯一帳主'
            _寫週期率移轉(讀者, 句號, 主, 物幹, 向, 數們[0], 數們[1], 句號)
            return None
    m = re.match(正則['週期率單句'], s)
    if m:
        向 = _判向(m.group('v'))
        句們 = getattr(讀者, '句們', None) or []
        有後續 = any((re.match(正則['經時長後續'], nxt.strip()) for nxt in 句們[句號 + 1:-1]))
        if 向 and 有後續:
            數們 = M._數們(s)
            if len(數們) != 1:
                return '不歸：週期率單句要恰好一個數'
            物幹 = M._幹(m.group('item'))
            主 = _解主詞(讀者, m.group('a'), 物幹)
            if not 主:
                return '【規則守門】週期率句的代詞主詞無法對應唯一帳主'
            _保起帳(讀者, 句號, 主, 物幹)
            讀者._時間率 = {'主': 主, '物': 物幹, '向': 向, '數': 數們[0], '期': _單數單位(m.group('u1')), '句': 句號}
            return None
    m = re.match(正則['經時長後續'], s)
    if m and getattr(讀者, '_時間率', None):
        pending = 讀者._時間率
        向2 = _判向(m.group('v'))
        if 向2:
            u2 = _單數單位(m.group('u2'))
            if u2 != pending['期']:
                return f"【規則守門】週期單位（{pending['期']}）與經過時長單位（{u2}）不一致，不猜換算"
            數們 = M._數們(s)
            if len(數們) != 2:
                return '不歸：經時長後續事件要恰好兩個數'
            x_m, x_n2 = (數們[0], 數們[1])
            _寫週期率移轉(讀者, 句號, pending['主'], pending['物'], pending['向'], pending['數'], x_m, pending['句'])
            讀者._時間率 = None
            物幹2 = M._幹(m.group('item'))
            主2 = _解主詞(讀者, m.group('a'), 物幹2) or pending['主']
            if 向2 == '得':
                讀者.移轉(句號, x_n2, '外', 主2, 物幹2, '收到')
            else:
                讀者.移轉(句號, x_n2, 主2, '外', 物幹2, '給出')
            教材.註(讀者.簿, 讀者.簿.事實[-1][1], _名)
            return None
    m = re.match(正則['時刻前綴事件'], s)
    if m:
        向 = _判向(m.group('v'))
        if 向:
            數們 = M._數們(s)
            if not 數們:
                return '不歸：時刻前綴事件沒有數'
            x_n = 數們[-1]
            物幹 = M._幹(m.group('item'))
            主 = _解主詞(讀者, m.group('a'), 物幹)
            if not 主:
                return '【規則守門】時刻前綴事件代詞主詞無法對應唯一帳主'
            if 向 == '得':
                讀者.移轉(句號, x_n, '外', 主, 物幹, '收到')
            else:
                讀者.移轉(句號, x_n, 主, '外', 物幹, '給出')
            id_mv = 讀者.簿.事實[-1][1]
            for x_t in 數們[:-1]:
                讀者.登記(句號, x_t, f'時刻@{句號}', 主, 物幹, '時刻標記', id_mv)
                讀者.率無關 = getattr(讀者, '率無關', set()) | {f'時刻@{句號}'}
            教材.註(讀者.簿, id_mv, _名)
            return None
    if re.match(正則['時刻殘句'], s, re.I):
        問句 = (getattr(讀者, '句們', None) or [''])[-1].lower()
        if not any((re.search('\\b' + w + '\\b', 問句) for w in _表.get('問時間詞') or [])):
            數們 = M._數們(s)
            for idx_t, x_t in enumerate(數們):
                tag = f'時刻@{句號}_{idx_t}'
                讀者.登記(句號, x_t, tag, '', '', '時刻標記', f'T{句號}.{idx_t}')
                讀者.率無關 = getattr(讀者, '率無關', set()) | {tag}
            return None
    return '不歸：不是時間片語句型'
