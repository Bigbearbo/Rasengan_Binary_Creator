# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 標準問 as 標
_裝 = re.compile('(?i)\\b(?P<容>groups|boxes|bags|cartons|packs|cases|crates|shelves|trays|baskets|sets|jars|packages|bundles|rows) (?:of|holding|with|that hold) (?P<數>\\d+)\\b')
_問幾份 = re.compile('(?i)\\bhow many (?:(?P<滿>full|complete|whole) )?(?P<容>[a-z]+)\\b')

@lru_cache(1)
def _字() -> tuple:
    夾 = Path(__file__).with_name('概念')
    壞 = json.loads((夾 / '一進一出.json').read_text(encoding='utf-8'))['壞了還在']
    壞 = [x for x in 壞 if x not in ('empty', 'dirty')]
    好 = json.loads((夾 / '每份先加減.json').read_text(encoding='utf-8'))['剩']
    return (re.compile(f"(?i)(?<!un)\\b(?:{'|'.join(壞)}|do(?:es)? not work|don't work|faulty)\\b"), re.compile(f'(?i){好}'))

def 先算(題: str, 問一題) -> str:
    壞, 好 = _字()
    if not 題.isascii() or not 壞.search(題) or re.search('(?i)\\b(?:each|every|percent|half|third|then|another|more|buys?|bought|sells?|sold|gives?|gave|if|some|all but|except|only|so far|to (?:wash|do|clean|fix))\\b|[%$/]', 題):
        return ''
    *身, 問 = 標.句們(題) or ['']
    import 詞形
    if not 身 or 標.數們(問):
        return ''
    文 = ' '.join(身)
    裝 = _裝.search(文)
    裝句 = next((x for x in 身 if 裝 and 裝[0] in x), '')
    數 = [d for x in 身 for d in 標.數們(x.replace(裝[0], '◯') if 裝 else x)]
    if len(數) != 2 or (裝 and 標.數們(裝句.replace(裝[0], '◯'))):
        return ''
    全, 壞數 = 數
    說 = ' '.join((x for x in 身 if x != 裝句))
    if 壞.search(說) is None or (壞數['名'] and 壞數['名'] not in (全['名'], 'one') and (not 壞數['名'] == '')) or int(壞數['值']) >= int(全['值']) or (說.find(壞.search(說)[0]) < 說.find(全['值'])):
        return ''
    要 = 裝句 if 裝 else 問
    只說剩 = '(?i)\\b(?:left|remain\\w*|still)\\b'
    是壞, 是好 = (bool(壞.search(要)), bool(好.search(re.sub(只說剩, '', 要))) or bool(re.search('(?i)\\bnot (?:broken|cracked|rotten|damaged|defective)\\b', 要)))
    if 是好:
        量 = 標.問數(問一題, 標.差(全['值'], 壞數['值']))
    elif 是壞:
        量 = 壞數['值']
    else:
        return ''
    if not 裝:
        return 標.差(全['值'], 壞數['值']) if 是好 and re.search('(?i)\\bhow many\\b', 問) else ''
    m = _問幾份.search(問)
    if not 量 or not m or 詞形.幹(m['容']) != 詞形.幹(裝['容']):
        return ''
    if not m['滿'] and int(量) % int(裝['數']) and (not re.search('(?i)\\bfill', 問)):
        return ''
    return f"Each hat costs {裝['數']} dollars. Tom has {量} dollars. How many hats can Tom buy?"
