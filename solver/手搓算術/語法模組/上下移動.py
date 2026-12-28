# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
from 基本.查 import 字式
_夾 = Path(__file__).resolve().parent

@lru_cache(None)
def _字(檔: str='上下移動') -> dict:
    return json.loads((_夾 / f'{檔}.json').read_text(encoding='utf-8'))

def _或(類: str) -> str:
    return '(?:' + '|'.join(sorted(_字()[類], key=len, reverse=True)) + ')'

def _有(類: str, 文: str):
    return re.search(f'(?i)\\b{_或(類)}\\b', 文)

@lru_cache(None)
def _單位(w: str) -> str:
    import 單位換算
    if re.fullmatch('(?i)degrees?|floors?|levels?|stories|storeys?', w):
        return 'degrees' if w.lower().startswith('d') else 'floors'
    u = 單位換算.單位(w)
    return u.english[1] if u and u.dim.startswith('長度') else ''

@lru_cache(None)
def _動向(w: str) -> int:
    import 詞形
    from 概念 import 高低
    原 = 詞形.動詞原形(w.lower()) or w.lower()
    if 原 in _字()['也是升']:
        return 1
    if 原 in _字()['也是降']:
        return -1
    return 高低.升降(原, '高度') or 高低.升降(原, '溫度') if 詞形.動詞原形(原) == 原 else 0

def _往哪(前: str, 後: str) -> int:
    舊 = _字('高低位置')
    片 = f' {前} {後} '.lower()
    向 = {k for k, 類 in ((1, '往上'), (-1, '往下')) for x in 舊[類] if re.search(f'\\b{x}\\b', 片)}
    if len(向) == 1:
        return 向.pop()
    if 向:
        return 0
    動 = {_動向(w) for w in re.findall('[a-z]+', re.sub('\\b(?:the|an?|its|his|her) [a-z]+', '', 前.lower()))} - {0}
    return 動.pop() if len(動) == 1 else 0

def _聽(身: str, 過=None) -> tuple:
    import 數
    出, 單位, 用掉 = ([], set(), 過 is None)
    文 = re.sub('[−–](?=\\d)', '-', 身)
    數們 = [n for n in 數.吃數(文) if not (re.fullmatch('(?i)one|a|an|zero', 文[n.起:n.迄]) and (not _單位((re.match('[ -]([a-z]+)', 文[n.迄:]) or ['', ''])[1])))]
    界 = [0, *[m.end() for m in re.finditer('(?i)[,;.] (?:(?:and|but|then|while) )*|,? (?:and|but|then|while) (?:then )?', 文)], len(文)]
    跳 = -1
    for i, n in enumerate(數們):
        if i <= 跳:
            continue
        頭, 尾 = (max((x for x in 界 if x <= n.起)), min((x for x in 界 if x >= n.迄)))
        下 = 數們[i + 1].起 if i + 1 < len(數們) else len(文)
        前 = 文[max(頭, 數們[i - 1].迄 if i else 0):n.起]
        負 = bool(re.search('(?:^|[ (])(?:-|negative |minus )$', 前)) or n.值 < 0
        前 = re.sub('(?i)(?:-|negative |minus )$', '', 前)
        寫 = 文[n.起:n.迄].lstrip('-')
        寫 = re.sub('(?<=\\d)(?:st|nd|rd|th)$', '', 寫)
        m = None
        if re.search('(?i)\\b(?:floor|level) (?:number )?$', 前):
            單, 後 = ('floors', 文[n.迄:尾])
        else:
            m = re.match('[ -]?(?:more |additional |further |full )?(?P<單>[A-Za-z]+)\\b', 文[n.迄:])
            單 = _單位(m['單']) if m else ''
            if not 單:
                return None
            後 = 文[n.迄 + m.end():尾]
        if not re.match('\\d', 寫):
            寫 = str(n.值)
        if '/' in 寫 or ' ' in 寫:
            return None
        單位.add(單)
        if (每 := (re.match(f"(?i) {_或('每次')} (?P<時>minute|second|hour|day)\\b(?P<中>[^,.]*? for )$", 文[n.迄 + (m.end() if 單 != 'floors' or m else 0):數們[i + 1].起]) if i + 1 < len(數們) and 單 != 'floors' else None)):
            次 = 數們[i + 1]
            向 = _往哪(前, '')
            if 負 or not 向 or 次.值.denominator != 1 or (not 1 <= 次.值 <= 12) or (not re.match(f" {每['時']}s?\\b", 文[次.迄:])):
                return None
            if not 出 and re.match(f"(?i)[^,.]* (?:from|off) {_或('零點')}\\b", 文[次.迄:]):
                出.append(('在', 1, '0', '', 0))
            出 += [('移', 向, 寫, 前, 尾)] * int(次.值)
            跳 = i + 1
            continue
        後 = 後[:max(0, 下 - n.迄)]
        if 過 and (每 := re.match(f"(?i) {_或('每次')} (?:(?P<幾>\\d+) )?(?P<時>minute|second|hour|day)s?\\b", 文[n.迄 + (m.end() if m else 0):])):
            向, 次 = (_往哪(前, '') or _往哪(前, 文[n.迄 + m.end() + 每.end():尾] if m else ''), 過[0] / int(每['幾'] or 1))
            if 負 or not 向 or 每['時'] != 過[1] or (次.denominator != 1) or (not 1 <= 次 <= 12) or any((x[0] == '移' for x in 出)):
                return None
            出 += [('移', 向, 寫, 前, 尾)] * int(次)
            過 = None
            用掉 = True
            跳 = i + bool(每['幾'])
            continue
        if _有('看不懂', 前 + ' ' + 後) or re.search(f"(?i)\\b(?:per|{_或('每次')} (?:minute|second|hour|day|week))\\b", 後):
            return None
        上下 = re.match(f"(?i),? ?(?:(?P<下>{_或('下面的字')})|(?P<上>{_或('上面的字')})) (?P<哪>{_或('零點')})(?! [a-z]*(?:floor|roof))\\b", 後)
        在 = 1 if 上下 and 上下['上'] else -1 if 上下 else 0
        if not 在 and re.match(f"(?i) ?{_或('下面的字')}\\b|(?i: ?{_或('上面的字')}\\b)", 後):
            return None
        if not 在 and (m2 := re.match('(?i) ?(underground|underwater|under water|deep|high|off the ground|in the air)\\b', 後)):
            在 = -1 if re.match('(?i)under|deep', m2[1]) else 1
        if not 在 and re.search('(?i)\\bdepth of $', 前):
            在 = -1
        到 = bool(re.search('(?i)\\bto (?:an? )?(?:[a-z]+ of )?$', 前))
        向 = _往哪(前, '' if re.match('(?i) ?up (?:a|the) ', 後) else 後)
        說在 = bool(re.search(f"(?i)\\b{_或('在哪')} (?:the )?$", 前)) or (not 向 and bool(出) and (出[-1][0] == '在') and (not re.search('[a-z]{4}', 前)))
        if 在 or 負 or 到 or 說在:
            出.append(('在', (在 or 1) * (-1 if 負 and 在 != -1 else 1), 寫, 前, 尾))
        elif 向:
            if not 出 and _有('零點', 後) and re.match('(?i) ?(?:up |straight up )?(?:from|off) ', 後):
                出.append(('在', 1, '0', '', 0))
            出.append(('移', 向, 寫, 前, 尾))
        else:
            return None
    return (出, 單位.pop(), 文) if len(單位) == 1 and 用掉 else None

def _多久以後(問: str) -> tuple:
    from fractions import Fraction
    import 數
    m = re.search('(?i),? ?\\b(?:in|after) (?P<幾>\\S+) (?P<時>second|minute|hour|day)s?\\b,?(?: from now)?', 問)
    if not m or len((幾 := 數.吃數(m['幾']))) != 1:
        return (問, None)
    剩 = (問[:m.start()] + 問[m.end():]).strip()
    return (剩[:1].upper() + 剩[1:], (Fraction(幾[0].值), m['時'].lower()))
_鐘點 = '(?P<點>\\d{1,2})(?::(?P<分>\\d\\d))? ?(?P<午>[ap])\\.?m\\b\\.?'

def _兩個鐘點差幾小時(身: str, 問: str):
    from fractions import Fraction
    前, 後 = ([*re.finditer(f'(?i)\\b{_鐘點}', 身)], [*re.finditer(f'(?i)\\b{_鐘點}', 問)])
    if len(前) != 1 or len(後) != 1 or re.search('(?i)\\b(?:until|from|between|after)\\b', 身):
        return None
    幾分 = [(int(m['點']) % 12 + 12 * (m['午'].lower() == 'p')) * 60 + int(m['分'] or 0) for m in (前[0], 後[0])]
    差 = (幾分[1] - 幾分[0]) % 1440
    return Fraction(差 // 60) if 差 and 差 % 60 == 0 else None

def _寫數(正負: int, 寫: str) -> str:
    return ('-' if 正負 < 0 and 寫 != '0' else '') + 寫

def _說反了(問: str, 值: list) -> bool:
    import 詞形
    from 概念 import 升降
    往 = {升降.往哪(詞形.動詞原形(w) or w) for w in re.findall('[a-z]+', re.split('\\b(?:did|does|do)\\b', 問.lower(), maxsplit=1)[-1] if re.search('\\b(?:did|does|do)\\b', 問.lower()) else '')} & {'升', '降'}
    return len(往) == 1 and 值[0] != 值[1] and ((值[1] > 值[0]) != (往 == {'升'}))

def _潛著(身: str, 問: str) -> bool:
    import 文法部件
    m = re.match('(?i)(?:the|an?|his|her)? ?([a-z ]+?) (?:is|was) (?:at )?\\d[\\d.]* (?:feet|foot|meters?|yards?) deep\\b', 身)
    return bool(m and re.match('(?i)how deep\\b', 問) and {*文法部件.型別(m[1].split()[-1].lower())} & {'人', '動物', '車'})

def _水面動(移: list, 深的) -> list:
    出, 是水 = ([], bool(深的))
    水 = _或('水面') if not 深的 or not 深的[1] else f"(?:{_或('水面')}|{re.escape(深的[1])})"
    for x in 移:
        前 = re.sub('(?i)\\b(?:in|on|at|by|during|after|before) (?:the |an? )?[a-z]+', '', x[3]) + ' '
        主 = re.search('(?i)\\b(?:the|an?|his|her|its) [a-z]+ ', 前)
        if re.search(f'(?i)\\b(?<!sea ){水}\\b', x[3]):
            是水 = True
        elif 主 or re.search('\\b(?!It\\b|Then\\b|In\\b|On\\b|At\\b|After\\b|Later\\b)[A-Z][a-z]+', 前) or re.search('(?i)\\b(?:he|she|they)\\b', 前):
            是水 = False
            if 深的:
                continue
        出.append((x[0], -x[1], *x[2:]) if 是水 else x)
    return 出

def 照題(題: str) -> str:
    句 = re.split('(?<=[A-Za-z\\d][.?!]) (?=[A-Z])', re.sub('\\s+', ' ', 題.strip()))
    問, 身 = (句.pop(), ' '.join(句))
    鐘 = _兩個鐘點差幾小時(身, (問二 := re.sub('(?i)\\bat midnight\\b', 'at 12 AM', re.sub('(?i)\\bat noon\\b', 'at 12 PM', 問))))
    問 = 問二 if 鐘 and re.search(f"(?i){_或('每次')} hour", 身) else 問
    身 = re.sub('(?i),? ?\\b(?:at|by|around) \\d{1,2}(?::\\d\\d)? ?[ap]\\.?m\\b\\.?,? ?', lambda m: '' if not m.start() else '. ' if re.search('m\\.? ?$', m[0]) and re.match('[A-Z]|$', m.string[m.end():]) and ('.' in m[0]) else ' ', 身).strip()
    問, 過 = _多久以後(問)
    if 鐘 and (not 過) and (問 == 問二):
        問, 過 = (re.sub(f'(?i),? ?\\b(?:at|by) {_鐘點}', '', 問), (鐘, 'hour'))
        問 = 問[:1].upper() + 問[1:]
    if not 身 or not 問.endswith('?') or re.search('(?i)\\bpercent', 問) or re.search('\\d', 問) or re.search('[\\u4e00-\\u9fff$%:]', 身 + 問) or (not (_有('量名', 題) or _有('零點', 身) or re.search('(?<![\\w-])-\\d', 身) or _潛著(身, 問))) or _有('看不懂', 身):
        return 題
    if not re.search('\\d', 身) or not (聽 := _聽(身, 過)):
        return 題
    件, 單, 文 = 聽
    if 過 and all((x[0] == '移' for x in 件)) and re.search(f"(?i)\\b(?:at|on|from) {_或('零點')}\\b", 身):
        件 = [('在', 1, '0', '', 0), *件]
    在, 移 = ([x for x in 件 if x[0] == 種] for 種 in '在移')
    if [x[0] for x in 件] == ['移', '在'] and re.search('(?i)\\bfrom $', 件[1][3]):
        件 = 件[::-1]
    if 過 and len((在 := [x for x in 件 if x[0] == '在'])) == 1 and (件[-1] is 在[0]) and re.search('(?i)\\bnow\\b', 身):
        件 = [在[0], *件[:-1]]
        在, 移 = ([件[0]], 件[1:])
    差 = _有('問差多少', 問) or (len(在) == 2 and (not 移) and re.match('(?i)how (?:deep|high|tall)\\b', 問))
    if 差:
        if len(在) != 2 or 移:
            return 題
        import 數
        值 = [x[1] * float(x[2].replace(',', '')) for x in 在]
        低, 高 = 在 if 值[0] < 值[1] else 在[::-1]
        if _說反了(問, 值):
            return 題
        if max(值) < 0:
            return f'The depth rises from {高[2]} {單} to {低[2]} {單}. How many {單} does the depth rise?'
        return f'The elevation rises from {_寫數(低[1], 低[2])} {單} to {_寫數(高[1], 高[2])} {單}. How many {單} does the elevation rise?'
    if not 在 or 件[0][0] != '在' or (not 移) or (len(在) > 1):
        return 題
    if not re.match('(?i)(?:[^,]+, )?(?:what|(?:on |at |to )?(?:which|what)|how (?:many|high|deep|far|cold|warm|hot))\\b', 問) or not _有('問現在', 問) or re.search('(?i)\\b(?:did|does|start|first|before|more|left|minutes?|hours?)\\b', re.sub('(?i)\\bdoes (?:it|he|she|the [a-z]+) (?:reach|end up|end|get off|stop)\\b', '', 問)):
        return 題
    if re.search('(?i)\\bdepth\\b(?! of \\d)', 身):
        return 題
    倒 = bool(re.search(f"(?i)^how (?:deep|(?:many [a-z]+|far) (?:{_或('下面的字')}|underground|underwater|deep))|\\bdepth\\b", 問))
    號 = -1 if 倒 else 1
    if 倒:
        移 = _水面動(移, '' if _潛著(身, 問) or not re.search('(?i)\\d[\\d.]* [a-z]+ deep\\b', 身) else re.search('(?i)([a-z]*) (?:is|was|were|are)(?: about| only)? ?$', 在[0][3]))
        if not 移:
            return 題
    名 = 'depth' if 倒 else 'elevation'
    時 = f"(?i)\\b(?:{字式('一天裡的時段')}|[A-Z][a-z]+day|dawn|dusk|midnight|sunrise|sunset)\\b"
    尾 = 文[件[-2][4]:]
    if any((re.search(f'(?i)\\b{w}\\b', 身) and (not re.search(f'(?i)\\b{w}\\b', 尾)) for w in re.findall(時, 問))):
        return 題
    if 倒 and -在[0][1] * float(在[0][2].replace(',', '')) - sum((x[1] * float(x[2].replace(',', '')) for x in 移)) < 0:
        return 題
    移句 = [f"The {名} {('rises' if x[1] * 號 > 0 else 'drops')} by {x[2]} {單}." for x in 移]
    return f"The {名} is {_寫數(在[0][1] * 號, 在[0][2])} {單}. {' '.join(移句)} What is the {名} now?"
