# -*- coding: utf-8 -*-
import json
import re
from 基本.查 import 字式, 用處的字
import 載入
import 詞形
_打算全 = tuple(sorted(json.loads(載入.檔('基本/登記.json').read_text(encoding='utf-8'))['打算的動詞'], key=lambda w: (-len(w), w)))
_打算式 = '(?:' + '|'.join(_打算全) + ')'
_將動 = tuple((w for w in _打算全 if w not in {'think', 'consider', 'talk', 'dream', 'want', 'hope', 'wish'}))
_將動原式 = '(?:' + '|'.join(_將動) + ')'
_將動式 = '(?:' + '|'.join((f'{w}s?' for w in _將動)) + ')'
_時段式 = '(?:' + '|'.join(sorted(用處的字('一天裡的時段') - {'noon'}, key=lambda w: (-len(w), w))) + ')'
_將 = f'(?:will|(?:is|are|am) (?:going|about|planning) to|{_將動式} to)'
_以後 = f'(?:tomorrow(?: {_時段式})?|(?:next|this coming) [A-Za-z]+|later(?: (?:today|on|this week))?|soon)'
_現在 = re.compile(f"\\b(?:(?:right |just )?{字式('現在')}|at (?:the|this) moment|at present|today, before)\\b")
_不換 = re.compile("(?i)\\b(?:if|unless|not|never|would|until)\\b|n't\\b")

def _三(主: str, 動: str) -> str:
    尾 = 主.split()[-1]
    眾 = ' and ' in 主 or 尾.lower() in ('they', 'we', 'i', 'you') or (尾[:1].islower() and 詞形.幹(尾) not in (None, 尾) and (尾.lower() not in ('she', 'he', 'it')))
    if 動 == 'be':
        return 'are' if 眾 else 'is'
    return 動 if 眾 else 'has' if 動 == 'have' else 詞形.動詞變化(動).get('三') or 動 + 's'

def _還沒發生(身: list, 問: str, 事式, 題: str) -> str:
    新 = []
    for x in 身:
        if not (m := 事式.search(x)):
            新.append(x)
            continue
        前 = re.sub(f'(?:,? (?:and|but))?,? ?(?:{_以後},? )?$', '', x[:m.start()], flags=re.I).strip()
        後 = x[m.end():]
        if re.search('\\b(?:and|but|then)\\b[^.]*\\b(?:has|had|have|gave|bought|sold)\\b', 後):
            return 題
        有 = re.search('\\b(?:of )?(?:his|her|their) (\\d+) ([a-z]+(?: [a-z]+)?)\\b(?= to\\b|\\.|,)', 後)
        帶 = re.match('^With (\\d+ [a-z ]+?)(?: in | on |,|$)', 前)
        if 帶:
            新.append(f"{m['主']} has {帶[1]}.")
        elif any((詞形.動詞原形(w) not in (None, w) and (not w.endswith('s')) or w in ('has', 'is', 'gives') for w in re.findall('[a-z]+', 前))):
            新.append(前.rstrip(',') + '.')
        if 有:
            新.append(f"{m['主']} has {有[1]} {有[2]}.")
    return ' '.join([*新, _現在.sub('', 問).replace('  ', ' ').replace(' ?', '?').replace(',?', '?')]) if any((re.search('\\d', x) for x in 新)) else 題

def 到時候(題: str) -> str:
    import 題文正規
    import 文法部件
    題 = re.sub("\\b(I|[Yy]ou|[Hh]e|[Ss]he|[Ii]t|[Ww]e|[Tt]hey)['’]ll\\b", '\\1 will', 題)
    if not re.search(f'\\b{_將}\\b', 題) or _不換.search(題):
        return 題
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if len(句們) < 2:
        return 題
    *身, 問 = 句們
    主式 = '(?P<主>(?:(?:[Tt]he|[Hh]is|[Hh]er|[Tt]heir|[Aa]n?|(?:\\S+ )?of the|of (?:his|her|their)) )?(?:[A-Z][a-z]+ and (?=[A-Z]))?[A-Za-z]+)'
    事式 = re.compile(f'{主式} {_將} (?P<副>also |then )?(?P<被>be )?(?P<動>[a-z]+)\\b')
    事們 = [m for x in 身 for m in 事式.finditer(x)]
    if not 事們 or any((m['被'] and (not (詞形.動詞原形(m['動']) and 詞形.動詞原形(m['動']) != m['動'])) or (not m['被'] and (m['動'] in ('have', 'be', 'need', 'cost', 'take') or 文法部件.動型(m['動'])[0] not in ('交出去', '用掉', '用錢換出去', '拿到', '用錢換進來', '移動', '放', '做出'))) for m in 事們)):
        return 題
    if _現在.search(問) and (not re.search(f'\\b{_將}\\b', 問)):
        return _還沒發生(身, 問, 事式, 題)
    做的 = {詞形.動詞原形(m['動']) or m['動'] for m in 事們}
    問將 = re.search(f'\\b{_將}\\b', 問) is not None
    if re.search(f'\\b(?:do|does) (?:[Tt]he )?[A-Za-z]+ {_打算式} to\\b', 問) and {詞形.動詞原形(w) for x in 身 for w in re.findall('(?<!to )\\b[a-z]+ed\\b', x)} & 做的:
        return 題
    同動 = re.search('\\bdo(?:es)?\\b', 問) and (not re.search('\\bto\\b', 問)) and all((re.search('\\bwill ', m[0]) for m in 事們)) and {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', 問)} & 做的
    if not (問將 or 同動) or re.search(f"\\b(?:{字式('現在')}|{字式('一開始')}|at first|before|so far)\\b", 問):
        return 題
    if any((m['主'].split()[-1] in ('each', 'which', 'that', 'who') for m in 事們)):
        return 題
    時們 = {m[0].lower() for x in [*身, 問] for m in re.finditer(f'\\b{_以後}\\b', x, re.I)}
    if len(時們) > 1:
        return 題
    if len(時們) == 1:
        身, 問 = ([re.sub(f'^{_以後},? (?=[A-Za-z])', '', x, flags=re.I) for x in 身], re.sub(f',? {_以後}(?=[?.,])', '', 問, flags=re.I))
        身 = [re.sub(f',? {_以後}(?=[.,])', '', x, flags=re.I) for x in 身]
        身 = [x[:1].upper() + x[1:] for x in 身]
    身 = [事式.sub(lambda m: f"{m['主']} {m['副'] or ''}" + (f"{_三(m['主'], 'be')} {m['動']}" if m['被'] else _三(m['主'], m['動'])), x) for x in 身]
    問 = re.sub('\\bwill there be\\b', 'are there', re.sub('\\bwill (?=(?:remain|stay)\\b)', '', 問))
    問 = re.sub(f'\\b(he|she|it|they|we|[A-Z][a-z]+) {_將} (?!have\\b|be\\b)([a-z]+)', lambda m: f'{m[1]} {_三(m[1], m[2])}', 問)
    問 = re.sub('\\b(?:will|is|are) ((?:the |his |her |their )?[A-Za-z]+(?: and [A-Z][a-z]+)?) (?:(?:going|about|planning) to )?(?!to\\b|left\\b|given\\b)([a-z]+)', lambda m: f"{('does' if _三(m[1], 'be') == 'is' else 'do')} {m[1]} {m[2]}" if m[0].startswith('will') or ' to ' in m[0] else m[0], 問)
    問 = re.sub(f'\\b(does|do) ([A-Za-z]+) {_將動原式} to ', '\\1 \\2 ', 問)
    問 = re.sub('\\bwill be\\b', 'are', 問)
    return ' '.join([*身, 問])
