# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from .只有一堆 import 往哪
_數 = '(\\d+)'

def _表() -> dict:
    from 基本.中文.斷 import 表
    return 表['兩邊比多少']

def _合起來() -> list:
    from 基本.中文.斷 import 表
    return [*表['合'].split(), *表['合起來的數'].split()]

def _名(文: str) -> str:
    from 基本.中文 import 斷, 詞庫
    文 = re.sub(f"(?:的)?(?:{'|'.join(sorted(_表()['量的名字'], key=len, reverse=True))})$", '', 文.strip())
    if len((時 := [w for w in _表()['也算一邊'] if w in 文])) == 1:
        return 時[0]
    文 = re.sub('^(?:每|一|1) ?[雙枝支個本條盒包瓶張塊件頂罐顆把袋份打杯隻斤]', '', 文)
    塊們 = 斷.切(文)
    if '的' in 文[1:] and any((t.是('動') for t in 塊們)) and (not any((t.是('人名') for t in 塊們))) and (len(文.split('的')[-1]) > 1) and (not re.match('[弟妹哥姐姊爸媽爺奶]', 文)):
        文 = 文.split('的')[-1]
        塊們 = 斷.切(文)
    人 = [t.字 for t in 塊們 if t.是('人名') or (t.是('名') and 詞庫.查(t.字)['型別'][:1] in (['人'], ['一群人']))]
    if 人:
        return 人[0]
    文 = re.sub('^.*[裡上中]的?', '', 文)
    return '' if not re.fullmatch('[^\\d的，。]{1,6}(?:的[^\\d的，。]{1,4})?', 文) or (len(塊們) > 1 and any((t.是('動') for t in 塊們))) else 文

def _哪邊(窗: str, 後: str, 們: list) -> str:
    前有, 後有 = ([x for x in 們 if x in 文] for 文 in (窗, 後))
    if len(前有) > 1 and any((w in 窗[max((窗.find(x) for x in 前有)):] for w in _合起來())):
        return ''
    if len(後有) == 1 and (not 前有) or (len(後有) == 1 and 後.find(後有[0]) <= 3):
        return 後有[0]
    return max(前有, key=窗.rfind) if 前有 else 後有[0] if len(後有) == 1 else ''

def 照中文(題: str) -> str:
    from 基本.中文 import 斷
    字 = _表()
    段們 = [x.strip() for x in re.split('[，。；！？]', 題) if x.strip()]
    兩段 = [x for x in 段們 if re.search('\\d', x)]
    if not 2 <= len(段們) <= 5 or any((w in re.sub('才?[會能]?(?:跟|和)[^，。]{1,4}一樣多', '', 題) and (not (len(兩段) == 2 and all((re.search(f'{w}了? ?\\d', x) for x in 兩段)))) for w in 字['不算'])) or re.search('\\d[./%]\\d|分之', 題):
        return 題
    *身, 問 = 段們
    量 = f"({'|'.join(sorted(map(re.escape, 字['單位']), key=len, reverse=True))}|[^\\d\\s，。])"
    係 = [(i, m) for i, x in enumerate(身) for m in [re.fullmatch(f'(?P<甲>.*?)(?:是|比(?=.*倍[^\\d]{{0,2}}[多少] ?\\d))(?P<乙>[^\\d多少]+?)的? ?(?P<倍>\\d+) ?倍[長高重]?(?:(?:還|又|再)?(?P<向>多|少) ?(?P<差>\\d+) ?{量}[^\\d]*)?', x) or re.fullmatch(f'(?P<甲>.*?)比(?P<乙>[^\\d]+?)的?(?:還)?(?P<向>[多少高矮長短重輕大小貴]|便宜)[^\\d]{{0,3}}? ?(?P<差>\\d+) ?{量}[^\\d]*', x)] if m]
    問位 = re.search(f'(?:幾|多少) ?(?:個(?=小時))?{量}', 問)
    if not 係 and (x := re.search('(.+?)是(.+?)的? ?(?:幾|多少) ?倍', 問)) and (len(身) >= 1):
        們, 數 = ([_名(x[1]), _名(x[2])], [(y, n) for y in 身 for n in re.finditer(f'{_數} ?{量}', y)])
        if len(數) != 2 or len(re.findall('\\d+', 題)) != 2 or (not all(們)) or (們[0] in 們[1]) or (們[1] in 們[0]) or (數[0][1][2] != 數[1][1][2]):
            return 題
        有 = {_哪邊(y[:n.start()], re.split('\\d', y[n.end():])[0], 們): n[1] for y, n in 數}
        return f'小明有 {有[們[0]]} 顆糖，小華有 {有[們[1]]} 顆糖，小明的糖是小華的幾倍？' if {*有} == {*們} else 題
    if len(係) > 1 or not 問位:
        return 題
    if not 係 and (x := re.search(f'^(.+?)(?:還)?(?:要|需要|得)?(?:再|多)[^\\d幾]{{0,4}}(?:幾|多少) ?{量}.*?(?:跟|和)(.+?)一樣多', 問)):
        們, 數 = ([_名(x[1]), _名(x[3])], [(y, n) for y in 身 for n in re.finditer(f'{_數} ?{量}', y)])
        有 = {_哪邊(y[:n.start()], re.split('\\d', y[n.end():])[0], 們): n[1] for y, n in 數} if all(們) else {}
        return f'小明有 {有[們[1]]} 顆糖，小華有 {有[們[0]]} 顆糖，小明比小華多幾顆糖？' if len(數) == 2 == len(re.findall('\\d+', 題)) and {*有} == {*們} and (len({n[2] for _, n in 數} | {x[2]}) == 1) and (int(有[們[1]]) > int(有[們[0]])) else 題
    if 係:
        i, m = 係[0]
        乙 = _名(m['乙'])
        甲 = _名(m['甲'])
        if not 甲 and re.fullmatch(f"(?:{'|'.join([*字['量的名字'], *字['代']])})?", m['甲'].strip()):
            甲 = next((n for x in reversed(身[:i]) if (n := _名(re.split('\\d|有|了', x)[0]))), '')
        們, 其他 = ([甲, 乙], [x for j, x in enumerate(身) if j != i])
    else:
        m, 其他 = (None, 身)
        x = re.search('(.+?)(?:和|跟|比)(.+?)(?:相差|差|多|少|高|矮|長|短|重|輕|大)', 問)
        們 = [_名(x[1]), _名(x[2])] if x else [n for s in 身 if (n := _名(re.split('\\d|有|了', s)[0]))]
    if len(們) != 2 or not all(們) or 們[0] in 們[1] or (們[1] in 們[0]):
        return 題
    有, 單位 = ({}, {問位[1]})
    for x in 其他:
        位 = list(re.finditer(f'{_數} ?{量}', x))
        if not 位:
            if 往哪(斷.切(x)) in ('加', '減') or any((w in x for w in 斷.表['先放一邊']['不能丟的字'])):
                return 題
            continue
        for j, n in enumerate(位):
            誰 = _哪邊(x[位[j - 1].end() if j else 0:n.start()], x[n.end():位[j + 1].start() if j + 1 < len(位) else len(x)], 們)
            if not 誰 or 誰 in 有:
                return 題
            有[誰] = n[1]
            單位.add(n[2])
    if m and m.groupdict().get('差'):
        單位.add(m.groups()[-1])
    單位 = {'個' if u in '個位名人' else u for u in 單位}
    用 = len(有) + sum((bool(m and m.groupdict().get(k)) for k in ('倍', '差')))
    if len(單位) != 1 or 用 != len(re.findall('\\d+', 題)) or len(有) != (1 if m else 2):
        return 題
    問到 = [n for n in 們 if n in 問]
    叫 = {們[1]: '小明', 們[0]: '小華'}
    if not m:
        大, 小 = sorted(有, key=lambda k: -int(有[k]))
        if not re.search('相差|差', 問) and (not (re.search('[多高長重大]', 問) and 問.find(大) < 問.find(小) or (re.search('[少矮短輕小]', 問) and 問.find(小) < 問.find(大)))) or len(問到) == 1:
            return 題
        return f'小明有 {有[大]} 顆糖，小華有 {有[小]} 顆糖，小明比小華多幾顆糖？' if 有[大] != 有[小] else 題
    知, = 有
    合 = any((w in 問 for w in 字['合起來']))
    if 合 and len(問到) == 1 or (not 合 and (len(問到) != 1 or 問到[0] == 知)) or re.search('相差|比|倍', 問):
        return 題
    d = m.groupdict()
    向 = '少' if d.get('向') in (*'少矮短輕小', '便宜') else '多'
    if 合 and 知 == 們[0] and d.get('倍') and (not d['差']):
        return [f"小明有 {有[知]} 顆糖，平分給 {d['倍']} 個人，每個人可以分到幾顆糖？", f'小明有 {有[知]} 顆糖，又買了 {{0}} 顆，小明現在有幾顆糖？']
    說 = f"小華的糖是小明的 {d['倍']} 倍" + (f"{向} {d['差']} 顆" if d['差'] else '') if d.get('倍') else f"小華比小明{向} {d['差']} 顆"
    return f"{叫[知]}有 {有[知]} 顆糖，{說}，{('兩人一共' if 合 else 叫[問到[0]])}有幾顆糖？"
