# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
import 詞形
from 基本.查 import 用處的字
_表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
_的 = re.compile('(?P<誰>(?:The |A )?[A-Z]?[a-z]+) (?P<想>[^,]*), but (?:(?P<代>[a-z]+) )?only (?P<動>[a-z]+)(?= )')
_從 = re.compile('(?<=[a-z]) from (?P<哪>[a-z]+)(?: nearby)? (?P<地>[a-z]+)(?=[,.])')

def _大寫(字: str) -> str:
    return 字[:1].upper() + 字[1:]

def _換一條(句: str, 條: dict) -> str:
    import 數詞
    import 切先後
    from 文法部件 import 動型

    def 換(m) -> str:
        格 = m.groupdict()
        if (動 := 格.get('動')):
            原 = 詞形.動詞原形(動)
            if not 原 or (條.get('動要變過') and 原 in (動, 'be', 'have')) or ('動型' in 條 and (原 != 動 or 動型(原)[0] not in 條['動型'])):
                return m[0]
            格 |= {'動原': 原, '動過': 切先後._過去(原)}
        if (數 := 格.get('數')) and (not 數.isdigit()) and (數 not in 數詞.整數詞()):
            return m[0]
        return 條['成'].format(**格, a大=_大寫(格.get('a') or ''))
    return re.sub(條['式'], 換, 句)

def _但只做了(句: str) -> str:
    m = _的.match(句)
    if not m or m['誰'] == 'It' or (m['代'] and (m['代'] not in 用處的字('做事的代名詞') or m['代'] == 'it')) or (詞形.動詞原形(m['動']) in (None, '', m['動'])):
        return 句
    人 = m['誰'] if m['誰'][:1].isupper() and ' ' not in m['誰'] and (m['誰'].lower() not in 用處的字('做事的代名詞')) else m['誰'][0].lower() + m['誰'][1:]
    新 = f"{m['誰']} {m['想']}, but {人} only {句[m.start('動'):]}"
    物, 光 = (re.search(' ([a-z]+)$', m['想']), re.search('\\d\\.$', 新))
    return f'{新[:-1]} {物[1]}.' if 物 and 光 else 新

def _不問從哪來(句: str, 題: str, 問: str) -> str:
    from 文法部件 import 型別
    m = _從.search(句)
    if not m or m['哪'] not in {'their', 'his', 'her', *用處的字('另外的')} or '地方' not in 型別(m['地']) or (題.count(m['地']) != 1) or (not {*re.findall('[a-z]+', 問)} & {'together', *用處的字('全部'), *用處的字('合起來')}):
        return 句
    return re.sub('(?<=\\d )more ', '', 句[:m.start()]) + 句[m.end():]

def _同一個動作(身們: list) -> list:
    from 文法部件 import 動型
    m = re.match('((?:If [^,?]*, h|H)ow many [a-z ]+ did they )([a-z]+)( [a-z ]+\\?)$', 身們[-1])
    if not m or not {*m[3].strip(' ?').split()} & {'together', *用處的字('全部'), *用處的字('合起來')}:
        return 身們
    if m[1].startswith('If '):
        條, 問 = 身們[-1][3:].split(', how many ', 1)
        新 = _同一個動作([*身們[:-1], _大寫(條) + '.', f'How many {問}'])
        return 新 if 新[-1] != f'How many {問}' else 身們
    有 = [x for x in 身們[:-1] if re.search('\\d', x)]
    們 = [{詞形.動詞原形(w) for w in re.findall('[a-z]+(?= \\d)', x)} - {None, '', 'be', 'have'} for x in 有]
    動們 = {d for x in 們 for d in x}
    if len(有) < 2 or any((len(x) != 1 for x in 們)) or m[2] in 動們 or any((動型(d)[0] != '拿到' for d in (m[2], *動們))):
        return 身們
    前 = 身們[:-1]
    if len(動們) > 1:
        前 = [re.sub('\\b(?:' + '|'.join(sorted({w for d in 動們 for w in 詞形.詞形們(d)})) + ')(?= \\d)', 'got', x) for x in 前]
        動們 = {'get'}
    return [*前, f'{m[1]}{動們.pop()}{m[3]}']

def _那一隊(身們: list) -> list:
    import 句子成分
    from 文法部件 import 型別
    from 概念.一進一出 import _是一群
    主們 = {m[1] for x in 身們[:-1] if (m := re.match('(The (?:[A-Z]?[a-z]+ )??[A-Z]?[a-z]+) [a-z]+(?: up| down| in| out| off)? \\d', x))}
    if len(主們) != 1 or 'did they ' not in 身們[-1]:
        return 身們
    主 = 主們.pop()
    餘 = ' '.join(身們[:-1]).replace(主, '')
    別人 = any((w in 用處的字('做事的代名詞') or '人' in 型別(w) for w in re.findall('\\b[a-z]+\\b', 餘))) or any((句子成分.是人名(w) for w in re.findall('(?<=[a-z] )[A-Z][a-z]+\\b', 餘)))
    if 別人 or not _是一群(主.split()[-1].lower()):
        return 身們
    return [*身們[:-1], 身們[-1].replace('did they', f'did the {主[4:]}', 1)]

def _幾樣東西(問: str, 前文: str) -> str:
    from 大類小類 import _是一種
    m = re.search('\\bpieces of ([a-z]+)(?= (?:did|does|do|were|was|are)\\b)', 問)
    return 問.replace(m[0], 'items') if m and (not re.search(f'\\b{m[1]}\\b', 前文)) and (_是一種(m[1], 'rubbish') or _是一種(m[1], 'waste')) else 問

def _還沒給(句: str, 物: str, 問: str='') -> bool:
    from 大類小類 import _是一種
    m = re.match(f'(?:Then )?[A-Za-z]+ (picks?|picked|picks? out|picked out|chooses?|chose|selects?|selected|sets? aside|puts? aside|saves?|saved) \\d+ (?:[a-z]+ )?{物} (?:to|for) [^.]*\\b(?:later|tomorrow|tonight|next [a-z]+)\\.$', 句, re.I)
    只挑 = None if m else re.match(f'(?:Then )?[A-Za-z]+ (picks out|picked out) \\d+ (?:[a-z]+ )?{物}\\.$', 句)
    if 只挑 and (not 問.endswith(' have left?')):
        return True
    m = m or 只挑
    單 = 詞形.幹(物) or 物
    if not m or (' out' not in m[1] and m[1].lower().startswith('pick') and any((_是一種(單, w) for w in ('edible fruit', 'fruit', 'plant', 'flower', 'vegetable', 'berry')))):
        return False
    if 詞形.動詞原形(m[1].split()[0]) in ('pick', 'choose', 'select'):
        from 事實種類 import 分不清, 題目沒說
        raise 分不清(題目沒說(f'挑出來的那些 {物} 算不算還剩下的'))
    return True

def _不影響的(身們: list) -> list:
    有 = re.match('How many ([a-z]+) (?:does|do|did) (?:[a-z]+ )?[A-Za-z]+ (?:still )?have(?: left| now)?\\?$', 身們[-1])
    出 = []
    for i, 句 in enumerate(身們):
        給看 = 有 and i and re.match(f'(?:Then )?[A-Z][a-z]+ ([a-z]+) (?:(?:an?|his|her|the) [a-z]+ \\d+ {有[1]}|\\d+ {有[1]} to (?:an?|his|her|the|[A-Z]) ?[a-z]+)\\.$', 句)
        if 給看 and i < len(身們) - 1 and ((詞形.動詞原形(給看[1]) or '') in _表['給人看']):
            continue
        if 有 and 0 < i < len(身們) - 1 and _還沒給(句, 有[1], 身們[-1]):
            continue
        換錢 = re.search('\\b(?:trade|exchange|change)[sd]?\\b.*\\ball\\b.*\\bfor (?:whole )?\\$\\d+ bills\\b|\\ball\\b.*\\bexchanged (?:in)?to (?:whole )?\\$\\d+ bills\\b', 句)
        又說 = re.match('[A-Z][a-z]+ adds the (?:new )?([a-z]+) to (?:the|his|her|their) (\\d+) \\1\\b', 句)
        if i < len(身們) - 1 and (換錢 or (又說 and any((re.search(f'\\b{又說[2]} {又說[1]}\\b', x) for x in 身們[:i])))):
            continue
        出.append(句)
    return 出

def _新的也是(身們: list) -> list:
    if any((re.search('\\bold\\b', x) for x in 身們)) or re.search('\\bnew\\b', 身們[-1]):
        return 身們
    from 文法部件 import 動型
    主 = re.match('([A-Z][a-z]+) (?:has|had) \\d+ ', 身們[0])
    if not 主:
        return 身們
    出 = []
    for 句 in 身們:
        m = re.search(f'^(?:[A-Z][a-z ]+, )?(?:{主[1]}|She|He|They) ([a-z]+) (?:\\d+|(?:twice|\\d+ times) as many|some) new (?=[a-z]+)', 句, re.I)
        出.append(句.replace(' new ', ' ', 1) if m and 動型(詞形.動詞原形(m[1]) or m[1])[0] in ('拿到', '用錢換進來') else 句)
    return 出

def _放進哪裡(身們: list) -> list:
    出 = []
    for 句 in 身們[:-1]:
        m = re.search('^[A-Z][a-z]+ puts? [^,]*\\b(?P<哪>in|on) (?P<冠>an?) (?P<地>[a-z]+)\\.$', 句)
        出.append(f"{句[:m.start('冠')]}the {m['地']}." if m and re.search(f"\\bput {m['哪']} the {m['地']}\\b", 身們[-1]) else 句)
    return [*出, 身們[-1]]

def _能賣幾個(身們: list) -> list:
    from 文法部件 import 動型
    m = re.match('How many ([a-z ]+?) (?:can|could|will|are) (.+?) (?:be )?(?:able to )?sell(?: at the [a-z]+)?\\?$', 身們[-1])
    做的 = [re.match('(.+?) ([a-z]+) \\d+ (?:[a-z]+ )?([a-z]+)\\.$', x) for x in 身們[:-1]]
    if not m or len(做的) < 2 or (not all(做的)) or (len({x[3] for x in 做的} | {m[1].split()[-1]}) != 1) or (len({詞形.動詞原形(x[2]) for x in 做的}) != 1) or (動型(詞形.動詞原形(做的[0][2]) or '')[0] != '做出'):
        return 身們
    if m[2] != 'they' and {x.lower() for x in re.split(' and ', m[2])} != {x[1].lower() for x in 做的}:
        return 身們
    return [*身們[:-1], f'How many {m[1]} did they {詞形.動詞原形(做的[0][2])} in all?']

def _那兩群(身們: list) -> list:
    from 概念.一進一出 import _是一群
    m = re.search('\\bdid (the [a-z]+) and (the [a-z]+)(?= [a-z]+ (?:in all|altogether|in total)\\?$)', 身們[-1])
    主們 = [x[1].lower() for y in 身們[:-1] if (x := re.match('(The [a-z]+) ', y))]
    if not m or len(主們) != len(身們) - 1 or {*主們} != {m[1], m[2]} or (not any((_是一群(w.split()[1]) or w == 'the group' for w in 主們))):
        return 身們
    return [*身們[:-1], 身們[-1].replace(m[0], 'did they')]

def _剩下的都拿走(身們: list) -> list:
    from 文法部件 import 動型
    問 = re.match('How many ([a-z]+) (?:are|were|will be) (?:left|remaining)(?: in the [a-z]+)?\\?$', 身們[-1])
    拿 = len(身們) > 2 and re.match('(?:Then )?(?:The )?[A-Z]?[a-z]+(?: himself| herself)? (?:is |are |was |were )?([a-z]+) the rest(?: of (?:the [a-z]+|them))?\\.$', 身們[-2])
    頭 = re.search('\\b(\\d+) ([a-z]+)\\b', 身們[0])
    if not 問 or not 拿 or (not 頭) or (頭[2] != 問[1]) or re.search('\\babout\\b|\\balmost\\b', 身們[0]) or (動型(詞形.動詞原形(拿[1]) or '')[0] not in ('拿到', '用掉', '用錢換進來')):
        return 身們
    return [f'There were {頭[0]} in the basket.', f'{頭[0]} were removed.', f'How many {問[1]} are left in the basket?']

def _有一段沒說(身們: list) -> list:
    if len(身們) != 3:
        return 身們
    問 = re.match('How many (?P<物>[a-z]+) did (?P<誰>[A-Za-z]+) (?P<動>[a-z]+) (?P<時>(?:in|on|at) (?:the )?[A-Za-z]+)\\?$', 身們[2])
    頭 = re.match('(?P<誰>[A-Z][a-z]+) (?P<動>[a-z]+) (?=\\d)', 身們[0])
    總 = re.match('(?P<誰>[A-Z][a-z]+) (?P<動>[a-z]+) (?:a total of )?(?P<n>\\d+) (?P<物>[a-z]+)(?: (?:in all|in total|altogether|(?:in|for|during) the (?:day|week|month|year)|that day))\\.$', 身們[1])
    if not (問 and 頭 and 總) or len({詞形.動詞原形(x['動']) or x['動'] for x in (問, 頭, 總)}) != 1 or 總['物'] != 問['物'] or (總['誰'] not in (頭['誰'], 'He', 'She')):
        return 身們
    段們 = re.findall('(\\d+|some)(?: more)?(?: ([a-z]+))? ((?:in|on|at) (?:the )?[A-Za-z]+)', 身們[0])
    餘 = re.sub('(\\d+|some)(?: more)?(?: ([a-z]+))? ((?:in|on|at) (?:the )?[A-Za-z]+)', '', 身們[0][頭.end():])
    沒說 = [t for n, _, t in 段們 if n == 'some']
    if len(沒說) != 1 or len(段們) < 2 or re.sub('[,. ]|\\band\\b', '', 餘) or any((w not in ('', 問['物']) for _, w, _ in 段們)) or (問['時'] not in [t for *_, t in 段們]):
        return 身們
    if 問['時'] != 沒說[0]:
        n = next((n for n, _, t in 段們 if t == 問['時']))
        return [f"{頭['誰']} {頭['動']} {n} {問['物']}.", f"How many {問['物']} did {頭['誰']} {問['動']}?"]
    return [f"There were {總['n']} {問['物']} in the box.", *(f"{n} {問['物']} were removed." for n, *_ in 段們 if n != 'some'), f"How many {問['物']} are left in the box?"]

def _要一樣多(身們: list) -> list:
    m = re.search('(?:^|, )how many more ([a-z]+) ([a-z]+) (?:are|were) needed(?P<同> (?:to|so) [a-z ]*(?:the same|equal)[a-z ]*)?\\?$', 身們[-1], re.I)
    同 = [x for x in 身們[:-1] if re.search('\\b(?:the same as|equal to|equals)\\b', x) and re.search('\\b(?:when|if|until|unless|must|should|needs?)\\b', x) and (not re.search('\\d', x))]
    餘 = ' '.join([*(x for x in 身們[:-1] if x not in 同), 身們[-1][:m.start()] if m else ''])
    有 = re.findall('\\b(\\d+) ([a-z]+) ([a-z]+)\\b', 餘)
    if not m or len(同) + bool(m['同']) != 1 or len(有) != 2 or (len(re.findall('\\d+', 餘)) != 2) or ({k[2] for k in 有} != {m[2]}) or (m[1] not in {k[1] for k in 有}) or (同 and (not all((re.search(f'\\b{k[1]}\\b', 同[0]) for k in 有)))) or (not re.search('\\bthere (?:are|were) \\d', 餘, re.I)):
        return 身們
    別 = next((k for k in 有 if k[1] != m[1]), None)
    return [*(f"There are {' '.join(k)}." for k in 有), f'How many more {別[1]} {別[2]} than {m[1]} {m[2]} are there?'] if 別 else 身們

def _要再多少才夠(身們: list) -> list:
    m = re.search('how many (?P<單>[a-z]+)(?: of (?P<物>[a-z]+))? (?:does|do) (?P<誰>(?:the )?[A-Za-z]+) (?:already |now )?have(?: already| now)?\\?$', 身們[-1], re.I)
    if not m:
        return 身們
    import 換成問的單位
    文 = 換成問的單位.寫全(' '.join(身們))[:-len(m[0])]
    單, 物 = (m['單'], m['物'])
    尾 = f' of {物}' if 物 else ''
    全們 = [k for k in re.finditer(f'\\b(?:needs?|requires?) (?:a total of )?(\\d+) {單}{尾}(?! more)\\b', 文)]
    差們 = [k for k in re.finditer(f'\\b(?P<副>just |still |only |now )?needs? (\\d+) (?P<a>more )?{單}(?P<b> more)?\\b', 文) if k['副'] in ('just ', 'still ', 'only ') or k['a'] or k['b']]
    全們 = [k for k in 全們 if k.group(1) not in {d.group(2) for d in 差們} or not 差們]
    if len(全們) != 1 or len(差們) != 1 or 全們[0].start() > 差們[0].start() or (int(差們[0][2]) > int(全們[0][1])) or (物 and any((re.search(f'\\b{re.escape(物)}\\b', k) for k in re.findall('\\d+ [^.]*', 文[:全們[0].start()])))):
        return 身們
    別的 = [n for n in re.findall('(\\d+) ([a-z]+(?: of [a-z]+)?)', 文) if n[0] not in (全們[0][1], 差們[0][2])]
    if any((not 物 or not x.startswith(f'{單} of ') or x == f'{單} of {物}' for _, x in 別的)):
        return 身們
    東 = f'{單}{尾}'
    return [f'Tom needs {差們[0][2]} more {東} to have {全們[0][1]} {東}.', f'How many {東} does Tom have?']

def _她是誰(身們: list) -> list:
    import 句子成分
    人 = lambda s: {w for w in re.findall('\\b[A-Z][a-z]+\\b', s) if 句子成分.是人名(w)}
    前, 問的 = (' '.join(身們[:-1]), 人(身們[-1]))
    頭 = re.match('(?:She|He) ', 身們[0])
    if not 頭 or len(問的) != 1 or 人(前) or re.search('\\b(?:friend|brother|sister|mom|dad|mother|father|boy|girl|man|woman)s?\\b', 前, re.I):
        return 身們
    return [身們[0].replace(頭[0], f'{問的.pop()} ', 1), *身們[1:]]

def _先說大概(身們: list) -> list:
    import 數詞
    for i, 句 in enumerate(身們[:-1]):
        m = re.match('(?P<誰>(?:The |A )?[A-Z]?[a-z]+)(?:, [^,\\d]+,)? (?:(?:is|was|are|were) (?P<動>[a-z]+)|(?:decided|wanted|planned|started|began) to (?P<原>[a-z]+))(?: away| out| off)? (?:some|a few|several|part|a lot|many) [^\\d]*\\.$', 句)
        原 = m and (詞形.動詞原形(m['動']) if m['動'] and m['動'].endswith('ing') else m['原'])
        if not 原 or m['誰'].lower() in 用處的字('做事的代名詞') or {*re.findall('[a-z-]+', 句.lower())} & {*數詞.整數詞()}:
            continue
        後 = ' '.join(身們[i + 1:])
        做了 = [k for k in re.finditer('\\b([a-z]+)\\b(?=(?: away| out| off)?(?: only| just)? (\\d+|[a-z]+)\\b)', 後) if 詞形.動詞原形(k[1]) == 原 and (k[2].isdigit() or k[2] in 數詞.整數詞())]
        代 = re.search('\\b(?:he|she|they|it)\\b', 後, re.I)
        if len(做了) != 1 or not 代 or re.search('(?<!^)\\b[A-Z][a-z]+\\b|^(?!If )[A-Z][a-z]+ ', 後[:代.start()]):
            continue
        誰 = m['誰'] if 代.start() == 0 or m['誰'].split()[0] not in ('The', 'A') else 'the ' + m['誰'].split()[-1]
        import 題文正規
        return [*身們[:i], *題文正規.切句(後[:代.start()] + 誰.replace('A ', 'The ') + 後[代.end():])]
    return 身們

def _沒說用幾個(身們: list) -> list:
    if len(身們) != 3 or not re.match('How many ', 身們[-1]):
        return 身們
    m = re.match('After [a-z]+ing (?:an?|the|some|his|her|their) [^,\\d]+?,? (?P<代>he|she|they) (?:had|has|have) (?:only )?(?P<n>[a-z\\d-]+) (?P<物>[a-z]+) left\\.$', 身們[1])
    if not m or not re.search(f" [a-z\\d-]+ {m['物']}\\.$", 身們[0]):
        return 身們
    return [身們[0], f"{_大寫(m['代'])} used some {m['物']}.", f"{_大寫(m['代'])} {('have' if m['代'] == 'they' else 'has')} {m['n']} {m['物']} left.", 身們[-1]]

def _走了還有(身們: list) -> list:
    import 數詞
    from 文法部件 import 型別
    幾, 事 = ('(?P<m>\\d+|[a-z]+)(?: (?P<乙>[a-z]+))??', '(?P<事>(?:(?:are|were|have|had) )?[a-z]+(?: (?:away|off|on|in|out|up|down|home))?(?: at (?:the )?[a-z ]+?)?)(?:,? and (?P<又>\\d+|[a-z]+)(?: more)?(?: (?:[a-z]+))?? (?P<再>[a-z]+(?: (?:away|off|on|in|out))?))?')
    地 = '(?P<地>(?:[a-z]+ )?(?!now\\b)[a-z]+)'
    有 = f"(?P<冠>an?|the|[a-z]+'s) {地} (?:now )?(?P<有>has|had) (?:\\d+ (?P<別>[a-z]+) and )?(?:only )?(?P<n>\\d+) (?P<甲>[a-z]+)(?: (?:left|remaining|now))?"
    在 = f"there (?:are|were) (?:only |now )?(?P<n>\\d+) (?P<甲>[a-z]+) (?:left |remaining |still )?(?:on|in|at) (?P<冠>an?|the|[a-z]+'s) {地}"
    們 = [f'{x} (?:right |just )?after {幾} {事}\\.' for x in (有, 在)] + [f'after {幾} {事}, {x}\\.' for x in (有, 在)]
    兩 = [f'{幾} {事}\\. {x}\\.' for x in (有, 在)] if len(身們) > 2 and re.search('\\b(?:now|left|remaining|still|has)\\b', 身們[1]) else []
    用, m = next(((i, k) for i, 式們 in ((1, 們), (2, 兩)) for x in 式們 if (k := re.fullmatch(x, ' '.join(身們[:i]), re.I))), (0, None))
    if m and any((k and (not k.isdigit()) and (k.lower() not in 數詞.整數詞()) for k in (m['m'], m['又']))):
        return 身們
    if m and m.groupdict().get('別') and re.search(f"\\b{m['別']}\\b", ' '.join(身們[用:])):
        return [re.sub(',? (?:right |just )?after [^.]+(?=\\.$)', '', 身們[0]), *身們[1:]] if 用 == 1 and (not re.match('After ', 身們[0])) and (not re.search('\\b(?:before|first|originally)\\b', 身們[-1])) else 身們
    if not m or (m['乙'] and m['乙'] != m['甲'] and (not ('人' in 型別(m['乙']) and m['甲'] in _表['誰都算']))) or (m.groupdict().get('有') and (not {*型別(m['地'].split()[-1])} & {'車', '地方', '容器', '一群人', '植物'})) or (not 詞形.動詞原形(m['事'].split()[-1 if m['事'].split()[0] in ('are', 'were', 'have', 'had') else 0])):
        return 身們
    冠, 又 = (m['冠'] if "'" in m['冠'] else '', f" and {m['又']} {m['甲']} {m['再']}" if m['又'] else '')
    return [f"{冠 or 'A'} {m['地']} had some {m['甲']}.", f"Then {m['m'].lower()} {m['甲']} {m['事']}{又}.", f"Now {冠 or 'the'} {m['地']} has {m['n']} {m['甲']}.", *身們[用:-1], re.sub(' before that\\?$', ' before?', 身們[-1])]

def 照題(題: str) -> str:
    import 題文正規
    身們 = 題文正規.切句(題)
    if len(身們) < 2:
        return 題
    問 = 身們[-1]
    問幾 = 問[max(問.lower().rfind('how many'), 0):]
    問字 = {*re.findall('[a-z]+', 問幾.lower())}
    出 = []
    for i, 句 in enumerate(身們):
        在 = {'都', '問' if i == len(身們) - 1 else '前', *(['首'] if i == 0 else [])}
        新 = _但只做了(句)
        for 條 in _表['換']:
            if 條['哪句'] in 在 and (not ('沒有' in 條 and 問字 & {*用處的字(條['沒有'])})) and (條.get('問沒有') not in 問字):
                新 = _換一條(新, 條)
        出.append(_不問從哪來(新, 題, 問幾))
    出[-1] = _幾樣東西(出[-1], ' '.join(出[:-1]))
    for 換 in (_先說大概, _沒說用幾個, _同一個動作, _那一隊, _不影響的, _新的也是, _放進哪裡, _能賣幾個, _那兩群, _剩下的都拿走, _有一段沒說, _要一樣多, _要再多少才夠, _她是誰, _走了還有):
        出 = 換(出)
    return 題 if 出 == 身們 else ' '.join(出)
