# -*- coding: utf-8 -*-
import re
import 數詞
_n, _種, _物 = ('(?P<n>\\d+)', '(?P<種>[a-z]+)', '(?:<物>|ones|of them|<物> of them)')
_倍 = '(?P<倍>\\d+ times|twice|thrice|double|triple|half)'
_處 = '(?:(?:in|on|inside) (?:the|a|an|his|her) [a-z]+(?: [a-z]+)?)'
_列 = '(?P<列>[a-z]+(?:, [a-z]+)*,? (?:and|or) [a-z]+)'
_全 = f'(?:altogether|in all|in total|total|{_處})'
_總 = [f'(?:<主> )?(?:has|have|holds?|contains?|there are|out of|of|includes?) (?:a total of )?{_n} (?:<物>)(?: {_全})*', f'(?:the )?(?:total|total number of <物>) is {_n}', f'(?:<主> )?(?:has|holds?|contains?) {_n} <物>(?: {_全})*']
_幾個 = [f'(?:there are )?{_n} (?:of (?:them|the <物>) |<物> )?are {_種}', f'(?:there are |<主> (?:has|contains|holds) )?{_n} {_種}(?: {_物})?(?: {_處})?', f'the {_種} count is {_n}', f'the number of {_種}(?: (?:<物>|ones))? is {_n}', f'{_種} (?:<物>|ones) number {_n}']
_幾倍 = [f'(?:there are )?{_倍} (?:that|as) many (?:of (?:them|the <物>) |<物> )?are {_種}(?: as (?:are )?(?P<比>[a-z]+))?', f'(?:there are |<主> (?:has|contains|holds) )?{_倍} (?:that (?:many|number of|amount of)|as many) {_種}(?: {_物})?(?: as (?P<比>[a-z]+)(?: {_物})?)?', f'the {_種} count is {_倍}(?: (?:it|that|that number|that many|the (?P<比>[a-z]+) count|as (?:many|large|much|great)(?: as (?:it|that))?))?', f'the number of {_種}(?: (?:<物>|ones))? is {_倍} (?:it|that|the number of (?P<比>[a-z]+)(?: (?:<物>|ones))?)', f'{_種} (?:<物>|ones) number {_倍} (?:as many|that)(?: as (?:the )?(?P<比>[a-z]+)(?: (?:<物>|ones))?)?']
_其餘 = [f'(?:all )?(?:the )?(?:rest|others|remainder|remaining|remaining ones|remaining <物>|other <物>)(?: of (?:them|the <物>))?(?: are| is)?(?: all)? {_種}']
_有一些 = [f'some {_種}(?: <物>)?']
_只有 = [f'{_列} are the only colou?rs(?: (?:among|of|in) (?:the )?(?:{_n} )?<物>)?', f'(?:<主> of {_n} <物> )(?:contains?|has|have|holds?) (?:only )?{_列}(?: {_物})?', f'<主> (?:contains?|has|have|holds?) (?:only )?{_列}(?: {_物})?', f'(?:<主> )?(?:has|have|holds?|contains?|there are) {_n} <物>(?: {_處})? in (?:two|three|four|\\d) colou?rs: {_列}', f'there are only {_列} <物>(?: (?:in|on) <主> of {_n} <物>| {_處})?', f'(?:they|the <物>|all (?:of )?(?:them|the <物>))(?: {_處})? are (?:all |either )?{_列}', f'(?:every|each) <一個>(?: (?:in|on) <主>(?: of {_n} <物>)?)? is (?:either )?{_列}', 'there are no other colou?rs|no other colou?rs (?:occur|appear|are present)|(?:they|the <物>) come in no other colou?rs']
_問 = [f'(?:what is|<令>) (?:the )?{_種} count', f'(?:what is|<令>) the number of {_種}(?: <物>)?(?: {_處})?', f'how many (?:of (?:them|the <物>) |<物> )?are {_種}', f'how many {_種}(?: <物>)? (?:are (?:there|{_處})|does <主> (?:have|hold|contain))(?: {_處})?', f'(?:how many <物>|how many of (?:them|the <物>)) are neither (?P<甲>[a-z]+) nor (?P<乙>[a-z]+)']
_切 = re.compile(': |,? (?:including|of which|and also)(?= )|, (?:and |while |but )?|; (?:and )?| (?:and|while) (?=(?:the |there |some |\\d|twice|thrice|double|triple|half|all |others))')

def _認(式們: list, 片: str, 物: str):
    import 拔問
    for 式 in 式們:
        式 = 式.replace('<令>', '|'.join(拔問.命令詞())).replace('<物>', 物).replace('<一個>', 物[:-1]).replace('<主>', '(?:(?:an?|the|this) (?:[a-z]+ )?[a-z]+|it|they|[a-z]+)')
        if (m := re.fullmatch(式, 片)):
            return {k: v for k, v in m.groupdict().items() if v}
    return None

def 照句(句: str) -> list:
    if not 句.isascii() or 句.rstrip().endswith('?'):
        return []
    if (片們 := _一片一片(句)):
        return 片們
    import 接基本行
    import 螺旋語 as 語
    行們 = 接基本行.基本行(句)
    詞們, 動們, 數們 = ({d['號']: d for d in 語.取欄(行們, '詞')}, 語.取欄(行們, '動'), [d for d in 語.取欄(行們, '數') if d['原字'].lower() not in ('a', 'an')])
    字們 = {d['號']: d for d in 語.取欄(行們, '字')}
    if len(數們) == 1 and len(動們) == 1 and (動們[0]['情形'] == '發生') and (動們[0]['原形'] in ('have', 'hold', 'contain') or 語.取欄(行們, '當')) and (物 := (詞們.get(數們[0]['跟']) or next((d for d in 詞們.values() if int(d['位']) > int(數們[0]['位'])), None))) and (物['單複'] == '多'):
        return _有幾種(句, 行們, 詞們, list(字們.values()), 數們[0], 物)
    if 數們 or not 動們 or any((d['原形'] != 'be' or d['情形'] != '發生' for d in 動們)):
        return []
    角們, 小字 = (語.取欄(行們, '角'), {d['原形'] for d in 字們.values()})
    誰的 = lambda 角: [d['誰'] for 動 in 動們 for d in 角們 if d['號'] == 動['號'] and d['角色'] == 角]
    樣們, 主們 = ([字們[x] for x in 誰的('樣') if x in 字們], 誰的('主'))
    if len(主們) != len(動們) or not _分得開([d['原字'] for d in 樣們], 'things'):
        return []
    if len(動們) == len(樣們) and all((x in 字們 and 字們[x]['原形'] == 'some' for x in 主們)) and ('or' not in 小字):
        return [_分成(None, 樣們)]
    if len(動們) == 1 and 主們[0] in 詞們 and (詞們[主們[0]]['單複'] == '多') and ('or' in 小字):
        return [_分成(詞們[主們[0]], 樣們)]
    return []
_要拆 = re.compile('(?i)\\bcount\\b|\\bnumber\\b|\\b(?:including|of which)\\b|\\bthat (?:many|number|amount)\\b|\\bcolou?rs\\b|\\bonly\\b|(?:twice|thrice|half|double|triple|\\d+ times) as many are\\b')

def _一片一片(句: str) -> list:
    import 事實_份
    import 接基本行
    import 螺旋語 as 語
    from 比例的說法 import 寫成數字
    行們 = 接基本行.基本行(句)
    if not _要拆.search(句):
        if not 語.取欄(行們, '並列') or not any((d['角色'] == '內' for d in 語.取欄(行們, '角'))):
            return []
    低 = 寫成數字(句).lower().strip().rstrip('.').strip()
    頭 = re.search('\\b\\d+ (?!times\\b)([a-z]{3,}s)\\b', 低) or re.search('\\b\\d+ (?!times\\b)[a-z]+ ([a-z]{3,}s)\\b', 低)
    物 = 頭[1] if 頭 else next((x['原字'].lower() for d in 語.取欄(行們, '數') if d['怎麼跟'] == '幾個' for x in 語.取欄(行們, '詞') if x['號'] == d['跟'] and x['單複'] == '多'), 'ones')
    地 = re.match('((?:an?|the|this) (?:[a-z]+ )?[a-z]+) (?:of \\d+|has|have|holds?|contains?)\\b', 低)
    出, 種們, 特別 = ([], [], False)
    整 = _認(_只有, 低, 物)
    for 片 in [低] if 整 is not None else [x.strip() for x in _切.split(低) if x.strip()]:
        if (m := _認(_只有, 片, 物)) is not None:
            列 = re.split(',? (?:and|or) |, ', m['列']) if m.get('列') else []
            if not 列 or not _分得開(列, 物):
                return []
            if m.get('n'):
                出.append(f"{地[1].capitalize()} has {m['n']} {物}." if 地 else f"There are {m['n']} {物}.")
            出.append(f"Some of the {物} are {', some are '.join(列[:-1])} and the rest are {列[-1]}." if 物 != 'ones' else f"Some are {', some are '.join(列[:-1])} and the rest are {列[-1]}.")
        elif not 出 and (m := _認(_總, 片, 物)) and (物 != 'ones'):
            頭段 = next((x for x in _切.split(句) if x.strip())).strip(' .')
            出.append(f"There are {m['n']} {物}." if re.match('(?i)(?:out )?of ', 頭段) else f'{頭段}.')
        elif (m := _認(_其餘, 片, 物)):
            出.append(f"The rest are {m['種']}.")
        elif (m := _認(_幾倍, 片, 物)) or (m := _認(_幾個, 片, 物)):
            種 = m['種']
            if 種 in (物, 'ones', 'marbles') or 種 in 種們 or 種.endswith('s') or (not 事實_份.說的是樣子({種})) or (種們 and (not _分得開([*種們, 種], 'things'))):
                return []
            if '倍' in m:
                比 = m.get('比') or (種們[-1] if 種們 else '')
                倍 = 'half' if m['倍'] == 'half' else f"{數詞.倍數詞.get(m['倍']) or m['倍'].split()[0]} times"
                出.append(f'There are {倍} as many {種} ones' + (f' as {比} ones.' if 比 else '.'))
            else:
                出.append(f"{m['n']} are {種}.")
            種們.append(種)
        else:
            return []
    if not 出 or (len(出) == 1 and 出[0].lower() == 句.lower().strip()):
        return []
    return [(_有位置(x, 句), []) for x in 出]

def _有位置(新: str, 句: str):
    from 補省略 import 段
    塊, 低 = ([], 句.lower())
    for i, w in enumerate(re.findall('[A-Za-z]+|\\d+|[.,]', 新)):
        m = re.search(f'\\b{re.escape(w.lower())}\\b', 低) if w not in '.,' else None
        塊 += ([(' ', None)] if i and w not in '.,' else []) + [(w, m.start() if m else None)]
    return 段(塊)

def _有幾種(句: str, 行們: list, 詞們: dict, 字們: list, 數: dict, 物: dict) -> list:
    import 螺旋語 as 語
    from 補省略 import 段
    完 = lambda d: int(d['位']) + len(d['原字'])
    同伴 = [詞們[x] for d in 語.取欄(行們, '並列') if 物['號'] in d['號們'].split('、') for x in d['號們'].split('、') if x in 詞們]
    if 同伴 and ({d['原形'] for d in 同伴} != {物['原形']} or 物 is not 同伴[0]):
        return []
    起, 迄 = (完(數), 完(同伴[-1] if 同伴 else 物))
    樣們 = sorted((d for d in 字們 if d['位'] and 起 < int(d['位']) < 迄 and (d['原形'] not in ('and', ','))), key=lambda d: int(d['位']))
    if 同伴 and len(樣們) != len(同伴) or not _分得開([d['原字'] for d in 樣們], 物['原字']):
        return []
    該有 = sum((len(d['原字']) for d in 樣們)) + len('and') + sum((len(d['原字']) for d in 同伴 or [物]))
    if sum((c.isalpha() for c in 句[起:迄])) != 該有:
        return []
    return [(段([(句[:起], 0), (' ', None), (物['原字'], int(物['位'])), (句[迄:], 迄)]), []), _分成(物, 樣們)]

def _分得開(樣們: list, 物: str) -> bool:
    import 事實_份
    return len(樣們) > 1 and all((w.isalpha() and 事實_份.說的是樣子({w.lower()}) for w in 樣們)) and all((事實_份.不會重疊(f'{a} {物}', f'{b} {物}') for i, a in enumerate(樣們) for b in 樣們[:i]))

def _分成(物, 樣們: list) -> tuple:
    from 補省略 import 段
    塊 = [('Some of the ', None), (物['原字'], int(物['位'])), (' are ', None)] if 物 else [('Some are ', None)]
    for k, d in enumerate(樣們):
        塊 += [(' and the rest are ' if k == len(樣們) - 1 else ', some are ', None)] if k else []
        塊.append((d['原字'], int(d['位'])))
    return (段([*塊, ('.', None)]), [])

def 照題(題: str) -> str:
    if not re.search('(?i)\\bcount\\b|\\b(?:that|as) many\\b|\\bonly\\b|\\bneither\\b|\\bcolou?rs\\b|\\bnumber\\b|\\b(?:rest|others|remaining) |: .*\\bsome |\\b[a-z]+, [a-z]+,? (?:and|or) [a-z]+\\b', 題) or len(re.findall('\\d', 題)) < (2 if re.search(': .*\\bsome ', 題) else 3):
        return 題
    import 題文正規
    from 事實種類 import 分不清
    字 = 數詞.整數詞()
    低 = lambda s: re.sub('\\b[a-z]+\\b', lambda w: str(字[w[0]]) if w[0] in 字 and w[0] not in ('a', 'an', 'one') else w[0], s.lower().strip()).rstrip('.?').strip()
    *前, 問 = [低(s) for s in 題文正規.切句(題)]
    if (夾 := re.fullmatch('(.+?),? if (.+)', 問)):
        問 = 夾[1]
        前.append(夾[2])
    頭 = next((m for s in 前 if (m := re.search('\\b\\d+ (?!times\\b)([a-z]+s)\\b', s))), None)
    頭 = 頭 or next((m for s in 前 if (m := re.search('\\b\\d+ (?!times\\b)[a-z]+ ([a-z]{3,}s)\\b', s))), None)
    if not 前 or not 頭:
        return 題
    物 = 頭[1]
    總, 帳, 順, 其餘, 列 = ('', {}, [], '', None)
    for s in 前:
        整 = _認(_只有, s, 物)
        for 片 in [s] if 整 is not None else [x.strip() for x in _切.split(s) if x.strip()]:
            if (m := _認(_只有, 片, 物)) is not None:
                if m.get('n'):
                    if 總 and 總 != m['n']:
                        return 題
                    總 = m['n']
                列 = re.split(',? (?:and|or) |, ', m['列']) if m.get('列') else 列 or []
            elif (m := _認(_總, 片, 物)) and (not 總):
                總 = m['n']
            elif (m := (_認(_其餘, 片, 物) or (': ' in s and _認(_有一些, 片, 物)))):
                if 其餘:
                    return 題
                其餘 = m['種']
            elif (m := _認(_幾倍, 片, 物)) or (m := _認(_幾個, 片, 物)):
                種 = m['種']
                if 種 in 帳 or 種 == 物 or ('倍' in m and (not (m.get('比') or 順))):
                    return 題
                帳[種] = (m['倍'], m.get('比') or 順[-1]) if '倍' in m else m['n']
                順.append(種)
            else:
                return 題
    問到 = _認(_問, 問, 物)
    問到 = None if 問到 and 問到.get('種') == 物 else 問到
    沒數 = [w for w in 列 or [] if w not in 帳 and w != 其餘]
    if 順 and (not 問到):
        if (m := re.fullmatch('how many ([a-z]+) ([a-z]+s) are there(?: .+)?', 問)) and m[1] in (*帳, 其餘) and (m[2] != 物) and (not re.search(f'\\b{m[2][:-1]}', ' '.join(前))):
            raise 分不清(f'題目沒說 {m[1]} {m[2]}')
        if not 總 and 沒數 and re.fullmatch(f'how many {物} (?:are there|does (?:he|she|it|[a-z]+) have)(?: {_全})?', 問):
            raise 分不清(f'{沒數[0]} 有幾個，題目沒說')
    if 順 and 總 and 問到 and (len(沒數) > 1) and (問到.get('種') in 沒數):
        raise 分不清(f"{next((w for w in 沒數 if w != 問到['種']))} 有幾個，題目沒說")
    if 問到 and '甲' in 問到 and (not 其餘) and (列 is None):
        其餘 = 'other'
    if not 總 or not 問到 or (not 順) or any((isinstance(v, tuple) and v[1] not in 帳 for v in 帳.values())):
        return 題
    if 列 is not None:
        沒說 = [w for w in 列 or [問到.get('種', '')] if w and w not in 帳]
        if len(沒說) != 1 or (其餘 and 其餘 != 沒說[0]) or (列 and (not {*帳} <= {*列})):
            return 題
        其餘 = 沒說[0]
    from 大類小類 import 屬於
    色 = [w for w in [*帳, 其餘] if w and 屬於(w, 'color')]
    別 = [w for w in 帳 if not w.endswith('s') and w not in 色]
    if 色 and 別:
        raise 分不清(f'{色[0]} 和 {別[0]} 可能重疊，沒說')
    if len({w.endswith('s') for w in [*帳, *([其餘] if 其餘 and 其餘 != 'other' else [])]}) > 1:
        return 題
    from 常識 import 集合
    from 大類小類 import 是一種
    if any((集合.大類不同(w, 物) and (not 是一種(w, 物)) for w in 帳 if w.endswith('s'))):
        return 題
    if 其餘 in 帳 or (not 其餘 and 問到.get('種') not in 帳):
        return 題
    if '甲' in 問到:
        if {問到['甲'], 問到['乙']} != {*帳}:
            return 題
        問的 = 其餘
    elif (問的 := 問到['種']) not in (其餘, *帳):
        return 題

    def 名(種):
        return 種 if 種.endswith('s') else f'{種} {物}'
    出 = [f'A bag has {總} {物}.'] if 其餘 or 問的 not in 帳 else [f'There are {總} {物}.']
    for 種, v in 帳.items():
        出.append(f"There are {('half' if v[0] == 'half' else str(數詞.倍數詞.get(v[0]) or v[0].split()[0]) + ' times')} as many {名(種)} as {名(v[1])}." if isinstance(v, tuple) else f'{v} of the {物} are {種}.' if 種.endswith('s') and (not any((isinstance(x, tuple) for x in 帳.values()))) else f'There are {v} {名(種)}.')
    return ' '.join([*出, *([f'The rest are {其餘}.'] if 其餘 and 其餘 != 'other' else []), f"How many {物} are neither {問到['甲']} nor {問到['乙']}?" if 問的 == 'other' else f'How many {名(問的)} are there?'])

def 先換(題: str, 問一題) -> str:
    from . import 一格比一格, 還原語序
    平 = 還原語序.照題(題)
    if (新 := 照題(平)) == 平:
        return ''
    return 一格比一格.先換(新, 問一題) or 新
