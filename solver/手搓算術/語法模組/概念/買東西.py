# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_中 = {'一': 1, '兩': 2, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9, '十': 10}

def _數(字: str) -> int:
    return int(_中.get(字, 字))

def 照中文(題: str) -> str:
    from 基本.中文.斷 import 表
    字 = 表['買東西']
    段們 = [x.strip() for x in re.split('[，。；！？]', 題) if x.strip()]
    *身, 問 = 段們
    if (m := re.fullmatch('([^，]*\\d[^幾多]*?)((?:一共|總共)?(?:需?要|應)?付[^\\d]*)', 問)):
        身, 問 = ([*身, m[1]], m[2])
    if (折 := [i for i, x in enumerate(身) if re.fullmatch('[^\\d]*便宜了? ?\\d+ ?元', x) and (not re.search('一共|總共|共', x))]) and len(折) == 1 and (0 < 折[0] < len(身) - 1):
        原 = re.findall('(\\d+) ?元', '，'.join(身[:折[0]]))
        後 = 照中文('，'.join(身[:折[0]] + 身[折[0] + 1:]) + '，' + 問 + '？') if len(原) == 1 else ''
        if 後.count(f" {(原[0] if 原 else '')} 元的") != 1:
            return 題
        少 = re.search('便宜了? ?(\\d+)', 身[折[0]])[1]
        return [f'小明有 {原[0]} 元，用掉 {少} 元，小明還剩幾元？', 後.replace(f' {原[0]} 元的', ' {0} 元的')]
    if (m := re.search(f"(?:1|一) ?{字['量詞']}([^\\d，。]{{1,8}}?)(?:的?價錢)?比 ?(?:1|一) ?{字['量詞']}([^\\d，。]{{1,8}}?)(貴|便宜)了?(?:幾|多少) ?元", 問)) and len(身) == 2:
        價們 = [re.fullmatch(f"[^\\d]*?(?<!\\d)(\\d+|[一兩二三四五六七八九十]) ?{字['量詞']} ?(?:(?:一樣|相同)的)?([^\\d，。]{{1,8}}?)(?:一共|總共|共)?(?:賣|要|是|只要|花了|付了)? ?(\\d+) ?元", re.sub('(\\d+) ?元的([^\\d，。]{1,8})$', '\\2 \\1 元', x)) for x in 身]
        if not all(價們) or {x[2] for x in 價們} != {m[1], m[2]} or m[1] == m[2]:
            return 題
        步, 一個 = ([], {})
        for x in 價們:
            一個[x[2]] = x[3]
            if _數(x[1]) > 1:
                步.append(f'小明有 {x[3]} 顆糖，平分給 {_數(x[1])} 個人，每個人可以分到幾顆糖？')
                一個[x[2]] = '{%d}' % (len(步) - 1)
        甲, 乙 = (m[1], m[2]) if m[3] == '貴' else (m[2], m[1])
        return [*步, f'小明有 {一個[甲]} 顆糖，小華有 {一個[乙]} 顆糖，小明比小華多幾顆糖？']
    if any((w in 題 for w in 字['不算'])) or not re.search('(?:幾|多少)(?:塊錢|元|塊|錢)', 問) or re.search('\\d[./%]\\d', 題):
        return 題
    找 = any((w in 問 for w in 字['找回']))
    if not 找 and (not any((w in 問 for w in 字['一共']))):
        return 題
    量, n = (字['量詞'], '(\\d+|[一兩二三四五六七八九十])')
    價, 買, 付, 各, 用 = ([], [], [], 0, 0)
    for 段 in [*身, *([問] if re.search('\\d', 問) else [])]:
        文, 前用 = (re.sub('(?<!\\d)(1|一) ?張 ?(?=\\d+ ?元(?:的)?(?:鈔票|紙鈔|鈔))', lambda m: '' if m[1] == '一' else '', 段), 用)
        用 += len(re.findall('(?<!\\d)1 ?張 ?(?=\\d+ ?元(?:的)?(?:鈔票|紙鈔|鈔))', 段))
        for m in re.finditer(f'{n} ?({量}) ?(\\d+) ?元的([^\\d，。和]{{1,8}})', 文):
            買.append((_數(m[1]), m[2], m[4], int(m[3])))
            用 += 1 + m[1].isdigit()
        文 = re.sub(f'{n} ?({量}) ?(\\d+) ?元的[^\\d，。和]{{1,8}}', '', 文)
        if (m := re.search(f'各[買拿點]了? ?{n} ?(?:{量})', 文)):
            各, 用, 文 = (_數(m[1]), 用 + m[1].isdigit(), 文.replace(m[0], ''))
        if (m := re.search(f"(?:{'|'.join(字['付'])})[^\\d，。]{{0,6}}? ?(\\d+) ?元", 文)):
            付.append(int(m[1]))
            用, 文 = (用 + 1, 文.replace(m[0], ''))
        for m in re.finditer(f'(?:每|(?<!\\d)1|一) ?({量})([^\\d，。]{{0,8}}?)(?:賣|要|是|只要)? ?(\\d+) ?元', 文):
            價.append((m[1], m[2], int(m[3])))
            用 += 1 + ('1' in m[0][:2])
        文 = re.sub(f'(?:每|(?<!\\d)1|一) ?({量})([^\\d，。]{{0,8}}?)(?:賣|要|是|只要)? ?(\\d+) ?元', '', 文)
        if re.search('買|點了|拿了', 段):
            for m in re.finditer(f'{n} ?({量})([^\\d，。和]{{0,8}})', 文):
                買.append((_數(m[1]), m[2], re.sub('(?:當|送|給|要|來|分|想|準備|回家).*$', '', m[3]), None))
                用 += m[1].isdigit()
        if 用 == 前用 and re.search('\\d', 段):
            return 題
    if 用 != len(re.findall('\\d+', 題)) or len(付) > 1 or 找 != bool(付):
        return 題
    if not 買 and (not 各) and 找 and (len(價) == 1) and re.search('買', 題):
        買 = [(1, 價[0][0], 價[0][1], None)]
    if 各:
        買 += [(各, u, w, p) for u, w, p in 價]
        價 = []
    if len(價) > 1 and (not any((w for _, w, _ in 價))):
        價 = [(u, (m := re.search(f'([^\\d，。]{{1,8}})(?:每|1|一) ?{u}(?:賣|要|是)? ?{p} ?元', 題)) and m[1] or '', p) for u, _, p in 價]
    出, 用過 = ([], set())
    for 幾, u, w, p in 買:
        if p is None:
            對 = [i for i, (u2, w2, _) in enumerate(價) if w and w2 and (w in w2 or w2 in w)] or [i for i, (u2, w2, _) in enumerate(價) if u2 == u and (not (w and w2))]
            if len(對) != 1:
                return 題
            用過.add(對[0])
            p = 價[對[0]][2]
        出.append((幾, p))
    物 = 字['換成']
    if not 1 <= len(出) <= len(物) or 用過 != {*range(len(價))}:
        return 題
    買的 = '和 '.join((物[i].format(幾, p) for i, (幾, p) in enumerate(出)))
    return f'小明買了 {買的}，' + (f'付了 {付[0]} 元，可以找回幾元？' if 找 else '一共要付幾元？')
