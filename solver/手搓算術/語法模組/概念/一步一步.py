# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from .只有一堆 import 往哪, 同一種, 整個名字
_中 = {'一': 1, '兩': 2, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9, '十': 10}
_總, _分 = ('小明有 {} 顆糖，{}，小明現在有幾顆糖？', '小明有 {} 顆糖，平分給 {} 個人，每個人可以分到幾顆糖？')

def _方向(段: str, 塊們, 錢: bool, 字) -> str:
    if 錢:
        return '減' if any((w in 段 for w in 字['錢出去'])) else '加' if any((w in 段 for w in 字['錢進來'])) else '有'
    if any((w in 段 for w in 字['留下'])):
        return '減'
    往 = '加' if any((w in 段 for w in 字['拿過來'])) else 往哪(塊們)
    if 往 == '加' and (not any((w in 段 for w in 字['拿過來']))) and any((t.字 in 字['拿不準'] for t in 塊們)):
        return '?'
    return '加' if 往 in ('', '?') and any((w in 段 for w in 字['進來'])) and (not any((w in 段 for w in 字['不是進來']))) else 往

def _各有每天的(身: list, 問: str, 問的, 有) -> list:
    期 = '(天|週|星期|個月|小時|分鐘|次|人)'
    身 = [re.sub('^(下午|晚上|中午|傍晚)', '每天\\1', x) if i and re.search('每天(?:早上|上午|中午|下午)', 身[i - 1]) else x for i, x in enumerate(身)]
    每 = [m for x in 身 if (m := re.fullmatch(f'([^\\d每]*)每個?{期}([^\\d，。]{{0,5}}?) ?(\\d+) ?([^\\d\\s，。])[^\\d]{{0,6}}', x))]
    久 = [m for x in [*身, 問] if not re.search('每', x) for m in re.finditer(f'(\\d+) ?個?{期}', x)]
    if len(每) != 2 or len(久) != 1 or len(re.findall('\\d+', '，'.join([*身, 問]))) != 3 or (len({(m[2], m[5]) for m in 每} | {(久[0][2], 問的[1])}) != 1) or (每[0][1] == 每[1][1]) or re.search('每|早上|上午|中午|下午|晚上|傍晚', 問):
        return []
    久段 = next((x for x in [*身, 問] if not re.search('每', x) and 久[0][0] in x))
    if all((m[1] for m in 每)) and sum((m[1] in 久段 for m in 每)) == 1:
        return []
    甲, 乙 = (每[0][4], 每[1][4])
    if 有('一共', 問) and (not any((m[1] and m[1] in 問 for m in 每))):
        先 = _總.format(甲, f'又買了 {乙} 顆')
    elif re.search('相差|差', 問) and 甲 != 乙:
        先 = _總.format(*sorted((甲, f'用掉 {乙} 顆') if int(甲) > int(乙) else (乙, f'用掉 {甲} 顆'), key=len))
    else:
        return []
    return [先, f'每袋有 {{0}} 顆糖，小明買了 {久[0][1]} 袋，小明一共有幾顆糖？']

def _先換成一種(身: list, 問: str, 問的) -> list:
    份 = [(i, m) for i, x in enumerate(身) if (m := re.fullmatch(f'(?:每|一|1) ?([^\\d\\s，。])([^\\d，。]{{0,5}}?)(?:裡面|裡)?(?:裝?有|裝了?|是) ?(\\d+) ?{re.escape(問的[1])}[^\\d]*', x))]
    if len(份) != 1:
        return []
    i, m = 份[0]
    餘 = [x for j, x in enumerate(身) if j != i]
    說 = '，'.join([*餘, 問])
    盒 = re.findall(f'\\d+ ?{re.escape(m[1])}', 說)
    if len(盒) != 1 or len(re.findall('\\d+', 說)) != 2:
        return []
    幾 = re.search('\\d+', 盒[0])[0]
    物 = m[2] or 問的[2].strip()
    共 = str(int(m[3]) * int(幾))
    from . import 兩邊比多少
    比 = 兩邊比多少.照中文(re.sub(f'{盒[0]}(?:{re.escape(物)})?', f'{共} {問的[1]}{物}', 說) + '？')
    if 比.count(f' {共} ') != 1 or '小明' not in 比:
        return []
    return [f'每袋有 {m[3]} 顆糖，小明買了 {幾} 袋，小明一共有幾顆糖？', 比.replace(f' {共} ', ' {0} ')]

def _再分一次(身: list, 問: str, 問的, 單) -> list:
    m = re.fullmatch('[^\\d]*(\\d+) ?([^\\d\\s，。])[^\\d，。]*平[均]?分[^\\d，。]* ?(\\d+) ?[個組班隊]([^\\d，。]{0,4})[，]每一?[個組班隊]?([^\\d，。都各有裡]{0,4})(?:裡|都|各|裡面)*有 ?(\\d+) ?[個位名]?([^\\d，。]{0,4})', '，'.join(身))
    if not m or 單(問的[1]) != 單(m[2]) or (m[4] and m[5] and (m[4][-1] != m[5][-1])) or (not re.search('每一?[個位]?(?:小朋友|人|學生|同學|隊員|組員)', 問)) or (m[5] and re.search(f'每一?個?{m[5]}', 問)):
        return []
    return [_分.format(m[1], m[3]), _分.format('{0}', m[6])]

def 照中文(題: str):
    from 基本.中文 import 斷
    字 = 斷.表['一步一步']
    有 = lambda k, 文: any((w in 文 for w in 字[k]))
    段們 = [x.strip() for x in re.split('[，。；！？、]', 題) if x.strip()]
    *身, 問 = 段們
    from .每次多少 import 同一種份說了兩種
    if 同一種份說了兩種(題):
        return 題
    if (m := re.fullmatch('(.*\\d[^幾]*?)((?:可以|能|會|一共|總共)[^\\d]*(?:幾|多少)[^\\d]*)', 問)):
        身, 問 = ([*身, m[1]], m[2])
    單 = lambda u: '個' if u in 字['數人'] else u
    問的 = re.search('(?:幾|多少) ?([^\\d\\s，。])([^\\d]*)$', 問)
    if 問的 and len(身) >= 2 and (步 := (_各有每天的(身, 問, 問的, 有) or _再分一次(身, 問, 問的, 單))):
        return 步
    if re.search('比|相差', 問) and (步 := _先換成一種(身, 問, 問的)):
        return 步
    if not 問的 or len(身) < 2 or 有('不算', re.sub('[昨今前]天', '', 題)) or ('原來' in 問) or re.search('\\d[./%:]\\d|\\d ?[點時月日歲]', 題):
        return 題
    n = '(\\d+)'
    步, 份, 一份, 剩身, 用, 份說每 = ([], {}, None, [], 0, False)
    for x in 身:
        合 = re.fullmatch(f"[^\\d]*{n} ?([^\\d\\s，。])([^\\d，。]{{1,6}})(?:和|跟|與) ?{n} ?([^\\d\\s，。])([^\\d，。]{{1,6}}?)(?:{'|'.join(字['合成一份'])}) ?(?:1|一) ?個?([^\\d，。]{{1,5}})", x)
        if not 合 and (合 := re.fullmatch(f'[^\\d]*(?:每|一|(?<!\\d)1) ?([^\\d\\s，。])()[^\\d，。]{{0,6}}?有 ?{n} ?([^\\d\\s，。])([^\\d，。]{{1,8}})(?:和|跟|與) ?{n} ?([^\\d\\s，。])([^\\d，。]{{1,8}})', x)):
            合 = (合[0], 合[3], 合[4], 合[5], 合[6], 合[7], 合[8], 合[1])
        if 合 and (not 份) and (單(合[2]) == 單(合[5])):
            if (後 := 問的[2].strip()) and len({後 in w or w in 後 for w in (合[3], 合[6])}) == 2:
                return 題
            步.append(_總.format(合[1], f'又買了 {合[4]} 顆'))
            份, 一份, 用, 一份名 = ({合[7][-1]: '{0}', 合[7][0]: '{0}'}, 單(合[2]), 用 + 2, '')
            continue
        m = re.search(f'(?:每|(?<![\\d第中走])1|(?<![第中走])一) ?(?:個)?([^\\d，。每了後又]{{1,8}}?)(?:裡面|裡)?(?:都|各)?(?:可以)?(?:裝?有|裝了?|是|放了?|停|換|坐|排了?|種了?)? ?{n} ?([^\\d\\s，。])([^\\d，。]*)$', x)
        if m and m[3] not in '元公' and (not re.match(f'每 ?{n}', x[m.start():])) and (not 份):
            名 = m[1].strip()
            份說每 = '每' in m[0]
            份 = {名[0]: int(m[2]), 名[-1]: int(m[2])} | ({名: int(m[2])} if len(名) > 1 else {})
            一份, 用, 一份名 = (單(m[3]), 用 + 1 + ('1' in x[m.start():m.start(1)]), m[4])
            if (前 := x[:m.start()].strip()):
                if re.search('\\d', 前):
                    return 題
            continue
        剩身.append(x)
    幾個裝 = next((m[2] for x in 剩身 if (m := re.search(f'每 ?{n} ?([^\\d\\s，。])', x))), None)
    底 = 一份 or 單(幾個裝 or 問的[1])
    if (問的[1] == '元' or '元' in 題) and 份:
        return 題
    if 問的[1] == '元':
        底 = '元'
    帳, 分了, 每幾, 名們, 先做, 取過 = ([], None, None, [一份名] if 一份 else [], set(), False)

    def 記(文: str) -> str:
        步.append(文)
        return '{' + str(len(步) - 1) + '}'

    def 結() -> str:
        nonlocal 帳
        if len(帳) == 1:
            return 帳[0][1]
        t = 記(_總.format(帳[0][1], '，'.join((('又買了 {} 顆' if a == '加' else '用掉 {} 顆').format(v) for a, v in 帳[1:]))))
        帳 = [('加', t)]
        return t
    for x in 剩身:
        塊們, 位 = (斷.切(x), list(re.finditer(f'{n} ?([^\\d\\s，。])', x)))
        if 分了 and 有('拿一份', x) and 有('送出去', x):
            return 題
        if not 位 and 分了 and 有('拿一份', x) and re.search('一', x):
            帳, 分了, 取過 = ([('加', 記(_分.format(分了[0], 分了[1])))], None, True)
            continue
        if not 位:
            if 往哪(塊們) in ('加', '減') and (not 有('可以不管', x)) or (any((w in x for w in 斷.表['先放一邊']['不能丟的字'])) and (not 有('可以不管', x))):
                return 題
            continue
        if 分了:
            if 有('拿一份', x) and len(位) == 1 and (位[0][1] == '1'):
                帳, 分了, 用 = ([('加', 記(_分.format(分了[0], 分了[1])))], None, 用 + 1)
                取過 = True
                continue
            return 題
        if 每幾:
            return 題
        if (m := re.search(f'每 ?{n} ?([^\\d\\s，。])', x)):
            if len(位) != 1 or 單(m[2]) != 底 or (not 帳):
                return 題
            每幾, 用 = (m[1], 用 + 1)
            continue
        平 = re.search(f"(?:{'|'.join(字['平分'])})[^\\d]*?{n} ?([^\\d\\s，。])", x) if 有('平分', x) else None
        for m in 位:
            用 += 1
            if 平 and m.start(1) == 平.start(1):
                if not 帳:
                    return 題
                分了 = (結(), m[1])
                continue
            u = 單(m[2])
            if 分了:
                return 題
            前面 = max([0, *(k.end() for k in 位 if k.end() <= m.start())])
            這段 = x[前面:] if m is 位[-1] else x[前面:m.end()]
            向 = _方向(這段, 斷.切(這段), 底 == '元', 字)
            做的 = {t.字 for t in 塊們 if t.字 in 斷.表['動作']['做出'].split()}
            if 帳 and 向 == '加' and 做的 and (not 做的 <= 先做):
                return 題
            先做 = 先做 | 做的
            if 平 and 向 in ('減', '加', '?', '有', ''):
                向 = '加' if not 帳 else 向
            後名 = 整個名字(斷.切(re.split('\\d', x[m.end():])[0].strip())) if x[m.end():].strip() else ''
            是份的 = u == 底 and m[2] in 份 and any((len(k) > 1 and 後名 and k.endswith(後名) for k in 份))
            if not 是份的 and (u == 底 and m[2] not in 份 or (u == 底 and 一份 == u)):
                值, 後 = (m[1], x[m.end():])
                名們.append(整個名字(斷.切(re.split('\\d|平均?分', 後)[0].strip())) if 後.strip() and 底 != '元' else '')
            elif m[2] in 份 or x[m.start(2):m.start(2) + 3] in 份:
                值 = 記(f'每袋有 {(份[m[2]] if m[2] in 份 else 份[x[m.start(2):m.start(2) + 3]])} 顆糖，小明買了 {m[1]} 袋，小明一共有幾顆糖？')
            else:
                return 題
            if '換' in 題 and 是份的:
                向 = '加'
            if 向 in ('', '?'):
                return 題
            if not 帳 and 向 == '減':
                if not 份 or 份說每:
                    return 題
                帳.append(('加', str(next(iter(份.values())))))
            帳.append(('加' if 向 == '有' else 向, 值))
    if not 帳 or 用 != len(re.findall('\\d+', 題)):
        return 題
    後 = 問的[2].strip()
    if 底 != '元' and 單(問的[1]) == 底 and 後 and (not all((同一種(整個名字(斷.切(後)), w) for w in 名們 if w and w not in 後))):
        return 題
    if 分了:
        if 單(問的[1]) != 底 or not 有('每一份', 問) or 有('剩', 問):
            return 題
        記(_分.format(*分了))
    elif 每幾:
        t = 結()
        if 單(問的[1]) == 底:
            if not 有('剩', 問):
                return 題
            記(f'媽媽有 {t} 顆糖，每 {每幾} 顆裝一袋，剩下幾顆糖？')
        elif 有('至少', 題):
            記(f'有 {t} 個人，每條船最多坐 {每幾} 人，最少需要幾條船？')
        else:
            記(f'媽媽有 {t} 顆糖，每 {每幾} 顆裝一袋，最多可以裝幾袋？')
    else:
        向們 = {a for a, _ in 帳}
        if not 份 and (not 取過) or 單(問的[1]) != 底 or 有('每一份', 問) or (not 有('全部', 問)) or (有('一共', 問) and len(向們) > 1):
            return 題
        結() if len(帳) > 1 else None
    return 步 if 步 else 題
