# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from functools import lru_cache
import 拆兩句
from 基本.查 import 字式
_數 = '\\d[\\d,]*(?:\\.\\d+)?'
_剩 = re.compile(f"(?P<前>(?:(?P<主>[A-Z][A-Za-z. ]*?) (?P<有>has|have|had) )?(?P<幾>{_數}|[A-Z][a-z]+) (?P<物>[a-z]+(?: of [a-z]+| (?!remain)[a-z]+)?)) (?P<剩>{字式('剩下來')}|remained|remains)(?P<處> (?:in|on|at) (?:the|his|her|their|its) [a-z]+)? (?:from|of|out of) (?:the|his|her|their|its|an) (?:original|initial|starting) (?:(?:stock|supply|total|amount|number|batch|group|set) of )?(?P<原>{_數})(?: [a-z]+(?: [a-z]+)?)?\\.")
_開場 = re.compile('Before (?:the|his|her|their|any) [^,\\d]+ (?:started|began|opened|arrived|came), (?=(?:there|[A-Z]|the|a|an|he|she|they|it)[^,]* (?:had|were|was|held|contained) )')
_存著 = re.compile(f"(?P<前>[A-Z][A-Za-z. ]*? (?:has|have|had) (?:{字式('沒說幾個')}|\\$?{_數})(?: [a-z]+)?) (?:saved|stored|saved up|put away|set aside)(?: (?:up )?(?:in|for) [^,\\d]+)?\\.")
_比打算 = re.compile(f'(?P<前>.+ {_數} (?:more|fewer|less)(?: [a-z]+){{0,2}} than) (?:what )?(?P<誰>he|she|they|it|[A-Z][a-z]+) (?:had )?(?:originally |first )?(?P<打算>planned)(?: on [a-z]+ing| to [a-z]+)?(?: at first| originally)?\\.')

@lru_cache(1)
def _有的一半() -> tuple:
    import 數詞
    import 題文正規
    誰的 = {主: 所 for 所, 主 in 題文正規.載()['所有格主格'].items() if not 所.startswith('_') and isinstance(主, str)}
    return (re.compile(f"(?P<前>.+ [a-z]+ )(?P<幾>half|(?:a|one) (?:{'|'.join(數詞.分母值)})) as many (?P<物>[a-z]+(?: [a-z]+)?) as (?P<誰>{'|'.join(誰的)}) (?:had|has|have)(?: in stock| on hand)?\\."), 誰的)

def 拆一半(句: str) -> list:
    式, 誰的 = _有的一半()
    if not (m := 式.fullmatch(句)):
        return []
    新 = 拆兩句.寫(句, [(0, m.end('幾')), f" of {誰的[m['誰']]} ", (m.start('物'), m.end('物')), '.'])
    return 新 if str(新[0][0]) != 句 else []

def 拆(句: str) -> list:
    if 句.rstrip().endswith('?') or not 句.isascii():
        return []
    if (m := _剩.fullmatch(句)):
        物 = (m.start('物'), m.end('物'))
        原 = [(m.start('主'), m.end('主')), ' had ', (m.start('原'), m.end('原')), ' ', 物, ' at first.'] if m['主'] else ['There were ', (m.start('原'), m.end('原')), ' ', 物, ' at first.']
        後 = [(0, m.end('前')), ' left.'] if m['主'] else [(0, m.end('處') if m['處'] else m.end('剩')), '.']
        return 拆兩句.寫(句, 原, 後)
    if (m := _開場.match(句)):
        return 拆兩句.寫(句, [(m.end(), len(句))])
    if (m := _比打算.fullmatch(句)):
        新 = 拆兩句.寫(句, [(0, m.end('前')), ' ', (m.start('誰'), m.end('誰')), ' ', (m.start('打算'), m.end('打算')), '.'])
        return 新 if str(新[0][0]) != 句 else []
    if (m := _存著.fullmatch(句)):
        return 拆兩句.寫(句, [(0, m.end('前')), '.'])
    return []
