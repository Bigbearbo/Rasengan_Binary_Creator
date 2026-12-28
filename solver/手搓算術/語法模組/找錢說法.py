# -*- coding: utf-8 -*-
import re
import 數詞
import 題文正規
_字數 = {**{k: v for k, v in 數詞.整數詞(百=False, 打=False).items()}, 'a': 1, 'an': 1}
_幾 = '(?:\\d+|' + '|'.join(sorted(_字數, key=len, reverse=True)) + ')'
_價 = '(?:\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)?(?:[- ]dollars?|[- ]cents?))'
_名 = "(?!pays?\\b|paying\\b|with\\b|for\\b|at\\b|and\\b)[a-z][a-z'-]*(?: (?!pays?\\b|paying\\b|with\\b|for\\b|at\\b|and\\b|that\\b|which\\b)[a-z][a-z'-]*){0,3}"
_一樣 = re.compile(f'(?i)^(?:(?P<甲>{_幾}) )?(?:(?P<乙>{_價}) (?P<名>{_名})|(?P<名二>{_名}) (?:for|at|that costs?|costing|priced at) (?P<丙>{_價})(?P<各> each| apiece| per [a-z]+| a piece)?)$')
_付 = f'(?:(?P<張>{_幾}) (?P<面>{_價}) (?:bills?|notes?|coins?)|(?P<付>{_價})(?: (?:in cash|cash|bill|note))?)'
_買付 = re.compile(f'^(?P<誰>[A-Z][a-z]+|(?:A|The) [a-z]+) (?:buys?|bought|purchases?|purchased|orders?|ordered) (?P<東西>.+?)(?:,? (?:and )?(?:paying|pays|paid|and gives the cashier|and hands over|handing over)(?: for (?:it|them|everything))? (?:with )?{_付})?\\.$')
_只付 = re.compile(f'^(?:[A-Z][a-z]+|She|He|They|(?:The|A) [a-z]+) (?:pays?|paid|hands? over|gives? the (?:cashier|clerk))(?: for (?:it|them|everything|(?:the|his|her) [a-z]+))? (?:with )?{_付}\\.$')
_問 = re.compile('(?i)^how (?:much|many)(?: (?:dollars|cents|money))?(?: in| of)? change (?:does|do|did|will|should|is|would)\\b[^?]*\\?$|^(?:what is|how much is) (?:the |his |her |their )?change\\?$')
_標付 = re.compile(f'(?i)^(?:an?|the) {_名} (?:costs?|is) (?P<價>{_價}),? and [a-z]+ (?:pays?|paid) (?:for it )?(?:with )?{_付}\\.$')
_折 = re.compile('^(?P<前>.+?)(?:,? and (?P<動>pays? with|paid with) (?P<後>.+))\\.$')
_安全名 = ('book', 'hat', 'pen', 'cup', 'ball')

def _值(m, 張: str, 面: str, 付: str) -> str:

    def 元(x):
        n = float(re.search('\\d+(?:\\.\\d+)?', x)[0])
        return n / 100 if 'cent' in x.lower() else n
    if m[付]:
        return f'{元(m[付]):g}'
    幾 = int(m[張]) if m[張].isdigit() else _字數[m[張].lower()]
    return f'{幾 * 元(m[面]):g}'

def 照題(題: str) -> str:
    try:
        return _照題(題) or 題
    except (KeyError, ValueError, TypeError):
        return 題

def _列(字: str) -> list:
    出 = []
    for 段 in re.split(',? and |, ', 字):
        m = _一樣.match(段.strip())
        if not m:
            return []
        幾字 = (m['甲'] or '').lower()
        if not 幾字:
            return []
        幾 = int(幾字) if 幾字.isdigit() else _字數[幾字]
        價 = m['乙'] or m['丙']
        if m['丙'] and 幾 > 1 and (not m['各']):
            return []
        n = float(re.search('\\d+(?:\\.\\d+)?', 價)[0])
        出.append((幾, f"{(n / 100 if 'cent' in 價.lower() else n):g}"))
    return 出

def _照題(題: str) -> str:
    *前們, 問 = 題文正規.切句(題)
    if re.match('(?i)how many cents\\b', 問) and (not re.search('\\$|dollar', 題)) and re.search('\\bchange\\b', 問):
        換 = _照題(re.sub('(?i)\\bcents?\\b', 'dollar', 題).replace('How many dollar', 'How many dollars'))
        return 換
    if re.search('(?i)\\b(?:about|around|nearly|almost|at least|at most|over|roughly|tax|tip|fee|shipping|if|unless|free)\\b', 題):
        return ''
    if not _問.match(問) or 'cents' in 問.lower() or re.search('\\d', 問) or (not 1 <= len(前們) <= 2):
        return ''
    if (m := _買付.match(前們[0])) and (東 := _列(m['東西'])):
        if len(前們) == 1 and (m['付'] or m['張']):
            付 = _值(m, '張', '面', '付')
        elif len(前們) == 2 and (not (m['付'] or m['張'])) and (n := _只付.match(前們[1])):
            付 = _值(n, '張', '面', '付')
        else:
            return ''
        if len(東) > len(_安全名):
            return ''
        段們 = [f'{幾} {名}s for {價} dollars each' if 幾 > 1 else f'a {名} for {價} dollars' for (幾, 價), 名 in zip(東, _安全名)]
        串 = 段們[0] if len(段們) == 1 else ', '.join(段們[:-1]) + (',' if len(段們) > 2 else '') + ' and ' + 段們[-1]
        return f'Tom buys {串}. He pays with {付} dollars. How much change does he get?'
    if len(前們) == 1 and (m := _標付.match(前們[0])):
        價 = re.search('\\d+(?:\\.\\d+)?', m['價'])[0]
        return f"Tom buys a book for {(float(價) / 100 if 'cent' in m['價'].lower() else float(價)):g} dollars. He pays with {_值(m, '張', '面', '付')} dollars. How much change does he get?"
    import 價錢說法
    if len(前們) == 2:
        句, 付句 = 前們
    elif (m := _折.match(前們[0])):
        句, 付句 = (m['前'] + '.', f"He pays with {m['後']}.")
    else:
        return ''
    if not (n := _只付.match(付句)) or not (讀 := 價錢說法.讀一句(句)) or (not 讀[0]) or (not 讀[1]):
        return ''
    return f"A book costs {re.sub('[^0-9.]', '', 讀[1])} dollars. {讀[2]} Tom buys 1 book and pays with {_值(n, '張', '面', '付')} dollars. How much change does he get?"
