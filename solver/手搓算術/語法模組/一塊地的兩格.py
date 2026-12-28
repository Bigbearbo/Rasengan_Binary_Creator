# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 尺寸句 as 法
import 拔問
_說 = {'長': 'length', '寬': 'width', '高': 'height', '周長': 'perimeter', '邊': 'side'}
_小 = {'by', 'how', 'much', 'many', 'does', 'do', 'did', 'is', 'are', 'was', 'its', 'it', 'the', 'a', 'an', 'one', 'each', 'of', 'than', 'times', 'as', 'what', 'and', 'between', 'in', 'that', 'equal', 'to'}
_比字 = {'longer': '長', 'wider': '寬', 'taller': '高', 'higher': '高', 'shorter': '長', 'narrower': '寬'}
_差字 = {'exceed', 'exceeds', 'difference', 'differ', 'more', 'greater', 'larger', 'bigger', 'less', 'smaller'}
_少字 = {'less', 'smaller', 'shorter', 'narrower'}

def 問的(問: str):
    from 一塊地的幾格 import _字
    if re.search('\\d', 問) or not 問.strip().endswith('?'):
        return None
    文 = re.sub("\\bside lengths?\\b|\\bside's length\\b|\\blength of (?:one|a|each|its) side\\b", 'side', 問.strip().rstrip('?').lower().replace('’', "'"))
    字 = re.findall('[a-z]+', re.sub("'s\\b", '', 文))
    表 = _字()
    格 = {**{w: '長' for w in ('long', 'length')}, **{w: '寬' for w in ('wide', 'width')}, **{w: '高' for w in ('tall', 'height', 'high')}, 'perimeter': '周長', 'side': '邊', 'sides': '邊', 'edge': '邊'}
    單們 = [w for w in 字 if re.fullmatch(法._長度字 if hasattr(法, '_長度字') else 'meters|feet|yards|inches|centimeters|miles|kilometers|cm|m|ft', w)]
    處 = [(i, 格[w]) for i, w in enumerate(字) if w in 格]
    比 = [(i, w) for i, w in enumerate(字) if w in _比字]
    倍 = 'times' in 字
    if len(處) == 1 and len(比) == 1 and ('than' in 字) and (not 倍):
        處 = [(比[0][0], _比字[比[0][1]]), *處]
    if len(處) != 2 or 處[0][1] == 處[1][1] or len(比) > 1 or (len(單們) > 1):
        return None
    if not 倍 and (not ({*字} & _差字 or 比)) or (倍 and {*字} & {'exceed', 'exceeds', 'difference', 'differ', *_少字}):
        return None
    餘 = [w for i, w in enumerate(字) if w not in _小 | _差字 | {*格} | {*_比字} | {*單們} | frozenset(拔問._字()['命令'])]
    if len(餘) > 2 or (len(餘) == 2 and 餘 != re.findall('[a-z]+', ' '.join(餘))) or (餘 and ' '.join(餘) not in ' '.join(字)):
        return None
    if 餘 and 餘[-1] in 表['小字']:
        return None
    甲, 乙 = (處[0][1], 處[1][1])
    if 倍:
        k = 字.index('times')
        後 = 字[k + 1:]
        if k > 處[0][0]:
            pass
        elif 比 or {*後} & {'more', 'greater', 'larger', 'bigger'}:
            if 'than' not in 後:
                return None
        elif 後[:1] == ['as']:
            pass
        elif len(後) >= 2 and 'is' in 後 and (處[0][0] < k + 1 + 後.index('is') < 處[1][0]):
            甲, 乙 = (乙, 甲)
        else:
            return None
        return ('倍', 甲, 乙, ' '.join(餘), '')
    if 'difference' in 字 or 'differ' in 字:
        return ('差多少', 甲, 乙, ' '.join(餘), 單們[0] if 單們 else '')
    if 'than' not in 字 and (not {'exceed', 'exceeds'} & {*字}):
        return None
    if {*字} & _少字:
        甲, 乙 = (乙, 甲)
    return ('差', 甲, 乙, ' '.join(餘), 單們[0] if 單們 else '')

def 標準問句(哪種: str, 甲: str, 乙: str, 誰: str, 單: str) -> str:
    前 = f'the {_說[甲]} of the {誰}' if 誰 else f'its {_說[甲]}'
    if 哪種 == '倍':
        return f'{前[0].upper()}{前[1:]} is how many times its {_說[乙]}?'
    if 哪種 == '差':
        return f'By how many {單} does {前} exceed its {_說[乙]}?'
    return f'By how many {單} do {前} and its {_說[乙]} differ?'
_倍式 = re.compile('(?P<前>(?:The|Its) [a-z ]+?) is how many times (?P<乙>its [a-z]+)\\?')
_差式 = re.compile('By how many (?P<單>[a-z]+) (?:does (?P<前>.+) exceed|do (?P<前二>.+) and) (?P<乙>its [a-z]+)(?: differ)?\\?')

def 換成描述(問句: str) -> str:
    if (m := _倍式.fullmatch(問句.strip())):
        return f"{m['前'][0].lower()}{m['前'][1:]} is ¿ times {m['乙']}"
    if (m := _差式.fullmatch(問句.strip())):
        return f"{m['前'] or m['前二']} is ¿ {m['單']} more than {m['乙']}"
    return ''

def 照題(句們: list) -> list:
    from 一塊地的幾格 import _長度
    if len(句們) < 2 or not (們 := 問的(句們[-1])):
        return 句們
    哪種, 甲, 乙, 誰, 單 = 們
    單位們 = {法._單數(x) for x in re.findall(f'\\d (?:square )?({_長度})', re.sub('(?<=\\d)-', ' ', ' '.join(句們[:-1])))}
    if not 單 and 哪種 != '倍':
        if len(單位們) != 1:
            return 句們
        單 = next((re.search(f'\\d (?:square )?({_長度})', s)[1] for s in 句們[:-1] if re.search(f'\\d (?:square )?({_長度})', re.sub('(?<=\\d)-', ' ', s))))
        單 = {'foot': 'feet', 'meter': 'meters', 'inch': 'inches', 'yard': 'yards', 'centimeter': 'centimeters'}.get(單, 單)
    return [*句們[:-1], 標準問句(哪種, 甲, 乙, 誰, 單)]
