# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 單位換算
import 詞形
_快慢 = re.compile('(?i)(?P<頭>^|,? )at (?:an? |the )?(?:(?:[a-z]+ )?(?:rate|speed|pace) of )?(?P<幾>\\d[\\d.,/]*) (?P<單>[a-z]+) (?:per|an?|each|every) (?P<每>[a-z]+)\\b')
_誰 = '(?P<誰>(?:(?:an?|the|his|her|their|my|its|one) )?(?:[a-z]+ )??[A-Za-z]+)'
_後 = '(?= (?:in|to|for|over|during|with|on)\\b|\\?| \\d| (?:the|an?|his|her|their|this|that|it|there|him|them|me|us)\\b)'
_他 = {'him': 'He', 'her': 'She', 'them': 'They', 'it': 'It'}

def _多久(字: str) -> bool:
    return bool(單位換算.倍(字.lower().rstrip('s'), 'minute'))

def _誰做什麼(問: str) -> tuple:
    if (m := re.search(f'(?i)\\btakes?(?: {_誰})? to (?P<動>[a-z]+){_後}', 問)):
        誰 = m['誰'] or ''
        return (_他.get(誰.lower(), 誰), m['動'].lower())
    if (m := re.search(f'(?i)\\b(?:does|do|did|can|could|will|would) {_誰} (?P<動>[a-z]+){_後}', 問)):
        return (m['誰'], m['動'].lower())
    return None

def 照題(題: str) -> str:
    import 題文正規
    if not 題.isascii() or not _快慢.search(題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    m = _快慢.search(問)
    if not m or not 問.endswith('?') or len(_快慢.findall(問)) != 1 or (not _多久(m['每'])) or _多久(m['單']):
        return 題
    每 = re.compile(f"(?i)(?:per|an?|each|every) {m['每'].rstrip('s')}\\b")
    if any((每.search(s) for s in 身)) or 每.search(問[:m.start()] + 問[m.end():]):
        return 題
    頭 = 問[:m.start()]
    if re.fullmatch('[A-Z][a-z]+ing', 頭) and 問[m.end():m.end() + 2] == ', ':
        頭 = ''
    新問 = (頭 + 問[m.end():]).lstrip(', ')
    做 = ('', '') if re.search('(?i)\\b(?:can|could) be [a-z]+', 新問) else _誰做什麼(新問)
    if not 做 or 做[1] in ('take', 'be') or re.search('(?i)\\b(?:if|when|while)\\b', 問):
        return 題
    新問 = 新問[0].upper() + 新問[1:]
    長 = any((單位換算.倍(w, 尺) for w in (m['單'].lower(), m['單'].lower().rstrip('s')) for 尺 in ('meter', 'mile')))
    誰, 動 = 做
    量 = f"{m['幾']} {m['單']} per {m['每']}"
    if not 誰 or 誰.lower() in ('you', 'we', 'i', 'one') or (誰.lower() in ('he', 'she', 'they', 'it') and (not 身)):
        return ' '.join([*身, f"The {('speed' if 長 else 'rate')} is {量}.", 新問])
    多 = 誰.lower() == 'they' or (誰.split()[-1].lower() != 誰.split()[-1].lower().rstrip('s') and (not 誰[:1].isupper()))
    變 = (詞形.動詞變化(動) or {}).get('原' if 多 else '三')
    if not 變:
        return 題
    if (n := re.fullmatch('(?i)an? (.+)', 誰)):
        新問 = 新問.replace(f' {誰} ', f' the {n[1]} ', 1)
    return ' '.join([*身, f"{誰[0].upper()}{誰[1:]} {變} {('at ' if 長 else '')}{量}.", 新問])
_寫了是 = re.compile('(?i) at an? (?:steady |constant |uniform |even |regular )?(?:rate|speed|pace) of (?=\\d[\\d.,/]* [a-z]+(?: of [a-z]+)? (?:per|an?|each|every) (?P<每>[a-z]+))')

def 少說速度是(題: str) -> str:
    return _寫了是.sub(lambda m: ' at ' if _多久(m['每']) else m[0], 題) if ' of ' in 題 else 題
