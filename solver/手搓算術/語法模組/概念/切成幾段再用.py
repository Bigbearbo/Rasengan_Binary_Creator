# -*- coding: utf-8 -*-
import re
import 單位換算
import 數詞
import 詞形
import 題文正規
from .每一個裡面 import 字表
_一樣 = '|'.join(sorted(map(re.escape, 字表['一樣的']), key=len, reverse=True))
_幾分 = {複: (單, 幾) for 複, 幾 in 數詞.分母字.items() for 單 in 數詞.分母字 if 複 in (單 + 's', 'halves') and 單 != 複 and (數詞.分母字[單] == 幾) and (單 in ('half', 複[:-1]))}
_怎麼切 = f"(?:into (?P<幾>\\d+|[a-z]+) (?:{_一樣})(?:-(?:sized?|length))? (?P<段>[a-z]+)|(?P<半>in half|into (?:{'|'.join(_幾分)}))|into (?P<長>\\d+)[- ](?P<長單>[a-z]+)(?:[- ]long)? (?P<段二>[a-z]+)|into (?P<段三>[a-z]+)(?: that are| each)? (?P<長三>\\d+) (?P<長單三>[a-z]+) long)"
_那條 = '(?:\\d+(?:\\.\\d+)?[- ][a-z]+(?:-long)? )?[a-z]+'
_切 = re.compile(f'(?P<前>(?P<誰>(?:An?|The) [a-z]+|(?:(?:Mr|Mrs|Ms|Dr)\\. )?[A-Z][a-z]+) (?:then |now )?(?P<動>[a-z]+)(?: up)? )(?P<物>it|(?:the|an?|his|her) {_那條}) {_怎麼切}(?P<尾>(?:,? and (?:then )?|, then )[a-z]+ [^.]*)?\\.')
_被切 = re.compile(f'(?P<物>(?:An?|The) {_那條}) (?:is|was) [a-z]+(?: up)? {_怎麼切}\\.')

def _長度(字: str) -> bool:
    u = 單位換算.單位(字)
    return bool(u) and u.dim.startswith('長度')

def _全名(字: str) -> str:
    return 單位換算.單位(字).english[1]

def _多長(身: str) -> str:
    們 = [m[1] for m in re.finditer('\\b\\d+(?:\\.\\d+)?[- ]([a-z]+)\\b', 身) if _長度(m[1])]
    return _全名(們[0]) if len(們) == 1 else ''

def _那條叫什麼(前文: str) -> str:
    冠 = '\\b(?:[Aa]n?|[Tt]he|his|her)'
    樣們 = ('\\b\\d+(?:\\.\\d+)?[- ](?P<單>[a-z]+)(?:[- ]long| of)? (?P<名>(?!long\\b|of\\b)[a-z]+)', f'{冠} (?:[a-z]+ (?:of )?)?(?P<名>(?!is\\b|was\\b|that\\b|which\\b|measur)[a-z]+) (?:(?:that|which) )?(?:(?:is|was|measures|measured|measuring) )?\\d+(?:\\.\\d+)?[- ](?P<單>[a-z]+)(?: long)?\\b')
    們 = {m['名'] for 樣 in 樣們 for m in re.finditer(樣, 前文) if _長度(m['單'])}
    return 們.pop() if len(們) == 1 else ''
_代 = ('He', 'She', 'They')

def _先叫名字(誰: str, 身: list) -> str:
    if 誰 not in _代:
        return 誰
    們 = {m[1] for x in 身 if (m := re.match('((?!An? |The |It |This |That |There |Each |Every )(?:[A-Z][a-z]+)|(?:An?|The) [a-z]+(?= (?:has|had|buys|bought|gets|got|finds|found)\\b)) ', x)) and m[1] not in _代}
    return 們.pop() if len(們) == 1 else 誰

def _誰有(叫: str, 後: list) -> str:
    別人 = {n for x in 後[:-1] for n in re.findall('(?:^|\\band )([A-Z][a-z]+) (?=[a-z]+ (?:\\d|one\\b|two\\b|three\\b))', x)} - {*_代, *叫.split(), 'Each', 'There', 'The'}
    別人 |= {m[1] for x in 後[:-1] for m in re.finditer('\\band ((?:his|her|their|the) [a-z]+) [a-z]+ (?:\\d|one\\b|two\\b|three\\b)', x)}
    if not 叫 or (別人 and re.search('\\b(?:are|is) (?:left|there)\\b|\\bthey\\b', 後[-1])):
        return 'There are '
    return f'{叫} have ' if 叫 == 'They' else f'{叫} has '

def _切完以後(格: dict, 段: str, 單: str, 物: str, 叫: str, 句們: list) -> tuple:
    一段 = 詞形.單(段)
    句們 = ([f"{叫} {re.sub('^(?:,? and (?:then )?|, then )', '', 格['尾'])}."] if 格.get('尾') else []) + 句們
    問 = 句們[-1]
    叫法 = '|'.join({單, 詞形.單(單) or 單, *[x for x in ('cm', 'mm', 'km') if _全名(x) == 單]})
    材 = (re.search(f'\\b(?:{叫法}) of (?:the |his |her )?([a-z]+(?: [a-z]+)?)(?= (?:is|are|was|were|do|does|did|has|have)\\b)', 問) or [None, 物])[1]
    問 = re.sub(f'^How much (?:of the )?({材})\\b', f'How many {單} of \\1', 問)
    問 = re.sub(f'^What length of (?:the )?({材}) (?:is|was)\\b', f'How many {單} of \\1 are', 問)
    問 = re.sub(f'^(?:What is the (?:total |combined )?length of|How long are) (?:the )?((?:\\d+|[a-z]+) {段})(?: together| in total| altogether)?\\?$', f'How many {單} of {材} are in \\1?', 問)
    出 = []
    for x in [*句們[:-1], 問]:
        for 份, _ in _幾分.values() if 格['半'] else ():
            x = re.sub(f'\\b(one|1|the other|a|each) {份}\\b(?! of)', f'\\1 {一段}', x)
            x = re.sub(f'\\b(\\d+|two|three) {份}s\\b(?! of)', f'\\1 {段}', x)
        x = re.sub('\\b(one|1) of (?:them|the pieces|these)\\b', f'\\1 {一段}', x)
        x = re.sub('\\b(\\d+|[a-z]+) of (?:them|these)\\b', lambda m: f'{m[1]} {段}' if m[1].isdigit() or m[1] in 數詞.整數詞() else m[0], x)
        x = re.sub(f'\\b({叫法}) of (?:the|his|her) {材}\\b', f'\\1 of {材}', x)
        出.append(re.sub(f'\\b((?:\\d+|many) (?:{叫法}))\\b(?! of\\b| long\\b)', f'\\1 of {材}', x))
    return (出, 材)

def 先問一段(題: str) -> tuple:
    if not re.search('\\binto\\b|\\bin half\\b', 題) or not 題.isascii():
        return ()
    *身, 問 = 題文正規.切句(題.strip()) or ['']
    中 = [(k, m) for k, x in enumerate(身) if (m := (_切.fullmatch(x) or _被切.fullmatch(x)))]
    if len(中) != 1 or len(re.findall('\\binto\\b|\\bin half\\b', ' '.join(身))) != 1:
        return ()
    k, m = 中[0]
    格 = m.groupdict()
    段 = 'pieces' if 格['半'] else 格['段'] or 格['段二'] or 格['段三']
    長, 長單 = (格['長'] or 格['長三'], 格['長單'] or 格['長單三'])
    分法 = _幾分[格['半'].split()[-1] if 格['半'] != 'in half' else 'halves'] if 格['半'] else ()
    幾 = str(分法[1]) if 分法 else '' if 長 else 格['幾'] if 格['幾'].isdigit() else str(數詞.整數詞().get(格['幾'], ''))
    一段 = 詞形.單(段)
    if not (長 and _長度(長單) or (幾 and int(幾) >= 2)) or not 一段 or 一段 == 段:
        return ()
    單 = _多長(' '.join([*身[:k], m.string[:m.end('物')]]))
    if not 單:
        return ()
    物 = 格['物'].split()[-1]
    if 物 == 'it':
        物 = _那條叫什麼(' '.join(身[:k]))
    if not 物:
        return ()
    誰 = 格.get('誰') or ''
    叫 = re.sub('^An? ', 'The ', _先叫名字(誰, 身[:k]))
    if re.search(f'^(?:How long|What is the length) .*\\b(?:each|one) (?:{一段}|half|third|fourth|quarter)\\b', 問) or (k == len(身) - 1 and (not 格.get('尾')) and re.match(f'How many {段} ', 問)):
        return ()
    if k == len(身) - 1 and (not 格.get('尾')) and re.match(f'How (?:long|many [a-z]+ long) (?:is|was) (?:it|the {re.escape(物)})\\b', 問):
        return ()
    別的 = [x for x in 身[:k] if not re.search('\\d', x) and x.split()[0] not in ('A', 'An', 'The')]
    句 = m.string[:m.start('尾')] + '.' if 誰 and 格['尾'] else m.string
    句 = 句[:m.start('半')] + f'into {幾} equal pieces.' if 分法 else 句
    if 誰 and 誰 not in _代:
        句 = 叫 + 句[len(誰):]
    幾段 = _誰有(叫 if 誰 else '', [*身[k + 1:], 問])
    每段 = f' {段}. Each {一段} has '
    單 = _全名(長單) if 長 else 單
    後, 材 = _切完以後(格, 段, 單, 物, 叫, [*身[k + 1:], 問])
    先 = re.sub('\\b(\\d+) ([a-z]+) of ([a-z]+)\\b', lambda m: f'a {m[1]}-{詞形.單(m[2]) or m[2]} {m[3]}' if _長度(m[2]) else m[0], ' '.join([*身[:k], 句]))
    if 誰 and 幾段 == 'There are ':
        後[0] = re.sub('^(?:He|She)\\b', 叫, 後[0])
    if 長:
        return (f'{先} How many {段} are there?', ' '.join([*別的, 幾段]), f"{每段}{長} {單} of {材}. {' '.join(後)}")
    return (f'{先} How long is each {一段}?', ' '.join([*別的, f'{幾段}{幾}{每段}']), f" {單} of {材}. {' '.join(後)}")

def 對半切(題: str) -> str:
    *身, 問 = 題文正規.切句(題.strip()) or ['']
    if not re.search('(?i)\\b(?:each|one) (?:piece|half|part)\\b', 問) or sum((bool(re.search('\\b(?:in half|into halves)\\b', x)) for x in 身)) != 1:
        return 題
    身 = [re.sub('\\b(?:in half|into halves)\\b', 'into 2 equal pieces', x) for x in 身]
    return ' '.join([*身, re.sub('\\b(each|one) half\\b', '\\1 piece', 問)])
_切成幾塊 = re.compile(f'(?:(?P<誰>(?:An?|The) [a-z]+|(?:(?:Mr|Mrs|Ms|Dr)\\. )?[A-Z][a-z]+) (?P<動>[a-z]+)(?: up)? (?P<整>it|(?:the|an?|his|her|each|every) (?P<名>[a-z]+))|(?P<整二>(?:An?|The|Each|Every) (?P<名二>[a-z]+)) (?:is|was) (?P<動二>[a-z]+)(?: up)?) into (?P<幾>\\d+|[a-z]+) (?:(?:{_一樣}) )?(?P<塊>[a-z]+)(?P<尾>(?:,? and (?:then )?|, then )[a-z]+ [^.]*)?\\.')

def _問塊(塊: str, 一塊: str, 問: str, 後: list) -> bool:
    if re.match(f'How many (?:[a-z]+ )?{塊}\\b', 問):
        return True
    return bool(re.search(f'\\b(?:each|every|per|a) {一塊}\\b', ' '.join(後)) and re.match('How much (?:money )?(?:do|does|did|will)\\b', 問))

def 切好有幾塊(題: str) -> str:
    import 切成幾份
    *身, 問 = 題文正規.切句(題.strip()) or ['']
    中 = [(k, m) for k, x in enumerate(身) if (m := _切成幾塊.fullmatch(x)) and (m['動'] or m['動二']) in 切成幾份.動詞們()]
    if len(中) != 1:
        return 題
    k, m = 中[0]
    塊, 整, 名 = (m['塊'], (m['整'] or m['整二']).lower(), m['名'] or m['名二'] or '')
    一塊 = 詞形.單(塊)
    if not 一塊 or 一塊 == 塊 or (not _問塊(塊, 一塊, 問, 身[k + 1:])) or (not (m['幾'].isdigit() or m['幾'] in 數詞.整數詞())) or re.search(f'\\b(?:{塊}|{一塊})\\b', ' '.join(身[:k])):
        return 題
    if 整.split()[0] in ('each', 'every'):
        多 = re.findall(f'\\b(\\d+|[a-z]+) (?:[a-z]+ )?{名}s\\b', ' '.join(身[:k]))
        換 = f"Each {名} has {m['幾']} {塊}." if len(多) == 1 else ''
    elif 整 != 'it' and 詞形.單(名) not in ('', None, 名):
        return 題
    else:
        換 = f"{_誰有(m['誰'] or '', [*身[k + 1:], 問])}{m['幾']} {塊}."
    if m['尾']:
        換 = f"{換} {m['誰']} {re.sub('^(?:,? and (?:then )?|, then )', '', m['尾'])}." if m['誰'] else ''
    return ' '.join([*身[:k], 換, *身[k + 1:], 問]) if 換 else 題
_一條多長 = re.compile(f'(?P<每>(?:Each|Every) (?:one|(?P<件>[a-z]+))) (?:(?:is|was|measures|measured) (?P<幾>\\d+(?:\\.\\d+)?) (?P<單>[a-z]+)(?: long| in length)?|(?:weighs|weighed|holds|held|contains|contained) (?P<幾二>\\d+(?:\\.\\d+)?) (?P<單二>[a-z]+))\\.')

def 一條就是有幾吋(題: str) -> str:
    if not 題.isascii() or not re.search('\\b(?:Each|Every)\\b', 題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    q = re.match('How many (?P<單>[a-z]+) of (?P<材>[a-z]+)\\b', 問)
    們 = [(i, m) for i, x in enumerate(身) if (m := _一條多長.fullmatch(x))]
    if not q or len(們) != 1 or (not (要 := 單位換算.單位(q['單']))):
        return 題
    i, m = 們[0]
    幾, 單 = (m['幾'] or m['幾二'], m['單'] or m['單二'])
    件, 材 = (m['件'] or q['材'], q['材'])
    if not (有 := 單位換算.單位(單)) or 有.dim != 要.dim or 有.canon != 要.canon or (not (件 == 材 or re.search(f'\\b\\d+ {re.escape(詞形.單(件) or 件)}[a-z]* of {材}\\b', ' '.join(身[:i])))):
        return 題
    if not re.search(f'\\b(?:\\d+|[a-z]+) (?:[a-z]+ )?{re.escape(件)}(?:s|es)\\b', ' '.join(身[:i])):
        return 題
    身[i] = f'Each {件} has {幾} {單} of {材}.'
    同 = '|'.join({單, q['單'], *單位換算.單位(單).english})
    身 = [x if k == i else re.sub(f'\\b(\\d+(?:\\.\\d+)? (?:{同}))\\b(?! of\\b| long\\b)', f'\\1 of {材}', x) for k, x in enumerate(身)]
    return ' '.join([*身, 問])
