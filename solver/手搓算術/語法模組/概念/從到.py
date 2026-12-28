# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(文: str, 們) -> bool:
    return any((re.search(f'(?i)(?<![\\w-]){re.escape(w)}(?![\\w-])', 文) for w in 們))

def 照題(題: str) -> str:
    if __import__('概念.時刻和編號', fromlist=['只用幾號']).只用幾號(題):
        return 題
    return _認(題)[0] or 題

def 缺什麼(題: str) -> str:
    return _認(題)[1]

def _認(題: str) -> tuple:
    import 接基本行
    import 英文拆接
    import 題文正規
    題2 = 英文拆接.大數字(題, 2)
    m = re.search('(?i)\\b(?:(?P<編>numbered)(?: from)?|from) (?P<甲名>[a-z]+ )?(?P<甲>\\d+)(?P<甲後> [a-z]+)?(?: (?:on|in) [A-Za-z]+)? to (?P<乙名>[a-z]+ )?(?P<乙>\\d+)(?P<乙後> [a-z]+)?', 題2)
    if not m or 接基本行.中文題(題) or re.search('[%$/:]|\\d\\.\\d', 題2) or (len(re.findall('\\d+', 題2)) != 2) or _有(題2, ('percent', 'percentage', 'fraction', 'ratio', 'part', 'each', 'every', 'per', 'twice', 'half', 'average', 'except', 'skipped', 'p.m', 'a.m', "o'clock")):
        return ('', '')
    *身, 問 = 題文正規.切句(題2)
    甲, 乙, 前 = (int(m['甲']), int(m['乙']), 題2[:m.start()])
    名 = (m['甲名'] or '').strip().lower() or (next((w for w in re.findall('[a-z]+', 問.lower())[2:4] if w in 字()['一頁一頁的'] and re.search(f'(?i)\\b{w}\\b', 前)), '') if m['編'] else '')
    if 名 and 名 in 字()['一頁一頁的'] and ((m['乙名'] or 名).strip().lower() == 名):
        if not (m['編'] or (名 in ('page', 'pages') and re.search('(?i)\\bread', 題2)) or _有(題2, 字()['頭尾都算'])) or not re.search(f"(?i)\\bhow many (?:[a-z]+ )?{名.rstrip('s')}s\\b", 問):
            return ('', '')
        if 乙 < 甲:
            return ('', f'從第 {甲} 到第 {乙} 是倒著的，數對不起來')
        return (f'There were {乙} people in the room. {甲} people left the room. 1 person came into the room. How many people are in the room now?', '')
    多, 少 = (_有(前[-40:], 字()[k]) for k in ('變多', '變少'))
    if 多 == 少 or not _有(問, 字()['問差多少']) or m['甲名'] or m['乙名'] or (m['甲後'] and m['乙後'] and (m['甲後'] != m['乙後'])):
        return ('', '')
    if (乙 < 甲) == 多:
        return ('', f"說變{('多' if 多 else '少')}了，可是從 {甲} 到 {乙}，數對不起來")
    return (f'There were {max(甲, 乙)} people in the room. {min(甲, 乙)} people left the room. How many people are in the room now?', '')
