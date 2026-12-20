# -*- coding: utf-8 -*-
import re
from fractions import Fraction
_率 = re.compile('a (machine|factory|printer) (produces|makes|prints) ([0-9]+) ([a-z]+) per (hour|minute)')
_日 = '(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)'

def 讀(簿, q):
    句 = re.split('\\.\\s+', q.strip().lower().rstrip('?.'))
    if len(句) < 3 or not (率 := _率.fullmatch(句[0])):
        return False
    主, 動, 物, 單 = (率[1], 率[2][:-1], 率[4], 率[5])
    問 = {f'how many {物} does it {動}': '產量', f'how many {單}s does it actually run': '實做', f'how many {單}s does it stop': '停機', f'how many {單}s is the shift': '班長', f'how long is the shift in {單}s': '班長'}.get(re.sub(' (?:altogether|in total)$', '', 句[-1]))
    if not 問:
        return False
    時 = f'([0-9]+) {單}s?'
    停 = f'stops for (?:a total of )?(?:{時}|a while|some time)'
    班, 實, 休 = ([], [], [])
    for i, 文 in enumerate(句[1:-1], 1):
        if len(句) == 3 and (m := re.fullmatch(f'during (?:a period of {時}|a ([0-9]+)-{單} (?:period|shift)), it {停}', 文)):
            班.append((i, m, 1 if m[1] else 2))
            休.append((i, m, 3))
        elif (m := re.fullmatch(f'it operates for {時} on ({_日}) and {時} on ({_日})', 文)):
            if m[2] == m[4] or len(句) != 4 or i != 1:
                return False
            班.extend([(i, m, 1), (i, m, 3)])
        elif len(班) == 2 and (m := re.fullmatch(f'during those two days, it {停} within the operating periods', 文)):
            休.append((i, m, 1))
        elif len(句) == 3 and ',,' not in 文 and (not 文.endswith(',')):
            for j, 子 in enumerate(re.finditer('[^,]+', 文)):
                起 = 子.start()
                if j == 0:
                    前 = 'it '
                else:
                    前 = ' (?:and )?(?:then )?'
                m = re.compile(前 + f'(?:(?:runs|works) for (?:another )?{時}|{停})').fullmatch(文, 起, 子.end())
                if not m or (j % 2 == 0) != bool(m[1]):
                    return False
                (實 if m[1] else 休).append((i, m, 1 if m[1] else 2))
            if not 實 or not 休 or 問 == '班長':
                return False
        else:
            return False
    if not 休 or (班 and len(休) != 1):
        return False

    def 登(源, 角色, 單位):
        號, 匹, 欄 = 源
        名 = 簿.新量名('k')
        字 = 匹[欄]
        簿.量名[名] = Fraction(字) if 字 else None
        if 字:
            簿.數格[號, 匹.start(欄)] = dict(量名=名, 值=簿.量名[名], 文=字, 主=主, 物=單位, 角色=角色)
        else:
            簿.量角色[名] = dict(句=號, 文=匹[0], 角色=角色 + '時長未知', 由=[])
        return 名

    def 合(段, 角色):
        部 = [登(x, 角色, 單) for x in 段]
        if len(部) == 1:
            return 部[0]
        名 = 簿.新量名('g')
        簿.量名[名] = None
        if 部:
            簿.事實.append(('加總', 'W' + 角色, 0, 名, 部))
        return 名
    每 = 登((0, 率, 3), '產率', 物 + '/' + 單)
    工 = 合(實, '實做')
    歇 = 合(休, '班內停機' if 班 else '實做段外停機')
    格 = {'實做': 工, '停機': 歇, '產量': 簿.新量名('g')}
    if 班:
        格['班長'] = 合(班, '班長')
        簿.事實.append(('加總', 'W班長分解', 0, 格['班長'], [工, 歇]))
    簿.量名[格['產量']] = None
    簿.事實.append(('率', 'W生產', 0, 格['產量'], 工, 簿.物號(物), 每))
    簿.問 = 格[問]
    簿.整題讀 = '生產時段'
    return True
