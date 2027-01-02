# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def _表() -> dict:
    d = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

    def 攤(式: str) -> str:
        for 名, 值 in d['代'].items():
            式 = 式.replace(名, 值)
        return 式
    頭 = '(?P<前>(?:.*, )?(?:[Nn]ow,? |[Tt]hen,? |[Aa]fterwards?,? )?)'
    return {k: [re.compile(頭 + 攤(x) + '\\.') for x in d[k]] for k in ('兩個人', '兩樣', '前面那兩樣')} | {'比': re.compile(攤(d['比'])), '並排的比': re.compile(攤(d['並排的比'])), '加了就一樣': re.compile(d['加了就一樣']), '看': re.compile(d['有這些字才看'])}

def _多(物: str) -> str:
    import 文法部件
    import 詞形
    尾 = 物.split()[-1]
    return 'many' if 詞形.幹(尾) not in ('', None, 尾) or {'人', '動物'} & {*文法部件.型別(尾)} else 'much'

def _人們(句們: list) -> list:
    import 句子成分
    出 = []
    for 句 in 句們:
        出 += [w for w in re.findall('\\b[A-Z][a-z]+\\b', 句) if 句子成分.是人名(w) and w not in 出]
    return 出

def _大(s: str) -> str:
    return s[:1].upper() + s[1:]

def _換(句: str, 前文: list) -> str:
    for 哪, 式們 in _表().items():
        for m in (m for 式 in (式們 if isinstance(式們, list) else ()) if (m := 式.fullmatch(句))):
            g = m.groupdict()
            if 哪 == '兩個人':
                甲, 乙 = (g['甲'], g['乙']) if g.get('甲') else 人 if len((人 := _人們([*前文, g['前']]))) == 2 else ('', '')
                if not 甲 or 甲 == 乙:
                    return 句
                if (近 := _人們([前文[-1] if 前文 and (not g['前'].strip().endswith(',')) else g['前']])) == [甲]:
                    甲, 乙 = (乙, 甲)
                return _大(f"{g['前']}{乙} {('had' if g['有'] == 'had' else 'has')} as {_多(g['物'])} {g['物']} as {甲}.")
            if 哪 == '前面那兩樣':
                比們 = [x for s in 前文 for x in _表()['比'].finditer(s)]
                if len(比們) != 1:
                    return 句
                g |= 比們[0].groupdict()
            g['甲'], g['乙'] = _補名(g['甲'], g['乙'])
            有 = 'there is' if _多(g['甲']) == 'much' else 'there are'
            return _大(f"{g['前']}{有} as {_多(g['甲'])} {g['甲']} as {g['乙']}.")
    return 句

def _補名(甲: str, 乙: str) -> tuple:
    import 詞形
    return (f'{甲} {乙.split()[1]}' if len(甲.split()) == 1 and len(乙.split()) == 2 and ((詞形.幹(甲) or 甲) == 甲) else 甲, 乙)

def _比在前面(句: str) -> str:
    if not (m := _表()['並排的比'].search(句)) or 句[m.end():] not in ('.', ''):
        return 句
    甲, 乙 = _補名(m['甲'].lower(), m['乙'])
    import 英文拆接
    前 = 英文拆接.大數字(句[:m.start()], 1)
    數們 = re.findall('\\d+', 前)
    幾個 = re.fullmatch('(?:An?|The) [a-z]+ (?:of|with) (\\d+ [a-z]+)', 前.strip())
    if 數們 and (not 幾個):
        return 句
    總 = f'There are {幾個[1]}. ' if 幾個 else ''
    return f"{總}The ratio of {甲} to {乙} is {m['值'].replace(' to ', ':')}."

def 照題(題: str) -> str:
    題 = __import__('概念.假設', fromlist=['給了就一樣多']).給了就一樣多(題)
    if not _表()['看'].search(題):
        return 題
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題):
        return 題
    原句 = 題文正規.切句(題)
    句們 = []
    for s in 原句:
        if (m := _表()['加了就一樣'].fullmatch(s)):
            句們 += [f"{m['加']} are added.", 'Now the amounts are equal.']
            continue
        左, 接, 右 = s.partition(' and ')
        一樣 = f"Now {右.replace(' now ', ' ')}"
        句們 += [左 + '.', 一樣] if 接 and any((式.fullmatch(一樣) for 哪 in ('兩個人', '前面那兩樣', *(('兩樣',) if 右.startswith('there ') else ())) for 式 in _表()[哪])) and (not re.fullmatch('[A-Z][a-z]+', 左)) else [s]
    前 = [_比在前面(s) for s in 句們]
    新 = [_換(s, 前[:i]) for i, s in enumerate(句們)]
    if 新 == 句們:
        return 題
    return ' '.join((前[i] if x == 句們[i] else x for i, x in enumerate(新)))
