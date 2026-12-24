# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
_刻 = '(?:right |just |immediately |shortly )?(?P<前後>after|before) (?:the |his |her |their |its )?(?P<名>[A-Za-z]+(?: [a-z]+)?)'
_尾 = re.compile(f'^(?P<問>How (?:many|much)\\b.*?\\b(?:have|has|had|left|remaining|there|in|on|at)\\b.*?),? {_刻}\\?$')
_首 = re.compile(f'^(?i:{_刻}), (?P<問>how (?:many|much)\\b.*?\\b(?:have|has|had|left|remaining|there|in|on|at)\\b.*)\\?$')
_虛 = {'that', 'this', 'it', 'all', 'then', 'he', 'she', 'they', 'each', 'every', 'both', 'any', 'some', 'these', 'those', 'now', 'buying', 'selling'}

@lru_cache(maxsize=1)
def _輪次() -> set:
    表 = json.loads((Path(__file__).resolve().parent / '教材' / '讀者' / '量升降句' / '觸發.json').read_text(encoding='utf-8'))
    return set(表['回合字'])

def _拆件(題身: list[str]) -> list[tuple[str, str]] | None:
    import 詞形
    出 = []
    for s in 題身:
        體 = s.rstrip('. ')
        段們 = re.split(',? (?:and|but)(?: then)? (?=[a-z\\d]+ )|, then ', 體)
        m = re.match('(?:(?:On|In|At) [^,]+, )?(?P<主>(?:An?|The|His|Her) [a-z]+|[A-Z][a-z]+) (?P<動>[a-z]+) ', 段們[0])
        件們 = [段們[0]]
        for 段 in 段們[1:]:
            頭 = 段.split()[0]
            if re.fullmatch('he|she|they|it', 頭):
                件們.append(段[0].upper() + 段[1:])
            elif m and 頭.isdigit() and re.search(' (?:on|in|at|during|for) ', 段) and 詞形.動詞原形(m['動']):
                件們.append(f"{m['主']} {m['動']} {段}")
            elif m and 詞形.動詞原形(頭) and re.search('\\d', 段):
                件們.append(f"{m['主']} {段}")
            else:
                件們[-1] = f'{件們[-1]} and {段}'
        出 += [(k + '.', s) for k in 件們]
    return 出

def 照題(題: str) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 2 or not (m := (_尾.match(句們[-1]) or _首.match(句們[-1]))):
        return 題
    名 = m['名'].lower()
    if set(名.split()) & (_虛 | _輪次()) or re.search('\\b(?:more|fewer|less) than\\b|\\btotal\\b|\\baltogether\\b', m['問']):
        return 題
    件們 = _拆件(句們[:-1])
    指 = [i for i, (k, _) in enumerate(件們) if re.search(f'\\b{re.escape(名)}\\b', k.lower())]
    if len(指) != 1 or len(re.findall('\\d+(?:\\.\\d+)?', 件們[指[0]][0])) != 1 or re.search(f'(?i)\\b(?:after|before|until|by|since) (?:the |his |her )?{re.escape(名)}\\b', 件們[指[0]][0]):
        return 題
    留 = 指[0] + (m['前後'].lower() == 'after')
    if not 1 <= 留 < len(件們) or not all((re.search('\\d', k) for k, _ in 件們[留:])):
        return 題
    問 = m['問']
    return ' '.join([k for k, _ in 件們[:留]] + [問[0].upper() + 問[1:] + '?'])
自測例 = [('Tom had 20 marbles. He bought 10 marbles in the morning and lost 6 marbles in the afternoon. How many marbles did he have right after the morning?', 30), ('Tom had 80 dollars. He spent 25 dollars on a shirt and then spent 15 dollars on lunch. How much money did he have before lunch?', 55), ('A shop had 90 pens. It sold 30 pens on Monday and 20 pens on Tuesday. How many pens did it have left after Monday?', 60), ('Mia had 50 stickers. She lost 8 stickers on Friday. She found 5 stickers on Saturday. After Friday, how many stickers did she have?', 42), ('After the first frame of the bowling match at West Lanes, the Falcons had 42 points. They scored 19 points in the second frame, 14 points in the third frame, and lost 5 points on a foul in the fourth frame. How many points did the Falcons have right after the second frame?', 61), ('A shop had 90 pens. It sold 30 pens on Monday and 20 pens on Tuesday. How many pens did it have left after Tuesday?', 40), ('Tom ate 3 apples before lunch and 5 apples after lunch. How many apples did he eat before lunch?', 3), ('A shop had 90 pens. It sold 30 pens on Monday and 20 pens on Tuesday. How many pens did it have left?', 40)]
if __name__ == '__main__':
    import 指揮前置
    壞 = 0
    for 題, 標 in 自測例:
        r = 指揮前置.事實表答(題)
        答 = r.get('答') if r.get('判') == '答' else None
        好 = str(答) == str(標)
        壞 += not 好
        print('過' if 好 else '紅', 答, 標, r.get('因') or '', 照題(題), sep='｜')
    print(f'問到哪一刻 {len(自測例) - 壞}/{len(自測例)}')
    raise SystemExit(bool(壞))
