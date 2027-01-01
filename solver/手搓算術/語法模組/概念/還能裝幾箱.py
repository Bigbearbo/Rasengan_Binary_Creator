# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
_表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _或(項: str) -> str:
    return '(?:' + '|'.join(_表[項]) + ')'

def _一箱(文: str):
    出 = []
    for m in re.finditer('\\b(?:(?:into|in|to|as many|many|and|with) )(?:(?:the|his|her|full|complete|completely full|whole|small|big|large|new|empty) )*(?P<箱>[a-z]+)(?P<接> of | that (?:can |will |each )?(?:hold|holds|fit|fits|carry|carries|contain|contains) | holding | with | for )(?:exactly |only |just |up to )?(?P<n>\\d+)(?: [a-z]+)?(?: each| apiece| in each)?', 文):
        import 文法部件
        import 詞形
        if 詞形.單(m['箱']) in _表['不是箱子']:
            continue
        if m['接'] in (' of ', ' with ', ' for ') and (not {'容器', '一群人'} & {*文法部件.型別(詞形.幹(m['箱']) or m['箱'])}) and ((詞形.幹(m['箱']) or m['箱']) not in _表['也算箱子']):
            continue
        出.append(m)
    return 出

def _要什麼(問: str) -> str:
    低 = 問.lower()
    if re.search(f"\\b{_或('問別的')}\\b", 低):
        return ''
    from . import 裝滿幾份 as 滿份
    if 滿份.問哪個(滿份.換問(問)) == '滿的裡面':
        return '裡'
    if re.search(f"\\b{_或('問要幾箱')}\\b", 低):
        return '要'
    if re.match('how many (?:completely |entirely )?(?:full|complete|whole|filled)\\b', 低):
        return '滿'
    if re.search(f"\\b{_或('問剩')}\\b", 低):
        return '剩'
    if re.search(f"\\b{_或('問滿')}\\b", 低) or re.match('how many [a-z ]+? (?:can|could|does|did|will|are) (?:be |he |she |they |the [a-z]+ )?(?:be )?(?:fill|filled|make|made|pack|packed|get|form|formed|sell|there)\\b', 低):
        return '滿'
    return ''

def 先換(題: str, 問一題) -> str:
    import 題文正規
    from .留下其餘 import _有留著
    if any((_有留著(x) for x in 題文正規.切句(題)[:-1])):
        return ''
    from .認角色 import 後面只講一份
    import 出口檢查
    import 句子成分
    if 出口檢查.說除了((題文正規.切句(題) or [''])[-1]):
        return ''
    if 後面只講一份(題) or (句子成分.是人名(題.split()[0]) and re.search('[Tt]hey (?:all )?[a-z]+ all (?:of )?their ', 題)):
        return ''
    return _裝的那句(題, 問一題) or _每箱幾個(題, 問一題)

def _每箱幾個(題: str, 問一題) -> str:
    import 詞形
    import 題文正規
    from . import 一進一出 as 進出
    句們 = [進出._數字(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    if not 2 <= len(句們) <= 8:
        return ''
    *身, 問 = 句們
    if (m := re.match('((?:If|When|Since) .*\\d.*), ((?:at least )?(?:how many|what is the) .+)$', 問)):
        身, 問 = ([*身, m[1] + '.'], m[2])
    問 = re.sub('^(?:After|Once|When) [^,\\d]*, (?=how many)', '', 問)
    要 = _要什麼(問[:1].lower() + 問[1:]) if re.match('(?i)(?:at least )?(?:how many|what is the (?:smallest|fewest|least|minimum|lowest) number)\\b', 問) and (not re.search('\\d', 問)) else ''
    if not 要:
        return ''
    頭 = '(?:(?:To|In order to) [^,\\d]*, )?(?:If )?'
    副 = '(?:exactly |only |just |up to |at most |no more than |a maximum of )?'
    箱 = '(?:(?:[a-z-]+ ){0,3}?)(?P<箱>[a-z]+)'
    中 = [(i, m) for i, x in enumerate(身) for 式 in (f'{頭}(?:[Ee]ach|[Ee]very|[Aa]) {箱} (?:can |will |is able to )?(?:only )?(?:holds?|fits?|carr(?:y|ies)|contains?|takes?|stores?|needs?|has|gets?) {副}(?P<n>\\d+)(?P<樣>(?: [a-z]+){{0,3}}?)(?: at most| each)?\\.', f'{頭}(?:[A-Z]?[a-z.]+ ){{1,3}}(?:then )?(?:can |will |wants? to |plans? to )?(?:packs?|puts?|places?|ties|tie|fits?|loads?|slips?|arranges?|stores?|seals?|sets?|drops?) {副}(?P<n>\\d+)(?P<樣>(?: [a-z]+){{0,3}}?) (?:into|in|inside|on|onto|to) (?:each|every) {箱}\\.') if (m := re.fullmatch(式, x))]
    if len(中) != 1 or int(中[0][1]['n']) < 2:
        return ''
    i, m = 中[0]
    留 = [x for x in 身[:i] + 身[i + 1:] if re.search('\\d', x) or not re.search(f"\\b{_或('裝的動作')}(?:s|ed|es)?\\b[^.]*\\b(?:into|in|inside|on)\\b", x)]
    if any((re.search('\\d', x) for x in 身[i + 1:])) or not re.search('\\d', ' '.join(留)) or re.search(f"(?i)\\b(?:{'|'.join(_表['不碰'])}|each|every)\\b", ' '.join([*留, 問.replace('each other', '')])):
        return ''
    身文, 幹 = (' '.join(留), lambda w: 詞形.幹(w) or w)
    物們 = {幹(x) for x in re.findall('(?<![\\w.])\\d+ (?:[a-z-]+ ){0,3}?([a-z]+s)\\b', 身文)} - {'one'}
    問的 = re.search('(?i)how many ((?:completely |entirely )?(?:full |more )?(?:[a-z]+ ){1,2}?)(?:can|could|does|do|did|will|are|is|remain|must|would|of|to|needed|required)\\b|number of ([a-z ]+?) (?:needed|required|to|that|he|she|they)\\b', 問)
    問物 = 幹((問的[1] or 問的[2]).split()[-1]) if 問的 else ''
    名們 = {w for x in 留 for w in re.findall('^([A-Z][a-z]+)\\b', x) if w not in ('There', 'The', 'A', 'An', 'He', 'She', 'They', 'It', 'Then', 'On', 'In', 'At', 'After', 'Before', 'Later', 'Next', 'Finally', 'From', 'During')}
    if len(名們) > 1 or not {w for w in re.findall('(?<=[a-z] )[A-Z][a-z]+', 問)} <= {*re.findall('[A-Z][a-z]+', ' '.join(身))} or (要 == '滿' and (not re.search('\\b(?:full|fully|complet\\w+|fill|whole|can|could)\\b', 問) or re.search('\\b(?:must|need|needs|buy)\\b', 問))):
        return ''
    if m['樣'] and 幹(m['樣'].split()[-1]) not in 物們 or not 問物 or (問物 not in 物們 or len((問的[1] or 'x').split()) > 1) if 要 == '剩' else 問物 != 幹(m['箱']) or 問物 in 物們:
        return ''
    return _收尾(留, m['n'], 要, 問一題)

def _那半(字: str) -> set:
    from 常識 import 兩半
    return {*兩半.另一半(字)}

def _裝的那句(題: str, 問一題) -> str:
    import 題文正規
    from . import 一本帳
    from . import 一進一出 as 進出
    句們 = [進出._數字(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    if not 2 <= len(句們) <= 7 or not re.match('(?i)(?:how many|what is the (?:smallest|fewest|least|minimum) number)\\b', 句們[-1]) or re.search(f"(?i)\\b{_或('不碰')}\\b", 題):
        return ''
    *身, 問 = 句們
    要 = _要什麼(問)
    箱們 = [(i, m) for i, s in enumerate([*身, 問.rstrip('?')]) for m in _一箱(s)]
    數出 = {m['n'] for _, m in 箱們}
    if not 要 or len(數出) != 1:
        return ''
    n = 數出.pop()
    if re.sub(f'\\b{n}\\b', '', re.sub('[^\\d ]', ' ', 問)).strip():
        return ''
    留, 物 = ([], '')
    裝的句 = [i for i, m in 箱們 if i < len(身) and m[0].split()[0] != 'and']
    for i, s in enumerate(身):
        if re.match(f"(?i){_或('不滿的不算')}", s):
            continue
        for m in reversed([x for k, x in 箱們 if k == i]):
            if m[0].startswith('and '):
                s = s[:m.start()].rstrip(' ,') + s[m.end():]
                continue
            前 = s[:m.start()]
            斷 = max((x.end() for x in re.finditer('(?:^|, (?:and |then |and then )?|(?:,)? and (?:then )?|\\bthen )(?=(?:[a-z]+ ){0,3}?(?:packs?|packed|puts?|places?|placed|stores?|stored|sorts?|sorted|arranges?|arranged|boxe[sd]|bags?|bagged|wants to|will|divides?|loads?|loaded|fills?|filled|are|is)\\b)', 前)), default=0)
            頭 = 前[:斷]
            if re.search('\\d', 前[斷:]):
                return ''
            if any((_那半(w) & {*re.findall('[a-z]+', ' '.join(身[:i]).lower())} for w in re.findall('[a-z]+', 前[斷:].lower()))):
                return ''
            s = re.sub('(?:, (?:and |then |and then )?|,? and (?:then )?|\\bthen )$', '', 頭).strip()
            尾 = 句們[i][m.end():].strip(' .')
            if re.search('\\d', 尾):
                return ''
            s = s + '.' if s else ''
        if 裝的句 and i > max(裝的句) and re.search('\\d', s):
            return ''
        if s:
            留.append(s if s.endswith('.') else s + '.')
    return _收尾(留, n, 要, 問一題)

def _收尾(留: list, n: str, 要: str, 問一題) -> str:
    from . import 一本帳
    數們 = re.findall('(?<![\\w.])(\\d+) ((?:[a-z-]+ ){0,3}?[a-z]+s)\\b', ' '.join(留))
    數們 = [x for x in 數們 if x[1].split()[-1] not in ('ones', 'days', 'hours', 'minutes')]
    if not 數們 or int(n) < 2 or len({x[1].split()[-1] for x in 數們}) > 1:
        return ''
    物 = 數們[0][1].split()[-1]
    if len(re.findall('\\d+', ' '.join(留))) == 1:
        現 = 數們[0][0]
    else:
        答們 = set()
        for q in (f'How many {物} are left?', f'How many {物} are there now?', f'How many {物} remain?'):
            全 = ' '.join([*留, q])
            for 用 in (全, 一本帳.先換(全, 問一題)):
                if 用 and (果 := 問一題(用))['判'] == '答':
                    答們.add(str(果['答']))
        if len(答們) != 1:
            return ''
        現 = 答們.pop()
    if not re.fullmatch('\\d+', 現):
        return ''
    return f'There are {現} marbles. Each box holds {n} marbles. ' + {'滿': 'How many full boxes can be filled?', '裡': 'How many marbles are in the full boxes?', '剩': 'How many marbles are left over?', '要': 'How many boxes are needed to hold all the marbles?'}[要]
