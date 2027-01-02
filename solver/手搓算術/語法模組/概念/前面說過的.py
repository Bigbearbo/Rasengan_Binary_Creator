# -*- coding: utf-8 -*-
import re
import 詞形
import 題文正規
_數 = '\\d[\\d,]*'
_冠名 = '(?:The |the |An? |a |an |One |one )'
_幾分 = '(?:half|a third|one third|a quarter|one quarter|two thirds|three quarters|\\d+)'
_幾倍 = '(?:twice|double|half|(?:\\w+|\\d+) times)'

def _說過幾個(句們: list) -> list:
    import 接基本行
    import 螺旋語 as 語
    出 = []
    for s in 句們:
        行 = 接基本行.基本行(s)
        詞 = {d['號']: d for d in 語.取欄(行, '詞')}
        for n in 語.取欄(行, '數'):
            d = 詞.get(n['跟'])
            if d and n['怎麼跟'] == '幾個' and (d['單複'] == '多') and (d['型別'] not in ('錢', '時間', '度量', '單位')):
                出.append((n['值'], d['原字']))
    return 出

def _只有一種(句們: list) -> str:
    們 = {名.lower() for _, 名 in _說過幾個(句們)} - {'others', 'ones'}
    return 們.pop() if len(們) == 1 else ''

def _都是人(句: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    行 = 接基本行.基本行(句)
    數過 = {n['跟'] for n in 語.取欄(行, '數') if n['怎麼跟'] == '幾個' and n['值'] != '1'}
    return bool(數過) and all((d['型別'] == '人' for d in 語.取欄(行, '詞') if d['號'] in 數過))

def _第幾個(句們: list) -> list:
    問 = 句們[-1]
    if (m := re.search('\\bthe (first|second|third|other|last) one\\b(?! (?:who|that|which))', 問)):
        名們 = {x[1].lower() for s in 句們[:-1] for x in re.finditer('(?:^|, |and |while )(?:[Oo]ne|[Tt]he first|[Aa]nother|[Aa]n?) ([a-z]+) (?=[a-z]+ )', s)}
        if len(名們) == 1:
            問 = 問.replace(m[0], f'the {m[1]} {名們.pop()}')
    前 = 句們[:-1]
    for i, s in enumerate(前[1:], 1):
        if (m := re.match('(The (?:second|third|fourth|last|other)) one (?=[a-z]+ )', s)) and (甲 := re.match('(?:The first|One) ([a-z]+) [a-z]+ ', 前[0])):
            前 = [*前[:i], f'{m[1]} {甲[1]} {s[m.end():]}', *前[i + 1:]]
    if (m := re.search('\\bthe (?:second|first) ([a-z]+)\\b', 問)):
        起 = [i for i, s in enumerate(前) if re.match(f'(?:An?|One) {m[1]} [a-z]+ ', s)]
        後 = [i for i, s in enumerate(前) if re.match(f'(?:Another|The other)(?: {m[1]})? [a-z]+ ', s)]
        if len(起) == len(後) == 1 and 起[0] < 後[0] and (' average ' not in 問):
            前 = [*前]
            前[起[0]] = re.sub('^(?:An?|One) ', 'The first ', 前[起[0]])
            前[後[0]] = re.sub(f'^(?:Another|The other)(?: {m[1]})? ', f'The second {m[1]} ', 前[後[0]])
    return [*前, 問]

def _誰的幾個(句們: list) -> list:
    出 = []
    for i, s in enumerate(句們):
        if (m := re.search(f"\\b([A-Z][a-z]+'s|[Hh]is|[Hh]er|[Tt]heir) ({_數}) (?=(?:is|are|was|were|and|in|on)\\b)", s)) and (名 := re.findall(f"(?:'s|[Hh]is|[Hh]er|[Tt]heir) {_數} ([a-z]+s)\\b", ' '.join([*句們[:i], s[:m.start()]]))):
            s = f'{s[:m.end()]}{名[-1]} {s[m.end():]}'
        if (m := re.search(f'(?<!with )\\b({_數}) others(?=[.,?]| (?:in|on|at)\\b)', s)) and (名 := _只有一種([*出, s[:m.start()].rstrip(', ') + '.'] if s[:m.start()].count(' ') > 3 else 出)):
            s = f'{s[:m.start()]}{m[1]} other {名}{s[m.end():]}'
        s = re.sub(f"^([A-Z][a-z]+)'s ({_數}) ([a-z]+s) (are|were) ([a-z]+)\\.$", lambda m: f"{m[1]} {('has' if m[4] == 'are' else 'had')} {m[2]} {m[5]} {m[3]}." if _是樣子(m[5]) else m[0], s)
        出.append(s)
    return 出

def _是樣子(字: str) -> bool:
    from 基本.查 import 動作類
    from 常識.集合 import 說樣子
    from 詞網帳 import wn
    return bool(說樣子(字)) or (bool(wn.synsets(字, 'a')) and 動作類(詞形.動詞原形(字) or 字) not in ('拿到', '交出去', '用錢換進來', '用錢換出去', '移動', '放', '用掉'))

def _其中幾個(句們: list) -> list:
    m = re.fullmatch(f'([A-Z][a-z]+) and ([A-Z][a-z]+) (have|had|own|owned|share|shared) ({_數}) ([a-z]+)( in all| together| altogether| in total)?\\.', 句們[0])
    if not m or not any((re.match(f'(?:{m[1]}|{m[2]}) (?:has|had|owns|owned) \\S+ of them\\b', s) for s in 句們[1:-1])):
        return 句們
    頭 = 句們[0] if m[6] or m[3].startswith('share') else 句們[0][:-1] + ' in all.'
    return [頭, *(re.sub('\\bof them\\b', f'of the {m[5]}', s) for s in 句們[1:])]

def _每一個(句們: list) -> list:
    出 = []
    for i, s in enumerate(句們):
        if i and (m := re.match('Each of (?:them|these|those) (?=[a-z]+ )', s)) and (名 := _只有一種(出)) and (not re.search('[A-Z][a-z]+ and [A-Z][a-z]+ ', 出[-1])):
            from . import 語序放正
            群 = [n for n, _ in _說過幾個(出)]
            剛 = [n for n, _ in _說過幾個(出[-1:])]
            s = f'Each {語序放正.一個(名)} {s[m.end():]}' if len({*群}) < 2 or len(剛) != 1 or (not 剛[0].isdigit()) else f'Each of the {剛[0]} {名} {s[m.end():]}'
        elif i and m and _都是人(出[-1]) and (len((們 := _說過幾個(出[-1:]))) > 1) and all((n.isdigit() for n, _ in 們)):
            s = f'Each of the {sum((int(n) for n, _ in 們))} people {s[m.end():]}'
        出.append(s)
    return 出

def _怎樣(句們: list) -> list:
    if not re.fullmatch('How many (?:of (?:them|the [a-z]+) |[a-z]+ )?(?:are|were) not\\?', 句們[-1]) or len(句們) < 2:
        return 句們
    們 = re.findall(f'\\b{_數} (?:of (?:them|these|the [a-z]+) |[a-z]+ )?(?:are|were) ([a-z]+(?: [a-z]+)?)(?=\\.|,| and )', ' '.join(句們[:-1]))
    return [*句們[:-1], f'{句們[-1][:-1]} {們[0]}?'] if len(們) == 1 else 句們

def _一起(句們: list) -> list:
    出 = [re.sub(f'(?<!than )\\b({_幾倍}) that (?:number|amount|many)(?=[.,?]|$)', lambda m: f"{('twice' if m[1] == 'double' else m[1])} as many", s) for s in 句們]
    for i, s in enumerate(出[1:-1], 1):
        if (m := re.fullmatch(f'((?:Another|The (?:other|second)|One) [a-z]+ [a-z]+ (?:{_幾倍}|just|exactly)? ?as many)\\.', s)) and (名 := _只有一種(出[:i])):
            出[i] = f'{m[1]} {名}.'
    問 = re.sub('\\b(do|did) (?:the pair|the (?:two|2)|the (?:two|2) of them|the pair of them) ([a-z]+)\\?$', '\\1 they \\2 in all?', 出[-1])
    問 = re.sub('\\b((?:do|did) they [a-z]+) between (?:them|the (?:two|2) of them|the pair of them)\\?$', '\\1 in all?', 問)
    問 = re.sub('\\b((?:do|did) [A-Z][a-z]+ and (?:his|her|the|their) [a-z]+ [a-z]+)\\?$', '\\1 in all?', 問)
    return [*出[:-1], 問]

def _比誰快(句們: list) -> list:
    出 = []
    for s in 句們:
        m = re.fullmatch(f'(?P<甲>(?:The|His|Her) [a-z]+|(?!The |His |Her )[A-Z][a-z]+) (?P<動>[a-z]+)(?: (?P<物>[a-z]+))?? {_幾倍} as fast\\.', s)
        原 = m and 詞形.動詞原形(m['動'])
        們 = [(k[1], x) for x in 出 if 原 and (k := re.match('([A-Z][a-z]+(?: (?!can |could )[a-z]+)?) (?:can |could )?([a-z]+) ', x)) and (k[1] != m['甲']) and ((詞形.動詞原形(k[2]) or k[2]) == 原)]
        誰 = {誰 for 誰, x in 們 if not m['物'] or re.search(f"\\b{re.escape(m['物'])}\\b", x)}
        出.append(f"{s[:-1]} as {re.sub('^The ', 'the ', next(iter(誰)))}." if len(誰) == 1 else s)
    return 出

def _第幾寫成字(句們: list) -> list:
    import 數詞
    from 文法部件 import 型別
    字 = {v: k for k, v in reversed(list(數詞.第幾.items()))}
    return [re.sub('(?<=\\bthe )(\\d+)(?:st|nd|rd|th) ([a-z]+)', lambda m: f'{字[int(m[1])]} {m[2]}' if int(m[1]) in 字 and '時間' in 型別(m[2]) else m[0], s) for s in 句們]
_星期 = '(?:' + '|'.join((w.capitalize() for w in sorted(__import__('載入').表('描述入口.json')['哪天的字']) if re.fullmatch('[a-z]{3,6}day', w) and w not in ('today', 'yesterday'))) + ')'

def _那天的那場(句們: list) -> list:
    出 = []
    for s in 句們:
        s = re.sub(f"\\b({_星期})'s ([a-z]+) than ({_星期})'s(?: \\2)?(?=[.?])", 'the \\2 on \\1 than on \\3', s)
        出.append(re.sub(f"(?<=[a-z] )({_星期})'s ([a-z]+)(?=[.?])", 'the \\2 on \\1', s))
    說過 = {*re.findall(f'\\b{_星期}\\b', ' '.join(出[:-1]))}
    if (m := re.search(f' on ({_星期}) and (?:on )?({_星期})(?: combined| together| altogether| in all| in total)?\\?$', 出[-1])) and 說過 == {m[1], m[2]}:
        出[-1] = 出[-1][:m.start()] + ' in all?'
    return 出

def _省了裝什麼(句們: list) -> list:
    全 = ' '.join(句們)
    們 = {(m[1], m[3]): m[4] for m in re.finditer('\\b([a-z]+) (\\d+) ([a-z]+s) of ([a-z]+)\\b', 全)}
    內 = {k[1]: {v for (_, 器), v in 們.items() if 器 == k[1]} for k in 們}
    return [re.sub('\\b([a-z]+) (\\d+) ([a-z]+s)(?=[.,])', lambda m: f'{m[0]} of {們[m[1], m[3]]}' if (m[1], m[3]) in 們 and len(內[m[3]]) == 1 else m[0], s) for s in 句們[:-1]] + 句們[-1:]

def _原來那些的幾成(句們: list) -> list:
    名 = {m[1] for m in re.finditer('\\b\\d+ ([a-z]+)\\b', 句們[0])}
    if len(名) != 1:
        return 句們
    物, 出 = (next(iter(名)), [])
    for s in 句們:
        s = re.sub('\\b(?:another|one|a) (third|half|quarter|fourth|fifth|sixth|tenth) of the original (?:number|amount|total)\\b', f'one \\1 of the original {物}', s)
        出.append(re.sub(f'((?:One|Half|Two|Three)[a-z ]*?) ((?:is|are|was|were) [a-z]+) (for [a-z]+) and (one [a-z]+ of the original {物}) (?=for )', '\\1 \\2 \\3 and \\4 \\2 ', s))
    return 出

def _動類(字: str) -> str:
    import 文法部件
    return 文法部件.動型(詞形.動詞原形(字.lower()) or 字.lower())[0]

def _路還剩多少(句們: list) -> list:
    在走 = lambda w: _動類(w) == '移動'
    出 = list(句們)
    for i, s in enumerate(句們[:-1]):
        m = re.match('((?:An?|The|Her|His)? ?[A-Za-z]+(?: [a-z]+)?) (?:still )?has (\\d[\\d.,]* (?:km|kilometers?|miles?)) (?:remaining|left|to go)(?: to ([a-z]+))?\\.$', s)
        走 = re.match('(?:(?:It|He|She|The [a-z]+) (?:then )?|After )([a-z]+) (?!.* to (?:get|come|reach|arrive))', 句們[i + 1])
        if m and (not m[3] or 在走(m[3])) and 走 and 在走(走[1]) and re.search('\\d', 句們[i + 1]):
            出[i] = f'{m[1]} has to travel {m[2]}.'
    return 出

def _在別人手上(句們: list) -> list:
    import 文法部件
    誰的 = re.match('(?:An?|The) ([a-z]+) ([a-z]+) \\d+ [a-z]+(?=[.,])', 句們[0])
    if not 誰的 or _動類(誰的[2]) != '有' or '人' in 文法部件.型別(誰的[1]):
        return 句們

    def 換(m):
        if '人' not in 文法部件.型別(m[2].lower()) or _動類(m[3]) != '有':
            return m[0]
        return ('. ' if m[1] else '') + f'{m[2].capitalize()} borrowed {m[4]} of them'
    return [re.sub('(?:(, but )|^)([A-Za-z]+s) (?:currently |now )?([a-z]+) (\\d+) of them(?=\\.$)', 換, s) for s in 句們]

def _誰的幾成(句們: list) -> list:
    出 = []
    for s in 句們:
        m = re.match('([A-Z][a-z]+|The [a-z]+) ([a-z]+)((?: away)?) ((?:half|[a-z]+ (?:third|quarter|fifth|tenth)s?|\\d+/\\d+)) of (\\d+ [a-z]+)(?=[.,])', s)
        if m and _動類(m[2]) in ('交出去', '用錢換出去', '用掉') and (not any((re.search(f'\\b{m[1]}\\b', x) for x in 出))):
            出 += [f'{m[1]} has {m[5]}.', f"{m[1]} {m[2]}{m[3]} {m[4]} of the {m[5].split(' ', 1)[1]}{s[m.end():]}"]
        else:
            出.append(s)
    return 出

def _說在裡面的(句們: list) -> list:
    出 = []
    for s in 句們:
        裡 = re.match('([A-Z][a-z]+(?: [a-z]+)?) ([a-z]+) ([a-z0-9]+) ([a-z]+s) (?:from|out of) an? ([a-z]+) ([a-z]+) (\\d+)(?: \\4)?(?=[ .,])', s)
        分 = re.match('((?:An?|The) ([a-z]+)|[A-Z][a-z]+) [a-z]+ (\\d+) ([a-z]+s) equally, ([a-z]+) (\\d+|[a-z]+) to each ([a-z]+)\\.$', s)
        if 裡 and (裡[6] == 'with' or _動類(裡[6]) == '有'):
            出 += [f'A {裡[5]} contains {裡[7]} {裡[4]}.', f'{裡[1]} {裡[2]} {裡[3]} {裡[4]} from the {裡[5]}{s[裡.end():]}']
        elif 分 and _動類(分[5]) == '交出去':
            出 += [f'{分[1]} has {分[3]} {分[4]}.', f"{('The ' + 分[2] if 分[2] else 分[1])} gives {分[6]} {分[4]} to each {分[7]}."]
        else:
            出.append(s)
    return 出

def 是顏色(字: str) -> bool:
    from 詞網帳 import wn
    return any(('color' in h.name() for s in wn.synsets(字)[:3] for p in s.hypernym_paths() for h in p))

def _其餘補全(句們: list) -> list:
    import 文法部件
    出, 車 = ([], {m[1] for s in 句們 for m in re.finditer('\\b(?:[Aa]n?|[Tt]he) ([a-z]+)\\b', s) if '車' in 文法部件.型別(m[1])})
    for i, s in enumerate(句們):
        s = re.sub('\\b(are|were) ([a-z]+)(,? and) the rest (?!are\\b|were\\b|is\\b|was\\b|of\\b)([a-z]+)(?=[.,])', lambda m: f'{m[1]} {m[2]}{m[3]} the rest {m[1]} {m[4]}' if 是顏色(m[4]) or not 詞形.查動詞(m[4]) else m[0], s)
        if 'equally' in s and (m := re.search('\\b([a-z]+ the rest) of the ([a-z]+)\\b', s)) and (前 := re.findall('\\b\\d+ ([a-z]+)\\b', ' '.join([*句們[:i], s[:m.start()]]))) and (前[-1] == m[2]):
            s = s[:m.end(1)] + s[m.end(2):]
        if len(車) == 1:
            s = re.sub('\\b(are|were) aboard(?=[.?])', f'\\1 on the {next(iter(車))}', s)
        出.append(s)
    return 出

def _每次多少(句們: list) -> list:
    for i, (甲, 乙) in enumerate(zip(句們[:-1], 句們[1:-1])):
        m = re.fullmatch('(?P<誰>[A-Z][a-z]+) (?P<動>[a-z]+) (?P<什麼>[^,]*?)(?P<次>(?:twice|thrice|(?:\\w+|\\d+) times) (?:a|per|each|every) [a-z]+)\\.', 甲)
        原 = m and (not re.search(_數, m['什麼'])) and 詞形.動詞原形(m['動'])
        if not 原:
            continue
        次 = re.fullmatch(f'(?P<誰>[A-Z][a-z]+) (?P<動>[a-z]+) (?:for )?(?P<量>{_數} [a-z]+) each time\\.', 乙)
        一次 = re.fullmatch(f'Each {原} [a-z]+ (?P<量>{_數} [a-z]+)\\.', 乙)
        if 次 and 次['誰'] in (m['誰'], 'He', 'She') and (詞形.動詞原形(次['動']) == 原) or 一次:
            return [*句們[:i], f"{m['誰']} {m['動']} {(次 or 一次)['量']} {m['次']}.", *句們[i + 2:]]
    return 句們

def _誰做的(句們: list) -> list:
    m = re.fullmatch('How many (?P<物>[a-z]+) (?P<動>[a-z]+)(?P<尾>(?: (?:in all|in total|altogether|combined))?)\\?', 句們[-1])
    原 = m and 詞形.動詞原形(m['動'])
    if not 原 or 原 in ('be', 'have'):
        return 句們
    們 = {k[1] for s in 句們[:-1] if (k := re.match(f"(.+?) {m['動']} {_數} (?:[a-z]+ )?{m['物']}\\b", s))}
    if not 們 or any((re.search('\\b(?:who|which|that|and)\\b|,', x) for x in 們)):
        return 句們
    誰 = re.sub('^(?:An?|The) ', 'the ', next(iter(們)))
    return [*句們[:-1], f"How many {m['物']} did {誰} {原}{m['尾']}?" if len(們) == 1 else f"How many {m['物']} were {m['動']}{m['尾']}?"]

def _分成幾段(句們: list) -> list:
    後 = ' '.join(句們[1:])
    m = re.search(' (?:across|over|in|during) (?:the )?(?:two|2) ([a-z]+)(?=\\.$)', 句們[0])
    一 = m and 詞形.單(m[1])
    return [句們[0][:m.start()] + ('' if ' in all' in 句們[0] else ' in all') + '.', *句們[1:]] if 一 and re.search(f'\\bfirst {一}\\b', 後) and re.search(f'\\bsecond {一}\\b', 後) else 句們

def _全部和一份(句們: list) -> list:
    出 = []
    for s in 句們:
        m = re.fullmatch(f'[Aa]ll (?:of )?the ([a-z]+) and ({_幾分}) of the ([a-z]+) (.+)\\.', s)
        兩 = [f'All of the {m[1]} {m[4]}.', f'{m[2][0].upper()}{m[2][1:]} of the {m[3]} {m[4]}.'] if m else re.findall('.+', s)
        出 += 兩
    for i, s in enumerate(出[:-1]):
        if (m := re.fullmatch('All (?:of )?the ([a-z]+) (.+)\\.', s)) and any((re.fullmatch(f'(?i){_幾分} of the [a-z]+ {re.escape(m[2])}\\.', x) for x in 出[i + 1:i + 2] + 出[max(i - 1, 0):i])):
            幾 = [n for n, 名 in _說過幾個(出[:i]) if 名.lower() == m[1].lower()]
            if len(幾) == 1 and 幾[0].isdigit():
                出[i] = f'{幾[0]} of the {m[1]} {m[2]}.'
    return 出

def _其他的都做(句們: list) -> list:
    出 = []
    for s in 句們:
        m = re.fullmatch(f'(?:Neither ([A-Z][a-z]+) nor ([A-Z][a-z]+)|([A-Z][a-z]+) does not) ([a-z]+) (.+), but (?:the )?(?:other )?({_數}) (?:other )?([a-z]+) do\\.', s)
        原 = m and ('have' if m[4] in ('has', 'have') else 詞形.動詞原形(m[4]))
        出 += [f'{x} does not {原} {m[5]}.' for x in m.group(1, 2, 3) if x] + [f'{m[6]} other {m[7]} {原} {m[5]}.'] if 原 else [s]
    return 出

def _順口的(句們: list) -> list:
    出 = []
    for i, s in enumerate(句們):
        s = re.sub('\\bthe rest of them\\b(?= to\\b|[.,])', 'the rest', s)
        if (m := re.search(f'\\b({_數}) of (?:his|hers|theirs)(?=[.,]| to\\b)', s)) and (名 := _只有一種(出)):
            s = f'{s[:m.start()]}{m[1]} {名}{s[m.end():]}'
        if (m := re.fullmatch(f'((?:He|She|They|[A-Z][a-z]+) [a-z]+ some)(?: of them)?(?: [a-z]+)? and (?:kept|saved) the other ({_數})(?: [a-z]+)?\\.', s)) and (名 := _只有一種(出)):
            誰 = m[1].split()[0]
            s = f"{m[1]} {名}. {誰} {('have' if 誰 == 'They' else 'has')} {m[2]} {名} left."
        出.append(s)
    問 = 出[-1]
    問 = re.sub('^Together, how many (.+)\\?$', 'How many \\1 in all?', 問)
    群 = len({m[0] for s in 句們[:-1] if (m := re.match('\\S+(?: [a-z]+)?', s))})
    if 群 == 2 and (not re.search('\\b(?:2|[Tt]wo) (?:boys|girls|kids|children|friends|people|brothers|sisters|men|women)\\b', ' '.join(句們[:-1]))):
        問 = re.sub('\\b(do|did) (?:these|those|both|the (?:two|2)|these (?:two|2)) (?:boys|girls|kids|children|friends|people|brothers|sisters|men|women) ([a-z]+)(?: in all)?\\?$', '\\1 they \\2 in all?', 問)
    問 = re.sub('^(How many [a-z]+ are) (?:on|in|at) both(?: of them)?\\?$', '\\1 there in all?', 問)
    問 = re.sub('\\b((?:does|did|do) [A-Za-z]+ (?:put|place|pack|plant|stack|store)) (?:in|on|into) them\\?$', '\\1 in all?', 問)
    return [*出[:-1], 問]

def _那兩個(句們: list) -> list:
    from . import 語序放正
    出 = []
    for s in 句們:
        前 = 出[-1] if 出 else ''
        if re.search('\\bthe (?:former|latter)\\b', s):
            兩 = _說過幾個([前]) if 前 else []
            if len(兩) == 2 and 兩[0][1] != 兩[1][1]:
                s = re.sub('\\bthe (former|latter)\\b', lambda m: f"the {兩[m[1] == 'latter'][1]}", s)
        甲 = re.fullmatch(f'(?:The )?({_數}|[Tt]wo|[Bb]oth) ([a-z]+) ([a-z]+) the same (?:number|amount) of ([a-z]+)\\.', 前)
        乙 = re.fullmatch(f'(?:One|1) of them ([a-z]+) ({_數})(?: ([a-z]+))?\\.', s)
        if 甲 and 乙 and (甲[1] not in ('Both', 'both')):
            出[-1] = f'There are {甲[1].lower()} {甲[2]}.'
            s = f'Each {語序放正.一個(甲[2])} {乙[1]} {乙[2]} {甲[4]}.'
        出.append(s)
    if (m := re.search('\\bdoes the other(?: one| ([a-z]+))? ([a-z]+)\\?$', 出[-1])) and (們 := [x for s in 出[:-1] if (x := re.match('Each ([a-z]+) ([a-z]+) (\\S+) ([a-z]+)\\.', s))]) and (len(們) == 1) and any((re.match(f'There are \\S+ {語序放正.多個(們[0][1])}\\.', s) for s in 出)):
        出[-1] = f'How many {們[0][4]} does one {們[0][1]} {m[2]}?'
    return 出

def _在每一個(句們: list) -> list:
    from . import 語序放正
    出 = []
    for i, s in enumerate(句們):
        if (m := re.search('\\b(at|in|on|into|onto|under|inside) each of (?:them|these|those)\\b(?!(?: \\d+)? [a-z]+s\\b)', s)) and (名 := _只有一種(出)):
            s = f'{s[:m.start()]}{m[1]} each {語序放正.一個(名)}{s[m.end():]}'
        if i == 0 and (m := re.fullmatch(f'(One|{_數}) of the ({_數}) ([a-z]+) (is|are|was|were) ([a-z]+)\\.', s)):
            s = f"There {('were' if m[4] in ('was', 'were') else 'are')} {m[2]} {m[3]}. {('1' if m[1] == 'One' else m[1])} of them {m[4]} {m[5]}."
        出.append(s)
    if (m := re.fullmatch('(How many (?:more|fewer) [a-z]+ (?:does|did) )the (first|second) ([a-z]+)( [a-z]+)\\?', 出[-1])) and all((any((re.match(f'The {第} {m[3]}\\b', s) for s in 出[:-1])) for 第 in ('first', 'second'))):
        出[-1] = f"{m[1]}the {m[2]} {m[3]}{m[4]} than the {('second' if m[2] == 'first' else 'first')} {m[3]}?"
    return 出

def _跟他的(句們: list) -> list:
    m = re.fullmatch(f'(An? |The )?([A-Za-z]+) and (his|her|its|their) ([a-z]+) ([a-z]+) ({_數}) ([a-z]+(?: of [a-z]+)?)(?: in all| together| altogether)?\\.', 句們[0])
    if not m or len(句們) != 3 or (not (乙 := re.fullmatch(f'((?:The )?{m[2]}) ([a-z]+) ({_數}) of them\\.', 句們[1]))) or (not re.search(f'\\b(?:{m[3]}|the) {m[4]} [a-z]+\\?$', 句們[2])):
        return 句們
    return [f'There are {m[6]} {m[7]}.', f"{m[1] or ''}{m[2]} {乙[2]} {乙[3]} of them.", f'{m[3].capitalize()} {m[4]} {m[5]} the rest.', 句們[2]]
_要看的字 = re.compile("How many [a-z]+ [a-z]+ed(?: in all| in total| altogether| combined)?\\?|\\bthe \\d+(?:st|nd|rd|th) |day's [a-z]|\\d+ [a-z]+s of [a-z]+|of the original (?:number|amount|total)|\\d [a-z]+ (?:remaining|left|to go)\\b|the rest|[a-z\\d] of \\d|aboard[.?]|\\b(?:containing|holding|with) \\d|, giving |day and (?:on )?[A-Z][a-z]+day|(?:twice|times) (?:a|per|each|every) |\\b(?:the first|ha(?:s|ve|d) \\d+ (?:on|in|at)|[Bb]y how many|the (?:larger|bigger|smaller)|are away|as fast(?=\\.)|lets? [a-z0-9]+(?: [a-z]+){0,3} go|many ones|one|others?|the former|the latter|the same (?:number|amount)|and (?:his|her|its|their) [a-z]+ [a-z]+ \\d+|of (?:his|hers|theirs)|do these|both|in them|on them|each of|[Oo]ne of|the first|Together|of them|of these|of those|that number|that amount|that many|the pair|the (?:two|2)|[Aa]nother|[Aa]ll (?:of )?the)\\b|'s \\d+ (?:is|are|was|were|and|[a-z]+s (?:are|were))|\\bare not\\?|\\bwere not\\?|\\band (?:his|her|the|their) [a-z]+ [a-z]+\\?")

def _壞的好的(句們: list) -> list:
    from 常識 import 兩半
    from 文法部件 import 型別
    出 = [re.sub('\\blets? ((?:the |his |her )?\\w+(?: of (?:them|the [a-z]+)| [a-z]+)?|them|it) go(?: free)?\\b(?! [a-z])', 'released \\1', s) if not s.endswith('?') else s for s in 句們]
    前文, 問 = (' '.join(出[:-1]), 出[-1])
    問 = re.sub('^How many ones (?=are |is |were )', 'How many ', 問)
    m = re.match('^How many (?:of (?:them|the [a-z]+)|(?P<物>[a-z]+)) (?:still |do )?(?:work|are (?:still )?working)\\?$', 問)
    壞 = [x for x in re.finditer('\\b\\w+ (?:of (?:the |these |those |his |her )?(?:\\d+ )?)?(?P<物>[a-z]+) (?:is|are|was|were) (?P<樣>[a-z]+)\\.', 前文) if x['樣'] in 兩半.壞的字()]
    if m and len(壞) == 1:
        名 = [w for w in dict.fromkeys(re.findall('\\b\\d+ ([a-z]+s)\\b', 前文))] if not m['物'] else [m['物']]
        if len(名) == 1:
            問 = f"How many {名[0]} are not {壞[0]['樣']}?"
    出 = [*出[:-1], 問]
    if re.search('\\b\\d+ (?:of (?:them|the [a-z]+) |[a-z]+ )?are away\\b', 前文):
        名 = [w for w in dict.fromkeys(re.findall('\\b\\d+ ([a-z]+)\\b', 前文)) if '人' in 型別(w)]
        if len(名) == 1:
            出 = [re.sub('\\bare away(?: today)?\\b', 'are absent', s) for s in 出]
            出[-1] = re.sub('^How many (?:of them|[a-z]+) are (?:not (?:away|absent)|(?:still )?here(?: today)?)\\?$', f'How many {名[0]} are present?', 出[-1])
    return 出

def _省了名字(句們: list) -> list:
    出 = []
    for i, s in enumerate(句們):
        if (m := re.search(f'\\b(has|have|had) ({_數}) (?=(?:on|in|at) (?:his|her|their|the|its) [a-z]+)', s)) and (not s.endswith('?')):
            名們 = {(a or '') + b for a, b in re.findall(f'\\b{_數} ((?:[a-z]+ )??)([a-z]+s)\\b(?= (?:to|from|in|on|at|for|and|away)\\b|[.,])', ' '.join([*句們[:i], s[:m.start()]]))}
            if len(名們) == 1:
                s = f'{s[:m.end()]}{名們.pop()} {s[m.end():]}'
        出.append(s)
    問 = re.search('\\bthe (larger|bigger|smaller) ([a-z]+)\\b', 出[-1])
    說 = [(i, x) for i, s in enumerate(出[:-1]) if 問 and (x := re.fullmatch(f'One {問[2]} ([a-z]+) ({_數}) ([a-z]+(?: [a-z]+)?)(?:, and| and|, while|; ) ?the other(?: {問[2]})? ([a-z]+) ({_數})(?: \\3)?\\.', s))]
    if len(說) == 1 and int(說[0][1][2].replace(',', '')) != int(說[0][1][5].replace(',', '')):
        i, x = 說[0]
        大, 小 = ('bigger' if 問[1] == 'bigger' else 'larger', 'smaller')
        甲, 乙 = (小, 大) if int(x[2].replace(',', '')) < int(x[5].replace(',', '')) else (大, 小)
        出[i] = f'The {甲} {問[2]} {x[1]} {x[2]} {x[3]}. The {乙} {問[2]} {x[4]} {x[5]} {x[3]}.'
        if (k := re.fullmatch(f'(How many (?:more|fewer) .+?) (in |on |at )?the {問[1]} {問[2]}( have)?\\?', 出[-1])) and ' than ' not in 出[-1]:
            出[-1] = f"{出[-1][:-1]} than {k[2] or ''}the {(小 if 問[1] != 小 else 大)} {問[2]}?"
    if (m := re.fullmatch('By how many ([a-z]+) (is|was) the ([a-z]+er) ([a-z]+) \\3\\?', 出[-1])):
        別 = {x for x in re.findall('\\b[Tt]he ([a-z]+er)\\b', ' '.join(出[:-1]))} - {m[3], 'other'}
        if len(別) == 1:
            出[-1] = f'How many {m[1]} {m[3]} {m[2]} the {m[3]} {m[4]} than the {別.pop()} {m[4]}?'
    return 出

def 補回來(句們: list) -> list:
    if len(句們) < 2 or not _要看的字.search(' '.join(句們)):
        return 句們
    for 步 in (_第幾寫成字, _那天的那場, _省了裝什麼, _原來那些的幾成, _路還剩多少, _誰的幾成, _說在裡面的, _在別人手上, _其餘補全, _跟他的, _比誰快, _每次多少, _誰做的, _分成幾段, _第幾個, _那兩個, _順口的, _在每一個, _誰的幾個, _其中幾個, _每一個, _怎樣, _一起, _全部和一份, _其他的都做, _壞的好的, _省了名字):
        句們 = [y for x in 步(句們) for y in 題文正規.切句(x)]
    return 句們
