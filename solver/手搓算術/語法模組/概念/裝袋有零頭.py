# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from 事實種類 import 分不清, 是性質, 題目沒說
_整 = re.compile('[1-9]\\d*')

def _其餘的(f, 看) -> bool:
    from 基本.查 import 用處的字
    return any((格 in ('值', '物', '依') and {*w.lower().split()} & 用處的字('其餘') for 格, _, w in 看.文們(f)))

def _幾樣(看, 只滿=False):
    事 = [看.換(f, 看.帳.填) for f in 看.帳.事實 if 'x' not in map(str, f) and f[0] not in ('做', '早於')]
    數 = lambda x: _整.fullmatch(str(x)) is not None
    率 = [f for f in 事 if f[0] == '率' and 看.角色(f).split('·')[0] == '每一個' and 數(f[6]) and (not any((是性質(x) for x in f)))]
    if len(率) != 1 or 率[0][4] not in 看.提過 or 看.提過[率[0][4]].類 in ('人', '動物', '時間', '錢'):
        return None
    袋, 物 = 率[0][4:6]
    有 = [f for f in 事 if f[0] == '量' and f[4] == 物 and 數(f[5]) or (f[0] == '裝載' and f[4] == 物 and (看.角色(f) == '在等') and 數(f[5])) or (f[0] == '移轉' and f[3] == '外' and (f[5] == 物) and 數(f[6]) and (f[4] != 袋))]
    裝 = [f for f in 事 if f[0] == '裝載' and f[4] == 物 and (not 數(f[5])) or (f[0] == '量' and f[4] == 袋 and (not 數(f[5]))) or (f[0] == '移轉' and f[4:6] == [袋, 物] and (str(f[6]) == '全部'))]
    零 = [f for f in 事 if f[0] == '移轉' and f[5] == 物 and (f[4] in 看.提過) and (f[4] != 袋) and (str(f[6]) == '全部') and _其餘的(f, 看)]
    賣 = [f for f in 事 if f[0] == '移轉' and f[4] == '外' and (f[5] == 袋) and 數(f[6])]
    if len(有) != 1 or len(零) > 1 or (not (零 or 賣 or 只滿)) or (not (裝 or 有[0][0] == '裝載')) or (len(事) != 2 + len(裝) + len(零) + len(賣)) or any((int(f[2][1:]) < int(有[0][2][1:]) for f in [*零, *賣])):
        return None
    return (率[0], 有[0], 零[0] if 零 else None, 賣)

def 換(事們: list, 要: list, 看) -> tuple:
    只滿 = 要[1] in 看.源們 and any((格 == '物' and w.lower().startswith(('full ', 'complete ', 'whole ')) for 格, _, w in 看.文們(要)))
    if str(要[-1]) != 'x' or 要[0] not in ('量', '移轉', '裝載') or (not (們 := _幾樣(看, 只滿))):
        return (事們, 要)
    率, 有, 零, 賣 = 們
    袋, 物, 滿, 餘 = (率[4], 率[5], *divmod(int(有[5] if 有[0] != '移轉' else 有[6]), int(率[6])))
    主 = (零 or 賣[0])[3] if 零 or 賣 else 要[3]

    def 行(誰, 什麼, 幾, 號, t='t0'):
        出 = ['量', f'{率[1]}{號}', t, 誰, 什麼, str(幾)]
        看.抄來源(率, 出, '持有')
        return 出
    if 要[0] == '量' and 零 and (要[3:5] == [零[4], 物]) and (零[4] not in {f[3] for f in 賣}):
        新 = [行(零[4], 物, 餘, '零頭')]
    elif 要[0] == '量' and 要[4] == 物 and (要[3] == 主) and 賣:
        少 = []
        for f in 賣:
            少.append([*f[:5], 物, str(int(f[6]) * int(率[6]))])
            看.抄來源(f, 少[-1], 看.角色(f))
        新 = [行(主, 物, 有[5] if 有[0] != '移轉' else 有[6], '原來'), *少]
    elif 要[0] == '量' and 要[4] == 袋 and (要[3] in (主, '那裡', '外')) or (要[0] in ('移轉', '裝載') and (not 賣) and (袋 in 要[3:6]) and 零):
        if 餘 and (not 零) and (not 只滿):
            raise 分不清(題目沒說(f'裝不滿的那 {餘} 個有沒有另外裝一袋，沒說'))
        多 = int(bool(零 and 餘 and (not 只滿) and (看.叫(零[4]).lower().split()[-1] == 看.叫(袋).lower().split()[-1])))
        問 = ['量', *要[1:3], 主, 袋, 'x']
        看.抄來源(要, 問, '持有')
        要, 新 = (問, [行(主, 袋, 滿 + 多, '裝好'), *賣])
    else:
        return (事們, 要)
    if sum((int(f[6]) for f in 賣)) > 滿:
        raise 分不清('賣掉的比裝滿的還多')
    看.記下(f'每 {看.叫(袋)} {率[6]} 個', f'裝滿 {滿}，零頭 {餘}')
    看.湊完了 = {*getattr(看, '湊完了', ()), *(f[1] for f in 看.帳.事實)}
    return (新, 要)
