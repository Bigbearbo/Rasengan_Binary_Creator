# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
import 數詞
import 詞形
from 基本.查 import 一開始的話, 字式
from 讀者寫行 import 一句, 數字
_表 = json.loads(Path(__file__).with_name('占位讀者.json').read_text(encoding='utf-8'))

def 有人坐了(物: str, 字: str) -> bool:
    return 物 in _表['位子'] and 字 in _表['佔了']

def 佔空的字(名: str) -> frozenset:
    return frozenset(_表[名])

def 是位子的字() -> frozenset:
    return frozenset(_表['位子'])

def _或(名):
    return '(?:' + '|'.join(sorted(_表[名], key=len, reverse=True)) + ')'
_be = '(?:is|are|was|were)'
_副 = '(?: (?:still|now|already|currently|also|being|only|just))?'
_不是名 = '(?!(?:is|are|was|were|not|get|gets|got)\\b)'
_名 = f'{_不是名}[a-z]+(?:-[a-z]+)*(?: {_不是名}[a-z]+){{0,2}}?'
_處 = f"(?: (?:in|on|at|inside) (?:the |a |an |each |this )?(?P<處>(?!{字式('全部', '合起來')}\\b)[A-Za-z][a-z]*(?: [A-Z])?(?: [a-z]+)?))?"
_尾 = '(?: for the [a-z]+(?: (?!to\\b|of\\b)[a-z]+)?)?(?: (?:now|today|tonight|there|right now|in total|altogether|at least|outside|in line))?\\.?$'
_式 = [('位子', re.compile(f"(?P<數>\\S+)(?P<多> more| other)?(?: of the)? (?P<物>{_名})(?: {_be}{_副}(?P<否> not|n't)?{_副})? (?P<況>{_或('佔了')}|{_或('空的')}){_處}{_尾}")), ('人', re.compile(f"(?P<數>\\S+)(?P<多> more| other)? (?P<物>{_名})(?: {_be})?{_副} (?P<況>{_或('坐著')}|{_或('坐下')}|{_或('起來')}|{_或('沒坐')}|{_或('在等')}){_處}{_尾}")), ('位子', re.compile(f"(?P<數>\\S+)(?P<多> more)? (?P<況>{_或('佔了')}|{_或('空的')}) (?P<物>{_名}) {_be}{_副}{_處}{_尾}")), ('人形', re.compile(f"There {_be}{_副} (?P<數>\\S+)(?P<多> more)? (?P<況>{_或('佔了')}|{_或('空的')}|{_或('坐著')}|{_或('沒坐')}) (?P<物>{_名}){_處}{_尾}")), ('人', re.compile(f"There {_be}{_副} (?P<數>\\S+)(?P<多> more)? (?P<物>{_名}) (?P<況>{_或('坐著')}|{_或('沒坐')}|{_或('在等')}){_處}{_尾}")), ('群', re.compile(f'(?P<數>\\S+) (?P<物>people|passengers|students|kids|children|adults|guests|riders) (?:need|want) (?P<況>a ride|transport|transportation|to (?:cross|travel|go|ride)(?: [a-z]+)*?){_尾}')), ('群', re.compile(f'A (?:group|crowd|class|team) of (?P<數>\\S+) (?P<物>[a-z]+)(?: needs?| wants?| is| are| has| must)? (?P<況>(?:a ride|transport|transportation|to (?:cross|travel|go|ride)|waiting)(?: (?!one\\b)[a-z]+)*?)(?: in (?P<一趟>one) (?:trip|go))?{_尾}'))]
_要用 = re.compile(f"(?P<數>\\S+)(?P<多> more)? (?P<物>{_名}) (?:{_be}|will be) (?:needed|required|necessary)(?: at least| {字式('合起來')}(?=\\.?$))?(?: (?:to|for) (?:(?!all\\b|every|them\\b)[a-z]+ )?(?:(?P<全>all|everyone|everybody|them all|them|it all|the rest)(?: (?:of )?(?:the )?)?)?(?:(?P<二數>\\d+) )?(?P<二物>[a-z]+(?: of [a-z]+)?)?)?\\.?$")
_料 = '[a-z]+(?: [a-z]+)?'
_為 = '(?: (?:to|for) (?:[a-z]+ )?(?:all|everyone|everybody|them all|them|it all|the rest)(?: (?:of )?(?:(?:the|her|his|their) )?)?(?:(?P<二數>\\d+) )?(?P<二物>[a-z]+)?)?'
_主 = '(?:[A-Z][a-z]+|(?:[Tt]he|[Aa]) [a-z]+)'
_裝 = [('要用', re.compile(f'The (?:minimum|fewest|least|smallest|lowest)(?: number of)? (?P<物>[a-z]+?)(?: (?:that (?:is|are) )?(?:needed|required|necessary)| (?:that )?(?:{_主}|[Hh]e|[Ss]he|[Tt]hey) (?:needs?|will need|(?:can|must|should|has to|have to) use))?{_為} is (?P<數>x)\\.?$')), ('裝滿', re.compile(f'The (?:maximum|greatest|largest|most)(?: number of)? (?:full )?(?P<物>[a-z]+?) (?:that )?(?:{_主}|[Hh]e|[Ss]he|[Tt]hey) (?:can|could|will) (?:completely )?(?:make|fill|prepare|pack) is (?P<數>x)\\.?$')), ('要用', re.compile(f'(?:At least )?(?P<主>{_主}) (?:needs?|uses?|must (?:use|buy)) (?P<數>x) (?P<物>[a-z]+){_為}(?: at least)?\\.?$')), ('裝滿', re.compile(f'(?P<主>{_主}) (?:can |will |could )?(?:make|makes|fill|fills|prepare|prepares|pack|packs|complete) (?P<數>x) (?:(?:full|complete) (?P<物>[a-z]+)|(?P<物二>[a-z]+)(?: completely| up)?)\\.?$')), ('裝滿', re.compile('(?P<數>x) (?:full |complete )?(?P<物>[a-z]+) (?:(?:can|will|could) be|are|were) (?:completely )?(?:filled|made|packed)(?: completely| up)?\\.?$')), ('裝剩', re.compile(f'(?P<數>x) (?P<物>{_料}) (?:are|is|were|will be) left(?: over| unpacked)?(?: after (?:filling|packing|making) as many .+)?\\.?$'))]
_盡量 = re.compile(f'{_主} (?P<做>[a-z]+) as many (?:full )?(?P<物>[a-z]+(?: [a-z]+)?) as (?:possible|(?:s?he|they|it) can)\\.?$')
_裝進 = re.compile(f'(?:{_主} (?:packs?|packed|puts?|places?) (?P<數>\\d+) (?P<物>{_料}?)|(?P<數二>\\d+) (?P<物二>{_料}?) (?:must|need to|have to|are to) be (?:packed|put|placed)) (?:into|in) [a-z]+s\\.?$')
_整 = 數詞.串(數詞.整數詞(百=False, 打=False))
_成 = f'(?:\\d+(?:\\.\\d+)?%|(?:\\d+|{_整}(?:-{_整})?) percent|\\d+/\\d+|half|(?:a|one|two|three|four|five|six|seven)[ -](?:half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?))'
_幾成滿 = f'(?:is|was)(?: now| still| currently| initially| already| only)? (?P<成>{_成}) full(?: of (?P<料>[a-z]+(?: [a-z]+)?))?\\.?$'
_器 = '(?:The |the |An? |Each |Another |This |His |Her |Their )?(?P<處>[A-Za-z][a-z]*(?: [A-Z]\\b)?(?: [a-z]+)?)'
_滿 = [re.compile(f'{_器} (?:holds?|can hold|has a capacity of)(?: up to)? (?P<限>\\d+(?:\\.\\d+)?) (?P<單>[a-z]+)(?: of [a-z]+)?,? and {_幾成滿}'), re.compile(f'(?:The |An? |This )?(?P<限>\\d+(?:\\.\\d+)?)[ -](?P<單>[a-z]+) (?P<處>[a-z]+(?: [a-z]+)?) {_幾成滿}'), re.compile(f'{_器} (?:of|with a capacity of) (?P<限>\\d+(?:\\.\\d+)?) (?P<單>[a-z]+) {_幾成滿}'), re.compile(f'{_器} (?:initially |already |now )?(?:is filled with|contains|holds|has) (?:water|sand|soil|juice|milk|oil) (?:up |equal )?to (?P<成>{_成}) (?:of )?(?:its |the )?(?:full )?capacity\\.?$'), re.compile(f'{_器} (?:is|was)(?: now| still| currently| initially| already| only)? (?:filled to|full to|at|filled to only) (?P<成>{_成}) (?:of )?(?:its |the )?(?:total |full |maximum )?capacity\\.?$'), re.compile(f'{_器} {_幾成滿}')]
_空的 = [re.compile(f'{_器} (?:holds?|can hold|has a capacity of)(?: up to)? (?P<限>\\d+(?:\\.\\d+)?) (?P<單>[a-z]+)(?: of [a-z]+)?,? and (?:is|was)(?: now| still| currently| initially| completely)? (?P<空>empty)(?: at first| at the start| now| to begin with| initially)?\\.?$'), re.compile(f'{_器} (?:is|was)(?: now| still| currently| initially| completely)? (?P<空>empty)(?: at first| at the start| now| to begin with| initially)?\\.?$')]
_載著 = re.compile('(?:The |An? )(?P<處>[a-z]+(?: [a-z]+)?)(?: has (?P<座>\\d+) (?P<位>[a-z]+) and)? (?:carries|is carrying) (?P<數>\\d+) (?P<物>people|passengers|students|kids|children|adults|guests|riders|tourists)\\.?$')
_幾成位 = re.compile(f"(?P<數>(?i:{_成})) of (?:the |its |all the )(?P<物>[a-z]+) {_be}{_副}(?P<否> not|n't)?{_副} (?P<況>{_或('佔了')}|{_或('空的')}){_處}{_尾}")
_補滿 = re.compile('(?P<數>x)(?: more| additional| extra)? (?P<物>(?!(?:more|additional|extra)\\b)(?:cubic )?[a-z]+(?: of [a-z]+)?) (?:(?:is|are|will be) needed|(?:must|should|(?:needs?|ha(?:s|ve)) to) be (?:added|poured in)(?: to (?:it|the [a-z]+))?) to (?:completely )?fill (?:up )?(?:(?:the |this )?(?P<處>it|[a-z]+(?: (?!up\\b|completely\\b)[a-z]+)?))(?: up| completely)?(?: (?:now|at the end|in the end))?\\.?$')
_還能 = [re.compile(f'(?:The |An? |This |Each )?(?P<處>[A-Za-z][a-z]*(?: [a-z]+)?|It) (?:can|could) (?:still )?(?:hold|fit|carry|take|seat|store) (?P<數>\\S+) (?P<多>more) (?P<物>{_名})\\.?$'), re.compile(f'(?P<數>\\S+) (?P<多>more) (?P<物>{_名}) (?:can|could) (?:still )?(?:fit|sit|get on|get in|be (?:put|placed|stored|added|seated)|ride|board|go)(?: down)?(?: (?:in|on|into|onto|at) (?:the |a |this )?(?P<處>[a-z]+(?: [a-z]+)?|it))?{_尾}')]
_寫進格的 = {'主', '數', '物', '處', '處二', '二數', '二物', '物二', '數二', '成', '限', '單', '料', '一趟', '器', '器二', '箱', '每', '每二', '空', '座', '位', '人', '幾'}

def _交代(筆, m, 移: int) -> list:
    筆.用到組(m, 移, {'多': '又', '否': '不是', '況': '什麼情形', '全': '全部'})
    到 = 0
    for a, b in sorted((m.span(k) for k, v in m.groupdict().items() if v and k in _寫進格的)):
        筆.用到('什麼情形', 移 + 到, 移 + a)
        到 = max(到, b)
    筆.用到('什麼情形', 移 + 到, 移 + m.end())
    筆.用到('時候', 0, 移)
    return 筆.行們
交代 = _交代

def _原(w: str) -> str:
    w = w.lower().split()[-1]
    return 詞形.幹(w) or w
_裝字 = '(?:hold|carry|seat|fit|accommodate|contain|transport)'
_尾巴 = '(?: (?:in all|in total|altogether|together|combined|at most|at once|at one time|at the same time))?'
_箱們 = '(?P<哪些>(?:all (?:of )?|both (?:of )?)?(?:the |these |those |his |her )?)(?:(?P<幾>\\d+|two|three|four|five|six|seven|eight|nine|ten) )?(?P<箱>[a-z]+(?: [a-z]+)?(?:s|xes))'
_總容 = [re.compile(f'{_箱們} (?:can |could )?{_裝字} (?P<數>x) (?P<物>[a-zA-Z]+(?: of [a-z]+)?){_尾巴}\\.?$', re.I), re.compile(f'(?P<人>[A-Z][a-z]+) (?:can |could ){_裝字} (?P<數>x) (?P<物>[a-z]+(?: of [a-z]+)?){_尾巴}\\.?$'), re.compile(f'The (?:total |combined |maximum )+capacity of {_箱們} is (?P<數>x)\\.?$')]
_問總容 = re.compile(f'How (?:many|much) (?P<物>[a-zA-Z]+(?: of [a-z]+)?) (?P<助>do|can|could) (?P<主>(?:(?:all|both|the|these|those|of|his|her|\\d+|two|three|four|five|six|seven|eight|nine|ten) )*[a-z]+(?: [a-z]+)?s|[A-Z][a-z]+) (?P<裝>{_裝字})(?P<尾>{_尾巴})\\?$')

def 換總容(問句: str) -> str:
    m = _問總容.match(問句.strip())
    if not m or (m['主'][0].isupper() and m['助'] == 'do'):
        return ''
    return f"{m['主'][0].upper()}{m['主'][1:]} {('' if m['助'] == 'do' else m['助'] + ' ')}{m['裝']} x {m['物']}{m['尾']}."

def 問總容(文: str):
    return next((m for 式 in _總容 if (m := 式.match(文)) and m.groupdict().get('人') not in ('It', 'They')), None)

def 說滿不滿(文: str) -> bool:
    return any((式.match(文) for 式 in (*_滿, *_空的)))

def 誰裝(筆, m, 移: int):
    字 = m.groupdict().get('主')
    if not 字:
        return '外'
    起 = 移 + m.start('主')
    if 字.lower() in ('he', 'she'):
        return 筆.空('人', 起, 字)
    if 字.lower() in ('it', 'they', 'we', 'you', 'i'):
        筆.用到('做的人', 起, 起 + len(字))
        return '外'
    冠 = re.match('(?i:the|an?) ', 字)
    return 筆.名(起 + (冠.end() if 冠 else 0), 起 + len(字))

def 幾成位子(文: str):
    m = _幾成位.match(文)
    return m if m and _原(m['物']) in _表['位子'] else None

def 幾成滿句(文: str) -> bool:
    return bool(_滿[-1].match(文))

def _動原(字: str) -> str:
    import 詞形
    return 詞形.動詞原形(字) or 字

def _是做出來(字: str) -> bool:
    from 基本.查 import 動作類
    return 動作類(_動原(字)) == '做出'

def 讀(句: str) -> list:
    筆 = 一句(句, '占位讀者')
    數 = {d.位: d for d in 筆.數}
    if re.search('\\$|\\b(?:dollars?|cents?|money)\\b', 句):
        return []
    if (m := _盡量.match(句)) and (_動原(m['做']) in ('fill', 'pack') or _是做出來(m['做'])):
        筆.寫('裝載', '外', 筆.名(*m.span('物')), 筆.空('數'), 角色='盡量裝')
        return _交代(筆, m, 0)
    if (m := 問總容(句)):
        組 = m.groupdict()
        if [x for x in 筆.數 if x.值 not in (None, 'x') and x.位 != (m.start('幾') if 組.get('幾') else -1)]:
            return []
        哪 = '指前面的' if re.search('\\b(?:the|these|those|both|all|his|her)\\b', 組.get('哪些') or '', re.I) else '隨便幾個'
        誰 = 筆.空('人', m.start('人'), m['人']) if 組.get('人') in ('He', 'She') else 筆.名(*m.span('人' if 組.get('人') else '箱'))
        筆.寫('裝載', 誰, 筆.名(*m.span('物')) if 組.get('物') else '外', 數[m.start('數')], 角色='總容量·誰' if 組.get('人') else f"總容量·{哪}{('·兩個' if 'both' in (組.get('哪些') or '').lower() else '')}", 依=tuple((x for x in 筆.數 if x.值 is None)))
        if 組.get('幾'):
            筆.寫('裝載', 筆.名(*m.span('箱')), '外', 數[m.start('幾')], 角色='問幾個箱')
        return _交代(筆, m, 0)
    for 式 in _空的:
        if (m := 式.match(句)) and _原(m['處']) not in _表['位子']:
            處 = 筆.空('東西', m.start('處'), m['處']) if m['處'].lower() == 'it' else 筆.名(*m.span('處'))
            if m.groupdict().get('限'):
                if len([x for x in 筆.數 if x.值 is not None]) != 1:
                    return []
                筆.寫('率', 處, '外', 筆.名(*m.span('單')), 數[m.start('限')], 角色='裝得下', 性質='上限')
            筆.寫('裝載', 處, '外', 數字(m.start('空'), m['空'], '0'), 角色='幾成滿', 時='起初' if re.search(f'(?i)\\b(?:{一開始的話()})\\b', 句) else '沒說')
            return _交代(筆, m, 0)
    if (m := _載著.match(句)) and len([x for x in 筆.數 if x.值 is not None]) == 1 + bool(m['座']):
        if m['座']:
            筆.寫('量', 筆.名(*m.span('處')), 筆.名(*m.span('位')), 數[m.start('座')], 角色='持有')
        筆.寫('裝載', 筆.名(*m.span('處')), 筆.名(*m.span('物')), 數[m.start('數')], 角色='載著', 依=tuple((x for x in 筆.數 if x.值 is None)))
        return _交代(筆, m, 0)
    if not 數 or {w.lower() for w in re.findall('[A-Za-z]+', 句)} & set(_表['別的時候']) - ({'will', 'tonight', *(['should'] if _補滿.match(句) else [])} if any((d.值 == 'x' for d in 筆.數)) else set()):
        return []
    起初 = re.match('(?:At first|Originally|Initially|At the start|As of noon|Right now), |(?:Now|Then),? |(?:Only|Just|Exactly) (?=\\S+ (?:of the )?[a-z])', 句)
    移 = 起初.end() if 起初 else 0
    文 = 句[移:]
    時 = '起初' if 起初 and 起初[0].startswith(('At first', 'Orig', 'Init', 'At the')) else '沒說'

    def 名(m, 格):
        return 筆.名(移 + m.start(格), 移 + m.end(格))
    for 式 in _滿:
        if not (m := 式.match(文)):
            continue
        成 = 數.get(移 + m.start('成'))
        限 = 數.get(移 + m.start('限')) if m.groupdict().get('限') else None
        if not 成 or 成.值 is None or len([x for x in 筆.數 if x.值 is not None]) != 1 + bool(限):
            return []
        處 = 筆.空('東西', 移 + m.start('處'), m['處']) if m['處'].lower() == 'it' else 名(m, '處')
        if 限:
            筆.寫('率', 處, '外', 名(m, '單'), 限, 角色='裝得下', 性質='上限', 時=時)
        筆.寫('裝載', 處, 名(m, '料') if m.groupdict().get('料') else '外', 成, 角色='幾成滿', 時=時)
        return _交代(筆, m, 移)
    if (m := _補滿.match(文)):
        處 = 筆.空('東西', 移 + m.start('處'), 'it') if m['處'] == 'it' else 名(m, '處')
        筆.寫('裝載', 處, 名(m, '物'), 數[移 + m.start('數')], 角色='還能裝', 時=時)
        return _交代(筆, m, 移)
    if (m := _要用.match(文)):
        d = 數.get(移 + m.start('數'))
        if not d or d.值 is None:
            return []
        筆.寫('裝載', '外', 名(m, '物'), d, 角色='要用·多' if m['多'] else '要用', 時=時)
        if m['二數']:
            二 = 數.get(移 + m.start('二數'))
            if not 二 or not m['二物']:
                return 一句(句, '占位讀者').不懂(m['二數'])
            筆.寫('裝載', '外', 名(m, '二物'), 二, 角色='要裝', 時=時, 依=tuple((x for x in 筆.數 if x.值 is None)))
        elif (餘 := [x for x in 筆.數 if x is not d and x.值 is not None]):
            return 一句(句, '占位讀者').不懂(餘[0].字)
        elif m['二物']:
            筆 = 一句(句, '占位讀者')
            筆.寫('裝載', '外', 名(m, '物'), d, 角色='要用·多' if m['多'] else '要用', 時=時, 依=tuple((x for x in 筆.數 if x.值 is None)))
            筆.寫('裝載', '外', 名(m, '二物'), 筆.空('數'), 角色='要裝·全部', 時=時)
        elif (依 := tuple((x for x in 筆.數 if x.值 is None))):
            筆 = 一句(句, '占位讀者')
            筆.寫('裝載', '外', 名(m, '物'), d, 角色='要用·多' if m['多'] else '要用', 時=時, 依=依)
        return _交代(筆, m, 移)
    for 況, 式 in _裝:
        if not (m := 式.match(文)):
            continue
        d, 組 = (數.get(移 + m.start('數')), m.groupdict())
        if 況 == '裝剩' and ' left over' not in 文 and (' after ' not in 文):
            continue
        筆.寫('裝載', 誰裝(筆, m, 移), 名(m, '物' if 組.get('物') else '物二'), d, 角色=況, 時=時, 依=tuple((x for x in 筆.數 if x.值 is None)))
        if 組.get('二數'):
            筆.寫('裝載', '外', 名(m, '二物'), 數[移 + m.start('二數')], 角色='要裝', 時=時)
        elif 組.get('二物'):
            筆.寫('裝載', '外', 名(m, '二物'), 筆.空('數'), 角色='要裝·全部', 時=時)
        return _交代(筆, m, 移)
    if (m := _裝進.match(文)):
        格 = '' if m['數'] else '二'
        if not (d := 數.get(移 + m.start('數' + 格))) or len(數) > 1:
            return []
        筆.寫('裝載', '外', 名(m, '物' + 格), d, 角色='在等', 時=時)
        return _交代(筆, m, 移)
    for 式 in _還能:
        if (m := 式.match(文)):
            d = 數.get(移 + m.start('數'))
            if not d or d.值 != 'x':
                return []
            處 = '外' if not m['處'] else 筆.空('東西', 移 + m.start('處'), m['處']) if m['處'].lower() == 'it' else 名(m, '處')
            筆.寫('裝載', 處, 名(m, '物'), d, 角色='還能裝', 時=時)
            return _交代(筆, m, 移)
    if (m := re.match(f"All but (?P<數>\\S+)(?: of the)? (?P<物>{_名}){_處.replace('處', '處二')} {_be} (?P<況>{_或('佔了')}){_處}{_尾}", 文)):
        d = 數.get(移 + m.start('數'))
        if d and d.值 is not None and (_原(m['物']) in _表['位子']):
            筆.寫('裝載', _在哪(筆, m, 移), 名(m, '物'), d, 角色='空的', 時=時, 依=tuple((x for x in 筆.數 if x.值 is None)))
            return _交代(筆, m, 移)
        return []
    if (m := 幾成位子(文)):
        d = 數.get(移 + m.start('數'))
        if not d or d.值 is None or len([x for x in 筆.數 if x.值 is not None]) > 1:
            return []
        空 = (m['況'] in _表['空的']) != bool(m['否'])
        筆.寫('裝載', _在哪(筆, m, 移), 名(m, '物'), d, 角色='幾成空' if 空 else '幾成佔', 時=時)
        return _交代(筆, m, 移)
    for 類, 式 in _式:
        if not (m := 式.match(文)):
            continue
        d = 數.get(移 + m.start('數'))
        一趟 = tuple((x for x in 筆.數 if m.groupdict().get('一趟') and x.位 == 移 + m.start('一趟')))
        if not d or d.值 is None or len([x for x in 筆.數 if x.值 is not None and x not in 一趟]) > 1:
            return []
        況 = next((k for k in ('佔了', '空的', '坐著', '坐下', '起來', '沒坐', '在等') if m['況'] in _表[k])) if 類 != '群' else '在等'
        是位 = _原(m['物']) in _表['位子']
        if 況 in ('佔了', '空的') and (not 是位) or (況 not in ('佔了', '空的') and 是位):
            return []
        if 況 == '在等' and m['況'] == 'lined up' and (not {*__import__('文法部件').型別(m['物'])} & {'人', '一群人', '動物', '車'}):
            return []
        if m.groupdict().get('否'):
            if 類 != '位子':
                return []
            況 = {'佔了': '空的', '空的': '佔了'}[況]
        筆.寫('裝載', _在哪(筆, m, 移), 名(m, '物'), d, 角色=況 + ('·多' if m.groupdict().get('多') else '') + (f"·{m['況']}" if 況 == '佔了' else ''), 時=時, 依=一趟)
        return _交代(筆, m, 移)
    return []
讀.__name__ = '占位讀者'
_一位一個 = re.compile(f",? (?:with )?(?:only )?(?:one|1)(?: [a-z]+)?(?: (?:in|on|at|to))? (?:{字式('每一個')}|a) ([a-z]+)(?=[.?!])")

def 一位一個(題: str) -> str:
    return _一位一個.sub(lambda m: '' if _原(m[1]) in _表['坐一個的'] else m[0], 題)

def _在哪(筆, m, 移):
    if m.groupdict().get('況') in _表['沒坐'] and (處 := (m.groupdict().get('處') or '')) and (_原(處) in ('stop', 'station')) and (len(處.split()) > 1) and (處.split()[0] not in ('first', 'second', 'third', 'next', 'last')):
        return 筆.名(移 + m.start('處'), 移 + m.end('處'))
    if not m.groupdict().get('處') or _原(m['處']) in _表['不是地方'] or m['處'].split()[0] in ('first', 'second', 'third', 'gate'):
        if m.groupdict().get('處'):
            筆.用到('哪一站', 移 + m.start('處'), 移 + m.end('處'))
        return '外'
    return 筆.名(移 + m.start('處'), 移 + m.end('處'))
