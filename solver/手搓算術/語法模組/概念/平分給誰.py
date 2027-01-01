# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 數
import 詞形
_字 = '[A-Za-z]+(?:-[a-z]+)?'
_幾 = f'(?P<幾>\\d+|{_字})'
_名字 = '(?:(?:Mr|Mrs|Ms|Dr|Sir)\\.? )?[A-Z][a-z]+'
_名們 = f'{_名字}(?:(?:, {_名字})*,? and {_名字})'

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _或(項: str) -> str:
    return '(?:' + '|'.join(字()[項]) + ')'

def _值(w: str) -> int:
    if w.lower() in 字()['就是一個']:
        return 1
    值 = 數.取值(w.lower())
    return int(值) if 值 is not None and 值.denominator == 1 and (值 > 0) else 0

def _人(名: str) -> bool:
    import 文法部件
    return bool({'人', '一群人'} & {*文法部件.型別(詞形.單(名.split()[-1]))})

def _一樣多(句: str) -> str:
    return re.sub(f",? so (?:that )?{_或('每個人')} (?:has|gets|got|had|receives|have|get) the (?:exact |very )?same (?:amount|number)(?: of [a-z ]+)?(?=\\.)", ' equally', 句)

def _平常說法(句: str) -> str:
    平 = _或('盡量平')
    句 = re.sub(f'\\b{平}\\b', 'equally', 句)
    句 = re.sub('\\bequally(?P<中> [^,.]*?),? equally\\b', 'equally\\g<中>', 句)
    句 = re.sub(f"^The [a-z]+ of (?P<錢>\\d+ dollars) was (?=(?:{_或('分')}) )", '\\g<錢> were ', 句)
    if re.search(f"\\b{_或('給出去')}\\b", 句):
        句 = re.sub(f'\\b(?P<平>equally|evenly) to (?=(?:the |his |her |their )?(?:\\d+|{_字}) [a-z]+)', '\\g<平> among ', 句)
    return re.sub(f'(?P<給> (?:among|amongst|between) (?:the |his |her |their )?(?:\\d+|{_字})(?: [a-z]+){{1,2}}) (?P<平>equally|evenly)(?=[.,]| )', ' \\g<平>\\g<給>', 句)

def _切幾塊(句: str) -> str:
    return re.sub(f'^(?P<誰>(?:An?|The|One) [a-z ]+?) (?P<是>is|was) (?:cut|split|sliced|divided) into (?P<幾>\\d+|{_字}) equal(?:-sized)? (?=[a-z]+\\.$)', '\\g<誰> \\g<是> cut into \\g<幾> ', 句)

def _為了什麼(句: str) -> str:
    m = re.match(f"(?P<前>.*\\b(?:equally|evenly)\\b(?: (?:among|amongst|between) [^,.]*?)?)(?P<後>,? {_或('後面不管')} [^.]*)\\.$", 句)
    return m['前'] + '.' if m and (not any((_值(w) for w in re.findall('[\\w-]+', m['後']) if w.lower() not in 字()['就是一個']))) else 句

def _跟自己(句: str) -> tuple:
    自, 他的 = (_或('自己'), '(?:(?:his|her|their|the|my|our) )?')
    別人 = f'{他的}{_幾} (?:other |more |of (?:his|her|their) )?(?P<群>[a-z]+)(?: (?!equally\\b|evenly\\b|in\\b|on\\b|at\\b)[a-z]+)?'
    尾 = '(?= (?:in|on|at|equally|evenly|for|from)\\b|[.,])'
    for 式 in (f'\\b(?:between|among|amongst) (?:{自}|{_名字}) and {別人}{尾}', f'\\b(?:between|among|amongst|with) {別人} and (?:{自}|{_名字}){尾}', f'\\bwith {別人}{尾}'):
        if (m := re.search(式, 句)) and (幾 := _值(m['幾'])) and (_人(m[0].split()[-1]) or _人(m['群'])):
            return (f'{句[:m.start()]}among {幾 + 1} people{句[m.end():]}', 幾 + 1)
    if (m := re.match(f"(?P<誰>{_名字}|He|She|I) and {別人}(?= (?:{_或('分')})\\b)", 句)):
        if (幾 := _值(m['幾'])) and _人(m['群']):
            後 = re.match('(?P<動> [a-z]+ )(?P<物>[^,.]*?) ?\\b(?P<平>equally|evenly)\\.$', 句[m.end():])
            return (f"They{後['動']}{後['物']} {後['平']} among {幾 + 1} people." if 後 and (not re.match('\\d', 後['物'])) else f'{幾 + 1} people{句[m.end():]}', 幾 + 1)
    return (句, 0)

def _自己先留了(句: str, 前: list) -> str:
    import 基本
    import 螺旋語 as 語
    行 = 基本.讀(句)
    角, 數們 = (語.取欄(行, '角'), {d['跟']: d for d in 語.取欄(行, '數') if d['位']})
    其餘 = {d['號'] for d in 語.取欄(行, '用處') if d['哪種'] == '其餘'}
    分 = {d['號'] for d in 角 if d['角色'] == '受' and d['誰'] in 其餘}
    伴 = next((d['誰'] for d in 角 if d['號'] in 分 and d['角色'] == '帶' and (d['誰'] in 數們)), '')
    人 = next((d for d in 語.取欄(行, '詞') if d['號'] == 伴 and d['型別'] in ('人', '一群人')), None)
    if not 人 or not (幾 := _值(數們[伴]['值'])) or (not any((_留了幾個(x) for x in [句, *前]))):
        return ''
    起 = 句.rfind(' with ', 0, int(數們[伴]['位']))
    return f"{句[:起]} among {幾} people{句[int(人['位']) + len(人['原字']):]}" if 起 > 0 else ''

def _留了幾個(句: str) -> bool:
    import 基本
    import 螺旋語 as 語
    行 = 基本.讀(句)
    留 = {d['號'] for d in 語.取欄(行, '動') if d['原形'] in 字()['自己先留'] and d['情形'] == '發生'}
    有數, 角 = ({d['跟'] for d in 語.取欄(行, '數')}, 語.取欄(行, '角'))
    人們 = {d['號'] for d in 語.取欄(行, '詞') if d['型別'] in ('人', '一群人')}
    留 -= {d['號'] for d in 角 if d['誰'] in 人們 and d['角色'] not in ('主', '受')}
    return any((d['號'] in 留 and d['角色'] == '受' and (d['誰'] in 有數) for d in 角))

def _兩種(句: str) -> tuple:
    m = re.search(f'\\b(?:between|among|amongst|into) (?:the )?{_幾} (?P<甲>[a-z]+(?: [a-z]+)?) and (?:the )?(?P<再>\\d+|{_字}) (?P<乙>[a-z]+(?: [a-z]+)?)(?: (?:in|on|at) (?:the|his|her|their) [a-z ]+)?(?=[.,]| equally| evenly)', 句)
    if not m or not (甲 := _值(m['幾'])) or (not (乙 := _值(m['再']))):
        return (句, 0)
    人 = _人(m['甲']) and _人(m['乙'])
    return (f"{句[:m.start()]}among {甲 + 乙} {('people' if 人 else 'containers')}{句[m.end():]}", 甲 + 乙)

def _前面那幾個(句: str, 前: list) -> tuple:
    m = re.match(f"(?P<頭>(?:[^.]*, )?[Tt]hey (?:[^.]* and (?:then )?)?)(?P<動>{_或('分')}) (?P<物>[^,.]*?) ?\\b(?P<平>equally|evenly)(?: (?:among|amongst|between) (?:themselves|them))?\\.$", 句)
    if not m:
        return (句, 0)
    for s in reversed(前):
        名 = re.search(f'(?:^|, )(?P<名>{_名們})(?= [a-z])', s)
        群 = re.match(f'(?:The )?{_幾} (?P<群>[a-z]+)(?= [a-z]+)', s)
        幾 = len(re.findall(_名字, 名['名'])) if 名 else _值(群['幾']) if 群 and _人(群['群']) and (群['幾'].lower() not in 字()['就是一個']) else 0
        if 幾 > 1:
            return (f"{m['頭']}{m['動']} {m['物']} {m['平']} among {幾} people.", 幾)
        if re.match(f'(?!They )(?:{_名字} |(?:He|She) )', s):
            return (句, 0)
    return (句, 0)

def _到手(動: str) -> bool:
    import 是誰的
    from . import 動作
    return 動 == 'end' or 動作.看(動).哪種 in ('拿到', '有', '用掉') or 是誰的.只是弄一弄(動, '')

def _問一份(問: str, 幾種: str, 誰: str, 分的: str='') -> str:
    if re.search("'s (?:equal )?(?:share|part|portion)\\?$", 問):
        import 拔問
        import 題文正規
        問 = 題文正規.切句(拔問.平常問(f'{分的} {問}'))[-1]
    m = re.match(f'(?P<頭>How (?:many (?:of )?[a-z ]+?|much(?: money)?)) (?:do|does|did|will|would|can) (?P<份>each(?: of (?:them|the [a-z]+)| one| [a-z]+)?|every [a-z]+|{_名字}|he|she|(?:the|his|her|their) (?:other )?(?P<一個>[a-z]+)) (?P<動>[a-z]+)(?: up with)?(?: home)?(?: for (?:himself|herself))?(?: now| left)?\\?$', 問)
    if m and _到手(m['動']) and (re.match('each|every', m['份']) or m['份'] in (誰, 'he', 'she') or (m['一個'] and _人(m['一個']) and re.search(f"\\b{re.escape(詞形.單(m['一個']))}", 分的))):
        return f"{m['頭']} does each {幾種} get?"
    if (m := re.match('(?P<頭>How many [a-z ]+?) (?:are|go|goes) (?:placed |put |there )?(?:in|into|on) each (?:one|container|[a-z]+)\\?$', 問)):
        return f"{m['頭']} are in each {幾種}?" if 幾種 != 'person' else 問
    return 問

def _分完反推(身: list, 問: str) -> list:
    if not (要 := re.match('How many (?P<物>[a-z]+(?: [a-z]+){0,2}?) (?:did|does|were|was|are|do) ', 問)) or not _有('問原來', 問):
        return []
    分們 = [(i, m) for i, s in enumerate(身) if (m := re.match(f"(?P<頭>[^\\d]*?\\b(?:{_或('分')})\\b(?: out| away)?) (?P<物>[^.]*?) ?\\b(?:equally|evenly) (?:among|amongst|between|into) (?:the |his |her |their )?{_幾} (?P<群>[a-z]+)(?P<後>[^.]*)\\.$", s))]
    if len(分們) != 1 or not (幾 := _值(分們[0][1]['幾'])):
        return []
    i, 分 = 分們[0]
    每們 = [m for s in 身[i + 1:] if (m := re.match(f'(?:Each|Every) (?:one|person|[a-z]+)(?: of them)? (?P<動>[a-z]+) (?P<量>\\d+|{_字}) (?P<物>[a-z]+(?: [a-z]+)*?)(?P<後>,? and .*)?\\.$', s)) and _值(m['量'])]
    有數 = lambda 文: [w for w in re.findall('[\\w-]+', 文) if _值(w) and w.lower() not in 字()['就是一個']]
    if len(每們) != 1 or 有數(分['物']) or 詞形.單(每們[0]['物'].split()[-1]) != 詞形.單(要['物'].split()[-1]) or any((有數(s) for j, s in enumerate(身) if j != i and s != 每們[0][0])):
        return []
    from 事實種類 import 分不清, 題目沒說
    尾 = (分['後'] + ' ' + (每們[0]['後'] or '')).strip()
    if re.search('\\b(?:some|part|most|half|several) of\\b', 分['物']):
        raise 分不清(題目沒說(f"只分了一部分 {要['物']}，其他有幾個沒說"))
    多 = 有數(尾)
    if len(多) > 1 or (not 多 and re.search('\\b(?:some|several|a few|the rest|others?)\\b', 尾)):
        raise 分不清(題目沒說(f"留了幾個 {要['物']}，沒說"))
    if 多 and (not _有('留著', 尾)):
        return []
    物 = 每們[0]['物']
    return [f'There are {幾} boxes.', f"Each box has {每們[0]['量']} {物}.", *([f'There are {_值(多[0])} more {物}.'] if 多 else []), f'How many {物} are there in all?']

def _一起用的(身: list, 問: str) -> list:
    出 = []
    for i, s in enumerate(身):
        m = re.match(f"[A-Z][a-z]+ (?:{_或('一起用')}) (?:an?|the|his|her|their) (?P<物>[a-z]+(?: [a-z]+)?) with (?:the |his |her |their )?{_幾} (?P<群>[a-z]+)\\.$", s)
        別處 = ' '.join([*身[:i], *身[i + 1:], 問]).lower()
        if not (m and _值(m['幾']) and _人(m['群']) and (len(身) > 1) and (not any((re.search(f'\\b{re.escape(詞形.單(w))}', 別處) for w in (m['物'].split()[-1], m['群']))))):
            出.append(s)
    return 出

def _那種(身: list) -> str:
    們 = {m[2] for s in 身 if (m := re.match(f'[A-Z][a-z]+ (?:has|have|had) (\\d+|{_字}) ([a-z]+(?: [a-z]+)?)\\.$', s)) and _值(m[1])}
    return next(iter(們)) if len(們) == 1 else ''

def _有(項: str, 文: str) -> bool:
    return bool(re.search(f'\\b{_或(項)}\\b', 文))
_剩下幾個分 = re.compile(f'(?:^|\\b(?:and|then|so) (?:then )?|^(?:Then |So )?(?:[Hh]e|[Ss]he|[Tt]hey|[A-Z][a-z]+|[Tt]he [a-z]+) )(?P<動>[a-z]+(?: up| out)?) (?P<剩>(?:the|his|her|their) (?:remaining|other|last|leftover|rest of the) |(?:the )?)(?P<幾>\\d+) (?!and )(?P<後>(?:(?! and )[^,])*\\b(?:equally|evenly|equal)\\b(?:(?! and )[^,])*)\\.$')

def _寫明剩幾個(身: list, 問: str) -> str:
    if not 身 or not re.search('\\b(?:each|every|per|apiece)\\b', 問) or (not (m := _剩下幾個分.search(身[-1]))):
        return ''
    每 = re.search('\\b(?:each|every|per) ([a-z]+)', 問)
    if 每 and 每[1] not in ('of', 'one', 'person', 'get', 'gets', 'receive') and (詞形.單(每[1]) not in {詞形.單(w) for w in re.findall('[a-z]+', m['後'])}):
        return ''
    前數 = [int(x) for x in re.findall('\\b\\d+\\b', ' '.join([*身[:-1], 身[-1][:m.start()]]))]
    合 = len(前數) >= 2 and 前數[0] - sum(前數[1:]) == int(m['幾'])
    if not 合 and (not m['剩'].strip() or m['剩'].strip() == 'the' or len(前數) == 2):
        return ''
    主 = re.match('(?:(?:A|An|The) )?[A-Za-z]+', ' '.join(身))
    誰 = re.sub('^An? ', 'The ', 主[0]) if 主 and 主[0] not in ('There', 'He', 'She', 'They') else 'Kim'
    return f"{誰} {m['動']} {m['幾']} {m['後']}. {問}"
_平分句 = re.compile(f"\\b{_或('分')}\\b.*\\b(?:equally|evenly)\\b")

def _自己留幾個(身: list, 問: str) -> tuple:
    分 = [i for i, s in enumerate(身) if _平分句.search(s)]
    if len(分) != 1:
        return (身, 問)
    i, 句 = (分[0], 身[分[0]])
    句 = re.sub('(?:,? and| and then) keeps? (?:what(?:ever)? is left(?: over)?|the (?:rest|leftovers?|remaining [a-z]+|extras?))(?: for (?:himself|herself))?\\.$', '.', 句)
    if (全 := re.search('\\ball (?:of )?(?:the |his |her |their )?(?P<幾>\\d+) (?P<物>[a-z]+(?: [a-z]+)??)(?= (?:equally|evenly|among|between|to|into)\\b)', 句)) and any((re.search(f"\\b{全['幾']} {全['物']}\\b", s) for s in 身[:i])):
        句 = f"{句[:全.start()]}the {全['物']}{句[全.end():]}"
    身 = [*身[:i], 句, *身[i + 1:]]
    m = re.match('How many (?P<物>[a-z]+(?: [a-z]+)??) (?:does|did|will|do|can) (?:[A-Z][a-z]+|he|she|(?:the|his|her) [a-z]+) keep(?: for (?:himself|herself)| at the end)?\\?$', 問)
    if m and (not re.search('\\b(?:with|himself|herself|themselves|and)\\b', 句)) and (not any((re.search('\\b(?:keeps?|kept|sets? aside|saves?)\\b', s) for s in 身))):
        問 = f"How many {m['物']} are left over?"
    return (身, 問)
_問分出去 = re.compile('^How many (?P<物>[a-z]+(?: [a-z]+)??) (?:(?:does|did|do|will) (?:[A-Z][a-z]+|he|she|they|(?:the|his|her) [a-z]+) (?P<動>[a-z]+)(?P<尾>(?: (?:away|out|up|(?:in|into|on|to|among|between) (?:the|his|her) [a-z]+))*)|(?:does|did|do|will) (?:the|his|her) [a-z]+ (?:get|receive) (?:in all|altogether|in total))(?: (?:in all|altogether|in total))?\\?$')
_其餘平分 = re.compile(f'(?P<前>.*?)(?:^|,? and (?:then )?(?:he |she |they )?|^(?:Then )?(?:[Hh]e|[Ss]he|[Tt]hey|[A-Z][a-z]+|[Tt]he [a-z]+) )(?P<動>[a-z]+(?: up| out)?) (?:the rest|(?:the|his|her|their) (?:remaining|other|last|leftover)\\b)(?P<後>[^,]*\\b(?:equally|evenly|equal)\\b[^,]*)\\.$')

def _分出去幾個(身: list, 問: str) -> tuple:
    問到 = _問分出去.match(問)
    if 問到 and len(身) == 2 and (not re.search('\\b(?:each|every|per|keep|have|left)\\b', 問)) and (全 := re.match('^.+? (\\d+) (?P<物>[a-z]+(?: [a-z]+)?)\\.$', 身[0])) and (給 := re.search(f"\\b{_或('分')} (?:all (?:of )?)?(?:them|(?:the|his|her) {問到['物']}) (?:equally|evenly) (?:among|to|between) (?:his |her |the )?(?P<幾>\\d+) (?P<群>[a-z]+)\\.$", 身[1])) and (全['物'] == 問到['物']):
        總, 幾 = (int(全[1]), int(給['幾']))
        if 幾 and 總 >= 幾:
            return ([f"There are {幾} {給['群']} with {總 // 幾} {問到['物']} each."], f"How many {問到['物']} are there in all?")
    if not 問到 or not 身 or re.search('\\b(?:each|every|per|keep|have|left)\\b', 問) or (not (m := _其餘平分.match(身[-1]))):
        return (身, 問)
    原 = lambda w: 詞形.動詞原形(w) or w
    if 問到['動'] and 原(問到['動']) not in (原(m['動'].split()[0]), 'give', 'share', 'hand', 'use', 'put'):
        return (身, 問)
    前 = [*身[:-1], *([m['前'].rstrip(',') + '.'] if m['前'].strip() else [])]
    前 = [re.sub('^.*\\b(?:keeps?|kept) (?P<幾>\\d+)(?: [a-z]+)?(?: for (?:himself|herself))?\\.$', lambda x: f"{x['幾']} {問到['物']} are removed.", s) for s in 前]
    if len([1 for s in 前 for _ in re.findall('\\b\\d+\\b', s)]) < 2:
        return (身, 問)
    return (前, f"How many {問到['物']} are left?")

def _沒說拿幾個分(身: list, 問: str) -> str:
    if len((分 := [i for i, s in enumerate(身) if _平分句.search(s)])) != 1:
        return ''
    m = re.search(f"\\b{_或('分')} (?:out )?(?P<少>some|a few|several|many|a number of|a bunch of|most)(?: (?:of )?(?:the|his|her|their|them|these|those))?(?: more)? (?P<物>[a-z]+)", 身[分[0]])
    後 = ' '.join(身[分[0] + 1:])
    return m['少'] + ' ' + m['物'] if m and 詞形.單(m['物']) != m['物'] and (not re.search('\\d', 後)) and (not re.search('\\beach\\b[^.]*\\d|\\d+ (?:[a-z]+ )?(?:each|apiece)\\b', 身[分[0]])) and re.search(f"\\b(?:{m['物']}|{詞形.單(m['物'])})\\b", 問) and (not any((re.search(f"\\b{m['物']}\\b", s) and re.search('\\b(?:left|remain\\w*)\\b', s) for s in 身))) else ''

def 照題(題: str) -> str:
    import 題文正規
    from 概念 import 分到兩處
    if 分到兩處.問的是其中一處(題):
        return 題
    if 題.isascii() and re.search('\\b(?:equally|evenly)\\b', 題):
        *身, 問 = 題文正規.切句(題) or ['']
        if (少 := _沒說拿幾個分(身, 問)):
            from 事實種類 import 分不清, 題目沒說
            raise 分不清(題目沒說(f'拿出來分的是 {少}，幾個沒說'))
        身二, 問二 = _自己留幾個(*_分出去幾個(身, 問))
        if [*身二, 問二] != [*身, 問]:
            題 = ' '.join([*身二, 問二])
    if 題.isascii() and re.search('\\b(?:equally|evenly|equal)\\b', 題):
        *身, 問 = 題文正規.切句(題) or ['']
        題 = _寫明剩幾個(身, 問) or 題
    if 題.isascii() and _有('一起用', 題) and (' with ' in 題):
        *身, 問 = 題文正規.切句(題)
        if (剩 := _一起用的(身, 問)) != 身:
            題 = ' '.join([*剩, 問])
    if 題.isascii() and re.search('(?i)\\b(?:equally|evenly|equal number|same (?:amount|number))\\b', 題):
        *身, 問 = 題文正規.切句(題)
        身 = [re.sub('^(?P<誰>[A-Z][a-z]*) keeps half(?: of (?:them|it|the [a-z]+))? and (?:gives|shares|splits|divides) the rest (?P<平>equally|evenly) (?:to|among|between|with) ', lambda m: f"{m['誰']} shares half of the {_那種(身)} {m['平']} among ", s) if ' keeps half' in s and _那種(身) else s for s in 身]
        if (留 := re.match('How many (?P<物>[a-z ]+?) (?:does|did|will) (?P<誰>[A-Z][a-z]+|he|she) keep\\?$', 問)):
            if any((' shares half of the ' in s for s in 身)) and (not any((' shares half of the ' in s for s in 題文正規.切句(題)))):
                return ' '.join([*[re.sub(' shares half of (?P<物>the [a-z ]+?) (?:equally|evenly) among .*', ' gives away half of \\g<物>.', s) for s in 身], f"How many {留['物']} does {留['誰']} have left?"])
        問 = _補上問的(身, 問)
        if (平 := _一樣多就是平分(身, 問)):
            return 平
        if [*身, 問] != 題文正規.切句(題):
            題 = ' '.join([*身, 問])
    if not 題.isascii() or not re.search('(?i)\\b(?:equally|evenly|same (?:amount|number))\\b', 題) or (not re.search(f"\\b(?:{_或('分')}|among|amongst|between)\\b", 題)):
        return 題
    if 先問一份(題):
        return 題
    題 = re.sub(f"(?P<頭>^|(?<=[.!] ))(?:When|If|After) (?P<事>[^,.?]*\\b{_或('分')}\\b[^,.?]*\\b(?:equally|evenly)\\b[^,.?]*), how (?=many|much)", lambda m: f"{m['事'][0].upper()}{m['事'][1:]}. How ", 題)
    *身, 問 = 題文正規.切句(題)
    出, 幾種, 誰 = ([], '', '')
    for i, 原 in enumerate(身):
        句 = _平常說法(_一樣多(原))
        if not re.search(f"\\b{_或('分')}\\b.*\\b(?:equally|evenly)\\b|\\b(?:equally|evenly)\\b.*\\b{_或('分')}\\b|\\b(?:equally|evenly) (?:among|amongst|between)\\b", 句):
            出.append(原)
            continue
        短 = _為了什麼(句)
        句 = re.sub('\\ball (?:of )?(?:the|his|her|their) (?=(?:[a-z]+ )?[a-z]+ (?:equally|evenly)\\b)', 'the ', 短)
        if (m := re.search('\\bwith (?:(?:his|her|their) |some |several )?(?P<群>[a-z]+)(?= equally| evenly|\\.$)', 句)):
            if 詞形.單(m['群']) != m['群'] and _人(m['群']):
                from 事實種類 import 分不清, 題目沒說
                raise 分不清(題目沒說(f"跟幾個 {m['群']} 分，沒說"))
        新, 幾 = (句, 0)
        if (自留 := _自己先留了(句, 身[:i])):
            句 = 自留
        for 換 in (_跟自己, _兩種, lambda x: _前面那幾個(x, 身[:i])):
            新, 幾 = 換(句)
            if 幾:
                break
        if 幾:
            幾種 = 'container' if f'among {幾} containers' in 新 else 'person'
            誰 = next((m[0] for s in [句, *身[:i]] if (m := re.match(f'(?!(?:He|She|They|I|The|A|An)\\b){_名字}(?= )', s))), '')
        出.append(_平常說法(新))
    if re.search('\\bleft(?: ?overs?)?\\b', 問):
        出 = [re.sub(f'\\bamong the {_幾} (?P<群>[a-z]+)(?=\\.$)', lambda m: f"among {_值(m['幾'])} people" if _值(m['幾']) and _人(m['群']) and any((re.search(f"(?i)\\b(?:\\d+|{_字}) {m['群']}\\b", x) for x in 出[:i])) else m[0], s) for i, s in enumerate(出)]
    分的 = next((m for s in reversed(出) if (m := re.match(f"(?:(?P<名>{_名們})|(?:The )?(?:\\d+|{_字}) (?P<群>[a-z]+)) (?:{_或('分')}) (?P<物>.*?) ?\\b(?:equally|evenly)", s)) and ' among ' not in s and (m['名'] or _人(m['群']))), None)
    if not 幾種 and 分的:
        一個 = 詞形.單(分的['群']) if 分的['群'] else 'person'
        問 = re.sub(f'^(?P<頭>How many [a-z ]+? (?:do|does|did|will|would|can) )each (?:of them|one|{一個}) (?!(?:still|not|need|give|lose|want)\\b)[a-z]+\\?$', f'\\g<頭>each {一個} get?', 問)
    if (反 := _分完反推(出, 問)):
        return ' '.join(反)
    if (缺 := next((m for s in 出 if (m := re.search(f"\\b(?:{_或('分')}) (?:some|several|a few|part|most)(?: of)?(?: (?:the|his|her|their))? (?P<物>[a-z]+(?: [a-z]+)?) (?:equally|evenly)\\b", s))), None)) and re.search('\\beach\\b', 問) and (not any((re.match('(?:Each|Every)\\b', s) for s in 出))):
        from 事實種類 import 分不清, 題目沒說
        raise 分不清(題目沒說(f"拿了幾個 {缺['物']} 出來分，沒說"))
    if 幾種:
        出 = list(map(_切幾塊, 出))
        起 = max((i for i, s in enumerate(出) if re.search('\\b(?:equally|evenly|each)\\b', s)), default=0)
        if 誰 not in 問 or not any((re.search(f'\\b{re.escape(誰)}\\b.*\\d', s) for s in 出[起 + 1:])) or (not 誰):
            問 = _問一份(問, 幾種, 誰, ' '.join(身))
    elif 出 != 身 or any(('equally' in s or 'evenly' in s for s in 出)):
        出 = list(map(_切幾塊, 出))
    新題 = ' '.join([*出, 問])
    return 新題 if 新題 != ' '.join(題文正規.切句(題)) else 題

def 先問一份(題: str) -> dict:
    import 題文正規
    if not 題.isascii():
        return {}
    *身, 問 = 題文正規.切句(題) or ['']
    if (補 := _還差幾個(身, 問)):
        return 補
    m = re.match(f"How many (?P<物>[a-z ]+?) (?:do|does|did|will|would) (?P<誰>{_名字}|he|she|they|(?:the |his |her |their )?(?:other )?(?P<幾>{_幾.replace('(?P<幾>', '(?:')} (?:of (?:the|them|his|her|their) ?)?)?(?P<群>[a-z]+)?) (?P<動>{_或('給出去')}|get|receive|have|share)(?: out| away)?(?: (?:altogether|in all|in total|together))?\\?$", 問)
    分們 = [(i, s) for i, s in enumerate(身) if re.search('\\b(?:equally|evenly)\\b', s) and re.search(f"\\b(?:{_或('分')}|among|amongst|between)\\b", s)]
    if not m or len(分們) != 1 or 分們[0][0] != len(身) - 1:
        return {}
    句 = _平常說法(_一樣多(分們[0][1]))
    新, 共 = _跟自己(句)
    自己 = bool(共)
    if not 自己:
        if not (給 := re.search(f'\\b(?:among|amongst|between) (?:the |his |her |their )?{_幾} (?P<群>[a-z]+)\\b', 句)) or not (共 := _值(給['幾'])):
            return {}
    給出去 = re.fullmatch(_或('給出去') + '(?: out| away)?', m['動']) is not None or m[0].split(m['動'])[-1].startswith((' away', ' out'))
    if 給出去:
        誰 = next((x[0] for x in [re.match(f'(?!(?:He|She|They|The)\\b){_名字}', s) for s in reversed(身)] if x), '')
        if m['誰'] not in ('he', 'she', 'they', 誰):
            return {}
        幾 = 共 - 1 if 自己 else 共
    elif m['群'] and (_人(m['群']) or (not 自己 and 詞形.單(m['群']) == 詞形.單(給['群']))):
        if m['幾'] and (not _值(m['幾'].split(' ')[0])):
            return {}
        幾 = _值((m['幾'] or '').split(' ')[0]) or (共 - 1 if 自己 else 共)
        if not m['幾'] and (not re.search('altogether|in all|in total|together', 問)) or 幾 > (共 - 1 if 自己 else 共):
            return {}
    else:
        return {}
    return {'問什麼': ' '.join([*身[:-1], _平常說法(新), f"How many {m['物']} does each {('person' if 自己 else 詞形.單(給['群']))} get?"]), '乘': 幾, '問做過的': False, '退': ''}
_一樣 = '(?:the (?:exact |very )?same|an equal) (?:number|amount)'
_合 = '(?:in all|altogether|in total|together|combined|total)'

def _幾個人(文: str) -> int:
    if re.fullmatch(_名們, 文):
        return len(re.findall(_名字, 文))
    m = re.fullmatch(f'(?:[Tt]he |[Aa]ll )?{_幾} (?:of (?:the|his|her|their) )?(?:[a-z]+ )?[a-z]+', 文)
    return _值(m['幾']) if m and _值(m['幾']) > 1 else 0

def _一樣多就是平分(身: list, 問: str) -> str:
    同們 = [i for i, s in enumerate(身) if re.search(f'\\b{_一樣}\\b', s) and (not re.search(f'{_一樣}[^.]*\\b(?:as|than)\\b', s))]
    if len(同們) != 1:
        return ''
    k = 同們[0]
    同, 別 = (身[k], 身[:k] + 身[k + 1:])
    幾們 = lambda 文: [w for w in re.findall('[\\w-]+', 文) if w.lower() not in 字()['就是一個'] and _值(w)]
    if (給 := re.match(f"(?P<誰>{_名字}|He|She|You|I|They) (?:{_或('給出去')}) (?:each of )?(?P<群>(?:his |her |your |the )?{_幾} [a-z]+) {_一樣} of (?P<物>[a-z]+(?: [a-z]+)?)(?P<後>[^.]*)\\.$", 同)):
        有 = [m for s in 別 if (m := re.match(f'(?P<誰>{_名字}|He|She|You|I|They) (?:has|have|had) (?P<總>\\d+|{_字}) (?P<物>[a-z]+(?: [a-z]+)*)\\.$', s)) and _值(m['總']) and (not re.search(' (?:left|remaining|over)$', m['物']))]
        剩 = [m for s in [給['後'].lstrip(' ,'), *別] if (m := re.search(f'\\b(?:keeps?|has|have|had|with|there (?:are|were))\\b (?P<剩>\\d+|{_字})\\b(?: [a-z]+)*?(?: (?:left(?: ?over)?|for (?:himself|herself|yourself|myself)|remaining))\\b|\\band keeps? (?P<留>\\d+|{_字})\\b', s))]
        if len(有) != 1 or len(剩) > 1 or len(幾們(' '.join(身))) != 2 + bool(剩 and _值(剩[0]['剩'] or 剩[0]['留'])):
            return ''
        多 = _值(剩[0]['剩'] or 剩[0]['留']) if 剩 else 0
        if not 剩 and re.search('\\bleft\\b|\\bkeeps?\\b|\\brest\\b', ' '.join(身)) and (not re.search('\\b(?:none|no [a-z]+|nothing) (?:is |are )?left\\b', ' '.join(身))):
            return ''
        物, 幾 = (有[0]['物'], _值(給['幾']))
        頭 = [f"Sam had {_值(有[0]['總'])} {物}.", *([f'Sam used {多} {物}.'] if 多 else []), f"Sam shared {('the rest' if 多 else 'the ' + 物)} equally among {幾} people."]
    else:
        合們 = []
        for s in 別:
            甲 = re.match(f'(?:Together, |In all, )?(?P<群>{_名們}|(?:The )?(?:\\d+|{_字}) (?:[a-z]+ )?[a-z]+) (?:both |all )?(?P<動>[a-z]+) (?P<總>\\d+|{_字}) (?P<物>[a-z]+(?: [a-z]+)??)(?P<合>,? {_合})?\\.$', s)
            乙 = re.match(f'(?:There (?:are|were)|(?:{_名字}|He|She|The [a-z]+|A [a-z]+) [a-z]+) (?P<總>\\d+|{_字}) (?P<物>[a-z]+(?: [a-z]+)??) (?:in|on|to|into) (?P<群>(?:\\d+|{_字}) [a-z]+)\\.$', s)
            if (m := (甲 if 甲 and (甲['合'] or s.startswith(('Together', 'In all'))) else 乙)):
                合們.append(m)
        if len(合們) != 1 or not (幾 := _幾個人(合們[0]['群'])) or (not (總 := _值(合們[0]['總']))):
            return ''
        個 = 合們[0]['群'].split()[-1]
        誰說 = re.match(f'(?P<誰>They|Each of (?:them|the [a-z]+)|(?:Each|Every)(?: one)?|(?:Each|Every|Both|All)(?: of)?(?: the| \\d+)? (?P<名>[a-z]+)|{_名們})(?: each| all| both)? [a-z]+ {_一樣}(?: of (?P<物>[a-z ]+))?(?: too| of them)?\\.$', 同)
        if not 誰說 or (誰說['名'] and 詞形.單(誰說['名']) != 詞形.單(個)) or (誰說['物'] and 詞形.單(誰說['物'].split()[-1]) != 詞形.單(合們[0]['物'].split()[-1])):
            return ''
        if len(幾們(' '.join(別))) != 1 + (0 if re.fullmatch(_名們, 合們[0]['群']) else 1):
            return ''
        物 = 合們[0]['物']
        頭 = [f'{總} {物} are shared equally among {幾} people.']
    if not re.match(f'How many(?: (?:of )?[a-z ]+?)? (?:do|does|did|are|were|is|will|would) (?:there )?(?:(?:in|on) )?(?:each|every|one|{_名字}|he|she)\\b', 問) or re.search(f'\\b(?:{_合}|left|more|fewer)\\b', 問):
        return ''
    return ' '.join([*頭, f'How many {物} does each person get?'])

def 是一樣多(題: str) -> bool:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    return bool(身) and bool(_一樣多就是平分(身, 問))

def _補上問的(身: list, 問: str) -> str:
    if not re.match('How many (?:do|does|did|are|were|will|would|can)\\b', 問):
        return 問
    物們 = {m['物'] for s in 身 for m in re.finditer(f'\\b(?P<幾>\\d+|{_字}) (?P<物>[a-z]+(?: [a-z]+)??)(?= (?:equally|evenly|are|were|on|in|to|among|with|and|for|altogether|in all|in total)\\b|[.,])', s) if _值(m['幾']) and m['幾'].lower() not in 字()['就是一個'] and (not _人(m['物'])) and (not re.search('\\b(?:in|on|into|among|between|onto) (?:the |his |her )?$', s[:m.start()]))}
    return f'How many {next(iter(物們))} {問[9:]}' if len(物們) == 1 else 問

def _還差幾個(身: list, 問: str) -> dict:
    m = re.match(f"How many (?:more|additional|extra|other) (?P<物>[a-z]+(?: [a-z]+)??)(?: (?:do|does|must|will|would|should) .+?)? {_或('才會')} .*\\bthe (?:exact |very )?same (?:number|amount)\\b.*\\?$", 問)
    if not m:
        return {}
    分 = '(?:equally|evenly)'
    出, 份 = ([], 0)
    for s in 身:
        a = re.match(f'(?P<前>.*?\\b(?:\\d+|{_字}) (?:[a-z]+ )*?[a-z]+) (?:to [a-z]+(?: out)? {分} (?:among|amongst|between|in|into|to|on)|for(?: an?| the)?(?: [a-z]+ of)?) (?:the |his |her )?{_幾} (?P<群>[a-z]+)(?P<後>, [^\\d]*)?\\.$', s)
        b = re.match(f'(?P<前>.*?\\b(?:\\d+|{_字}) .*?),? and {_幾} (?P<群>[a-z]+) want to [a-z]+ (?:them|it) {分}(?P<後> [^\\d]*)?\\.$', s)
        if (k := (a or b)) and (not 份) and (份 := _值(k['幾'])):
            出.append(k['前'] + '.')
        else:
            出.append(s)
    return {'問什麼': ' '.join([*出, f"She shares the {m['物'].split()[-1]} equally among {份} people.", f"How many {m['物'].split()[-1]} are left over?"]), '補滿': 份} if 份 else {}
