# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_乘 = '每袋有 {} 顆糖，小明買了 {} 袋，小明一共有幾顆糖？'
_中 = {'兩': '2', '二': '2', '三': '3', '四': '4', '五': '5', '六': '6', '七': '7', '八': '8', '九': '9', '十': '10'}

def _先寫齊(題: str, 期: str) -> str:
    題 = re.sub('禮拜|週(?!末|年|日|[一二三四五六])', '星期', 題)
    題 = re.sub('(每|\\d|[兩二三四五六七八九十]|幾) ?個 ?(?=星期|小時|月)', '\\1 ', 題)
    題 = re.sub(f'(?:一|(?<!\\d)1) ?({期})(?=有 ?\\d+ ?{期})', '每\\1', 題)
    return re.sub(f'(?<![\\d星期第十]) ?([兩二三四五六七八九十]) ?(?={期})', lambda m: f' {_中[m[1]]} ', 題)

def 同一種份說了兩種(題: str) -> bool:
    份們 = re.findall('每 ?([^\\d，。]) ?[^\\d，。]{0,2} ?(\\d+)', 題)
    from .中文分份 import 是一份
    return any((甲 == 乙 and 幾 != 多少 and 是一份(甲) for k, (甲, 幾) in enumerate(份們) for 乙, 多少 in 份們[:k]))

def 照中文(題: str):
    from 基本.中文 import 斷, 詞庫
    from .只有一堆 import 往哪
    字 = 斷.表['每次多少']
    有 = lambda k, 文: any((w in 文 for w in 字[k]))
    期 = f"(?:{'|'.join(字['期'])})"
    位 = f"(?:{'|'.join(斷.表['兩邊比多少']['單位'])}|[^\\d\\s，。])"
    原題, 題 = (題, _先寫齊(題, 期))
    if 同一種份說了兩種(原題):
        return 原題
    得們 = '|'.join(字['得'])
    段們 = [x.strip() for x in re.split('[，。；！？]', 題) if x.strip()]
    if len(段們) < 2 or 有('不算', 題) or re.search('\\d[./%:]\\d|第 ?\\d|前 ?\\d', 題):
        return 原題
    *身, 問 = 段們
    人 = {t.字 for x in 段們 for t in 斷.切(x) if t.是('人名') or (t.是('名') and 詞庫.查(t.字)['型別'][:1] == ['人'])}
    人 = {w for w in 人 if not re.search(f'(?:一|\\d) ?[個位名隻]{w}', 題)}
    if len(人) > 1:
        return 原題
    if len(身) == 2 and (m := re.fullmatch(f'[^\\d]*每 ?(\\d+) ?({期})[^\\d]*?一 ?([次班])[^\\d]*', 身[0])):
        身, 問 = ([身[0]], '，'.join([身[1], 問]))
    if len(身) == 1 and (m := re.fullmatch(f'[^\\d]*每 ?(\\d+) ?({期})[^\\d]*?一 ?([次班])[^\\d]*', 身[0])):
        n = re.findall(f'(\\d+) ?{m[2]}', 問)
        return f'媽媽有 {n[0]} 顆糖，每 {m[1]} 顆裝一袋，最多可以裝幾袋？' if len(n) == 1 == len(re.findall('\\d+', 問)) and re.search(f'(?:幾|多少) ?{m[3]}', 問) and (int(n[0]) % int(m[1]) == 0) else 原題
    記次 = '題個關隻次局' if any((re.search(f'[^，]一 ?[題個關隻次局][^\\d，]{{0,4}}?(?:{得們})', y) for y in 身)) else '次'
    率, 次們, 另, 用 = ([], [], [], 0)
    for i, x in enumerate([*身, 問]):
        if i == len(身):
            x = re.split('幾|多少', x)[0]
        m = re.search(f'每 ?(?:一|1(?!\\d))? ?({期})([^\\d每]{{0,8}}?) ?(\\d+) ?({位})', x)
        標 = ''
        if not m and (m := re.search(f"([^\\d，一]{{2}})一 ?([題個關隻次局])([^\\d，]{{0,4}}?(?:{'|'.join(字['得'])})) ?(\\d+) ?({位})", x)):
            標, m = (m[1], (m[0], m[2], m[3], m[4], m[5], m.end()))
        if m:
            尾 = x[m[5]:] if 標 else x[m.end():]
            自 = re.search(f'(\\d+) ?{m[1]}', 尾) if not 標 else None
            向 = -1 if 有('變少', m[2]) else 1
            率.append([向, m[3], m[4], 標 + m[1], 自[1] if 自 else None, x])
            用 += 1 + bool(自)
            if len(re.findall('\\d+', x)) != 1 + bool(自):
                return 原題
            continue
        數 = re.findall(f'(\\d+) ?({位})', x)
        if not 數 and i == len(身):
            continue
        if not 數:
            if 往哪(斷.切(x)) in ('加', '減') or any((w in x for w in 斷.表['先放一邊']['不能丟的字'] if w != '空')):
                return 原題
            continue
        if 率 and len(數) == 1 and 有('進', 率[-1][5]) and re.match('又|同時|也', x) and 有('變少', x) and (數[0][1] == 率[-1][2]) and (not 率[-1][4]):
            率.append([-1, 數[0][0], 數[0][1], 率[-1][3], None, x])
            用 += 1
            continue
        for n, u in 數:
            次 = [r[3] for r in 率 if r[3].endswith(u)] or ([u] if re.fullmatch(期, x[x.index(n) + len(n):].strip()[:2]) or u in 字['期'] else [])
            長 = re.match(f'\\d+ ?({期}|[{記次}])', x[x.index(n):])
            if 長 or 次:
                次們.append((x, n, 長[1] if 長 else 次[0]))
            else:
                另.append([x, n, u])
    if not 率 or len({r[2] for r in 率}) != 1:
        return 原題
    單位 = 率[0][2]
    問的 = re.search(f'(?:幾|多少) ?({期}|{位})', 問)
    if not 問的 or any((u != 單位 for _, _, u in 另)):
        return 原題
    步: list = []

    def 記(文: str) -> str:
        步.append(文)
        return '{' + str(len(步) - 1) + '}'
    if 問的[1] == 率[0][3] and len(率) == 1 and (not 次們) and (not 率[0][4]) and (率[0][0] == 1):
        已 = [y for y in 另 if 有('已經', y[0])]
        要 = [y for y in 另 if y not in 已]
        if len(要) != 1 or len(已) > 1 or (not (有('要到', 要[0][0]) and 有('要到', 問 + 要[0][0]))) or (len(re.findall('\\d+', 題)) != 1 + len(另)):
            return 原題
        if 有('攢', 率[0][5]) and (not 有('想要', 要[0][0] + 問)):
            return 原題
        還 = 記(f'小明有 {要[0][1]} 顆糖，用掉 {已[0][1]} 顆，小明現在有幾顆糖？') if 已 else 要[0][1]
        記(f'有 {還} 個人，每條船最多坐 {率[0][1]} 人，最少需要幾條船？')
        return 步
    if 問的[1] != 單位:
        return 原題
    正, 負, 剩次 = ([], [], list(次們))
    估 = 0
    for r in 率:
        標, 自 = (r[3], r[4])
        if not 自:
            對 = [c for c in 次們 if c[2] == 標] or [c for c in 次們 if len(標) == 3 and 標[2:] == c[2] and re.search(f'{標[:2]}了? ?{c[1]} ?{c[2]}', c[0])]
            if len(對) != 1:
                return 原題
            自 = 對[0][1]
            剩次 = [c for c in 剩次 if c is not 對[0]]
        (正 if r[0] == 1 else 負).append(記(_乘.format(r[1], 自)))
        估 += r[0] * int(r[1]) * int(自)
    if any((not re.search(f'^[^\\d]*有 ?{c[1]} ?{c[2]}$', c[0]) or len(率[0][3]) != 3 or re.search('[錯沒]', 問) for c in 剩次)):
        return 原題
    本來 = False
    for x, n, _ in 另:
        往 = '' if 有('路', 單位) and 有('走', x) else 往哪(斷.切(x))
        if 有('另外加', x):
            號 = 1
        elif 往 == '減' or 有('變少', x):
            號 = -1
        elif '剩' in x:
            號 = 1 if 有('原來', 問) else 0
        elif 有('本來', x):
            號, 本來 = (1, True)
        elif re.match('(?:他|她)?(?:又|再)', x):
            號 = 1
        else:
            號 = 0
        if not 號:
            return 原題
        (正 if 號 == 1 else 負).append(n)
        估 += 號 * int(n)
    if 本來 and 有('還沒', 問) and (not 負):
        做過 = 正[:len(率)]
        正, 負, 估 = (正[len(率):], 做過, sum((int(n) for _, n, _ in 另)) * 2 - 估)
    if not 正 and (not 另):
        if not 有('一共', 問):
            return 原題
        正, 負, 估 = (負, [], -估)
    elif 負 and 有('一共', 問) and (not re.search('有|得', 問)) or (本來 and 有('一共', 問) and ('有' not in 問)) or (有('原來', 問) and (not any(('剩' in y[0] for y in 另)))) or ('剩' in 問 and (not 負)):
        return 原題
    if 估 < 0 or not 正:
        return 原題
    if len(正) + len(負) > 1:
        記(f'小明有 {正[0]} 顆糖，' + '，'.join([*(f'又買了 {v} 顆' for v in 正[1:]), *(f'用掉 {v} 顆' for v in 負)]) + '，小明現在有幾顆糖？')
    return 步
