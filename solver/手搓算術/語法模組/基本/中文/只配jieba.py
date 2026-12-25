# -*- coding: utf-8 -*-
from __future__ import annotations
from 基本.中文 import 詞庫
from 基本.中文.斷 import _姓名多長, _後面數東西, _數, _是名字, _虛, _量在, 塊, 表, 詞類

def _類是有(字) -> bool:
    return 字 == 表['說有的那個字']

def _中間的比(字, 下一塊) -> int:
    for n in range(1, len(字)):
        後 = 字[n + 1:] or 下一塊
        if 字[n] in 表['介詞']['比'].split() and 後 and 詞庫.查(後)['型別'] and 詞庫.查(字[:n])['型別']:
            return n
    return 0

def _名字邊(字, 性) -> tuple:
    if len(字) < 3 or (not 性.startswith('nr') and 詞庫.查(字)['型別']) or 字 in 詞類() or (詞庫.查(字)['從'] == '不是東西'):
        return (0, 0)
    前 = int((性.startswith('nr') or 字[0] in 表['黏在名字前面的介詞'].split()) and bool(詞類().get(字[0], set()) & _虛) and (字[0] not in 表['姓'].split()))
    後 = int(bool(詞類().get(字[-1], set()) & _虛) and 字[-1] not in 表['人名第二字'].split())
    return (前, 後) if len(字) - 前 - 後 >= 2 else (0, 0)

def _有筆(出, 句):
    for n in range(len(出) - 1, -1, -1):
        t = 出[n]
        if len(t.字) < 2 or t.字 in 詞類() or t.是('人名') or (詞庫.查(t.字)['從'] in ('整詞', 'COW')):
            continue
        後 = 出[n + 1] if n + 1 < len(出) else None
        if _類是有(t.字[0]) and 詞庫.查(t.字[1:])['型別'] and (not (n and 出[n - 1].是('量詞', '數', '的', '指'))):
            出[n:n + 1] = [塊(t.字[0], t.位, 詞類()[t.字[0]]), 塊(t.字[1:], t.位 + 1, {'名'})]
        elif _類是有(t.字[-1]) and 後 is not None and 後.是('數', '問') and (詞庫.查(t.字[:-1])['型別'] or 詞類().get(t.字[:-1])):
            出[n:n + 1] = [塊(t.字[:-1], t.位, 詞類().get(t.字[:-1]) or {'名'}), 塊(t.字[-1], t.位 + len(t.字) - 1, 詞類()[t.字[-1]])]

def _那本書(出, 句):
    for n in range(len(出) - 1, 0, -1):
        前, t = (出[n - 1], 出[n])
        if 前.是('指') and 前.位 + len(前.字) == t.位 and (len(t.字) > 1) and t.是('名') and (t.字 not in 詞類()) and (t.字[0] in 表['量詞']['數東西'].split()) and (詞庫.查(t.字)['從'] in ('', '單字')) and (詞庫.查(t.字[1:])['靠'] == t.字[1:]) and 詞庫.查(t.字[1:])['型別']:
            出[n:n + 1] = [塊(t.字[0], t.位, {'量詞'}), 塊(t.字[1:], t.位 + 1, {'名'})]

def _牧場裡(著):
    出, i, 字 = (著.出, 著.i, 著.字)
    if len(字) > 1 and 字 not in 詞類() and (字[0] in 表['單字方位'].split()) and 出 and (出[-1].位 + len(出[-1].字) == i) and 出[-1].是('名') and (set(詞庫.查(出[-1].字)['型別']) & {'地方', '容器', '家具'}):
        著.收(字[0], i)
        著.問斷詞器(i + 1)
        return i + 1

def _每和這後面(著):
    句, 出, i, a, b, 字 = (著.句, 著.出, 著.i, 著.a, 著.b, 著.字)
    收 = 著.收
    if 出 and 出[-1].是('指') and (句[i] in 表['指後面才是量詞'].split()) and (b - i != 2):
        收(句[i], i, '量詞')
        i += 1
        return i
    if 出 and 出[-1].是('問', '每', '數') and (len(字) == 2) and (i == a) and ('量詞' in 詞類().get(字[0], ())) and (字[1] in 表['數後面不用量詞'].split()):
        收(字[0], i)
        收(字[1], i + 1, '名')
        return b
    if 出 and 出[-1].是('每', '問', '指') and (量 := _量在(句, i)) and (not (b - i > len(量) and 詞庫.查(字)['型別'] and (字[-1] in '子兒' or 詞庫.查(字)['從'] != '單字'))):
        收(量, i)
        i += len(量)
        return i
    if 出 and 出[-1].是('每') and (b - i > 1) and (句[i] in 表['數後面不用量詞'].split()) and ('動' in 詞類().get(句[i + 1], ())) and (字 not in 詞類()) and (詞庫.查(字)['從'] in ('', '單字')):
        收(句[i], i, '名')
        i += 1
        return i
    if 出 and 出[-1].是('每', '問') and (句[i] in 表['量詞前的大小'].split()) and _量在(句, i + 1) and (i == a):
        收(句[i], i, '顏色樣子')
        量 = _量在(句, i + 1)
        收(量, i + 1)
        i += 1 + len(量)
        return i

def _井深(出, 句):
    for n in range(len(出) - 2, -1, -1):
        t, 後 = (出[n], 出[n + 1])
        if len(t.字) > 1 and t.是('名', '人名') and (t.字[-1] in 表['性質']) and 後.是('數', '問') and (n + 2 < len(出)) and (出[n + 2].字 in 表['量詞']['度量'].split()) and (詞庫.查(t.字)['靠'] != t.字) and 詞庫.查(t.字[:-1])['型別']:
            出[n:n + 1] = [塊(t.字[:-1], t.位, 詞類().get(t.字[:-1]) if '代' in (詞類().get(t.字[:-1]) or ()) else {'名'}), 塊(t.字[-1], t.位 + len(t.字) - 1, 詞類().get(t.字[-1], ()))]

def _切開的譯名(出, 句):
    字們 = set(表['譯名用字'])
    for n in range(len(出) - 2, -1, -1):
        甲, 乙, 前 = (出[n], 出[n + 1], 出[n - 1] if n else None)
        名 = 甲.字 + 乙.字
        三 = 出[n + 2] if n + 2 < len(出) else None
        if 甲.是('人名') and 甲.字[0] not in 表['人名頭'].split() and (len(乙.字) == 1) and (甲.位 + len(甲.字) == 乙.位) and 乙.是('動') and (len(名) in (3, 4)) and (set(名) <= 字們) and (三 is not None) and (三.是('情形', '動', '只數動作', '時間詞', '並列', '的') and (not 三.是('做完'))):
            出[n:n + 2] = [塊(名, 甲.位, {'人名'})]
            continue
        if len(甲.字) == 1 and 甲.位 + 1 == 乙.位 and 乙.類 & {'人名', '不懂'} and (2 <= len(名) <= 4) and (set(名) <= 字們) and (詞庫.查(名)['從'] == '' or (乙.是('人名') and 詞庫.查(名)['靠'] != 名)) and (not (前 is not None and 前.位 + len(前.字) == 甲.位 and 前.是('量詞', '數', '每', '指', '名', '人名'))):
            出[n:n + 2] = [塊(名, 甲.位, {'人名'})]

def _黏在名字上的(著):
    句, 出, i, a, b, 性, 字, 蓋 = (著.句, 著.出, 著.i, 著.a, 著.b, 著.性, 著.字, 著.蓋)
    收 = 著.收
    if 出 and 出[-1].是('動', '方向', '做完') and (出[-1].位 + len(出[-1].字) == i) and (頭 := next((句[i:i + n] for n in (3, 2, 1) if '連詞' in 詞類().get(句[i:i + n], ())), '')) and (頭 != 字) and (詞庫.查(字)['靠'] != 字) and ('時間詞' not in 詞類().get(字, ())):
        收(頭, i, '連詞')
        i += len(頭)
        return i
    if i == a and len(字) == 2 and (字 not in 詞類()) and ('只數動作' in 詞類().get(字[0], ())) and ('動' in 詞類().get(字[1], ())) and (詞庫.查(字)['從'] in ('', '單字')):
        收(字[0], i)
        收(字[1], i + 1)
        return b
    if len(字) == 2 and 字 not in 詞類() and {'動', '介', '情形'} & 詞類().get(字[0], set()) and _數.fullmatch(字[1]) and ('量詞' in 詞類().get(句[b:b + 1], ())):
        收(字[0], i)
        return i + 1
    if i == a and any((邊 := _名字邊(字, 性))) and (性.startswith('nr') or not 詞庫.查(字)['型別']):
        中 = 字[邊[0]:len(字) - 邊[1]]
        if 邊[0]:
            收(字[0], i)
        收(中, i + 邊[0], *([] if 中 in 詞類() else ['名'] if 詞庫.查(中)['型別'] else ['人名']))
        if 邊[1]:
            收(字[-1], b - 1)
        i = b
        return i
    if i == a and len(字) > 1 and (字 not in 詞類()) and (詞庫.查(字)['從'] in ('', '單字')) and (n := _中間的比(字, 句[b:蓋[b][1]] if b in 蓋 else '')):
        收(字[:n], i, '名')
        收(字[n], i + n)
        if 字[n + 1:]:
            收(字[n + 1:], i + n + 1, '名')
        i = b
        return i
    if len(字) > 1 and 字 not in 詞類() and (字[0] in 表['黏在名字前面的介詞'].split()) and (詞庫.查(字)['從'] in ('', '單字')):
        收(字[0], i)
        剩 = 字[1:]
        if 剩 in 詞類():
            i += 1
            return i
        收(剩, i + 1, '名' if 詞庫.查(剩)['型別'] else '人名' if len(剩) in (2, 3) else '不懂')
        i = b
        return i

def _後面接著做的(著):
    句, 出, i, a, b, 字 = (著.句, 著.出, 著.i, 著.a, 著.b, 著.字)
    收 = 著.收
    if len(字) == 2 and i == a and 出 and (出[-1].字 in 表['後面接著做的'].split() or (出[-1].字 in 表['情形']['沒做'].split() and 詞庫.查(字[1])['型別'])) and (字 not in 詞類()) and ('動' in 詞類().get(字[0], ())) and (詞庫.查(字)['從'] in ('單字', '')) and (not 詞類().get(字[1], set()) & {'介', '方向', '做完'}):
        收(字[0], i)
        收(字[1], i + 1, '名')
        i = b
        return i
    if len(字) == 2 and i == a and (字[1] in 表['看後面才是動作']) and (字[1] != '說明') and 出 and 出[-1].是('動') and any((句[b:].startswith(w) for w in 表['做完'].split())):
        收(字[0], i, '名')
        收(字[1], i + 1)
        i = b
        return i

def _認得的詞後面是人(著):
    句, i = (著.句, 著.i)
    for p in range(i, 著.b) if 句[i:著.b] not in 詞類() and (not 詞庫.查(句[i:著.b])['型別']) else ():
        if p == i and _姓名多長(句, i):
            break
        長 = _姓名多長(句, p + 1) or 2 * _是名字(句, p + 1)
        if 長 and p + 1 + 長 > 著.b and {'介', '動'} & 詞類().get(句[p], set()):
            前 = 句[i:p]
            if 前 and 句[i:p + 1] in 詞類():
                著.收(句[i:p + 1], i)
                return p + 1
            if 前 and (not (前 in 詞類() or 詞庫.查(前)['型別'])):
                continue
            if 前:
                著.收(前, i, *([] if 前 in 詞類() else ['名']))
            著.收(句[p], p)
            return p + 1
    if 著.出 and _後面數東西(著.出[-1]):
        return None
    for n in (6, 5, 4, 3, 2, 1):
        w = 句[i:i + n]
        if len(w) < n or (w not in 詞類() and w not in 表['請人的字'].split()) or (n == 1 and w not in 表['請人的字'].split()):
            continue
        if i + n == 著.b:
            return None
        for 尾 in ('', *表['連詞']['當時'].split(), *表['連詞']['早於'].split(), *表['連詞']['晚於'].split()):
            j = i + n + len(尾)
            if 尾 and (n == 1 or not 句.startswith(尾, i + n)):
                continue
            if _姓名多長(句, j) or (_是名字(句, j) and (not any(('動' in 詞類().get(句[j:j + m], ()) for m in (2,))))):
                著.收(w, i)
                return i + n
    return None
