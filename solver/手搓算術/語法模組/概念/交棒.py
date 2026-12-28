# -*- coding: utf-8 -*-
from __future__ import annotations
import difflib
import re
import 螺旋語 as 語
import 詞形
from 基本 import 查
from . import 字條
_會組 = ('量', '移轉')

def _對位(新句: str, 句: str, 底位: int, 原字: str, 名: str) -> dict:
    字們 = lambda s: [(m.start(), m[0].lower()) for m in re.finditer('[^\\s,.;?!]+', s)]
    新, 舊, 表 = (字們(新句), 字們(句), {})
    for 樣, a, b, c, d in difflib.SequenceMatcher(None, [w for _, w in 新], [w for _, w in 舊], autojunk=False).get_opcodes():
        if 樣 == 'equal' or (b - a == d - c and all((詞形.動詞原形(新[a + n][1]) == 詞形.動詞原形(舊[c + n][1]) for n in range(b - a)))):
            表.update({新[a + n][0]: 舊[c + n][0] for n in range(b - a)})
    for p, w in 新:
        if w == 名.lower().split()[-1] and p not in 表:
            表[p - len(名) + len(名.split()[-1])] = 底位
            break
    return 表
_其餘 = '說的是其餘的，不是每一個'

def 說的是其餘(行們) -> bool:
    return any((d['詞'].endswith(_其餘) for d in 語.取欄(行們, '不懂')))

def 讀(句: str, 回條們=()) -> list | None:
    return _讀(句, 字條.夾('交棒', 回條們))

def _讀(句: str, 夾) -> list | None:
    import 接基本行
    from . import 每, 每第幾個
    if 接基本行.是中文(句):
        return _讀中文(句, 夾) if {'每', '各'} & {*句} else None
    if not 查.用處的字('每一個') & {w.strip(',.;?!').lower() for w in 句.split()}:
        return None
    行們 = list(接基本行.基本行(句))
    每們 = [d for d in 語.取欄(行們, '用處') if d['哪種'] == '每一個']
    if not 每們:
        return None
    try:
        if (隔 := 每第幾個.找(行們)):
            return [語.行('不懂', '交棒', f'{隔[0][2]} 是隔幾個才一個，不是每一個', 句)]
        if (餘 := [d['原字'] for d in 語.取欄(行們, '數') if d['位'] in {u['位'] for u in 每們} and (any((m['號'] == d['跟'] and m['修'] == 'other' for m in 語.取欄(行們, '修'))) or (d['怎麼跟'] == '其中' and any((u['哪種'] == '其餘' and u['號'] == d['跟'] for u in 語.取欄(行們, '用處')))))]):
            return [語.行('不懂', '交棒', f'{餘[0]} of the other {_其餘}', 句)]
        if (吃了 := 每.吃(行們)) is None:
            return None
        記 = 吃了[1]
        新句 = 每.換句(句, 記)
    except (每.看不懂, ValueError):
        return None
    if not 新句:
        return None
    內 = _讀(新句, 夾) if len(每們) > 1 else None
    if len(每們) > 1 and (not 內):
        return None
    交們 = [內] if 內 else 夾.怎麼讀(新句)
    if not 交們 or any((語.取欄(x, '不懂') for x in 交們)):
        return None
    底 = next((d for d in 語.取欄(行們, '詞') if d['號'] == 記['底']))
    return _組回(句, 記, 交們, _對位(新句, 句, int(底['位']), 底['原字'], 記['名']).get, 底['原字'])

def _讀中文(句: str, 夾) -> list | None:
    import 接基本行
    from . import 每
    行們 = list(接基本行.基本行(句))
    if any((語.種類(x) in ('沒讀', '疑') for x in 行們)):
        return None
    try:
        if (吃了 := 每.吃(行們)) is None or not (換 := 每.換中文句(句, 吃了[1])):
            return None
    except (每.看不懂, ValueError):
        return None
    (新句, 位們, 代號), 記 = (換, 吃了[1])
    交們 = 夾.怎麼讀(新句)
    if not 交們 or any((語.取欄(x, '不懂') for x in 交們)):
        return None
    return _組回(句, {**記, '名': 代號}, 交們, dict(enumerate(位們)).get, next((d['原字'] for d in 語.取欄(行們, '詞') if d['號'] == 記['底'])))

def _組回(句: str, 記: dict, 交們: list, 位, 原字: str) -> list | None:
    import 看表
    if any((語.種類(x) not in ('事實', '空', '用', '丟') for 們 in 交們 for x in 們)):
        return None
    底詞 = next((d for d in 語.取欄(記['原'], '詞') if d['號'] == 記['底']))
    有生命 = 底詞['型別'] in ('人', '動物')
    詞們 = {d['號']: d['原字'] for d in 語.取欄(記['原'], '詞')}
    跟著的 = {int(d['位']): 詞們[d['跟']] for d in 語.取欄(記['原'], '數') if d['位'] and d['跟'] in 詞們}
    出, 每位 = ([], 記['字'])
    每字 = next((d['原字'] for d in 語.取欄(記['原'], '字') if d['位'] == str(每位)), 句[每位:].split()[0].rstrip(',.;?!'))
    if not 句.startswith(每字, 每位):
        每字 = 句[每位:句.index(' ', 每位)]
    底位 = int(底詞['位'])
    幾 = next((d for d in 語.取欄(記['原'], '數') if d['位'] and int(d['位']) in 記['吃'] and (d['值'] == 記['幾個'])), None) if 記['幾個'] else None

    def 搬(字位: str):
        字, _, p = 字位.rpartition('@')
        q = 位(int(p))
        return None if q is None else f"{(原字 if 字 == 記['名'] and q == 底位 else 字 if 句.startswith(字, q) else 句[q:].split()[0].rstrip(',.;?!'))}@{q}"
    有底 = {(n, 號) for n, 們 in enumerate(交們) for 號, 源 in 看表._源們(們).items() if any((位(p) == 底位 and w == 記['名'] for _, p, w in 看表._文們(源)))}
    類 = {d['號']: d['類'] for d in 語.取欄(記['原'], '類')}
    if 幾 and (not 有生命) and any((r['誰'] == 記['底'] and r['角色'] in ('處', '到') and (類.get(r['號']) == '放') for r in 語.取欄(記['原'], '角'))):
        return None
    if not 有底 and any((r['誰'] == 記['底'] and r['角色'] in ('處', '到') and (類.get(r['號']) == '放') for r in 語.取欄(記['原'], '角'))):
        return None
    for n, 們 in enumerate(交們, 1):
        源們 = 看表._源們(們)
        for f in 看表.事實們(們):
            文 = 看表._文們(源們[f[1]])
            if f[0] not in _會組 or [x for x in f if isinstance(x, list) and x[1] not in ('每個', '共幾個', '動手')] or any((位(p) is None for _, p, _ in 文)):
                return None
            物 = next((w for 格, _, w in 文 if 格 == '物'), '')
            if any((格 == '值' and (名 := 跟著的.get(位(p))) and 物 and (名 != 物.partition(' of ')[0].split()[-1]) for 格, p, _ in 文)):
                return None
            底格 = [格 for 格, p, w in 文 if 位(p) == 底位 and w == 記['名']]
            號 = f'{n}{f[1]}'
            新文 = [(格, *搬(f'{w}@{p}').rpartition('@')[::2]) for 格, p, w in 文]
            引 = lambda x, w=記['名']: f'"{(原字 if x == w and 底格 else x)}"' if not re.fullmatch('-?[\\d./]+|外|全部|x|空\\d+', str(x)) else str(x)
            if f[0] == '移轉' and 'x' in f:
                return None
            裡層 = ''.join((f' (性質 {x[1]} "{x[2]}")' for x in f if isinstance(x, list)))
            f = [x for x in f if not isinstance(x, list)]
            if 裡層 and f[0] != '移轉':
                return None
            if f[0] == '量' and (not 有生命 or 'x' in f):
                if '主' not in 底格 or f[3] != 記['名']:
                    return None
                出.append(f'(率 {號} {f[2]} 空{號} "{原字}" {引(f[4])} {f[5]})')
                名 = {'主': '底', '值': '每'}
                出.append(_源(號, 源們[f[1]][2], '每一個', [(名.get(格, 格), w, p) for 格, w, p in 新文], (每字, 每位), 幾))
                出.append(語.行('空', f'空{號}', '數', '', 源們[f[1]][2]))
            elif 有底 and (n - 1, f[1]) not in 有底:
                出.append(f"({' '.join([f[0], 號, f[2], *(引(x) for x in f[3:])])}{裡層})")
                出.append(_源(號, 源們[f[1]][2], 源們[f[1]][4], 新文))
            else:
                出.append(f'''({' '.join([f[0], 號, f[2], *(引(x) for x in f[3:])])}{裡層} (性質 每個 "{原字}"){共(幾)})''')
                出.append(_源(號, 源們[f[1]][2], 源們[f[1]][4], [*新文, ('每個', 原字, str(底位))], (每字, 每位), 幾))
        for r in 們:
            if 語.種類(r) in ('空', '用'):
                d = 語.拆(r)[1]
                if d['原字']:
                    if (新 := 搬(d['原字'])) is None:
                        if 語.種類(r) == '空':
                            return None
                        continue
                    r = 語.改(r, 原字=新)
                出.append(r)
    if not any((語.種類(x) == '事實' for x in 出)):
        return None
    if 幾 and any((x.startswith('(率') for x in 出)):
        出 += [f'''(量 90 沒說 空90 "{原字}" {幾['值']})''', f'''(源 90 交棒 本句 持有 _ (文 物@{底位} "{原字}") (文 值@{幾['位']} "{幾['原字']}"))''', 語.行('空', '空90', '人', '', '交棒')]
    return [語.行('用', '每一個', f'{每字}@{每位}', '交棒'), *出]

def 共(幾) -> str:
    return f''' (性質 共幾個 "{幾['原字']}")''' if 幾 else ''

def _源(號, 誰, 角色, 文, 每字=(), 幾=None) -> str:
    們 = [*文, *([('依', *map(str, 每字))] if 每字 else []), *([('條', 幾['原字'], 幾['位'])] if 幾 else [])]
    return f'(源 {號} {誰} 本句 {角色} _ ' + ' '.join((f'(文 {格}@{p} "{w}")' for 格, w, p in 們)) + ')'
_問幾樣多少錢 = re.compile('(?i)^how much (?P<助>do|does|did|will|would) (?P<誰>[a-z ,]+?) cost(?P<尾> [a-z ]+)?\\?$|^what (?:is|was) (?:the|their) (?:total|combined) (?:cost|price)(?: of (?P<誰二>[a-z ,]+?))?\\?$')

def 那幾樣(問句: str, 前句們: list) -> str:
    import 接基本行
    from 讀者寫行 import 字表
    if not (m := _問幾樣多少錢.match(問句.strip())):
        return 問句
    們 = []
    for 句 in 前句們:
        行 = 接基本行.基本行(句)
        詞, 角們 = ({d['號']: d for d in 語.取欄(行, '詞')}, 語.取欄(行, '角'))
        for 動 in 語.取欄(行, '動'):
            主 = [詞.get(r['誰']) for r in 角們 if r['號'] == 動['號'] and r['角色'] == '主']
            錢 = [r for r in 角們 if r['號'] == 動['號'] and r['角色'] in ('受', '量') and (詞.get(r['誰'], {}).get('型別') == '錢')]
            跟誰比 = any((r['號'] == 動['號'] and r['角色'] == '比' for r in 角們))
            if 動['原形'] != 'cost' or 動['情形'] != '發生' or len(主) != 1 or (not 主[0]) or (主[0]['單複'] != '單') or (len(錢) != 1 and (not 跟誰比)) or any((n['跟'] == 主[0]['號'] and n['值'] != '1' for n in 語.取欄(行, '數'))):
                return 問句
            們.append(' '.join([*(d['修'] for d in 語.取欄(行, '修') if d['號'] == 主[0]['號'] and d['修'].lower() not in 查.用處的字('指前面那個') | 查.用處的字('一個')), 主[0]['原字']]))
    if len(們) < 2 or len({*們}) != len(們):
        return 問句
    指 = 查.用處的字('指前面那個') | 查.用處的字('一個')
    誰 = [w for w in re.findall('[a-z]+', (m['誰'] or m['誰二'] or '').lower()) if w not in 指 | {'and'}]
    幾 = {'both': 2, **__import__('數詞').個}
    泛稱 = {'they', *字表()['泛稱的東西']}
    全部 = not {*誰} - {*幾, *泛稱, 'all', 'of', 'them', *(x + 's' for x in {們[0].split()[-1]} if all((y.split()[-1] == x for y in 們)))} and all((幾[w] == len(們) for w in 誰 if w in 幾))
    說到 = 們 if 全部 else [x for x in 們 if {*x.lower().split()} <= {*誰}]
    if len(說到) < 2 or (not 全部 and sorted(' '.join(說到).lower().split()) != sorted(誰)):
        return 問句
    串 = [('an ' if x[0].lower() in 'aeiou' else 'a ') + x for x in 說到]
    return f"How much do {', '.join(串[:-1])} and {串[-1]} cost in all?"

def 那裡就是(問句: str, 前句們: list) -> str:
    import 補省略
    字 = 補省略._詞(問句.rstrip(' ?'))
    位 = next((i for i, w in enumerate(字) if i and w == 'there' and (字[i - 1] in ('are', 'were', 'is', 'was'))), 0)
    if not 位 or not 補省略._說哪一次(字[位 + 1:]):
        return 問句
    處們 = set()
    for 句 in 前句們:
        詞 = 補省略._詞(句.rstrip('.'))
        if 詞[0] != 'There' or not (處 := 補省略._那裡(詞)) or 處[0] == 處[1]:
            return 問句
        處們.add(' '.join(詞[處[0]:處[1]]))
    return ' '.join([*字[:位], 處們.pop(), *字[位 + 1:]]) + '?' if len(處們) == 1 else 問句

def 那幾次(問句: str, 前句們: list) -> str:
    import 接基本行
    from 讀者寫行 import 字表
    from .比較 import 哪一次
    問 = 接基本行.基本行(問句)
    詞們, 動們 = ({d['號']: d for d in 語.取欄(問, '詞')}, {d['號']: d for d in 語.取欄(問, '動')})
    指 = [(n, 詞們[n['跟']], r) for n in 語.取欄(問, '數') if n['值'] in ('both', *map(str, range(2, 13))) and n['怎麼跟'] == '幾個' and (詞們.get(n['跟'], {}).get('型別') == '時間') for r in 語.取欄(問, '角') if r['誰'] == n['跟'] and r['角色'] in ('時', '久') and (r['號'] in 動們) and r['依據']]
    if len(指) != 1:
        return 問句
    數, 時, 角 = 指[0]
    起, 迄 = (問句.lower().rfind(f" {角['依據']} ", 0, int(數['位'])), int(時['位']) + len(時['原字']))
    中, 尾 = (問句[起 + len(角['依據']) + 2:int(數['位'])].strip().lower(), 問句[迄:].strip(' ?'))
    合 = {d['原字'] for d in 語.取欄(問, '用處') if d['哪種'] == '合起來'}
    if 起 < 0 or 中 not in ({''} if 數['值'] == 'both' else 查.用處的字('指前面那個') | {'all ' + w for w in 查.用處的字('指前面那個')}) or (尾 and 尾 not in 合):
        return 問句
    單, 動 = (時['原形'].lower(), 動們[角['號']]['原形'])
    那種 = {'day': {w for 們 in 字表()['先後的日子'] if {'monday', 'today'} & {*們} for w in 們}, 'month': {*字表()['先後的月份']}}.get(單)
    次們: dict = {}
    for 句 in 前句們:
        行 = 接基本行.基本行(句)
        詞, 事們 = ({d['號']: d for d in 語.取欄(行, '詞')}, [d['號'] for d in 語.取欄(行, '動') if d['原形'] == 動])
        if 事們 and any((d['哪種'] == '每一個' for d in 語.取欄(行, '用處'))):
            return 問句
        角們, 修們 = (語.取欄(行, '角'), 語.取欄(行, '修'))
        for 事 in 事們:
            主 = next((詞[r['誰']]['原字'] if r['誰'] in 詞 else '' for r in 角們 if r['號'] == 事 and r['角色'] == '主'), '')
            們 = [詞[r['誰']] for r in 角們 if r['號'] == 事 and r['角色'] == '時' and (r['誰'] in 詞)]
            名們 = [w['原字'].lower() if 那種 else ' '.join([*(m['修'].lower() for m in 修們 if m['號'] == w['號']), w['原字'].lower()]) for w in 們]
            if len(名們) != 1 or (名們[0] not in 那種 if 那種 else 們[0]['原形'].lower() != 單 or not 哪一次(名們[0])):
                return 問句
            次們.setdefault(主, []).append(名們[0])
    if '' in 次們 and len(次們) > 1:
        代的 = 次們.pop('')
        if len(次們) > 1:
            return 問句
        next(iter(次們.values())).extend(代的)
    幾 = 2 if 數['值'] == 'both' else int(數['值'])
    if not 次們 or any((len(x) != 幾 or len({*x}) != 幾 for x in 次們.values())):
        return 問句
    return f'{問句[:起]} in all?'

def 那幾個(問句: str, 前句們: list) -> str:
    from 事實種類 import 分不清
    import 接基本行
    行們 = 接基本行.基本行(問句)
    詞們 = {d['號']: d for d in 語.取欄(行們, '詞') if d['型別'] in ('人', '一群人', '動物', '容器', '地方', '車')}
    指們 = {d['號']: int(d['位']) for 種, 格, 說 in (('提到', '怎麼', ('前面的',)), ('修', '修', ('these', 'those', '這', '那'))) for d in 語.取欄(行們, 種) if d[格] in 說 and d['位'].isdigit()}
    for n in 語.取欄(行們, '數'):
        if n['值'] == 'x' or n['怎麼跟'] != '幾個' or n['跟'] not in 詞們 or (指們.get(n['跟'], 9999) >= int(n['位'])):
            continue
        原形, 說過, 一個個 = (詞們[n['跟']]['原形'], [], 0)
        for 句 in 前句們:
            前 = 接基本行.基本行(句)
            同 = {d['號'] for d in 語.取欄(前, '詞') if d['原形'] == 原形}
            每們 = {d['位'] for d in 語.取欄(前, '用處') if d['哪種'] == '每一個'} | {d['位'] for d in 語.取欄(前, '字') if d['級'] in ('每', '各')}
            數們 = {d['跟']: d['值'] for d in 語.取欄(前, '數') if d['跟'] in 同 and d['位'] not in 每們}
            說過 += 數們.values()
            單 = {d['號'] for d in 語.取欄(前, '詞') if d['單複'] == '單'}
            一個個 += sum((d['號'] in 同 & 單 and d['怎麼'] in ('新的', '另外') and (數們.get(d['號'], '1') == '1') for d in 語.取欄(前, '提到')))
        幾, 全是一個個 = ('2' if n['值'] == 'both' else n['值'], 一個個 > 1 and all((v == '1' for v in 說過)))
        if 全是一個個 and str(一個個) != 幾:
            raise 分不清(f"前面講過 {一個個} 個 {原形}，問的是 {n['原字']} 個")
        if not 說過 and (not 一個個) and (詞們[n['跟']]['型別'] in ('人', '一群人')):
            import 問句換說法
            from 讀者寫行 import 字表
            名 = 問句換說法._人們(前句們)
            全是一個個 = str(len(名)) == 幾 and all((x[:1].isupper() for x in 名))
            if 全是一個個 and (not 接基本行.是中文(問句)) and (not any((原形 in 們 for 們 in 字表()['稱呼性別'].values()))):
                return 問句[:指們[n['跟']]] + 字表()['那一群人的代名詞'][0] + 問句[int(詞們[n['跟']]['位']) + len(詞們[n['跟']]['原字']):]
        if 說過 == [幾] or 全是一個個:
            指 = 指們[n['跟']]
            return 問句[:指] + ('' if 接基本行.是中文(問句) else 'the ') + 問句[int(詞們[n['跟']]['位']):]
    return 問句

def 展開(f: list, 看) -> list | None:
    from 事實種類 import 性質, 分不清, 是性質
    if '每個' not in 性質(f):
        return None
    末 = max((i for i, x in enumerate(f) if 是性質(x) and x[1] == '每個'))
    質, 還有 = (性質(f[末:]), [x for x in f[:末] if 是性質(x)])
    from 讀者寫行 import 數們
    import 詞形
    幹 = lambda w: 詞形.幹(w.lower().split()[-1]) or w.lower().split()[-1]
    這句 = next((們 for n, 們 in 看.帳.提到們 if n == int(f[1][1:].split('.')[0])), [])
    底們 = {x.號 for x in 這句 if 幹(x.字) == 幹(質['每個'])}
    if len(底們) != 1:
        raise 分不清(f"每個 {質['每個']} 是哪一群，沒認出來")
    底, = 底們
    表 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[1] != f[1] and (not {'x', '-x'} & {str(x) for x in g})]
    有們 = [g for g in 表 if g[0] == '量' and g[4] == 底]
    動們 = [g for g in 表 if g[0] in ('移轉', '取分') and g[5] == 底]
    if '共幾個' in 質:
        d = next(iter(數們(質['共幾個'])), None)
        幾, 從 = (d and d.值, '')
        if not 幾 or any((str(g[5]) != str(幾) for g in 有們)):
            raise 分不清(f'{看.叫(底)} 有幾個，兩次說的不一樣')
    elif len(有們) > 1 or 動們:
        raise 分不清(f'{看.叫(底)} 有幾個，前後變過，每個指的是哪幾個沒說')
    else:
        幾, 從 = (有們[0][5], 有們[0][1]) if 有們 else (f"未{f[1][1:].replace('.', '0')}", '')
    看.__dict__.setdefault('乘過幾隻', {})[f[1]] = 底
    if f[0] == '量':
        總 = f"裡每{f[1][1:].replace('.', '0')}"
        率 = ['率', f'{f[1]}每', f[2], 總, str(幾), f[4], f[5], 底, 從]
        新 = ['量', f'{f[1]}共', *f[2:5], 總]
        看.抄來源(f, 率, '每一個')
        看.抄來源(f, 新, 看.角色(f))
        return [率, 新]
    總 = f"裡每{f[1][1:].replace('.', '0')}"
    格 = [x for x in f[3:] if not 是性質(x)]
    if 看.提過[底].類 not in ('人', '動物', '組織') and 底 in 格[:2] and {g[3] for g in 有們} & {*格[:2]} - {底} and ('剩下' not in 看.問法):
        if any((g[0] == '量' and g[3] in 格[:2] and 看.同類(格[2], [g[4]]) for g in 表)):
            raise 分不清(f'搬進自己的 {看.叫(底)}，還算不算在手上，沒說')
    if 看.提過[底].類 not in ('人', '動物', '組織') and any((g[0] == '率' and g[4] == 底 and 看.同類(格[2], [g[5]]) for g in 表)):
        主 = {g[3] for g in 有們}
        if 底 in 格[:2] and len(主) != 1:
            raise 分不清(f'{看.叫(底)} 是誰的，沒說')
        格[:2] = [next(iter(主)) if x == 底 else x for x in 格[:2]]
        if 格[0] == 格[1]:
            if any((g[0] == '量' and g[3] == 格[0] and 看.同類(格[2], [g[4]]) for g in 表)):
                return []
            格[0] = '外'
    率 = ['率', f'{f[1]}每', f[2], 總, str(幾), 格[2], 格[3], 底, 從]
    新 = ['移轉', f'{f[1]}共', f[2], 格[0], 格[1], 格[2], 總, *還有]
    看.抄來源(f, 率, '每一個')
    看.抄來源(f, 新, 看.角色(f))
    return [率, 新]
