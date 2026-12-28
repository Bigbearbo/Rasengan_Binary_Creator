# -*- coding: utf-8 -*-
import re
from functools import lru_cache
import 概念詞
import 詞形
import 占位讀者
import 文法部件
from 基本 import 換寫, 查
from 基本.共用 import 表
from 常識.兩半 import 另一半
from 讀者寫行 import 一句
_約 = set('about around approximately roughly nearly almost over under least most some several few many dozen dozens couple pair half quarter third enough or between up'.split())
_停 = _約 | set('in on at inside under with from for to by and but or while that which who whose each every than as now left remaining altogether total all today still then after before when if so because per worth\nis are was were has have had initially originally first together combined of costing weighing containing during until since ago more fewer less yesterday tomorrow there only just'.split())
_起 = 'at first|originally|initially|to start with|to begin with|at the (?:start|beginning)|in the beginning'
_今 = 'now|left|remaining|still|in the end|at the end|today|currently'
_時字 = 'noon|midnight|night|morning|afternoon|evening|end|day|week|month|year|lunch|dinner|breakfast|monday|tuesday|wednesday|thursday|friday|saturday|sunday'
_不改 = 'in total|in all|altogether|together(?! with)|total|only|just|also|too|as well|so far|so far today|already|available|saved up|in it|with (?:him|her|them)|that day|right now|in attendance|in savings|in cash|in coins'
_曆 = '(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day|January|February|March|April|May|June|July|August|September|October|November|December|Christmas|Halloween|Easter'
_旁詞 = '|'.join(sorted({*表()['在的介詞']} - {*表()['裝得下的介詞'], 'between', 'through', 'past', 'across', 'among'}, key=lambda w: (-len(w), w)))
_處詞 = f'in|on|at|inside|{_旁詞}'
_地名 = f'(?:{_處詞}) (?:the |her |his |their )?(?:(?!(?:{_曆})s?\\b)[A-Z][a-z]+ )*(?!(?:{_曆})s?\\b)[A-Z][a-z]+'
_用途 = " (?:to (?!the\\b|his\\b|her\\b|their\\b|a\\b|an\\b)[a-z]+|for (?!(?:the|a|an) (?:day|week|month|year)\\b)(?:sale|the|a|an|his|her|their|its|my|our|[a-z]+s?\\b))(?: [A-Za-z'’]+)*$"
_合計 = re.compile('(?i)\\b(?:altogether|together|in total|in all|combined|a total of|between them)\\b')
_限 = "(?:the|a|an|his|her|their|its|my|our|(?:(?:Mr|Mrs|Ms|Dr)\\. )?[A-Z][a-z]+'s)"
_處 = f'(?:{_處詞}) {_限} (?:[a-z-]+ ){{0,2}}?[a-z]+'
_代 = {'he': '人', 'she': '人', 'they': '人', 'it': '東西'}
_副 = 'Only|Even|Luckily|Just|Now|Today|Later|Then|Also|Still|Finally|First|Currently|Originally|Initially'
_主式 = re.compile(f"(?:(?:{_副}) )?(?:(?P<代>[Hh]e|[Ss]he|[Tt]hey|[Ii]t)|(?P<專>(?:(?:Mr|Mrs|Ms|Dr)\\. )?[A-Z][a-z]+(?: [A-Z][a-z]*)*)(?P<的>'s [a-z]+(?: [a-z]+)?)?|(?:[Hh]is|[Hh]er|[Tt]heir) [a-z]+ (?P<親名>[A-Z][a-z]+)|(?:[Hh]is|[Hh]er|[Tt]heir|[Mm]y|[Oo]ur) (?P<親>[a-z]+(?: [a-z]+)?)|(?:[Tt]he|[Aa]n?|[Aa]nother) (?P<定>(?:(?!(?:{_處詞})\\b)[a-z-]+ ){{0,2}}(?!(?:{_處詞})\\b)[a-z]+)(?: {_處})?)$")
_不實 = re.compile("\\b(?:will|would|might|may|could|can|must|should|wants? to|plans? to|needs? to|if|when|after|before|not|never|used to|who|that|which|every|each)\\b|n't\\b", re.I)
_別人的 = re.compile('\\b(?:than|as (?:many|much)|times|each|every|per|apiece|half|twice|if)\\b|%|\\d/\\d')
_裝量 = re.compile('(?:liters?|gallons?|milliliters?|mL|L|cups?|quarts?|pounds?|kilograms?|grams?|people|passengers)$')

@lru_cache(maxsize=1)
def _動():

    def 式(詞們):
        return '|'.join(sorted({' '.join([f, *w.split()[1:]]) for w in 詞們 for f in {w.split()[0], *概念詞.詞形(w.split()[0])} if not f.endswith('ing')}, key=len, reverse=True))
    return (式(概念詞.說法('量·持有動詞')), 式(概念詞.說法('持有·起點')))

class _不懂(Exception):
    pass

@lru_cache(maxsize=1)
def _位子的事():
    import json
    from pathlib import Path
    表 = json.loads(Path(__file__).with_name('占位讀者.json').read_text(encoding='utf-8'))
    況, 位 = ('|'.join(表['佔了'] + 表['空的']), '|'.join(表['位子']))
    return re.compile(f'\\b(?:{況}) (?:{位})(?:s|es)?\\b|\\b(?:{位})(?:s|es)? (?:(?:is|are|was|were) )?(?:still |now )?(?:left|remaining)\\b', re.I)

@lru_cache(maxsize=1)
def _變動前() -> str:
    import json
    from pathlib import Path
    名 = '|'.join(json.loads(Path(__file__).with_name('前後帳.json').read_text(encoding='utf-8'))['名詞事件'])
    return f',? before(?: (?:the|this|that|his|her|its|their) (?:{名})| [a-z]+ing any(?: (?:away|out|off|more|of (?:them|it)))?| that)?$'

def _尾巴(s: str) -> tuple:
    時 = 處 = None
    while True:
        s = s.rstrip(' ,.;')
        if (m := re.search(f',? (?:(?P<起>{_起})|(?P<今>{_今}))$', s)):
            新 = '起初' if m['起'] else '現在'
            if 時 and 時 != 新:
                raise _不懂(m[0].strip(' ,'))
            時 = 新
        elif 時 is None and re.search('\\bx\\b', s) and (m := re.search(_變動前(), s)):
            時 = '起初'
        elif not re.search('\\bx\\b', s) and (m := re.search(' before ([a-z]+)$', s)) and {'食物', '地方'} & {*文法部件.型別(m[1])}:
            pass
        elif (m := re.search(f',? (?:{_不改})$| to (?!the\\b|his\\b|her\\b|a\\b)[a-z]+$', s)):
            pass
        elif (m := re.search(_用途, s)) and (not re.search('\\b(?:not|no|than|and|but|or|who|which|that|if|when|after|before|each|every|per|half|twice|times|hours?|minutes?|days?|weeks?|months?|years?|more|less|fewer|other|one|two|three|another|cost|total|\\w+teen|(?:twen|thir|for|fif|six|seven|eigh|nine)ty)\\b', m[0])):
            pass
        elif not 處 and (m := re.search(f' (?:{_處}|{_地名})$', s)):
            處 = (m.start() + 1, m.end())
        else:
            return (len(s), 時, 處)
        s = s[:m.start()]

@lru_cache(maxsize=None)
def _是樣子(字: str) -> bool:
    from 詞網帳 import wn
    次 = {性: sum((l.count() for s in wn.synsets(字, 性) for l in s.lemmas() if l.name().lower() == 字)) for 性 in 'na'}
    return bool(wn.synsets(字, 'a') or (字.endswith('ed') and wn.synsets(字, 'v'))) and (not wn.synsets(字, 'n') or 次['a'] > 次['n'])

@lru_cache(maxsize=None)
def _是動作(字: str) -> bool:
    from 詞網帳 import wn
    return bool(wn.synsets(字, 'v')) and (not any((l.name().lower() == 字 for s in wn.synsets(字, 'n') for l in s.lemmas())))

def _東西們(筆, 起: int, 迄: int) -> list:
    句, 出, i = (筆.句, [], 起)
    數們 = {d.位: d for d in 筆.數}
    while i < 迄:
        m = re.compile('(?:,? and |,? plus |, | )?(?:only |just )?').match(句, i)
        d = 數們.get(m.end())
        if not d or (d.值 is None and (not (出 and d.字 == 'some' and (not re.match(' of\\b', 句[d.位 + 4:]))))):
            raise _不懂(句[m.end():迄].split()[0] if 句[m.end():迄].split() else 句[i:迄])
        j, 字 = (d.位 + len(d.字), [])
        if d.字.startswith('$'):
            出.append((d, 筆.名(d.位, d.位 + 1)))
            i = j
            continue
        if (k := re.compile(' total(?= [a-z])').match(句, j)):
            筆.用到('合計', *k.span())
            j = k.end()
        while (k := re.compile(" (m?L\\b|[a-z]+(?:-[a-z]+)*|[A-Z][A-Za-z]+(?:'s)?)").match(句, j)) and k.end() <= 迄 and (k[1][0].islower() or k[1] in ('L', 'mL') or _是牌子(k[1])):
            if k[1] in _停 and (not (k[1] == 'of' and 字 and re.match(' (?!the\\b|his\\b|her\\b|their\\b|them\\b)[a-z]+', 句[k.end():]))):
                break
            字.append(k.span(1))
            j = k.end()
        if [句[slice(*x)] for x in 字] == ['money'] and (k := re.compile(',? in (dollars|cents)\\b,?').match(句, j)):
            筆.用到('錢', 字[0][0], k.start(1))
            字, j = ([k.span(1)], k.end())
        詞們 = [句[slice(*x)] for x in 字]
        if 詞們[1:2] == ['of'] and 詞們[0] in ('year', 'years'):
            raise _不懂(詞們[0])
        if 詞們 and 詞們[0] in ('hundred', 'thousand', 'million', 'billion', 'trillion'):
            raise _不懂(詞們[0])
        for 甲, 乙 in zip(詞們, 詞們[1:]):
            if 乙 in ('among', 'between', 'equally', 'evenly') or (甲.endswith('s') and (not 甲.endswith('ss')) and re.search('(?:ed|en|ing)$', 乙) and _是動作(乙)):
                raise _不懂(乙)
        if len(字) > 5 or (len(字) == 1 and _是樣子(句[slice(*字[0])])):
            raise _不懂(句[slice(*字[-1])])
        if len(字) > 1 and 詞們[-2] != 'of' and 另一半(詞們[-1]) and (not (詞們[-1] == 'right' and 句[字[-1][1]:].startswith(' now'))):
            筆.樣子[d.位] = 筆.名(*字.pop())
        出.append((d, 筆.名(字[0][0], 字[-1][1]) if 字 else None))
        i = j
    return 出

def _是牌子(字: str) -> bool:
    import 補空格
    return not re.fullmatch(_曆 + '|He|She|They|It|The|I|We', 字) and (bool(re.fullmatch('[A-Z]{2,}s?', 字)) or not 補空格.是人名(字.removesuffix("'s")))

def _主(筆, 起: int, 迄: int):
    m = _主式.match(筆.句[起:迄])
    if not m or (m['專'] and re.fullmatch('The|This|That|These|Those|Each|Every|Both|All|Some|Another', m['專'])):
        raise _不懂(筆.句[起:迄])
    if re.search('(?i)\\b(?:and|or|but)[, ]*$', 筆.句[起:迄]):
        raise _不懂(筆.句[起:迄])
    if m['代']:
        return 筆.空(_代[m['代'].lower()], 起 + m.start('代'), m['代'])
    格 = '的' if m['的'] else '專' if m['專'] else '親名' if m['親名'] else '親' if m['親'] else '定'
    a, b = (m.start(格) + (3 if m['的'] else 0), m.end(格))
    筆.用到('主語', 起, 起 + a)
    筆.用到('主語', 起 + b, 迄)
    return 筆.名(起 + a, 起 + b)

def _各處(句: str) -> list:
    樣 = f'\\S+ (?:[a-z-]+ ){{1,3}}?{_處}'
    m = re.match(f'There (?:are|is|were|was) (?P<全>{樣}(?:(?:,? and|,) {樣})+)\\.?$', 句)
    return [k.span() for k in re.finditer(樣 + '(?=,? and |, |$)', 句[:m.end('全')]) if k.start() >= m.start('全')] if m else []

def 讀(句: str) -> list:
    有, 始 = _動()
    if 占位讀者.問總容(句):
        return []
    if re.search('\\bcan (?:only |each )?(?:hold|fit|carry|seat|take|store)\\b|\\b(?:room|space) for\\b', 句):
        return []
    if _位子的事().search(句) and (not re.search('\\b(?:has|have|had)\\b', 句)):
        return []
    筆 = 一句(句, '持有讀者')
    筆.樣子 = {}
    if re.search('\\b(?:can|could) (?:only |each )?(?:hold|contain|carry|fit|seat|take|store)\\b|\\b(?:room|space) for\\b', 句):
        return []
    if re.match('(?:After(?! that\\b)|Before|When|While|Once|If|Until|Since)\\b', 句) or (re.search('[a-z,] (?:after|before|when|while|once|if|until|since) (?!that\\b|lunch|dinner|school|breakfast)[a-z]+ [a-z]+', 句, re.I) and (not (re.search('\\bx\\b', 句) and re.search(_變動前(), 句.rstrip(' .'))))):
        return []
    from 概念 import 行成事實
    料 = 行成事實._料(句)
    if (弄 := 行成事實._留著要弄的(料)):
        return 筆.不懂(料.動[弄[1]]['原字'])
    try:
        們 = _讀(筆, 句, 有, 始)
    except _不懂 as e:
        if str(e).lower() in ('the', 'his', 'her', 'their', 'its') and (not re.search(f'\\b{e} (?:\\d|x\\b)', 句)):
            return []
        if _合計.search(句):
            return []
        字 = {w.lower() for w in re.findall('[A-Za-z]+', str(e))}
        if not 字 & (_約 | {'and'}) - {'of', 'up', 'or', 'over', 'quarter', 'third', 'half'} or 字 & {'holds', 'hold', 'held'}:
            return []
        return 一句(句, '持有讀者').不懂(str(e)) if any((d.值 not in (None, 'x') or d.字 == 'x' for d in 筆.數)) else []
    if not 們:
        return []
    自留 = 句.rstrip().endswith('.') and any((v['原形'].lower() in 查.用處的字('留著') and v['情形'] in ('發生', '沒說') and (not 料.誰(v['號'], '處')) for v in 料.動.values()))
    依 = tuple((d for d in 筆.數 if d.字 == 'each'))
    for 主, 時, 數, 物 in 們:
        if 物 and 物.字.split()[-1] == 'ones':
            物 = 筆.空('東西', 物.位, 物.字)
        if 數.位 in 筆.樣子:
            筆.寫('份', 主, 物, 筆.樣子[數.位], 數 if 數.值 is not None else 筆.空('數', 數.位, 數.字), 角色='佔一份')
            continue
        筆.寫('量', 主, 物 or 筆.空('東西'), 數 if 數.值 is not None else 筆.空('數', 數.位, 數.字), 角色='持有·變動前' if getattr(筆, '變動前', False) else '留著' if 自留 and 時 == '沒說' and 物 else '持有', 時=時, 依=依)
    return 筆.行們
讀.__name__ = '持有讀者'

def 旁邊的(名: str) -> str:
    m = re.match(f'(?i:({_旁詞})) (?={_限} )', 名)
    return m[1].lower() if m else ''

def _名起(句: str, 介: int, 名: int) -> int:
    return 介 if re.match(f'(?i:{_旁詞})\\b', 句[介:]) else 名

def _讀(筆, 句: str, 有: str, 始: str) -> list:
    if (處們 := _各處(句)):
        出 = []
        for a, b in 處們:
            m = re.search(f' (?:{_處詞}) {_限} ((?:[a-z-]+ ){{0,2}}[a-z]+)$', 句[:b])
            名起 = _名起(句, m.start() + 1, m.start(1))
            筆.用到('地方', m.start(), 名起)
            出 += [(筆.名(名起, m.end(1)), '沒說', d, 物) for d, 物 in _東西們(筆, a, m.start())]
        return 出
    if (哪 := 換寫.旁邊在前(句)):
        動起, 動迄 = 哪
        筆.用到('動', 動起, 動迄)
        return [(筆.名(0, 動起 - 1), '沒說', d, 物) for d, 物 in _東西們(筆, 動迄 + 1, len(句.rstrip(' .')))]
    前 = re.match(f'(?:(?P<起>{_起})|(?P<今>{_今}|after that|later)|then|also),? ', 句, re.I)
    起 = 前.end() if 前 else 0
    時 = None if not 前 else '起初' if 前['起'] else '現在' if 前['今'] else None
    先處 = None
    if not 前 and (m := re.match(f"(?i:{_處詞}) {_限} (?P<名>(?:[a-z'’-]+ ){{0,3}}?[a-z]+),? (?=there (?:is|are|was|were)\\b)", 句)) and (not re.search(f'(?:^| )(?:{_時字}|summer|winter|spring|fall|past|last|next)\\b', m['名'])):
        先處, 起 = ((_名起(句, 0, m.start('名')), m.end('名')), m.end())
        筆.用到('地方', 0, 先處[0])
    文, 主段, 尾 = (句[起:], None, len(句.rstrip(' .')))
    if not 先處:
        筆.用到('時候', 0, 起)
    if (m := re.match('(?:(?i:there) (?:is|are|was|were) )?(?P<們>\\S+(?: [a-z-]+){0,4}?) (?:(?:is|are|was|were) )?(?:left|remaining|remain(?:s|ed)?)(?: now| in the end| in total| altogether| inside| behind(?= *\\.?$)| there)?(?: (?P<介>in|on|at|with|inside|after|for) (?P<處>(?:(?:the|a|an|his|her|their) )?[A-Za-z]+(?: [a-z]+)?))?\\.?$', 文)):
        們段 = (起 + m.start('們'), 起 + m.end('們'))
        if any((d.位 == 們段[0] for d in 筆.數)) and (not re.search(' of (?:the|his|her|their|its|them|these|those)\\b|\\S+ of$', m['們'])) and (' are ' in m[0] or ' is ' in m[0] or ' w' in m[0] or ('remain' in m[0])):
            處 = m['處'] and (not re.search(f' after |(?i:\\b(?:{_時字})$)', 文[m.end('們'):].rstrip('.')))
            名起 = 起 + m.start('處') + len(re.match('(?:(?:the|a|an|his|her|their) )?', m['處'])[0]) if 處 else 尾
            筆.用到('剩下', 們段[1], 名起)
            if m['介'] == 'for' and (not re.fullmatch('[A-Z][a-z]+|him|her|them', m['處'])):
                raise _不懂('for')
            在 = 筆.空('人', 名起, m['處']) if 處 and m['處'] in ('him', 'her', 'them') else 筆.名(名起, 起 + m.end('處')) if 處 else 筆.空('人')
            return [(在, '現在', d, 物) for d, 物 in _東西們(筆, *們段)]
    if (m := re.match('(?i)there (?:is|are|was|were) (?:(?P<今>now|still) |(?P<初>originally|initially) |also |only )?', 文)):
        時 = 時 or ('現在' if m['今'] else '起初' if m['初'] else None)
        筆.用到組(m, 起, {'今': '時候', '初': '時候'})
    elif (m := re.match(f"(?P<主>(?!(?:The|A|An|His|Her|Their|Another) (?:{有}) )[A-Za-z][A-Za-z.' -]*?|(?:The|A|An|His|Her|Their|Another) store) (?:(?P<副>now|currently|also|still|only|already|each|originally|initially|then) )?(?P<動>{始}|{有}) (?!owners?\\b|keepers?\\b|clerks?\\b|managers?\\b)(?P<副二>now |still |only |just )?", 文)):
        if _不實.search(m['主'] if m['動'] in ('have', 'own', 'hold') else re.sub('\\b(?:May|Will)$', 'Tom', m['主'])) or (m['副'] == 'each' and m['主'].lower() != 'they' and (not re.fullmatch('[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+', m['主']))):
            return []
        主段 = (起 + m.start('主'), 起 + m.end('主'))
        筆.用到組(m, 起, {'副': '時候', '動': '動', '副二': '時候'})
        if m['動'] in 始.split('|') or m['副'] in ('originally', 'initially') or (m['副'] == 'already' and m['動'] == 'had'):
            時 = '起初'
        elif m['副'] in ('now', 'still', 'currently') or (m['副二'] or '').strip() in ('now', 'still'):
            時 = '現在'
    elif (m := re.match(f'(?P<們>\\S.*?) (?:is|are|was|were) (?P<處>{_處})[.,;]?(?: (?:(?P<今>{_今})|(?P<起>{_起})))?[.]?$', 文)):
        if not any((d.位 == 起 for d in 筆.數)) or re.match('\\S+ of\\b', 文):
            return []
        k = re.search(f'{_限} (.+)$', m['處'])
        名起 = _名起(句, 起 + m.start('處'), 起 + m.start('處') + k.start(1))
        在哪 = 筆.名(名起, 起 + m.end('處'))
        筆.用到('地方', 起 + m.start('處'), 名起)
        筆.用到組(m, 起, {'今': '時候', '起': '時候'})
        時 = 時 or ('現在' if m['今'] else '起初' if m['起'] else None)
        return [(在哪, 時 or '沒說', d, 物) for d, 物 in _東西們(筆, 起, 起 + m.end('們'))]
    else:
        return []
    餘起 = 起 + m.end()
    if (k := re.compile('a (?:grand )?total of (?=\\$?\\d|[a-z])').match(句, 餘起)) and any((d.位 == k.end() for d in 筆.數)) and (not (主段 and re.search(' and |^(?:They|Both|All)\\b', 句[slice(*主段)]))):
        筆.用到('合計', *k.span())
        餘起 = k.end()
    各 = m.groupdict().get('副') == 'each' or bool(re.search(' each\\.?$', 句) and 主段 and (' and ' in 句[slice(*主段)]))
    餘 = re.sub(' each(?=\\.?$)', '', 句[餘起:]) if 各 else 句[餘起:]
    if _別人的.search(餘) or re.search('(?:^|, | and )(?:\\S+) (?:more|fewer|less|of (?:the|his|her|their|them|these|those)\\b)', 餘) or re.match('an? [a-z ]*?\\bof (?:about )?\\$?\\d', 餘):
        return []
    if re.match('(?:the|an?|his|her|its|their|some|all) (?!\\$?\\d)', 餘) and (not any((d.位 == 餘起 and d.值 is not None for d in 筆.數))):
        return []
    長, 時尾, 處 = _尾巴(餘)
    筆.變動前 = 時尾 == '起初' and bool(re.search(_變動前(), 餘.rstrip(' .')))
    if 時 and 時尾 and (時 != 時尾):
        raise _不懂('時間')
    時 = 時 or 時尾 or '沒說'
    沒量 = 餘
    for d in 筆.數:
        if d.值 is not None and re.search('\\bdozen\\b', d.字) and (d.位 >= 餘起):
            沒量 = 沒量[:d.位 - 餘起] + '0' * len(d.字) + 沒量[d.位 - 餘起 + len(d.字):]
    if (w := next((w for w in re.findall('[a-z]+', 沒量[:長]) if w in _約 and (not (w == 'some' and re.search('\\d.* and some (?!of\\b)[a-z]', 餘[:長])))), None)):
        raise _不懂(w)
    們 = _東西們(筆, 餘起, 餘起 + 長)
    if sum((bool(物 and _裝量.match(物.字.split(' of ')[0])) for _, 物 in 們)) > 1 and (not (all((物 and ' of ' in 物.字 for _, 物 in 們)) and len({物.字.split(' of ')[1] for _, 物 in 們}) == len(們))):
        raise _不懂(們[1][1].字)
    筆.用到('尾巴', 餘起 + 長, 尾)
    if 先處:
        if 處:
            raise _不懂('地方')
        return [(筆.名(*先處), 時, d, 物) for d, 物 in 們]
    if not 主段:
        if 處:
            k = re.search(f'^(?:{_處詞}) (?:{_限} )?(.+)$', 餘[slice(*處)])
            return [(筆.名(_名起(句, 餘起 + 處[0], 餘起 + 處[0] + k.start(1)), 餘起 + 處[1]), 時, d, 物) for d, 物 in 們]
        在 = 筆.空('人')
        return [(在, 時, d, 物) for d, 物 in 們]
    if re.match('h[oe]ld', m['動']) and any((物 and _裝量.match(物.字.split(' of ')[0]) for _, 物 in 們)) and (not re.match('[HS]h?e\\b', 句[主段[0]:])):
        raise _不懂(m['動'])
    if ' and ' in (主文 := 句[slice(*主段)]):
        if not 各:
            raise _不懂(主文)
        主們 = [(主段[0] + k.start(), 主段[0] + k.end()) for k in re.finditer('[A-Z][a-z]+', 主文)]
    else:
        主們 = [主段]
    誰們 = [_主(筆, *x) for x in 主們]
    return [(誰, 時, d, 物) for 誰 in 誰們 for d, 物 in 們]
