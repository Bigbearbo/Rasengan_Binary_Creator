# -*- coding: utf-8 -*-
import re
import 接基本行
import 螺旋語 as 語
import 詞形
import 題文正規
from 基本 import 查
_多說 = {'more', 'other', 'another', 'not', 'now', 'still', 'left', 'only', 'about', 'them', 'half', 'some', 'rest', 'again', 'too', 'also', 'both', 'than', 'if', 'of', 'or', 'first', 'last', 'next'}

def _原(w: str) -> str:
    return 詞形.動詞原形(w) or w

def _做了(句: str, 動: str) -> bool:
    import 七格
    做們 = 語.取欄(接基本行.基本行(句), '動')
    if any((d['情形'] == '發生' and d['原形'] != 動 and (d['原形'] not in ('be', 'have')) and 七格.也算(動, d['原形']) for d in 做們)):
        return True
    return any((_原(w) == 動 for w in re.findall('[a-z]+', 句))) and (not any((d['情形'] == '沒做' and _原(d['原字'].lower()) == 動 for d in 做們)))

def _他做的那件(身: list, 問: str) -> str:
    人 = {w for x in [*身, 問] for w in re.findall('\\b[A-Z][a-z]+\\b', x)} - {'How', 'He', 'She', 'Then', 'Now', 'After', 'The', 'It', 'They', 'There', 'A', 'An', 'On', 'At', 'In', 'His', 'Her'}
    m = re.fullmatch('How many (?P<物>(?:[a-z]+ ){0,2}?[a-z]+) (?P<助>did|does) (?P<誰>[A-Z][a-z]+|he|she) (?P<動>[a-z]+)(?P<剩> left)?\\?', 問)
    人 -= {d['原字'] for x in 身 if m for d in 語.取欄(接基本行.基本行(x), '詞') if d['型別'] == '時間'}
    if len(人) != 1 or not m or {w for w in m['物'].split()} & _多說 or ((m['動'] == 'have') != bool(m['剩'])):
        return ''
    if m['剩']:
        做的 = [x for x in 身 if re.search('\\bleft\\b|\\bremain', x)]
        式 = f"(?:Now,? |Then,? )?(?:{'|'.join(人)}|He|She|he|she) (?:now )?(?:has|had) (?P<數>\\d+) (?:{re.escape(m['物'])} )?left(?: now)?\\."
    else:
        做的 = [x for x in 身 if _做了(x, m['動'])]
        式 = f"(?:Then,? )?(?:{'|'.join(人)}|He|She|he|she) (?P<動>[a-z]+) (?P<數>\\d+) {re.escape(m['物'])}(?: (?:at|in|on|from|for) (?:(?:the|a|an|his|her) [a-z]+|[A-Z][a-z]+day))?\\."
    if len(做的) != 1 or re.search(f"\\b(?:{查.字式('每一個')})\\b", ' '.join([*身, 問])) or (not (n := re.fullmatch(式, 做的[0]))) or (not m['剩'] and _原(n['動']) != m['動']):
        return ''
    if not m['剩'] and any((re.search('\\d', x) and re.search(f"\\b(?:him|her|{'|'.join(人)})\\b", x[1:]) for x in 身 if x is not 做的[0])):
        return ''
    if 身.index(做的[0]) != len(身) - 1 and m['剩']:
        return ''
    return f"There are {n['數']} {m['物']}. How many {m['物']} are there?"

def 只留那句(題: str) -> str:
    if not 題.isascii():
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    if (新 := _他做的那件(身, 問)):
        return 新
    m = re.fullmatch('How many (?P<物>(?:[a-z]+ ){0,2}?[a-z]+) (?P<動>[a-z]+)(?P<尾>(?: (?:to|into|onto|from|in|on|at))?(?: (?:the|his|her|their))? [a-z]+(?: [a-z]+)?)??(?: in all| in total| altogether)?\\?', 問)
    if len(身) < 1 or not m or _原(m['動']) in ('be', 'have', 'do', 'stay', 'remain', 'leave') or (_原(m['動']) == m['動']) or (not 詞形.查動詞(m['動'])):
        return 題
    每 = 查.字式('每一個')
    做的 = [(k, x) for k, x in enumerate(身) if _做了(x, _原(m['動']))]
    if len(做的) != 1:
        return 題
    k, 句 = 做的[0]
    n = re.fullmatch(f"(?:The |Then |On [A-Z][a-z]+,? )?(?P<數>\\d+) {re.escape(m['物'])} {m['動']}\\b(?P<後>[^.\\d]*)\\.", 句)
    if not n or {*re.findall('[a-z]+', (n['後'] + ' ' + 問).lower())} & _多說 or re.search(f'\\b(?:{每})\\b', 題) or re.search('\\band\\b|\\bbut\\b', n['後']):
        return 題
    if m['尾'] and (not re.match('(?: (?:to|into|onto|from|in|on|at|by) (?:(?:the|a|an|his|her|their) )?[a-z]+)*?' + re.sub(' the ', ' (?:the|a|an|his|her|their) ', m['尾']) + '(?= [a-z]+ (?:the|a|an|his|her|their)\\b| (?:to|into|onto|from|in|on|at|by|with|without|last|this|that|yesterday|today)\\b|,|$)', n['後'])):
        return 題
    return f"There are {n['數']} {m['物']}. How many {m['物']} are there?"
