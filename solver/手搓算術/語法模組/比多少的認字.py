# -*- coding: utf-8 -*-
import re
import 數詞
import 文法部件
from 事實種類 import 分不清, 題目沒說
import 詞形
_數 = '(?<![\\w./])\\$?\\d+(?:\\.\\d+)?(?![\\d/%]|\\.\\d|:\\d)'
_虛 = {'a', 'an', 'the', 'of', 'in', 'at', 'on', 'to', 'for', 'his', 'her', 'their', 'its', 'he', 'she', 'it', 'they', 'and', 'but', 'is', 'are', 'was', 'were', 'be', 'do', 'does', 'did', 'how', 'much', 'many', 'what', 'than', 'only', 'just', 'also', 'one', 'now', 'per', 'each', 'every', 'while', 'with', 'from', 'by', 'expensive', 'old', 'long', 'tall', 'high', 'wide', 'deep', 'heavy', 'far'}
_不是這種 = re.compile('\\b(?:each|every|times|percent|if|then|later|some|several|few|now|left|remain\\w*|change|average|another|sale|off|discount\\w*|rose|fell|increase\\w*|decrease\\w*|drop\\w*|between)\\b|%|\\d/\\d|\\d:\\d', re.I)
_一共 = re.compile('\\b(?:together|altogether|in all|in total|total|combined|sum|both|they|the two|the 2)\\b', re.I)
_一段時間 = '\\b(?:a|an|per|every|each) (?:hour|day|week|month|year|minute|night)\\b'

def _幹(句: str) -> list:
    return [詞形.動詞原形(w) or 詞形.幹(w) or w for w in re.findall('[a-z]+', 句.lower()) if w not in _虛]

def _時候(w: str) -> bool:
    return '時間' in 文法部件.型別(w) or w in ('first', 'second', 'third', 'next', 'last', 'today', 'yesterday', 'tomorrow')

def _讀(段: str, 向: dict):
    數們 = [*re.finditer(_數, 段)]
    if len(數們) != 1:
        return None
    m = 數們[0]
    前, 後 = (段[:m.start()], 段[m.end():])
    後, _, 比誰 = 後.partition(' than ')
    字們 = re.findall('[a-z]+', 後.lower())
    比 = [w for w in 字們[:3] if w in 向]
    if len(比) > 1 or (比誰 and (not 比)) or any((w in 向 for w in re.findall('[a-z]+', 前.lower()))):
        return None
    單 = 'dollar' if m[0][0] == '$' else ''
    if not 單:
        單 = next((_單(w) for w in 字們[:4] if w not in 向 and w not in _虛 and (_單(w) != w)), '')
        if m[0] in ('1', 'one', 'One') and 比 and (字們.index(比[0]) + 1 < len(字們)):
            單 = _單(字們[字們.index(比[0]) + 1])
    其他 = [w for w in _幹(f"{前} {' '.join((w for w in 字們 if w not in 向))}") if w != 單]
    return (m[0].lstrip('$'), 單, 向[比[0]] if 比 else '', _幹(比誰), 其他, _幹(前))
from 詞形 import 單 as _單

def _問同一種(問: str, 單: str) -> bool:
    m = re.search('\\bhow many (.*?)(?:\\b(?:of|do|does|did|is|are|was|were|has|have|had|can|in|on|at)\\b|$)', 問, re.I)
    字 = re.findall('[a-z]+', m[1].lower()) if m else []
    if 字 and 單 not in map(_單, 字):
        return False
    尾 = re.search('\\bin ([a-z]+)\\W*$', 問.lower())
    return not 尾 or _單(尾[1]) in (尾[1], 單)

def _問別件事(問: str, 前: str) -> bool:
    if re.search("\\bnot\\b|n't\\b", 問):
        return True
    _, _, 後 = re.sub('\\b(?:both|the two|the 2|all) [a-z]+', ' ', re.sub('\\b(?:does|did)\\b', 'do', 問)).partition(' do ')
    說過 = {*re.findall('[a-z]+', 前.lower()), *_幹(前)}
    return any((w not in 說過 and (not {*_幹(w)} & 說過) and (not _時候(w)) and (not _一共.search(w)) and (w not in ('have', 'cost', 'them', 'all', 's')) for w in re.findall('[a-z]+', 後.lower()) if w not in _虛))

def _沒說過的東西(問: str, 前: str) -> bool:
    m = re.search('\\bhow many ((?:[a-z]+ )*?)(?:of (?!the\\b|them\\b)((?:[a-z]+ )+?))?(?:do|does|did|is|are|was|were|has|have|had|can|in|on|at)\\b', 問, re.I)
    說過 = {*_幹(前)}
    return bool(m) and bool({*_幹(m[2] or '')} - 說過 or ({*_幹(m[1])} - 說過 - {'total'} and (not re.search('\\b(?:together|altogether|in all|in total|total|combined|both|two)\\b', 問, re.I))))

def _人名(只: set, 段們: list) -> str:
    import 句子成分
    from 概念.比較 import 是名目
    名目的 = {m[1] for m in re.finditer('\\b([A-Z][a-z]+) ([a-z]+) (?:is|are|was|were)\\b', ' '.join(段們)) if 是名目(m[2])}
    中 = {w for w in re.findall("\\b[A-Z][a-z]+\\b(?!'s)", ' '.join(段們)) if w not in 名目的 and 句子成分.是人名(w) and {*_幹(w)} & 只}
    return 中.pop() if len(中) == 1 else ''

def 照題(題: str) -> str:
    from 和差的說法 import _向
    向 = _向()
    原題 = 題
    if re.search('\\bis \\$\\d+(?:\\.\\d+)? (?:more|less|cheaper)\\b', 題):
        題 = re.sub('\\bEach ([a-z]+(?: [a-z]+)?) costs (?=\\$\\d)', 'A \\1 is ', 題)
    if not re.search(f"\\b(?:{'|'.join(向)})\\b", 題) or _不是這種.search(re.sub(_一段時間, '', 題)) or len(re.findall('\\d+(?:\\.\\d+)?', 題)) != 2 or re.search(f"\\b(?:{'|'.join([*數詞.倍數詞, *(f'{w}s?' for w in 數詞.單位型 if w != 'score')])})\\b", 題):
        return 原題
    if len({x.split()[-1].lower() for x in re.findall(_一段時間, 題)}) > 1:
        return 原題
    import 英文拆接
    import 題文正規
    *句們, 問 = 題文正規.切句(re.sub('\\b([A-Z][a-z]+) ([A-H])\\b', lambda m: f'{m[1]} {m[2].lower() * 3}', re.sub(_一段時間, '', 英文拆接.大數字(題))))
    if re.search('\\d', 問) or re.search(f"\\b(?:{'|'.join(向)}|difference|than|differ|next|last|ago|will|before|after|perimeter|area|volume)\\b", 問, re.I) or (not 句們):
        return 原題
    段們 = []
    for 句 in 句們:
        m = re.match('(.*?\\d.*?)(?:[,;] (?:and|but|while|yet) |; | and | but | while )(.*\\d.*)$', 句)
        段們 += [x.strip(' .') for x in (m.groups() if m else (句,))]
    段們 = [re.sub('^(?:Before|After|When|While|As) [^,\\d]*, ', '', x) for x in 段們]
    段們 = 段們[next((i for i, x in enumerate(段們) if re.search('\\d', x)), 0):]
    if len(段們) != 2:
        return 原題
    甲, 乙 = (_讀(x, 向) for x in 段們)
    if not 甲 or not 乙 or 甲[2] or (not 乙[2]) or 甲[3] or (乙[1] and 甲[1] != 乙[1]) or (not 甲[1]):
        return 原題
    if not _問同一種(問, 甲[1]) or _問別件事(問, ' '.join(段們)):
        return 原題
    if re.search('(?i)(?<![\\w.])[-−]\\s*\\d|\\b(?:negative|minus)\\s+\\d|\\bbelow\\s+(?:zero|0)\\b', 原題):
        return 原題
    a, b = ({*甲[4]}, {*乙[4]})
    只甲, 只乙 = (a - b, b - a)
    be = [bool(re.search('\\b(?:is|are|was|were)\\b', x)) for x in 段們]
    主乙 = 乙[5] if be[1] else 乙[5][:-1]
    if (比 := re.search(' than (?:he|she|it|they|the [a-z]+|[A-Z][a-z]+) (?P<做>[a-z]+)\\b', 段們[1])) and (原 := 詞形.動詞原形(比['做'])) and (原 not in ('do', 'be')) and (原 not in _幹(' '.join(段們)[:len(段們[0]) + 1 + 比.start()])):
        return 原題
    比了 = ' than ' in 段們[1]
    if be[0] != be[1] or (not be[0] and (not 甲[5] or 甲[5][-1:] != 乙[5][-1:]) and (not (比了 and (not 乙[5])))):
        return 原題
    少的 = 乙[2] == '少' and any((not _時候(w) for w in 只乙))
    if not 只甲 or not 只乙 or (not 比了 and (not 少的) and (not {w for w in 主乙 if w in 只乙 and (not _時候(w))} or any((re.match('(?:he|she|it|they)\\b', x, re.I) for x in 段們)))):
        return 原題
    沒說比誰 = not 比了 and any((not _時候(w) for w in 主乙 if w in 只乙)) and any(map(_時候, 只甲)) and any(map(_時候, 只乙))
    if 比了 and 主乙 and (not {*主乙} & 只乙) and (not any((_時候(w) for w in 只乙))):
        return 原題
    if _一共.search(段們[0]) or re.search('\\bspen[dt]s?\\b.*\\band\\b', 段們[0]):
        return 原題
    if 乙[3] and (not {*乙[3]} & 只甲):
        return 原題
    字 = {*_幹(問)}
    if all(map(_時候, 只乙)):
        只甲 = {w for w in 只甲 if _時候(w)} or 只甲
    if re.match('(?:he|she|it|they)\\b', 段們[1], re.I):
        只甲 = 只甲 - {*甲[5]} or 只甲
    誰甲, 誰乙 = ({w for w in x if not _時候(w)} for x in (只甲 & {*甲[5]}, 只乙 & {*主乙}))
    if 誰甲 and 誰乙:
        只甲, 只乙 = (誰甲, 誰乙)
    只問一個 = (len({*只甲} & 字) > 0) != (len({*只乙} & 字) > 0) and (not (re.search('\\btogether\\b', 問) or any(((m[1] or '') not in 段們[0].lower().split() for m in re.finditer('\\b(?:both|two)\\b(?: ([a-z]+))?', 問)))))
    if not (只甲 | 只乙) & 字 and _沒說過的東西(問, ' '.join(段們)):
        return 原題
    if _一共.search(問) and (not 只問一個) or (只甲 & 字 and 只乙 & 字 and (' and ' in 問)):
        誰 = 'do Ann and Ben have in all'
    elif 只乙 & 字:
        誰 = 'does Ben have'
    elif 只甲 & 字:
        誰 = 'does Ann have'
    else:
        return 原題
    if 沒說比誰 and 誰 != 'does Ann have':
        raise 分不清(題目沒說(f'{段們[1]}：沒說是跟誰比'))
    from 詞形通用 import 生
    物 = 生(甲[1], 'n', '複') if not _時候(甲[1]) else 'marbles'
    出 = f"Ann has {甲[0]} {物}. Ben has {乙[0]} {('more' if 乙[2] == '多' else 'fewer')} {物} than Ann. How many {物} {誰}?"
    if 比了 and 乙[3] and all(map(_時候, 乙[3])) and (甲人 := _人名(a, 段們)) and (乙人 := _人名(b, 段們)) and (甲人 != 乙人):
        raise 分不清(題目沒說(f'{段們[1]}：{乙人} 原來多少沒說'))
    名們 = [_人名(只甲, 段們), _人名(只乙, 段們)]
    if all(名們) and 名們[0] != 名們[1]:
        出 = re.sub('\\b(?:Ann|Ben)\\b', lambda m: 名們[m[0] == 'Ben'], 出)
    return 出
_贏輸 = '(?P<向>w[io]n|los[et]|beat|defeat(?:ed)?|outscored?|trail(?:ed)?|led|lead)'
_比賽 = '(?: (?:the|this|that|their|his|her) (?:[a-z]+ )?(?:game|match|race|election|contest|vote|final))?'
_誰 = '(?:[Tt]he [A-Za-z]+(?: [a-z]+)?|Team [A-Z]|[A-Z][a-z]+)'
_問贏幾分 = re.compile(f"^(?:By how many (?P<物>[a-z]+) did (?P<甲>{_誰}) {_贏輸}(?: (?:to |against )?(?P<乙>{_誰}))??{_比賽}|How many (?P<物2>[a-z]+) did (?P<甲2>{_誰}) {_贏輸.replace('向', '向2')}(?: (?P<乙2>{_誰}))??{_比賽} by)\\?$")
_說贏幾分 = re.compile(f'^(?P<甲>{_誰}) {_贏輸}(?: (?:to |against )?(?P<乙>{_誰}))??{_比賽} by (?P<數>\\d+) (?P<物>[a-z]+)\\.$')
_得幾分 = re.compile(f'(?:^|, |, and |, but | and | but | while |; )(?P<誰>{_誰}) (?P<動>[a-z]+) \\d+ (?P<物>[a-z]+)\\b(?! more| fewer)')

def 贏幾分(題: str) -> str:
    if not re.search('\\b(?:wins?|won|lose|lost|beat|defeat(?:ed)?|outscored?|trail(?:ed)?|led)\\b', 題) or not re.search('\\bby\\b', 題, re.I):
        return 題
    import 題文正規
    *句們, 問 = 題文正規.切句(題)
    if len((單 := {m['物'] for x in 句們 for m in _得幾分.finditer(x)})) == 1:
        句們 = [re.sub(f'^({_誰} scored \\d+)\\.$', f'\\1 {[*單][0]}.', x) for x in 句們]
    得 = [m for x in 句們 for m in _得幾分.finditer(x) if 詞形.動詞還原(m['動'])]
    名 = lambda t: re.sub('^the ', '', t.lower())
    誰們 = {名(m['誰']): m['誰'] for m in 得}
    動 = {詞形.動詞原形(m['動']) or m['動'] for m in 得}
    if not 得 or len(動) > 1 or len(誰們) > 2:
        return 題
    動, 換了 = (動.pop(), False)

    def 另一個(甲, 乙, 文):
        別 = 乙 or next((v for k, v in 誰們.items() if k != 名(甲)), None) or next((x[1] for x in re.finditer(f'\\bdid ({_誰}) ', 文) if 名(x[1]) != 名(甲)), None)
        return 別 and (別 if 別[:4] != 'The ' else 'the ' + 別[4:])
    新 = []
    for x in 句們:
        if (m := _說贏幾分.match(x)):
            if not (乙 := 另一個(m['甲'], m['乙'], 問)):
                return 題
            x = f"{m['甲']} {詞形.動詞變化(動).get('過') or 動} {m['數']} {('fewer' if m['向'].startswith(('los', 'trail')) else 'more')} {m['物']} than {乙}."
            換了 = True
        兩 = [*_得幾分.finditer(x)]
        if len(兩) == 2 and re.fullmatch('(?:, | |; )?(?:and|but|while)? ?', re.sub('.*?\\d+ [a-z]+', '', x[兩[0].start():兩[1].start('誰')], count=1)):
            x = f"{x[:兩[0].end()]}. {x[兩[1].start('誰')].upper()}{x[兩[1].start('誰') + 1:]}"
        新.append(x)
    if (m := _問贏幾分.match(問)):
        甲, 物, 向 = (m['甲'], m['物'], m['向']) if m['甲'] else (m['甲2'], m['物2'], m['向2'])
        if 名(甲) not in 誰們 or {x['物'] for x in 得} != {物}:
            return 題
        乙 = 另一個(甲, m['乙'] or m['乙2'], '')
        if not 乙 or 名(乙) not in 誰們:
            raise 分不清(題目沒說(f'只說了 {甲} 得幾分，沒說另一個得幾分'))
        幾 = {名(x['誰']): int(re.search('\\d+', x[0])[0]) for x in 得}
        if len(re.findall('\\d+', ' '.join(句們))) == 2 and (幾[名(甲)] < 幾[名(乙)]) != 向.startswith(('los', 'trail')):
            raise 分不清(題目沒說(f'{甲} 得 {幾[名(甲)]}、{乙} 得 {幾[名(乙)]}，跟題目說的輸贏對不起來'))
        問, 換了 = (f"How many {('fewer' if 向.startswith(('los', 'trail')) else 'more')} {物} did {甲} {動} than {乙}?", True)
    return ' '.join([*新, 問]) if 換了 else 題
