# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 接基本行
import 螺旋語 as 語
from 基本.查 import 字的用處, 用處的字
from 形狀的邊 import 形狀們
_不變 = {'same', 'unchanged'}
_原來 = re.compile('(?P<前>\\bas (?:long|wide|tall|high|deep)) as (?:before|when\\b[^.,]*|it (?:was|used)\\b(?! (?:to be )?(?:long|wide|tall|high|deep)\\b)[^.,]*|(?:its|the) (?:original|old|resting|first|starting) [a-z]+(?: [a-z]+)?)(?=[.,])')

def _說變了(行: list) -> bool:
    from 尺寸句 import 說尺寸的字
    from 基本.查 import 變哪邊
    from . import 接和剪
    大小 = {*說尺寸的字('比大小')}
    return any((d['情形'] == '發生' and (變哪邊(d['原形']) or 接和剪.是在剪(d['原形'])) for d in 語.取欄(行, '動'))) or any((d['原字'].lower() in 大小 for d in 語.取欄(行, '字'))) or (any((d['情形'] == '發生' and d['原形'] == 'become' for d in 語.取欄(行, '動'))) and any((d['原字'].lower() in 說尺寸的字('形') for d in 語.取欄(行, '字'))))

def _有在變(行: list, 位: int) -> bool:
    from 基本.查 import 變哪邊
    from . import 接和剪
    return any((d['位'] and int(d['位']) >= 位 and (變哪邊(d['原形']) or 接和剪.是在剪(d['原形'])) for d in 語.取欄(行, '動')))

def _沒有別的數(行: list, 位: int) -> bool:
    import 數詞
    return not any((n['位'] and int(n['位']) >= 位 and (n['原字'].lower() not in {*數詞.冠, 'another', 'one', 'both'}) for n in 語.取欄(行, '數')))

def _別種大小(段: str) -> bool:
    from 尺寸句 import 說尺寸的字
    return any((說尺寸的字('屬').get(w) not in (None, '長', '寬', '高') for w in re.findall('[a-z]+', 段)))

def 還沒算的不變(題: str) -> str:
    import 題文正規
    if not 題.isascii() or not ('same' in 題 or 'unchanged' in 題):
        return ''
    *身, 問 = 題文正規.切句(題) or ['']
    if _別種大小(問) or 'before' in 問 or 'original' in 問:
        return ''
    return next(('面積、周長不變，別的邊要跟著變，還不會算' for s in 身 if _不變 & {*s.lower().rstrip('.').split()} and _別種大小(s) and (' as ' not in s) and _說變了(接基本行.基本行(s))), '')

def _前面沒有數(行: list, 位: int) -> bool:
    return _沒有別的數([x for x in 行 if not x.startswith('數｜') or 0 <= int(語.拆(x)[1]['位'] or -1) < 位], 0)

def _後面說變了(行: list, 位: int) -> bool:
    from 基本.查 import 變哪邊
    from . import 接和剪
    return any((d['位'] and int(d['位']) >= 位 and (d['情形'] == '發生') and (變哪邊(d['原形']) or 接和剪.是在剪(d['原形']) or d['原形'] in ('become', 'make')) for d in 語.取欄(行, '動'))) and (not _沒有別的數(行, 位))
_現在多大 = re.compile('(?P<誰>[^,\\d]*) (?:is|was) (?:now )?(?P<多>\\d[\\d.]* [a-z]+ (?:long|wide|tall|high|deep))(?: now)?\\.')

def _誰(後: str, 前: str, 行: list, 位: int) -> str:
    m = re.match('(?:it|its)\\b', 後)
    們 = [d for d in 語.取欄(行, '詞') if d['位'] and int(d['位']) < 位 and (d['型別'] not in ('人', '一群人', '時間', '度量'))]
    受 = {r['誰'] for r in 語.取欄(行, '角') if r['角色'] == '受'}
    們 = [d for d in 們 if d['號'] in 受] or 們
    if m and len(們) == 1 and (m[0] == 'it') and (not re.search('\\bit\\b', 前)):
        return f"The {們[0]['原字']}{後[2:]}"
    return 後[0].upper() + 後[1:]

def 照題(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身 or not 題.isascii():
        return 題
    出 = [y for x in 身 if (y := 拿掉(x))]
    問二 = re.sub('(?i)^(How (?:much|many [a-z]+) (?:longer|wider|taller|higher|deeper|shorter|narrower) is .*\\bnow) than before\\?$', '\\1?', 問)
    return ' '.join([*出, 問二]) if 出 and [*出, 問二] != [*身, 問] else 題

def 只說沒變(句: str) -> bool:
    from 尺寸句 import 說尺寸的字
    行 = 接基本行.基本行(句)
    動們 = {d['原形'] for d in 語.取欄(行, '動')}
    return bool({w.lower() for w in re.findall('[a-z]+', 句)} & _不變) and bool(動們) and (動們 <= {'stay', 'remain', 'keep', 'be', 'leave'}) and _沒有別的數(行, 0) and any((d['原形'] in 說尺寸的字('屬') for d in 語.取欄(行, '詞'))) and (' as ' not in 句)
_本來多大 = re.compile('(?P<前>.*\\b(?:was|were|stood) \\d[\\d.]* [a-z]+ (?:long|wide|tall|high|deep)) (?P<後>(?:when|while|before|at|in|on|during|last|this) [^,.]*)\\.')
_弄成 = re.compile('.*\\bto make (?P<物>it|the [a-z]+(?: [a-z]+)?) (?P<幾>(?:\\d+ times|twice|half) as (?:long|wide|tall|high|deep))\\.')
_結果 = re.compile('(?P<前>[^,.\\d]*?),? (?:so that|until) (?P<後>(?:it|they|the [a-z]+(?: [a-z]+)?) (?:became|was|grew|stretched|reached|shrank) .*\\d.*|(?:it|they|the [a-z]+(?: [a-z]+)?) (?:became|was|grew|stretched) .*(?:twice|half) as .*)')
_多久裡 = re.compile('(?:(?:Over|During|In|Within) (?:the )?(?:next|past|last|following|first) (?:[a-z]+ )?(?:days?|weeks?|months?|years?|summer|winter|spring|fall)|After (?:[a-z]+ )?(?:days|weeks|months|years) of [a-z ]+), ')

def _換成短的(句: str) -> str:
    if (m := _弄成.fullmatch(句)) and _前面沒有數(接基本行.基本行(句), m.start('物')):
        return f"{m['物'][0].upper()}{m['物'][1:]} became {m['幾']}."
    句 = re.sub('\\bused to (?:be|stand) (?=\\d)', 'was ', 句)
    句 = re.sub('\\bfrom (\\d[\\d.]* [a-z]+) (?:long|wide|tall|high|deep) to (?=\\d)', 'from \\1 to ', 句)
    句 = re.sub('\\bto (\\d[\\d.]* [a-z]+) (?:long|wide|tall|high|deep)(?= now\\.|[.,])', 'to \\1', 句)
    if (m := _結果.fullmatch(句)):
        句 = m['後'][0].upper() + m['後'][1:]
    if (m := _多久裡.match(句)) and _說變了(接基本行.基本行(句)) and (not any((r['角色'] == '每' for r in 語.取欄(接基本行.基本行(句), '角')))) and (not any(('每一個' in 字的用處(w) for w in 句.lower().split()))):
        句 = 句[m.end()].upper() + 句[m.end() + 1:]
    if (m := _本來多大.fullmatch(句)) and _沒有別的數((行 := 接基本行.基本行(句)), m.start('後')) and (not _有在變(行, m.start('後'))):
        句 = m['前'] + '.'
    return re.sub('\\b(?:stretched|expanded|grew|shrank) to (?=[^.]*\\bas (?:long|wide|tall|high|deep)\\.)', 'became ', 句)

def 拿掉(句: str) -> str:
    if not 句.isascii() or not 句.endswith('.'):
        return 句
    if 只說沒變(句):
        return ''
    句 = re.sub('\\b(gr[eo]ws?) (?:to be|until (?:it|they) (?:is|was|were|are)) (?=[^.]* as (?:long|wide|tall|high|deep)\\.)', '\\1 ', _原來.sub('\\g<前>', 句))
    句 = _換成短的(句)
    行 = 接基本行.基本行(句)
    if (m := re.match('After [^,]*, ', 句)) and (現 := _現在多大.fullmatch(句[m.end():])) and _說變了(行) and _前面沒有數(行, m.end()):
        return f"{_誰(現['誰'], 句[:m.end()], 行, m.end())} is {現['多']} now."
    if not _說變了(行):
        return 句
    動們 = sorted((d for d in 語.取欄(行, '動') if d['位']), key=lambda d: int(d['位']))
    頭 = next((int(d['位']) for d in 動們 if d['情形'] == '發生'), None)
    if 頭 is None:
        return 句
    if (m := re.match('(?:After|When|Once|Before|Because|Since|As) [^,]*, ', 句)) and 頭 < m.end() and (len((後 := [d for d in 動們 if int(d['位']) >= m.end()])) >= 1) and (後[0]['情形'] == '發生') and _前面沒有數(行, m.end()) and _後面說變了(行, m.end()):
        return 拿掉(_誰(句[m.end():], 句[:m.end()], 行, m.end()))
    切們 = []
    for m in re.finditer(',? (?P<接>so that|so|to|in order to|while|keeping|leaving|and (?:left|kept)) ', 句[頭:]):
        起, 尾 = (頭 + m.start(), 句[頭 + m.start():])
        後 = [d for d in 動們 if int(d['位']) > 起]
        if m['接'] == 'to' and 句[:起].split()[-1].lower() == 尾.split()[1].strip('.,').lower():
            continue
        if not _沒有別的數(行, 起) or (not 後 and m['接'] != 'leaving' and (not m['接'].startswith('and'))):
            continue
        if any((int(d['位']) > 起 and d['原形'] in 形狀們 for d in 語.取欄(行, '詞'))) or any((int(d['位']) > 起 and d['修'].lower() in 用處的字('說形狀') for d in 語.取欄(行, '修') if d['位'])):
            continue
        為了 = m['接'] in ('so that', 'so', 'to', 'in order to') and 後 and all((d['情形'] in ('不知道', '沒做', '能') for d in 後)) and (not (m['接'] == 'to' and (後[0]['原形'] == 'be' or int(後[0]['位']) != 頭 + m.end())))
        沒變 = m['接'] in ('while', 'keeping', 'leaving', 'and left', 'and kept') and {*re.findall('[a-z]+', 尾)} & _不變 and (not _別種大小(尾))
        if 為了 or 沒變:
            切們.append(起)
    return 拿掉(句[:min(切們)].rstrip(' ,') + '.') if 切們 and (not _前面沒有數(行, min(切們))) else 句
