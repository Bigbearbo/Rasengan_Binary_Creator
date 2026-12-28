# -*- coding: utf-8 -*-
import re
_數 = '(?:\\$?\\d+(?:[./]\\d+)?|PLACE\\d*)'
_開始 = re.compile(f'\\b(?P<動>[a-z]+)(?P<小>(?: (?:out|off|into))*)(?: (?P<冠>the|a|an|his|her|its|their)(?P<段>(?: [a-z]+){{1,3}})| (?P<光>port|home))? with (?={_數} (?P<修>[a-z]+)(?: (?P<物>[a-z]+))?)')
_後來說更早 = re.compile('(?i)\\b(?:before (?:that|this|then)|earlier|previously)\\b|\\bhad (?:already |just )?(?!\\d)[a-z]+(?:ed|en|ght|ld|st) ')
_又誰 = re.compile(f'(?P<前>, (?:and )?|and )(?P<誰>[A-Z][a-z]+) with (?P<數>{_數})(?=[,.]| and )')
_鐘點 = re.compile(f"^(?P<前>(?:The|An?) [a-z ]+? )(?:held|contained|carried|stocked) (?P<數物>{_數} [a-z][a-z ]*?)(?: (?:at|in|by|before) (?:[a-z]+(?: o'clock)?|the [a-z]+))\\.$")
_問開始 = re.compile('^(?P<前>How (?:many|much) .+ (?:did|does|do) (?:[A-Za-z]+(?: [a-z]+)?) )(?P<動>[a-z]+)(?: (?:out|off))?(?: (?:the|a|an|his|her|its|their)(?P<段>(?: [a-z]+){1,3}))? with(?P<尾> altogether| in all| in total)?\\?$')
_最前面 = re.compile(' at the (?:beginning|start) of (?:the|that|his|her|its|their) (?P<段>(?:[a-z]+ ){0,2}[a-z]+)\\?$')
_在哪一段 = re.compile('(?<=[a-z]) (?:(?:in|during) round [a-z0-9]+|(?:in|during|from|along|on) (?:the|an?) (?P<段>(?:[a-z]+ ){0,2}[a-z]+))(?=\\.$)')

def _表() -> dict:
    from 讀者寫行 import 字表
    return 字表()['一開始有的說法']

def _是一段(段: str) -> bool:
    import 編號
    from 大類小類 import _是一種
    頭 = 段.split()[-1]
    return 頭 not in _表()['不是一段'] and (頭 in _表()['也是一段'] or 頭 in 編號.場次() or _是一種(頭, 'event') or _是一種(頭, 'time period'))
_結束有 = re.compile(f'^(?P<誰>[A-Z][a-z]+|The [a-z]+) (?P<動>[a-z]+)(?: (?:the|a|an|his|her|its|their)(?P<段>(?: [a-z]+){{1,3}}))? with (?P<數物>{_數} [a-z]+(?: [a-z]+)?)(?P<後> after [a-z]+ing .+)?\\.$')

def _最後有(句們: list) -> list:
    import 文法部件
    出 = [*句們]
    for i, 句 in enumerate(句們):
        m = _結束有.match(句)
        if not m or _原(m['動']) not in _表()['結束'] or (m['段'] and (not _是一段(m['段'].strip()))) or {'人', '一群人'} & {x for w in m['數物'].split()[1:] for x in 文法部件.型別(w)}:
            continue
        if m['後']:
            出[i] = f"{m['誰']} had {m['數物']}{m['後']}."
            return 出
        後 = 句們[i + 1:]
        if 後 and (代 := re.match('(?:She|He|It|They) ', 後[0])):
            後 = [m['誰'] + 後[0][代.end() - 1:], *後[1:]]
        return [*句們[:i], *後, f"Now {(m['誰'][:1].lower() + m['誰'][1:] if m['誰'].startswith('The ') else m['誰'])} has {m['數物']}."]
    return 出

def _那場以前(句們: list, 問: str) -> str:
    b = re.search(' (?:have|had) (?P<前>before (?P<場>the [a-z]+ [a-z]+))\\?$', 問)
    有數 = [x for x in 句們 if re.search('\\d', x)]
    return f"{問[:b.start('前')]}at first?" if b and 有數 and (b['場'] in 有數[0]) else 問

def _原(動: str) -> str:
    import 詞形
    return 詞形.動詞原形(動) or 動

def 換(題: str) -> str:
    import 文法部件
    import 題文正規
    from 讀者寫行 import 字表
    if not {w.lower() for w in 字表()['哪天的字']} & {*re.findall('[a-z]+', 題.lower())}:
        題 = _最前面.sub(lambda m: ' at first?' if _是一段(m['段']) else m[0], 題)
    if not re.search(' with\\b|\\bheld\\b|\\bcontained\\b|\\bcarried\\b|\\bstocked\\b', 題):
        return 題
    *前, 問 = 題文正規.切句(題)
    原前, 前 = (前, _最後有(前))
    問 = _那場以前(前, 問) if 前 != 原前 else 問
    出, 講過 = ([], '')

    def 有(m):
        動, 小, 段 = (_原(m['動']), m['小'].split(), (m['段'] or '').strip())
        開始, 進去 = (動 in _表()['開始'], 動 in _表()['進去'])
        開始 = 開始 or f"{動} {' '.join(小)}" in _表()['出發']
        if not (動 in _表()['離開'] and (段 or m['光']) or (段 and (開始 or 進去) and _是一段(段)) or (not 段 and (開始 or f"{動} {' '.join(小)}" in _表()['出發']))):
            return m[0]
        物們 = [w for w in (m['修'], m['物']) if w]
        if any(('人' in 文法部件.型別(w) or '一群人' in 文法部件.型別(w) for w in 物們)) and re.match('[A-Z][a-z]+ [a-z]+ ', m.string) and (not m.string.startswith(('The ', 'A ', 'An '))):
            return m[0]
        if any((w in 講過 for w in 物們 if w.endswith('s'))):
            return m[0]
        return 'has ' if m['動'].endswith('s') else 'had '
    for 句 in 前:
        新 = _開始.sub(有, 句, count=1)
        if 新 != 句 and (物 := re.search(f'\\bha[sd] {_數} ([a-z]+)', 新)):
            新 = _又誰.sub(lambda k: f"{k['前']}{k['誰']} had {k['數']} {物[1]}", 新)
        if 新 != 句 and _後來說更早.search(題) and re.search(f'\\bha[sd] {_數} [a-z ]+\\.$', 新):
            新 = 新[:-1] + ' at first.'
        elif 新 == 句 and (not 講過) and (m := _鐘點.match(句)):
            新 = f"{m['前']}had {m['數物']}."
        出.append(新)
        講過 += ' ' + 句.lower() if re.search('\\d', 句) else ''
    出 = [句[m.end():] if 句 != 原句 and (m := re.match('In (?:a|an|the) (?P<段>(?:[a-z]+ ){0,2}[a-z]+), (?=[A-Z])', 句)) and _是一段(m['段']) else 句 for 句, 原句 in zip(出, 前)]
    if 出 != 原前:
        出 = [_在哪一段.sub(lambda k: k[0] if k['段'] and (not _是一段(k['段']) or k['段'].split()[-1] in 問) else '', 句) for 句 in 出]
    if (m := _問開始.match(問)) and (not m['段'] or _是一段(m['段'])):
        動 = _原(m['動'])
        問 = f"{m['前']}have{m['尾'] or ' at first'}?" if 動 in _表()['開始'] or 動 in _表()['進去'] else f"{m['前'].replace(' did ', ' does ')}have{m['尾'] or ' now'}?" if 動 in _表()['結束'] else 問
    return ' '.join([*出, 問])

def 給之前有(題: str) -> str:
    import 題文正規
    if not re.search('\\bhad \\d+ [a-z ]+ before [a-z]+ing (?:them|these|those|any)\\b', 題):
        return 題
    from 文法部件 import 動型
    句們 = 題文正規.切句(題)
    人 = '[A-Z][a-z]+'
    for i in range(1, len(句們)):
        後 = re.match(f'(?P<主>{人}) had (?P<數>\\d+) (?P<物>[a-z]+(?: [a-z]+)?) before (?P<動>[a-z]+ing) (?:them|these|those|any)(?: (?:away|to (?:him|her|them|{人})))?\\.$', 句們[i])
        for j in range(i - 1, -1, -1) if 後 else ():
            收 = re.match(f'(?P<甲>{人}) (?P<動>[a-z]+) (?P<數>\\d+) (?P<物>[a-z]+(?: [a-z]+)?) from (?P<乙>{人})\\.$', 句們[j])
            給 = 收 or re.match(f'(?P<乙>{人}) (?P<動>[a-z]+) (?P<數>\\d+) (?P<物>[a-z]+(?: [a-z]+)?) to (?P<甲>{人})\\.$', 句們[j])
            if not 給 or 給['物'].split()[-1] != 後['物'].split()[-1] or 後['主'] not in (給['乙'], 'She', 'He', 'They') or (動型(_原(後['動']))[0] not in ('交出去', '用錢換出去')):
                continue
            乙, 甲 = (給['乙'], 給['甲'])
            return ' '.join([*句們[:j], f"{乙} had {後['數']} {後['物']}.", f"{乙} gave {給['數']} {給['物']} to {甲}.", *句們[j + 1:i], *句們[i + 1:]])
    return 題

def 一起有的(題: str) -> str:
    import 題文正規
    *句, 問 = 題文正規.切句(re.sub('\\s+', ' ', 題.strip()))
    頭 = '(?:(?P<前>[Ii]n (?:an?|their|the) [a-z ]+), )?(?P<甲>[A-Z][a-z]+)(?:, (?P<丙>[A-Z][a-z]+),)? and (?P<乙>[A-Z][a-z]+) (?:have|had|own|owned|share|shared) (?:a total of )?(?P<數>\\d+) (?P<物>[a-z]+)(?: altogether| together| in all| in total)?(?: in (?P<處>(?:an?|their|the) [a-z ]+?))?(?: to [a-z]+ [a-z ]+)?\\.?'
    哪 = next((i for i, x in enumerate(句) if re.fullmatch(頭, x)), None)
    if 哪 is None or re.search('(?i)\\b(?:each|both|every|more|buys?|bought|gets?|got|gives?|gave)\\b', 題):
        return 題
    m = re.fullmatch(頭, 句[哪])
    處, 人 = (m['處'] or (m['前'] or '')[3:], [x for x in (m['甲'], m['丙'], m['乙']) if x])
    別 = 句[:哪] + 句[哪 + 1:]
    拿 = '(?:Then |Next, |After that, )?(?P<誰>[A-Z][a-z]+)(?: himself| herself)? (?:(?:is|are|was) )?(?:[a-z]+ly )?(?:takes?|taking|took|picks? up|picking up|eats?|eating|ate|uses?|using|used|grabs?|grabbed|keeps?|kept|sells?|sold|drinks?|drank|reads?) (?:just |only |about )?(?P<多少>\\d+|(?:each of )?the rest|the remaining|the others)\\b[^.]*\\.?'
    們 = [re.fullmatch(拿, x) for x in 別]
    if not 處 or not 別 or (not all(們)) or ({x['誰'] for x in 們} != {*人}):
        return 題
    其 = lambda x: f"{x['誰']} takes {x['多少']} {m['物']}." if x['多少'].isdigit() else f"{x['誰']} takes the rest."
    return ' '.join([f"There are {m['數']} {m['物']} in {re.sub('^their ', 'a ', 處)}.", *(其(x) for x in sorted(們, key=lambda x: not x['多少'].isdigit())), re.sub('\\bis (he|she|[A-Z][a-z]+) (?:taking|picking up|eating|using|grabbing|keeping|selling|drinking)\\b', 'does \\1 take', 問)])
