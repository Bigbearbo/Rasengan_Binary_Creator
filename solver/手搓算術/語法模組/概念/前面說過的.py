# -*- coding: utf-8 -*-
import re
import 詞形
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
            s = f'Each {詞形.單(名) or 名} {s[m.end():]}'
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
    出 = [re.sub(f'\\b({_幾倍}) that (?:number|amount|many)(?=[.,?]|$)', lambda m: f"{('twice' if m[1] == 'double' else m[1])} as many", s) for s in 句們]
    for i, s in enumerate(出[1:-1], 1):
        if (m := re.fullmatch(f'((?:Another|The (?:other|second)|One) [a-z]+ [a-z]+ (?:{_幾倍}|just|exactly)? ?as many)\\.', s)) and (名 := _只有一種(出[:i])):
            出[i] = f'{m[1]} {名}.'
    問 = re.sub('\\b(do|did) (?:the pair|the two|the two of them|the pair of them) ([a-z]+)\\?$', '\\1 they \\2 in all?', 出[-1])
    問 = re.sub('\\b((?:do|did) they [a-z]+) between (?:them|the two of them|the pair of them)\\?$', '\\1 in all?', 問)
    問 = re.sub('\\b((?:do|did) [A-Z][a-z]+ and (?:his|her|the|their) [a-z]+ [a-z]+)\\?$', '\\1 in all?', 問)
    return [*出[:-1], 問]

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
_要看的字 = re.compile("\\b(?:one|others?|of them|of these|of those|that number|that amount|that many|the pair|the two|[Aa]nother|[Aa]ll (?:of )?the)\\b|'s \\d+ (?:is|are|was|were|and|[a-z]+s (?:are|were))|\\bare not\\?|\\bwere not\\?|\\band (?:his|her|the|their) [a-z]+ [a-z]+\\?")

def 補回來(句們: list) -> list:
    if len(句們) < 2 or not _要看的字.search(' '.join(句們)):
        return 句們
    for 步 in (_第幾個, _誰的幾個, _其中幾個, _每一個, _怎樣, _一起, _全部和一份, _其他的都做):
        句們 = 步(句們)
    return 句們
