# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from functools import lru_cache
import 拆兩句
from 拆價 import 一筆錢
from 基本.查 import 字式, 用處的字
from 詞形 import 單 as _單
我 = '收費'
_錢 = f'(?:{一筆錢}|\\d[\\d.]*[- ]cents?)(?<![.,])(?!\\w)'

@lru_cache(None)
def 字表() -> dict:
    import 載入
    from .附加費 import 費的字
    表 = {**載入.表('概念/收費.json'), '費': 費的字('叫費'), '自己就是一筆費': 費的字('自己算')}
    出 = {k: '(?:' + '|'.join(v) + ')' for k, v in 表.items() if k != '說明'}
    共用 = {'收費的動詞': '收費的動作', '一包一包賣': '一包一包賣', '開價': '開價的動作', '價': '後面接價錢的', '放在中間': '兩筆錢中間的小字', '付了': '人付錢的動作'}
    出.update({k: 字式(v) for k, v in 共用.items()})
    出['筆的名字'] = f"(?:{出['費']}|{字式('價錢的名字')})"
    出['包後面的價'] = f"(?:{字式('包後面接價錢')}|and {字式('每一個')} [a-z]+ {字式('開價的動作')})"
    return 出

def 那些個裡每一個() -> str:
    return f"(?:{字式('每一個')}(?: single)?(?: one| 1)?) of (?:the |these |those |his |her |their )?"

def _每什麼(尾: str):
    import 單位換算
    import 詞形
    m = re.fullmatch(f"(?: ?/ ?| (?:in [a-z]+ )?(?:per|an?|for one|(?:for |on )?(?:{字式('每一個')})) )(?P<物>(?:[A-Z]-)?[a-z]+(?:[ -][a-z]+){{0,5}})", 尾)
    if not m:
        return None
    字們 = [(x[0], x.start()) for x in re.finditer('[A-Za-z-]+', m['物'])]
    if 單位換算.單位(_單(字們[0][0])):
        字們 = 字們[:1]
    if (停 := next((i for i, (w, _) in enumerate(字們) if w in ('of', 'that', 'you', 'he', 'she', 'they', 'to', 'in', 'at', 'on', 'for', 'from', 'with')), 0)):
        字們 = 字們[:停]
    if len(字們) > 1 and 詞形.動詞原形(字們[-1][0]) and 字們[-1][0].endswith(('ed', 'en')):
        字們 = 字們[:-1]
    if not 字們 or len(字們) > 3 or (字們[0][0] in ('day', 'week', 'month', 'year') and len(字們) > 1):
        return None
    return (m.start('物') + 字們[0][1], m.start('物') + 字們[-1][1] + len(字們[-1][0]))

def _一次的(尾: str) -> bool:
    from 大類小類 import 屬於
    表 = 字表()
    尾 = 尾.strip()
    if not 尾 or re.fullmatch(f"(?:[a-z-]+ ){{0,3}}{表['費']}|{表['一次']}", 尾):
        return True
    if re.fullmatch(f"(?:for|to|as|in) (?:an? |the |your |initial )?{表['進場']}(?: (?:{表['費']}|the [a-z]+(?: [a-z]+)?|it))?", 尾):
        return True
    m = re.fullmatch(f"for (?P<冠>an? |the |{字式('每一個')} )?(?:[a-z]+ )?(?P<物>[a-z]+)", 尾)
    return bool(m) and (not re.fullmatch(字式('每一個'), (m['冠'] or '').strip())) and any((屬於(_單(m['物']), x) for x in ('act', 'event'))) and (not (m['冠'] and 屬於(_單(m['物']), 'artifact'))) and (not 屬於(_單(m['物']), 'person'))

def 幾筆(句: str) -> list:
    表 = 字表()
    錢們 = list(re.finditer(_錢, 句))
    if not 2 <= len(錢們) <= 3 or not 句.endswith('.') or re.search(f"(?i)\\b{表['不是平常的']}\\b(?! (?:{_錢}|{表['費']}))", re.sub('(?i)\\ban (?:additional|extra) ', '', 句)):
        return []
    頭 = re.fullmatch(f"(?P<主>[^,$\\d]+?) (?P<動>{表['收費的動詞']})(?P<費> an? (?:[a-z-]+ ){{0,3}}?{表['費']} of)?(?: {表['放在中間']})*? ?", 句[:錢們[0].start()], re.I)
    頭 = 頭 or re.fullmatch(f"(?P<主>[^,$\\d]+?) (?P<動>{表['有這一筆']})(?P<費> an? (?:[a-z-]+ ){{0,3}}?{表['費']} of) ", 句[:錢們[0].start()], re.I)
    if not 頭 or re.search('(?i)\\b(?:who|which|that|and)\\b', 頭['主']):
        return []
    每們, 固們 = ([], [])
    for i, 錢 in enumerate(錢們):
        段 = 句[錢.end():錢們[i + 1].start() if i + 1 < len(錢們) else len(句) - 1]
        if i + 1 < len(錢們):
            m = re.fullmatch(f"(?P<尾>.*?)(?:,? (?:and|plus|with|as well as|but|in addition to)|,)(?P<費>(?: {表['放在中間']})*(?: an? (?:[a-z-]+ ){{0,3}}?{表['費']} of)?) ?", 段)
            if not m:
                return []
            段 = m['尾']
        if (每 := _每什麼(段)) and (not (i == 0 and 頭['費'])):
            每們.append((錢.span(), (錢.end() + 每[0], 錢.end() + 每[1])))
        elif _一次的(段):
            固們.append(錢.span())
        else:
            return []
    日 = [x for x in 每們 if re.fullmatch(表['一段日子'], 句[slice(*x[1])])]
    if len(每們) == 2 and len(日) == 1 and (not 固們):
        固們, 每們 = ([日[0][0]], [x for x in 每們 if x is not 日[0]])
    if len(每們) != 1 or len(固們) != 1:
        return []
    動 = 'charges' if re.fullmatch(表['換成收'], 頭['動'], re.I) or re.fullmatch(表['有這一筆'], 頭['動'], re.I) else 頭.span('動')
    (起, 迄), 物 = 每們[0]
    return 拆兩句.寫(句, [頭.span('主'), ' ', 動, ' ', *_寫錢(句, 起, 迄), ' per ', 物], ['There is a fee of ', *_寫錢(句, *固們[0])])

def _寫錢(句: str, 起: int, 迄: int) -> list:
    m = re.fullmatch('(\\d[\\d.]*)[- ](dollar|cent)s?', 句[起:迄])
    return [(起, 起 + len(m[1])), f' {m[2]}s'] if m else [(起, 迄)]

def 進場的(句: str) -> list:
    表 = 字表()
    m = re.fullmatch(f"(?P<主>[^,$\\d]+?) (?:{表['收費的動詞']}) (?P<錢>{_錢}) to {表['進場']}(?: the [a-z]+(?: [a-z]+)?)?\\.", 句, re.I)
    if m and (not re.search(f"(?i)\\b(?:{字式('每一個')}|and|who|which|that)\\b", m['主'])):
        return 拆兩句.寫(句, ['There is a fee of ', *_寫錢(句, *m.span('錢'))])
    if (m := re.fullmatch(f"(?:The )?{表['自己就是一筆費']} {表['價']} (?:only )?(?P<錢>{_錢}) (?:(?:for )?{字式('每一個')}|for (?:the(?: whole| entire)?|an)|an) order(?:,? (?:no matter|regardless of) [a-z ]+)?\\.", 句, re.I)):
        return 拆兩句.寫(句, ['There is a fee of ', *_寫錢(句, *m.span('錢'))])
    m = re.fullmatch(f"(?P<前>[^,]*{_錢}[^,$\\d]*?),? (?:and|but|plus) (?:the )?{表['自己就是一筆費']} {表['價']} (?:an (?:extra|additional) |another )?(?P<錢>{_錢})(?: more| extra)?\\.", 句, re.I)
    return 拆兩句.寫(句, [m.span('前')], ['There is a fee of ', *_寫錢(句, *m.span('錢'))]) if m else []
_包名 = '(?P<包>(?:[a-z]+ )?[a-z]+)'

@lru_cache(None)
def _包式() -> tuple:
    表 = 字表()
    尾 = f"(?: (?:{字式('每一個')}(?: [a-z]+)?|an? [a-z]+))?\\."
    後 = f'of (?P<幾>\\d+)'
    店 = "(?: (?:at|from|in) (?:the )?[A-Z][a-z']+(?: (?:& )?[A-Z][a-z']+)*)?"
    return (re.compile(f"(?:(?:An?|The) [a-z ]+?|[A-Z][a-z]+(?:'s [A-Z]?[a-z]+)?) (?P<賣>[a-z]+) (?:(?:{字式('每一個')}|an?) )?{_包名} {後} (?P<物>[a-z]+(?: [a-z]+)?) (?:for|at) (?P<錢>{_錢}){尾}"), re.compile(f"(?:(?:An?|The) [a-z ]+?|[A-Z][a-z]+(?:'s [A-Z]?[a-z]+)?) (?P<賣>[a-z]+) (?P<物>[a-z]+(?: [a-z]+)?)(?: [a-z]+ly| only)? (?:in|by the) {_包名} {後}(?:,? {表['包後面的價']})? (?P<錢>{_錢}){尾}"), re.compile(f"(?P<物>[A-Z][A-Za-z]*(?: [a-z]+){{0,2}}?){店} (?P<賣>{表['一包一包賣']})(?: only)?{店} (?:in|into|by the) {_包名} {後}(?:,? {表['包後面的價']})? (?P<錢>{_錢})(?: (?:{字式('每一個')}(?: [a-z]+)?|an? [a-z]+))?{店}\\."))

def _標了價的包(句: str) -> list:
    包, 物 = ('(?P<包>[a-z]+)', '(?P<物>[a-z]+(?: [a-z]+){0,2}?)')
    前, 尾 = ('(?:(?:At|In) the [a-z ]+, )?', '(?:,? and (?P<後>(?:[A-Z][a-z]+|he|she|they) [^.]*))?\\.')
    for 式 in (f"{前}(?:[Aa]n?|[Oo]ne|(?i:{字式('每一個')})) (?P<錢>{_錢}) {包} (?:holds|contains|has|comes with) (?P<幾>\\d+) {物}{尾}", f"{前}(?P<幾>\\d+) {物} (?:are|come) (?:[a-z]+ )?in (?:an?|{字式('每一個')}) (?P<錢>{_錢}) {包}{尾}", f'{前}[Ff]or (?P<錢>{_錢}),? (?:an? )?[a-z]+ (?:can )?[a-z]+ an? {包} of (?P<幾>\\d+) {物}{尾}'):
        if (m := re.fullmatch(式, 句)):
            return 拆兩句.寫(句, ['A ', m.span('包'), ' of ', m.span('幾'), ' ', m.span('物'), ' costs ', *_寫錢(句, *m.span('錢'))], *([[m.span('後')]] if m['後'] else []))
    return []

def _中間說了別的(段: str, 裝的: str, 包: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    import 詞形
    from 題文正規 import 切句
    幹 = lambda w: 詞形.幹(w.lower()) or w.lower()
    return any((d['單複'] == '多' and d['型別'] not in ('人', '一群人', '時間', '錢', '單位', '度量') and (幹(d['原字']) != 幹(裝的.split()[-1])) and (not re.fullmatch(f'(?i){包}(?:e?s)?', d['原字'])) for 句 in 切句(段.lstrip('. ,')) if 句.strip(' .,') for d in 語.取欄(接基本行.基本行(句), '詞')))

def 那幾包(題: str) -> str:
    from .逐筆認 import 字表 as 包字
    包 = 包字()['包']
    題 = re.sub(f'(?i)\\b(\\d+ {包}(?:e?s)?) of (?:those|these) (?=[a-z]+)(?!are\\b|were\\b)', '\\1 of ', 題)
    for m in reversed(list(re.finditer(f'(?i)\\b\\d+ (?P<包>{包})(?:e?s)? of (?P<它>them)\\b', 題))):
        裝 = list(re.finditer(f"(?i)\\b{m['包']}(?:e?s)? (?:of|holds?|contains?|has|have) \\d+ (?P<甲>[a-z]+(?: [a-z]+)??)(?= (?:for|costs?|at|and)\\b|[.,])|\\b\\d+ (?P<乙>[a-z]+(?: [a-z]+)??) (?:are|come) (?:packed |sold )?in (?:an?|each|every) (?:{_錢} )?{m['包']}\\b", 題[:m.start()]))
        叫們 = {(x['甲'] or x['乙']).lower() for x in 裝}
        if len(叫們) == 1 and (not _中間說了別的(題[裝[-1].end():m.start('它')], 叫們.copy().pop(), 包)):
            題 = 題[:m.start('它')] + (裝[0]['甲'] or 裝[0]['乙']) + 題[m.end('它'):]
    return 題

def 賣一包(句: str) -> list:
    from 基本 import 查
    import 詞形
    from .一組幾個 import 字, _是東西
    if (件 := _標了價的包(句)):
        return 件
    m = next((m for 式 in _包式() if (m := 式.fullmatch(句)) and (m['賣'].split()[-1] in ('come', 'packed', 'packaged', 'grouped', 'bundled') or 詞形.動詞原形(m['賣'].split()[-1]) in 查.動作是('賣'))), None)
    if not m or int(m['幾']) < 2 or (not _是東西(m['物'])):
        return []
    包 = m['包'].split()
    一 = _單(包[-1])
    if 一 in 字()['不是一組'] or 包[0] in ('total', 'more', 'all'):
        return []
    起 = m.start('包')
    包格 = (起, m.end('包')) if 一 == 包[-1] else (起, 起 + len(m['包']) - len(包[-1]) + len(一)) if 包[-1].startswith(一) else None
    if not 包格:
        return []
    物 = m.span('物') if m['物'][0].islower() else m['物'].lower()
    return 拆兩句.寫(句, ['A ', 包格, ' of ', m.span('幾'), ' ', 物, ' costs ', *_寫錢(句, *m.span('錢'))])

def 有費沒說多少(句: str) -> list:
    表 = 字表()
    m = re.fullmatch(f"(?P<主>[^,$\\d]+?) (?P<動>{表['開價']}) (?P<費>an? (?:[a-z-]+ ){{0,3}}?(?:fee|charge))(?: to [a-z ]+?| for [a-z ]+?)?,? (?:plus|and|as well as|along with|and then) (?:an (?:additional|extra) )?(?P<錢>{_錢})(?P<尾>[^$]*)\\.", 句, re.I)
    if not m or re.search('\\d', m['尾']) or (not (每 := _每什麼(m['尾']))):
        return []
    底 = m.start('尾')
    return 拆兩句.寫(句, [m.span('主'), ' ', m.span('動'), ' ', *_寫錢(句, *m.span('錢')), ' per ', (底 + 每[0], 底 + 每[1])], ['There is ', re.sub('(?i)(sign|set|call|start)-(up|out)', '\\1\\2', m['費']) if '-' in m['費'] else m.span('費')])

def 費沒說多少(題: str) -> bool:
    表 = 字表()
    from 比例的說法 import 寫成數字
    題 = 寫成數字(題)
    if re.search(f"(?i)\\b(?:the|this|that) (?:[a-z-]+ ){{0,2}}{表['費']} {表['價']} (?:only |just )?{_錢}", 題):
        return False
    if (m := re.search(f'(?i)\\ban? (?P<名>(?:[a-z-]+ ){{0,2}}[a-z]+) plus {_錢}(?P<尾>[^.;?]*)', 題)) and _每什麼(m['尾']) and (not re.search(f"(?i)\\b{re.escape(m['名'].split()[-1])}\\b[^.]*{_錢}", 題[m.end():])):
        return True
    return any((not re.search(f'{_錢}[^,.;$]*$', 題[max(0, m.start() - 40):m.start()]) and (not re.match(f"[^,.;$\\d]*?(?:of|{表['價']}) (?:only |just )?{_錢}", 題[m.end():])) for m in re.finditer('(?i)\\ban? (?:[a-z-]+ ){0,3}?fees?\\b', 題)))

def 運費沒說多少(題: str) -> bool:
    from . import 買單
    表 = 字表()
    加 = re.search(f"(?i)\\b(?:plus|(?:also )?{買單.字表()['付']}(?: for)?|there (?:is|was)(?: also)?)(?: the| an?)? (?:{表['自己就是一筆費']}|(?:[a-z-]+ ){{1,2}}charge)\\b(?! (?:of|{表['價']}|fees? of) (?:only |just )?{_錢})", 題)
    別處 = 題[:加.start()].rpartition('.')[0] + 題[加.end():] if 加 else ''
    return bool(加) and (not re.search(f"(?i)\\b{表['自己就是一筆費']}\\b[^.]*{_錢}|{_錢}[^.]*\\b(?:for|as) {表['自己就是一筆費']}\\b", 別處))

def 每個都收(句: str) -> list:
    表 = 字表()
    m = re.fullmatch(f"(?i:For {字式('每一個')}) (?P<物>[a-z]+(?: [a-z]+)?), (?P<主>[^,$\\d]+?) (?P<動>{表['收費的動詞']}) (?P<甲>{_錢}) (?P<甲事>for [a-z]+(?: [a-z]+)?) and (?P<乙>{_錢}) (?P<乙事>for [a-z]+(?: [a-z]+)?)\\.", 句)
    if not m:
        return []
    起 = m.start('主')
    頭 = [句[起].upper(), (起 + 1, m.end('主')), ' ', m.span('動'), ' ']
    return 拆兩句.寫(句, *([*頭, *_寫錢(句, *m.span(錢)), ' per ', m.span('物'), ' ', m.span(事)] for 錢, 事 in (('甲', '甲事'), ('乙', '乙事'))))

def 照句(句: str) -> list:
    return 幾筆(句) or 有費沒說多少(句) or 進場的(句) or 賣一包(句)

def 比別人多付(句: str) -> list:
    付, 反, 比 = (字表()['付了'], {'more': 'less', 'less': 'more'}, f" {min(用處的字('跟誰比'))} ")
    中 = f",? (?:(?:which|that) (?:is|was) |and (?:is|was) |or )?(?P<差>{_錢}) (?P<向>more|less)(?: expensive)? {字式('跟誰比')} "
    if (m := re.fullmatch(f'(?P<甲>[A-Z][a-z]+|(?:The|A|An|His|Her) [a-z]+) (?P<動>{付}) (?P<錢>{_錢})(?P<尾> (?:for|on) [^,.$\\d]+?)?{中}(?P<乙>[A-Z][a-z]+|(?:the|a|an|his|her) [a-z]+)(?: (?P<動二>{付}|did|does|do))?(?P<尾二> (?:for|on) [^,.$\\d]+)?\\.', 句)):
        動 = m.span('動二') if m['動二'] and re.fullmatch(付, m['動二']) else m.span('動')
        return 拆兩句.寫(句, [m.span('甲'), ' ', m.span('動'), ' ', m.span('錢'), *([m.span('尾')] if m['尾'] else [])], [m.span('乙'), ' ', 動, ' ', m.span('差'), ' ', 反[m['向']], *([比, m.span('甲')] if m['向'] == 'less' else []), *([m.span('尾二')] if m['尾二'] else [])])
    if (m := re.fullmatch(f"(?P<甲>(?:The|An?|[A-Z][a-z]+'s) (?P<名>[a-z]+(?: [a-z]+)?)) (?P<動>costs?) (?P<錢>{_錢}){中}(?P<乙>(?:the|an?|[A-Z][a-z]+'s|his|her) [a-z]+(?: [a-z]+)?)(?: (?:did|does))?\\.", 句)):
        return 拆兩句.寫(句, [m.span('甲'), ' ', m.span('動'), ' ', m.span('錢')], [m.span('乙'), ' ', m.span('動'), ' ', m.span('差'), ' ', 反[m['向']], 比, *([m.span('甲')] if "'s" in m['甲'] else ['the ', m.span('名')])])
    return []

def 每件幾筆(文: str) -> tuple:
    每, 表 = (字式('每一個'), 字表())
    筆 = f"{_錢} (?:to [a-z]+|(?:for|in) (?:the )?(?:[a-z]+ing|{表['一件裡的一筆']}))"
    串 = f'(?P<筆>{筆}(?:, {筆})*,? (?:and|plus) {筆})'
    都算 = 串.replace(筆, f'{_錢} (?:to|for|in|on) (?:the |an? )?(?!{每}\\b)[a-z]+(?: (?!(?:and|plus|for|on|to)\\b)[a-z]+)?')
    for 式 in (f'(?:For|On|With) {每} (?P<物>[a-z]+),? [^$\\d]*?{都算}', f'(?!.*\\b{每}\\b.*\\b{每}\\b)[^$\\d]*?{都算},? on {每} (?P<物>[a-z]+)', f"(?:{每}|an?|one) (?P<物>[a-z]+) {字式('一件要多少')} {串}", f'(?!.*\\b{每}\\b.*\\b{每}\\b)[^$\\d]*?{串},? (?:(?:for|on|to) )?{每} (?P<物>[a-z]+)', f"It {字式('一件要多少')} {串} (?:{每}|an?|one) (?P<物>[a-z]+)"):
        if (m := re.fullmatch(式, 文.strip().rstrip('. '), re.I)):
            return (單物(m['物']), re.findall(_錢, m['筆']))
    return ()

def _有名字的筆們(文: str) -> list:
    費, 每, 出 = (f"{字表()['筆的名字']}s?", 字式('每一個'), [])
    for 段 in re.split('(?i),? (?:and|plus) |, ', 文.strip()):
        if not (m := re.fullmatch(f'(?i)(?:an? |the )?(?:(?P<名>[a-z]+) {費} of (?P<錢>{_錢})|(?P<錢二>{_錢})[- ](?P<名二>[a-z]+) {費}|(?P<錢三>{_錢}) (?:for|worth of) (?:the |an? )?(?P<名三>[a-z]+))(?: {每})?', 段)):
            return []
        出.append((m['錢'] or m['錢二'] or m['錢三'], 叫什麼(m['名'] or m['名二'] or m['名三'])))
    return 出

def 那些個每一個(文: str) -> tuple:
    m = re.search(f'(?i)\\b{那些個裡每一個()}(?P<幾>\\d+) (?P<物>[a-z]+)\\b', 文) or re.search(f"^All (?:of the |the )?(?P<幾>\\d+) (?P<物>[a-z]+)\\b(?=.* {字式('每一個')}\\b)", 文)
    return (m['幾'], 單物(m['物']), f"{文[:m.start()]}{('one' if m.start() else 'One')} {單物(m['物'])}{文[m.end():]}") if m else ()

def _說名字的(文: str) -> list:
    每, 表 = (f"(?:{字式('每一個')}|one)", 字表())
    費 = 表['筆的名字']
    for 式 in (f"{每}(?: (?P<物>(?!of\\b)[a-z]+))? {表['有這一筆']} (?P<筆>an? .+|the .+)", f"(?:{每}|1|an?) (?P<物>[a-z]+)(?: of [a-z]+)? {表['有這一筆']} (?P<筆>{_錢} worth of .+)", f"{每}(?: (?P<物>(?!of\\b)[a-z]+))? {表['被收']} (?P<筆>{_錢} for .+)", f"(?P<筆>an? .+) {表['那一筆要']} {每} (?P<物>[a-z]+)", f'for {每} (?P<物>[a-z]+),? there (?:is|are) (?P<筆>an? .+)', f"the (?P<整>)(?:whole |entire )?order {表['有這一筆']} (?P<筆>an? .+)"):
        if (m := re.fullmatch('(?i)' + 式, 文)) and (筆們 := _有名字的筆們(m['筆'])):
            return [('整單' if '整' in m.groupdict() else 單物(m['物'] or ''), 錢, 名) for 錢, 名 in 筆們]
    if (m := re.fullmatch(f"(?i)(?:the )?(?P<名>[a-z]+) {費} {表['價']} (?P<錢>{_錢}) (?:for )?(?:{每}|an?) (?P<物>[a-z]+)", 文)):
        return [(單物(m['物']), m['錢'], 叫什麼(m['名']))]
    if (m := re.fullmatch(f"(?i)(?P<頭>{每} (?P<物>[a-z]+)) {字式('一件要多少')} (?P<錢>{_錢}),? and (?P<後>(?:also )?{表['有這一筆']} .+)", 文)):
        後 = _說名字的(f"{m['頭']} {m['後']}")
        return [(單物(m['物']), m['錢'], '本身'), *後] if 後 else []
    for 切 in re.finditer('(?i),? (?:and|but|while|plus) (?=(?:the|' + 每 + ') )', 文):
        if (前 := _說名字的(文[:切.start()])) and (後 := _說名字的(文[切.end():])):
            return 前 + 後
    return []

def 每件的筆(文: str) -> list:
    if (m := re.fullmatch(f"(?i){字式('每一個')} (?P<物>[a-z]+) {字式('一件要多少')} (?P<錢>{_錢}) to (?P<名>[a-z]+)|(?:it {字式('一件要多少')}|(?P<收的人>[a-z]+(?: [a-z]+){{0,2}}) {字式('開價的動作')}) (?P<錢二>{_錢}) to (?P<名二>[a-z]+) (?:{字式('每一個')}|an?|one) (?P<物二>[a-z]+)", 文.strip().rstrip('. '))):
        if m['收的人'] and 用處的字('不是在說樣子的').intersection(m['收的人'].lower().split()):
            return []
        return [(單物(m['物'] or m['物二']), m['錢'] or m['錢二'], 叫什麼(m['名'] or m['名二']))]
    if (m := re.fullmatch(f"(?i)it {字式('一件要多少')} (?P<錢>{_錢}) to (?P<名>[a-z]+) (?:the|an) (?:entire |whole )?order|(?P<名二>[a-z]+ing) the (?:entire |whole )?order {字式('一件要多少')} (?P<錢二>{_錢})", 文.strip().rstrip('. '))):
        return [('整單', m['錢'] or m['錢二'], 叫什麼(m['名'] or m['名二']))]
    if (筆們 := _說名字的(文.strip().rstrip('. '))):
        return 筆們
    件 = 每件幾筆(文)
    名們 = [m['名'] for m in re.finditer(f'{_錢} (?:to|for|in|on) (?:the |an? )?(?P<名>[a-z]+(?: (?!(?:and|plus|for|on|to)\\b)[a-z]+)?)', 文)] if 件 else []
    return [(件[0], 錢, 叫什麼(名)) for 錢, 名 in zip(件[1], 名們)] if 件 and len(名們) == len(件[1]) else []

def 每件好幾筆(文: str) -> bool:
    每個 = 那些個每一個(文)
    物們 = [x[0] for x in 每件的筆(每個[2] if 每個 else 文)]
    return bool(每件幾筆(文)) or (len(物們) > 1 and '整單' not in 物們)

def 問哪筆(文: str) -> tuple:
    名, 誰, 幾 = ('[a-z]+(?:(?:, | and |, and )(?:the )?[a-z]+)*', '(?:(?:[A-Z][a-z]+|him|her|them|the [a-z]+) )?', f"(?:\\d+|an?|one|{字式('每一個')}) (?P<物>[a-z]+)")
    單問 = '(?: alone| by itself| itself)'
    for 式 in (f"\\bis the (?P<單名>[a-z]+) {字表()['筆的名字']}{單問}?(?= in |\\?)", f"\\b(?:do|does|did) (?:the )?(?P<單名>[a-z]+){單問} (?:{字式('一件要多少')}|come to)\\b", f"\\btotal {字式('價錢的名字')} of (?P<單名>[a-z]+ing) (?:the |all )+[a-z]+\\b", f"\\b{字式('一件要多少')} {誰}to (?P<名>{名}) (?:the |all |these |those )?{幾}", f'\\b(?:for|on|to) (?:the )?(?P<名>{名}) (?:the |all |on |of |for |in )*{幾}', f"\\b(?:do|does|did) the (?P<名>{名}) (?:{字式('一件要多少')}|come to)\\b", f"\\b(?:do|does|did) (?:the )?(?P<名>[a-z]+ing)(?: alone| by itself| itself)? (?:{字式('一件要多少')}|come to)\\b", f"\\btotal (?P<名>[a-z]+(?: and [a-z]+)?) {字表()['筆的名字']}s?\\b", f'\\b(?:is|was|are) charged (?:for|on) (?P<名>[a-z]+ing(?: and [a-z]+ing)?)\\b'):
        if (m := re.search(式, 文)) and (m.groupdict().get('單名') is None or 叫什麼(m['單名']) != m['單名']):
            return (' '.join((叫什麼(w) for w in re.findall('[a-z]+', m.groupdict().get('單名') or m['名']) if w not in ('and', 'the'))), 單物(m.groupdict().get('物') or ''))
    return ()

def 滿了免(文: str) -> tuple:
    表 = 字表()
    if not re.search('(?i)\\bfree\\b', 文) or not re.search(f"(?i)\\b{表['自己就是一筆費']}\\b", 文) or re.search(f"(?i){字式('每一個')}\\b", 文):
        return ()
    費, 檻 = ([], [])
    for m in re.finditer(_錢, 文):
        前 = re.search(f"(?i)\\b{字式('一條線的哪邊')} $", 文[:m.start()])
        (檻 if 前 or re.match('(?i) or (?:more|over|above|higher)\\b', 文[m.end():]) else 費).append((m[0], 前[0].strip().lower() if 前 else 'more'))
    if len(費) != 1 or not 檻 or len({re.sub('[^\\d.]', '', x) for x, _ in 檻}) != 1:
        return ()
    超 = [bool(字 in 用處的字('過了那條線')) for _, 字 in 檻]
    return (費[0][0], 檻[0][0], '不算' if any(超) else '算')

def 問一件的(文: str) -> str:
    m = re.fullmatch(f"(?i)what (?:is|was) the (?:total )?{字表()['費']} (?:(?:for|on) )?(?:{字式('每一個')} |(?:an?|one|1|a single) )?(?P<物>[a-z]+)(?: in [a-z]+)?\\??", 文.strip())
    return 單物(m['物']) if m and m['物'].lower() == 單物(m['物']) and (not m['物'].endswith('ing')) else ''

def 整件都算(字: str) -> bool:
    from 基本.查 import 動作是
    return 字 in 動作是('買') or 字 in 字表()['整件都算']

def 叫什麼(名: str) -> str:
    import 詞形
    return ' '.join((詞形.動詞原形(w) or _做這件事(w) or 詞形.單(w) or w for w in 名.lower().split()))

def _做這件事(名: str) -> str:
    import 詞形通用
    return next((w for w in 詞形通用.轉詞性(名, 'n', 'v', 1, 嚴=True) if w != 名), '')

def 單物(字: str) -> str:
    import 詞形
    return 詞形.幹(字.lower()) or 字.lower()
