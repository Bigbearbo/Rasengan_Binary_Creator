# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path

@lru_cache(None)
def _字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(類: str, 文: str):
    return re.search(f"(?i)\\b(?:{'|'.join(sorted(_字()[類], key=len, reverse=True))})\\b", 文)

def 照題(題: str) -> str:
    import 兩個在動
    import 單位換算
    if re.search('[\\u4e00-\\u9fff$%:]', 題) or not re.search('(?i)\\b(?:how (?:many|far|much farther|much further)|(?:what|the)(?: remaining)? distance)\\b', 題):
        return 題
    句 = re.split('(?<=[A-Za-z\\d][.?!]) (?=[A-Z])', re.sub('\\s+', ' ', 題.strip()))
    import 問句讀法
    命 = '|'.join((re.escape(w) for w in 問句讀法.載()['命令詞']))
    問 = re.sub(f'(?i)^(?:{命}) the (?:remaining distance|distance)\\b(.*)[.?]$', lambda m: f"What distance {('remains' if 'remaining' in m[0] else '')}{re.sub(' already (?=[a-z]+ed$)', ' has it already ', m[1])}?".replace('  ', ' '), 句.pop())
    m = re.match('(?i)^(?:(?P<先>(?:after|if|when|once) .+?),? )?(?P<問>(?:how (?:many|far|much (?:farther|further))|what distance) ?.+?)(?P<後>(?:,)? (?:after|if|once) .+)?\\?$', 問)
    if not m or re.search('\\d', m['問']):
        return 題
    走了 = not _有('問剩的', m['問'])
    if 走了 and (not (_有('問走了', m['問']) and _在走(m['問']))):
        return 題
    身 = ' '.join([*句, *(f"{x.strip(' ,')}." for x in (m['先'], m['後']) if x)])
    import 數詞
    整 = {w: n for n, w in enumerate(數詞.一到(12), 1)}
    身 = re.sub(f"(?i)\\b({'|'.join(整)}|\\d+) and (?:a|one)[- ]half (?=(?:hour|minute|day)s\\b)", lambda m: f'{整.get(m[1].lower()) or m[1]}.5 ', 身)
    if _有('看不懂', 身) or _有('看不懂', m['問']):
        return 題
    import 文法部件
    import 題文正規
    身 = re.sub('\\b(?:two|2) (?=([a-z]+)\\b)', lambda m: 'the ' if '地方' in 文法部件.型別(re.match('[a-z]+', 身[m.end():])[0]) else m[0], 身)
    數們 = 兩個在動.數們(身)
    長, 速, 時, 別 = ([x for x in 數們 if x[3] == 種] for 種 in ('長', '速', '時', '個'))
    if 別 or len(速) > 1 or len(時) > 1 or (bool(速) != bool(時)) or (len(長) != 2 - len(速)):
        return 題
    if (起 := re.search('\\bfrom ([A-Z][a-z]+)\\b[^.]*\\bto ([A-Z][a-z]+)', 身)) and (離 := re.search('\\bfrom ([A-Z][a-z]+)\\b', m['問'])) and (離[1] == 起[1]):
        return 題
    全 = 長[0]
    頭, 尾 = (身.rfind('. ', 0, 全[0]) + 1, 身.find('. ', 全[1]) + 1 or len(身))
    if not _有('全程', 身[頭:尾]) and 'driving' not in 身[頭:尾]:
        return 題
    if len(長) == 2:
        return 題
    誰們 = {w for w in re.findall('(?:^|\\. )([A-Z][a-z]+)(?= (?:[a-z]+s|has|is|needs|must|drove|ran|walked) )', 身) if w not in ('The', 'It', 'He', 'She', 'They', 'After', 'If', 'When')}
    主們 = [m[1].split()[-1] for x in 題文正規.切句(身) if (m := re.match('(?:An?|The|Another) ((?:[a-z]+ ){0,2}?[a-z]+) (?=(?:must|has|needs?|plans?|wants?|is|drives?|travels?|goes|went|drove|traveled|runs|flies|walks|hikes|bikes|rides|moves)\\b)', x))]
    if len({x for x in 主們 if not _有('全程', x)}) > 1:
        return 題
    if len(誰們) > 1 or not _在走(身):
        return 題
    單位 = lambda x: 單位換算.單位(x[4].split()[0]).english[1]
    寫 = lambda x: re.split('[ -]', 身[x[0]:x[1]])[0]
    長單, (速長, 速時) = (單位(全), (速[0][4].split()[0], 速[0][4].split()[-1]))
    if 單位換算.單位(速長).english[1] != 長單 or 單位換算.單位(時[0][4]).english[0] != 單位換算.單位(速時).english[0]:
        return 題
    if float(寫(速[0]).replace(',', '')) * float(寫(時[0]).replace(',', '') if re.match('\\d', 寫(時[0])) else 時[0][2]) > float(寫(全).replace(',', '')):
        return 題
    if 走了:
        return f'Tom needs to drive {寫(全)} {長單}. Tom drives for {寫(時[0])} {單位換算.單位(時[0][4]).english[時[0][2] != 1]} at {寫(速[0])} {長單} per {單位換算.單位(速時).english[0]}. How many {長單} does Tom drive?'
    return f'Tom needs to drive {寫(全)} {長單}. Tom drives for {時[0][2]} {單位換算.單位(時[0][4]).english[時[0][2] != 1]} at {寫(速[0])} {長單} per {單位換算.單位(速時).english[0]}. How many more {長單} does Tom need to drive?'

def _在走(身: str) -> bool:
    import 兩個在動
    import 詞形
    return any((兩個在動.會走(w) or 兩個在動.會走(詞形.動詞原形(w) or w) or (w.endswith('ing') and (兩個在動.會走(w[:-3]) or 兩個在動.會走(w[:-3] + 'e'))) for w in re.findall('[a-z]+', 身)))
_路 = '(?P<路>(?!(?:same|whole|entire|first|second|third|next|last|other) )[a-z]+ (?:road|leg|path|trail|track|street|section|stretch|route|lane|highway))'

def 別條路的速度(題: str) -> str:
    import 題文正規
    from 事實種類 import 分不清, 題目沒說
    if not re.search('(?i)\\bper hour\\b|\\bmph\\b|\\ban hour\\b|\\bper minute\\b', 題):
        return 題
    *句, 問 = 題文正規.切句(題)
    問路 = {m['路'] for m in re.finditer(f'\\bthe {_路}\\b', 問)}
    速 = [x for x in 句 if re.search('(?i)\\b(?:per|an) (?:hour|minute)\\b|\\bmph\\b', x)]
    速路 = [{m['路'] for m in re.finditer(f'\\b(?:on|along|over) the {_路}\\b', x)} for x in 速]
    if len(問路) == 1 and 速 and all(速路) and (not any((問路 & r for r in 速路))):
        raise 分不清(題目沒說(f'在 {next(iter(問路))} 上多快，沒說；說的是 {next(iter(速路[0]))}'))
    return 題

def 一起曬(題: str) -> str:
    import 題文正規
    *句, 問 = 題文正規.切句(re.sub('\\s+', ' ', 題.strip()))
    做 = '(?P<做>dry|bake|cook|boil|melt|freeze|charge|soak|cool|roast|set|ripen)'
    甲 = re.fullmatch(f'(?:An?|One|Two|Three|Four|Five|Each|Every|It takes|\\d+)(?: [a-z]+)+? (?:takes?|needs?) (?P<數>\\d+|one|two|three|four|five|six|seven|eight|nine|ten) (?P<單>second|minute|hour|day)s? to {做}\\b[^,;]*?\\.?', 句[0]) if len(句) == 1 else None
    乙 = re.fullmatch(f'How (?:long|many (?P<單>second|minute|hour|day)s) (?:do|does|will|would) (?:\\d+|[a-z]+) (?:[a-z]+ )+?(?:take|need) to {做} (?:[a-z ]+ )?(?:together|at the same time|side by side|at once|all at once)\\b[^,;]*\\?', 問)
    if not 甲 or not 乙 or 甲['做'] != 乙['做'] or (乙['單'] and 乙['單'] != 甲['單']) or re.search('(?i)\\b(?:at a time|one by one|one after|only)\\b', 題):
        return 題
    return f"Tom works for {甲['數']} {甲['單']}s. How many {甲['單']}s does Tom work?"
