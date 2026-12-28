# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from 基本.查 import 字式
_色 = ('red', 'blue', 'green', 'yellow', 'white')

def _寫成幾(文: str) -> str:
    import 數詞
    第 = {w: n for n, w in enumerate(數詞.第幾字) if n > 1}
    文 = re.sub('(?i)\\bevery other (day|week|month|year|hour|minute)\\b', 'every 2 \\1s', 文)
    文 = re.sub(f"(?i)\\bevery ({'|'.join(sorted(第, key=len, reverse=True))}) (day|week|month|year|hour|minute)\\b", lambda m: f'every {第[m[1].lower()]} {m[2]}s', 文)
    文 = re.sub('(?i)\\bevery (day|week|month|year|hour|minute)\\b', 'every 1 \\1s', 文)
    return re.sub('(?i)\\bevery (\\d+)(?:st|nd|rd|th) (day|week|month|year|hour|minute)\\b', 'every \\1 \\2s', 文)

def _同單位(隔: list) -> list:
    import 單位換算
    if len({u for _, u in 隔}) == 1:
        return 隔
    小 = min((u for _, u in 隔), key=lambda u: 單位換算.單位(u).factor)
    倍 = {u: 單位換算.倍(u, 小) for _, u in 隔}
    if {'month', 'year'} & {*倍} or any((not v or v != int(v) for v in 倍.values())):
        return []
    return [(str(int(n) * int(倍[u])), 小) for n, u in 隔]

def 照題(題: str) -> str:
    if re.search('[\\u4e00-\\u9fff%$]', 題) or not re.search('(?i)\\b(?:every|around|lap|laps)\\b', 題):
        return 題
    import 長方水箱
    import 題文正規
    *句, 問 = 題文正規.切句(re.sub('\\s+', ' ', 題.strip()))
    if (m := re.match('(?i)(?:if|since|suppose) (?P<件>[^?]+?), (?P<問>(?:in |after )?(?:how|when) [^?]+\\?)$', 問)):
        句, 問 = ([*句, m['件'][0].upper() + m['件'][1:]], m['問'])
    if not 句 or not 問.endswith('?'):
        return 題
    身們 = [長方水箱.寫成數(_寫成幾(x.rstrip('. '))) for x in 句]
    單 = '(second|minute|hour|day|week|month|year)'
    數們 = [[*re.finditer('(?<![\\w.])\\d[\\d,.]*', re.sub('\\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \\d+(?:st|nd|rd|th)?\\b', 'that day', x))] for x in 身們]
    隔 = [m for x in 身們 for m in re.finditer(f'(?i)\\bevery (\\d+) {單}s?\\b', x)]
    if not 隔 and re.search('(?i)\\b(?:track|lap|laps|circle|loop|course|circuit)\\b', ' '.join(身們)):
        隔 = [m for x in 身們 for m in re.finditer(f'(?i)\\b(?:takes?|took|in|every|needs?) (?:[A-Z][a-z]+ |him |her )?(\\d+) {單}s?\\b', x) if not re.search('(?i)\\b(?:\\d+|two|three|half|several) (?:laps|times|rounds)\\b', x)]
        if not re.search('(?i)\\b(?:start|starting|began|begin|beginning)\\b', ' '.join([*身們, 問])):
            return 題
    if not 2 <= len(隔) <= len(_色) or sum(map(len, 數們)) != len(隔):
        return 題
    隔 = _同單位([(m[1], m[2].lower()) for m in 隔])
    if not 隔:
        return 題
    if re.search('(?i)\\b(?:not|never|than|half|twice|except|late[r]?|ago|last|opposite|faster|slower|instead)\\b', ' '.join(身們)):
        return 題
    一起 = f"(?i)\\b(?:both|all|together|same (?:time|day|moment|place|point|spot|starting line)|{字式('一起做')})\\b"
    if not any((re.search(一起, x) or (not re.search('\\bevery \\d', x) and re.search('\\b(?:and|with)\\b', x) and re.search('(?i)\\b(?:today|now|on (?:January|February|March|April|May|June|July|August|September|October|November|December|[A-Z][a-z]+day)|starts?|started|begin|began)\\b', x)) for x in 身們)):
        return 題
    問 = re.sub(f'(?i)^what is the (?:least|smallest|minimum|fewest) number of (?={單}s\\b)', 'How many ', 問)
    問單 = re.search(f'(?i)\\bhow (?:many {單}s|much time|long)\\b|^when\\b', 問)
    if not 問單 or re.search('\\d', re.sub('\\b[A-Z][a-z]+ \\d+(?:st|nd|rd|th)?\\b', '', 問)) or (not re.search('(?i)\\b(?:again|next|meet|together|both|all|same)\\b', 問)) or re.search('(?i)\\bhow many times\\b', 問):
        return 題
    if not re.search(一起, 問) and (not re.search('(?i)\\b(?:meet|they|them|we|happens?|occurs?|coincide|at once|(?:the|these|those) (?:two|three|\\d|[a-z]+s\\b(?! again)))', 問)):
        return 題
    名 = 隔[0][1]
    if 問單[0].lower() == 'when':
        return 題
    問名 = (問單[1] or 名).lower()
    if 名 == 問名:
        import 到那麼多
        名 = 問名 = 到那麼多.數日子(名)
    return ' '.join((f'A {色} bell rings every {幾} {名}s.' for 色, (幾, _) in zip(_色, 隔))) + f' The bells ring together now. In how many {問名}s will the bells ring together again?'
