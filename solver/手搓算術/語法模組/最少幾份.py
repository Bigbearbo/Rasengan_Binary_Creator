# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 出口檢查

@lru_cache(1)
def 字表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(項: str, 文: str):
    return re.search(f'(?i){字表()[項]}', 文)

def _原形(字: str) -> str:
    import 詞形
    return 詞形.幹(字.lower()) or 字.lower()

def _問哪種(問: str) -> str:
    m = _有('越少越好', 問) or re.search('(?i)\\bhow many ((?:[a-z-]+ ){0,2}?[a-z]+) (?:are|is|will|would|do|does|must|should)\\b', 問) or re.search('(?i)\\b(?:minimum|smallest|least|fewest|lowest)(?: possible)? number of ((?:[a-z-]+ ){0,2}?[a-z]+)(?= required| needed| that|[.?]| the | he | she | they )', 問) or re.search('(?i)\\bthe fewest ((?:[a-z-]+ ){0,2}?[a-z]+)(?= required| needed|[.?])', 問)
    return _原形(m[1].split()[-1]) if m and (_有('越少越好', 問) or _有('問要幾份', 問)) and (_原形(m[1].split()[-1]) != m[1].split()[-1].lower()) else ''

def _是人(字: str) -> bool:
    import 文法部件
    return bool(字) and '人' in 文法部件.型別(字)

def _認(身: list, 種: str) -> dict | None:
    from 單位換算 import 單位
    from 基本.查 import 動作類
    得 = dict.fromkeys(('總', '份', '有', '有份', '司機', '總物', '份物'), '')
    for 句 in 身:
        有台 = None
        for m in re.finditer('(?<![\\w.])(\\d+)(?:-[a-z]+)?((?: [a-z]+){0,3})', 句):
            字們 = [_原形(w) for w in m[2].split()]
            前有種 = 種 in [_原形(w) for w in re.findall('[A-Za-z]+', 句[:m.start()])]
            if 字們[:1] and _有('開車的', m[2].split()[0]):
                項 = '司機'
            elif 種 in 字們[:2]:
                項 = '有'
                有台 = m
            elif 有台:
                項 = '有份' if _有('裝得下', 句[有台.end(1):m.start()]) else ''
            elif 前有種 and _有('裝得下', 句[:m.start()]):
                項 = '份'
            else:
                項 = '總'
            if not 項 or 得[項] or (項 != '司機' and any((單位(w) for w in m[2].split()[:1]))):
                return None
            if 項 == '總' and 動作類((句[:m.start()].split() or [''])[-1].lower()) == '用掉':
                return None
            if 項 == '總' and re.search('(?i)\\b(?:each|every|apiece|per)\\b', 句):
                return None
            得[項] = m[1]
            if 項 in ('總', '份', '有份'):
                位 = next((i for i, w in enumerate(字們) if re.fullmatch(字表()['位子'], w)), 0)
                名 = 字們[位 - 1] if 位 and _是人(字們[位 - 1]) else next((w for w, 原 in zip(字們, m[2].split()) if w != 原), '')
                if 項 == '總':
                    得['總物'] = 名
                elif 名 and (not re.fullmatch(字表()['位子'], 名)):
                    得['份物'] = 名
        if 有台 and (not _有('已經有', 句)):
            return None
    return 得

def 先算(題: str, 問一題) -> str:
    import 題文正規
    from 比例的說法 import _寫成數字
    if not 題.isascii():
        return ''
    *身, 問 = 題文正規.切句(題) or ['']
    除幾, 問 = 出口檢查.拿掉除了(問)
    if 除幾 and (not 問):
        return ''
    寫 = re.search('(?i)\\b(\\d+)-(?:seat|passenger|person) ', 問)
    問 = 問.replace(寫[0], '', 1) if 寫 else 問
    if not (種 := _問哪種(問)):
        return ''
    文 = ' '.join(身)
    for 式 in 字表()['不算的']:
        文 = re.sub(f'(?i){式}', '', 文)
    文 = re.sub('\\bNo ([a-z]+) (?:may|can|could) (carry|hold|seat|take) more than ', 'Each \\1 can \\2 ', 文)
    身 = [re.sub('(?<=\\d) and (?=\\d)', ' ', _寫成數字(x)) for x in 題文正規.切句(文)]
    if _有('不碰', ' '.join(身)) or re.search('\\d', 問) or (not (得 := _認(身, 種))):
        return ''
    if 寫 and (not 得['份']):
        得['份'] = 寫[1]
    if not (得['總'] and 得['份']):
        return ''
    有司機 = bool(得['司機'])
    if 得['份物'] and 得['總物'] and (得['份物'] != 得['總物']) and (not (_是人(得['份物']) and _是人(得['總物']))):
        return ''
    if 有司機 and (not (得['份物'] and _是人(得['份物']) and (not _有('開車的', 得['份物'])))):
        return ''
    if bool(得['有']) != bool(得['有份']) or bool(得['有']) != bool(_有('問另外要', 問)):
        return ''
    總 = 得['總']
    if 得['有']:
        坐了 = _問數(問一題, f"There are {得['有']} boxes with {得['有份']} marbles each. How many marbles are there in all?")
        if not 坐了 or int(坐了) >= int(總):
            return ''
        總 = _問數(問一題, f'Tom has {總} marbles. Tom loses {坐了} marbles. How many marbles does Tom have now?')
    if 除幾 and 總:
        if int(除幾) >= int(總):
            return ''
        總 = _問數(問一題, f'Tom has {總} marbles. Tom loses {除幾} marbles. How many marbles does Tom have now?')
    if not 總:
        return ''
    新 = f"Tom has {總} marbles. A box can hold {得['份']} marbles. How many boxes are needed to hold all the marbles?"
    if 有司機 and (not ((要 := _問數(問一題, 新)) and int(要) <= int(得['司機']))):
        return ''
    return 新

def _問數(問一題, 題: str) -> str:
    果 = 問一題(題)
    return str(果['答']) if 果['判'] == '答' and re.fullmatch('\\d+', str(果['答'])) else ''
