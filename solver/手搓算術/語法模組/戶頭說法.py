# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 句子成分
import 數詞
import 詞形
import 題文正規
_夾 = Path(__file__).resolve().parent
_錢 = re.compile('\\$ ?(\\d+(?:\\.\\d+)?)|\\b(\\d+(?:\\.\\d+)?)[- ]dollars?\\b')
_數字 = '|'.join(sorted((k for k, v in 數詞.整數詞(百=False, 打=False).items() if v > 1), key=len, reverse=True))
_裝 = re.compile('(?i)\\b(?:accounts?|balance|budget|allowance|fund|wallet|purse|piggy bank|savings|gift card|saved|set aside|on hand)\\b')
_有 = re.compile('(?i)\\b(?:has|had|have|is|was|holds?|held|contains?|contained|starts?|started|begins?|began|stands?|stood|shows?|showed|with)\\b')
_不碰 = re.compile("(?i)\\b(?:at least|at most|close to|about|around|nearly|almost|roughly|up to|over|approximately|each|every|per|if (?!the owner)|unless|half|twice|percent|third|quarter|goal|more|less|than|needs?|costs?|share[sd]?|split|average|interest|borrow\\w*|lends?|lent|owes?|owed|debt|not|never|before|originally|first|plans?|planned|wants?|wanted|hopes?|hoped|intends?|intended|will(?! be the)|would|going to|tomorrow|next|might|may|could|almost)\\b|%|-\\s?\\$|(?<![\\w.])-\\d|\\bsome\\b|n't\\b")
_低於零 = re.compile('(?i)\\boverdrawn\\b|\\bbelow zero\\b|\\bin (?:the red|debt)\\b|\\bnegative\\b|(?<![\\w.])-(?=\\$? ?\\d)')
_問 = re.compile("(?i)^(?:and )?(?:what (?:is|was|will be) (?:the|his|her|its|their|[A-Z][a-z]+'s|the [a-z]+'s) (?:new |remaining |current |final |ending |resulting |[a-z]+ account |gift card |budget )*balance(?: now)?(?: in dollars)?(?: now)?|how (?:many dollars|much money|much)\\b.*\\b(?:left|remains?|remaining|still|now|in total|altogether|both|combined)\\b.*)\\?$")

@lru_cache(1)
def _字() -> tuple:
    高低 = json.loads((_夾 / '概念' / '高低.json').read_text(encoding='utf-8'))
    前後 = json.loads((_夾 / '前後帳.json').read_text(encoding='utf-8'))
    進 = {*高低['升']['存款'], *前後['得'], *(k for k, v in 前後['名詞事件'].items() if v == '得' and k != 'purchase'), 'raise', 'collect', 'get', 'put', 'find'} - {'arrive', 'save'}
    出 = {*高低['降']['存款'], *前後['失'], *(k for k, v in 前後['名詞事件'].items() if v == '失' and k not in ('sale', 'donation')), 'deduct', 'buy', 'purchase', 'fee', 'bill', 'use'} - {'leave', 'take'}
    return (進, 出)
_被給 = re.compile('(?i)^(?:then |later )?(?:he|she|they|[A-Z][a-z]+) (?:(?:was|were|got|is|gets) (?:also |then |later )?)(?:paid|given|sent|refunded|reimbursed|credited|handed|awarded|granted|donated)\\b')
_錢被 = re.compile('(?i)^(?:then |later |another |an additional )*(?:\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars?)(?: more)? (?:was|were|is|are) (?:also |then |later )?(?P<動>[a-z]+)\\b')
_給出去 = re.compile('(?i)\\b(?:g[ai]v(?:e|es|en|ing)|paid|pay(?:s|ing)?|sent|send(?:s|ing)?|hand(?:s|ed|ing)?|loan(?:s|ed)?|lent|donat(?:e|es|ed|ing)) (?:out|away)\\b|\\b(?:out of|from) (?:it|the (?:fund|account|budget)|his account|her account|their account)\\b')

def _說明了向(段: str) -> str:
    if _給出去.search(段):
        return '出'
    if _被給.match(段):
        return '進'
    if (m := _錢被.match(段)) and m['動'].lower() in ('donated', 'given', 'paid', 'sent', 'contributed', 'raised', 'added', 'credited', 'refunded'):
        return '進' if re.search('(?i)\\b(?:by|into|back|to (?:the|his|her|their) (?:fund|account|budget|savings))\\b|\\bto (?:it|him|her|them)\\b', 段) else '？'
    if re.match('(?i)^(?:then |later )?(?:the|this) (?:[a-z]+ )?(?:fund|charity|club|account) (?:donat|g[ai]v|pa(?:id|y)|sent|send|contribut|lent|loan|spen)', 段):
        return '出'
    return ''

def _向(段: str, 公家: bool=False) -> str:
    if (先 := _說明了向(段.strip())):
        return '' if 先 == '？' else 先
    if 公家 and re.search('(?i)\\b(?:donat|contribut|g[ai]ve)\\w*', 段):
        return '進'
    字們 = {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', 段.lower())} | {*re.findall('[a-z]+', 段.lower())}
    進, 出 = (bool(字們 & x) for x in _字())
    if 出 and (not 進) or (re.search('(?i)\\b(?:pay(?:s|ing)?|paid|spen[dt]s?|spending|deduct\\w*|withdr\\w+)\\b', 段) and (not re.search('(?i)\\bdeposit', 段))):
        return '出'
    return '進' if 進 and (not 出) else ''

def _切段(句: str) -> list:
    出, 留 = ([], '')
    for 段 in re.split(',? and (?:then )?|, (?:then )?', 句):
        留 = f'{留} {段}'.strip()
        if _錢.search(段):
            出, 留 = ([*出, 留], '')
    return [*出[:-1], f'{出[-1]} {留}'.strip()] if 出 and 留 else 出 or [句]

def _扣手續費(題: str) -> str:
    from 概念.附加費 import 名目們
    *前們, 問 = 題文正規.切句(題)
    描 = ' '.join(前們)
    名 = '|'.join(sorted(map(re.escape, 名目們()), key=len, reverse=True))
    m = re.match(f'^(?P<誰>[A-Z][a-z]+) (?:has|had) (?P<錢>\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars)(?: in (?:his|her|the|a) [a-z ]+)?(?P<後>\\.| before) ', 描 + ' ')
    扣 = re.findall(f'(?i)\\b(?:an?|the) (\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)?(?:%| percent|[- ]dollars?)) (?:[a-z]+ )?(?:{名})\\b', 描)
    if not m or not 1 <= len(前們) <= 2 or len(扣) != 1 or (len(re.findall('\\d+(?:\\.\\d+)?', 描)) != 2) or re.search('\\d', 問) or ((len(前們) == 1) != (m['後'] == ' before')):
        return 題
    if not re.search('(?i)^(?:how (?:much|many)|what)\\b.*\\b(?:left|now|remain\\w*|after|balance)\\b', 問) or re.search('(?i)\\b(?:is|was) the (?:fee|charge|tax)|\\b(?:pay|paid|spend|spent|original|before)\\b', 問):
        return 題
    if len(前們) == 2 and (not re.search('(?i)\\b(?:pays?|paid|charge[sd]?|taken|deduct\\w*|takes)\\b', 前們[1])) or len((人們 := {w for x in 前們 for w in re.findall('\\b[A-Z][a-z]+\\b', x) if 句子成分.是人名(w)})) > 1 or re.search('(?i)\\b(?:if|not|each|every|per|sister|brother|friend)\\b', 描):
        return 題
    多 = 扣[0]
    花 = f"{re.sub('[^0-9.]', '', 多)}% of the money" if 多[-1] in '%t' else f"{re.sub('[^0-9.]', '', 多)} dollars"
    return f"{m['誰']} has {re.sub('[^0-9.]', '', m['錢'])} dollars. {m['誰']} spends {花}. How many dollars does {m['誰']} have now?"
_自己搬 = re.compile('^(?P<誰>[A-Z][a-z]+) (?:has|had) (?P<有>\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)?[- ]dollars?) in (?:his|her) (?P<甲>[a-z]+(?: [a-z]+)?)(?:\\. (?P<再>He|She|[A-Z][a-z]+)|,? and(?: then)?|, then) (?P<動>[a-z]+) (?P<搬>\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)?[- ]dollars?)(?P<從>(?: out)?(?: of| from) (?:his|her|the) (?P<丙>[a-z]+(?: [a-z]+)?)| out| from (?:it|there))??(?:,? and (?:then )?(?P<動二>[a-z]+) (?:it|them|that|the money|the cash))? (?:in|into|inside|to) (?:his|her) (?P<乙>[a-z]+(?: [a-z]+)?)\\.$')
_拿走 = re.compile('^(?P<誰>[A-Z][a-z]+) (?:has|had) (?P<有>\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars?) in (?P<他>his|her) (?P<甲>[a-z]+(?: [a-z]+)?)\\. (?P<人>He|She|(?:His|Her) [a-z]+|[A-Z][a-z]+) (?:takes?|took|removes?|removed) (?P<搬>\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars?) (?:out of|from) (?:his|her|the) (?P<丙>[a-z]+(?: [a-z]+)?) and (?P<後>.+)\\.$')

def _別人拿走(前們: list, 問: str) -> str:
    if not (m := _拿走.match(' '.join(前們))) or m['甲'] != m['丙'] or re.search('\\d', m['後']) or (not re.match(f"(?i)^how (?:much money|many dollars) (?:does {m['誰']} have|(?:is|are) (?:left |still )?in (?:his|her|{m['誰']}'s) {re.escape(m['甲'])})(?: left| now)*\\?$", 問)):
        return ''
    自己 = m['人'] in ('He', 'She', m['誰'])
    if not (re.match('(?i)(?:gives?|gave|hands?|handed|sends?|sent|lends?|lent) (?:it|them|that|the money) to\\b', m['後']) if 自己 else re.match('(?i)(?:puts?|placed?|keeps?|kept|spends?|spent|uses?|used)\\b', m['後']) and (not re.search(f"(?i)\\b(?:in|into) {('his' if m['他'] == 'his' else '(?!x)x')} ", m['後']))):
        return ''
    有, 搬 = (re.sub('[^0-9.]', '', m[k]) for k in ('有', '搬'))
    return f"{m['誰']} has {有} dollars. {m['誰']} spends {搬} dollars. How many dollars does {m['誰']} have now?"

def _換個地方放(前們: list, 問: str) -> str:
    if not (m := _自己搬.match(' '.join(前們))) or (m['再'] and m['再'] not in ('He', 'She', m['誰'])) or (m['丙'] and m['丙'] != m['甲']) or (m['甲'] == m['乙']):
        return ''
    import 文法部件
    if '人' in 文法部件.型別(m['乙'].split()[-1]) or 詞形.動詞原形(m['動二'] or m['動']) not in ('put', 'place', 'move', 'transfer', 'deposit', 'slip', 'drop', 'tuck', 'add', 'set', 'store'):
        return ''
    有, 搬 = (re.sub('[^0-9.]', '', m[k]) for k in ('有', '搬'))
    誰 = m['誰']
    if re.search('(?i)\\b(?:in total|altogether|in all|total|both|combined)\\b', 問) and (not re.search('\\d', 問)):
        return f'{誰} has {有} dollars. How many dollars does {誰} have?'
    if re.search(f"(?i)^how (?:much|many)\\b.*\\b{re.escape(m['甲'])}\\b", 問) and (not re.search(f"(?i)\\b(?:{re.escape(m['乙'])}|before|first|originally|take|took|move|moved|put)\\b", 問)):
        return f'{誰} has {有} dollars. {誰} spends {搬} dollars. How many dollars does {誰} have now?'
    return ''

def 換個地方放(題: str) -> str:
    *前們, 問 = 題文正規.切句(題) or ['']
    return 1 <= len(前們) <= 2 and (_換個地方放(前們, 問) or _別人拿走(前們, 問)) or 題

def 照題(題: str) -> str:
    if (換 := _扣手續費(題)) != 題:
        return 換
    *前們, 問 = 題文正規.切句(題)
    if (換 := _換個地方放(前們, 問)):
        return 換
    if _自己搬.match(' '.join(前們)):
        return 題
    if 問.count('?') != 1 or not _裝.search(題):
        return 題
    if (m := re.match('(?i)^((?:after|if|when) .+?), (.+\\?)$', 問)):
        前們, 問 = ([*前們, m[1] + '.'], m[2])
    if re.search('(?i)\\b(?:deposit|withdr)\\w*', 題) and (re.search('(?i)\\b(?:wallet|purse|pocket|cash)\\b', 題) or not re.search('(?i)\\b(?:accounts?|balance|bank|savings|fund)\\b', 題)):
        return 題
    if re.search(f'(?i)\\b(?:{_數字}|dozen|couple|several)\\b', ' '.join(前們)) or re.search('(?i)\\b(?:spen[dt]|pa(?:y|id)|earn\\w*|deposit\\w*|withdr\\w+|receiv\\w+|us(?:e|ed)|get|got|g[ai]ve|raised?|buy|afford|start|began)\\b', 問):
        return 題
    if not _問.match(問) or _錢.search(問) or re.search('\\d', 問) or _不碰.search(re.sub('(?i)\\bif the owner\\b', '', 題)) or (not 1 <= len(前們) <= 5):
        return 題
    段們 = [y for x in 前們 for y in _切段(x.rstrip('.'))]
    負 = len(_低於零.findall(' '.join(前們)))
    if 負 and (負 > 1 or not _低於零.search(next((x for x in 段們 if _錢.search(x)), ''))):
        return 題
    公家 = bool(re.search('(?i)\\bfund\\b', 前們[0]))
    有, 事, 數 = ([], [], len(re.findall('\\d+(?:\\.\\d+)?', ' '.join(前們))))
    用 = 0
    for 段 in 段們:
        們 = [a or b for a, b in _錢.findall(段)]
        if not 們:
            if re.search('\\d', 段):
                return 題
            continue
        if len(們) > 1:
            return 題
        用 += 1
        if not 事 and _裝.search(段) and _有.search(段) and (not _向(re.sub('(?i)\\b(?:savings|saved|set aside)\\b', '', 段))):
            有.append(們[0])
        elif 有 and re.fullmatch(f"(?i)(?:\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars?)(?: (?:on|in|for|to) [a-z' ]+)?", 段.strip()):
            if 事:
                事.append((事[-1][0], 們[0]))
            elif _裝.search(段):
                有.append(們[0])
            else:
                return 題
        elif 事 and 事[-1][0] == '出' and re.search('(?i)\\bof (?:it|that|them|this)\\b', 段) and (_向(段, 公家) != '進'):
            continue
        elif 有 and (向 := _向(段, 公家)):
            事.append((向, 們[0]))
        else:
            return 題
    if not 有 or 用 != 數 or len(有) > 2 or (len(有) == 2 and (not re.search('(?i)\\b(?:both|total|altogether|combined)\\b', 問))) or (len(有) == 1 and (not 事)):
        return 題
    if 負:
        return ' '.join([f'The temperature was -{有[0]} degrees.', *(f"It {('rose' if 向 == '進' else 'fell')} by {x} degrees." for 向, x in 事), 'What is the temperature now?']) if len(有) == 1 else 題
    剩 = sum(map(float, 有))
    for 向, x in 事:
        剩 += float(x) if 向 == '進' else -float(x)
        if 剩 < 0:
            return 題
    人 = {w for x in 前們 for w in re.findall('\\b[A-Z][a-z]+\\b', x) if 句子成分.是人名(w)}
    if len(人) > 1:
        return 題
    誰 = 人.pop() if 人 else 'Tom'
    return ' '.join([f'{誰} has {有[0]} dollars.', *(f'{誰} gets {x} dollars.' for x in 有[1:]), *(f"{誰} {('gets' if 向 == '進' else 'spends')} {x} dollars." for 向, x in 事), f'How many dollars does {誰} have now?'])
