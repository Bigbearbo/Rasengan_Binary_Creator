# -*- coding: utf-8 -*-
import re
import 題文正規
_名 = '[A-Z][a-z]+'
_接的動詞 = '(?=(?:has|have|had|holds?|held|contains?|contained|is|was|costs?|weighs?|weighed|got|gets)\\b)'

def 空的就是零個(題: str) -> str:
    import 詞形
    *身, 問 = 題文正規.切句(題) or ['']
    if not (q := re.match('How many ([a-z]+)\\b', 問)) or not any(('empty' in s for s in 身)):
        return 題
    式 = re.compile('(?:(?P<每>Each|Every)(?: of the)?|All (?:of )?(?:the )?) ?(?P<名>[a-z]+(?: [a-z]+)?) (?:is|are|was|were) empty\\.$')

    def 換(m) -> str:
        名 = m['名']
        return m[0] if q[1] == 名.split()[-1] or 詞形.單(q[1]) == 詞形.單(名.split()[-1]) else f"{m['每'] or 'Each'} {' '.join([*名.split()[:-1], 詞形.單(名.split()[-1])])} has 0 {q[1]}."
    新 = [式.sub(換, s) for s in 身]
    return ' '.join([*新, 問]) if 新 != 身 else 題

def 哪一批的每一個(題: str) -> str:
    import 接基本行
    import 數詞
    import 螺旋語 as 語
    import 詞形
    *身, 問 = 題文正規.切句(題) or ['']
    數字 = '|'.join(['\\d+', *數詞.整數詞()])
    批 = re.compile(f'(?i)(?<![\\w$.])(?P<幾>{數字}) (?P<樣>[a-z]+(?: [a-z]+)?) (?P<名>[a-z]+)\\b')
    單 = lambda w: 詞形.幹(w.lower()) or w.lower()
    候: dict = {}
    for k, 句 in enumerate(身):
        東西 = {d['原字'].lower() for d in 語.取欄(接基本行.基本行(句), '詞')}
        for m in 批.finditer(句):
            樣, 名 = (m['樣'], m['名'])
            if 名.lower() not in 東西 and ' ' in 樣:
                樣, 名 = 樣.split()
            if {*樣.lower().split()} & (東西 | {'each', 'every'}):
                continue
            if 名.lower() in 東西:
                候.setdefault(單(名), []).append((k, m.start(), 樣.lower(), m['幾'].lower() in ('1', 'one')))
    for 名, 批們 in 候.items():
        if len(批們) < 2 or len({樣 for *_, 樣, _ in 批們}) != len(批們):
            continue
        每 = re.compile(f'(?i)\\b(?P<每>each|every)(?= (?P<名>{re.escape(名)}\\b))')
        那 = re.compile(f'\\b(?P<每>[Tt]he|[Ii]n the)(?= (?P<名>{re.escape(名)}\\b))')
        說的 = [(k, m.start(), m.end(), 那個) for k, 句 in enumerate(身) for 規, 那個 in ((每, False), (那, True)) for m in 規.finditer(句)]
        歸 = [(處, max((b for b in 批們 if b[:2] < 處[:2]), default=None)) for 處 in 說的]
        if any((b is None or (處[3] and (not b[3])) for 處, b in 歸)) or len((說到 := {b for _, b in 歸})) < 1 or {*批們} - 說到 - {max(批們)} or len(re.findall(f'(?i)\\b(?:{數字}) {re.escape(名)}', ' '.join(身))):
            continue
        for (k, _, 尾, _), b in sorted(歸, reverse=True):
            身[k] = f'{身[k][:尾]} {b[2]}{身[k][尾:]}'
        return ' '.join([*身, 問])
    return 題

def 誰的什麼(題: str) -> str:
    句們 = 題文正規.切句(題)
    出 = []
    for k, 句 in enumerate(句們):
        前文 = ' '.join(出)
        物們 = set(re.findall(f"\\b{_名}'s ([a-z]+) {_接的動詞}", 前文 + ' ' + 句))
        if len(物們) == 1 and (前文 or k):
            物 = next(iter(物們))
            句 = re.sub(f"(^|, and |, while |, but |; )({_名}'s) {_接的動詞}", f'\\1\\2 {物} ', 句)
            句 = re.sub(f"\\b(as|than|of) ({_名}'s)(?=[.,?]|$)", f'\\1 \\2 {物}', 句)
        出.append(句)
    return ' '.join(出) if 出 != 句們 else 題

def _場() -> re.Pattern:
    import 數詞
    import 編號
    動 = '(?:enter|start|begin|began|finish|end|open|win|won|lose|lost)(?:s|es|ed|ing)?'
    return re.compile(f"(?i)(?P<前>^|[.?!] |\\b(?:in|of|to|by|on|for|from|than|with|into|then|after|during|before|{動}) )(?P<場>{'|'.join(編號.場次())}) (?P<幾>\\d+|{'|'.join(數詞.個)})(?=[.,?]| (?:and|with|to|than|but|had|has|was|did|alone|only|as|is)\\b)")

def 第幾場們(題: str) -> set:
    return {m.start('幾') for m in _場().finditer(題)}

def 第幾場(題: str) -> str:
    import 數詞

    def 換(m):
        幾 = int(m['幾']) if m['幾'].isdigit() else 數詞.個.get(m['幾'].lower(), 0)
        if not 0 < 幾 < len(數詞.第幾字):
            return m[0]
        return m['前'] + ('The ' if m['場'][0].isupper() else 'the ') + f"{數詞.第幾字[幾]} {m['場'].lower()}"
    return _場().sub(換, 題)
_一把 = re.compile('\\b(?:a|another) (?P<把>handful|bunch|fistful|armful|pile|batch) of (?=\\d+ [a-z])')
_所以 = re.compile('(?<=[a-z\\d]), (?:and )?so (?P<誰>he|she|they|[A-Z][a-z]+) (?=[a-z]+)')
_從幾個裡 = re.compile('(?P<頭>(?:^|(?<=[.!?] )))(?P<主>[A-Z][a-z]+|The [a-z]+) (?P<動>[a-z]+) (?P<n>\\d+) (?P<物>[a-z]+) (?P<從>from|out of) (?:a|the) (?P<器>[a-z]+) (?:of|with|holding|containing) (?P<m>\\d+)(?: (?P=物))?(?=[ .,])')
_她丟的 = re.compile('(?P<頭>(?:^|(?<=[.!?] )))(?P<主>[A-Z][a-z]+) (?P<動>[a-z]+) (?P<n>\\d+) of the (?P<m>\\d+) (?P<物>[a-z]+) (?:that |which )?(?:he|she) (?:had )?(?P<前>lost|borrowed|bought|found|dropped|misplaced|picked|made|baked)\\.')
_欠 = re.compile('(?P<主>[A-Z][a-z]+) (?:owe[sd]|still owes) (?P<誰>[A-Z][a-z]+) (?P<n>\\d+) (?P<物>(?!dollars|cents)[a-z]+)\\.')
_還幾個 = re.compile('\\b(?P<動>took|takes|brought|brings|gave|gives|sent|sends|put|puts|dropped|tossed|carried) (?P<n>\\d+) back\\b|\\b(?P<動二>took|takes|brought|brings|gave|gives|sent|sends|put|puts) back (?P<n二>\\d+)(?=[.,])')
_做好的 = re.compile('\\b(?:completed|finished) (?P<物>[a-z]+s)\\b(?! (?:are|is|were|was) (?:completed|finished))')

def 做好的那些(題: str) -> str:
    import 詞形
    from 基本.查 import 動作類
    if not (m := _做好的.search(題)) or re.search('(?i)\\b(?:unfinished|incomplete|uncompleted|not|half|partly|almost)\\b', 題):
        return 題
    單 = 詞形.幹(m['物']) or m['物']
    做 = [k for k in re.finditer('\\b([a-z]+) (?:an?|one|\\d+|[a-z]+) (?:[a-z]+ )?([a-z]+)\\b', 題[:m.start()]) if (詞形.幹(k[2]) or k[2]) == 單 and 動作類(詞形.動詞原形(k[1]) or k[1]) == '做出']
    return _做好的.sub(lambda k: k['物'] if k['物'] == m['物'] else k[0], 題) if 做 else 題
_群裡的幾個 = re.compile('(?:^|(?<=[.!?] ))(?P<n>\\d+|[A-Z][a-z]+) (?P<物>[a-z]+) (?:from|in|out of) (?P<器>an? [a-z]+) of (?P<m>\\d+|[a-z]+)(?: (?:(?P=物)|people))? (?=(?P<動>[a-z]+)\\b)')

def 群裡的幾個(題: str) -> str:
    import 數詞
    import 詞形
    是數 = lambda w: w.isdigit() or w.lower() in 數詞.個

    def 換(m):
        return f"{m['n']} of the {m['m']} {m['物']} in {m['器']} " if 是數(m['n']) and 是數(m['m']) and 詞形.查動詞(m['動']) and ((詞形.幹(m['物']) or m['物']) != m['物']) else m[0]
    return _群裡的幾個.sub(換, 題)

def 一句話說兩件(題: str) -> str:
    題 = 下一個什麼(做好的那些(群裡的幾個(題)))
    題 = _一把.sub(lambda m: m[0] if len(re.findall(f"\\b{m['把']}", 題)) > 1 else '', 題)
    題 = _所以.sub(lambda m: f". {m['誰'][:1].upper()}{m['誰'][1:]} ", 題)
    題 = _從幾個裡.sub(lambda m: f"There were {m['m']} {m['物']} in the {m['器']}. {m['主']} {m['動']} {m['n']} {m['物']} {m['從']} the {m['器']}", 題)
    題 = _她丟的.sub(lambda m: f"{m['主']} {m['前']} {m['m']} {m['物']}. {m['主']} {m['動']} {m['n']} {m['物']}.", 題)
    題 = _欠.sub(lambda m: f"{m['主']} borrowed {m['n']} {m['物']} from {m['誰']}.", 題)
    物們 = {m[1] for m in re.finditer('\\b\\d+ (?:[a-z]+ )??([a-z]+s)\\b', 題)}
    if len(物們) == 1 and _還幾個.search(題):
        import 詞形
        物 = 物們.pop()
        叫 = lambda n: 詞形.幹(物) or 物 if n == '1' else 物
        題 = _還幾個.sub(lambda m: f"{('put' if m['動'] in ('dropped', 'tossed') else m['動'])} {m['n']} {叫(m['n'])} back" if m['n'] else f"{m['動二']} back {m['n二']} {叫(m['n二'])}", 題)
    return 題

def 還在做的(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.fullmatch('(?P<前>How many [a-z]+ (?:are|were) (?:still )?left) (?P<做>[a-z]+ing\\b[a-z ]*)\\?', 問)
    做們 = re.findall('\\b(?:\\d+|some|the) [a-z]+ (?:(?:is|are|were|who are|who were) )?([a-z]+ing\\b[a-z ]*)', ' '.join(身))
    return f"{' '.join(身)} {m['前']}?" if m and [x.strip() for x in 做們] == [m['做'].strip()] else 題

def _別場(尾: str, 玩的: set) -> bool:
    import 詞形
    from 大類小類 import 是一種
    if re.search('\\b(?:another|other|different)\\b', 尾):
        return True
    if not (m := re.search('\\b(?:the|a|an|that|this|their) ((?:[a-z]+ )*?[a-z]+)(?= (?:in|on|at|when|after|before|because|and|to|early)\\b|$)', 尾.strip())):
        return False
    *修, 頭 = [詞形.幹(w) or w for w in m[1].split()]
    return bool({*修} - 玩的) or (頭 not in 玩的 and (not any((是一種(頭, x) for x in ('game', 'contest', 'activity', 'group')))))

def 做事的人(題: str) -> str:
    import 詞形
    們 = list(re.finditer('\\b(?:\\d+|x) (?P<誰>[a-z]+) (?:who (?:are|were) )?(?P<動>[a-z]+ing)\\b', 題))
    if len(們) != 1 or not (原 := 詞形.動詞原形(們[0]['動'])) or 原 == 們[0]['動']:
        return 題
    幹, 誰 = (們[0]['動'][:-3], 們[0]['誰'])
    人們 = re.compile(f'\\b(?:{幹}|{原}e?)(?:er|or|r)s\\b')
    處 = [m for m in 人們.finditer(題)]
    if not 處 or 處[0].start() < 們[0].end() or re.search(f'\\b(?:are|were|has|have|had|other|more|new|another) (?:\\d+ )?(?:other |more |new )?{處[0][0]}\\b', 題[:處[0].end()]):
        return 題
    玩的 = {詞形.幹(w) or w for w in re.findall('[a-z]+', re.split('[.,?!]', 題[們[0].end():])[0])}
    if any((_別場(re.split('[.,?!]', 題[m.end():])[0], 玩的) for m in 處)):
        return 題
    return 人們.sub(誰, 題)
_關於 = re.compile('(?P<前>\\b(?:\\d+|many|more|fewer) )(?P<物>[a-z]+s) about (?P<哪>[a-z]+)(?=[.,?]| (?:and|than|on|in|at|does|do|did|has|have|are|were|to|from)\\b)')

def 關於什麼的(題: str) -> str:
    import 詞形
    return _關於.sub(lambda m: f"{m['前']}{詞形.幹(m['哪']) or m['哪']} {m['物']}", 題)
_他的 = re.compile(f"(?P<幾>\\d+|[Hh]alf|[Ss]ome|[Aa]ll|[Mm]ost) of (?P<誰>his|hers|theirs|{_名}'s)(?= (?:to|away|back|on|in|at|for|and|yesterday|today)\\b|[.,?])")

def 他的什麼(題: str) -> str:
    出 = []
    for 句 in (句們 := 題文正規.切句(題)):
        物們 = set(re.findall('\\b\\d+ (?:[a-z]+ )??([a-z]+s)\\b', ' '.join(出)))
        出.append(_他的.sub(lambda m: f"{m['幾']} of { {'hers': 'her', 'theirs': 'their'}.get(m['誰'], m['誰'])} {next(iter(物們))}", 句) if len(物們) == 1 else 句)
    return ' '.join(出) if 出 != 句們 else 題
_幾 = '\\d[\\d,.]*'
_時 = '(?:second|minute|hour|day|week|month|year)'

def 一趟多長(題: str) -> str:
    import 單位換算
    *身, 問 = 題文正規.切句(題) or ['']
    if 身 or not (m := re.fullmatch(f'At (?P<快>{_幾}) (?P<單>[a-z]+) (?:per|an?|each|every) (?P<時>{_時}), how (?:long|many (?P<問>{_時})s) (?:does|did|will|would) (?:(?:an?|the|his|her|their) (?P<長>{_幾})[- ](?P<單二>[a-z]+) [a-z]+ take|it take to [a-z]+ (?P<長二>{_幾}) (?P<單三>[a-z]+))\\?', 問)):
        return 題
    單, 二, 長 = (m['單'], m['單二'] or m['單三'], m['長'] or m['長二'])
    if 單.rstrip('s') != 二.rstrip('s') and (not (單 == 'feet' and 二 == 'foot')):
        return 題
    from 基本.查 import 查行
    動 = 'go' if 查行.量什麼(單位換算.數後單位(單.rstrip('s')) or '') == '長度' or 單 == 'feet' else 'do'
    誰 = 'A car goes' if 動 == 'go' else 'A person does'
    return f"{誰} {m['快']} {單} per {m['時']}. How many {m['問'] or m['時']}s does it take to {動} {長} {單}?"
_變成的 = {'cut', 'divided', 'split', 'sliced', 'broken', 'turned', 'made', 'sorted', 'sawed', 'chopped', 'separated', 'put', 'melted', 'folded'}
_在的字 = '(?:live|lives|lived|grow|grows|grew|stand|stands|stood|sit|sits|sat|hang|hangs|hung|lie|lies|lay|rest|rested|dwell|swim|swam|float|floated|roost|roosted|nest|nested)'

def 在那裡(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.fullmatch(f"(?P<頭>How many [a-z]+(?: [a-z]+)?) (?P<還>still )?(?P<動>{_在的字}) (?P<後>(?:in|on|at|inside|under) (?:(?:the|his|her|their|its) |{_名}'s )[a-z]+(?: [a-z]+)?(?: now)?)\\?", 問)
    if not 身 or not m:
        return 題
    import 詞形
    原 = lambda w: 詞形.動詞原形(w) or w
    if any((原(w) == 原(m['動']) for w in re.findall('[a-z]+', ' '.join(身)))):
        return 題
    return ' '.join([*身, f"{m['頭']} are {m['還'] or ''}{m['後']}?"])
_何時 = '(?: now| then| at first| today| after [^?]+)?'

def 繞一整圈(題: str) -> str:
    if re.search('(?i)\\b(?:square|rectang\\w*|triang\\w*|circ\\w*|field|park|yard|garden|plot|lot|enclosure|path|sign|board|track|courtyard)\\b', 題) and (not re.search('(?i)\\bborder\\b[^.?!]*\\bwide\\b', 題)):
        題 = re.sub('(?i)\\b(?:the )?(?:total |entire |whole |full )?(?:length|distance) of its (?:entire |whole |outer |full )?(?:boundary|outline|border)\\b', 'its perimeter', 題)
        題 = re.sub('(?i)(?<=\\bits )(?:entire |whole |outer |full )?(?:boundary|outline)(?: length)?\\b', 'perimeter', 題)
        if not re.search('(?i)\\b(?:per hour|per minute|per second|speed|hours?|minutes?|seconds?)\\b', 題):
            題 = re.sub('(?i)\\bHow far is (?:one|a) (?:complete |full )?(?:circuit|lap)(?: around (?:it|the [a-z ]+))?( in [a-z]+)?\\?', 'What is its perimeter\\1?', 題)
    句們 = 題文正規.切句(題)
    for k, 句 in enumerate(句們[1:], 1):
        m = re.fullmatch('(.*?\\b(?:fence|fencing|hedge|wall|rope) (?:goes|runs|is built|is put|stands) )(?:all the way |completely )?around(?: it)?,? except for (.+)\\.', 句)
        地 = re.match('(?:A|An|The|His|Her) (?:[a-z]+ ){0,2}?([a-z]+) (?:is|measures|has) \\d', 句們[k - 1])
        if m and 地:
            門 = re.sub('\\b(an?|one) ((?:[a-z]+ )?(?:gate|opening|gap|entrance|door)) (?:that is )?(\\d[\\d.]*) (?:(meter)s|(yard)s|(f)eet) wide$', lambda x: f"a {x[3]}-{x[4] or x[5] or 'foot'} {x[2]}", m[2])
            句們[k] = f'{m[1]}around the {地[1]} except for {門}.'
            return ' '.join(句們)
    return 題

def 還有幾杯(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.fullmatch('(?:About )?[Hh]ow much (?:of the )?(?P<物>[a-z]+(?: [a-z]+)?) (?P<助>is|was|does|did|do|will)(?P<後> [^?]*?)?\\?', re.sub(' (?:remains?|remained)\\?$', ' is left?', 問))
    if not m or not 身 or (not re.search('\\b(?:left|now|remaining|remain|over|have|has)\\b', m['後'] or '')):
        return 題
    import 單位換算
    import 尺寸句
    文 = ' '.join(身)
    單們 = {x[1].lower() for x in re.finditer(f"\\b\\d[\\d./,]* ([a-z]+) of {re.escape(m['物'])}\\b", 文)}
    if 尺寸句.是圍物(m['物']):
        單們 |= {(x[1] or x[2]).lower() for x in re.finditer(f"\\b{re.escape(m['物'])} (?:(?:that )?(?:is|was|measures|measuring) )?\\d[\\d./,]* ([a-z]+) long\\b|\\b\\d[\\d./,]*-([a-z]+)(?:-long)? {re.escape(m['物'])}\\b", 文)}
    if len(單們) != 1 or re.search(f"\\b\\d[\\d./,]* {re.escape(m['物'])}s?\\b", 文):
        return 題
    from 詞形通用 import 生
    單 = 單們.pop()
    u = 單位換算.單位(單)
    if not u or u.dim in ('時間', '錢'):
        return 題
    身 = [re.sub(f"\\b({單}) of (?:this|the|that|her|his|their|its) (?={re.escape(m['物'])}\\b)", '\\1 of ', re.sub(f'\\b(\\d[\\d./,]* {單}) of it\\b', '\\1', x)) for x in 身]
    複 = 單 if 單 in ('feet', 'inches') or not re.search('[aeiou]', 單) or 單.endswith('s') else 生(單, 'n', '複')
    return ' '.join([*身, f"How many {複} of {m['物']} { {'is': 'are', 'was': 'were'}.get(m['助'], m['助'])}{m['後'] or ''}?"])

def 多大換個寫法(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    數 = '\\d+(?:\\.\\d+)?'
    盒 = re.compile(f'((?:A|An|The) (?:rectangular (?:box|block|prism|solid)|box|block)) (?:has|with) (?:sides?|edges|dimensions)(?: lengths)?(?: of)? ({數})(?: ([a-z]+))?, ({數})(?: \\3)?,? and ({數}) ([a-z]+)\\.')
    身 = [f'{m[1]} is {m[2]} {m[6]} by {m[4]} {m[6]} by {m[5]} {m[6]}.' if (m := 盒.fullmatch(x)) else x for x in 身]
    m = re.fullmatch(f'How many ((?:[a-z]+ )?(?:tiles|squares|bricks|stones|mats|sheets)) (?:(?:will|would|can|do|does) )?(?:it take to )?(?:are needed to |are required to )?(?:cover|fill) (an?) ((?:[a-z]+ ){{0,2}}[a-z]+?)(?: of size| that is| measuring| that measures| which is)? ({數} [a-z]+ by {數} [a-z]+)(?:,? (?:without (?:any )?(?:gaps|overlaps?)(?: or (?:gaps|overlaps?))?|completely|exactly))?\\?', 問)
    if m and 身:
        return ' '.join([*身, f'{m[2].upper()[0]}{m[2][1:]} {m[3]} is {m[4]}.', f'How many {m[1]} are needed to cover the {m[3]}?'])
    return ' '.join([*身, 問]) if any((盒.fullmatch(x) for x in 題文正規.切句(題))) else 題

def 剪下來那段(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if (m := re.fullmatch('(How many [a-z]+) (was|is) ((?:the|his|her|its) [a-z]+|it) ([a-z]+ed|cut) by\\?', 問)):
        return ' '.join([*身, f'By {m[1][0].lower()}{m[1][1:]} {m[2]} {m[3]} {m[4]}?'])
    段 = re.fullmatch('How long (?:is|was) the (?:(?P<掉>(?:cut|cut-off|removed) (?:piece|part)|(?:piece|part) (?:that was )?(?:cut off|removed))|(?:remaining|leftover|other|rest of the) (?:piece|part|(?P<甲>[a-z]+)))\\?|How much (?:of the )?(?P<乙>[a-z]+) (?:is|was|remains|remained) ?(?:left|remaining)?(?: over)?\\?', 問)
    文 = ' '.join(身)
    有長 = {(m[1].lower(), m[2]) for m in re.finditer('\\b(?:[Aa]n?|[Tt]he|[Hh]is|[Hh]er) (?:[a-z]+ )?([a-z]+) (?:is|was|measures|measured|measuring) \\d[\\d./]* ([a-z]+)(?: long\\b|(?= )|(?=\\.))', 文)}
    if not 段 or len(有長) != 1 or len(re.findall('\\b(?:cut|cuts|trimmed|trims|removed|removes|snipped|snips|chopped|sawed)\\b', 文)) != 1 or re.search('\\b(?:pieces|parts|each|every)\\b', 文):
        return 題
    from 基本.查 import 查行
    import 單位換算
    物, 單 = 有長.pop()
    if 查行.量什麼(單位換算.數後單位(單) or '') != '長度' or (段['甲'] or 段['乙'] or 物) != 物:
        return 題
    return ' '.join([*身, f'How many {單} were cut off?' if 段['掉'] else f'How long is the {物} now?'])

def 多長多重(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.fullmatch(f'How (?P<多>long|heavy) (?P<助>is|was|will) (?P<誰>(?:the|his|her|its|their) [a-z]+(?: [a-z]+)?|it|he|she|{_名})(?P<be> be)?(?P<尾>{_何時})\\?', 問)
    if not 身 or not m or (m['助'] == 'will') != bool(m['be']):
        return 題
    from 基本.查 import 查行
    import 單位換算
    文 = ' '.join(身)
    if m['多'] == 'long' and re.search('(?i)\\bmap\\b', 文):
        from 換算說法 import 比例尺
        if 比例尺(題) != 題:
            return 題
    樣 = '\\d ([a-z]+) long\\b' if m['多'] == 'long' else '\\bweigh(?:s|ed)? \\d[\\d.,]* ([a-z]+)\\b'
    們 = {w for w in re.findall(樣, 文) if 查行.量什麼(單位換算.數後單位(w) or '') == ('長度' if m['多'] == 'long' else '重量')}
    if len(們) != 1:
        return 題
    單, 助 = (們.pop(), m['助'])
    新 = f"How many {單} long {助} {m['誰']}{m['be'] or ''}{m['尾']}?" if m['多'] == 'long' else f"How many {單} { {'is': 'does', 'was': 'did'}.get(助, 助)} {m['誰']} weigh{m['尾']}?"
    return ' '.join([*身, 新])

def 過了多久(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.fullmatch(f'(?P<前>How (?:tall|high|deep|wide|many [a-z]+ (?:long|tall|high|deep|wide) )(?:is|was|will|does|did)? ?[^?]*?|How many [a-z]+ (?:does|did|will) [^?]+? weigh) (?:after|in) (?P<久>(?:\\d+|an?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve) {_時}s?)\\?', 問)
    if len(身) < 2 or not m or (not re.search(f'\\d[\\d.,]* [a-z]+ (?:every|each|per|an?) {_時}\\.$', 身[-1])) or re.search(f'\\bfor (?:\\d+|[a-z]+) {_時}s?\\b', 身[-1]):
        return 題
    前 = re.sub(' will (.+?) be$', ' is \\1', m['前'])
    前 = re.sub('^(How .*?) was ', '\\1 is ', re.sub('^(How many [a-z]+) (?:did|will) ', '\\1 does ', 前))
    return ' '.join([*身[:-1], f"{身[-1][:-1]} for {m['久']}.", f'{前} now?'])

def 留在那裡(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    文 = ' '.join(身)
    if (還 := re.fullmatch('(How many [a-z]+(?: [a-z]+)?) (?:are|were) (?:still|left) (?:on display|in stock|on hand|available|for sale)\\?', 問)):
        return ' '.join([*身, f'{還[1]} are left?']) if 身 else 題
    m = re.fullmatch('(?P<頭>How many [a-z]+(?: [a-z]+)?) (?:stayed|remained) (?P<處>(?P<介>in|on|at|inside|beside|near|by|under|behind) (?:the|his|her|their|its) [a-z]+(?: [a-z]+)?)\\?', 問)
    if not 身 or not m or re.search('\\b(?:stay|stays|stayed|remain|remains|remained)\\b', 文):
        return 題
    if m['介'] in ('in', 'on', 'at', 'inside'):
        return ' '.join([*身, f"{m['頭']} are left {m['處']}?"])
    return ' '.join([*身, f"{m['頭']} are left?"]) if m['處'] in 文 else 題

def 裝好的(題: str) -> str:
    import 詞形
    m = re.search('(?i)(how many [a-z]+(?: [a-z]+)?) (?:are|were) ([a-z]+ed) (in total|in all|altogether)\\?$', 題)
    if not m or not re.search('(?i)\\beach\\b', 題[:m.start()]) or (詞形.動詞原形(m[2]) or m[2]) not in {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', 題[:m.start()])}:
        return 題
    if re.search(f'(?i)\\b{re.escape(m[1].split()[-1])} (?:per|an?|each|every) {_時}\\b', 題[:m.start()]):
        return 題
    return f'{題[:m.start()]}{m[1]} are there {m[3]}?'

def 裡面是哪裡(題: str) -> str:
    import 文法部件
    m = re.search('(?i)\\bthere (?:was|were|is|are) [^.,?]*?\\d[^.,?]*? (inside)(?=[.,])', 題) or re.search('(?i)\\bhow (?:much|many)\\b[^.,?]*? (?:is|are|was|were) (inside)(?=(?: now)?\\?$)', 題)
    裝 = {w for w in re.findall("\\b(?:[Tt]he|[Aa]n?|his|her|their|its|[A-Z][a-z]+'s) (?:[a-z]+ )?([a-z]+)\\b", 題[:m.start()]) if 文法部件.主型(w) == '容器'} if m else ()
    return f'{題[:m.start(1)]}in the {[*裝][0]}{題[m.end(1):]}' if len(裝) == 1 else 題

def 這些一共用(題: str) -> str:
    import 詞形
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.fullmatch('How many (?P<單>[a-z]+)(?: of (?:these|those) [a-z]+)? (?:are|were) (?P<動>[a-z]+) (?:altogether|in all|in total)\\?', 問)
    if not m or len(身) != 1 or (not (原 := 詞形.動詞原形(m['動']))):
        return 題
    k = re.match('(?P<誰>(?:An?|The) [a-z]+|[A-Z][a-z]+) (?P<動>[a-z]+) ', 身[0])
    if not k or 詞形.動詞原形(k['動']) != 原 or len(re.findall(f"\\d[\\d./]* (?:{m['單']}|{詞形.幹(m['單'])}) of [a-z]+", 身[0])) < 2:
        return 題
    誰 = re.sub('^(?:An?|The) ', 'the ', k['誰'])
    return f"{身[0]} How many {m['單']} does {誰} {原} in all?"

def 幾成是哪一種(題: str) -> str:
    import 數詞
    import 詞形
    整 = 數詞.整數詞()
    題 = re.sub('(?:Of|Out of|Among) (?P<群>\\d+ [a-z]+), (?P<甲>[a-z]+|\\d+)(?= (?:in|out of) (?:every )?(?:[a-z]+|\\d+) (?:is|are|was|were)\\b)', lambda m: f"There are {m['群']}. {m['甲'].capitalize()}", 題)
    *身, 問 = 題文正規.切句(re.sub('(?P<前>\\b\\d+ [a-z]+), (?P<份>(?!(?:but|and|so|then|yet|he|she|they|it)\\b)[^,.]*?) of (?:them|whom|these) (?P<樣>[a-z]+)\\.', '\\g<前>. \\g<份> of them are \\g<樣>.', 題)) or ['']
    出 = []
    for i, s in enumerate(身):
        群 = re.search('\\b\\d+ (?P<群>[a-z]+)(?: [^.\\d]*)?\\.$', 身[i - 1]) if i else None
        if 群 and (m := re.fullmatch('(?P<樣>[A-Z][a-z]+) (?:make|makes|made) up (?P<份>[^.]+?) of the (?P<整>[a-z]+)\\.', s)):
            樣 = m['樣'].lower()
            s = f"{m['份'][:1].upper()}{m['份'][1:]} of the {群['群']} are {樣}."
        elif 群 and (m := re.fullmatch('(?P<甲>[A-Za-z]+|\\d+)(?: (?P<物>[a-z]+))? (?:out of|in) (?:every )?(?P<乙>[a-z]+|\\d+)(?: of (?:them|the [a-z]+)| [a-z]+)? (?P<是>are|were|is|was|did|does|do) (?P<樣>[a-z]+(?: [a-z]+){0,2})\\.', s)) and (not m['物'] or 詞形.幹(m['物']) == 詞形.幹(群['群'])):
            甲, 乙 = (int(w) if w.isdigit() else 整.get(w.lower(), 0) for w in (m['甲'], m['乙']))
            s = f"{甲}/{乙} of the {群['群']} { {'is': 'are', 'was': 'were', 'does': 'do'}.get(m['是'], m['是'])} {m['樣']}." if 0 < 甲 < 乙 else s
        elif 群 and (m := re.fullmatch('All (?:but|except) (?P<份>(?:one|a|two|three|four) [a-z]+s?|\\d+/\\d+|half|\\d+%)(?: of (?:them|the [a-z]+))? (?P<是>are|were) (?P<樣>[a-z]+)\\.', s)):
            import 量少幾成
            try:
                餘 = 1 - 量少幾成.幾成的值(m['份'])
                s = f"{餘} of the {群['群']} {m['是']} {m['樣']}." if 0 < 餘 < 1 else s
            except (KeyError, ValueError, TypeError):
                pass
        出.append(s)
    新 = ' '.join([*出, 問])
    return re.sub('(?P<甲>[A-Z][a-z]+) has (?P<幾>\\d+) (?P<物>[a-z]+)\\. (?P<乙>[A-Z][a-z]+) has (?P<份>half|(?:a|one|two|three) [a-z]+|\\d+/\\d+) of (?:that number|that amount|that many|that)\\.', '\\g<甲> has \\g<幾> \\g<物>. \\g<乙> has \\g<份> as many \\g<物> as \\g<甲>.', 新)

def 端出去的(題: str) -> str:
    import 文法部件
    return re.sub('\\b(?P<幾>\\d+)(?P<又> more)? (?P<物>[a-z]+) (?P<是>are|were|is|was) served(?=[.,]| (?:in|at|on|to|during|for|and)\\b)', lambda m: f"{m['幾']}{m['又'] or ''} {m['物']} {m['是']} eaten" if '食物' in 文法部件.型別(m['物']) else m[0], 題)

def 每個值多少二選一(題: str) -> str:
    return re.sub('\\b(?P<幾>\\d+) (?P<物>[a-z]+s), (?:all|each|each one|all of them|each of them|all of which are|each of which is) (?:worth|is worth|are worth) (?:either )?(?P<甲>\\d+)(?: cents?)? or (?P<乙>\\d+) cents?(?: each)?\\.', lambda m: m[0] if m['甲'] == m['乙'] else f"{m['幾']} {m['物']}. They are all {m['甲']}-cent {m['物']} and {m['乙']}-cent {m['物']}.", 題)

def 那就是幾分之幾(題: str) -> str:
    import 詞形
    from 接基本行 import 基本行
    import 螺旋語 as 語
    *身, 問 = 題文正規.切句(題) or ['']
    問對 = re.fullmatch('How many (?P<物>[a-z]+) (?:(?:were|are) there|did (?:he|she|they|[A-Z][a-z]+) (?:have|start with|begin with))(?: (?:at first|originally|at the start|at the beginning|in the beginning|to begin with|to start with|in all|in total|altogether))?\\?', 問)
    問剩 = re.fullmatch('How many (?P<物>[a-z]+) (?:(?:are|were) (?:there )?left|remain|(?:does|did) (?:he|she|they|[A-Z][a-z]+) (?:still )?have left)\\?', 問)
    問對 = 問對 or 問剩
    if not 問對 or not 1 <= len(身) <= 2:
        return 題
    物, 前 = (問對['物'], ' '.join(身))
    群 = f'of (?:all )?(?:of )?(?:the|his|her|their|all) {物}\\.'
    if (m := re.fullmatch(f'(?P<誰>[A-Z][a-z]+) (?P<動>[a-z]+) (?P<幾>\\d+) (?:{物}|{詞形.幹(物)})(?:, which|\\. (?:That|This|It)) (?:is|was) (?P<份>[^,.]+?) {群}', 前)):
        幾, 份 = (m['幾'], m['份'])
    elif (m := re.fullmatch(f'(?P<誰>[A-Z][a-z]+) (?P<動>[a-z]+) (?P<份>[^,.]+?) {群} (?P<再>[A-Z][a-z]+) (?P<又>[a-z]+) (?P<幾>\\d+) (?:{物}|{詞形.幹(物)})\\.', 前)) and m['動'] == m['又'] and (m['再'] in ('He', 'She') or m['再'] == m['誰']):
        幾, 份 = (m['幾'], m['份'])
    else:
        return 題
    新 = f'{幾} {物} are {份} of the {物}.'
    數們 = 語.取欄(list(基本行(新)), '數')
    if len(數們) != 2 or sum((d['乘'] == '*' and d['怎麼跟'] == '其中' for d in 數們)) != 1:
        return 題
    if 問剩:
        return f'{份[:1].upper()}{份[1:]} of the {物} are broken. There are {幾} broken {物}. How many {物} are not broken?'
    return f'{新} How many {物} are there?'

def 放在哪另外說(題: str) -> str:
    return re.sub('(?P<幾>(?:^|(?<=[.] ))\\d+) (?P<物>[a-z]+s), which (?:are|were|account for|accounted for|make up|made up|represent|represented) (?P<份>[^,.]+? of the [a-z]+), (?P<在>(?:are|were) (?:in|on|at|under|inside) [^,.]+)\\.', lambda m: f"{m['幾']} {m['物']} are {m['份']}. The {m['物']} {m['在']}.", 題)

def 放進去的(題: str) -> str:
    句們 = 題文正規.切句(題)
    出 = []
    for k, 句 in enumerate(句們):
        m = re.search('\\b(?P<頭>\\d+ (?:more )?[a-z]+(?: [a-z]+)?|[A-Z]?[a-z-]+ (?:more )?[a-z]+s) (?P<是>was|were) (?P<動>[a-z]+) into the (?P<器>[a-z]+)(?=[.,]| )', 句)
        if m and re.search(f"\\b(?:a|an|the|his|her|their|its) (?:[a-z]+ )?{m['器']}\\b", ' '.join(句們[:k]).lower()) and (m['動'] not in _變成的) and (not m['器'].endswith('s')):
            句 = f"{句[:m.start('動')]}put{句[m.end('動'):]}"
        出.append(句)
    return ' '.join(出) if 出 != 句們 else 題

def 地方說在前面(題: str) -> str:
    式 = '(?P<處>(?:In|On|Inside) (?:a|an|the|his|her|their) [a-z]+(?: [a-z]+)?), (?P<誰>(?:\\d+|[a-z-]+) [a-z]+(?: [a-z]+)? (?:was|were) (?:[a-z]+ed|kept|put|laid|hung|set|left|held))(?P<後>[^,]*\\.)'
    句們 = 題文正規.切句(題)
    出 = [f"{m['誰'][:1].upper()}{m['誰'][1:]} {m['處'][0].lower()}{m['處'][1:]}{m['後']}" if (m := re.fullmatch(式, x)) and (not re.match('(?i)(?:in|on) (?:the )?(?:morning|afternoon|evening|end|first|second|third|last|next|beginning|spring|summer|fall|winter)\\b', x)) and (not re.search('\\b(?:in|on|at|into|onto) (?:a|an|the|his|her) ', m['後'])) else x for x in 句們]
    return ' '.join(出) if 出 != 句們 else 題

def 那時就是最後(題: str) -> str:
    題 = 問的那時就是現在(題)
    m = re.search("([Hh]ow many [a-z]+(?: [a-z]+)?) (?:were (?P<處>(?:in|on|at|inside) [a-z' ]+?)|did (?P<誰>[A-Za-z ]+?) have) then\\?$", 題)
    if not m:
        return 題
    return f'{題[:m.start()]}{m[1]} ' + (f"are {m['處']} now?" if m['處'] else f"{('do' if m['誰'] == 'they' else 'does')} {m['誰']} have now?")
_頭一個 = re.compile('\\b(?P<介>on|in|at|during) the first (?P<物>[a-z]+)\\b(?P<中>[^.?!]*? and (?:then )?[^.?!]*?)\\b(?P=介) the (?P<第>next|second|last|other)(?=[.,])')
_幾倍給 = re.compile('(?P<前>\\d+ [a-z]+(?: [a-z]+)? (?P<介>to|for|from) [^.,?!]*?,? and )(?P<倍>twice|half|\\d+ times|[a-z]+ times) as many(?= (?P=介) )(?![^.?!]* as )')

def 下一個什麼(題: str) -> str:
    return _幾倍給.sub(lambda m: f"{m['前']}{m['倍']} that many", _頭一個.sub(lambda m: f"{m[0]} {m['物']}", 題))
_幾點 = '(?:\\d{1,2}(?::\\d\\d)? ?[AaPp]\\.?[Mm]\\.?|midnight|noon)'
_問那時 = re.compile(f'^(?P<前>What (?:was|is) the [a-z]+|How (?:many|much|tall|deep|high|cold|warm)[^?]*?) at (?P<點>{_幾點})\\?$')

def _第幾點(字: str) -> float:
    if 字 in ('midnight', 'noon'):
        return 0 if 字 == 'midnight' else 12
    m = re.match('(\\d+)(?::(\\d\\d))? ?([AaPp])', 字)
    return int(m[1]) % 12 + int(m[2] or 0) / 60 + (12 if m[3].lower() == 'p' else 0)

def 問的那時就是現在(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身 or not (q := _問那時.match(問)) or (not (頭 := re.match(f'At (?P<點>{_幾點}),? ', 身[0]))):
        return 題
    末 = 身[-1]
    點們 = re.findall(_幾點, ' '.join(身))
    到 = re.match(f'(?:By|At) (?P<點>{_幾點}),? (?P<後>.+)$', 末)
    過 = re.search('\\b(?:every|each|per|an) hour for (?P<幾>\\d+|[a-z]+) hours?\\.$', 末)
    import 數詞
    if 到 and len(身) == 2 and (len(點們) == 2) and (_第幾點(到['點']) == _第幾點(q['點'])):
        身[-1] = re.sub('(?<=\\d) (degrees?|[a-z]+) more(?=\\.)', ' \\1', f"{到['後'][0].upper()}{到['後'][1:]}")
    elif 過 and len(身) == 2 and (len(點們) == 1) and (幾 := (int(過['幾']) if 過['幾'].isdigit() else 數詞.個.get(過['幾'], 0))) and ((_第幾點(頭['點']) + 幾) % 24 == _第幾點(q['點'])):
        pass
    else:
        return 題
    if re.search('\\btemperature\\b', 問):
        身[0] = re.sub(f'^(At {_幾點},? )it was ', '\\1the temperature was ', re.sub('(?<=\\d) ?°? ?[CF](?=\\.$)', ' degrees', 身[0]))
    前 = re.sub('^What was ', 'What is ', re.sub('\\bwas\\b', 'is', q['前']))
    return ' '.join([*身, f'{前} now?'])

def 各有幾個(題: str) -> str:
    import 文法部件
    *身, 問 = 題文正規.切句(題) or ['']
    人們 = '(?:[A-Z][a-z]+, )*[A-Z][a-z]+,? and [A-Z][a-z]+'
    for 前, 後 in zip(身, 身[1:]):
        if (甲 := re.fullmatch(f'{人們} (?:have|had|own|owned|bought|brought) (?:\\d+|[a-z]+) (?P<器>[a-z]+)\\.', 前)) and re.fullmatch('They (?:each )?(?:have|had|hold|held|contain|contained) (?:\\d+|[a-z]+) [a-z]+(?: each)?\\.', 後) and ('each' in 後) and {'容器', '動物'} & {*文法部件.型別(甲['器'])}:
            from 事實種類 import 分不清, 題目沒說
            raise 分不清(題目沒說(f"They 說的是那兩個人還是那些 {甲['器']}，沒說"))
    if (m := re.fullmatch('(How many [a-z]+(?: [a-z]+)? are there)\\?', 問)) and sum((bool(re.match(f'(?:{人們}|They) [a-z]+ (?:\\d+|[a-z]+) [a-z ]*?each\\.$', x)) for x in 身)) == 1 and (len(re.findall('\\d+', ' '.join(身))) <= 1):
        return ' '.join([*身, m[1] + ' in all?'])
    return 題

def 帶著多長(題: str) -> str:
    import 單位換算
    單換單 = lambda w: u.english[0] if (u := (單位換算.單位(w) or 單位換算.單位(w.rstrip('s')))) else w
    出 = []
    for 句 in 題文正規.切句(題):
        m = re.fullmatch('(?P<誰>(?:An?|The) [a-z]+(?: [a-z]+)?) (?P<怎>measuring|weighing) (?P<數>\\d[\\d.]*) (?P<單>[A-Za-z]+) (?P<後>(?:is|was|gets|got|[a-z]+s|[a-z]+ed) .+\\.)', 句)
        if not m or (not 單位換算.單位(m['單'].rstrip('s')) and (not 單位換算.單位(m['單']))):
            出.append(句)
            continue
        if 出 and m['怎'] == 'measuring' and (名 := re.fullmatch('An? ([a-z]+(?: [a-z]+)?)', m['誰'])):
            出.append(f"A {m['數']} {單換單(m['單'])} {名[1]} {m['後']}")
            continue
        出 += [f"{m['誰']} is {m['數']} {m['單']} long." if m['怎'] == 'measuring' else f"{m['誰']} weighs {m['數']} {m['單']}.", f"It {m['後']}"]
    return ' '.join(出)

def 分號後面問(題: str) -> str:
    return re.sub('(?<=[a-z\\d.]);(?: and)? (what|how|who|which|find)\\b(?=[^.?!;]*[?.]$)', lambda m: f'. {m[1].capitalize()}', 題)

def 第幾個小時(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    文 = re.sub('\\b(in the first (hour|minute)\\b[^.]*? in the (?:second|next|last))(?=[.,]| and\\b)', '\\1 \\2', ' '.join(身))
    文, n = re.subn('\\b(?:in|during) (?:the|its|his|her|their) (?:first|second|third|fourth|fifth|next|last) (hour|minute|second)\\b(?! of)', 'in 1 \\1', 文)
    一共多久 = re.match('(?i)how (?:long|many (?:hours|minutes|seconds))\\b.* (?:in total|in all|altogether)\\?$', 問)
    if n < (1 if 一共多久 else 2) or (not 一共多久 and (not re.search('\\baverage speed\\b', 問))):
        return 題
    return f"{文} {re.sub(' (?:for|over|during|across) (?:(?:both|all|the)(?: (?:two|three|four|five))?) (?:hours|minutes)', '', 問)}"

def 誰做出來的(題: str) -> str:
    import 詞形
    *身, 問 = 題文正規.切句(題) or ['']
    做 = [m for 句 in 身 for m in [re.match('(?P<誰>(?:The|An?) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+(?: and [A-Z][a-z]+)?) (?P<動>[a-z]+) (?:\\d+|[a-z]+) (?P<物>[a-z]+s) (?:in|every|each|per) (?:\\d+|an?|one|two|three|four|five|six|seven|eight|nine|ten)? ?[a-z]+\\.$', 句)] if m]
    if len(做) != 1 or not (原 := 詞形.動詞原形(做[0]['動'])) or 原 in ('be', 'have', 'cost'):
        return 題
    誰 = re.sub('^(?:The|An?) ', 'the ', 做[0]['誰'])
    if (m := re.fullmatch('How many (?P<物>[a-z]+) (?:will )?(?:come|comes|came|get|are|will be) (?:out|made|done|finished|produced) (?P<尾>in (?:\\d+|[a-z]+) [a-z]+)\\?', 問)) and m['物'] == 做[0]['物']:
        return ' '.join([*身, f"How many {m['物']} {('does' if 原 != 做[0]['動'] else 'do')} {誰} {原} {m['尾']}?"])
    if (m := re.fullmatch('How many (?P<時>hours|minutes|days|weeks) (?:will|do|does|did) [A-Za-z ]+? spend on (?P<多>(?:\\d+|[a-z]+) (?P<物>[a-z]+))\\?', 問)) and m['物'] == 做[0]['物']:
        return ' '.join([*身, f"How many {m['時']} does it take to {原} {m['多']}?"])
    return 題

def 前後兩件(題: str) -> str:
    句們 = 題文正規.切句(題)
    出 = []
    for 句 in 句們:
        m = re.fullmatch('(?P<誰>(?:(?:The|A|An|His|Her|Their|My) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+)) (?P<前>[a-z]+ (?:\\d+|[a-z-]+) [^,]*? (?:before|after|at) (?:lunch|dinner|breakfast|noon|supper|school|work|dawn|sunrise|sunset)),? and (?:then )?(?P<後>[a-z]+ (?:another )?(?:\\d+|[a-z-]+)\\b.*)', 句)
        import 數詞
        import 詞形
        有數 = lambda w: any((x.isdigit() or x in 數詞.整數詞() or ('-' in x and x.split('-')[0] in 數詞.整數詞()) for x in w.split()[1:3]))
        if m and 有數(m['前']) and 有數(m['後']) and all((詞形.動詞原形(m[k].split()[0]) for k in ('前', '後'))):
            出 += [f"{m['誰']} {m['前']}.", f"{re.sub('^(?:A|An) ', 'The ', m['誰'])} {m['後']}"]
        else:
            出.append(句)
    return ' '.join(出) if len(出) != len(句們) else 題

def 問的叫得短(題: str) -> str:
    import 形狀的邊
    from 基本 import 查
    *身, 問 = 題文正規.切句(題) or ['']
    文 = ' '.join(身)
    for 物 in dict.fromkeys(re.findall('\\bthe ([a-z]+)\\b(?! [a-z]+ (?:and|or|than|cost|weigh)\\b)', 問)):
        if 物 in ('number', 'integer'):
            continue
        們 = re.findall(f'\\b(?:[Aa]n?|[Oo]ne) ([a-z]+ )({物})\\b', 文)
        if len(們) == 1 and (not (物 == 'square' and 們[0][0].strip() in ('solid', 'filled', 'hollow'))) and ('說形狀' not in 查.字的用處(們[0][0].strip())) and (not 形狀的邊.是形狀(f'{們[0][0]}{物}')) and ('裡面沒東西' not in 查.字的用處(們[0][0].strip())) and (們[0][0].strip() not in ('full', 'whole', 'half', 'single', 'double', 'total', 'combined', 'average')) and (len(re.findall(f'\\b{物}s?\\b', 文)) == 1) and (not re.search(f'\\b(?:second|another|other|first|big|small|large|new|old) {物}\\b', 文)):
            文 = re.sub(f'\\b([Aa])n? {們[0][0]}{物}\\b', lambda m, 物=物: f"{m[1]}{('n' if 物[0] in 'aeiou' else '')} {物}", 文)
    return f'{文} {問}' if 文 != ' '.join(身) else 題

def 零用錢(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.fullmatch("How much (?:money )?(?:(?:was|is|were|are) (?P<誰的>his|her|their|[A-Z][a-z]+'s) (?:(?:full|total|entire|whole|original) )?(?P<錢>allowance|savings|paycheck|salary|budget)(?:,? in dollars)?|did (?P<誰>he|she|they|[A-Z][a-z]+) (?:have|start with)(?: at first| originally| in the beginning| at the start)?)\\?", 問)
    文 = ' '.join(身)
    if not m or (m['錢'] and (not re.search(f"\\bof (?:his|her|their) {m['錢']}\\b", 文) or re.search(f"{m['錢']} (?:is|was|of) \\$?\\d", 文))):
        return 題
    新 = re.sub(f"\\bof (his|her|their) {m['錢']}\\b", 'of \\1 money', 文) if m['錢'] else 文
    新 = re.sub('(?P<前>\\b(?P<誰>[A-Z][a-z]+) spent [^.]*? of (?:his|her|their) money on [^.]*?)(?: and (?:spent )?|\\. (?:He|She|They) (?:then )?spent )the (?:remaining|other|last) (?P<數>\\$?\\d[\\d.,]*(?: dollars)?) on [^.]*\\.', lambda k: f"{k['前']}. {k['誰']} had {k['數']} left.", 新)
    if not m['錢']:
        return f'{新} {問}' if 新 != 文 else 題
    主 = {'his': 'he', 'her': 'she', 'their': 'they'}.get(m['誰的'], m['誰的'].removesuffix("'s"))
    return f'{新} How much money did {主} have at first?'

def _同一個動作(甲: str, 乙: str) -> bool:
    from 詞網帳 import wn
    義 = lambda 字: {x.name() for x in wn.synsets(字, 'v')[:2]}
    return bool(義(甲) & 義(乙))

def 還沒做的樣子(題: str) -> str:
    import 英文拆接
    import 詞形
    if (能 := re.search('([Hh]ow many (?:of the )?[a-z]+) (?:can|could) still be (?P<動>[a-z]+)\\?$', 題)) and (做 := 詞形.動詞原形(能['動'])) and (__import__('移轉字').得失(做) == '失') and (做 in {詞形.動詞原形(w) for w in re.findall('[a-z]+', 題[:能.start()].lower())}):
        return f'{題[:能.start()]}{能[1]} are left?'
    m = re.search('(?P<頭>[Hh]ow many (?:of the )?[a-z]+(?: [a-z]+)?) (?P<是>are|were|is|was|remain|remained|stayed)(?: still| left)* un(?P<動>[a-z]+)(?P<後>[^?]*)\\?$', 題)
    if not m or not (原 := 詞形.動詞原形(m['動'])):
        return 題
    說過 = {詞形.動詞原形(w): w for w in re.findall('[a-z]+', 題[:m.start()].lower())}
    if 原 not in 說過:
        同 = [w for 詞, w in 說過.items() if 詞 and w != 詞 and _同一個動作(原, 詞)]
        return f"{題[:m.start()]}{m['頭']} {(m['是'] if m['是'] in ('are', 'were') else 'were')} not {同[0]}{m['後']}?" if len(同) == 1 else 題
    if re.search(f"(?i)\\b{re.escape(m['動'])} (?:up )?(?:in|into) (?:full |equal |complete )?[a-z]+ of (?:\\d+|[a-z]+)\\b", 題[:m.start()]):
        return f"{題[:m.start()]}{m['頭']} {(m['是'] if m['是'] in ('are', 'were') else 'are')} left over?"
    import 數詞
    物 = m['頭'].split()[-1]
    身 = re.sub(f"(?i)\\b(?P<動>[a-z]+) (?P<數>\\d+|{'|'.join(數詞.整數詞())})(?=(?: (?:on|in|at|before|after|during|yesterday|today|and|this|last)\\b|[.,]))", lambda k: f"{k['動']} {英文拆接.數字詞(k['數'])} {物}" if 詞形.動詞原形(k['動'].lower()) == 原 else k[0], 題[:m.start()])
    return f"{身}{m['頭']} {(m['是'] if m['是'] in ('are', 'were') else 'were')} not {m['動']}{m['後']}?"

def 只有一種樣子(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.match('How many (?P<樣>[a-z]+) (?P<物>[a-z]+s) (?:are|were|is|was|does|do|did|will|stayed|remained|remain|left)\\b', 問)
    文 = ' '.join(身)
    if re.search('\\bones?\\b', 文) or not 身 or (not m) or (f"{m['樣']} {m['物']}" not in 文) or (m['樣'] in ('more', 'fewer', 'less', 'other', 'extra', 'additional')):
        return 題
    if re.search(f"\\b{m['物']}\\b[^.]*\\b(?:are|were|is|was|includ(?:es?|ed|ing))\\b[^.]*\\b{m['樣']} {m['物']}\\b", 文):
        return 題
    if re.search(f"\\b{m['物']} of (?!(?:the|them|those|these|his|her|their|its|my|our)\\b)[a-z]+", 文):
        return 題
    from 基本 import 查
    if '說形狀' in 查.字的用處(m['樣']):
        return 題
    樣, 物 = (m['樣'], m['物'])
    前們 = [w.lower() for w in re.findall(f'([A-Za-z\\d-]+) {物}\\b', 文)]
    import 數詞
    from 大類小類 import 屬於
    from 詞網帳 import wn
    if 前們[:1] != [樣] or re.search(f'\\b(?:is|are|was|were) {樣} {物}\\b', 文):
        return 題
    光 = [w for w in 前們 if w != 樣]
    平常 = lambda w: w.isdigit() or w in 數詞.整數詞() or ('-' in w and w.split('-')[0] in 數詞.整數詞()) or (w in ('the', 'those', 'these', 'of', 'more', 'new', 'extra', 'additional', 'fresh'))
    import 弄完的樣子
    if 弄完的樣子.會變的(樣):
        return 題
    if len(wn.synsets(樣, 'a')) > len(wn.synsets(樣, 'n')):
        return 題
    from 一共讀者 import 是有
    from 移轉字 import 得失
    import 補空格
    做的 = [(m[1].lower(), 補空格.動詞原形(m[2]), bool(re.search(f'\\b{樣} {物}\\b', s))) for s in 身 if (m := re.match(f'([A-Z][a-z]*(?: [a-z]+)?) (?:also )?([a-z]+) (?:\\d+|[a-z]+) (?:{樣} )?{物}\\b', s))]
    有樣的主 = {主 for 主, _, 有樣 in 做的 if 有樣}
    另有 = [動 for 主, 動, 有樣 in 做的 if not 有樣 and (動 in ('have', 'be') or 是有(動) or 得失(動) == '得' or (主 not in 有樣的主 and 得失(動) != '失'))]
    if 另有 and re.search('\\b(?:in all|altogether|in total|total|combined)\\b', 問):
        return 題
    if not 光 or not all(map(平常, 光)) or 屬於(樣, 'color') or (not wn.synsets(樣, 'n')) or (wn.synsets(樣, 'a') and (not wn.synsets(樣, 'n')[0].name().startswith(樣 + '.'))):
        return 題
    return 題.replace(f'{樣} {物}', 物)

def 一樣多(題: str) -> str:
    return re.sub('(?<=[a-z]) in equal (?:loads|shares|amounts|portions|quantities|numbers)(?=[.,])', ' equally', 題)
