# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
_表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
_哪邊 = {w: 邊 for 邊 in ('boys', 'girls') for w in _表[邊]}
_人 = '|'.join(sorted(_哪邊, key=len, reverse=True))

def _兩種人(句們: list) -> tuple:
    頭 = next((x for x in 句們 if re.search('\\d', x)), '')
    數們 = re.findall('\\d+ ((?:(?!and\\b|with\\b|of\\b)[a-z]+ ){0,2}?)((?!(?:was|is|has|his|this|its|goes)\\b)[a-z]+(?:[^s]s|en))\\b', 頭)
    if len(re.findall('\\d+', 頭)) != 2 or len(數們) != 2:
        return ()
    甲, 乙 = (數們[0][1], 數們[1][1])
    return (甲, 乙) if 甲 != 乙 and 甲 not in _哪邊 and (乙 not in _哪邊) and (not {甲, 乙} & {*_表['不是一種']}) else ()

def _換成男女(句: str, 兩種: tuple) -> str:
    import 詞形
    for 詞, 換 in zip(兩種, ('boys', 'girls')):
        單 = 詞形.幹(詞) or 詞
        句 = re.sub(f'(?i)(\\b\\d+ )(?:(?!and\\b|or\\b|boys\\b|girls\\b)[a-z]+ ){{0,2}}?(?:{詞}|{單})\\b', f'\\g<1>{換}', 句)
        句 = re.sub(f'(?i)\\b(?:{詞}|{單})\\b', 換, 句)
    return 句

def _向(前: str, 後: str) -> str:
    import 移轉字
    import 詞形
    from 字義 import 進出方向
    if re.match(f" (?:{'|'.join(_表['離開的說法'])})\\b", 後):
        return '出'
    if (m := re.search(f"\\b(?:{'|'.join(_表['變多'])})\\b(?: by)?\\W*$", 前)):
        return '進'
    if (m := re.search(f"\\b(?:{'|'.join(_表['變少'])})\\b(?: by)?\\W*$", 前)):
        return '出'
    詞 = re.findall('[a-z]+', re.split('[,.;]| and | while ', 後)[0].lower())
    for k in range(min(2, len(詞)), 0, -1):
        if len(詞) >= 2 and k == 2 and (詞形.動詞原形(詞[0]) in _表['會動的字']):
            if 詞[1] in _表['進的小字'] or 詞形.動詞原形(詞[0]) == 'come':
                return '進'
            if 詞[1] in _表['出的小字']:
                return '出'
        片 = ' '.join(詞[:k])
        原 = ' '.join([詞形.動詞原形(詞[0]) or 詞[0], *詞[1:k]])
        if (向 := 進出方向(片)):
            return '進' if 向 == '得' else '出'
        if 原 in 移轉字.地方字('自己來') or 原 in _表['來']:
            return '進'
        if 原 in 移轉字.地方字('自己走') or 原 in _表['走']:
            return '出'
    if re.search(f"(?i)\\b(?:{'|'.join(_表['帶走'])}) $", 前):
        return '出'
    if re.search(f"(?i)\\b(?:{'|'.join(_表['本來有'])})\\b[^,.;]*$", 前) and (not 詞 or 詞[0] in _表['後面可以接']):
        return '有'
    return ''

def 先換(題: str, 問一題) -> str:
    import 題文正規
    from . import 一進一出 as 進出
    題 = re.sub("(?:(?<=^)|(?<=[.!?] ))(?:(?:About |Just |Only )?(?:Half an|An?|One|Ten|Five|[A-Z][a-z]+|\\d+) (?:hours?|minutes?|days?|weeks?) (?:later|after that)|(?:After|In|Within) (?:about )?(?:an?|[a-z]+|\\d+) (?:hours?|minutes?)|(?:At|By|Around) (?:[a-z]+|\\d+(?::\\d+)?) (?:o'clock|[ap]\\.?m\\.?)|(?:At|By|After|Near) (?:mile|stop|station|gate|exit|door|dock) (?:\\w+)(?: of the [a-z]+)?), ([a-z\\d])", lambda m: m[1].upper(), 題)
    題 = re.sub('\\b(Class|Grade|Room|Team|Section) \\d*[A-Z]?\\b', 'The class', 題)
    句們 = [進出._數字(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    if len(句們) < 2 or re.search(f"(?i)\\b(?:{'|'.join(_表['不碰'])})\\b", 題):
        return ''
    *身, 問 = 句們
    if re.search('\\d', 問) and (m := re.match('(?i)((?:after|when|once|if) .*\\d.*), (how .+|what .+|find .+)$', 問)):
        身, 問 = ([*身, m[1] + '.'], m[2])
    if re.search('\\d', 問):
        return ''
    if any((re.search('\\bnow\\b', x) and re.search('\\bafter\\b.*\\d', x) for x in 身)):
        return ''
    兩種 = _兩種人(身)
    if 兩種:
        *身, 問 = [_換成男女(x, 兩種) for x in [*身, 問]]
    有, 件們 = ({}, [])
    for 句 in 身:
        句 = re.sub(f'\\b[Oo]ne (?=(?:more |new |other )?(?:{_人})\\b)', '1 ', 句)
        句 = re.sub(f'(?i)\\bthe number of ({_人}) (\\w+) by (\\d+)', '\\2 by \\3 \\1', 句)
        句 = re.sub(f"\\b(\\d+) (?:more |new |additional |other )?({_人})(?: (?:{'|'.join(_表['不分男女'])}))?\\b", lambda m: f'{m[1]} {_哪邊[m[2].lower()]}', 句, flags=re.I)
        上 = ''
        if not 有 and (頭 := re.fullmatch('([^\\d]*)\\b(\\d+) (boys|girls)\\b([^\\d]*?)\\b(\\d+) (boys|girls)\\b([^\\d]*)', 句)) and (頭[3] != 頭[6]) and ('出' not in (_向(頭[1], 頭[4]), _向('', 頭[7]))) and (not re.search(f"\\b(?:{'|'.join(_表['變多'] + _表['變少'])})\\b", 句)):
            有 = {頭[3]: 頭[2], 頭[6]: 頭[5]}
            continue
        數們 = list(re.finditer('\\d+', 句))
        for i, m in enumerate(數們):
            尾 = re.match(f" (?:new |more |other |additional |of the )*({'|'.join(_表['不分男女'])})\\b", 句[m.end():]) if 有 else None
            尾 = 尾 or re.match(' (boys|girls)\\b', 句[m.end():])
            if not 尾:
                return ''
            後 = 句[m.end() + 尾.end():數們[i + 1].start() if i + 1 < len(數們) else len(句)]
            前 = 句[數們[i - 1].end() if i else 0:m.start()]
            向 = _向(前, 後) or (上 if 上 == '有' and re.fullmatch(f' (?:boys|girls)(?:,? and|,|,? as well as|,? along with|,? plus) (?:there are )?', 前) else '')
            if not 向 and 上 in ('進', '出') and re.search('\\bwith $', 前):
                向 = 上
            if not 向 and i + 1 < len(數們) and re.fullmatch('(?:,? and|,|,? along with|,? as well as) ', 後):
                下尾 = re.match(' (boys|girls)\\b', 句[數們[i + 1].end():])
                再 = 數們[i + 2].start() if i + 2 < len(數們) else len(句)
                向 = _向('', 句[數們[i + 1].end() + 下尾.end():再]) if 下尾 else ''
            if 向 == '有':
                if 尾[1] in 有:
                    return ''
                有[尾[1]] = m[0]
            elif 向:
                件們.append((向, m[0], 尾[1]))
            else:
                return ''
            上 = 向
    if set(有) != {'boys', 'girls'} or not 1 <= len(件們) <= 4:
        return ''
    問低 = 問.lower()
    邊 = {_哪邊[w] for w in re.findall('[a-z]+', 問低) if w in _哪邊}
    if len(邊) > 1 or (not 邊 and (not re.search(f"\\b(?:{'|'.join(_表['問全部'])})\\b|\\bhow many [a-z]+ (?:are|does|do|remain|will)\\b", 問低))) or re.search('\\b(?:more|fewer|difference|than|originally|initially|at first|before|joined|left the|enter(?:ed)?|leave)\\b', 問低):
        return ''
    誰 = next(iter(邊), 'students')
    件們 = [(向, n, 誰們 if 誰們 in ('boys', 'girls') else 'students') for 向, n, 誰們 in 件們]
    頭 = f"There are {有['boys']} boys and {有['girls']} girls in the class."
    if any((x[2] == 'students' for x in 件們)):
        if 邊 or (果 := 問一題(f'{頭} How many students are in the class?'))['判'] != '答':
            return ''
        頭 = f"There are {果['答']} students in the class."
        件們 = [(向, n, 'students') for 向, n, _ in 件們]
    做 = [f"{n} {(誰們 if n != '1' else 誰們[:-1])} {('join' if 向 == '進' else 'leave')}{('' if n != '1' else 's')}." for 向, n, 誰們 in sorted(件們, key=lambda x: x[0] == '出')]
    return ' '.join([頭, *做, f'How many {誰} are in the class now?'])
