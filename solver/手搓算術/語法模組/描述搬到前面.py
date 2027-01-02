# -*- coding: utf-8 -*-
import re
from functools import lru_cache
from 基本.查 import 用處的字
import 單位換算
import 詞形
import 數詞
from 基本.共用 import 表 as 登記表
from 基本.查 import 字式, 字的用處
from 讀者寫行 import 字表
_問頭 = '(?:how|what|when|who|which|at what|after how|in how|for how|calculate|find|determine)'
_大問頭 = '(?:' + '|'.join((x[0].upper() + x[1:] + '|' + x for x in _問頭[3:-1].split('|'))) + ')'
_主 = '(?:all (?:of )?(?:the )?[a-z]+s|(?:an?|the|one|' + '|'.join(sorted(用處的字('每一個'))) + "|two|three|\\d+|his|her|its|their) (?:[a-z]+ )?[a-z]+(?:'s [a-z]+)?|[A-Z][a-z]+|they|it|he|she)"
_代 = {'they', 'it', 'he', 'she'}
_數 = '\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|half|quarter|third|twice|an hour|every|each)\\b'
_尾動 = {'hold', 'contain', 'have', 'cover', 'need', 'take', 'weigh', 'cost'}
_長 = '(?:kilomet(?:er|re)s?|centimet(?:er|re)s?|millimet(?:er|re)s?|met(?:er|re)s?|km|cm|mm|m|inch(?:es)?|feet|foot|ft|yards?)'
_小字 = {'up', 'out', 'in', 'on', 'off', 'away', 'down', 'over', 'now', 'to', 'for', 'at', 'by', 'after', 'before'}
_虛 = {'the', 'a', 'an', 'his', 'her', 'their', 'its', 'to', 'on', 'in', 'at', 'from', 'of', 'he', 'she', 'it', 'they', 'then', 'and', 'had', 'have', 'has', 'more'}
_又 = '\\b(?:more|another|again|additional|extra|other)\\b'
_分 = {'measuring': 'measures', 'containing': 'contains', 'holding': 'holds', 'weighing': 'weighs', 'costing': 'costs', 'covering': 'covers', 'having': 'has', 'carrying': 'carries', 'traveling': 'travels', 'moving': 'moves', 'with': 'has', 'of': None}

def _句(s):
    s = s.strip().rstrip(',. ')
    return s[0].upper() + s[1:]

def _有數(s):
    return bool(re.search(_數, s, re.I))

def _一個都沒(s):
    return bool(re.search("(?i)\\b(?:not|never)\\b.* any\\b|n't\\b.* any\\b", s))

def _沒別的事(述):
    import 接基本行
    from 概念 import 閒話
    return 閒話.沒再變(_句(述) + '.', 接基本行.基本行(_句(述) + '.'))

def _名詞帶描述(問):
    出 = []
    for m in re.finditer('\\b(?P<冠>an?) (?P<名>(?:[a-z][a-z-]* ){0,3}?(?P<頭>[a-z][a-z-]*)),? (?P<接>that|which|who|with|' + '|'.join((k for k in _分 if k.endswith('ing'))) + ') (?P<述>.+)$', 問):
        述, 尾 = (m['述'], '')
        if (k := re.search('(?i), (in (?:square |cubic )?[a-z]+)$', 述)):
            述, 尾 = (述[:k.start()], ' ' + k[1])
        if (字 := 述.split())[-1].lower() in _尾動 and len(字) > 1:
            述, 尾 = (' '.join(字[:-1]), ' ' + 字[-1] + 尾)
        if not _有數(述) or re.search('\\b(?:if|when|given that|assuming)\\b|, (?:how|what|find)\\b', 述) or re.search('\\b(?:an?|the|of|in|on|by|with) *$', 述):
            continue
        主 = f"{m['冠']} {m['名']}"
        接 = m['接']
        if 接 in ('that', 'which', 'who'):
            if not re.match('[a-z]+', 述) or re.match('(?:he|she|it|they|the|a|an)\\b', 述):
                continue
            句 = f'{主} {述}'
        else:
            句 = f'{主} {_分[接]} {述}'
        出.append(([_句(句) + '.'], f"{問[:m.start()]}the {m['頭']}{尾}"))
    return 出

def _子句(問):
    出 = []
    若 = '^(?:If|When|Suppose(?: that)?|Given that|Given|Assuming(?: that)?)'
    if (m := (re.match(f'{若} (?P<述>.+), (?:then )?(?P<問>{_問頭}\\b.+)$', 問, re.I) or re.match(f'{若} (?P<述>.+?),? (?:then )?(?P<問>(?:how (?:many|much|long|old|far|tall)|what (?:is|was)) .+)$', 問, re.I))):
        出.append((m['述'], m['問']))
    elif (m := re.match(f'^(?:After|Once) (?P<述>.+), (?:then )?(?P<問>{_問頭}\\b.+)$', 問)) and _先發生(m['述']):
        出.append((m['述'], m['問']))
    elif (m := re.match(f'^With (?P<物>(?P<幾>\\d+|an?|one|two|three|four|five|six|seven|eight|nine|ten) (?:[a-z]+ )*?[a-z]+) (?P<動>[a-z]+(?:ed|en|ld|nt|pt|ut|de))(?P<後> .+)?, (?P<問>{_問頭}\\b.+)$', 問)) and (原 := __import__('詞形').動詞原形(m['動'])) and (原 != m['動']):
        出.append((f"{m['物']} {('is' if m['幾'].lower() in ('1', 'a', 'an', 'one') else 'are')} {m['動']}{m['後'] or ''}", m['問']))
    elif (m := re.match('^At (?P<快>an? (?:[a-z]+ )?(?:rate|speed|pace) of [^,]+), (?P<問>how (?:much|many) (?P<誰>[a-z]+(?: [a-z]+)?) (?P<做>(?!(?:does|do|did|will|can|is|are)\\b)[a-z]+s? .+?) (?:in|after|during) [^,]+)$', 問)):
        出.append((f"{m['誰']} {m['做']} at {m['快']}", m['問']))
    for 接 in ('if|given that|assuming that|assuming', 'when|once|after'):
        if (m := re.match(f"^(?P<問>{_大問頭}\\b.*?),? (?:{接}|{接[0].upper() + 接[1:].split('|')[0]}) (?P<述>{_主} [a-z]+\\b.*)$", 問)) and (not re.match('(?:the|a) (?:first|second|other|start|end|discount|sale|trip|game)\\b', m['述'])):
            if len(m['述'].split()) >= (3 if 接.startswith('if') and re.search('\\d', m['述']) else 4):
                出.append((m['述'], m['問']))
                break
    if not 出 and (m := _做完以後.match(問)) and _先發生(m['述']):
        出.append((m['述'], m['問']))
    return [x for x in 出 if not _假設(*x)]
_做完以後 = re.compile(f'^(?P<問>{_大問頭}\\b.*?),? after (?P<述>[a-z]+ing\\b.*)$')

def _假設(述, 問) -> bool:
    return bool(re.search('\\b(?:would|could|might)\\b', 問) and re.search('\\b(?:had|were)\\b.*\\b(?:more|fewer|less|twice|double|triple|half|times|extra|additional|another|as (?:many|much))\\b', 述))

def _先發生(述) -> bool:
    if not (re.match('[a-z]+ing\\b', 述) and re.search(f" at {_數}\\S* [a-z]+(?:/| (?:{字式('每一個', '一個')}) )[a-z]+$", 述)) and re.search('^(?:[a-z]+ )?(?:\\d+|an?|one|two|three|four|five|six|seven|eight|nine|ten) (?:more |full )?(?:second|minute|hour|day|week|month|year)s?\\b|\\bfor \\S+ (?:\\S+ )?(?:second|minute|hour|day|week|month|year)s?\\b', 述):
        return False
    import 詞形
    if (做 := re.match(f'(?:{_數})\\S* (?:[a-z-]+ ){{1,6}}?(?:is|are|was|were) ([a-z]+)\\b', 述)) and 做[1].endswith(('ed', 'en', 'ld', 'nt', 'pt', 'ut')) and 詞形.動詞原形(做[1]):
        return True
    import 詞形
    m = re.match(f'{_主} ([a-z]+)\\b', 述)
    return len(述.split()) >= 3 and (述.split()[0].endswith('ing') or bool(m and 詞形.動詞原形(m[1]) and (not (re.match('(?!1 )\\d+ ', 述) and 詞形.單((前 := 述[:m.start(1)].split()[-1])) == 前))) or bool((短 := re.match('\\S+ ([a-z]+) ([a-z]+)\\b', 述)) and 詞形.單(短[1]) != 短[1] and 詞形.動詞原形(短[2])))

def _說過(述, 身們):
    import 詞形

    def 字(x):
        return {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', re.sub('(?<=[ ])[A-Z][a-z]+|^[A-Z][a-z]+(?= )', '', x)) if w not in _虛}
    數 = set(re.findall('\\d[\\d.,/]*', 述))
    我 = 字(述)
    名 = lambda x: {w for w in re.findall('\\b[A-Z][a-z]+', x) if w.lower() not in _代}
    身們 = [b for b in 身們 if 名(述) <= 名(b)]
    if (誰 := re.match('[A-Z][a-z]+', 述)):
        身們 = [b for b in 身們 if 誰[0] in b.split()[:3]]
    return any((數 <= set(re.findall('\\d[\\d.,/]*', b)) and 我 and (len(我 & 字(b)) >= max(1, len(我) * 0.7)) and _同樣的人(述, b) and ({*re.findall(_又, 述)} <= {*re.findall(_又, b)}) for b in 身們))

def 假定的事(句: str) -> list:
    from 補省略 import 段
    m = re.match('(?:Assume|Suppose|Assuming)(?: that)? (?=[A-Za-z])', 句)
    if not m or 句.rstrip().endswith('?') or re.search('\\b(?:had|were|would|could|more|fewer|less|instead|another|extra)\\b', 句):
        return []
    return [(段([(句[m.end()].upper(), m.end()), (句[m.end() + 1:], m.end() + 1)]), [])]

def _同樣的人(述, 句):
    這, 那 = ([w for w in re.findall('\\b[A-Z][a-z]+', x) if w.lower() not in _虛] for x in (述, 句))
    return [w for w in 那 if w in 這] == [w for w in 這 if w in 那] and ({*這} <= {*那} or bool(re.search('(?i)\\b(?:he|she|they|him|her|them)\\b', 句)))

def _換了一天(述, 身們) -> bool:
    天 = f"(?i) on (?:{'|'.join(字表()['哪天的字'])})\\b"
    return bool(re.search(天, 述)) and (not _說過(述, 身們)) and _說過(re.sub(天, '', 述), 身們)

def _主到哪(問, 起, 迄):
    字 = 問[起:迄].split()
    if len(字) < 3 or 字[0].lower() not in ('a', 'an', 'the', 'his', 'her', 'its', 'their'):
        return 迄
    import 詞形通用

    def 動(w):
        return w.lower() not in _小字 and any((性 == 'v' for 性, _, _ in 詞形通用.讀法們(w.lower())))
    後 = 問[迄:].split()
    return 迄 if not 動(字[-1]) or (後 and 動(後[0])) else 迄 - len(字[-1]) - 1

def _切成(問):
    m = re.match(f'^How many (?P<塊>(?P<寸>\\d[\\d.]*[ -]{_長}(?: by \\d[\\d.]*[ -]{_長})*) (?P<物>[a-z]+)) can (?:be cut|(?:he|she|they|you|we|[A-Z][a-z]+) cut) (?:from|out of) (?P<源>it|the [a-z]+)(?P<尾> without (?:any )?(?:waste|overlap))?$', 問, re.I)
    if (k := re.match('^What is the (?:(?P<合>[a-z]+) )?(?P<哪種>volume|area|surface area) of (?P<幾>\\d+|two|three|four|five|six|seven|eight|nine|ten|twelve) (?:such |of these |of the )?(?P<物>[a-z]+s)(?P<尾> in [a-z ]+)?$', 問)) and (not k['合'] or k['合'] in 用處的字('全部')):
        return [([f"There are {k['幾']} {k['物']}."], f"What is the total {k['哪種']} of the {k['物']}{k['尾'] or ''}")]
    return [([f"{_句(m['源'])} is cut into {m['塊']}{m['尾'] or ''}."], f"How many {m['物']} are there")] if m else []

def _提過人或東西(身們) -> bool:
    return any((re.match("(?:[A-Z][a-z]+(?:'s)? |(?:An?|The|Two|Three|\\d+) [a-z]+)", b) and (not re.match('(?:There|It|In|On|At|If|Each|Every) ', b)) for b in 身們))

def _不是他(述, 誰, 身們):
    import 補空格
    首, *餘 = [w.lower() for w in re.findall('[A-Za-z]+', 述)]
    性 = 補空格._性別(誰)
    if 性 is None:
        return any((re.search('\\b[A-Z][a-z]+ ', b) for b in 身們))
    return {'he': 'm', 'she': 'f'}.get(首, 性) != 性 or 誰.lower() in 餘 or bool({'m': {'him'}, 'f': {'her'}}[性] & {*餘})

def _名字放前面(述, 問, 身們=()):
    首 = 述.split()[0].lower()
    if 首.endswith('ing'):
        import 詞形
        s, 原 = (re.search(f'\\b(?:do|does|did|will|can) (?P<誰>[A-Z][a-z]+|he|she|they|it|the [a-z]+)(?= [a-z])', 問), 詞形.動詞原形(首))
        做的 = {m[1] for b in 身們 if (m := re.match(f"((?:{字式('一個')}|the) [a-z]+|[A-Z][a-z]+) (?!(?:is|are|was|were)\\b)[a-z]+ ", b, re.I))}
        if not s and len(做的) == 1 and (not re.search(f"\\b(?:{字式('做事的代名詞')}|[A-Z][a-z]+)\\b", 問[1:])):
            名 = 做的.pop()
            s = {'誰': f'The {名.split()[-1]}' if ' ' in 名 else 名}
        變 = 詞形.動詞變化(原) if 原 else {}
        眾 = bool(s) and (s['誰'] == 'they' or (s['誰'].startswith('the ') and s['誰'][4:] != 詞形.單(s['誰'][4:])))
        if s and s['誰'].startswith('the '):
            s = {'誰': f"The {s['誰'][4:]}"}
        return (f"{s['誰']} {(原 if 眾 else 變['三'])}{述[len(首):]}", 問) if s and 變.get('三') else (述, 問)
    if (m := re.fullmatch('([A-Z][a-z]+|he|she) (is|was) (\\d+)', 述)):
        return (述 + ' years old' if re.match('(?i)how old\\b', 問) else 述, 問)
    if 首 in _代:
        有人 = _提過人或東西(身們)
        s = re.search(f'\\b(?:are|is|do|does|did|will|can|was|were) (?P<誰>{_主})(?= [a-z]|$)', 問)
        if s and s['誰'].lower() not in _代 and (not s['誰'].lower().startswith('the ')) and (not 有人 or (首 in ('he', 'she') and re.fullmatch('[A-Z][a-z]+', s['誰']) and (not _不是他(述, s['誰'], 身們)))):
            起, 迄 = (s.start('誰'), _主到哪(問, *s.span('誰')))
            述 = 問[起:迄] + 述[len(首):]
            if not re.match('[A-Z]', s['誰']):
                問 = 問[:起] + 首 + 問[迄:]
    return (述, 問)

def 拆問(問: str, 身們=(), 全搬=False):
    問 = re.sub('[?.!\\s]+$', '', 問.strip())
    出, 見 = ([([], 問)], set())
    if not (_有數(問) or (全搬 and (_一個都沒(問) or 問.startswith('If ')))):
        return 出
    待 = [([], 問)]
    while 待:
        前, 問 = 待.pop(0)
        新們 = [([_句(述) + '.'], 餘) for 述, 餘 in (_名字放前面(a, b, 身們) for a, b in _子句(問) if (_有數(a) or (全搬 and (_一個都沒(a) or _沒別的事(a))) or __import__('兩個在動').拆(_句(a) + '.')) and (全搬 or (not _說過(a, 身們) and (not _換了一天(a, 身們)))))] + _名詞帶描述(問) + _切成(問)
        後 = bool(_做完以後.match(問))
        for 述們, 餘 in 新們:
            全 = 前 + 述們 if 後 else 述們 + 前
            if (鍵 := (*全, 餘)) not in 見 and len(見) < 12:
                見.add(鍵)
                出.append((全, 餘))
                待.append((全, 餘))
    return 出
_令 = '(?:calculate|find|determine|compute)'
_順 = [(re.compile(式), 成) for 式, 成 in (('^(?:So|Then|Now),? (?=how )|^At th(?:is|at) rate, (?=how )', ''), (f'^(?:Can|Could) you (?:please )?(?:{_令}|tell me|work out) (?=(?:the|its|his|her|their)\\b)', 'What is '), ('^Compared (?:to|with) ([A-Z][a-z]+), ([Hh]ow (?:many|much) (?:more|fewer|less)\\b(?!.*\\bthan\\b).*)$', '\\2 than \\1'), ('^(?:In total|Altogether|In all|Overall|Collectively),? ([Hh]ow (?:many|much)\\b(?!.*\\b(?:total|altogether|combined)\\b).*)$', '\\1 in total'), ('^(How many) (?:total|combined) ([a-z].*?)(?: in total| altogether| combined)?$', '\\1 \\2 in total'), ('^((?!.*\\bthan\\b)(?!.*\\b(?:the|in|a) (?:total|combined)$).*?),? (?:total|combined)$', '\\1 in total'), (',? (?:in all|in total),(?= [a-z])', ''), ('( in total| altogether| together) (?:for|over|in|on|during) (?:the|these|those|both|all) (?:(?:two|three|four|five) )?(?:days|weeks|months|years|nights)$', '\\1'), ('\\b(?:the (?:two|three|four|five) of them|all (?:two|three|four|five) of them|all of them)(?= (?:have|had|get|do|make|earn|spend|eat|read|buy|sell|need|pay)\\b)', 'they'), ('(?<= have) left to (?:buy|spend|use|get|give|purchase) (?!.*\\bthan\\b)[^,?]+$', ' left'), ('^(How .*? it take )this (?=[a-z]+ to )', '\\1the '))]

def _順一順(問: str) -> str:
    q = 問.strip().rstrip('? ')
    if re.search('(?i)\\bif\\b', q):
        return 問
    for 式, 成 in _順:
        q = 式.sub(成, q)
    return q[0].upper() + q[1:] + '?'

def _問號結尾(句們: list) -> list:
    if len(句們) > 1 and (not 句們[-1].endswith('?')) and 句們[-2].endswith('?') and re.match('\\(?(?:There (?:are|is)|(?:1|One|A|An) )', 句們[-1]):
        return [*句們[:-2], re.sub('^\\((.*?)\\.?\\)\\.?$', '\\1.', 句們[-1]), 句們[-2]]
    if not 句們 or 句們[-1].endswith('?'):
        return 句們
    if re.match(f'(?:(?:If|When|After|Given that|Assuming(?: that)?) .+?, (?:then )?)?{_令}\\b', 句們[-1], re.I):
        return [*句們[:-1], 句們[-1].rstrip('. ') + '?']
    return 句們

def 照題(題):
    身們, 述們, 問 = 分開(題)
    return ' '.join([*身們, *述們, 問]) if 問 else 題
_剩幾個 = re.compile(f",? (?:leaving|which leaves) (?:[A-Za-z]+(?: [a-z]+)? with )?how many (?P<物>[a-z-]+(?: [a-z-]+){{0,3}}?)(?: (?:{字式('剩下來')}))?(?: for [a-z ]+)?(?P<做> (?:in|on|inside) [^,?]+)?\\?$")
_逗號接問 = re.compile('^(?P<說>[A-Z\\d][^?]*?)[,;] (?P<接>so |and |then )?(?P<問>(?:after [^,?]+, )?(?:(?:by )?how (?:many|much)|(?<=so )what)\\b[^?]*\\?)$')
_插著說 = re.compile('^(?P<誰>(?P<冠>An?|The) (?P<名>[a-z]+(?: [a-z]+)?)), (?:which|that|who) (?P<甲>[^,?]+?)(?: and whose (?P<乙>[^,?]+))?, (?P<問>[a-z]+ (?:what|how (?:many|much)) [^,?]+\\?)$')

def _逗號問(問: str) -> list:
    if (插 := _插著說.match(問)):
        return [f"{插['誰']} {插['甲']}.", *([f"Its {插['乙']}."] if 插['乙'] else []), f"The {插['名']} {插['問']}"]
    問 = _剩幾個.sub(lambda m: f", so how many {m['物']} are {min(用處的字('剩下來'))}{m['做'] or ''}?", 問)
    if not (m := _逗號接問.match(問)) or (not _有數(m['說']) and m['接'] != 'so ') or re.match('(?i)(?:if|when|after|once|suppose|assuming|given)\\b', m['說']):
        return [問]
    import 基本
    import 螺旋語 as 語
    行們 = 基本.讀(m['說'] + '.')
    動們, 詞位 = (語.取欄(行們, '動'), {d['號']: int(d['位']) for k in ('詞', '代') for d in 語.取欄(行們, k) if d['位']})
    主們 = [d for d in 語.取欄(行們, '角') if d['角色'] == '主']
    if not 動們:
        return [問]
    if m['接'] == 'so ' and 主們:
        return [m['說'] + '.', _句(m['問'][:-1]) + '?']
    頭 = min((詞位[d['誰']] for d in 主們 if d['誰'] in 詞位), default=99)
    那裡有 = [d for d in 語.取欄(行們, '角') if '那裡有' in (d['依據'], d['寫的'])]
    開頭 = m['說'][:頭] if not 那裡有 else ''
    好 = 那裡有 or re.fullmatch(f"(?:(?:The|An?|His|Her|Their|My|Our|{字式('每一個')}|\\d+) )?(?:[a-z]+ ){{0,2}}", 開頭, re.I)
    return [m['說'] + '.', _句(m['問'][:-1]) + '?'] if 好 else [問]

def 分開(題, 全搬=False):
    import 題文正規
    句們 = []
    for s in 題文正規.切句(題):
        句們[-1:] = [f'{句們[-1]} {s}'] if 句們 and re.search('(?:^| )(?:Mr|Mrs|Ms|Dr|Miss)\\.$', 句們[-1]) else [*句們[-1:], s]
    句們 = _問號結尾(句們)
    if len((問們 := [s for s in 句們 if s.endswith('?')])) == 1 and 句們[-1] != 問們[0]:
        句們 = [*(s for s in 句們 if s != 問們[0]), 問們[0]]
    句們, 用 = 圓周率放前面(句們)
    if not 句們 or not 句們[-1].endswith('?'):
        return (句們[:-1], 用, ''.join(句們[-1:]))
    from 概念 import 買賣句
    句們[-1] = 買賣句.想賣就當賣了(句們[-1])
    句們[-1:] = __import__('問句還原').問裡說一個多重(句們[-1])
    句們[-1:] = __import__('問句還原').問裡說多大(句們[-1], ' '.join(句們[:-1]))
    句們[-1:] = _逗號問(句們[-1])
    句們[-1] = 一起放後面(照舊一樣快(句們[-1]))
    if re.search('(?i)\\bhow old\\b[^?]*\\bwhen\\b', 句們[-1]):
        return (句們[:-1], 用, 句們[-1])
    if (趟 := _問來回(句們[-1])) and (not any(('回來' in 字的用處(w) for b in 句們[:-1] for w in re.findall('[a-z]+', b)))):
        用.append(趟[0])
        句們[-1] = 趟[1]
    if len((法 := 拆問(句們[-1], 句們[:-1], 全搬))) < 2:
        return (句們[:-1], 用, _順一順(句們[-1]))
    述們, 問 = max(法[1:], key=lambda x: len(x[0]))
    return (句們[:-1], 用 + 述們, _順一順(_句(問) + '?'))
_時候 = '(?i)\\b(?:all|total|addition|fact|\\d{4}|morning|afternoon|evening|night|noon|today|day|week|month|year|hour|minute|second|time|beginning|start|end|season|summer|winter|spring|fall|january|february|march|april|may|june|july|august|september|october|november|december|(?:mon|tues|wednes|thurs|fri|satur|sun)days?|each|every|first|last|next|order|average|general)s?\\b'
_圓周 = '(?:the value of |an approximat(?:ion|e value) (?:of|for) )?(?:pi|π)'
_圓周值 = '(\\d+/\\d+|\\d+\\.\\d+|\\d+)'
_說圓周 = re.compile(f'(?i)(?:^|,? ?\\b)(?:\\(?(?:please )?(?:use|using|take|taking|let|letting|with|if|assume(?: that)?|assuming(?: that)?|where|given that|and) )?(?:{_圓周} ?(?:=|≈|as|is|be|to be|equals?|equal to|is equal to) ?{_圓周值}|{_圓周值} (?:for|as) {_圓周})\\)?(?=[,.?!;]|$| {_問頭}\\b)')

def 圓周率放前面(全們: list) -> tuple:
    值們, 新 = (set(), [])
    for s in 全們:
        們 = list(_說圓周.finditer(s))
        值們 |= {m[1] or m[2] for m in 們}
        for m in reversed(們):
            後 = s[m.end():].lstrip(' ,;') if not s[:m.start()].strip() else s[m.end():]
            s = (s[:m.start()].rstrip(' ,;(') + 後).strip()
        if re.search('\\w', s):
            新.append(s[0].upper() + s[1:])
    if len(值們) != 1:
        return (全們, [])
    if 新 and re.match(f'(?i){_問頭}\\b', 新[-1]):
        新[-1] = 新[-1].rstrip('.?') + '?'
    return (新, [f'Use {值們.pop()} for pi.'])
_此刻 = '(?:right now|at the moment|at present|at this (?:point|time|moment)|as of (?:now|this moment|today))'

def 有幾個是那樣(題: str) -> str:
    from 基本.查 import 字式
    return re.sub(f"(?:(?<=^)|(?<=[.!?] ))What (?:is|was) the (?:total )?number of ((?:[a-z]+ )?[a-z]+) (?:that|who|which) (?=(?!(?:{字式('每一個')})\\b)[a-z]+ [^?]*\\?$)", 'How many \\1 ', 題)

def 說的是現在(題: str) -> str:
    import 拔問
    頭, 問 = (題[:i + 1], 題[i + 1:]) if (i := max((題.rfind(x) for x in ('. ', '! ', '? ')))) >= 0 else ('', 題)
    問 = re.sub(f'(?i)^( ?){_此刻},? (?=(how|what) )', '\\1', 問)
    問 = re.sub(f'(?i) {_此刻}\\?$', ' now?', 問)
    問 = re.sub('^( ?)What number of (?=[a-z])', '\\1How many ', 問)
    if (m := re.fullmatch(f"(?i)( ?)how many (.+?) are in ({'|'.join(拔問.誰的)}) (?:own )?(?:hands?|possession)(?: now)?\\?", 問)):
        他 = 拔問.誰的[m[3].lower()]
        問 = f"{m[1]}How many {m[2]} {('do' if m[3].lower() == 'their' else 'does')} {他} have now?"
    新 = 頭 + 問
    return 頭 + re.sub('^( ?)([a-z])', lambda m: m[1] + m[2].upper(), 問) if 新 != 題 else 題
_號 = '(?:#\\s?|(?:[Nn]umber|[Nn]o\\.|[Nn]um\\.) )(\\d+)\\b(?![.,:/]\\d|%)'

def 號碼寫一種(題: str) -> str:
    題 = re.sub('\\b((?:[Oo]n|[Ii]n|[Aa]t) the) (\\d{1,2})(?:st|nd|rd|th) ([a-z]+)\\b', lambda m: f'{m[1]} {數詞.第幾字[int(m[2])]} {m[3]}' if 0 < int(m[2]) < 21 and 用在編號(m[3]) else m[0], 題)
    if not re.search(_號, 題):
        return 題
    from 概念.是和有 import 個數是幾
    if any((re.search(' number(?:ed|s)? \\d', x) and 個數是幾(x) for x in __import__('題文正規').切句(題))):
        return 題
    import 基本
    是東西 = lambda w: any((語行[0] == '詞' and 語行[3] == '單' and (語行[2] not in ('不明', '數', '時間', '單位', '錢')) for x in 基本.讀(f'The {w.lower()} is here.') if (語行 := x.split('｜'))))
    新 = re.sub(f'\\b([Tt]he )?([A-Za-z]+) {_號}', lambda m: f'{m[2]} {m[3]}' if m[2].lower() not in ('the', 'a', 'an', 'is', 'was', 'same', 'and', 'or', 'of', 'to') and 是東西(m[2]) else m[0], 題)
    return re.sub(f'\\b([Tt])he {_號} ([a-z]+)\\b(?! be\\b)', lambda m: f"{(m[3].capitalize() if m[1] == 'T' else m[3])} {m[2]}" if 是東西(m[3]) else m[0], 新)
_字母 = 'BCDEFGHJKLMNPQRSTUVWYZ'

def 號碼當名字(題: str) -> str:
    if not re.search('\\b[A-Z][a-z]+ \\d{1,3}\\b', 題):
        return 題
    import 接基本行
    import 螺旋語 as 語
    import 題文正規
    號們 = {}
    for 句 in 題文正規.切句(題):
        行們 = 接基本行.基本行(句) if re.search('[A-Z][a-z]+ \\d', 句) else ()
        詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
        for d in 語.取欄(行們, '數'):
            if d['怎麼跟'] == '編號' and d['原字'].isdigit() and (w := 詞.get(d['跟'])) and (not re.match('\\d+, \\d', 句[int(d['位']):])):
                號們.setdefault((w['原字'].lower(), d['原字']), w['型別'])
    物 = {w for w, _ in 號們}
    for m in re.finditer(f"(?i)\\b({'|'.join(sorted(物)) or '(?!)'}) (\\d{{1,3}})\\b(?![.,/]\\d|%)", 題):
        號們.setdefault((m[1].lower(), m[2]), next((型 for (w, _), 型 in 號們.items() if w == m[1].lower())))
    問 = (題文正規.切句(題) or [''])[-1].lower()
    if not 號們 or 物 & {*用處的字('號碼會算的')} or '時間' in 號們.values() or any((re.search(f'\\b(?:which|what) (?:[a-z]+ )?{w}\\b|\\bhow many (?:[a-z]+ )?{w}(?:e?s)\\b', 問) for w in 物)):
        return 題
    用過, 換 = ({*re.findall('\\b[A-Z]\\b', 題)}, {})
    for 數 in sorted({n for _, n in 號們}, key=int):
        字 = next((x for k in range(len(_字母)) if (x := _字母[(int(數) + k * (2 * (int(數) // len(_字母)) + 3)) % len(_字母)]) not in 用過), '')
        if not 字:
            return 題
        換[數] = 字
        用過.add(字)
    return re.sub(f"(?i)\\b({'|'.join(sorted(物))}) (\\d{{1,3}})\\b(?![.,/]\\d|%)", lambda m: f'{m[1][0].upper()}{m[1][1:]} {換[m[2]]}' if (m[1].lower(), m[2]) in 號們 else m[0], 題)

def 只說在哪一號(題: str) -> str:
    頭們 = [*re.finditer('(?:^|(?<=[.!?] ))(In|On|At) (?:(?:the|a|an) )?((?:[a-z]+ )??[A-Za-z]+)( \\d+)?, (there (?:are|were) )?(?=[a-zA-Z]|\\d+ [a-z])', 題)]
    if len(頭們) != 1 or 頭們[0][2].lower() == 'number' or (not (用在編號(頭們[0][2]) if 頭們[0][3] else 是地方(頭們[0][2]) and (not re.search(_時候, 頭們[0][2])))):
        return 題
    m, 名 = (頭們[0], 頭們[0][2].split()[-1])
    前, 後 = (題[:m.start()], 題[m.end():])
    i = max((後.rfind(x) for x in ('. ', '! '))) + 1
    身, 問 = (後[:i], 後[i:])
    同名 = re.compile(f'(?i)\\b{名}s?\\b')
    if 同名.search(前 + 身):
        return 題
    新問 = re.sub(f"(?i) (?:in|on|at) (?:(?:the|that|this) {名}|{名}{m[3] or ' '})(?=\\?|$)", '', 問)
    if m[3] and (人們 := re.findall('\\d+ ([a-z]+s)\\b', 前 + 身)) and _是人們(人們[0]):
        新問 = re.sub(f'(?i)\\bdoes the {名}\\b', f'do the {人們[0]}', 新問)
    if m[4]:
        if 新問 == 問:
            return 題
        身, 新問 = (m[4] + 身, re.sub('\\b(are|were)( now)?\\?$', '\\1 there\\2?', 新問))
    if 同名.search(新問) or (新問 != 問 and re.search('(?i)\\b(?:in|on|at) (?:the |his |her |their |a )?(?!morning|afternoon|evening|night|noon|first|second|third|monday|tuesday|wednesday|thursday|friday|saturday|sunday|total|all\\b)[a-z]+', 前 + 身)):
        return 題
    return 前 + 身[:1].upper() + 身[1:] + 新問

def _是人們(w: str) -> bool:
    import 文法部件
    return '人' in 文法部件.型別(詞形.幹(w) or w)

@lru_cache(None)
def 是地方(名: str) -> bool:
    import 文法部件
    return '地方' in 文法部件.型別(名.lower()) and '容器' not in 文法部件.型別(名.lower())

@lru_cache(None)
def 用在編號(名: str) -> bool:
    import 基本
    import 螺旋語 as 語
    行 = 基本.讀(f'The boy is in {名.capitalize()} 4.')
    return any((d['怎麼跟'] == '編號' for d in 語.取欄(行, '數'))) and (not any((d['型別'] == '時間' for d in 語.取欄(行, '詞'))))

def 只介紹的(題: str) -> str:
    if not re.search('\\b(?:who|that|which)\\b|\\b[a-z]+ing\\b', 題):
        return 題
    from 英文讀解_合乘 import _nlp
    import 詞形
    import 題文正規
    句們 = 題文正規.切句(題)
    新們 = []
    for k, 句 in enumerate(句們[:-1]):
        文們 = [*_nlp()(句)]
        t = next((t for t in 文們 if t.dep_ in ('relcl', 'acl') and t.head.pos_ in ('NOUN', 'PROPN')), None)
        頭 = t.head if t is not None else None
        if t is None and (t := next((t for t in 文們 if t.dep_ == 'ccomp' and t.tag_ == 'VBG' and (t.head.lemma_ == 'have') and t.i and (文們[t.i - 1].dep_ == 'nsubj') and (文們[t.i - 1].head is t)), None)) is not None:
            頭 = 文們[t.i - 1]
        段 = sorted((x for x in t.subtree if x.i > 頭.i), key=lambda x: x.i) if t is not None else []
        if not 段 or 段[0].i != 頭.i + 1 or (not (段[0].lower_ in ('who', 'that', 'which') or (段[0] is t and t.tag_ == 'VBG' and (t.dep_ in ('acl', 'ccomp'))))):
            新們.append(句)
            continue
        文 = 句[段[0].idx:段[-1].idx + len(段[-1])]
        別 = ' '.join([*句們[:k], 句.replace(文, ' '), *句們[k + 1:]])
        主句 = 頭.head if 頭.head is not t else t.head
        幾個 = any((c.dep_ == 'nummod' for c in 頭.children))
        有 = 頭.dep_ in ('dobj', 'attr', 'nsubj') and 主句.lemma_ in ('have', 'be') and 幾個
        做的人 = 頭.dep_ == 'nsubj' and (not 幾個) and (主句.lemma_ != 'be')
        詞們 = {x.lemma_.lower() for x in 段 if x.pos_ in ('VERB', 'ADJ', 'ADV') or x is t}
        別詞 = re.sub('\\bneeded\\b', '', 別.lower())
        問詞 = {*re.findall('[a-z]+', 句們[-1].lower())}
        if (有 or 做的人) and (not re.search('\\bas [a-z]', 文)) and (not {x.lower_ for x in 段 if x.pos_ in ('NOUN', 'PROPN')} & 問詞) and (not re.search(_數 + f"|\\b(?:not|never|both|{字式('沒有', '沒說幾個', '只有', '全部', '其餘', '另外的', '比多少')})\\b|n't", re.sub(f"\\b{字式('每一個')} [a-z]+\\b", '', 文))) and (',' not in 文) and (not 詞們 & {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', 別詞)}) and (not re.search(f"(?i)\\b(?:{頭.lemma_}|{頭.text}) (?:who|that|which)\\b|\\b{字式('其餘', '另外的')}\\b", 別)):
            句 = re.sub(' +', ' ', 句.replace(' ' + 文, '')).replace(' ,', ',')
        新們.append(句)
    return ' '.join([*新們, *句們[-1:]]) if 新們 != 句們[:-1] else 題

def 同一個目的(題: str) -> str:
    import 詞形
    m = re.search("\\bdid (?:[A-Za-z']+,? )+?(?P<動>[a-z]+) (?P<段>to (?P<做>[a-z]+)(?: [a-z]+)*)\\?$", 題)
    if not m or 詞形.動詞原形(m['做']) != m['做']:
        return 題
    段 = ' ' + m['段']
    前們 = re.findall(f'\\b([a-z]+) (?:{_數})[\\d.,]*(?: [a-z]+){{1,3}}{re.escape(段)}\\.', 題)
    if not 前們 or any((詞形.動詞原形(w) != m['動'] for w in 前們)) or any((詞形.動詞原形(w) == w for w in re.findall('\\bto ([a-z]+)', 題.replace(段, '')))):
        return 題
    return re.sub(re.escape(段) + '(?=[.?])', '', 題)

def 為了什麼先說(題: str) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    if re.search('(?i)\\bto (?:begin|start)(?: with)?\\?$', 題):
        return 題
    目 = next((句.partition(', ')[0] for 句 in 句們[:-1] if 句.startswith(('To ', 'In order to ')) and ', ' in 句), '')
    尾 = ' ' + 目[目.lower().index('to '):].replace('To ', 'to ', 1) + '?' if 目 else '?'
    if 目 and 句們[-1].endswith(尾):
        題 = 題[:-len(尾)] + '?'
        句們 = 題文正規.切句(題)
    做 = 句們[-1].rstrip('?').split(' to ')[-1].split() if ' to ' in 句們[-1] else []
    做 = 做 if len(做) == 1 else []
    for x in [y for 句 in 句們[:-1] for y in (['To ' + 目[目.lower().index('to ') + 3:] + '.'] if 目 and 句.startswith(目) else [句])] if 做 else []:
        字 = x.rstrip('.').split()
        k = next((k for k, w in enumerate(字) if w.lower() in ('need', 'needs', 'needed', 'to') and (w == 'To' and k == 0 or (字[k + 1:k + 2] and 字[k + 1].isdigit()))), -1)
        if k >= 0 and any((字[m:m + 1] in (['to'], ['To']) and 字[m + 1:m + 2] == 做 for m in range(k, len(字)))):
            題 = 題[:題.rindex(f' to {做[0]}')] + '?'
            句們 = 題文正規.切句(題)
            break
    要 = {'need', 'needs', 'needed', 'must', 'should', 'use', 'uses'} | {'has', 'have', 'had'}
    for i, 句 in enumerate(句們[:-1]):
        前, 逗, 後 = 句.partition(', ')
        前 = 前.replace(' 1 ', ' one ', 1)
        if not 逗 or not 前.startswith(('To ', 'In order to ')) or any((c.isdigit() for c in 前)) or (not {*後.split()} & 要) or (not any((c.isdigit() for c in 後))):
            continue
        別 = {詞形.幹(w) or w for x in [*句們[:i], 後, *句們[i + 1:]] for w in x.lower().replace('?', ' ').replace('.', ' ').replace(',', ' ').split()}
        說的 = {詞形.幹(w) or w for w in 前.lower().split()[1:]} - {*用處的字('一個'), 'the', 'order', 'to', 'in', 'for', 'at', 'of', 'his', 'her', 'their', 'its'}
        後 = 後[:1].upper() + 後[1:]
        句們[i] = f"{後.rstrip('.')} {前[前.lower().index('to '):].replace('To ', 'to ', 1)}." if 說的 & 別 - {'win'} else 後
        題 = ' '.join(句們)
    return 題

def 從那天起(題: str) -> str:
    import 數詞

    def 換(m):
        k = int(re.match('\\d+', m[1])[0]) if m[1][0].isdigit() else 數詞.第幾.get(m[1].lower(), 0)
        尾 = {1: 'st', 2: 'nd', 3: 'rd'}.get(k - 1, 'th')
        return f'After the {k - 1}{尾} {m[2]}, ' if 1 < k < 12 else m[0]
    return re.sub('\\b(?:From the (\\d+(?:st|nd|rd|th)|[a-z]+) ([a-z]+) on(?:ward|wards)?|Starting (?:on|from|with) the (\\d+(?:st|nd|rd|th)|[a-z]+) ([a-z]+)), ', lambda m: 換([m[0], m[1] or m[3], m[2] or m[4]]), 題)

def 問個數(題: str) -> str:
    import 拔問
    題 = 拔問.找問(題)
    return re.sub('What is the (?:total )?number of ((?:[a-z]+ ){0,2}[a-z]+s)\\?$', 'How many \\1 are there?', 題)

def 做幾天就變(題: str) -> str:
    import 數

    def 換(m):
        k = int(m[2]) if m[2].isdigit() else next((int(d.值) for d in 數.吃數(m[2]) if str(d.值).isdigit()), 0)
        尾 = {1: 'st', 2: 'nd', 3: 'rd'}.get(k, 'th')
        return f'{m[1]} {m[3]}. After the {k}{尾} {m[3]}, {m[4]} ' if 0 < k < 13 else m[0]
    return re.sub(f"\\b({字式('一個')}|{字式('每一個')}) (?=day|week|month)(?:day|week|month) for (?:the first )?(\\w+) (day|week|month)s?\\. (?:Then|After that),? ({字式('做事的代名詞')}|[A-Z][a-z]+) ", 換, 題)

def 如果那半句(問: str) -> list:
    m = re.fullmatch('If (.+?), ((?:after |in )?how .+\\?)', 問)
    return [f'{x[0].upper()}{x[1:]}{點}' for x, 點 in ((m[1], '.'), (m[2], ''))] if m else [問]

def 快慢放後面(句: str) -> list:
    m = re.fullmatch(f"At (?P<快>(?:an? |the )?(?:(?:constant |steady )?(?:speed|rate|pace) of )?\\d[\\d.,]* ?(?:mph|kph|[a-z]+(?:/| (?:{字式('每一個', '一個')}) )[a-z]+)), (?P<身>[^,]+?)[.]", 句)
    return [(f"{m['身'][0].upper()}{m['身'][1:]} at {m['快']}.", [])] if m and (not re.search('\\b(?:if|when|while|than)\\b', m['身'])) else []
_水流的 = '\\b(?:current|stream|river|wind|water|light|sound|still|average|walking|running|swimming|cycling|reading|typing|top|maximum|max)\\b'

def _問來回(問: str):
    頭 = f"(?P<頭>How (?:far|many [a-z]+) (?:does|did|will|do) (?P<誰>[A-Z][a-z]+|{字式('做事的代名詞')}) [a-z]+)"
    到 = '(?: to (?P<地>(?:(?:the|his|her|their) )?[a-z]+))'
    m = re.fullmatch(f"{頭} (?:on|in|during|for) (?:the|one|{字式('一個', '每一個')}) round[ -]trip{到}?(?P<尾> [^?]*)?\\?", 問) or re.fullmatch(f'{頭}(?: there|{到}) and back(?P<尾> [^?]*)?\\?', 問)
    if not m:
        return None
    每 = re.search(f"(?:^| ){字式('每一個')} ({字式('一段時間')})$", m['尾'] or '') or re.search(f"(?:^| )(?:in|for|over) \\S+ (?!{字式('每一個')})({字式('一段時間')})s$", m['尾'] or '')
    if 每 and (比 := 單位換算.倍(每[1], 'day')) and (比 < 1):
        return None
    return (f"{_句(m['誰'])} {('make' if 字表()['代名詞'].get(m['誰'], {}).get('好幾個') else 'makes')} a round trip{(' to ' + m['地'] if m['地'] else '')}{(' every ' + 每[1] if 每 else '')}.", f"{m['頭']}{m['尾'] or ' in total'}?")

def 快慢說成走(句: str) -> list:
    速 = '(?:constant |steady )?speed'
    快 = f"(?P<快>\\d[\\d.,]* ?(?:mph|kph|km/h|[a-z]+(?:/| (?:{字式('每一個', '一個')}) )[a-z]+))"
    m = re.match(f'^The {速} of (?P<誰>(?:an?|the|his|her|their|one|another) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+(?: [A-Z])?) is {快}\\.$', 句) or re.match(f'^(?P<誰>(?:(?:An?|The|His|Her|Their|One|Another) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+(?: [A-Z])?)) has an? {速} of {快}\\.$', 句)
    if not m or re.search(_水流的, 句):
        return []
    return [(f"{_句(m['誰'])} travels at {m['快']}.", [])]

def 水快先說(題: str) -> str:
    import 題文正規
    from 基本 import 查
    if not 題.isascii() or not any((c.isdigit() for c in 題)):
        return 題
    流 = '|'.join(sorted(查.用處的字('會流的東西') - {'walkway', 'escalator', 'conveyor'}))
    向 = '|'.join(sorted(查.用處的字('跟著流') | 查.用處的字('對著流')))
    快 = f"\\d[\\d.]*(?:[ -]?(?:mph|kph|km/h|m/s|mi/h|ft/s)|[ -][a-z]+[ -](?:{字式('每一個')})[ -][a-z]+)"
    出, 句們 = ([], 題文正規.切句(題) or [題])
    if not any((re.search(f'(?i)\\b(?:{流})\\b', x) and any((c.isdigit() for c in x)) for x in 句們)):
        return 題
    for 句 in 句們:
        if (m := re.search(f'(?i)\\b(?P<向>{向}) an? (?P<快>{快}) (?P<流>{流})\\b', 句)):
            剩 = f"{m['向']} the {m['流']}"
        elif (m := re.search(f'(?i) (?:at|with) an? (?P<流>{流}) speed of (?P<快>{快})', 句)):
            剩 = ''
        elif (m := re.search(f'(?i) (?:has|have|had|meets?|met|faces?|faced) an? (?P<快>{快}) (?P<流>{流})(?=[.]$)', 句)):
            出.append(f"The {m['流']} is {_照平常寫快慢(m['快'])}.")
            continue
        else:
            出.append(句)
            continue
        出.append(f"The {m['流']} is {_照平常寫快慢(m['快'])}.")
        頭, 尾 = (句[:m.start()], 句[m.end():])
        出.append(f'{尾[2].upper()}{尾[3:-1]} {剩.lower()}{句[-1]}' if not 頭 and 尾.startswith(', ') else f'{頭}{剩}{尾}')
    return ' '.join(出)

def _照平常寫快慢(快: str) -> str:
    塊 = 快.split('-')
    return f'{塊[0]} {塊[1]}s {塊[2]} {塊[3]}' if len(塊) == 4 else 快

def 水裡多快說成走(句: str) -> list:
    from 基本 import 查
    from 概念.行成事實_水流 import 拿開
    開 = 拿開(句)
    短, 怎麼走 = (開[0], ' ' + ' '.join((句[起:迄] for 起, 迄, _ in 開[1]))) if 開 else (句, '')
    m = re.fullmatch('The speed of (?P<誰>(?:an?|the|his|her|their) [a-z]+) is (?P<快>\\d.*)\\.', 短) or re.fullmatch("(?P<誰>(?:The|An?|His|Her|Their) [a-z]+)'s speed is (?P<快>\\d.*)\\.", 短)
    if not m:
        return []
    誰 = m['誰'][0].upper() + m['誰'][1:]
    if 誰.split()[-1] in 查.用處的字('會流的東西'):
        return [] if 怎麼走 else [(f"{誰} is {m['快']}.", [])]
    return [(f"{誰} travels at {m['快']}{怎麼走}.", [])] if 怎麼走 else []

def 休息說成停(句: str) -> list:
    from 事實_做量 import _是一趟
    from 概念.一趟 import _是停
    停 = '(?:[a-z]+ )?(?:STOP)'.replace('STOP', '|'.join(sorted({w for w in re.findall('[a-z]+', 句) if _是停(w, 'n') or _是停(w, 'v')})) or '(?!)')
    if re.search(f'\\b{停}', 句) and (後 := re.match('^After (?:work|that|this),? (.+)$', 句)):
        return [(f'Then {後[1]}', [])]
    久 = 'an? (?P<數>\\d+|half|one|two|three)[ -](?P<單>hour|minute)s? ' + 停 + '|an? ' + 停 + ' (?:for|of|lasting) (?P<數二>\\d+|an|one|two|three) (?P<單二>hour|minute)s?'
    if (m := re.fullmatch(f'(?i:an?|the) (?P<誰>[a-z]+) (?P<趟>[a-z]+) from (?P<起>\\d\\S*(?: ?[AaPp]\\.?[Mm]\\.?)?) to (?P<止>\\d\\S*(?: ?[AaPp]\\.?[Mm]\\.?)?) (?:includes|included) an? (?P<數>\\d+)[ -](?P<單>hour|minute) {停}\\.', 句)) and _是一趟(m['趟']):
        return [(f"The {m['誰']} leaves at {m['起']} and arrives at {m['止']}.", []), (f"The {m['誰']} stops for {m['數']} {m['單']}{('' if m['數'] == '1' else 's')}.", [])]
    if (m := re.search(f'\\b(?P<動>makes|made|takes|took) an? {停} (?:that|which) (?:lasts|lasted|takes|took) (?P<數>\\d+) (?P<單>hour|minute)(?P<複>s?)', 句)):
        return [(f"{句[:m.start()]}{('stops' if m['動'].endswith('s') else 'stopped')} for {m['數']} {m['單']}{m['複']}{句[m.end():]}", [])]
    if (m := re.fullmatch(f"(?P<誰>[A-Z][a-z]+|{字式('做事的代名詞')}|(?i:the|{字式('一個')}) [a-z]+) (?:takes?|took|has|have|had) (?P<每>an?|some|one) {停}(?: (?:for lunch|at noon))?\\.", 句)):
        return [(f"{_句(m['誰'])} {('rested' if ' took ' in 句 or ' had ' in 句 else 'rests')}.", [])]
    m = re.match(f"^(?P<前>(?P<誰>[A-Z][a-z]+|{字式('做事的代名詞')}|(?i:the|{字式('一個')}) [a-z]+)(?: [^,]*? from \\d[^,]*? to \\d[^, ]*(?: [ap]\\.?m\\.?)?(?:,? (?:and|but) (?:takes|took|has|had)|,? (?:with|including))| (?:takes?|took|has|have|had|gets?|got))) (?:{久})(?P<尾>(?: for lunch| at noon)?)\\.$", 句)
    if not m or m['數'] == 'half' or re.search('(?i)\\b(?:paid|unpaid)\\b', 句):
        return []
    數, 單 = (m['數'] or m['數二'], m['單'] or m['單二'])
    數 = '1' if 數 in ('one', 'an') else 數
    停句 = f"{_句(m['誰'])} rests for {數} {單}{('' if 數 == '1' else 's')}."
    頭 = re.sub(',? (?:(?:and|but) (?:takes|took|has|had)|with|including)$', '', m['前'])
    return [(f'{頭}.', []), (停句, [])] if ' from ' in m['前'] else [(停句, [])]

def 上班到下班(句: str) -> list:
    import 詞形
    鐘 = '\\d{1,2}(?::\\d\\d)?(?: ?[ap]\\.?m\\b\\.?)?|noon|midnight'
    m = re.match(f"^(?P<誰>[A-Z][a-z]+|{字式('做事的代名詞')}|(?i:the|{字式('一個')}) [a-z]+) (?P<始>starts?|started|begins?|began) (?:to )?(?P<做>[a-z]+) at (?P<起>{鐘})(?:,? and|,? then|\\.) (?:then )?(?P<止動>[a-z]+)(?: (?:work|working|(?P=做)|it))? at (?P<止>{鐘})(?P<尾>(?: (?:{字式('每一個')}) day)?)\\.?$", 句)
    原 = m and (詞形.動詞原形(m['做']) or m['做'])
    if not m or not {'finish', 'end', 'stop', 'quit'} & {詞形.動詞原形(m['止動']) or m['止動']} or (not (變 := 詞形.動詞變化(原))):
        return []
    動 = 變['過'] if m['始'] in ('started', 'began') else 變['三'] if m['始'].endswith('s') else 原
    return [(f"{m['誰']} {動} from {m['起']} to {m['止']}{m['尾']}{('' if (m['止'] + m['尾']).endswith('.') else '.')}", [])]

def 兩段時間(句: str) -> list:
    import 拆兩句
    鐘 = '\\d{1,2}(?::\\d\\d)?(?: ?[ap]\\.?m\\.?)?'
    段 = f'from {鐘} (?:to|until|till) {鐘}'
    m = re.match(f'^(?P<前>[^,\\d]+?)(?P<又> again)? (?P<段們>{段}(?:(?:,? and |, )(?:then )?(?:again )?{段})*)(?P<再> again)?\\.?$', 句)
    if not m:
        r段 = 'for \\d+(?:\\.\\d+)? [a-z]+ at \\d+(?:\\.\\d+)? [a-z]+ per [a-z]+'
        mr = re.match(f'^(?P<前>[^,\\d]+?) (?P<段們>{r段}(?:(?:,? and then |, then | and then |, and ){r段})+)(?:\\.)?$', 句)
        if not mr:
            return []
        們r = [(mr.start('段們') + x.start(), mr.start('段們') + x.end()) for x in re.finditer(r段, mr['段們'])]
        if len(們r) < 2:
            return []
        return 拆兩句.寫(句, *([mr.span('前'), ' ', 位] for 位 in 們r))
    們 = [(m.start('段們') + x.start(), m.start('段們') + x.end()) for x in re.finditer(段, m['段們'])]
    if len(們) < 2 and (not m['又']) and (not m['再']):
        return []
    return 拆兩句.寫(句, *([m.span('前'), ' ', 位] for 位 in 們))

def 從幾點到幾點(句: str) -> list:
    import 拆兩句
    鐘 = '(?:\\d{1,2}(?::\\d\\d)?(?: ?[ap]\\.?m\\.?)?(?![\\w:])|noon|midnight)'
    m = re.search(f' (?:between (?P<甲>{鐘}) and (?P<乙>{鐘})|from (?P<丙>{鐘}) (?P<連>to|until|till) (?P<丁>{鐘}))(?=[ ,.])', 句)
    if not m or '?' in 句:
        return []
    頭, 尾 = ('甲', '乙') if m['甲'] else ('丙', '丁')
    換 = lambda k: {'noon': '12 p.m.', 'midnight': '12 a.m.'}.get(m[k]) or m.span(k)
    if not re.search(':|m', m[頭] + m[尾]):
        return []
    if m['連'] == 'to' and 換(頭) == m.span(頭) and (換(尾) == m.span(尾)):
        if re.match('(?i)^(?:During|While|Over|Throughout) [^,\\d]+? from ', 句) and (逗 := re.match('\\.?, ', 句[m.end():])):
            後 = 句[m.end() + 逗.end():-1].rstrip('.')
            if 後 and re.search('\\d', 後) and (not re.search(':|\\b[ap]\\.?m\\.?\\b', 後, re.I)) and (not re.search('(?i)\\b(?:resting|stopping|pausing|waiting|break)\\b', 句[:m.start()])):
                起字, 止字 = (換(頭), 換(尾))
                頭句 = 後[:1].upper() + 後[1:]
                結 = '' if isinstance(止字, tuple) and 句[止字[1] - 1] == '.' or (isinstance(止字, str) and 止字.endswith('.')) else '.'
                return 拆兩句.寫(句, [頭句, ' from ', 起字, ' to ', 止字, 結])
        return []
    段 = 拆兩句.寫(句, [(0, m.start()), ' from ', 換(頭), ' to ', 換(尾), (m.end(), len(句))])
    if 段 and re.match('(?i)^(?:During|While|Over|Throughout) [^,\\d]+? from ', 句) and (逗 := re.match('\\.?, ', 句[m.end():])):
        後 = 句[m.end() + 逗.end():-1].rstrip('.')
        if 後 and re.search('\\d', 後) and (not re.search(':|\\b[ap]\\.?m\\.?\\b', 後, re.I)) and (not re.search('(?i)\\b(?:resting|stopping|pausing|waiting|break)\\b', 句[:m.start()])):
            起字, 止字 = (換(頭), 換(尾))
            頭句 = 後[:1].upper() + 後[1:]
            結 = '' if isinstance(止字, tuple) and 句[止字[1] - 1] == '.' or (isinstance(止字, str) and 止字.endswith('.')) else '.'
            return 拆兩句.寫(句, [頭句, ' from ', 起字, ' to ', 止字, 結])
    return 段
_換成每 = 'every'

def 接下來每一段(句: str) -> list:
    import 拆兩句
    m = re.search(f"(?i)(?:^|(?<= ))(?:in|on|during|for|over) {字式('每一個')}(?: one)? of the (?=[a-z\\d ]+)", 句)
    字們 = [(x[0], x.start(), x.end()) for x in re.finditer('[A-Za-z]+|\\d+', 句[m.end():])][:3] if m else []
    if 字們 and {'接著那段', '其餘'} & 字的用處(字們[0][0].lower()):
        接著, 字們 = (True, 字們[1:])
    else:
        接著 = False
    if len(字們) < 2 or 句.endswith('?') or (一 := 詞形.幹(字們[1][0])) not in 用處的字('一段時間') or (字們[0][0] == 字們[1][0]):
        return []
    久 = (m.end() + 字們[0][1], m.end() + 字們[1][2])
    餘 = 句[:m.start()] + 句[久[1]:]
    if not re.search('\\d', 餘) or any(({'每一個', '不'} & 字的用處(w) or w in ('not', 'never') for w in re.findall('[a-z]+', 餘.lower()))) or 句[久[1]:久[1] + 1] not in (' ', ',', '.'):
        return []
    頭 = []
    斷 = 句.find(';') if ';' in 句 else m.start() - 6 if 句[:m.start()].endswith(', and ') else -1
    if 0 < 斷 < m.start():
        頭 = [[(0, 斷)]]
    始 = m.start() if 頭 and 句[斷] == ',' else 斷 + 1 if 頭 else 0
    if re.search('\\d.* and .*\\d', 句[始:m.start()] + 句[久[1]:]):
        return []
    每 = f"{_換成每} {一} for {('the next ' if 接著 else '')}"
    if 句[始:m.start()].strip():
        return 拆兩句.寫(句, *頭, [(始, m.start()), 每, 久, (久[1], len(句))])
    起 = 久[1] + len(句[久[1]:]) - len(句[久[1]:].lstrip(' ,'))
    return 拆兩句.寫(句, *頭, [(起, len(句) - 1), ' ' + 每, 久, '.'])

def 住多遠(句: str) -> list:
    import 文法部件
    m = re.match(f"^(?P<誰>[A-Z][a-z]+|{字式('做事的代名詞')}|(?i:the|{字式('一個')}) [a-z]+) live[sd]? (?P<多>\\d[\\d./]*|[a-z]+) (?P<單>[a-z]+)(?: away)? from (?:(?:the|his|her|their|an?) )?(?P<地>[a-z]+(?: [a-z]+)?)\\.$", 句)
    if not m:
        return []
    單 = 單位換算.單位(m['單'])
    if not (單 and 單.dim.startswith('長度') or '街上量路的' in 字的用處(m['單'].removesuffix('s'))) or ({'人', '一群人', '動物'} & {*文法部件.型別(m['地'].split()[-1])} and m['地'] != 'school'):
        return []
    的 = 登記表()['他的'].get(m['誰'].lower())
    家 = f'{的} house' if 的 else f"{(m['誰'][0].lower() + m['誰'][1:] if ' ' in m['誰'] else m['誰'])}'s house"
    return [(f"The {m['地']} is {m['多']} {m['單']} from {家}.", [])]

def 來回各寫(句: str) -> list:
    每 = f"{字式('每一個')} {字式('一段時間', '一天裡的時段')}"
    m = re.match(f"^(?:(?P<頭>(?i:{每})),? )?(?P<誰>[A-Z][a-z]+|{字式('做事的代名詞')}|(?i:the|{字式('一個')}) [a-z]+) (?P<動>[a-z]+) (?P<去>\\S+ (?:{_長}|miles?|blocks?) (?:to|from) [^,.]+?),? and (?:then )?(?P<回>\\S+ (?:{_長}|miles?|blocks?) (?:back(?: home)?|home))(?: (?P<尾>{每}))?\\.$", 句)
    if not m or (m['頭'] and m['尾']):
        return []
    尾 = f" {(m['頭'] or m['尾']).lower()}" if m['頭'] or m['尾'] else ''
    return [(f"{_句(m['誰'])} {m['動']} {m[段]}{尾}.", []) for 段 in ('去', '回')]

def 每天放後面(句: str) -> list:
    m = re.match(f"^(?P<每>(?i:{字式('每一個')})) (?P<段>{字式('一段時間', '一天裡的時段')}),? (?P<身>[A-Z][a-z]+ [a-z]+|(?:{字式('做事的代名詞')}|the [a-z]+) [a-z]+)(?P<尾>(?: [a-z]+)? for \\S+ (?:minutes?|hours?))\\.$", 句)
    return [(f"{_句(m['身'])}{m['尾']} {m['每'].lower()} {m['段']}.", [])] if m else []

def 一起放後面(問: str) -> str:
    問 = re.sub('\\b(it take) both(?: of them| [a-z]+s)?(?: working)?(?: together)? (to .+?)(?: together)?\\?$', '\\1 them \\2 together?', 問)
    若 = f"(?:if|when) (?:{字式('做事的代名詞')}|both|{_主} and {_主}) (?:both |all )?work together(?: at (?:these|those|the same) (?:rates?|speeds?))?"
    m = re.match(f'^(?:(?i:{若}|working together|together)),? (?P<問>{_問頭}\\b.+)\\?$', 問) or re.match(f'^(?P<問>{_大問頭}\\b.+?),? {若}\\?$', 問)
    if not m:
        return 問
    新 = _句(m['問'])
    return (新 if re.search('\\btogether\\b', 新) else re.sub('(?: in \\S+ [a-z]+)?$', lambda x: ' together' + x[0], 新, count=1)) + '?'

def 照舊一樣快(問: str) -> str:
    import 同速延續
    新 = 同速延續.換(問)
    新 = re.sub(f"(?i)^(?:if|assuming) (?:{字式('做事的代名詞')}|the [a-z]+|[A-Z][a-z]+) (?:keeps?|maintains?|continues) (?:up )?{同速延續._率}, ", '', 新)
    新 = re.sub(f'(?i),? at {同速延續._率}\\?$', '?', 新)
    新 = re.sub('\\bin the next (?=\\d)', 'in ', 新) if 新 != 問 else 新
    return 新[:1].upper() + 新[1:]

def 地方放後面(句: str) -> list:
    m = re.fullmatch('(?P<介>In|At|On|Inside) (?P<地>[^,.]{2,45}?),? (?P<身>(?:there (?:are|were|is|was)|(?:' + 字式('每一個') + ')\\b) [^.]+?)[.]', 句)
    if not m or (not m['身'].startswith('there') and '時間' in __import__('文法部件').型別(m['身'].split()[1])) or (re.search('\\d', m['地']) and (not m['身'].startswith('there'))) or {*m['地'].lower().split()} & 用處的字('每一個') or re.search(_時候, m['地']) or re.search('\\b(?:in|at|on|inside|from|which|who|where|that|how|when|than|as)\\b', m['身']) or re.search('\\b(?:where|which|who|there)\\b', m['地']):
        return []
    return [(f"{m['身'][0].upper()}{m['身'][1:]} {m['介'].lower()} {m['地']}.", [])]

def 代回(題):
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) != 2 or not (m := re.match('(They|It|He|She) ', 句們[0])):
        return 題
    s = re.search(f'\\b(?:are|is|do|does|did|will|can|was|were) (?P<誰>{_主})(?= [a-z]|\\?)', 句們[1])
    if not s or s['誰'].lower() in _代:
        return 題
    return f"{_句(s['誰'] + 句們[0][len(m[1]):])}. {句們[1][:s.start('誰')]}{m[1].lower()}{句們[1][s.end('誰'):]}"

def _自測():
    壞 = 0
    for 題, 期 in (('How much does Ann spend in a week if she buys 1 milk every day?', 'Ann buys 1 milk every day. How much does Ann spend in a week?'), ('If two trains leave the same station at 80 km/h and 65 km/h, how far apart are they after 3 hours?', 'Two trains leave the same station at 80 km/h and 65 km/h. How far apart are they after 3 hours?'), ('What is the average speed of a cyclist who travels 48 km in 3 hours?', 'A cyclist travels 48 km in 3 hours. What is the average speed of the cyclist?'), ('How far apart are two cyclists after 2 hours if they leave the same point at 11 km/h and 8 km/h?', 'Two cyclists leave the same point at 11 km/h and 8 km/h. How far apart are they after 2 hours?'), ('A jug holds 15 liters. How many liters are left after 3 cups are filled with 2 liters each?', 'A jug holds 15 liters. 3 cups are filled with 2 liters each. How many liters are left?'), ('What is the area of a square with a perimeter of 24 cm?', 'A square has a perimeter of 24 cm. What is the area of the square?'), ('What is the height of a box with a volume of 120 cubic centimeters and a base area of 20 square centimeters?', 'A box has a volume of 120 cubic centimeters and a base area of 20 square centimeters. What is the height of the box?'), ('How much water can a tank measuring 5 cm by 4 cm by 3 cm hold?', 'A tank measures 5 cm by 4 cm by 3 cm. How much water can the tank hold?'), ('What is the actual length in kilometers of a road that is 5 cm long on the map?', 'A road is 5 cm long on the map. What is the actual length in kilometers of the road?'), ('A tank is 40 cm long. If it contains 8 liters of water, how deep is the water?', 'A tank is 40 cm long. It contains 8 liters of water. How deep is the water?'), ('How deep is the water in a tank with a base area of 1000 square centimeters if it contains 8 liters of water?', 'A tank has a base area of 1000 square centimeters. It contains 8 liters of water. How deep is the water in the tank?'), ('How much space does a box take up if it is 16 cm long, 8 cm wide and 6 cm high?', 'A box is 16 cm long, 8 cm wide and 6 cm high. How much space does it take up?'), ('How much water does a fish tank hold if it is 10 cm long, 4 cm wide and 5 cm high?', 'A fish tank is 10 cm long, 4 cm wide and 5 cm high. How much water does it hold?'), ('A sheet is 20 cm long and 10 cm wide. How many 2 cm by 2 cm squares can be cut from it?', 'A sheet is 20 cm long and 10 cm wide. It is cut into 2 cm by 2 cm squares. How many squares are there?'), ('A board is 12 cm long and 6 cm wide. How many 3 cm by 2 cm rectangles can Tom cut from the board?', 'A board is 12 cm long and 6 cm wide. The board is cut into 3 cm by 2 cm rectangles. How many rectangles are there?'), ('Anya has 4 times as many erasers as Andrea. If Andrea has 4 erasers, how many erasers does Anya have?', 'Anya has 4 times as many erasers as Andrea. Andrea has 4 erasers. How many erasers does Anya have?'), ('Amy is 5 years older than Ben. If Ben is 25, how old is Amy?', 'Amy is 5 years older than Ben. Ben is 25 years old. How old is Amy?'), ('The sea has 9 fish. If there are 5 dolphins in the sea, calculate the total number of dolphins in the sea.', 'The sea has 9 fish. There are 5 dolphins in the sea. Calculate the total number of dolphins in the sea?'), ('Tom has 9 pens. After Tom sells 3 pens, how many pens does Tom have?', 'Tom has 9 pens. Tom sells 3 pens. How many pens does Tom have?'), ('Tom has 9 pens. After selling 3 pens, how many pens does Tom have?', 'Tom has 9 pens. Tom sells 3 pens. How many pens does Tom have?'), ('The doves laid 3 eggs. Calculate the total number of doves Gia has now.', 'The doves laid 3 eggs. Calculate the total number of doves Gia has now?'), ('A ruler is 9 inches long. How long is it in centimeters? (There are 2.5 centimeters per inch.)', 'A ruler is 9 inches long. There are 2.5 centimeters per inch. How long is it in centimeters?'), ('Mr. Lee has 8 pens. In total, how many pens did Mr. Lee buy?', 'Mr. Lee has 8 pens. How many pens did Mr. Lee buy in total?'), ('Ann saves 5 cents a day. How much does Ann save in 9 days, in dollars?', None), ('Tom has 9 pens. In 5 days, how many miles per day does he run?', None), ('They drink. How many cups do the three of them eat in all?', 'They drink. How many cups do they eat in all?'), ('Bo spent 9 dollars. How much did Bo spend in total for the two weeks?', 'Bo spent 9 dollars. How much did Bo spend in total?'), ('Bo has 9 pens. How many more pens does Bo have than Al and Cy combined?', None), ('Ann has 10 pens. Tom gave Ben 3 pens. How many pens does Ann have after Ann gave Ben 3 pens?', 'Ann has 10 pens. Tom gave Ben 3 pens. Ann gave Ben 3 pens. How many pens does Ann have?'), ('Ann has 10 pens. Ann gave Cy 3 pens. How many pens does Ann have after Ann gave Ben 3 pens?', 'Ann has 10 pens. Ann gave Cy 3 pens. Ann gave Ben 3 pens. How many pens does Ann have?'), ('Tom has 12 apples. How many apples would he have if he had 3 more?', None), ('Tom has 12 apples. If he had 3 fewer apples, how many apples would he have?', None), ('Tom has 12 apples. How many apples would he have if he lost 5 of them?', 'Tom has 12 apples. He lost 5 of them. How many apples would he have?'), ('They share 9 hats. Calculate the number of hats each gets.', 'They share 9 hats. Calculate the number of hats each gets?'), ('Ann has 10 pens. Tom has 6 pens. How many pens does Ann have after he gave Ben 3 pens?', 'Ann has 10 pens. Tom has 6 pens. He gave Ben 3 pens. How many pens does Ann have?'), ('Ann has 10 pens. Tom has 6 pens. How many pens does Tom have after she gives him 3 pens?', 'Ann has 10 pens. Tom has 6 pens. She gives him 3 pens. How many pens does Tom have?'), ('Ann has 10 pens. Tom gave Al 3 pens. How many pens does Ann have after she gave Ben 3 pens?', 'Ann has 10 pens. Tom gave Al 3 pens. She gave Ben 3 pens. How many pens does Ann have?'), ('A sheet is 20 cm long. How many red squares can be cut from it?', None), ('A rope is 30 m long. How many 5 m ropes does Tom have?', None), ('Ben has 30 stickers. Ben gave 6 stickers to Amy. How many stickers did Ben have after he gave 6 stickers to Amy?', None), ('Tom has 10 apples. Tom gives 3 apples to Sam. If Tom gives 3 apples to Sam, how many apples does Tom have?', None), ('20 ducks fly away. 30 percent are stolen. How many ducks remain after the three nights?', None), ('How far apart are they two hours after the second starts?', None), ('How many apples are left after 3 days?', None), ('How old is Ben if Ben is older?', None), ('How long until they are 6 km apart if they start together?', None), ('Tom has 5 pens. How many pens does Tom have?', None), ('How many boxes with lids does Tom have?', None)):
        if 照題(題) != (期 or 題):
            壞 += 1
            print('壞', 題, '→', 照題(題))
    print('描述搬到前面 自測 48 題，壞', 壞)
    return 壞
if __name__ == '__main__':
    raise SystemExit(bool(_自測()))

def 沒做的幾成(題: str) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    問 = 句們[-1].rstrip('? ').split()
    問 = 問[:-1] if 問[-1:] == ['yet'] else 問
    if [w.lower() for w in 問[:3]] not in (['what', 'fraction', 'of'], ['what', 'part', 'of'], ['what', 'percent', 'of']) or 'not' not in 問 or len(問) < 6:
        return 題
    k = 問.index('not')
    助 = next((i for i in range(3, k) if 問[i] in ('is', 'was', 'are', 'were', 'has', 'have', 'had', 'did')), 0)
    做 = 詞形.動詞原形(問[-1].lower())
    if not 助 or not 做 or len(問) - k > 3 or (len(問) - k == 3 and 問[k + 1] not in ('been', 'yet')):
        return 題
    說的 = [句 for 句 in 句們[:-1] if '/' in 句 or '%' in 句 or 'percent' in 句 or {'half', 'third', 'quarter', 'thirds', 'quarters'} & {*句.rstrip('.').split()}]
    動 = lambda 句: {詞形.動詞原形(w.lower()) for w in 句.replace('.', ' ').replace(',', ' ').split()}
    if not 說的 or any((c.isdigit() for 句 in 句們[:-1] if 句 not in 說的 for c in 句)) or (not all((做 in 動(句) for 句 in 說的))) or any((' not ' in 句 or (' and ' in 句 and 句.count(問[-1]) < 1) for 句 in 說的)):
        return 題
    是 = 'is' if 問[助] in ('is', 'has', 'did', 'was') else 'are'
    return ' '.join([*句們[:-1], ' '.join([*問[:助], 是, 'left?'])])

def 沒有那一種(題: str) -> str:
    import 題文正規
    from 常識 import 結果
    句們 = 題文正規.切句(題)
    for i, 句 in enumerate(句們[:-1]):
        頭, 沒, 尾 = 句.rstrip('.').rpartition(' with no ')
        if 沒 and 結果.哪一種名詞(尾) and any((c.isdigit() for c in 頭)):
            句們[i] = 頭.rstrip(',') + '.'
    return ' '.join(句們) if 句們 != 題文正規.切句(題) else 題

def 隊名說短(題: str) -> str:
    import 文法部件
    字 = 題.split(' ')
    for i in range(1, len(字) - 2):
        名 = 字[i]
        if 字[i - 1].lower() != 'the' or not 名[:1].isupper() or (not 名.endswith('s')) or (not 名.isalpha()):
            continue
        k = next((k for k in (i + 1, i + 2) if 字[k:k + 1] and 字[k].islower() and all((w.islower() and w.isalpha() for w in 字[i + 1:k + 1])) and ('一群人' in 文法部件.型別(字[k])) and (字[k] in ('team', 'squad', 'club'))), 0)
        if k and (not any((w.strip('.,?') == 字[k] for w in 字[k + 1:]))):
            尾 = 字[k + 1:]
            if 尾 and (原 := 詞形.動詞原形(尾[0])) and (尾[0] == (詞形.動詞變化(原) or {}).get('三')):
                尾[0] = 原
            return ' '.join([*字[:i + 1], *尾])
    return 題

def 現在就是現在(題: str) -> str:
    時 = '|'.join(單位換算.時間單位())
    題 = re.sub(f'\\b(for|over|during|across) (?:a|an|one|the) (\\d+)-({時}) (?:week|workweek|school week|month|year|trip|course|shift|class|session|period|camp|tour|sale|festival|project|event|semester|term|season)\\b', '\\1 \\2 \\3s', 題, flags=re.I)
    return 題.replace('Right now, ', 'Now ').replace('Right now ', 'Now ')
