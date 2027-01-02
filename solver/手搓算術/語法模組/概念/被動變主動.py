# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 文法還原
import 文法部件
import 單位換算
import 詞形
import 詞形通用
import 題文正規
_主格 = {'him': 'he', 'her': 'she', 'them': 'they', 'me': 'I', 'us': 'we', 'you': 'you', 'it': 'it'}
_受格 = {'he': 'him', 'she': 'her', 'they': 'them', 'we': 'us', 'i': 'me', 'it': 'it', 'you': 'you'}
_是 = '(?P<是>will have been|is|are|was|were|will be|can be|(?:has|have|had) been|(?:has|have) already been)'
_副 = '(?P<副>(?: (?:now|still|then|also|already|currently|only|all|together|each))*)'
_時 = '|'.join(單位換算.時間單位())
_停字 = frozenset('in on at for to into onto each every now from through per than with during after before and or over when while altogether together as of already today yesterday until if but so that who which left still then by is are was were per instead daily weekly alone only because equal equivalent'.split())
_不是人 = frozenset('factor third half quarter end margin total way means number amount rate hand foot car plane dozen pair percent door window wall side'.split())
_曆 = frozenset('Monday Tuesday Wednesday Thursday Friday Saturday Sunday January February March April May June July August September October November December Christmas'.split())
_算的 = frozenset('multiply divide increase decrease raise reduce follow precede separate represent exceed replace surround mark drop grow shrink change differ lower cut line park sit stand name go join supplement'.split())
_就是有 = frozenset('have own possess'.split())
_冠 = frozenset('the all a an each every one another both his her their its'.split())

def _by誰(尾: str):
    詞 = 尾.split(' ')
    淨 = [w.rstrip('.,;?') for w in 詞]

    def 收(n: int, 誰: str, 複: bool):
        點 = 詞[n - 1][len(淨[n - 1]):]
        return (誰, 點 + ('' if n == len(詞) else ' ' + ' '.join(詞[n:])), 複)
    頭 = 淨[0]
    if 頭 in _主格 and (len(詞) == 1 or 詞[0] != 頭 or 淨[1] in _停字 or (頭 != 'her')):
        return 收(1, _主格[頭], 頭 in ('them', 'me', 'us', 'you'))
    if (們 := re.match('[A-Z][a-z]+(?:, [A-Z][a-z]+)+,? and [A-Z][a-z]+\\b', 尾)):
        return 收(們[0].count(' ') + 1, 們[0], True)
    if re.fullmatch('[A-Z][a-z]+', 頭) and 頭 not in _曆:
        n = 2 if len(詞) > 1 and 詞[0] == 頭 and re.fullmatch('[A-Z][a-z]*', 淨[1]) else 1
        if n < len(詞) and 詞[n - 1] == 淨[n - 1] and (淨[n] == 'and') and re.fullmatch('[A-Z][a-z]+', 淨[n + 1] if n + 1 < len(詞) else ''):
            return 收(n + 2, ' '.join(淨[:n + 2]), True)
        if n + 2 < len(詞) and 詞[n - 1] == 淨[n - 1] and (淨[n] == 'and') and (淨[n + 1] in ('his', 'her', 'the')) and 淨[n + 2].isalpha():
            return 收(n + 3, ' '.join(淨[:n + 3]), True)
        return 收(n, ' '.join(淨[:n]), False)
    幾 = re.fullmatch('\\d+|two|three|four|five|six|seven|eight|nine|ten', 頭)
    if 頭 not in _冠 and (not 幾):
        return None
    n = 2 if 頭 in ('the', 'all', 'both') and len(詞) > 2 and re.fullmatch('\\d+|the|of', 淨[1]) else 1
    n += n == 2 and 淨[1] == 'of' and (len(詞) > 3) and (淨[2] in ('the', 'them'))
    始 = n
    while n < len(詞) and n < 始 + 3 and 淨[n].isalpha() and 淨[n].islower() and (淨[n] not in _停字):
        n += 1
        if 詞[n - 1] != 淨[n - 1]:
            break
    末 = 淨[n - 1]
    單 = 詞形.幹(末) or 末
    if n == 始 or 單 in _不是人 or '時間' in 文法部件.型別(單) or 單位換算.單位(末) or 末.endswith('ing'):
        return None
    if n + 2 <= len(詞) and 詞[n - 1] == 末 and (淨[n] == 'of') and re.fullmatch('[A-Z][a-z]*|\\$\\d[\\d,]*', 淨[n + 1]):
        n += 3 if n + 2 < len(詞) and 詞[n + 1] == 淨[n + 1] and re.fullmatch('[A-Z]', 淨[n + 2]) else 2
    if 幾 and n + 2 < len(詞) and (詞[n - 1] == 末) and (淨[n] == 'and') and 淨[n + 1].isdigit() and 淨[n + 2].isalpha():
        n += 3
    複 = bool(幾) or 頭 in ('both', 'all') or (單 != 末 and 頭 not in ('a', 'an', 'each', 'every', 'one', 'another'))
    if 幾:
        if not {'人', '動物'} & set(文法部件.型別(單)) and 單 != 'machine':
            return None
    return 收(n, ' '.join(淨[:n]), 複)

def _是代(誰: str) -> bool:
    return 誰 in _主格.values()

def _做什麼(分詞: str, 誰: str) -> str:
    原 = 詞形.動詞原形(分詞) or ''
    if not 原 or 原 in _算的 or (分詞 not in (詞形通用.生(原, 'v', '過去分詞'), 'had', 'gotten') and (not 分詞.endswith('ed'))):
        return ''
    是人 = _是代(誰) and 誰 != 'it' or (誰[:1].isupper() and (not re.search(' [A-Z]$', 誰)))
    return 'have' if 原 in _就是有 or (是人 and 原 in ('hold', 'keep')) else 原

def _三(原: str) -> str:
    return 'has' if 原 == 'have' else 詞形通用.生(原, 'v', '現在三單')

def _變(原: str, 是: str, 複: bool) -> str:
    if 是 == 'will have been':
        return f"will have {詞形通用.生(原, 'v', '過去分詞')}"
    if 是 in ('will be', 'can be'):
        return f'{是[:-3]} {原}'
    if 是.endswith('been'):
        分 = 詞形通用.生(原, 'v', '過去分詞')
        return f"{('had' if 是.startswith('had') else 'have' if 複 else 'has')} {('already ' if 'already' in 是 else '')}{分}"
    if 是 in ('was', 'were'):
        return 詞形通用.生(原, 'v', '過去')
    return 原 if 複 else _三(原)

def _東西(物: str) -> str:
    物 = re.sub("\\b(than [A-Z][a-z]+)['’]s$", '\\1', 物)
    頭, *尾 = 物.split(' ')
    if not 尾 and 頭.lower() in _受格:
        return _受格[頭.lower()]
    import 句子成分
    return 物 if 句子成分.是人名(re.sub("['’]s$", '', 頭)) and (not 尾 or 頭[-2:] in ("'s", '’s') or (尾[0] == 'and' and re.match('[A-Z]', 尾[-1]))) or re.match('[A-Z][a-z]+ [A-Z]\\b', 物) else 物[:1].lower() + 物[1:]

def _有別的動詞(物: str) -> bool:
    return any(('過' in (形 := (詞形.查動詞(w) or {}).get('形', '')) or '三' in 形 for w in re.findall('\\b([a-z]+) (?=\\d|an? |the |some |his |her |their )', 物) if w not in ('than', 'of', 'as', 'times', 'half')))

def _平常(片: str) -> str:
    m = re.fullmatch(f'(?P<頭>(?:(?:[Tt]hen|[Nn]ow|[Ii]f|[Aa]fter|[Ww]hen|[Ll]ater|[Aa]fterwards?|[Nn]ext|[Yy]esterday|[Tt]oday|[Ff]irst|[Bb]ut|[Ss]o),? |(?:At|On|In|Every|Each|During|For|Of) [^,]+, |(?:[Ee]ach|[Ee]very) (?:{_時}) )*)(?P<物>(?:(?!\\b(?:by|who|which|that)\\b)[^,;.?])+?) {_是}{_副} (?P<分>[a-z]+)(?P<中>(?: (?!by\\b)[^,; ]+){{0,8}}?) by (?P<尾>[^ ].*)', 片)
    if not m or re.search('\\b(?:is|are|was|were|not|never|how|what)\\b', m['物'] + m['中']) or (not (誰們 := _by誰(m['尾']))) or _有別的動詞(m['物']):
        return 片
    誰, 剩, 複 = 誰們
    if not (原 := _做什麼(m['分'], 誰)) or re.match(' (?:and|or) (?:by )?(?:[A-Z]|his\\b|her\\b|their\\b|(?:the|an?) (?:[a-z]+ ){0,2}[a-z]+[?.])', 剩) or ' by ' in m['中']:
        return 片
    if re.match('\\d|two\\b|three\\b|four\\b|five\\b|six\\b|seven\\b|eight\\b|nine\\b|ten\\b', 誰) and (原 in ('share', 'split') or (not re.search('\\d', m['物']) and 原 not in ('exit', 'board', 'occupy', 'leave', 'visit', 'play') and (m['是'] != 'can be'))):
        return 片
    if re.match(', which | who | that ', 剩):
        return 片
    if re.match(',? and (?:then )?[a-z]+ed\\b', 剩):
        return 片
    剩 = re.sub('^ (as|than) by ', ' \\1 ', 剩)
    副 = re.sub(' (?:all|together|each)\\b', '', m['副'])
    後副 = ''.join((f' {w}' for w in m['副'].split() if w in ('each', 'together')))
    句 = f"{(誰 if 誰[:1].isupper() or m['頭'] else 文法還原.大寫開頭(誰))}{副} {_變(原, m['是'], 複)} {_東西(m['物'])}{m['中']}{後副}{剩}"
    return m['頭'] + 句

def _剩在誰(片: str) -> str:
    m = re.fullmatch("(?P<頭>(?:[Nn]ow |[Tt]hen )?)(?P<物>(?:only )?(?:\\d[\\d,]*|some|no) [a-z]+(?: [a-z]+)?) (?:is|are|was|were) (?:still )?left (?:with (?P<甲>[A-Z][a-z]+|him|her|them)|in (?P<乙>[A-Z][a-z]+['’]s|his|her|their) possession)(?P<尾>[.,]?)", 片)
    if not m:
        return 片
    誰 = m['甲'] or {'his': 'he', 'her': 'she', 'their': 'they'}.get(m['乙']) or m['乙'][:-2]
    誰 = _主格.get(誰, 誰)
    return f"{m['頭']}{(誰 if m['頭'] else 文法還原.大寫開頭(誰))} {('have' if 誰 == 'they' else 'has')} {m['物']} left{m['尾']}"
_量 = '(?P<量>(?:total |average |actual |new )*(?:area|perimeter|width|length|height|volume|circumference|speed|distance|weight|cost|price|age|profit|score))'

def _的(誰: str) -> str:
    return {'he': 'his', 'she': 'her', 'they': 'their', 'it': 'its'}.get(誰) or 誰 + "'s"

def _問它的量(問: str) -> str:
    if (m := re.fullmatch(f'What {_量}(?P<單> in [a-z²³ ]+?)? does (?P<誰>it|he|she|(?:the|a) [a-z ]+?|[A-Z][a-z]+) (?:have|hold|cover|enclose|take up|occupy|maintain|keep|possess|measure|travel at)(?P<單二> in [a-z²³ ]+)?\\?', 問)):
        頭 = f"{_的(m['誰'])} {m['量']}" if ' ' not in m['誰'] else f"the {m['量']} of {m['誰']}"
        return f"What is {頭}{m['單'] or m['單二'] or ''}?"
    if (m := re.fullmatch(f'(?P<前>What (?:is|was) )the {_量} (?:made|earned|had|paid) by (?P<誰>him|her|them|[A-Z][a-z]+)(?P<後>(?: in [a-z]+)?\\?)', 問)):
        return f"{m['前']}{_的(_主格.get(m['誰'], m['誰']))} {m['量']}{m['後']}"
    return 問

def _問(問: str) -> str:
    if (m := re.fullmatch("(?P<頭>.*?)(?P<多>[Hh]ow many [a-z]+(?: [a-z]+)?) (?:are|were) (?:still )?left (?:with (?P<甲>[A-Z][a-z]+|him|her|them)|in (?P<乙>[A-Z][a-z]+['’]s|his|her|their) possession)\\?", 問)):
        誰 = _主格.get(m['甲'], m['甲']) if m['甲'] else {'his': 'he', 'her': 'she', 'their': 'they'}.get(m['乙']) or m['乙'][:-2]
        return f"{m['頭']}{m['多']} {('do' if 誰 == 'they' else 'does')} {誰} have left?"
    m = re.fullmatch(f'(?P<頭>(?:[^,?]+, )?)(?P<多>(?:[Hh]ow (?:many|much)|[Ww]hat|[Ww]hich)(?: (?!by\\b)[^,? ]+){{0,9}}?) {_是}{_副} (?P<分>[a-z]+)(?P<中>(?: (?!by\\b)[^,? ]+){{0,8}}?) by (?P<尾>[^ ].*\\?)', 問)
    if not m or (re.fullmatch('(?i)how (?:many|much)|what|which', m['多']) and (not re.match('(?i)how', m['多']))) or re.search('\\b(?:is|are|was|were|do|does|did|not)\\b', m['多'] + m['中']) or (not (誰們 := _by誰(m['尾']))):
        return 問
    誰, 剩, 複 = 誰們
    if not (原 := _做什麼(m['分'], 誰)) or re.match(' (?:and|or) ', 剩):
        return 問
    剩 = re.sub('^((?: now)?) (as|than) by ', '\\1 \\2 ', 剩)
    是 = m['是']
    助 = 'will' if 是 == 'will have been' else 是[:-3] if 是 in ('will be', 'can be') else ('had' if 是.startswith('had') else 'have' if 複 else 'has') if 是.endswith('been') else 'did' if 是 in ('was', 'were') else 'do' if 複 else 'does'
    做 = ('have ' if 是.startswith('will') else '') + 詞形通用.生(原, 'v', '過去分詞') if 是.endswith('been') else 原
    前副 = ''.join((f' {w}' for w in m['副'].split() if w in ('still', 'also', 'already', 'currently')))
    後副 = ''.join((f' {w}' for w in m['副'].split() if w in ('now', 'together', 'each')))
    return f"{m['頭']}{m['多']} {助.strip()} {誰}{前副} {做}{m['中']}{後副}{剩}"
_接 = re.compile('(, and now |, and then |, and |, but |, while |, then |; | and now | and then | and | while | but )')

def _誰弄丟的(句們: list) -> list:
    m = re.fullmatch('(How many (?P<物>[a-z]+)) were (?P<分>[a-z]+)\\?', 句們[-1])
    if not m or not (原 := 詞形.動詞原形(m['分'])):
        return 句們
    文 = ' '.join(句們[:-1])
    誰們 = re.findall(f"(?:^|[.] |, )(?:[Tt]hen )?([A-Z][a-z]+|he|she|they|He|She|They) {re.escape(詞形通用.生(原, 'v', '過去'))} some (?:more )?{m['物']}\\b", 文)
    if len(誰們) != 1 or len(re.findall(f"\\b{詞形通用.生(原, 'v', '過去')}\\b", 文)) != 1:
        return 句們
    誰 = 誰們[0] if 誰們[0] not in ('He', 'She', 'They') else 誰們[0].lower()
    return [*句們[:-1], f'{m[1]} did {誰} {原}?']

def _一句(句: str) -> str:
    if 句.endswith('?') and re.search(' by the (?:remaining|other|rest)\\b', 句):
        return 句
    if (m := re.fullmatch('(?P<前>(?:On [^,]+, )?)(?P<大>\\d[\\d.,]* [a-z]+) (?:is|are) represented by (?P<小>\\d[\\d.]* [a-z]+)\\.', 句)):
        return f"{m['前']}{m['小']} represents {m['大']}."
    if (m := re.fullmatch('(?P<物>An? [a-z]+ of [^.]+?) (?:is|are) (?:had|possessed) by (?P<誰>an? [a-z ]+|the [a-z ]+)\\.', 句.replace('.', '·', 句.count('.') - 1))):
        return f"{文法還原.大寫開頭(m['誰'])} has {m['物'][0].lower()}{m['物'][1:]}.".replace('·', '.')
    if (m := re.fullmatch('(?P<前>.+ by [A-Z][a-z]+)(?P<後>, who [^,.]+)\\.', 句)):
        誰 = m['前'].split(' ')[-1]
        if (換 := _平常(m['前'] + '.')).startswith(誰 + ' '):
            return f"{誰}{m['後']},{換[len(誰):]}"
    if ' by ' not in 句 and ' left ' not in 句:
        return 句
    if 句.endswith('?'):
        *前, 問 = re.split('(?<=, )(?=how (?:many|much)\\b|what\\b)', 句, maxsplit=1)
        問 = re.sub('^(What [a-z ]+?), (in [^,?]+), (?=is\\b|are\\b|does\\b)', '\\1 \\2 ', 問)
        return ''.join((_一句(x[:-2] + '.')[:-1] + ', ' for x in 前)) + _問它的量(_問(問))
    if (整 := re.fullmatch('(?:A|The same|The) distance (?:is|was) (?P<後>[a-z]+ by .+? at \\d.*)', 句)):
        換 = _平常('It is ' + 整['後'])
        if re.search('\\bit at \\d', 換):
            return re.sub(' it (?=at \\d)', ' ', 換, count=1)
    if (整 := _平常(句)) != 句 and (not re.search('(?:,| and| while| but) .*\\bby\\b', 整)):
        return 整
    塊 = _接.split(句)
    出, k = ('', 0)
    while k < len(塊):
        片 = 塊[k]
        while k + 2 < len(塊) and (not re.search('\\b(?:is|are|was|were|has|have|had|been|can|will|could|does|did)\\b', 片)) and (not _有別的動詞(片)):
            片 += 塊[k + 1] + 塊[k + 2]
            k += 2
        if k + 2 < len(塊) and 塊[k + 1] == ' and ' and (' by ' in 片) and re.fullmatch('(?:the|an?|his|her|their) (?:[a-z]+ ){0,2}[a-z]+[.?]?', 塊[k + 2]):
            出 += 片 + 塊[k + 1] + 塊[k + 2] + (塊[k + 3] if k + 3 < len(塊) else '')
            k += 4
            continue
        頭小 = 出 != ''
        新 = _剩在誰(_平常(片))
        if 新 != 片 and 頭小 and (not re.match('[A-Z][a-z]+\\b(?! [A-Z]?[a-z]+s? [a-z]+ by)', 新)):
            新 = 新[:1].lower() + 新[1:]
        elif 新 != 片 and 頭小 and re.match('(?:The|A|An|He|She|They|It|Each|Every|One|Both|His|Her) ', 新):
            新 = 新[:1].lower() + 新[1:]
        出 += 新 + (塊[k + 1] if k + 1 < len(塊) else '')
        k += 2
    return 出
_速 = '(?:has|maintains|keeps|holds|travels) a (?:constant |steady )?speed of'
_歲 = '(?:has reached|reached|has|is at) an age of'

def _的年紀(m) -> str:
    return f"{m['乙']} is {m['幾']} years older than {m['甲']}."
_繞著說 = [(re.compile(a), b) for a, b in ((' by someone\\b(?=[.,]| and| or)', ''), ('\\binto (?P<箱>[a-z]+) that (?:can |are )?(?:each )?(?:be |is |are )?(?:able to hold|made to hold|designed to hold|meant to hold|hold|(?:designed |made )?(?:to be )?filled (?:with|by)) (?P<幾>\\d+) (?P<物>[a-z]+)(?: each)?(?=[.,])', 'into \\g<箱> that hold \\g<幾> \\g<物> each'), ('(?<=left over) after as many (?:full |complete )?[a-z]+ as possible (?:have been|are|were) (?:filled|packed|made)(?=\\?)', ''), ('^(?P<物>\\d+ [a-z]+) need to be packed into (?P<箱>[a-z]+) by (?P<誰>[A-Z][a-z]+)\\.$', '\\g<誰> needs to pack \\g<物> into \\g<箱>.'), ('^What is the (?:minimum|least|smallest) number of (?P<箱>[a-z]+) (?:that must be used|needed|that are needed|required) for all of them to be packed\\?$', 'How many \\g<箱> are needed?'), ('\\boccupy (?=the |an? )', 'are on '), ('\\bexit (?=the )', 'get off '), ('\\bexits (?=the )', 'gets off '), ('\\bboard (?=the )', 'get on '), ('\\bboards (?=the )', 'gets on '), (f'\\b{_速} (?=\\d)', 'travels at '), ('^(?P<甲>[A-Z][a-z]+) has a lead of (?P<幾>\\d[\\d.]* [a-z]+) over (?P<乙>[A-Z][a-z]+)\\.$', '\\g<甲> is \\g<幾> ahead of \\g<乙>.'), ('\\bwill (?P<甲>[A-Z][a-z]+) be (?:caught up to|caught up with|caught) by (?P<乙>[A-Z][a-z]+)\\?$', 'will \\g<乙> catch up to \\g<甲>?'), ('^(?P<頭>(?:An? |The )[a-z ]+?) is (?:given|built with|made with|drawn with) (?=a (?:length|width|base|side|height|radius|perimeter) of )', '\\g<頭> has '), (f'^(?P<誰>[A-Z][a-z]+) {_歲} (?P<幾>\\d+) years (?P<前>\\d+ years ago)\\.$', '\\g<誰> was \\g<幾> years old \\g<前>.'), (f'^(?P<誰>[A-Z][a-z]+) {_歲} (?P<幾>\\d+) years(?: now)?\\.$', '\\g<誰> is \\g<幾> years old.'), ("^(?P<甲>[A-Z][a-z]+)['’]s age is exceeded by (?P<乙>[A-Z][a-z]+)['’]s age by (?P<幾>\\d+) years\\.$", _的年紀), ('^(?P<頭>(?:In \\d+ years?, )?)(?:W|w)hat age will (?P<誰>[A-Z][a-z]+|he|she) (?:have reached|reach|be)(?P<尾>(?: in \\d+ years?)?)\\?$', lambda m: f"{('How' if not m['頭'] else m['頭'] + 'how')} old will {m['誰']} be{m['尾']}?"), ('^What age (?:has|is) (?P<誰>[A-Z][a-z]+|he|she)(?: reached)? now\\?$', 'How old is \\g<誰> now?'), ('^(?P<頭>Altogether, |In all, |In total, )?(?P<物>\\d+ heads and \\d+ legs) (?:are|were) (?:counted|seen|found|there)\\.$', lambda m: f"{(m['頭'] + 't' if m['頭'] else 'T')}here are {m['物']}."), ('^(?P<頭>(?:Two|Both) [a-z]+) are separated by (?:a distance of )?(?P<幾>\\d[\\d.]* [a-z]+), and the gap(?: between them)? is closed as they (?:are driven|travel|drive|move|walk|run|ride|sail|fly|cycle) toward each other\\.$', '\\g<頭> are \\g<幾> apart and travel toward each other.'), ('^A distance of (?P<幾>\\d[\\d.]* [a-z]+) is separated (?:between|by) (?P<頭>two [a-z]+), and the gap(?: between them)? is closed as they (?:are driven|travel|drive|move|walk|run|ride|sail|fly|cycle) toward each other\\.$', lambda m: f"{文法還原.大寫開頭(m['頭'])} are {m['幾']} apart and travel toward each other."), ('\\bwill (?:a meeting be reached by them|they be brought together|their meeting point be reached)\\?$', 'will they meet?'), ('^(?P<頭>An? [a-z]+) is started at (?P<甲>\\d[\\d:]*) in the (?P<早>morning) and is ended at (?P<乙>\\d[\\d:]*)\\.$', lambda m: f"{m['頭']} starts at {m['甲']} AM and ends at {m['乙']} {('AM' if int(m['甲'].split(':')[0]) < int(m['乙'].split(':')[0]) < 12 else 'PM')}."), ('^(?P<頭>(?:In|At) [^,]+, )?(?P<起>\\d+ [a-z]+) are placed in the first row, and (?P<多>\\d+) more [a-z]+ than (?:in )?the previous row are (?:placed in|added to|given to) each row after(?: it)?\\.$', lambda m: f"{(m['頭'] + 't' if m['頭'] else 'T')}he first row has {m['起']}. Each row after has {m['多']} more {m['起'].split()[1]} than the previous row."), ('^(?P<頭>(?:In|At) [^,]+, )?(?P<起>\\d+ [a-z]+) are placed in the first row, and in each row after(?: it)?, (?P<多>\\d+) more [a-z]+ than (?:in )?the previous row are placed\\.$', lambda m: f"{(m['頭'] + 't' if m['頭'] else 'T')}he first row has {m['起']}. Each row after has {m['多']} more {m['起'].split()[1]} than the previous row."), ('^The (?P<人>\\d+ [a-z]+) (?:of|in) (?P<班>(?:Class|Group|Team) [A-Z]) (?:also )?(?:achieve|have|hold|earn|get)(?:d|ed)? an average score of (?P<均>\\d+)\\.$', '\\g<班> has \\g<人> with an average score of \\g<均>.'), ('^What average score (?:is obtained when all the (?P<甲>[a-z]+) are combined|do all the (?P<乙>[a-z]+) combined (?:obtain|have|get))\\?$', lambda m: f"What is the average score of all the {m['甲'] or m['乙']} combined?"), ('^(?P<頭>An? [a-z]+ can hold \\d+ [A-Za-z]+), and (?P<幾>\\d+/\\d+) of it (?:is|has been) (?:filled|full)\\.$', '\\g<頭>. It is \\g<幾> full.'), ('\\bmust be (?:added|poured in) for the (?P<桶>[a-z]+) to be filled\\?$', 'must be added to fill the \\g<桶>?'), ('^An empty (?P<桶>[a-z]+) can (?:be filled with|hold) (?P<幾>\\d+ [A-Za-z]+)(?: of (?P<水>[a-z]+))?\\.$', 'An empty \\g<桶> holds \\g<幾>.'), ('\\b(?:will be needed|will it take) for the (?P<桶>[a-z]+) to be filled\\?$', 'will it take to fill the \\g<桶>?'), ('^(?P<物>\\d+ [a-z]+) are (?:kept|given|set out|placed|found) there\\.$', 'There are \\g<物>.'), ('^How many (?P<物>[a-z]+) (?:do all the (?P<箱>[a-z]+) hold|are held by all the (?P<箱二>[a-z]+))(?: together| altogether| in all)?\\?$', lambda m: f"How many {m['物']} are in the {m['箱'] or m['箱二']} in all?"), ('^How many passengers (?:does the bus carry|are carried by the bus) now\\?$', 'How many passengers are on the bus now?'), ('^(?P<物>\\d+ [a-z]+ and \\d+ [a-z]+ [a-z]+) are contained in (?P<箱>an? [a-z]+)\\.$', lambda m: f"{文法還原.大寫開頭(m['箱'])} contains {m['物']}."), ('^A (?:distance|separation) of (?P<幾>\\d[\\d.]* cm)(?: on the map)? is (?:measured|shown) between (?P<兩>two [a-z]+)(?: on the map)?\\.$', lambda m: f"{文法還原.大寫開頭(m['兩'])} are {m['幾']} apart on the map."), ('^What (?:actual distance in km is covered|distance in km is actually covered) between them\\?$', 'What is the actual distance between them in km?'), ('^What length does (?P<誰>its|the) hypotenuse (?:have|measure)(?:, (?=in))?(?P<單>(?: ?in [a-z]+)?)\\?$', lambda m: f"What is the length of {m['誰']} hypotenuse {m['單'].strip()}?".replace(' ?', '?')), ('^(?P<前>How many .+) are (?:kept|found) there(?P<後>(?: in all)?)\\?$', '\\g<前> are there\\g<後>?'), ('^(?P<幾>\\d+ [A-Za-z]+) is lost (?:from it )?(?:through (?:a leak|leaking) )?(?P<時>every [a-z]+)(?: through a leak)?(?P<久> for \\d+ [a-z]+)?\\.$', lambda m: f"It loses {m['幾']} {m['時']}{m['久'] or ''}."))]

def _平常說(句: str) -> str:
    for 式, 換 in _繞著說:
        句 = 式.sub(換, 句)
    return 句
_被看見 = '(?:counted|seen|found|observed|held|kept|contained)'

def _是有幾個(句: str) -> str:
    if (m := re.fullmatch(f'(?P<物>\\d+ [a-z]+(?: [a-z]+)?) are (?:{_被看見}|given|placed|set out) there\\.', 句)):
        return f"There are {m['物']}."
    if (m := re.fullmatch(f'A total of (?P<物>\\d+ [a-z]+) (?:is|are) {_被看見}(?: in [^,.]+)?\\.', 句)):
        return f"There are {m['物']} in total."
    if (m := re.fullmatch(f'(?P<問>How many [a-z]+(?: [a-z]+)?) are {_被看見}(?: there)?(?P<共>(?: in all)?)\\?', 句)):
        return f"{m['問']} are there{m['共']}?"
    return 句

def _誰玩的(句們: list) -> list:
    人 = re.search('\\bclass (?:of|is made up of) \\d+ (?P<甲>[a-z]+)\\b|^There are \\d+ (?P<乙>[a-z]+) in a class\\b', ' '.join(句們[:-1]))
    return [re.sub('\\b(?P<球>[Ss]occer|[a-z]+ball|[a-z]+ing|[Tt]ennis|[Hh]ockey|[Cc]hess) is played by (?P<幾>\\d+)(?: (?:of them|%s))?(?=,| and|\\.)' % (人[1] or 人[2]), lambda m: f"{m['幾']} {人[1] or 人[2]} play {m['球'].lower()}", s) for s in 句們] if 人 else 句們

def 還原(題: str) -> str:
    if ' by someone' in 題 and (not re.search('\\b(?:he|she|they|[A-Z][a-z]+ (?:has|had|is|was|gives|gave))\\b', 題)):
        題 = re.sub(' by (?:them|him|her)(?=[.,])', '', 題)
    句 = 題文正規.切句(題.strip())
    新 = _誰弄丟的(_誰玩的([_是有幾個(_平常說(_一句(_平常說(s)))) for s in 句])) if 句 else 句
    return ' '.join(新) if 新 != 句 else 題
