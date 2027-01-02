# -*- coding: utf-8 -*-
import re
import 英文拆接
import 詞形
import 題文正規
_問 = re.compile("(?i)^what (?:decimal )?(?P<種>fraction|part|percent|percentage) of (?P<冠>the |these |those |his |her |their |its |our |my |your |all the |all |(?:the )?[A-Z]?[a-z]+'s )?(?P<原>original |starting |initial )?(?P<物>[a-z-]+) (?P<後>[^?]+)\\?$")
_不拆 = re.compile('(?i)\\b(?:remaining|rest|other|each|every|total|than|more|next|same|and|or)\\b')

def _問的放最後(題: str) -> str:
    import 描述搬到前面
    *身, 問 = 題文正規.切句(題) or ['']
    import 數詞
    if 身 and (m := re.match('After ([^,\\d]+), (what .+\\?)$', 問)) and re.search('\\d', 身[-1]) and (not {*m[1].split()} & {*數詞.個, 'half', 'another', 'each', 'every', 'all'}):
        return ' '.join([*身, m[2][0].upper() + m[2][1:]])
    return 描述搬到前面.照題(題) if ',' in 問 and (not _問.match(問)) else 題

def _裡面的(物: str, 冠: str, 身: str) -> tuple:
    if (m := re.search(f'(?i)\\b(?P<前>(?:an?|the|one|his|her|their|its) (?:[a-z]+ )?{物}) (?P<是>(?:is|was|has been|had been) )?(?:cut|divided|sliced|split) into (?P<數>\\d+|[a-z]+) (?:equal |identical |even |same-size )?(?P<片>[a-z]+)(?=[.,])', 身)):
        頭 = '' if m['是'] else f"{m['前']}. "
        return (m['片'], f"{身[:m.start()]}{頭}There were {m['數']} {m['片']}{身[m.end():]}")
    if (m := re.search(f'(?i)^(?P<前>[^.]*\\b(?:an?|the|one|his|her) (?:[a-z]+ )?[a-z]*{物}) (?:with|that has|that had) (?P<數>\\d+) (?P<片>[a-z]+)(?=[.,])', 身)):
        return (m['片'], f"{m['前']}. There were {m['數']} {m['片']}{身[m.end():]}")
    if (m := re.search(f'(?i)\\b(?:an?|the|one|his|her|their|its) (?:[a-z]+ )?{物} (?:has|had|contains|contained) (?:\\d+|[a-z]+) (?P<片>[a-z]+)(?=[.,])', 身)):
        return (m['片'], 身)
    if re.search(f'(?i)\\b(?:an?|the|one|his|her|their|its) (?:[a-z]+ )?{物} (?:has|had|contains|contained|of) (?:\\d+|[a-z]+) boys and (?:\\d+|[a-z]+) girls\\b', 身):
        return ('children', 身)
    if (m := re.search(f'(?i)\\b\\d[\\d.,]* (?P<單>[a-z]+) of {物}\\b', 身)):
        return (f"{m['單']} of {物}", 身)
    return ()
_沒說哪群 = re.compile('(?i)^what (?P<種>percent|percentage) (?:now )?(?!of\\b|chance\\b)(?P<後>[a-z]+ [^?]+)\\?$')
_機會 = re.compile('(?i)\\b(?:chance|probability|likely)\\b|\\bshare as an? percent|\\bpercent(?:age)? of (?:spins|draws|picks|tries)\\b')
_抽到 = re.compile('(?i)\\b(?:of|that you|to) (?:choos|select|draw|pick|land|gett|pull|grab)[a-z]* (?:on |out )?(?:an? |the |one )?(?:single )?(?P<樣>[a-z]+)\\b')

def _問到哪種(問: str, 份們: list) -> str:
    from .群和份 import 看
    from 整理_群和份 import 基本
    字 = 看(基本(問), 0).全字() | {w.lower() for w in re.findall('[A-Za-z]+', 問)}
    共 = set.intersection(*(set(d['樣'].split()) for d in 份們))
    中 = [d for d in 份們 if {*d['樣'].split()} - 共 <= 字]
    反 = bool(re.search("(?i)\\b(?:not|other than|except)\\b|n't\\b", 問))
    留 = [d for d in 份們 if d not in 中]
    樣 = lambda d: ' '.join((w.upper() if len(w) == 1 else w for w in d['樣'].split() if w not in 共))
    if len(中) == 1:
        return ('not ' if 反 else '') + 樣(中[0])
    return f'not {樣(留[0])}' if len(留) == 1 and len(中) > 1 and (not 反) and (' or ' in 問) else ''

def 補那群(題: str) -> str:
    from . import 群和份
    from 整理_群和份 import 基本
    *身們, 問 = 題文正規.切句(題.strip()) or ['']
    沒說, 機 = (_沒說哪群.match(問), _機會.search(問))
    if not 身們 or not (沒說 or 機) or re.search('(?i)\\b(?:both|then|again|more|fewer|less)\\b', 問):
        return 題
    身, 詞 = (' '.join(身們), 'percentage' if re.search('(?i)percent', 問) else 'fraction')
    讀到 = 群和份.讀全([基本(x) for x in 身們])
    整, 份們 = (next((d['名'] for d in 群和份.語.取欄(讀到, '整')), ''), 群和份.語.取欄(讀到, '份'))
    if 整 and 份們:
        群們 = {w for w in re.findall('[a-z]+', 身) if w != 整 and 詞形.單(w) == 整}
        後 = 沒說['後'] if 沒說 and (not 機) else f'are {種}' if (種 := _問到哪種(問, 份們)) else ''
    elif (抽 := (機 and _抽到.search(問))):
        群們, 後 = ({*re.findall(f"(?i)\\b(?:\\d+|[a-z]+) {抽['樣']} ([a-z]+s)\\b", 身)}, f"are {抽['樣']}")
    else:
        return 題
    return f'{身} What {詞} of the {群們.pop()} {後}?' if len(群們) == 1 and 後 and (not re.search('(?i)\\b(?:or|other)\\b', 後)) else 題

def _好幾個(物: str, 問: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    return any((d['原字'].lower() == 物.split()[-1].lower() and d['單複'] == '多' for d in 語.取欄(接基本行.基本行(問), '詞')))

def _是做的(字: str, 問: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    return 詞形.動詞原形(字.lower()) in ('be', 'do', 'have') or 字.lower() in ('is', 'are', 'was', 'were') or any((d['原字'].lower() == 字.lower() for d in 語.取欄(接基本行.基本行(問), '動')))

def _表上幾筆(行們: list, 物: str) -> list | None:
    import 看表
    幹 = lambda w: 詞形.幹(w) or w
    帳 = 看表.指揮帳(行們)
    叫 = lambda o: str(帳.提過[o].字 if o in 帳.提過 else o).replace('·', ' ').lower().split()
    出 = []
    for f in 帳.事實:
        格 = {'量': (4, 5), '做量': (5, 6), '移轉': (5, 6)}.get(f[0])
        if f[0] in ('升降', '變價', '目標', '比較'):
            return None
        if 格 and 幹(叫(f[格[0]])[-1]) == 幹(物.lower().split()[-1]) and (str(f[格[1]]) != 'x'):
            出.append((' '.join([*叫(f[格[0]])[:-1], 幹(叫(f[格[0]])[-1])]), str(f[格[1]])))
    return 出

def 表上的那一份(行們: list, 問: str):
    m = _問.match(問)
    樣 = re.fullmatch('(?:is|are|was|were) ([a-z-]+)', m['後']) if m else None
    數們 = [n for 名, n in 樣 and _表上幾筆(行們, m['物']) or [] if 名.split()[:-1] == [樣[1]]]
    return int(數們[0]) if len(數們) == 1 and 數們[0].isdigit() else None

def 表上的全部(行們: list, 問: str, 份: str=''):
    m = _問.match(問)
    們 = _表上幾筆(行們, m['物']) if m else None
    if not 們:
        return None
    整 = [n for 名, n in 們 if ' ' not in 名]
    整 = [n for i, n in enumerate(整) if not (len(整) > 1 and i and (n == 份))]
    if len(整) != 1 or 整[0] == 份 or any((' ' in 名 and n != 份 for 名, n in 們)) or (not 整[0].isdigit()):
        return None
    return int(整[0])

def _一路(身: str, 物: str) -> list:
    句們 = 題文正規.切句(身)
    return [f"{' '.join(句們[:k])} How many {物} are there now?" for k in range(1, len(句們) + 1)]

def _有了又(身: str) -> str:

    def 換(m):
        return f"{m['誰']} {m['有']} {m['幾']}. {('The ' if m['冠'] else '')}{m['名']} {m['做']}" if 詞形.動詞原形(m['做'].split()[0]) else m[0]
    return re.sub('(?:^|(?<=[.] ))(?P<誰>(?P<冠>An? |The )?(?P<名>[A-Za-z]+)) (?P<有>has|had) (?P<幾>\\d+ [a-z]+(?: [a-z]+)?),? and (?P<做>(?!has\\b|had\\b)[a-z]+(?:s|ed|ld|ve|st)\\b[^.]*\\.)', 換, 身)
_還在 = '(?: (?P<在>left|still|remaining|now))?(?: (?:in|inside|on) (?:the|his|her|their|its) (?:[a-z]+ ){1,3}?)?'
_問現在 = re.compile(f'(?i)^what (?P<種>fraction|part|percent|percentage) of (?:all )?the (?P<物>[a-z-]+(?: (?!left|still|remaining|now|in|inside|on|are|is)[a-z-]+)?){_還在}(?:,? )?(?:are|is)(?: now)? (?P<樣>[a-z-]+(?: [a-z-]+)?)\\?$')

def _動了幾個(句: str) -> list:
    import 接基本行
    import 螺旋語 as 語
    行 = 接基本行.基本行(句)
    詞, 另外 = ({d['號']: d['原字'].lower() for d in 語.取欄(行, '詞')}, {d['號'] for d in 語.取欄(行, '提到') if d['怎麼'] == '另外'})
    修 = lambda 號: ' '.join((d['修'].lower() for d in 語.取欄(行, '修') if d['號'] == 號))
    return [(f"{修(d['跟'])} {詞[d['跟']]}".strip(), int(d['值']), d['跟'] in 另外) for d in 語.取欄(行, '數') if d['原字'].isdigit() and d['跟'] in 詞]

def 各種現在(題: str) -> tuple:
    *身, 問 = 題文正規.切句(_問的放最後(英文拆接.大數字(題.strip()))) or ['']
    m = _問現在.match(問)
    兩樣 = re.search('\\b\\d+ ([a-z-]+(?: [a-z-]+)?) and \\d+ ([a-z-]+(?: [a-z-]+)?)(?= (?:in|on|inside|for|at)\\b|[.,])', 身[0]) if 身 and m else None
    if not 兩樣:
        return ()
    種們 = [兩樣[1], 兩樣[2]]
    號 = [i for i, x in enumerate(種們) if m['樣'] in (x, x.split()[0]) or (x.split()[0] == x and m['樣'].split()[-1] == x)]
    後來 = [x for 句 in 身[1:] for x in _動了幾個(句)]
    if len(號) != 1 or 種們[0] == 種們[1] or (not 後來) or any((not any(({*名.split()} >= {*k.split()} for k in 種們)) for 名, _, _ in 後來)):
        return ()
    本 = sum((int(x) for x in re.findall('\\d+', 兩樣[0])))
    可能 = {本}
    for _, n, 多 in 後來:
        可能 = {t + d for t in 可能 for d in ((n,) if 多 else (n, -n))}
    return ([f"{' '.join(身)} How many {k} are there now?" for k in 種們], 號[0], 100 if m['種'].lower().startswith('percent') else 1, 可能)

def _現在這種(物: str, 後: str, 身: str) -> tuple:
    m = re.fullmatch('(?:is|are) (?P<種>[a-z-]+)(?: now)?|(?:is|are) now (?P<種二>[a-z-]+)', 後)
    種 = m and (m['種'] or m['種二'])
    名 = 種 and next((x for x in (f'{種} {物}', 種) if re.search(f'(?i)\\b\\d+ {x}\\b', 身)), None)
    if not 名 or (名 == 種 and (not 種.endswith('s'))):
        return ()
    return (f'{身} How many {名} are there now?', f'{身} How many {物} are there now?')
_滿 = re.compile("(?i)^(?:(?:at|in) the end,? )?what (?P<種>fraction|part|percent|percentage) of (?:the |its |his |her )(?P<桶>[a-z]+)(?:'s)?(?: (?:total )?capacity)? (?:is|remains)(?: still| now| currently)? (?P<怎>full|filled|empty|unfilled|unused)(?: with [a-z ]+?)?(?: now| at the end| in the end)?\\?$")

def _滿了幾成(身: str, 問: str) -> tuple:
    from 概念 import 桶裡多少
    if not 身 or not (m := _滿.match(問)) or len((單們 := 桶裡多少.說過的單位(身))) != 1:
        return ()
    (單,), 桶 = (單們, m['桶'])
    份 = f'How many {單} are in the {桶} now?' if m['怎'].lower() in ('full', 'filled') else f'How many more {單} are needed to fill the {桶}?'
    return (f'{身} {份}', f'{身} How many {單} can the {桶} hold?', [], 100 if m['種'].lower().startswith('percent') else 1, True)

def 拆問(題: str) -> tuple:
    *身們, 問 = 題文正規.切句(_問的放最後(英文拆接.大數字(題.strip()))) or ['']
    if (滿的 := _滿了幾成(' '.join(身們), 問)):
        return 滿的
    身, m = (_有了又(' '.join(身們)), _問.match(問))
    from . import 符合條件的數
    if 身 and m and 符合條件的數.問的是號碼(問):
        return (f"{身} How many {m['物']} {m['後']}?", f"{身} How many {m['物']} have a number?", [], 100 if m['種'].lower().startswith('percent') else 1, True)
    if not 身 or not m or _不拆.search(問):
        return ()
    物, 後 = (m['物'], m['後'])
    if ' ' in 後 and (not _是做的(後.split()[0], 問)) and re.search(f'(?i)\\b\\d+ {物} {後.split()[0]}\\b', 身):
        物, 後 = (f'{物} {後.split()[0]}', 後.split(' ', 1)[1])
    倍 = 100 if m['種'].lower().startswith('percent') else 1
    if 物 == 'money':
        句們 = 題文正規.切句(身)
        誰 = re.match('(?:did|does|do|has|have) ((?:the )?[A-Za-z]+) ', 後)
        主人 = {x for x in re.findall('\\b([A-Z][a-z]+) (?:has|had|gets|got|earns|earned)\\b', 身)} - {'He', 'She', 'They'}
        if not 誰 and re.match('(?:is|was) left$', 後) and (len(主人) == 1):
            名 = 主人.pop()
            return (f'{身} How much money {後}?', f'{身} How much money did {名} have at first?', [], 倍, True)
        return (f'{身} How much money {後}?', f'{身} How much money did {誰[1]} have at first?', [f"{' '.join(句們[:k])} How much money does {誰[1]} have now?" for k in range(1, len(句們) + 1)], 倍, False) if 誰 else ()
    清楚 = bool(m['原']) or bool(re.search('\\b(?:left|remain|remains|remaining)$', 後))
    if not _好幾個(物, 問):
        清楚 = True
        if not (換 := _裡面的(物, m['冠'] or '', 身)):
            return ()
        物, 身 = 換
        後 = re.sub('^(?:is|was)\\b', lambda k: 'are' if k[0] == 'is' else 'were', 後)
        頭 = 後.split()[0]
        if 頭.endswith('s') and 頭 not in ('was', 'does', 'has', 'is') and (原 := 詞形.動詞原形(頭)):
            後 = 原 + 後[len(頭):]
        elif 頭 == 'has':
            後 = 'have' + 後[3:]
    if 後.split()[0] in ('did', 'does', 'do') and re.search('\\b(?:have|own|be)\\b(?! left)', 後):
        return ()
    if (現在 := _現在這種(物, 後, 身)):
        return (*現在, [], 倍, True)
    if (種 := re.fullmatch('(?:is|are|was|were) (?P<它>[a-z]+)', 後)) and re.search(f"\\b\\d+ {種['它']}\\b", 身) and 種['它'].endswith('s'):
        return (f"{身} How many {種['它']} were there at first?", f'{身} How many {物} were there at first?', [] if m['原'] else _一路(身, 物), 倍, 清楚)
    if (段 := re.search(' (?:in|on|during) (?:the )?(?:[a-z]+|[A-Z][a-z]+day|[A-Z][a-z]+)$', 後)) and 後.split()[0] in ('did', 'were', 'was') and (len(re.findall(f'\\b\\d+ {物}\\b', 身)) > 1) and re.search(f'{re.escape(段[0])}\\b', 身):
        動 = 詞形.動詞原形(re.findall('[a-z]+', 後[:段.start()])[-1])
        首, *餘 = [s for s in 題文正規.切句(身) if re.search('\\b\\d+\\b', s)]
        做 = lambda s: 動 and any((詞形.動詞原形(w) == 動 for w in re.findall('[a-z]+', s)))
        if re.search(f'\\b\\d+ {物}\\b', 首) and (not 做(首)) and 餘 and all((做(s) for s in 餘)):
            return (f'{身} How many {物} {後}?', f'{身[:身.index(首) + len(首)]} How many {物} are there now?', [], 倍, True)
        全 = f'{身} How many {物} {後[:段.start()]} in total?'
        return (f'{身} How many {物} {後}?', 全, [], 倍, True)
    return (f'{身} How many {物} {後}?', f'{身} How many {物} were there at first?', [] if m['原'] else _一路(身, 物), 倍, 清楚)
_其餘那段 = re.compile(',? and (?:then )?[a-z]+ (?:the rest|the others|all the others|the other [a-z]+)(?: [a-z]+)?(?=\\.)')
_一群人 = ('class', 'team', 'choir', 'club', 'band', 'group', 'crew', 'troop', 'squad', 'camp')
_做的 = '(?:did|does|do) (?P<誰>(?:the |his |her |their )?[A-Za-z]+(?: [A-Z][a-z]+)?) (?P<動>[a-z]+)'

def 切成幾塊(題: str):
    import 接基本行
    import 螺旋語 as 語
    import 題文正規
    *身, 問 = 題文正規.切句(題)
    問的 = {d['原形'] for d in 語.取欄(接基本行.基本行(問), '詞')}
    出 = []
    for 行 in map(接基本行.基本行, 身):
        詞 = {d['號']: d for d in 語.取欄(行, '詞')}
        幾 = {d['跟']: d['值'] for d in 語.取欄(行, '數') if d['怎麼跟'] == '幾個'}
        出 += [(詞[r['號']]['原形'], int(幾[r['誰']])) for r in 語.取欄(行, '角') if r['角色'] == '帶' and r['依據'] == 'into' and (r['號'] in 詞) and (詞[r['號']]['單複'] == '單') and 幾.get(r['誰'], '').isdigit()]
    return 出[0][1] if len(出) == 1 and 出[0][0] in 問的 and (出[0][1] > 1) else None

def _說不清(身: str) -> bool:
    from 基本.查 import 用處的字
    return bool({*re.findall('[a-z]+', 身.lower())} & {*用處的字('沒說幾個'), 'each', 'every', 'other', 'another'})

def _幾種人(身: str, 物: str, 後: str) -> tuple:
    m = re.fullmatch('(?:is|are|was|were) (?:made up of )?(?P<種>[a-z]+(?: [a-z]+)?)', 後)
    if 物 not in _一群人 or not m or (not re.search(f"\\b\\d+ {m['種']}\\b", 身)) or (len(re.findall('\\d+', 身)) < 2):
        return ()
    import 文法部件
    數們 = [(int(x[1]), x[2]) for x in re.finditer('\\b(\\d+) (?:[a-z]+ (?!on\\b|in\\b))?([a-z]+)\\b', 身)]
    叫 = [名 for n, 名 in 數們 if len(數們) > 2 and n * 2 == sum((k for k, _ in 數們)) and ('人' in 文法部件.型別(名))]
    return (f"How many {m['種']} are there?", f"How many {(叫[0] if 叫 else 'people')} are there in all?")

def 列出來的和(題: str):
    身 = 題文正規.切句(英文拆接.大數字(題.strip()))[:-1]
    有數 = [x for x in 身 if re.search('\\d', x)]
    m = re.search('\\d+ [a-z]+(?: [a-z]+)?(?:, \\d+ [a-z]+(?: [a-z]+)?)*,? and \\d+ [a-z]+(?: [a-z]+)?', 有數[0]) if len(有數) == 1 else None
    數 = [int(x) for x in re.findall('\\d+', m[0])] if m else []
    return sum(數) if 數 and len(數) == len(re.findall('\\d+', 有數[0])) else None

def _說清楚(身: str) -> tuple:
    人 = {x for x in re.findall("(?:^|[.] )([A-Z][a-z]+)(?:'s)? (?!were\\b|was\\b|are\\b|is\\b)[a-z]+", 身)} - {'He', 'She', 'They', 'It', 'There', 'The', 'A', 'An', 'Of', 'In', 'On', 'At', 'His', 'Her', 'Coach'}
    身 = re.sub('\\b(\\d+) boys and girls\\b', '\\1 children', 身)
    身 = re.sub(f"(?:^|(?<=[.] ))[A-Z][^.]*? (?:an?|the) ({'|'.join(_一群人)}) of (\\d+ [^.]+)\\.", 'There are \\2 in the \\1.', 身)
    身 = re.sub(' in (?:two|three|four|five|\\d+) (?:different )?(?:colors|sizes|flavors|kinds|shapes)\\b', '', 身)
    身 = re.sub('\\b(?:all )?the others\\b', 'the rest', 身)
    if len(re.findall((時 := ' this (?:spring|summer|fall|autumn|winter|season|month|week|year)\\b'), 身)) == 1:
        身 = re.sub(時, '', 身)
    人 = 人 or {*re.findall("\\b([A-Z][a-z]+)'s\\b", 身)}
    if len(人) != 1:
        return (身, '')
    名, = 人
    return (re.sub('(?:^|(?<=[.] ))(?:He|She)\\b', 名, 身), 名)

def _本來(身: str, 物: str) -> list:
    from 基本.查 import 動作類
    from 常識 import 結果
    句們 = 題文正規.切句(身)
    k = next((i for i, x in enumerate(句們) if re.search(f'\\b\\d+ (?:[a-z-]+ )?{物}\\b', x)), None)
    進 = lambda x: any((動作類(v) in ('拿到', '用錢換進來', '做出') for w in re.findall('[a-z]+', x) if (v := 詞形.動詞原形(w)) and w != v)) and re.search('\\d', x) and (not {結果.原字(w) for w in re.findall('[a-z]+', x)} & 結果.對錯字())
    又說 = lambda x: re.search(f'\\b(?:has|have|had|is|are|was|were) \\d+ (?:[a-z-]+ )?{物}\\b', x)
    if k is None or any((進(x) or 又說(x) for x in 句們[k + 1:])):
        return []
    做 = re.match(f'([A-Z][a-z]+) ([a-z]+) \\d+ (?:[a-z-]+ )?{物}\\b', 句們[k])
    原 = 詞形.動詞原形(做[2]) if 做 else None
    return [f"{' '.join(句們[:k + 1])} How many {物} {問}?" for 問 in ('were there at first', 'are there now', *([f'did {做[1]} {原}'] if 原 else []))]

def _全部怎麼問(身: str, 物: str, 問誰: str, 事們: list) -> list:
    from 常識 import 結果
    問們 = []
    for 事 in 事們:
        卡 = 結果.表()['事'][事]
        結 = {f for 們 in 卡['結果'].values() for w in 們 for f in (*詞形.詞形們(w), w + 'ly')}
        只全 = ' '.join((x for x in 題文正規.切句(身) if not 結 & {*re.findall('[a-z]+', x)}))
        for 文 in (身, 只全):
            動們 = [v for v in 卡['全部'] if re.search(f"\\b(?:{'|'.join(sorted(詞形.詞形們(v)))})\\b", 文)]
            名們 = {*re.findall(f'\\b\\d+ ((?:[a-z-]+ )?{物})\\b', 文)}
            問們 += [f'{文} How many {名} {問誰} {v} in all?' for v in 動們 or 卡['全部'][:1] for 名 in {物, *名們}] if 文 and (文 is 身 or 名們) else []
        問們 += _本來(只全, 物) if 只全 else []
    return 問們

def 別的問法(題: str) -> tuple:
    from 概念 import 一張考卷
    *身們, 問 = 題文正規.切句(一張考卷.照題(_問的放最後(英文拆接.大數字(題.strip())))) or ['']
    m = _問.match(問)
    if not 身們 or not m or _不拆.search(問) or _說不清(' '.join(身們).replace('the others', '').replace('the other', '')):
        return ()
    if not re.search('(?<![/\\d.])\\d+(?![/\\d%.]| percent)', re.sub('\\.(?= |$)', ' ', ' '.join(身們))):
        return ()
    from 常識 import 結果
    原身, 人 = _說清楚(' '.join(身們))
    身 = _其餘那段.sub('', ' '.join((x for x in 題文正規.切句(原身) if 'the rest' not in x or _其餘那段.search(x))))
    物, 後, 倍 = (m['物'], m['後'], 100 if m['種'].lower().startswith('percent') else 1)
    if (裡 := re.match('(?:in|on|at|of) (?:the|an?|his|her|their|this) (?P<哪>[a-z]+) (?=(?:are|were|is|was|did|does|do|has|have)\\b)', 後)) and re.search(f"\\b{裡['哪']}\\b", 身):
        物, 後 = (裡['哪'] if 裡['哪'] in _一群人 and re.fullmatch('(?:are|were) [a-z ]+', 後[裡.end():]) else 物, 後[裡.end():])
    if (的 := re.match('of ([a-z]+) ', 後)) and re.search(f'\\b\\d+ {物} of {的[1]}\\b', 身):
        物, 後 = (f'{物} of {的[1]}', 後[的.end():])
    if re.match('(?:does|do|did) [A-Za-z ]+ (?:have|own)\\b(?! left)', 後):
        return ()
    if (人們 := _幾種人(身, 物, 後)):
        return ([f'{原身} {人們[0]}'], [f'{身} {人們[1]}'], 倍)
    if ' ' in 後 and (not _是做的(後.split()[0], 問)) and re.search(f'(?i)\\b\\d+ (?:[a-z]+ )?{物} {後.split()[0]}\\b', 身):
        物, 後 = (f'{物} {後.split()[0]}', 後.split(' ', 1)[1])
    if not _好幾個(物, 問):
        if not (換 := _裡面的(物, m['冠'] or '', 原身)):
            return ()
        物, 原身 = 換
        身, 後 = (原身, re.sub('^(?:is|was)\\b', lambda k: 'are' if k[0] == 'is' else 'were', 後))
    做, 尾 = (re.match(_做的, 後), 後.split()[-1])
    事們 = [k for k, 卡 in 結果.表()['事'].items() if (詞形.幹(物.split()[-1]) or 物) in 卡['東西']]
    題叫 = next(iter(re.findall('\\b\\d+ (questions|problems|words)\\b', 身)), '')
    是對錯 = 結果.原字(尾) in 結果.對錯字()
    if (是對錯 or 尾 == 'miss') and 人 and (題叫 or '考題' in 事們):
        題叫 = 題叫 or 物
        原 = [結果.原字(尾)] if 是對錯 else ['wrong']
        份們 = [f'{原身} How many {物} {後}?'] + [f'{原身} How many {題叫} did {人} {v} {w}?' for w in 原 for v in ('get', 'answer', 'spell') if v == 'get' or re.search(f'\\b{v}', 身)]
        return (份們, _全部怎麼問(身, 題叫, f'did {人}', ['考題']), 倍)
    if 做:
        問誰 = f"{後[:做.start('誰')]}{做['誰']}"
        份們 = [f'{原身} How many {物} {後}?'] + ([f'{原身} How many goals {後}?'] if '投球' in 事們 and 做['動'] == 'score' else [])
        return (份們, _全部怎麼問(身, 物, 問誰, 事們) if 事們 else _本來(身, 物), 倍)
    if 人 and (中 := re.fullmatch('(?:hit|hits|reached|reach) (the [a-z]+)', 後)) and re.search(f'\\b{中[1]} \\d+ times\\b', 身):
        return ([f"{原身} How many times did {人} {詞形.動詞原形(後.split()[0]) or 'hit'} {中[1]}?"], _本來(身, 物), 倍)
    if (種 := re.fullmatch('(?:are|were) ([a-z]+)', 後)) and 種[1] not in ('left', 'gone'):
        份們, 全們 = ([f'{原身} How many {物} {後}?', f"{原身} How many {(種[1] if 種[1].endswith('s') else 種[1] + ' ' + 物)} are there?"], [f'{身} How many {物} are there in all?'])
        if 人 and 種[1].endswith('s') and re.search(f'\\b\\d+ {種[1]}\\b', 身) and (動 := re.match(f'{人} ([a-z]+) \\d', 身)) and (原 := 詞形.動詞原形(動[1])):
            份們, 全們 = ([f'{原身} How many {種[1]} did {人} {原}?'], [f'{身} How many {物} did {人} {原} in all?'])
        return (份們, 全們, 倍)
    return ([f'{原身} How many {物} {後}?'], _本來(身, 物), 倍)

def 有一種沒說(題: str) -> str:
    *身們, 問 = 題文正規.切句(題.strip()) or ['']
    身 = ' '.join(身們)
    沒 = re.search('\\b(?:some|several|a few|many) (?:[a-z]+ )?(?!of\\b|more\\b)([a-z]+s)\\b', 身)
    if not _問.match(問) or not 沒 or (not re.search('\\d', 身)) or re.search(f'\\b{沒[1]} (?:are|were) \\d', 身):
        return ''
    return f'{沒[0]} 有幾個沒說'
