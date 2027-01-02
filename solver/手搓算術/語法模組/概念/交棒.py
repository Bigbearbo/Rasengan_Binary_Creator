# -*- coding: utf-8 -*-
from __future__ import annotations
import difflib
import re
from fractions import Fraction as F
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

def _只留有數的(交們: list) -> list:
    import 看表
    有數 = {(位, 動) for 們 in 交們 for 位, 動 in 看表.說的物(們, _會組)}
    return [們 for 們 in 交們 if any((f[0] != '做' for f in 看表.事實們(們))) or not (物 := 看表.說的物(們, ('做',))) or (not 物 <= 有數)]

def 讀(句: str, 回條們=()) -> list | None:
    return _讀(句, 字條.夾('交棒', 回條們))

def _讀(句: str, 夾) -> list | None:
    import 接基本行
    from . import 每, 每第幾個
    if 接基本行.是中文(句):
        return _讀中文(句, 夾)
    if not 查.用處的字('每一個') & {w.strip(',.;?!').lower() for w in 句.split()}:
        return _讀次數(句, 夾)
    行們 = list(接基本行.基本行(句))
    每們 = [d for d in 語.取欄(行們, '用處') if d['哪種'] == '每一個']
    if not 每們:
        return None
    from . import 圍一圈, 塗幾面, 挖掉, 沿邊放
    if 塗幾面.看(行們) or 沿邊放.看(行們) or 圍一圈.看(行們) or 挖掉.看(行們):
        return None
    try:
        if (隔 := 每第幾個.找(行們)):
            return [語.行('不懂', '交棒', f'{隔[0][2]} 是隔幾個才一個，不是每一個', 句)]
        if (餘 := [d['原字'] for d in 語.取欄(行們, '數') if d['位'] in {u['位'] for u in 每們} and (any((m['號'] == d['跟'] and m['修'] == 'other' for m in 語.取欄(行們, '修'))) or (d['怎麼跟'] == '其中' and any((u['哪種'] == '其餘' and u['號'] == d['跟'] for u in 語.取欄(行們, '用處')))))]):
            import 形狀的邊
            if not 形狀的邊.讀(句):
                return [語.行('不懂', '交棒', f'{餘[0]} of the other {_其餘}', 句)]
        if len(每們) == 1 and (果 := _每個一樣多(句, 每們[0])):
            return 果
        if len(每們) == 1 and (果 := _讀時段(句, 行們, 每們[0], 夾)):
            return 果
        if len(每們) == 1 and (果 := _讀依每(句, 行們, 每們[0], 夾)):
            return 果
        if len(每們) == 1 and (果 := _讀每幾個人(句, 行們, 每們[0], 夾)):
            return 果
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
    放裡面 = lambda: _讀依每(句, 行們, 每們[0], 夾, 'in|into|on|onto') if len(每們) == 1 else None
    if not 交們 or any((語.取欄(x, '不懂') for x in 交們)):
        return 放裡面()
    交們 = _只留有數的(交們)
    底 = next((d for d in 語.取欄(行們, '詞') if d['號'] == 記['底']))
    return _組回(句, 記, 交們, _對位(新句, 句, int(底['位']), 底['原字'], 記['名']).get, 底['原字']) or 放裡面()
_一樣多 = re.compile('^[A-Z][a-z]+ (?P<底>[a-z]+(?: [a-z]+)?) (?:has|had|holds?|held|contains?|contained|gets?|got) (?P<同>the same (?:number|amount)) of (?P<物>[a-z]+)\\.$')

def _每個一樣多(句: str, 每: dict) -> list | None:
    m = _一樣多.match(句) if int(每['位']) == 0 else None
    return [語.行('用', '每一個', f"{每['原字']}@0", '交棒'), f'''(率 1 沒說 空1 "{m['底']}" "{m['物']}" 空2)''', _源('1', '交棒', '每一個', [('底', m['底'], str(m.start('底'))), ('物', m['物'], str(m.start('物'))), ('依', m['同'], str(m.start('同')))], (每['原字'], '0')), 語.行('空', '空1', '數', '', '交棒'), 語.行('空', '空2', '數', '', '交棒')] if m else None

def _讀每幾個人(句: str, 行們: list, 每: dict, 夾) -> list | None:
    from 讀者寫行 import 字表
    import 看表
    詞們, 每末 = ({d['號']: d for d in 語.取欄(行們, '詞')}, int(每['位']) + len(每['原字']) + 1)
    數們 = [d for d in 語.取欄(行們, '數') if d['位'] != 每['位']]
    幾 = next((d for d in 數們 if d['位'] == str(每末) and d['值'].isdigit() and (詞們.get(d['跟'], {}).get('型別') in ('人', '一群人'))), None)
    一 = [d for d in 數們 if d is not 幾]
    動們 = 語.取欄(行們, '動')
    if not 幾 or len(一) != 1 or 一[0]['值'] != '1' or (一[0]['跟'] not in 詞們) or (len(動們) != 1) or (詞們[一[0]['跟']]['型別'] in ('時間', '錢', '單位')):
        return None
    if 動們[0]['情形'] in ('沒做', '不能'):
        return None
    if 動們[0]['原形'] not in 字表()['一個管幾個的動作'] and (not (動們[0]['原形'] == 'be' and 動們[0]['情形'] in ('必須', '不知道'))):
        return None
    管, 人 = (詞們[一[0]['跟']], 詞們[幾['跟']])
    修 = min([int(m['位']) for m in 語.取欄(行們, '修') if m['號'] == 管['號']], default=int(管['位']))
    管名 = 句[修:int(管['位'])] + 管['原字']
    新句 = f"One {管名} can accommodate {幾['原字']} {人['原字']}."
    原位 = {4: 修, len(f'One {管名} can accommodate '): int(幾['位']), len(f"One {管名} can accommodate {幾['原字']} "): int(人['位'])}
    for 們 in 夾.怎麼讀(新句) or ():
        for f in 看表.事實們(們):
            文 = {格: (原位.get(p), w) for 格, p, w in 看表.字們(們, f)}
            if f[0] == '率' and ['性質', '上限'] in f and all((文.get(格, (None,))[0] is not None for 格 in ('總', '物', '每'))):
                return [語.行('用', '每一個', f"{每['原字']}@{每['位']}", '交棒'), f'''(率 1 {f[2]} "{管名}" 外 "{人['原字']}" {f[6]} (性質 上限))''', _源('1', '交棒', '裝得下', [(格, 文[格][1], str(文[格][0])) for 格 in ('總', '物', '每')] + [('依', 每['原字'], 每['位']), ('依', 一[0]['原字'], 一[0]['位']), ('依', 動們[0]['原字'], 動們[0]['位'])])]
    return None

def _讀依每(句: str, 行們: list, 每: dict, 夾, 介: str='for') -> list | None:
    import 接基本行
    import 看表
    每位, 每末 = (int(每['位']), int(每['位']) + len(每['原字']))
    數們 = [d for d in 語.取欄(行們, '數') if d['位'].isdigit() and int(d['位']) != 每位 and (d['原字'].lower() not in 查.用處的字('一個'))]
    詞們 = {d['號']: d for d in 語.取欄(行們, '詞')}
    底 = min((d for d in 詞們.values() if int(d['位']) > 每位), key=lambda d: int(d['位']), default=None)
    前 = re.search(f'(?:^| )(?:(?:{介}) )?$', 句[:每位], re.I)
    if not 底 or 底['型別'] in ('時間', '人', '動物') or 底['單複'] != '單' or (not re.fullmatch(' (?:[a-z]+ )?', 句[每末:int(底['位'])])) or (not (句[前.start():每位].strip() or 每['原字'].lower() == 'per')):
        return None
    底名, 底起 = (句[每末 + 1:int(底['位'])] + 底['原字'], 每末 + 1)
    底迄 = int(底['位']) + len(底['原字'])
    裡 = re.match(' of (?P<幾>\\d+|[a-z]+) (?P<物>[a-z]+)', 句[底迄:])
    裡數 = next((d for d in 數們 if 裡 and int(d['位']) == 底迄 + 裡.start('幾')), None)
    if 裡 and (not 裡數):
        return None
    迄 = 底迄 + (裡.end() if 裡 else 0)
    外數 = [d for d in 數們 if d is not 裡數]
    頭 = 前.start() == 0 and (not 句[:前.start()].strip())
    if len(外數) != 1 or 頭 != bool(裡) or (not 頭 and 句[迄:].strip() != '.'):
        return None
    起 = 每位 if 頭 and (not 句[:每位].strip()) else 前.start()
    留 = [i for i in range(len(句)) if not 起 <= i < 迄]
    while 頭 and 留 and (句[留[0]] in ' ,'):
        留 = 留[1:]
    新句 = ''.join((句[i] for i in 留))
    if not 新句[:1].isalpha() or not 新句.endswith('.'):
        return None
    新句 = 新句[0].upper() + 新句[1:]
    新行 = list(接基本行.基本行(新句))
    動們, 新詞 = (語.取欄(新行, '動'), {d['號']: d for d in 語.取欄(新行, '詞')})
    if len(動們) != 1 or (介 != 'for' and 動們[0]['原形'] == 'be') or any((d['哪種'] in ('最少', '最多', '大約') for d in 語.取欄(新行, '用處'))):
        return None
    位 = lambda p: 留[int(p)]
    數 = 外數[0]
    值, 物 = (None, None)
    for 們 in 夾.怎麼讀(新句) or ():
        for f in 看表.事實們(們):
            文 = 看表.原字們(看表.源們(們)[f[1]])
            if not 值 and (對 := next((x[1:] for x in 文 if x[0] in ('值', '每') and 位(x[1]) == int(數['位'])), None)):
                值, 物 = (對, next((x[1:] for x in 文 if x[0] == '物'), None))
    if not (值 and 物):
        d = next((d for d in 語.取欄(新行, '數') if d['跟'] in 新詞 and d['怎麼跟'] == '幾個' and (位(d['位']) == int(數['位']))), None)
        if not d:
            return None
        值, 物 = ((d['位'], d['原字']), (新詞[d['跟']]['位'], 新詞[d['跟']]['原字']))
    if 位(值[0]) != int(數['位']):
        return None
    錢 = '錢' in next((d['型別'] for d in 語.取欄(新行, '詞') if d['位'] == str(物[0])), '') or 句[位(物[0]):].startswith('$')
    if 底['型別'] == '一群人' and (not 裡) and (not 錢):
        return None
    做 = '' if 錢 or 動們[0]['原形'] in ('be', 'have', 'cost') else '·' + 動們[0]['原形']
    主 = next((新詞.get(r['誰']) for r in 語.取欄(新行, '角') if r['角色'] == '主' and r['誰'] in 新詞), None)
    依 = [('依', 主['原字'], str(位(主['位'])))] if 主 and 主['位'] != str(物[0]) else []
    出 = [語.行('用', '每一個', f"{每['原字']}@{每位}", '交棒'), f'''(率 1 沒說 空1 "{底名}" "{物[1]}" {數['值']})''', _源('1', '交棒', '每一個' + 做, [('底', 底名, str(底起)), ('物', 物[1], str(位(物[0]))), ('每', 值[1], str(位(值[0]))), *依], (每['原字'], str(每位))), 語.行('空', '空1', '數', '', '交棒')]
    if 裡:
        出 += [f'''(率 2 沒說 空2 "{底名}" "{裡['物']}" {裡數['值']})''', _源('2', '交棒', '每一個', [('底', 底名, str(底起)), ('物', 裡['物'], str(底迄 + 裡.start('物'))), ('每', 裡數['原字'], 裡數['位'])]), 語.行('空', '空2', '數', '', '交棒')]
    return 出

def _有多長(時: str) -> bool:
    import 單位換算
    return bool(單位換算.單位(時)) or 時 in ('morning', 'afternoon', 'evening', 'night')
_做幾次 = re.compile('(?P<前>(?:\\$ ?)?\\b\\d+(?:\\.\\d+)?(?: [a-z]+){0,3}?) (?:(?P<幾>\\d+|[a-z]+) (?P<單>times)|(?P<兩>twice|thrice))(?=[.,]| and )', re.I)
_借用 = 'days'

def _讀次數(句: str, 夾) -> list | None:
    import 數詞
    們 = list(_做幾次.finditer(句))
    if len(們) != 1 or re.search('(?i)\\btimes\\b', 句[:們[0].start()] + 句[們[0].end():]):
        return None
    m = 們[0]
    幾字 = m['幾'] or str(數詞.次數詞[m['兩'].lower()])
    if not m['兩'] and (not (幾字.isdigit() or 幾字.lower() in 數詞.整數詞())):
        return None
    頭, 尾 = (m.end('前'), m.end())
    新 = f'{句[:頭]} on each of {幾字} {_借用}{句[尾:]}'
    行們 = _讀(新, 夾)
    if not 行們 or 語.取欄(行們, '不懂') or (not any((x.startswith('(做流 ') for x in 行們))):
        return None
    數起, 單起 = (頭 + len(' on each of '), 頭 + len(f' on each of {幾字} '))
    原數, 原單 = (m.start('幾'), m.start('單')) if m['幾'] else (m.start('兩'),) * 2

    def 位(p: int) -> int:
        return p if p < 頭 else 原數 if p < 單起 else 原單 if p < 單起 + len(_借用) else p - (len(新) - len(句))

    def 換文(x):
        if (p := int(x[2])) < 頭 or p >= 單起 + len(_借用):
            return f'(文 {x[1]}@{位(p)} {x[3]})'
        return f'''(文 {x[1]}@{位(p)} "{m['兩'] or (m['幾'] if p < 單起 else m['單'])}")'''
    出 = []
    for 行 in 行們:
        if 行.startswith('(源 '):
            行 = re.sub('\\(文 (\\S+)@(\\d+) ("[^"]*")\\)', 換文, 行)
        elif 行.startswith('('):
            行 = re.sub(f'(?<=[ "]){_借用}(?=[ ")])', m['兩'] or m['單'], 行)
        else:
            行 = re.sub('(each|[^｜@]+)@(\\d+)', lambda x: x[0] if int(x[2]) < 頭 else f'{x[1]}@{位(int(x[2]))}' if int(x[2]) >= 單起 + len(_借用) else f"{m['兩'] or m['幾']}@{原數}", 行)
        出.append(行)
    return 出

def _讀時段(句: str, 行們: list, 每: dict, 夾) -> list | None:
    import 接基本行
    import 看表
    時 = next((d for d in 語.取欄(行們, '詞') if d['型別'] == '時間' and int(d['位']) > int(每['位'])), None)
    if not 時:
        return None
    末 = int(時['位']) + len(時['原字'])
    from 讀者寫行 import 字表
    名起 = min([int(m['位']) for m in 語.取欄(行們, '修') if m['號'] == 時['號'] and m['修'].lower() in 字表()['也是一天的日子']], default=int(時['位']))
    中 = re.fullmatch('(?: of (?:the |his |her |their |its )?(?P<幾>\\d+|[a-z]+))? ', 句[int(每['位']) + len(每['原字']):名起], re.I)
    數 = {d['位']: d for d in 語.取欄(行們, '數')}
    if not 中:
        return None
    頭 = re.search('(?:^|,? )(?:(?:on|in|during|for|over) )?$', 句[:int(每['位'])], re.I).start()
    段們 = [(頭, 末 + (2 if 句[末:末 + 2] == ', ' and (not 頭) else 0))]
    幾, 幾字 = (數.get(str(int(每['位']) + len(每['原字']) + 中.start('幾'))) if 中['幾'] else None, 時['原字'])
    if (長 := next((m for m in re.finditer(',? (?:for|over) (?:the )?(?P<幾>\\d+|[a-z]+) (?P<單>[a-z]+)', 句) if 詞形.幹(m['單']) == 時['原形']), None)):
        if 幾:
            return None
        幾, 幾字 = (數.get(str(長.start('幾'))), 長['單'])
        段們.append(長.span())
    if 中['幾'] and (not 幾):
        return None
    if 頭 and len(段們) > 1 and any((d['原字'][:1].isdigit() and int(k) >= max((b for _, b in 段們)) for k, d in 數.items() if k.isdigit())):
        return None
    if any((d['原字'][:1].isdigit() and 段們[0][1] <= int(k) < (段們[1][0] if len(段們) > 1 and 段們[1][0] > 段們[0][1] else len(句)) for k, d in 數.items() if k.isdigit())) and 頭 and (not len(段們) > 1):
        return None
    留 = [i for i in range(len(句)) if not any((a <= i < b for a, b in 段們))]
    新句 = ''.join((句[i] for i in 留))
    if not 新句[:1].isalpha() or not 新句.endswith('.'):
        return None
    新行 = list(接基本行.基本行((新句 := (新句[0].upper() + 新句[1:]))))
    動們, 詞們 = (語.取欄(新行, '動'), {d['號']: d['原字'] for d in (*語.取欄(新行, '詞'), *語.取欄(新行, '代'))})
    主們 = [詞們.get(r['誰']) or next((x['原字'] for x in 語.取欄(新行, '字') if x['號'] == r['誰']), '') for r in 語.取欄(新行, '角') if r['角色'] == '主']
    交們 = 夾.怎麼讀(新句) if len(動們) == 1 and len(主們) == 1 else None
    if not 交們 or any((語.種類(x) not in ('事實', '用', '空') for 們 in 交們 for x in 們)) or len((空們 := [d for 們 in 交們 for d in 語.取欄(們, '空')])) > 1:
        return None
    動, 位 = (動們[0]['原字'], lambda p: 留[int(p)])
    出, 記過 = ([], False)
    for d in 空們:
        字, _, p = d['原字'].rpartition('@')
        if d['缺'] == '數':
            return None
        出.append(語.行('空', d['代號'], d['缺'], f'{字}@{位(p)}' if p else '', '交棒'))
    代的 = {d['原字'] for d in 語.取欄(新行, '代')}
    主名 = lambda: 空們[0]['代號'] if 主文[1] in 代的 and 空們 and (空們[0]['缺'] in ('人', '誰或什麼')) else f'"{主文[1]}"'
    依, 主文 = ([('依', 時['原字'], 時['位']), ('依', 每['原字'], 每['位'])], None)
    for n, 們 in enumerate(交們, 1):
        源們 = 看表._源們(們)
        for f in 看表.事實們(們):
            文 = 看表._文們(源們[f[1]])
            主文 = next(((位(p), w) for 格, p, w in 文 if 格 in ('主', '來', '去') and w.split()[-1] == 主們[0]), None)
            if not 主文 and 空們 and (f[0] == '移轉') and (主詞 := next((d for d in 語.取欄(新行, '詞') if any((r['角色'] == '主' and r['誰'] == d['號'] for r in 語.取欄(新行, '角')))), None)):
                主文 = (位(主詞['位']), 主詞['原字'])
            值 = next(((位(p), w) for 格, p, w in 文 if 格 == '值'), None)
            if f[0] not in ('做量', '移轉') or any((isinstance(x, list) for x in f)) or (not 主文) or (not 值) or (f[0] == '做量' and re.fullmatch('空\\d+', str(f[5]))):
                return None
            物, 號, 誰 = (str(f[5]), f'{n}{f[1]}', 源們[f[1]][2])
            舊依 = [('依', w, str(位(p))) for 格, p, w in 文 if 格 in ('依', '物')]
            if f[0] == '移轉' and (not any((w == 動 for _, w, _ in 舊依))):
                舊依.insert(0, ('依', 動, str(位(動們[0]['位']))))
            if f[0] == '做量' and 幾 and (not _有多長(時['原形'])):
                出.append(f'''(做量 {號} {f[2]} {主名()} {動} {物} {f[6]} (性質 每個 "{時['原字']}") (性質 共幾個 "{幾['原字']}"))''')
                出.append(_源(號, 誰, '做', [('主', 主文[1], str(主文[0])), ('值', 值[1], str(值[0])), *舊依, *依, ('條', 幾['原字'], 幾['位'])]))
                記過 = True
                continue
            出.append(f"(做率 {號} {f[2]} {主名()} {動} {物.split()[-1]} {時['原字']} {f[6]})")
            from 基本.查 import 字的用處
            from 事實_做量 import 是哪種單位
            回來 = f[0] == '做量' and 是哪種單位(物) == '長' and _有多長(時['原形']) and (每['原字'].lower() == 'per') and any(({'回來', '自己就是回來'} & {*字的用處((詞形.動詞原形(w) or w).lower())} for w in 句.rstrip('.').split()))
            出.append(_源(號, 誰, '走·回程' if 回來 else '做', [('主', 主文[1], str(主文[0])), ('值', 值[1], str(值[0])), *舊依, *依]))
            if f[0] == '移轉':
                引 = lambda x: str(x) if x == '外' or re.fullmatch('空\\d+', str(x)) else f'"{x}"'
                出.append(f'(做流 {號}5 {f[2]} {主名()} {動} "{物}" {引(f[3])} {引(f[4])})')
                出.append(_源(f'{號}5', 誰, '流出' if f[3] in (主文[1], 主名()) else '流進', [('主', 主文[1], str(主文[0])), *((格, w, str(位(p))) for 格, p, w in 文 if 格 in ('物', '來', '去')), 舊依[0]]))
    if not 出:
        return None
    if 幾 and (not 記過):
        出.append(f"(做量 91 沒說 {主名()} {動} {幾字} {幾['值']})")
        出.append(_源('91', '交棒', '做', [('主', 主文[1], str(主文[0])), ('值', 幾['原字'], 幾['位']), ('依', 動, str(位(動們[0]['位']))), ('依', 幾字, str(int(幾['位']) + len(幾['原字']) + 1))]))
    return [語.行('用', '每一個', f"{每['原字']}@{每['位']}", '交棒'), *出]

def _讀中文(句: str, 夾) -> list | None:
    import 接基本行
    from . import 每
    行們 = list(接基本行.基本行(句))
    if not any((d['級'] in ('每', '各') for d in 語.取欄(行們, '字'))):
        return None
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

def _一份(f: list, 文: list, 底的字: set, 有生命: bool):
    找 = lambda *格們: next((x for x in 文 if x[0] in 格們), None)
    在 = lambda 格: any((x[0] == 格 and x[1:] in 底的字 for x in 文))
    底 = next((x for x in 文 if x[1:] in 底的字), None)
    if any((isinstance(x, list) for x in f)):
        return None
    if f[0] == '率' and 在('底'):
        return (底, 找('物'), 找('每') or 找('總'))
    if f[0] == '量' and 在('主') and (not 有生命 or 'x' in f):
        return (底, 找('物'), 找('值'))
    if f[0] == '做量' and 在('主'):
        return (底, next((x for x in 文 if x[0] == '依' and x[2].lower() == str(f[5]).lower()), None), 找('值'))
    if f[0] == '裝載' and 在('處'):
        return (底, 找('物'), 找('值'))
    return None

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
    改掉的空, 記過幾個, 群名 = (set(), False, 原字)
    for n, 們 in enumerate(交們, 1):
        源們 = 看表.源們(們)
        滿的 = {(f[4], str(f[5])) for f in 看表.事實們(們) if f[0] == '裝載'}
        for f in 看表.事實們(們):
            文 = [x for x in 看表.原字們(源們[f[1]]) if x[0] != '依' or 位(x[1]) is not None]
            底的字 = {(p, w) for _, p, w in 文 if w.split()[-1] == 記['名'].split()[-1] and 位(p) is not None and (位(p) + len(w) - len(記['名']) == 底位)}
            全字 = lambda w: w[:-len(記['名'])] + 原字
            if f[0] == '率' and (f[5], str(f[6])) in 滿的 and any((isinstance(x, list) and x[1] == '上限' for x in f)):
                continue
            if (份 := _一份(f, 文, 底的字, 有生命)) and all(份) and all((位(p) is not None for _, p, _ in 份)):
                底文, 物文, 值文 = 份
                if (名 := 跟著的.get(位(值文[1]))) and 名 != 物文[2].partition(' of ')[0].split()[-1]:
                    return None
                號, 群名 = (f'{n}{f[1]}', 全字(底文[2]))
                值 = f[3] if 值文[0] == '總' else f[-1]
                改掉的空 |= {x for x in f if re.fullmatch('空\\d+', str(x)) and x != 值}
                出.append(f'(率 {號} {f[2]} 空{號} "{全字(底文[2])}" "{物文[2]}" {值})')
                出.append(_源(號, 源們[f[1]][2], '每一個', [('底', 全字(底文[2]), str(位(底文[1]))), *((格, *搬(f'{w}@{p}').rpartition('@')[::2]) for 格, p, w in (('物', *物文[1:]), ('每', *值文[1:])))], (每字, 每位), 幾))
                出.append(語.行('空', f'空{號}', '數', '', 源們[f[1]][2]))
                continue
            if f[0] == '率' and f[4] == '外' and any((isinstance(x, list) and x[1] == '上限' for x in f)) and (總文 := next((x for x in 文 if x[0] == '總' and x[1:] in 底的字), None)):
                號, 群名 = (f'{n}{f[1]}', 全字(總文[2]))
                出.append(f'(率 {號} {f[2]} "{群名}" 外 "{f[5]}" {f[6]} (性質 上限))')
                出.append(_源(號, 源們[f[1]][2], 源們[f[1]][4], [('總', 群名, str(位(總文[1]))), *((格, *搬(f'{w}@{p}').rpartition('@')[::2]) for 格, p, w in 文 if 格 in ('物', '每'))], (每字, 每位), 幾))
                continue
            if f[0] == '移轉' and any((x[0] == '物' and x[1:] in 底的字 for x in 文)):
                if any((isinstance(x, list) for x in f)):
                    return None
                if not 幾 and any((g[0] == '率' and any((x[0] == '底' and x[1:] in 底的字 for x in 看表.原字們(源們[g[1]]))) for g in 看表.事實們(們))):
                    改掉的空 |= {x for x in f if re.fullmatch('空\\d+', str(x))}
                    continue
                if not 幾:
                    return None
                號 = f'{n}{f[1]}'
                引 = lambda x: str(x) if x == '外' else f'"{x}"'
                if any((位(p) is None for 格, p, _ in 文 if 格 != '值')):
                    return None
                改掉的空 |= {x for x in f if re.fullmatch('空\\d+', str(x))}
                物 = next((x[2] for x in 文 if x[0] == '物'))
                出.append(f'''(移轉 {號} {f[2]} {引(f[3])} {引(f[4])} "{全字(物)}" {幾['值']})''')
                出.append(_源(號, 源們[f[1]][2], 源們[f[1]][4], [*((格, 全字(w), str(位(p))) if 格 == '物' else (格, *搬(f'{w}@{p}').rpartition('@')[::2]) for 格, p, w in 文 if 格 != '值'), ('值', 幾['原字'], 幾['位'])]))
                記過幾個 = True
                continue
            if f[0] == '比較' and (not 有生命) and (not 幾) and (not [x for x in f if isinstance(x, list)]) and all((位(p) is not None for _, p, _ in 文)) and any((格 == '甲' and 位(p) <= 底位 < 位(p) + len(w) for 格, p, w in 文)):
                號 = f'{n}{f[1]}'
                新文 = [(格, *搬(f'{w}@{p}').rpartition('@')[::2]) for 格, p, w in 文]
                引 = lambda x: f'"{x}"' if not re.fullmatch('-?[\\d./]+|外|全部|x|空\\d+|倍|差', str(x)) else str(x)
                出.append(f"({' '.join([f[0], 號, f[2], *(引(x) for x in f[3:])])})")
                出.append(_源(號, 源們[f[1]][2], 源們[f[1]][4], 新文, (每字, 每位)))
                continue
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
                return None
            if 有底 and (n - 1, f[1]) not in 有底:
                出.append(f"({' '.join([f[0], 號, f[2], *(引(x) for x in f[3:])])}{裡層})")
                出.append(_源(號, 源們[f[1]][2], 源們[f[1]][4], 新文))
            else:
                出.append(f'''({' '.join([f[0], 號, f[2], *(引(x) for x in f[3:])])}{裡層} (性質 每個 "{原字}"){共(幾)})''')
                出.append(_源(號, 源們[f[1]][2], 源們[f[1]][4], [*新文, ('每個', 原字, str(底位)), *_做了的(記)], (每字, 每位), 幾))
        for r in 們:
            if 語.種類(r) in ('空', '用'):
                d = 語.拆(r)[1]
                if d.get('代號') in 改掉的空:
                    continue
                if d['原字']:
                    if (新 := 搬(d['原字'])) is None:
                        if 語.種類(r) == '空':
                            return None
                        continue
                    r = 語.改(r, 原字=新)
                出.append(r)
    if not any((語.種類(x) == '事實' for x in 出)):
        return None
    if 幾 and (not 記過幾個) and any((x.startswith('(率') for x in 出)):
        出 += [f'''(量 90 沒說 空90 "{群名}" {幾['值']})''', f'''(源 90 交棒 本句 持有 _ (文 物@{底位 - len(群名) + len(原字)} "{群名}") (文 值@{幾['位']} "{幾['原字']}"))''', 語.行('空', '空90', '人', '', '交棒')]
    return [語.行('用', '每一個', f'{每字}@{每位}', '交棒'), *出]

def _做了的(記: dict) -> list:
    動 = {d['號']: d for d in 語.取欄(記['原'], '動')}
    們 = [動[r['號']] for r in 語.取欄(記['原'], '角') if r['誰'] == 記['底'] and r['號'] in 動 and (r['依據'] == '前面那個名詞') and (r['角色'] == '受')]
    return [('做了的', d['原字'], d['位']) for d in 們[:1]]

def _做了幾個(f: list, 底: str, 看) -> tuple | None:
    import 詞形
    from 事實種類 import 分不清, 性質, 是性質
    from 讀者寫行 import 數們
    動 = next((w for 格, _, w in 看.文們(f) if 格 == '做了的'), '')
    if not 動:
        return None
    原 = lambda w: 詞形.動詞原形(str(w).lower().split('·')[0].split()[0]) or str(w).lower().split('·')[0].split()[0]
    幹 = lambda w: 詞形.幹(str(w).lower().split('·')[-1]) or str(w).lower().split('·')[-1]
    名, 出 = (幹(看.叫(底).split()[-1]), [])
    全 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '量' and g[4] == 底 and str(g[5]).isdigit()]

    def 扣(n, g):
        if len(全) != 1 or int(全[0][5]) < int(n):
            raise 分不清(f'沒 {動} 的有 {n} 個，從哪裡扣沒說清楚')
        出.append((str(int(全[0][5]) - int(n)), g[1]))
    for g in (看.換(g, 看.帳.填) for g in 看.帳.事實 if g[1] != f[1]):
        if g[0] == '移轉' and g[5] == 底 and str(g[6]).isdigit() and 看.動詞(g) and (原(看.動詞(g)) == 原(動)):
            出.append((str(g[6]), g[1]))
        elif g[0] == '份' and g[4] == 底 and (原(g[5]) == 原(動)):
            if not str(g[6]).isdigit():
                raise 分不清(f'{動} 的有幾個，還不會從幾成算')
            扣(g[6], g) if any((是性質(x) and x[1] == '非' for x in g)) else 出.append((str(g[6]), g[1]))
        elif g[0] == '做量' and 原(g[4]) == 原(動) and (幹(g[5]) == 名) and str(g[6]).isdigit():
            出.append((str(g[6]), g[1]))
        elif g[0] == '做' and '沒發生' in 性質(g) and (原(g[4]) == 原(動)) and (g[5] in (底, '無') or 幹(g[5]) == 名):
            幾 = next(iter(數們(str(性質(g).get('沒做的', '')).strip('"'))), None)
            if 幾 is None:
                raise 分不清(f'沒 {動} 的有幾個，沒讀到')
            扣(幾.值, g)
    做們 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1] in {從 for _, 從 in 出}]
    if len(出) > 1 and len(做們) == len(出) and all((g[0] in ('移轉', '做量') for g in 做們)) and (len({g[0] for g in 做們}) == 1) and (len({tuple(g[3:5]) for g in 做們}) == 1):
        return (str(sum((int(幾) for 幾, _ in 出))), 出[0][1])
    if len(出) > 1:
        raise 分不清(f'{動} 了幾個，說了不只一次')
    return 出[0] if 出 else None

def 各做了幾個(底: str, 表: list, 看) -> list:
    import 詞形
    幹 = lambda w: 詞形.幹(w.lower().split()[-1]) or w.lower().split()[-1]
    整 = lambda v: bool(re.fullmatch('\\d+(?:\\.\\d+)?', str(v)))
    名 = 幹(看.叫(底))
    碰 = [g for g in 表 if g[0] in ('移轉', '取分') and g[5] == 底 or (g[0] == '做量' and 幹(str(g[5])) == 名)]
    出 = [(g[3], str(g[6]), g[1]) if g[0] == '做量' else (g[4], str(g[6]), g[1]) for g in 碰 if 整(g[6]) and (g[0] == '做量' or (g[0] == '移轉' and g[3] == '外' != g[4]))]
    if len(出) != len(碰):
        return []
    合 = {}
    for 誰, 幾, 從 in 出:
        合[誰] = (str(F(合[誰][0]) + F(幾)), 合[誰][1]) if 誰 in 合 else (幾, 從)
    return [(誰, *x) for 誰, x in 合.items()]

def 共(幾) -> str:
    return f''' (性質 共幾個 "{幾['原字']}")''' if 幾 else ''

def _源(號, 誰, 角色, 文, 每字=(), 幾=None) -> str:
    們 = [*文, *([('依', *map(str, 每字))] if 每字 else []), *([('條', 幾['原字'], 幾['位'])] if 幾 else [])]
    return f'(源 {號} {誰} 本句 {角色} _ ' + ' '.join((f'(文 {格}@{p} "{w}")' for 格, w, p in 們)) + ')'
_問幾樣多少錢 = re.compile('(?i)^how (?:much|many dollars) (?P<助>do|does|did|will|would) (?P<誰>[a-z ,]+?) cost(?P<尾> [a-z ]+)?\\?$|^what (?:is|was) (?:the|their) (?:total|combined) (?:cost|price)(?: of (?P<誰二>[a-z ,]+?))?\\?$')

def 那幾樣(問句: str, 前句們: list) -> str:
    import 接基本行
    from 讀者寫行 import 字表
    if not (m := _問幾樣多少錢.match(問句.strip())):
        return 問句
    from .附加費 import 少付的名目
    們, 名目, 折過 = ([], {*少付的名目(), 'price'}, False)
    for 句 in 前句們:
        行 = 接基本行.基本行(句)
        詞, 角們 = ({d['號']: d for d in 語.取欄(行, '詞')}, 語.取欄(行, '角'))
        for 動 in 語.取欄(行, '動'):
            主 = [詞.get(r['誰']) for r in 角們 if r['號'] == 動['號'] and r['角色'] == '主']
            錢 = [r for r in 角們 if r['號'] == 動['號'] and r['角色'] in ('受', '量') and (詞.get(r['誰'], {}).get('型別') == '錢')]
            跟誰比 = any((r['號'] == 動['號'] and r['角色'] == '比' for r in 角們))
            if 動['原形'] != 'cost' and [d['乘'] for d in 語.取欄(行, '數') if d['值'] != '1'] == ['*'] and (len({d['原字'].lower() for d in 詞.values()} - 名目 & {x.split()[-1].lower() for x in 們}) == 1 == len({d['原字'].lower() for d in 詞.values()} - 名目)):
                折過 = True
                continue
            if 動['原形'] != 'cost' or 動['情形'] != '發生' or len(主) != 1 or (not 主[0]) or (主[0]['單複'] != '單') or (len(錢) != 1 and (not 跟誰比)) or any((n['跟'] == 主[0]['號'] and n['值'] != '1' for n in 語.取欄(行, '數'))):
                return 問句
            們.append(' '.join([*(d['修'] for d in 語.取欄(行, '修') if d['號'] == 主[0]['號'] and d['修'].lower() not in 查.用處的字('指前面那個') | 查.用處的字('一個')), 主[0]['原字']]))
    if 折過 and {*re.findall('[a-z]+', (m['尾'] or '').lower())} & {'before', *查.用處的字('一開始')}:
        return 問句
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

def 說清楚在哪斷(題: str) -> str:
    from .行成事實_共用 import 哪天的字
    題 = re.sub('(?:(?<=^)|(?<=[.!?] ))([A-Z][a-z]+) (?=\\d)', lambda m: f'{m[1]}, ' if m[1].lower() in 哪天的字() else m[0], 題)
    return re.sub('(?P<前>\\b(?:gave|gives|sent|sends|handed|bought|buys) (?:him|her|them)? ?\\d+ (?:[a-z]+ )?[a-z]+), which (?P<他>he|she|they) (?:added|adds|put|puts) (?:to|in|into) (?:his|her|their) [a-z]+(?=\\.)', lambda m: m['前'], 題)

def 問法同一種(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    新身 = [re.sub('(?<=\\d) (?P<物>[a-z]+) (?P<時>the (?:first|second|third|fourth|next|following) (?:week|day|month|year|hour|round|night|season))(?=[.,]| and )', ' \\g<物> in \\g<時>', x) for x in 身]
    新問 = re.sub(' at the end of (?=(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day\\?$)', ' after ', 問)
    新問 = re.sub(' (were|are) in stock (?:at the (?:beginning|start)|at first|originally|initially)\\?$', ' \\1 there at first?', 新問)
    全 = ' '.join(身)
    if (m := re.search('^(?P<頭>How many [a-z]+) from (?:his|her|their|the) [a-z]+ (?=did |does |do )', 新問)) and (not re.search('\\bfrom\\b', 全)) and (__import__('單位換算').單位(m['頭'].split()[-1]) is None):
        新問 = m['頭'] + ' ' + 新問[m.end():]
    if (多的 := re.search('(?i)\\bhow many extras (?:did|does|do|are|were) [^?]*\\?$', 新問)) and len((物 := {x.lower() for x in re.findall('(?<=\\d )([a-z]+s)\\b', 全)})) == 1:
        新問 = 新問[:多的.start()] + 多的[0][:8] + f' {next(iter(物))} are left?'
    if (m := (re.fullmatch('How many (?P<物>[a-z]+) (?P<哪>(?:in|on|at|inside) the [^?]+) are there\\?', 新問) or re.fullmatch('Count the (?P<物>[a-z]+) (?P<哪>(?:in|on|at|inside) the [^?.]+)\\.', 新問))):
        新問 = f"How many {m['物']} are {m['哪']}?"
    if any((re.search('\\baway free\\b', x) for x in [*新身, 新問])):
        新身, 新問 = ([re.sub('\\baway free\\b', 'away', x) for x in 新身], re.sub('\\baway free\\b', 'away', 新問))
    出 = []
    for x in 新身:
        if (m := re.fullmatch('(?P<前>(?:Later|Then|Today), )?(?P<誰>[A-Z][a-z]+) (?P<收>(?:receives|received|buys|bought|gets|got|finds|found) \\d+ [a-z]+) and (?:adds|added) them to (?:his|her|their) original (?P<原>\\d+ [a-z]+)\\.', x)):
            出 += [*([f"{m['誰']} had {m['原']}."] if not any((re.search(f"\\b{m['原']}\\b", y) for y in 出)) else []), f"{m['誰']} {m['收']}."]
        else:
            出.append(x)
    新身 = 出
    return ' '.join([*新身, 新問]) if (新身, 新問) != (身, 問) else 題

def 中午前後(題: str) -> str:
    if re.search("(?i)\\b(?:mornings?|afternoons?|midnight|a\\.?m|p\\.?m|o'clock)\\b", 題) or re.search('(?i)\\b(?:hours?|minutes?|just|right|shortly|soon|until|from) (?:before|after) noon\\b', 題):
        return 題
    return re.sub('\\b(before|after) noon\\b', lambda m: 'in the morning' if m[1] == 'before' else 'in the afternoon', 題)

def _點名的那幾天(問句: str, 問: list, 前句們: list) -> str:
    import 接基本行
    詞們, 動們 = ({d['號']: d for d in 語.取欄(問, '詞')}, {d['號']: d for d in 語.取欄(問, '動')})
    日 = [(詞們[r['誰']], r) for r in 語.取欄(問, '角') if r['角色'] == '時' and r['誰'] in 詞們 and (詞們[r['誰']]['型別'] == '時間') and (r['號'] in 動們) and r['依據']]
    if len(日) < 2 or len({(r['號'], r['依據']) for _, r in 日}) != 1 or any((n['值'] != 'x' for n in 語.取欄(問, '數'))) or any((r['角色'] in ('比', '每') for r in 語.取欄(問, '角'))):
        return 問句
    日 = sorted(日, key=lambda x: int(x[0]['位']))
    起 = 問句.lower().rfind(f" {日[0][1]['依據']} ", 0, int(日[0][0]['位']))
    尾 = 問句[int(日[-1][0]['位']) + len(日[-1][0]['原字']):].strip(' ?')
    合 = {d['原字'] for d in 語.取欄(問, '字') for r in 語.取欄(問, '角') if r['角色'] == '共' and r['誰'] == d['號']} | {d['原字'] for d in 語.取欄(問, '用處') if d['哪種'] == '合起來'}
    if 起 < 0 or (尾 and 尾.removeprefix('in ') not in 合 and (尾 not in 合)):
        return 問句
    動, 說過 = (動們[日[0][1]['號']]['原形'], [])
    for 句 in 前句們:
        行 = 接基本行.基本行(句)
        詞 = {d['號']: d for d in 語.取欄(行, '詞')}
        if any((d['哪種'] == '每一個' for d in 語.取欄(行, '用處'))):
            return 問句
        for 事 in (d['號'] for d in 語.取欄(行, '動') if d['原形'] == 動):
            說過.append(tuple((詞[r['誰']]['原字'] for r in 語.取欄(行, '角') if r['號'] == 事 and r['角色'] == '時' and (r['誰'] in 詞))))
    return f'{問句[:起]} in all?' if sorted(說過) == sorted(((d['原字'],) for d, _ in 日)) else 問句

def 那幾次(問句: str, 前句們: list) -> str:
    import 接基本行
    from 讀者寫行 import 字表
    from .比較 import 哪一次
    問 = 接基本行.基本行(問句)
    詞們, 動們 = ({d['號']: d for d in 語.取欄(問, '詞')}, {d['號']: d for d in 語.取欄(問, '動')})
    指 = [(n, 詞們[n['跟']], r) for n in 語.取欄(問, '數') if n['值'] in ('both', *map(str, range(2, 13))) and n['怎麼跟'] == '幾個' and (n['跟'] in 詞們) for r in 語.取欄(問, '角') if r['誰'] == n['跟'] and r['角色'] in ('時', '久', '處') and (r['號'] in 動們) and r['依據'] and (r['角色'] != '處' or 詞們[n['跟']]['型別'] != '地方')]
    指 = 指 if len({(n['位'], r['依據']) for n, _, r in 指}) != 1 else 指[:1]
    if len(指) != 1:
        return _點名的那幾天(問句, 問, 前句們)
    數, 時, 角 = 指[0]
    起, 迄 = (問句.lower().rfind(f" {角['依據']} ", 0, int(數['位'])), int(時['位']) + len(時['原字']))
    中, 尾 = (問句[起 + len(角['依據']) + 2:int(數['位'])].strip().lower(), 問句[迄:].strip(' ?'))
    合 = {d['原字'] for d in 語.取欄(問, '用處') if d['哪種'] == '合起來'} | {d['原字'] for d in 語.取欄(問, '字') for r in 語.取欄(問, '角') if r['角色'] == '共' and r['誰'] == d['號']}
    if 起 < 0 or 中 not in ({''} if 數['值'] == 'both' else 查.用處的字('指前面那個') | {'all ' + w for w in 查.用處的字('指前面那個')}) or (尾 and 尾.removeprefix('in ') not in 合 and (尾 not in 合)):
        return 問句
    單, 動 = (時['原形'].lower(), 動們[角['號']]['原形'])
    那種 = {'day': {w for 們 in 字表()['先後的日子'] if {'monday', 'today'} & {*們} for w in 們}, 'month': {*字表()['先後的月份']}}.get(單)
    次們: dict = {}
    前行 = [接基本行.基本行(句) for 句 in 前句們]
    if 那種:
        講日子的 = {d['原形'] for 行 in 前行 for d in 語.取欄(行, '動') for r in 語.取欄(行, '角') if r['號'] == d['號'] and r['角色'] == '時' and any((w['號'] == r['誰'] and w['原字'].lower() in 那種 for w in 語.取欄(行, '詞')))}
        動 = 動 if 動 in 講日子的 or len(講日子的) != 1 else next(iter(講日子的))
    for 行 in 前行:
        詞, 事們 = ({d['號']: d for d in 語.取欄(行, '詞')}, [d['號'] for d in 語.取欄(行, '動') if d['原形'] == 動])
        if 事們 and any((d['哪種'] == '每一個' for d in 語.取欄(行, '用處'))):
            return 問句
        角們, 修們 = (語.取欄(行, '角'), 語.取欄(行, '修'))
        for 事 in 事們:
            主 = next((詞[r['誰']]['原字'] if r['誰'] in 詞 else '' for r in 角們 if r['號'] == 事 and r['角色'] == '主'), '')
            們 = [詞[r['誰']] for r in 角們 if r['號'] == 事 and r['角色'] in ('時', '處' if not 那種 and 角['角色'] == '處' else '時') and (r['誰'] in 詞)]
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

def 比另一天(問句: str, 前句們: list) -> str:
    import 接基本行
    from 讀者寫行 import 字表
    from .比較 import 哪一次

    def 日們(句: str) -> set:
        行 = 接基本行.基本行(句)
        詞, 修 = ({d['號']: d for k in ('詞', '字') for d in 語.取欄(行, k)}, 語.取欄(行, '修'))
        叫 = {(r['依據'], ' '.join([*(m['修'] for m in 修 if m['號'] == r['誰']), 詞[r['誰']]['原字']]), 詞[r['誰']]['原字'].lower()) for r in 語.取欄(行, '角') if r['角色'] == '時' and r['誰'] in 詞}
        return {(依, 名) for 依, 名, 字 in 叫 if 字 in 字表()['哪天的字'] or 哪一次(名.lower())}
    問 = 接基本行.基本行(問句)
    if not any(('差多少' in x for x in 問 if 語.種類(x) == '問')) or any((r['角色'] == '比' for r in 語.取欄(問, '角'))):
        return 問句
    問的, 說的 = (日們(問句), set().union(*map(日們, 前句們)))
    別 = 說的 - 問的
    return f"{問句.rstrip('?')} than {' '.join(*別).strip()}?" if len(問的) == len(別) == 1 and 問的 <= 說的 else 問句

def 做多久(問句: str, 前句們: list) -> str:
    import 接基本行
    from 讀者寫行 import 字表
    if 接基本行.是中文(問句) or not any((d['哪種'] == '每一個' for 句 in 前句們 if not 接基本行.是中文(句) for d in 語.取欄(接基本行.基本行(句), '用處'))):
        return 問句
    行們 = 接基本行.基本行(問句)
    時們 = {d['號']: d for d in 語.取欄(行們, '詞') if d['型別'] == '時間'}
    for r in 語.取欄(行們, '角'):
        幾 = next((n for n in 語.取欄(行們, '數') if n['跟'] == r['誰'] and n['值'].isdigit()), None)
        if r['角色'] != '時' or r['誰'] not in 時們 or (not 幾) or ('這段時間' not in 查.字的用處(r['依據'].lower())):
            continue
        修們 = {m['修'].lower() for m in 語.取欄(行們, '修') if m['號'] == r['誰']}
        接著, 起 = ({w for w in 修們 if '接著那段' in 查.字的用處(w)}, 問句.lower().rfind(f" {r['依據'].lower()} ", 0, int(幾['位'])))
        中 = {*問句[起 + len(r['依據']) + 2:int(幾['位'])].lower().split()} if 起 >= 0 else {''}
        if 修們 - 接著 - {*字表()['也是一天的日子']} or 中 - 接著 - 查.用處的字('指前面那個') or (中 and (not 接著)):
            continue
        時 = 時們[r['誰']]
        return f"{問句[:起]} in {幾['原字']} {時['原字']}{問句[int(時['位']) + len(時['原字']):]}"
    return 問句

def 那幾個(問句: str, 前句們: list) -> str:
    from 事實種類 import 分不清, 題目沒說
    import 接基本行
    行們 = 接基本行.基本行(問句)
    詞們 = {d['號']: d for d in 語.取欄(行們, '詞') if d['型別'] in ('人', '一群人', '動物', '容器', '地方', '車')}
    指們 = {d['號']: int(d['位']) for 種, 格, 說 in (('提到', '怎麼', ('前面的',)), ('修', '修', ('these', 'those', '這', '那'))) for d in 語.取欄(行們, 種) if d[格] in 說 and d['位'].isdigit()}
    全們 = [int(d['位']) for d in 語.取欄(行們, '用處') if d['哪種'] == '全部']
    指們.update({n['跟']: p for n in 語.取欄(行們, '數') for p in 全們 if n['值'].isdigit() and 問句[p:int(n['位'])].lower().split() == ['all'] and (not 接基本行.是中文(問句))})
    for n in 語.取欄(行們, '數'):
        if n['值'] == 'x' or n['怎麼跟'] != '幾個' or n['跟'] not in 詞們 or (指們.get(n['跟'], 9999) >= int(n['位'])):
            continue
        原形, 說過, 一個個, 有名 = (詞們[n['跟']]['原形'], [], 0, set())
        for 第, 句 in enumerate(前句們):
            前 = 接基本行.基本行(句)
            同 = {d['號'] for d in 語.取欄(前, '詞') if d['原形'] == 原形}
            每們 = {d['位'] for d in 語.取欄(前, '用處') if d['哪種'] == '每一個'} | {d['位'] for d in 語.取欄(前, '字') if d['級'] in ('每', '各')}
            數們 = {d['跟']: d['值'] for d in 語.取欄(前, '數') if d['跟'] in 同 and d['位'] not in 每們}
            再叫 = {d['號'] for d in 語.取欄(前, '提到') if d['怎麼'] == '前面的'}
            說過 += [v for h, v in 數們.items() if not (h in 再叫 and v in 說過)]
            單 = {d['號'] for d in 語.取欄(前, '詞') if d['單複'] == '單'}
            修們 = {}
            for m in 語.取欄(前, '修'):
                修們.setdefault(m['號'], []).append(m['修'].lower())
            有名 |= {tuple(修們.get(d['號'], ())) if d['怎麼'] in ('第幾個', '前面的') or 修們.get(d['號'], ['another']) != ['another'] else (第, d['號']) for d in 語.取欄(前, '提到') if d['號'] in 同 & 單 and (d['怎麼'] in ('新的', '另外') or 修們.get(d['號']))}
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
        if not 全是一個個 and all((v == '1' for v in 說過)) and (len(有名) > 1) and (str(len(有名)) == 幾) and (not 接基本行.是中文(問句)) and any((r['誰'] == n['跟'] and r['角色'] == '主' and (r['依據'] == '主詞') for r in 語.取欄(行們, '角'))):
            from 讀者寫行 import 字表
            return 問句[:指們[n['跟']]] + 字表()['那一群人的代名詞'][0] + 問句[int(詞們[n['跟']]['位']) + len(詞們[n['跟']]['原字']):]
        if len(說過) > 1 and (not 全是一個個) and all((v.isdigit() for v in 說過)) and (str(sum(map(int, 說過))) == 幾):
            在那 = any((r['誰'] == n['跟'] and r['依據'] == '在那裡' for r in 語.取欄(行們, '角')))
            頭 = 問句[:指們[n['跟']]].rstrip().rsplit(' ', 1)[0]
            return f"{頭}{('' if 頭.endswith(' there') else ' there')} in all?" if 在那 and (not 問句[int(詞們[n['跟']]['位']) + len(詞們[n['跟']]['原字']):].strip(' ?')) else 問句
        if len(說過) == 1 and 說過[0].isdigit() and (說過 != [幾]) and (指們[n['跟']] in 全們) and (詞們[n['跟']]['型別'] not in ('人', '一群人')):
            import 形狀的邊
            if not (原形 == 'side' and any((形狀的邊.讀(s) for s in 前句們))):
                raise 分不清(題目沒說(f"前面只說了 {說過[0]} 個 {原形}，問的是 {n['原字']} 個，多出來的裡面有幾個沒說"))
        if 說過 == [幾] or 全是一個個:
            指 = 指們[n['跟']]
            return 問句[:指] + ('' if 接基本行.是中文(問句) else 'the ') + 問句[int(詞們[n['跟']]['位']):]
    return 問句

def _一層裡有幾個(底: str, 表: list) -> tuple:
    積, 走過, 憑 = (1, set(), '')
    while not isinstance(底, list) and 底 not in 走過:
        走過.add(底)
        動 = [g for g in 表 if g[0] in ('移轉', '取分') and str(g[5]) == 底]
        率 = [g for g in 表 if g[0] == '率' and g[5] == 底]
        有 = [g for g in 表 if g[0] == '量' and g[4] == 底 and (not (率 and str(g[5]) == str(率[0][3])))]
        if 動 or len(有) > 1 or len(率) > 1 or (not (有 or 率)):
            return ()
        值 = str(有[0][5] if 有 else 率[0][6])
        if not 值.isdigit():
            return ()
        積, 憑 = (積 * int(值), (有 or 率)[0][1])
        if 有:
            return (str(積), 憑) if len(走過) > 1 else ()
        if len(率[0]) > 7 and str(率[0][4]).isdigit():
            return (str(積 * int(率[0][4])), 率[0][1])
        底 = 率[0][7] if len(率[0]) > 7 else 率[0][4]
    return ()

def _後來只說一個(f: list, 底: str, 看) -> bool:
    from 基本.查 import 字的用處
    幹 = 詞形.單(看.叫(底).lower().split()[-1])
    動的 = [字.lower() for g in 看.帳.事實 if g[1] != f[1] and g[0] in ('移轉', '取分') and (底 in 看.換(g, 看.帳.填)[3:5]) for 格, _, 字 in 看.文們(g) if 格 in ('主', '去', '來') and 詞形.單(字.lower().split()[-1]) == 幹]
    if not 動的 or any((字.split()[-1] != 幹 for 字 in 動的)):
        return False
    問 = next((d['原問句'].lower() for d in 語.取欄(看.帳.行們, '問法')), '')
    return bool(re.search(f'\\b(?:she|he|(?:that|this|the|one) {re.escape(幹)})\\b', 問)) and (not any((字的用處(w) & {'另外的'} for g in 看.帳.事實 for _, _, w in 看.文們(g))))

def _一人做的一筆(f: list, 底: str, 做的們: list, 表: list, 還有: list, 看) -> list:
    from 事實種類 import 是性質
    import 文法部件
    格, 出 = ([x for x in f[3:] if not 是性質(x)], [])
    種 = 文法部件.動型(看.原形(看.動詞(f)) or 看.動詞(f))[0]
    裝著 = any((g[0] == '率' and g[4] == 底 and 看.同類(格[2], [g[5]]) for g in 表))
    是東西 = 看.提過[底].類 not in ('人', '動物')
    另一頭 = next((x for x in 格[:2] if x not in (底, '外')), '')
    for i, (誰, 幾, 從) in enumerate(做的們):
        來, 去 = 格[:2]
        if 是東西 and 底 in (來, 去):
            來, 去 = (誰, '外' if 去 == 底 else 去) if (來 == 底) == (裝著 or 種 == '用掉') and 來 == 底 else (來 if 來 != 底 else '外', 去 if 去 not in (底, '外') else 誰)
        尾, 總 = (str(i or ''), f"裡每{f[1][1:].replace('.', '0')}{i or ''}")
        率 = ['率', f'{f[1]}每{尾}', f[2], 總, 幾, 格[2], 格[3], 底, 從]
        新 = ['移轉', f'{f[1]}共{尾}', f[2], 來, 去, 格[2], 總, *還有]
        看.抄來源(f, 率, '每一個')
        看.抄來源(f, 新, 看.角色(f))
        出 += [率, 新]
    return 出

def 原來哪句(f: list, 看) -> str:
    號 = f[1][1:].split('.')[0]
    return next((d['原句'] for d in 語.取欄(看.帳.行們, '拆') if d['號'] == 號), 號)

def 同一句說的(f: list, 有們: list, 看) -> list:
    同 = [g for g in 有們 if 原來哪句(g, 看) == 原來哪句(f, 看)]
    幾 = [str(g[5]) for g in 有們 if g[0] == '量']
    if len(同) != 1 or len(幾) != len(有們) or (not all((x.isdigit() for x in 幾))) or (int(同[0][5]) != min(map(int, 幾))):
        return []
    return 同

def _走了以後幾個(f: list, 有們: list, 動們: list) -> tuple:
    if len(有們) != 1 or not 動們 or any((g[0] != '移轉' or not str(g[6]).isdigit() for g in 動們)) or (not str(有們[0][5]).isdigit()):
        return ()
    那裡, 刻, 句 = (有們[0][3], lambda g: int(re.sub('\\D', '', g[2]) or 0), lambda g: int(g[1][1:].split('.')[0]))
    if any(((g[3] == 那裡) == (g[4] == 那裡) or 刻(g) < 刻(有們[0]) for g in 動們)):
        return ()
    幾 = int(有們[0][5]) + sum((int(g[6]) * (1 if g[4] == 那裡 else -1) for g in 動們 if (刻(g), 句(g)) < (刻(f), 句(f))))
    return (str(幾), 有們[0][1]) if 幾 > 0 else ()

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
    有們 = not 動們 and len(有們) > 1 and 同一句說的(f, 有們, 看) or 有們
    if '共幾個' in 質:
        d = next(iter(數們(質['共幾個'])), None)
        幾, 從 = (d and d.值, '')
        if not 幾 or any((str(g[5]) != str(幾) and (not (str(g[5]).isdigit() and str(幾).isdigit() and (int(g[5]) > int(幾)))) for g in 有們)):
            raise 分不清(f'{看.叫(底)} 有幾個，兩次說的不一樣')
    elif (做了 := _做了幾個(f, 底, 看)):
        幾, 從 = 做了
    elif not 有們 and f[0] == '移轉' and (做的們 := 各做了幾個(底, 表, 看)):
        return _一人做的一筆(f, 底, 做的們, 表, 還有, 看)
    elif (現在 := _走了以後幾個(f, 有們, 動們)):
        幾, 從 = 現在
    elif len({str(g[5]) for g in 有們}) > 1 or 動們:
        raise 分不清(f'{看.叫(底)} 有幾個，前後變過，每個指的是哪幾個沒說')
    else:
        幾, 從 = (有們[0][5], 有們[0][1]) if 有們 else (f"未{f[1][1:].replace('.', '0')}", '')
        說過 = {d.值 for g in 看.帳.事實 if g[1] != f[1] and '共幾個' in (別 := 性質(g)) and (幹(別.get('每個') or '.') == 幹(質['每個'])) for d in 數們(別['共幾個'])[:1]}
        if not 有們 and len(說過) == 1:
            幾 = next(iter(說過))
        elif not 有們 and (not 說過) and (乘 := _一層裡有幾個(底, 表)):
            幾, 從 = 乘
    if f[0] == '量' and _後來只說一個(f, 底, 看):
        return [['量', *f[1:6], *還有]]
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
