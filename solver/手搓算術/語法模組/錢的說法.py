# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 數詞
import 題文正規
_數 = {**數詞.整數詞(百=False, 打=False), **數詞.冠}
_詞 = 數詞.串(_數)
_張 = f'(?:(?P<幾>\\d+|{_詞}) (?:\\$(?P<元>\\d+)|(?P<面>\\d+|{_詞})[- ]dollar)(?:[- ]| )bills?)'
_一張 = re.sub('\\?P<\\w+>', '?:', _張)
_一串 = re.compile(f'(?i)\\b{_一張}(?:(?:, and |, | and ){_一張})*\\b')
_起步 = re.compile('^(?P<頭>.+? (?:charges?|charged|costs?|is|was)) (?:a (?:[a-z]+ )?(?:fee|charge|rate) of )?(?:(?P<甲>\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars?)|an? (?P<乙>\\$?\\d+(?:\\.\\d+)?)(?:[- ]dollar)? (?:[a-z]+ )?(?:fee|charge)),? (?:plus|and then|and) (?:an (?:additional|extra) )?(?P<每>\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars?) (?:per|for each|for every|each|an?) (?P<單>[a-z]+)\\.$')

def _值(字: str) -> int:
    return int(字) if 字.isdigit() else _數[字.lower()]

def _併鈔票(題: str) -> str:
    問 = 題文正規.切句(題)[-1].lower()
    if re.search('\\bbills?\\b', 問):
        return 題

    def 換(m):
        們 = [x for x in re.finditer(_張, m[0], re.I)]
        句 = re.split('[.?!] ', 題[:m.start()])[-1] + '｜' + re.split('[.?!](?: |$)', 題[m.end():])[0]
        if re.search('(?i)\\bcoins?\\b|\\b(?:quarters|dimes|nickels|pennies|cents)\\b|\\b(?:and|,) (?:\\$\\d|\\d+ dollars)', 句):
            return m[0]
        if len(們) < 2 and _值(們[0]['幾']) == 1:
            return m[0]
        return f"{sum((_值(x['幾']) * _值(x['元'] or x['面']) for x in 們))} dollars"
    出 = _一串.sub(換, 題)
    return 題 if 出 != 題 and re.search('(?i)\\bbills?\\b', 出) else 出

def _起步價(句: str) -> list:
    m = _起步.match(句)
    if not m or F(re.sub('[^\\d.]', '', m['甲'] or m['乙'])) == 0:
        return [句]
    底 = re.sub('[^\\d.]', '', m['甲'] or m['乙'])
    return [f"{m['頭']} {m['每']} per {m['單']}.", f'There is a fee of {底} dollars.' if '$' not in m[0] else f'There is a fee of ${底}.']

def _省多少(題: str) -> str:
    if not re.search('(?i)\\bhow much (?:money )?(?:do|would|will|can) you save\\b|\\bhow much\\b[^?]*\\bsaves?\\b', 題):
        return 題
    題 = re.sub('(?i)(?<=[a-z0-9]\\. )(?:it|they) (?:is|are) (?:now )?on sale for (\\$?\\d+(?:\\.\\d+)?(?: dollars)?)\\.', 'The price drops to \\1.', 題)
    題 = re.sub('(?i)(?<=[a-z0-9]\\. )(?:it|they) (?:is|are) (?:now )?(\\$?\\d+(?:\\.\\d+)?(?: dollars)?) off\\.', 'The price drops by \\1.', 題)
    if len(re.findall('(?i)\\byou\\b', 題)) == 1:
        題 = re.sub('(?i)\\b(how much (?:money )?)(?:do|would|will|can) you save\\b', '\\1does the buyer save', 題)
    return 題

def 照題(題: str) -> str:
    題 = _省多少(_併鈔票(題))
    句們 = 題文正規.切句(題)
    新 = [y for x in 句們 for y in _起步價(x)]
    return ' '.join(新) if 新 != 句們 else 題
