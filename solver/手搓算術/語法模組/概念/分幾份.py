# -*- coding: utf-8 -*-
from __future__ import annotations
import re

def 照中文(題: str) -> str:
    from 基本.中文.斷 import 表
    字 = 表['分幾份']
    有 = lambda k, 文: any((w in 文 for w in 字[k]))
    段們 = [x.strip() for x in re.split('[，。；！？]', 題) if x.strip()]
    *身, 問 = 段們
    數 = [(x, n) for x in 身 for n in re.finditer('(\\d+) ?([^\\d\\s，。])', x)]
    單 = lambda u: '個' if u in 字['數人'] else u
    問的 = re.search('(?:幾|多少) ?([^\\d\\s，。])', 問)
    if len(數) != 2 or len(re.findall('\\d+', 題)) != 2 or (not 問的) or 有('不算', 題):
        return 題
    每 = [y for y in 數 if re.search(f"每[^，。]*$|(?:一|(?<!\\d)1) ?[^，。\\d]{{2,7}}(?:{'|'.join(字['裝得下'])})[^，。\\d]{{0,2}}$", y[0][:y[1].start()])]
    if len(每) != 1:
        return 題
    全, = (n for y, n in 數 if (y, n) != 每[0])
    份 = 每[0][1]
    if 單(全[2]) != 單(份[2]) or int(全[1]) < int(份[1]):
        return 題
    from .只有一堆 import 同一種, 整個名字
    from 基本.中文 import 斷
    名 = [整個名字(斷.切(文)) for y, n in 數 if (文 := y[n.end():].strip())]
    問物 = 整個名字(斷.切(文)) if (文 := 問[問的.end():].strip()) else ''
    問那個 = 單(問的[1]) == 單(份[2]) and all((同一種(問物, w) for w in 名))
    if 單(問的[1]) == 單(份[2]) and (not 問那個) and (not (問物 and 問物 in 每[0][0][:份.start()])):
        return 題
    if 有('剩', 問) and 問那個:
        return f'媽媽有 {全[1]} 顆糖，每 {份[1]} 顆裝一袋，剩下幾顆糖？'
    if 問那個:
        return 題
    if 有('至少', 題[題.rfind(每[0][0]):]) and (not 有('最多', 問)):
        return f'有 {全[1]} 個人，每條船最多坐 {份[1]} 人，最少需要幾條船？'
    if 有('最多', 問) or 有('裝滿', 問) or int(全[1]) % int(份[1]) == 0:
        return f'媽媽有 {全[1]} 顆糖，每 {份[1]} 顆裝一袋，最多可以裝幾袋？'
    return 題
