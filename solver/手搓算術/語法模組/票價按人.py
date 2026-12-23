# -*- coding: utf-8 -*-
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = None

def _載():
    global _表
    if _表 is None:
        _表 = json.loads((Path(__file__).parent / '英文階梯' / '概念表_分' / '票價按人.json').read_text(encoding='utf-8'))
    return _表

def _式(L):
    return '(?:' + '|'.join(sorted(map(re.escape, L), key=len, reverse=True)) + ')'
_錢 = '(?:\\$ ?(?P<元>\\d+(?:\\.\\d+)?)|(?P<元二>\\d+(?:\\.\\d+)?) dollars?)'

def _讀(q: str):
    import 題文正規
    表 = _載()
    種 = {w: k for k, ws in 表['身分'].items() for w in ws}
    身 = _式(種)
    文 = re.sub('\\s+', ' ', q.strip())
    句們 = 題文正規.切句(文)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    if (m := re.match('(?i)^(?P<身>.*?),? (?P<問>(?:how much|what is|what was|what will)\\b.*)$', 句們[-1])):
        if re.search('\\d', m['身']):
            句們[-1:] = [re.sub('(?i)^(?:if|when) ', '', m['身']), m['問']]
    問, 文身 = (句們[-1], ' '.join(句們[:-1]))
    if not re.search(表['問總價'], 問, re.I) or re.search(f"(?i)\\b(?:{身}|{_式(表['問排除'])})\\b", 問) or re.search('\\d', 問) or re.search(f"(?i)\\b{_式(表['不碰'])}\\b|%", 文身):
        return None
    價, 數 = ({}, {})

    def 記(帳, 字, 值):
        k = 種[字.lower()]
        if k in 帳:
            raise ValueError
        帳[k] = F(值)
        return ' '
    票 = _式(表['票'])
    元 = lambda m: m['元'] or m['元二']
    try:
        for 式 in (f'{_錢} (?:for|per) (?:an? |each |every |all )?(?P<身>{身})\\b(?: {票})?(?: each)?', f"\\b(?P<身>{身})(?:'s?|s')?(?: {票})? (?:costs?|pays?|is|are|(?:is|are) priced at|(?:is|are) charged|sells? for) {_錢}(?: each| apiece)?", f'\\b{票} for (?:an? |each |every )?(?P<身>{身}) (?:costs?|is|are) {_錢}(?: each)?'):
            文身 = re.sub(式, lambda m: 記(價, m['身'], 元(m)), 文身, flags=re.I)
        文身 = re.sub(f'(?<![\\d.$])(?P<n>\\d+) (?P<身>{身})\\b(?: {票})?', lambda m: 記(數, m['身'], m['n']), 文身, flags=re.I)
    except ValueError:
        return None
    if len(價) < 2 or not 數 or (not set(數) <= set(價)) or re.search('\\d', 文身) or any((種[w.lower()] in 價 for w in re.findall(f'(?i)\\b{身}\\b', 文身))):
        return None
    return (價, 數)

def 讀(讀者, q: str) -> str | None:
    if not (r := _讀(q)):
        return '不歸'
    價, 數 = r
    簿 = 讀者.簿
    物 = 簿.物號('dollar')
    簿.物註[物] = '可分'

    def 新(頭, v=None):
        n = 簿.新量名(頭)
        簿.量名[n] = v
        return n
    付們 = []
    for k in 數:
        付, 人, 單 = (新('付'), 新('人', 數[k]), 新('價', 價[k]))
        簿.事實.append(('比較', f'W票價{k}', 0, 付, 人, 物, '倍', 單))
        付們.append(付)
    總 = 付們[0]
    if len(付們) > 1:
        總 = 新('總價')
        簿.事實.append(('加總', 'W票價總', 0, 總, 付們))
    簿.問 = 總
    return None
自測例 = [('A movie ticket costs 5 dollars for an adult and 2 dollars for a child. A group of 4 adults and 6 children buys tickets. What is the total cost?', '32'), ('Tickets are $5 for adults and $2 for kids. 4 adults and 6 kids go to the zoo. How much do they pay in total?', '32'), ('Adults pay 5 dollars and children pay 2 dollars at the pool. If 4 adults and 6 children go in, how much do they pay altogether?', '32'), ('An adult ticket costs $12.50 and a senior ticket costs $8. The Lee family buys 2 adult tickets and 1 senior ticket. How much does the family spend?', '33'), ('Bus fares are $4 for adults and $1.50 for students. A teacher takes 2 adults and 10 students on the bus. What is the total fare?', '23'), ('A ticket costs 5 dollars for an adult and 2 dollars for a child. 4 adults and 6 children buy tickets. How much do the adults pay?', None), ('A ticket costs 5 dollars for an adult and 2 dollars for a child. 4 adults and 6 children buy tickets with a 50 dollar bill. How much change do they get?', None), ('A ticket costs 5 dollars for an adult and 2 dollars for a child. 4 adults, 6 children and 3 dogs go in. What is the total cost?', None), ('A ticket costs 5 dollars for an adult and children enter free. 4 adults and 6 children go in. What is the total cost?', None), ('A ticket costs 5 dollars for an adult and 2 dollars for a child. 4 adults and 6 seniors go in. What is the total cost?', None)]
if __name__ == '__main__':
    import 指揮前置
    import 每句出事實
    壞 = []
    for q, 答 in 自測例:
        因 = 讀(每句出事實._讀者(), q)
        得 = str(指揮前置.事實表答(q).get('答')) if 因 is None else None
        if 得 != 答:
            壞.append((q, 因, 得, 答))
    print(f'票價按人 {len(自測例) - len(壞)}/{len(自測例)}', *壞, sep='\n  ')
    raise SystemExit(1 if 壞 else 0)
