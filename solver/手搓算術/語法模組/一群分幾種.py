# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import unicodedata
import 數詞
_不碰 = re.compile('\\b(?:more|fewer|less|than|twice|double|triple|ratio|proportion|average|later|another|replac\\w*|both|neither|some|several|at least|at most|per|every(?! other)|left|leaves?|added|removed?|favou?rite|largest|smallest|biggest)\\b|\\$|\\d:\\d', re.I)
_其餘 = '(?:(?:and |with )?(?:the (?:rest|others|remaining(?: ones| [a-z]+)?)|(?:all|every) other [a-z]+|(?:all|the) others|everyone else|everybody else|others))'
_改 = re.compile('^(\\d+) (?:of the )?([A-Za-z]+)(?: [a-z]+)? (?:(?:change|switch|changed|switched)(?: (?:their|his|her) [a-z]+)?(?: from [a-z]+)? to|(?:are|were) (?:re)?(?:painted|colored|changed to|turned)) ([A-Za-z]+)$')
_色 = ('red', 'blue', 'green', 'yellow', 'white')

def _單(w: str) -> str:
    from 比例的說法 import _單 as 單
    import 詞形
    if len(w) == 1:
        return w
    return x if (x := 單(w)) != w else 詞形.動詞原形(w) or w

def _收拾(s: str) -> str:
    s = re.sub('\\b1 (?:blind |random |lucky )?(?:pick|draw) from\\b', 'from', s)
    s = re.sub('(?<=[a-z]), (?:[A-Z][a-z]+|(?:an?|the) [a-z]+) (?:draws?|picks?|chooses?|selects?|grabs?|takes?|pulls?)(?: out)? 1(?: [a-z]+)? (?:at random|blindly|without looking)(?=\\.)', '', s)
    s = re.sub(' in 1 (?:[a-z]+ )+each\\b', '', s)
    s = re.sub(',? with (?:all|each) [a-z]+ equally likely\\b|\\bequally likely (?=[a-z]+ (?:on|in)\\b)|,? with no other [a-z]+', '', s)
    s = re.sub('(?:,? and |^)(?:each|every)(?: [a-z]+)? (?:chooses?|picks?|selects?|votes? for) (?:just |only |exactly )?1(?: [a-z]+)?(?=\\.)', '', s, flags=re.I)
    s = re.sub(' (?:allows (?:each|every) [a-z]+ )?to (?:choose|pick|select) (?:just |only |exactly )?1 [a-z]+\\b', '', s)
    return '' if re.match('^\\.?$', s) or re.search('\\b(?:is|are) equally likely to be\\b|^All [a-z]+ are equally likely\\b', s) else s
_虛 = {'the', 'a', 'an', 'of', 'to', 'in', 'on', 'for', 'and', 'or', 'is', 'are', 'was', 'were', 'be', 'it', 'its', 'their', 'his', 'her', 'with', 'have', 'has', 'by', 'at', 'from', 'going', 'one', 'do', 'does', 'did', 'that', 'who', 'which', 'there', 'them', 'these', 'those', 'piece', 'kind'}

def _字(片: str, 物: str) -> frozenset:
    return frozenset((w if len(w) == 1 and w.isupper() else _單(w.lower()) for w in re.findall('[A-Za-z]+(?:-[a-z]+)?', 片) if w.lower() not in _虛 or (len(w) == 1 and w.isupper()))) - {物}

def _量(x: str):
    if (m := re.match('^(?:(\\d+)[- ]|an? )?(half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?)\\b(?!-grade)', x, re.I)):
        母 = 數詞.分母字[m[2].lower()]
        return (f'{m[1] or 1}/{母}', x[m.end():])
    if (m := re.match('^(\\d+)(?!%| ?percent|/|-|\\.\\d)\\b', x)):
        return (int(m[1]), x[m.end():])
    if (m := re.match('^(\\d+(?:\\.\\d+)?) ?(?:%|percent)', x)):
        return (m[1] + '%', x[m.end():])
    if (m := re.match('^(\\d+)/(\\d+)\\b', x)):
        return (m[0], x[m.end():])
    return None

def _讀(句們: list, 只列: bool) -> tuple:
    from 常識 import 集合
    改, 身 = ([], [])
    for s in 句們:
        if (m := _改.match(s.rstrip('.'))):
            改.append((int(m[1]), m[2], m[3]))
        elif 改:
            return ()
        elif not re.search('\\d', s) and (not re.search(f'^(?:And )?{_其餘}\\b', s, re.I)):
            if re.search('\\b(?:then|again|not)\\b', s):
                return ()
        elif not (re.match('^(?:1|An?) [a-z]+ (?:is|was) ', s) and (只列 or re.search('\\b(?:at random|randomly|chosen|picked|drawn|selected)\\b', s))):
            身.append(s.rstrip('.'))
    文 = re.sub('\\b(?:in|into) (?:2|3|4|5|two|three|four) (?:[a-z]+ )?(?:colors|sizes|kinds|types|groups|flavors|shapes|classes|categories)\\b', '', ' , '.join(身))
    if re.search('\\d+ [a-z]+(?: [a-z]+)? (?:each|apiece)\\b|\\b(?:each|every) [a-z]+ (?:has|have|holds?|contains?)\\b', 文):
        return ()
    分 = '(?:(?:1|an?)[- ])?(?:half|third|quarter|fourth|fifth|sixth|eighth|tenth)|\\d+(?:\\.\\d+)?(?:%| percent)|\\d+/\\d+'
    文 = re.sub(f"^({分}) of (?:the |his |her |their |[A-Z][a-z]+'s )?(\\d+) ([a-z -]+?) (are|were) ", '\\2 \\3, \\1 \\4 ', 文, flags=re.I)
    if re.match(f'^[^,:]*?\\b(?:{分}) of [^,:]*\\d', 文, re.I):
        return ()
    片們 = [x.strip() for x in re.split('\\s*[,:;—]\\s*(?:and |while |but |with )?|\\s+(?:and|while|but|with|has|have|includes?) (?=\\d|half\\b|(?:the )?(?:rest|others?|remaining)\\b|(?:all|every) other|everyone else)', 文) if x.strip()]
    while 片們 and (not re.search('\\d', 片們[0])):
        片們 = 片們[1:]
    if not 片們:
        return ()
    全, 物, 種 = (None, '', {})
    片們 = [re.sub('(?<=[a-z]s) (?:in|on|inside|at) (?:an?|the|his|her|their) [a-z ]+$', '', x) if i == len(片們) - 1 and i else x for i, x in enumerate(片們)]
    字們 = [_字(re.sub('^.*?\\d+ ', '', x), '') for x in 片們]
    同動 = len(片們) > 2 and all((re.search('\\d', x) and (not re.search('\\bof\\b|\\bare\\b', x)) for x in 片們)) and bool(frozenset.intersection(*字們))
    平列 = all((re.fullmatch('\\d+ (?!are\\b|of\\b)(?:[A-Za-z-]+ ){0,2}[a-z-]+', x) and _單(x.split()[-1]) != x.split()[-1] for x in 片們[1:]))
    if 片們 and 平列 and (':' not in 文) and (not re.search('\\bof \\d', 片們[0])) and (not re.search('\\d+ [^,:]*\\b(?:includes?|has|have|with)\\b', 文)) and (not 只列):
        return ()
    if len(片們) > 2 and re.fullmatch('[^,:\\d]*,? ?[^,:\\d]*\\d+ [a-z]+(?: [a-z]+)?(?:, \\d+ [a-z]+(?: [a-z]+)?)+,? and \\d+ [a-z]+(?: [a-z]+)?', 文):
        if not 只列:
            return ()
        平列 = True
    單列 = 只列 and (平列 or 同動)
    if 片們 and 單列 and (re.search('\\bof \\d', 片們[0]) or (not frozenset.intersection(*字們) and (len(片們) < 3 or frozenset.intersection(*字們[1:])))):
        單列 = False
    if not 單列 and re.match('^[^,:]*\\d[^,:]* and \\d+ [a-z ]+(?:,|$)', 文) and (not re.match('^[^,:]* (?:has|with|have) \\d[^,:]* and \\d', 文)) and (not re.search('^[^,:\\d]*\\d+ [^,:]*?\\b\\d+ [a-z ]*and', 文)):
        return ()
    for i, x in enumerate(片們):
        x = re.sub('^(?:and|while|with|leaving) ', '', x)
        if re.fullmatch('(?:of|out of|among) (?:these|them|which|those)', x, re.I):
            continue
        x = re.sub('^(?:of|out of|among) (?:these|them|which|those) ', '', x, flags=re.I)
        if i == 0:
            m = re.match('^(?P<前>[^\\d]*?)(?P<n>\\d+)(?!\\d|%|/|-|\\.) (?P<後>[A-Za-z][A-Za-z -]*)$', x, re.I)
            if not m:
                return ()
            複 = [w for w in m['後'].split() if _單(w) != w or w in ('people', 'fish', 'children')]
            if not 複:
                return ()
            if len(片們) > 1 and (單列 and ':' not in 文 and (not re.search('\\d+ [^,:]*\\b(?:includes?|has|have|with)\\b', 文))):
                種[_字(m['後'], '')] = int(m['n'])
                continue
            全, 物 = (int(m['n']), _單(複[0]))
            樣 = lambda 片: (y := re.fullmatch('.*?\\d+ ([a-z]+) ([a-z]+)', 片)) and _單(y[2]) == 物 and y[1]
            if 樣(x) and any((樣(y) and 樣(y) != 樣(x) for y in 片們[1:])):
                return ()
            continue
        if 種 and re.search('\\bof (?:these|those|them)\\b', x) or (種 and re.search('\\b(?:that|who|which|not)\\b', x)):
            return ()
        其 = re.match(f'^{_其餘}\\b(.*)$', x, re.I)
        量 = None if 其 else _量(x)
        if not 其 and (not 量):
            if re.search('\\d', x) or (i < len(片們) - 1 and re.search('\\b(?:not|than)\\b', x)):
                return ()
            if len(種) and (not re.search('\\b(?:chosen|picked|drawn|selected|random)\\b', x)):
                return ()
            continue
        if 其 and re.search('\\bor\\b', 其[1]):
            return ()
        if 量 and (別 := re.fullmatch('\\d+ [a-z]+ ([a-z]+)', x)) and (_單(別[1]) not in (別[1], 物)) and re.search(f'\\bof (?:the|his|her|their) {物}', 文) and (集合.屬於(_單(別[1]), 物).get('值') != 1):
            return ()
        名 = _字(re.sub('^ of (?:the|these|them) ?[a-z]*', '', 其[1] if 其 else 量[1]), 物)
        if not 名 or 名 in 種 or re.search('\\d', 其[1] if 其 else 量[1]) or re.search('\\band\\b', 其[1] if 其 else 量[1]):
            return ()
        種[名] = None if 其 else 量[0]
    if not 2 <= len(種) <= 5 or list(種.values()).count(None) > 1:
        return ()
    共 = frozenset.intersection(*種)
    種 = {k - 共: v for k, v in 種.items()}
    if len(種) < 2 or any((not k for k in 種)) or any((a < b for a in 種 for b in 種)):
        return ()
    return (全, 種, 改, 物)

def _問哪種(問: str, 種: dict, 物: str) -> list:
    問 = re.sub("'s\\b", '', 問)
    if re.search('\\b(?:latter|former)\\b', 問):
        return [list(種)[-1 if 'latter' in 問 else 0]] if len(種) == 2 else []

    def 哪(片):
        字 = _字(片, 物)
        分 = {k: len(k & 字) for k in 種}
        高 = max(分.values())
        中 = [k for k, n in 分.items() if n == 高]
        return 中[0] if 高 and len(中) == 1 else None
    段 = re.split('\\bor\\b', 問)
    中 = [哪(x) for x in 段]
    if None in 中 or len({*中}) != len(中):
        return []
    if re.search("\\b(?:other than|not|except)\\b|n't\\b", 問):
        return [k for k in 種 if k not in 中] if len(中) == 1 else []
    return 中

def _幾(問一題, 題: str):
    果 = 問一題(題)
    return int(果['答']) if 果['判'] == '答' and re.fullmatch('\\d+', str(果['答'])) else None

def 先換(題: str, 問一題) -> str:
    import 題文正規
    if re.search('(?i)(?:%|\\bpercent|\\d/\\d+|\\bhalf|\\b(?:third|quarter|fourth|fifth)s?) of the (?:other|others|remaining|rest|non-?[a-z]+)\\b', 題):
        return ''
    if re.search('(?i)\\b([a-z]{2,}?)(?:e?s),? with [^.]* (?:in|on|at|inside) (?:each|every) \\1\\b|\\b\\d+ ([a-z]{2,}?)(?:e?s)\\. Each \\2 (?:has|holds|contains)\\b', 題):
        return ''
    from 比例的說法 import _寫成數字
    import 走不同方向
    import 單位換算
    if any(((u := 單位換算.單位(m[1])) and u.dim.startswith('長') and 走不同方向._哪邊(m[2]) for m in re.finditer('\\b\\d+ ([a-z]+) ([a-z]+)\\b', __import__('長方水箱')._寫成數(_寫成數字(題))))):
        return ''
    from 比例的說法 import _寫成數字
    from 和差的認字 import 問成平句
    if not re.search('\\d', _寫成數字(題)):
        return ''
    import 一次拿幾成
    if 一次拿幾成.換了東西(_寫成數字(題)):
        return ''
    import 抽的認字
    if 抽的認字.換(題):
        return ''
    題 = ''.join((c for c in unicodedata.normalize('NFD', 題) if not unicodedata.combining(c))) if re.search('[à-ÿ]', 題) else 題
    題 = re.sub('\\b(Grade|Class|Team|Group|Room) (\\d+)\\b', lambda m: m[1].lower() + chr(96 + int(m[2]) % 26), 題)
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if not 2 <= len(句們) <= 6:
        return ''
    if (做 := re.search('\\b(?:did|does|do) .*?\\b([a-z]+)[?.]$', 句們[-1])) and 做[1] not in ('have', 'there', 'own') and (_單(做[1]) not in {_單(w) for w in re.findall('[a-z]+', ' '.join(句們[:-1]).lower())}):
        return ''
    問 = 問成平句(句們[-1].replace('’', "'")).rstrip('?.')
    if (m := re.match('^(?:If|When|Suppose|After|Spin|Spinning|Draw|Drawn|Drawing|Pick|Picking|Picked|Pulling|Reaching|Selecting|Selected|Choosing|Chosen|Grabbing|Taking)\\b([^\\d]*?)[,—;] ?(?:and )?((?:what|how)\\b.+)$', 問)):
        if re.search('\\b(?:two|three|both|then|twice|again)\\b', m[1]):
            return ''
        問 = m[2][:1].upper() + m[2][1:]
    身 = [y for x in 句們[:-1] if (y := _收拾(_寫成數字(x)))]
    問 = re.sub('\\bone (?=[a-z]+ (?:at random|without))', 'a ', 問)
    if any((x.endswith('?') for x in 身)) or _不碰.search(' '.join(身)) or re.search('\\d', 問) or (not re.match('(?:What|How)\\b', 問)):
        return ''
    成 = re.search('\\bpercent(?:age)?\\b', 問) is not None
    機 = re.search('\\b(?:chance|probability|likely)\\b', 問) is not None
    數 = re.match('How many\\b|What is the (?:number|size)\\b', 問) is not None
    if not (成 or 機 or 數) or re.search('\\b(?:more|fewer|than|difference|combined|altogether|total|both|next|and)\\b', 問.replace('other than', '')):
        return ''
    if not (讀 := _讀([re.sub('\\bGrade\\b', 'grade', x) for x in 身], 機 or 成)):
        return ''
    全, 種, 改, 物 = 讀
    問特 = {_單(w) for w in re.findall('[a-z]+', 問)} - {_單(w) for w in re.findall('[a-z]+', 身[0])}
    if sum((一次拿幾成.有幾處幾成(x) for i, x in enumerate(身) if i < 2 or not 問特 or 問特 & {_單(w) for w in re.findall('[a-z]+', x)})) > sum((isinstance(v, str) for v in 種.values())):
        return ''
    核 = re.sub('^.*?\\b(?:chance|probability)\\b|\\bpercentage\\b|\\bpercent\\b', ' ', 問)
    if not (求 := _問哪種(核, 種, 物)) or len(求) == len(種):
        return ''
    名 = list(種)
    色 = dict(zip(名, _色))
    if 機 and 物 == '' and (抽物 := re.search('\\b(?:1|one|an?) (?:piece of )?([a-z]+)\\b(?= is\\b| at random| without)', ' '.join([*身, 問]))):
        from 常識 import 集合
        import 文法部件
        頭 = {_單(re.findall('[a-z-]+', x)[-1]) for x in re.findall('\\d+ [a-z -]+?(?=,|\\.| and \\d|$)', ' '.join(身))}
        w = _單(抽物[1])
        if w not in {'item', 'object', 'thing', 'piece', 'one', 'prize', 'name'} and (not all((h == w or 集合.屬於(h, w)['值'] == 1 or {'人'} & {*文法部件.型別(h)} & {*文法部件.型別(w)} for h in 頭))):
            return ''
    if 全 is None:
        if 改 or (not 成 and (not 機)) or (not all((isinstance(v, int) for v in 種.values()))):
            return ''
        列 = [f'{v} {色[k]} marbles' for k, v in 種.items()]
        反 = len(求) == len(種) - 1 and len(求) > 1
        問了 = 'not ' + 色[next((k for k in 種 if k not in 求))] if 反 else ' or '.join((色[k] for k in 求))
        return f"A bag contains {', '.join(列[:-1])}{(',' if len(列) > 2 else '')} and {列[-1]}. One marble is drawn at random. What is the probability that it is {問了}{(' as a percent' if 成 else '')}?"
    for k, v in 種.items():
        if isinstance(v, str):
            n = _幾(問一題, f'There are {全} marbles in a bag. {v} of the marbles are red. How many marbles are red?')
            if n is None:
                return ''
            種 = {**種, k: n}
    剩 = [k for k in 種 if 種[k] is None]
    已 = sum((v for v in 種.values() if v is not None))
    if 已 >= 全 if 剩 else 已 != 全:
        return ''
    順 = [k for k in 名 if 種[k] is not None] + 剩
    列 = [f"{種[k]} {('of the marbles ' if i == 0 else '')}are {色[k]}" if 種[k] is not None else f'the rest are {色[k]}' for i, k in enumerate(順)]
    首 = f"There are {全} marbles in a bag. {', '.join(列[:-1])}{(',' if len(列) > 2 else '')} and {列[-1]}."
    抽 = 'One marble is drawn at random. What is the probability of picking a red marble?'
    if len(求) == 1 and (not 改) and (not (機 and (not 成))):
        return f'{首} ' + (f'How many marbles are {色[求[0]]}?' if 數 else f'What percentage of the marbles are {色[求[0]]}?')
    if 剩:
        n = _幾(問一題, f'{首} How many marbles are {色[剩[0]]}?')
        if n is None:
            return ''
        種 = {**種, 剩[0]: n}
    for n, 從, 到 in 改:
        a, b = ([k for k in 種 if _單(x.lower()) in k] for x in (從, 到))
        if len(a) != 1 or len(b) != 1 or a == b or (種[a[0]] < n):
            return ''
        少 = _幾(問一題, f'Tom has {種[a[0]]} marbles. He gives away {n} marbles. How many marbles does he have left?')
        多 = _幾(問一題, f'Tom has {種[b[0]]} marbles. He gets {n} more marbles. How many marbles does he have now?')
        if 少 is None or 多 is None:
            return ''
        種 = {**種, a[0]: 少, b[0]: 多}
    幾個 = [種[k] for k in 求]
    while len(幾個) > 1:
        和 = f'Tom has {幾個[0]} red marbles and {幾個[1]} blue marbles. How many marbles does he have in all?'
        if 數 and len(幾個) == 2:
            return 和
        n = _幾(問一題, 和)
        if n is None:
            return ''
        幾個 = [n, *幾個[2:]]
    果 = f'There are {全} marbles in a bag. {幾個[0]} of the marbles are red.'
    return f'{果} ' + ('How many marbles are red?' if 數 else 'What percentage of the marbles are red?' if 成 else 抽)
if __name__ == '__main__':
    import sys
    from 描述入口 import 解
    for q in sys.argv[1:]:
        print(先換(q, 解) or '（不換）')
