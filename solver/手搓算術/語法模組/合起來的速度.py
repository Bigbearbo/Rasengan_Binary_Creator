# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction
_一起 = re.compile('(?i)\\b(?:together|both|altogether|in all|in total|combined|jointly|simultaneously|side by side|at (?:the same time|once)|they|(?:two|2) [a-z ]*?(?:running|working))\\b')

def _原們(段: str) -> set:
    import 詞形
    from 基本.查 import 動作類
    return {原 for w in re.findall('[a-z]+', 段.lower()) if (原 := 詞形.動詞原形(w)) and (原 != w or 動作類(原))} - {'be', 'have', 'can', 'do', 'will', 'work', 'run', 'need', 'take'}

def 動詞的(率段: list) -> set:
    import 句子成分
    出 = set()
    for _, x in 率段:
        人 = {w.lower() for w in re.findall('\\b[A-Z][a-z]+\\b', x) if 句子成分.是人名(w)}
        for w in re.findall('[a-z]+', x.lower()):
            if w not in 人 and _原們(w) or re.search(f'\\d (?:[a-z]+ )?{w}\\b', x.lower()) or w in ('the', 'a', 'an', 'at', 'in', 'of', 'per', 'can', 'every', 'each', 'hour', 'minute', 'day', 'second', 'hours', 'minutes', 'days', 'machine', 'machines'):
                出.add(w)
    return 出

def 合起來的速度(題: str, 問一題=None) -> str:
    import 單位換算
    import 詞形
    from 比例的說法 import _寫成數字
    from 概念.一起做完 import 字
    from 整體的幾成 import 身和問
    幹 = lambda w: 詞形.幹(w) or w
    if (m := re.match('^(?:Working [a-z ]+?, )?(.+ (?:an?|per|each|every) [a-z]+),? need how (many [a-z]+|long) to (.+)\\?$', 題)):
        題 = f"{re.sub(' who ', ' ', m[1])}. How {m[2]} do they need to {m[3]} together?"
    題 = re.sub('(?i)\\bside-by-side\\b', 'side by side', 題)
    前們, 問 = 身和問(re.sub('(?<= )(?!buy)([a-z]+)-([a-z]+)(?= [a-z]+s\\b)', '\\1\\2', 題))
    from 基本.共用 import 表
    if (m := re.fullmatch('(?i)what is (?:their|the) ([a-z]+) ([a-z]+) in ([a-z]+)\\?', 問)):
        if m[1].lower() in 表()['算什麼的字']['總共'] and m[2].lower() in ('output', 'production'):
            問 = f'How many {m[3]} do they make together?'
    句們 = [*前們, 問]
    if not 2 <= len(句們) <= 4 or not 問.endswith('?'):
        return ''
    if (m := re.match('^(?:If|When) ([^?]+?), ((?:how|after how|in how) .+)$', 問, re.I)):
        句們, 問 = ([*句們[:-1], m[1] + '.', ''], m[2][:1].upper() + m[2][1:])
    段們 = [x for s in 句們[:-1] for x in re.split(',? (?:and|while|whereas|but) (?=[^.]*\\d)|; ', _寫成數字(s).rstrip('.')) if x]
    一起 = _一起.search(問) is not None
    率段 = []
    for x in 段們:
        x = re.sub('^(?:1|2) (?=[a-z]+ )|\\b([A-Z][a-z]+ )[12]\\b|\\b(?:the )?1 (?=(?:[a-z]+ )?[a-z]+s )', '\\1', x)
        x = re.sub('^(?:Every|Each|In|every|each|in) (\\d+ [a-z]+), (.+)$', '\\2 every \\1', x)
        if 問一題 and (k := re.search('(?<![\\d.])(\\d+(?:\\.\\d+)?) ([a-z ]+?) (?:every|in|per|each) (\\d+) ([a-z]+)\\b', x)) and (u := 單位換算.單位(k[4])) and (u.dim == '時間'):
            果 = 問一題(f'Tom packs {k[1]} boxes in {k[3]} hours. How many boxes does he pack per hour?')
            try:
                每 = Fraction(str(果['答'])) if 果['判'] == '答' else None
            except ValueError:
                每 = None
            if not 每 or (每 * 1000).denominator != 1:
                return ''
            x = f'{x[:k.start()]}{(每.numerator if 每.denominator == 1 else float(每))} {k[2]} per {詞形.幹(k[4]) or k[4]}{x[k.end():]}'
        n = re.findall('(?<![\\d.])\\d+(?:\\.\\d+)?(?![\\w%/])', x)
        if not n:
            if re.search('\\d', x) or not _一起.search(x):
                return ''
            一起 = True
            continue
        if len(n) == 1 and _一起.search(x) and (k := re.search(f'\\bfor {re.escape(n[0])} ([a-z]+)\\b', x)) and 單位換算.單位(k[1]):
            一起, 問 = (True, f'{問[:-1]} in {n[0]} {k[1]}?')
            continue
        if len(n) != 1 or re.search('\\b(?:not|never|than|twice|then|for \\d|after|\\$)\\b|\\$', x):
            return ''
        率段.append((n[0], x))
    if len(率段) != 2 or re.search('(?i)\\b(?:fewer|less|average|not|difference)\\b', 問) or re.search(字()['放掉'], ' '.join((x for _, x in 率段))):
        return ''
    from 概念 import 行成事實
    流出 = {y.endswith(' 外)') for _, x in 率段 for y in 行成事實.讀(x if x.endswith('.') else x + '.') if y.startswith('(做流 ')}
    if len(流出) > 1:
        return ''
    動 = set.intersection(*[_原們(x) for _, x in 率段])
    物們, 時們 = ([], [])
    for n, x in 率段:
        時 = [u for w in re.findall('\\b(?:per|an?|each|every|1) ([a-z]+)\\b', x) if (u := 單位換算.單位(w)) and u.dim == '時間']
        後 = re.search(f'(?<![\\d.]){n} (?:[a-z]+ (?=[a-z]+s\\b))?([a-z]+)', x)
        名 = {幹(後[1])} if 後 and 後[1] not in ('per', 'a', 'an', 'each', 'every', 'in') else set()
        if len({u.canon for u in 時}) > 1 or (名 and 單位換算.單位(後[1]) and (單位換算.單位(後[1]).dim == '時間')):
            return ''
        物們.append(名)
        時們.append({u.canon for u in 時})
    物, 時 = (set.union(*物們), set.union(*時們))
    if not {x for x in 動 if x not in 物} or len(物) != 1 or len(時) != 1 or (not 物們[0]) or (not 時們[0] and (not 時們[1])):
        return ''
    if any(((u := 單位換算.單位(w)) and u.dim.startswith('長') for w in 物)) or re.search('\\b(?:apart|toward|away|meet|direction|each)\\b', 問 + ' ' + ' '.join(句們)):
        return ''
    甲字, 乙字 = [set(re.findall('[a-z]+', x.lower())) for _, x in 率段]
    問字 = set(re.findall('[a-z]+', 問.lower()))
    點 = [bool(我 - 他 & 問字 - 動詞的(率段)) for 我, 他 in ((甲字, 乙字), (乙字, 甲字))]
    誰 = 點.index(True) if 點[0] != 點[1] else None
    if 誰 is not None and _一起.search(問) or (誰 is None and (not 一起)):
        return ''
    if re.search('\\b(?:more|than)\\b', 問) or (誰 is None and re.search('\\balone\\b', 問)):
        return ''
    if 誰 is not None and (not (時們[0] and 時們[1]) or re.search('\\b(?:left|still|remain\\w*|needs?|needed|after|by then)\\b', ' '.join(句們[:-1]) + ' ' + re.sub('\\b(?:does|will|would) [A-Za-z0-9 ]+ need to\\b|\\bneeds? to\\b(?=.*\\?)', '', 問)) or any((re.match('(?i)(?:he|she|it|they)\\b', x) or re.search('\\d(?:st|nd|rd|th)\\b', x) for _, x in 率段))):
        return ''
    首 = f'Ann packs {率段[誰][0]} boxes per hour.' if 誰 is not None else f'Ann packs {率段[0][0]} boxes per hour. Ben packs {率段[1][0]} boxes per hour.'
    問 = re.sub('\\b(\\d+)-(?=[a-z]+ )', '\\1 ', re.sub('\\b2 ([a-z]+)', lambda k: k[0] if (u := 單位換算.單位(k[1])) and u.dim == '時間' or 幹(k[1]) in 物 else k[1], 問))
    問 = re.sub('^What is the total number of ([a-z ]+?) (?=(?:both|the|they|that|made|produced)\\b)', 'How many \\1 do ', 問)
    對物 = lambda 詞們: next((w for w in 詞們 if 幹(w) in 物), 詞們[0])
    數 = [(k[1], 對物(k[2].split())) for k in re.finditer('(?<![\\d.])(\\d+(?:\\.\\d+)?) ([a-z]+(?: [a-z]+){0,2})', 問)]
    if len(數) != 1 or len(re.findall('\\d+(?:\\.\\d+)?', 問)) != 1:
        return ''
    n, 名 = 數[0]
    問時 = re.search('(?i)\\bhow (?:long|much time|many ([a-z]+(?: [a-z]+){0,2}))\\b', 問)
    問時字 = 問時 and 問時[1] and 對物(問時[1].split())
    問時單 = 問時字 and 單位換算.單位(問時字)
    if not 問時:
        return ''
    if 問時 and 幹(名) in 物 and (not 問時[1] or (問時單 and 問時單.canon in 時)):
        return f'{首} How many hours will she need to pack {n} boxes?' if 誰 is not None else f'{首} How many hours will they need to pack {n} boxes together?'
    if (u := 單位換算.單位(名)) and u.dim == '時間' and (u.canon not in 時) and (倍 := (u.factor / next((單位換算.單位(w).factor for _, x in 率段 for w in re.findall('[a-z]+', x) if (v := 單位換算.單位(w)) and v.canon in 時)))) and ((倍 * Fraction(n)).denominator == 1):
        n, 時 = (倍 * Fraction(n), 時 | {u.canon})
    if u and u.canon in 時 and 問時字 and (幹(問時字) in 物):
        return f'{首} How many boxes does she pack in {n} hours?' if 誰 is not None else f'{首} How many boxes do they pack together in {n} hours?'
    return ''
