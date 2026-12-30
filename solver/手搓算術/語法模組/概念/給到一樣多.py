# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
from . import 一樣多 as 舊

@lru_cache(1)
def _表() -> dict:
    d = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
    共用 = json.loads(Path(舊.__file__).with_suffix('.json').read_text(encoding='utf-8'))['代']

    def 攤(式: str) -> str:
        for _ in range(3):
            for 名, 值 in (*d['代'].items(), *共用.items()):
                式 = 式.replace(名, 值)
        return 式
    return {'齊': [re.compile(f"(?P<前>.+?),? {d['接']} {攤(x)}(?: again)?[.?]") for x in d['齊']] + [re.compile(f"(?P<前>.+?),? {攤(d['弄成'])}[.?]")], '齊於': re.compile(f"(?P<前>.+?),? {d['接']} {攤(d['齊於'])}[.?]"), '看': re.compile(d['看'])}

def 結尾一樣多(句: str) -> str:
    return next((m['前'].rstrip(' ,') for 式 in _表()['齊'] if (m := 式.fullmatch(句.replace('?', '.')))), '')

def _讀(句: str) -> dict:
    import 接基本行
    import 螺旋語 as 語
    底 = list(接基本行.基本行(句))
    return {k: 語.取欄(底, k) for k in ('詞', '動', '角', '數', '代', '修')}

def _編號大寫(題: str) -> str:
    出 = 題
    for 名 in dict.fromkeys((m[1].lower() for m in re.finditer('\\b([A-Za-z][a-z]+) (?:[A-Z]|\\d)\\b(?! (?!has\\b|holds\\b|contains\\b|is\\b|was\\b|as\\b)[a-z]+s\\b)', 題))):
        號們 = list(dict.fromkeys(re.findall(f'(?i:\\b{名}) ([A-Z]|\\d)\\b(?! (?!has\\b|holds\\b|contains\\b|is\\b|was\\b|as\\b)[a-z]+s\\b)', 題)))
        if len(號們) == 2 and 號們[0].isdigit() == 號們[1].isdigit():
            換 = dict(zip(sorted(號們), 'AB'))
            出 = re.sub(f'(?i:\\b{名}) ([A-Z]|\\d)\\b(?! (?!has\\b|holds\\b|contains\\b|is\\b|was\\b|as\\b)[a-z]+s\\b)', lambda m: f'{名.capitalize()} {換.get(m[1], m[1])}', 出)
    return 出
_兩個 = re.compile('Two (?P<種>[a-z]+?)(?P<複>e?s) (?:have|had|hold|held|contain|contained) (?P<一>\\d+)(?: (?P<物>[a-z]+))? and (?P<二>\\d+) (?P<物二>[a-z]+)(?:, respectively)?\\.')
_在那裡有 = re.compile('(?:There (?:are|were)|(?P<誰>(?:M[a-z]+\\. )?[A-Z][a-z]+) (?:has|had)) (?P<一>\\d+) (?P<物>[a-z]+) (?:in|on) (?P<甲>(?:the )?[A-Za-z]+(?: [A-Za-z]+)?) and (?P<二>\\d+)(?: (?P=物))? (?:in|on) (?P<乙>(?:the )?[A-Za-z]+(?: [A-Za-z]+)?)\\.')

def _兩處各說(題: str) -> str:
    if (m := _兩個.search(題)):
        種 = m['種'] + ('e' if m['複'] == 'es' and (not m['種'].endswith(('x', 'ch', 'sh', 's'))) else '')
        種 = {'shelve': 'shelf', 'loave': 'loaf'}.get(種, 種)
        名 = 種.capitalize()
        import 文法部件
        if '人' in 文法部件.型別(種):
            女 = 種 in ('girl', 'sister', 'woman', 'daughter', 'aunt')
            甲, 乙 = [x for x in (('Mia', 'Ann', 'Eve', 'Zoe') if 女 else ('Tom', 'Ben', 'Sam', 'Leo')) if not re.search(f'\\b{x}\\b', 題)][:2]
            後 = re.sub(f'\\b[Tt]he (?:second|other) (?:{種}|one)\\b', 乙, re.sub(f'\\b[Tt]he first (?:{種}|one)\\b', 甲, 題[m.end():]))
            return f"{題[:m.start()]}{甲} has {m['一']} {m['物'] or m['物二']}. {乙} has {m['二']} {m['物二']}.{後}"
        新 = f"{題[:m.start()]}{名} A has {m['一']} {m['物'] or m['物二']}. {名} B has {m['二']} {m['物二']}.{題[m.end():]}"
        新 = re.sub(f'\\bthe second (?:{種}|one)\\b|\\bthe (?:other|second)(?= so that| until|,)', f'{名} B', re.sub(f'\\b[Tt]he first (?:{種}|one)\\b', f'{名} A', 新))
        return 新
    if (m := _在那裡有.search(題)):
        大 = lambda x: x[0].upper() + x[1:]
        後 = 題[m.end():]
        if m['誰']:
            後 = re.sub('\\b[Hh]e\\b|\\b[Ss]he\\b', m['誰'], 後)
        return f"{題[:m.start()]}{大(m['甲'])} has {m['一']} {m['物']}. {大(m['乙'])} has {m['二']} {m['物']}.{後}"
    return 題

def _各一色(題: str) -> str:
    import 拆兩句
    import 題文正規
    們 = []
    for 料 in (_讀(x) for 句 in 題文正規.切句(題)[:-1] for x in 拆兩句.拆(句)):
        for v in 料['動']:
            受 = next((d for d in 料['詞'] for r in 料['角'] if v['原形'] == 'have' and r['號'] == v['號'] and (r['角色'] == '受') and (r['誰'] == d['號']) and any((n['跟'] == d['號'] and n['怎麼跟'] == '幾個' for n in 料['數']))), None)
            色 = [m['修'] for m in 料['修'] if 受 and m['號'] == 受['號']]
            if len(色) == 1:
                們.append((色[0], 受['原字']))
    if len(們) != 2 or 們[0][0] == 們[1][0] or 們[0][1] != 們[1][1]:
        return 題
    物 = 們[0][1]
    if not re.search(f'\\b(?:same|equal) (?:number|amount)s? of {物}\\b', 題) or not re.search(f'[Hh]ow many (?:{們[0][0]} |{們[1][0]} )?{物} (?:does|did|must|should|do) [A-Z][a-z]+ (?:have to |need to )?(?:give|hand|pass)\\b', 題):
        return 題
    return re.sub(f'\\b(?:{們[0][0]}|{們[1][0]}) (?={物}\\b)', '', 題)
_各有 = re.compile('(?P<前>After (?P<事>.+), |Now |Then |Now, )?(?:they|They|both|Both of them|both of them) (?:now )?(?:both |each |all )?(?:have|had) (?P<幾>\\d+ [a-z]+)(?: each| now)*\\.')

def _兩邊(前文: list, 全文=()) -> list:
    import 拆兩句
    出 = []
    for 短 in (x for 句 in 前文 for x in 拆兩句.拆(句)):
        出 += [名 for 名 in _有幾個的(短, 全文) if 名 not in 出]
    return 出 if len(出) == 2 else 舊._人們(前文)

def _有幾個的(句: str, 全文=()) -> list:
    料 = _讀(句)
    詞 = {d['號']: d for d in 料['詞']}
    出 = []
    import 句子成分
    for v in 料['動']:
        if v['原形'] not in ('have', 'hold', 'contain', 'own'):
            continue
        主 = next((詞[r['誰']] for r in 料['角'] if r['號'] == v['號'] and r['角色'] == '主' and (r['誰'] in 詞)), None)
        受 = [r['誰'] for r in 料['角'] if r['號'] == v['號'] and r['角色'] == '受']
        if 主 is None or not any((n['跟'] in 受 and n['怎麼跟'] != '編號' for n in 料['數'])):
            continue
        屬 = next((r for r in 料['角'] if r['號'] == 主['號'] and r['角色'] == '屬'), None)
        編 = next((n['值'] for n in 料['數'] if n['跟'] == 主['號'] and n['怎麼跟'] == '編號'), '')
        修 = ''.join((f"{m['修']} " for m in 料['修'] if m['號'] == 主['號'] and m['位'] and (0 <= int(m['位']) < int(主['位']))))
        if 編:
            名 = f"{主['原字']} {編}"
        elif 屬 and 屬['誰'] in 詞 and (主['型別'] == '人'):
            名 = ('his ' if any((d['原字'].lower() in ('his', 'he', 'him') for s in (句, *全文) for d in _讀(s)['代'])) else 'her ') + 主['原字']
        elif 屬:
            名 = f"{詞[屬['誰']]['原字']}'s {修}{主['原字']}" if 屬['誰'] in 詞 else f"{屬['依據'].lower()} {修}{主['原字']}"
        elif not 修 and 主['原字'][:1].isupper() and 句子成分.是人名(主['原字']):
            名 = 主['原字']
        else:
            名 = f"the {修}{主['原字'].lower()}"
        出.append(名)
    return 出

def _補些(前: str, 前文: str='') -> tuple:
    句 = re.sub('\\b(?:just |exactly )?enough(?: of (?:his|her|the|their))?\\b', 'some', 前.rstrip(' .,')) + '.'
    料 = _讀(句)
    詞 = {d['號']: d for d in 料['詞']}
    if not 料['動']:
        return ('', '', '')
    v = 料['動'][-1]['號']
    受 = [詞[r['誰']] for r in 料['角'] if r['號'] == v and r['角色'] in ('受', '主') and (r['誰'] in 詞) and (詞[r['誰']]['型別'] != '人名')]
    受 = [d for d in 受 if (d['單複'] == '多' or (舊._多(d['原字'].lower()) == 'much' and 句[:int(d['位'])].split()[-1:] not in (['a'], ['an'], ['one']))) and (not re.search(f"\\b(?:the|two|both) {d['原字']}$", 句[:int(d['位']) + len(d['原字'])]))]
    受 = sorted(受, key=lambda d: int(d['位']))[-1:]
    if not 受:
        return ('', '', '')
    物, 位 = (受[0], int(受[0]['位']))
    修 = [(m.start(1), m[1])] if (m := re.search('\\b([a-z]+) $', 句[:位])) and re.search(f"\\d {m[1]} {物['原字']}\\b", 前文, re.I) else []
    頭 = 修[0][0] if 修 else 位
    if not any((n['跟'] == 物['號'] for n in 料['數'])) and (not re.search('\\bsome(?: [a-z]+)? $', 句[:頭])):
        句 = 句[:頭] + 'some ' + 句[頭].lower() + 句[頭 + 1:]
        句 = 句[0].upper() + 句[1:]
    return (re.sub('\\bsome of (?:his|her|the|their) ', 'some ', 句), 物['原字'].lower(), ' '.join((x for _, x in 修)))

def _問成句(問: str) -> tuple:
    import 詞形
    m = re.match('(?i)how (?P<多>many|much) (?P<物>[a-z]+(?: of [a-z]+)?)?\\s*(?:must|should|does|do|did|will|would|can|could|needs?) (?!be\\b)(?P<誰>[A-Z][a-z]+(?: [A-Z]\\b)?|(?:his|her|the) [a-z]+|he|she) (?:need(?:s)? to |have to |has to |be able to )?(?P<動>[a-z]+)(?P<後> .+)?$', 問)
    if m and (原 := 詞形.動詞原形(m['動'])):
        三 = 詞形.動詞變化(原)['三']
        後, 誰 = ((m['後'] or '').strip(), m['誰'])
        物 = m['物'] or 'money'
        介 = 後.split()[:1] and 後.split()[0] in ('to', 'from', 'into', 'in', 'away', 'out')
        句 = ' '.join((x for x in (誰[0].upper() + 誰[1:], 三, *(('some', 物, 後) if 介 or not 後 else (後, 'some', 物))) if x)) + '.'
        return (句, f"How {m['多']} {物} does {誰} {原}{(' ' + 後 if 後 else '')}?")
    m = re.match('(?i)how (?P<多>many|much) (?P<物>[a-z]+(?: of [a-z]+)?) (?:must|should|will|would|need to|needs to|have to|has to|are|is|were|was) (?:be )?(?P<動>[a-z]+)(?P<後> .+)$', 問)
    if m and (原 := 詞形.動詞原形(m['動'])):
        分 = 詞形.動詞變化(原)['分']
        是 = 'are' if m['多'].lower() == 'many' else 'is'
        if m['動'] != 分:
            return (f"Some {m['物']} {原}{m['後']}.", f"How many {m['物']} {原}{m['後']}?")
        return (f"Some {m['物']} {是} {分}{m['後']}.", f"How {m['多']} {m['物']} {是} {分}{m['後']}?")
    return ('', '')

def _說齊(兩: list, 動句: str, 物: str) -> str:
    位 = lambda x: m.start() if (m := re.search(f'(?i)\\b{re.escape(x)}\\b', 動句)) else 999
    給, 收 = sorted(兩, key=位)
    return f"Now {收} has as {('many' if ' of ' in 物 else 舊._多(物))} {物} as {給}."

def _一句(句: str, 前文: list, 是問: bool) -> tuple:
    沒 = ([], '', [], '')
    齊 = next((m for 式 in _表()['齊'] if (m := 式.fullmatch(句))), None)
    於 = None if 齊 else _表()['齊於'].fullmatch(句)
    if not (m := (齊 or 於)):
        return 沒
    動句, 新問 = _問成句(m['前']) if 是問 else (m['前'], '')
    if not 動句:
        return 沒
    動句, 物, 修 = _補些(動句, ' '.join(前文))
    if not 物:
        return 沒
    if 修 and len(re.findall(f'\\d {修} {物}\\b', ' '.join(前文))) >= 2:
        物 = f'{修} {物}'
    兩 = _兩邊(前文, [句])
    if 齊 and (名們 := re.search('\\b([A-Z][a-z]+) and ([A-Z][a-z]+) (?!.*\\b(?:until|so)\\b)', 句[len(m['前']):])):
        兩 = [*名們.groups()]
    if 於:
        誰, 跟 = (m['誰'], m['跟'])
        if 誰.islower():
            誰 = next((x for x in 兩 if x.lower() != 跟.lower() and re.search(f'(?i)\\b{re.escape(x)}\\b', 動句)), '')
        兩 = [誰, 跟] if 誰 else []
    if len(兩) != 2 or not any((re.search(f'(?i)\\b{re.escape(x)}\\b', 動句) for x in 兩)) or re.search('(?i)\\b(?:them|both|each|friends)\\b', 動句):
        return 沒
    if 舊._多(物) == 'much' and (單 := {m[1] for s in 前文 for m in re.finditer(f'\\d ([a-z]+s) of {物}\\b', s)}) and (len(單) == 1):
        位 = next(iter(單))
        動句 = re.sub(f'(?i)\\bsome {物} is\\b', f'Some {位} of {物} are', re.sub(f'\\bsome {物}\\b(?! is)', f'some {位} of {物}', 動句))
        新問 = re.sub(f'\\b[Hh]ow many {位}(?! of)', f'How many {位} of {物}', 新問)
        物 = f'{位} of {物}'
    return ([動句, _說齊(兩, 動句, 物)], 新問, 兩, 物)

def _問每個(問: str, 收: str) -> str:
    if re.search('(?i)\\b(?:at first|originally|before|initially|to begin with|give|gave|start)\\b', 問):
        return 問
    新 = re.sub('\\b(does|do|did|will|would) (?:each(?: of them| of the (?:two )?[a-z]+| [a-z]+)?|they each|they both|both of them) (?:now )?(have|own|hold|contain|end up with|get)\\b(?: each)?', lambda m: f'does {收} have', 問)
    新 = re.sub('\\b(?:are|is) (?:now )?(?:in|on) each(?: [a-z]+)?\\b', f'does {收} have', 新)
    return re.sub('(?: now| then| in the end| at the end| after that| afterwards?)*\\?$', ' now?', 新) if 新 != 問 else 問

def 照題(題: str) -> str:
    if not _表()['看'].search(題):
        return 題
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題):
        return 題
    原題, 題 = (題, _編號大寫(_兩處各說(_各一色(題))))
    句們, 出, 齊了, 換了 = (題文正規.切句(題), [], None, False)
    for i, 句 in enumerate(句們):
        是問 = i == len(句們) - 1 and 句.endswith('?')
        新, 新問, 兩, 物 = _一句(句, 句們[:i], 是問) if _表()['看'].search(句) else ([], '', [], '')
        if not 新 and (各 := _各有.fullmatch(句)) and (len((名們 := 舊._人們([*句們[:i], 各['事'] or '']))) == 2) and (各['事'] or i):
            出 += [*([各['事'][0].upper() + 各['事'][1:] + '.'] if 各['事'] else []), *(f"Now {x} has {各['幾']}." for x in reversed(名們))]
            換了 = True
            continue
        if 新:
            齊了 = (新, 兩, 物)
            出 += [*新, *([新問] if 新問 else [])]
        elif 是問 and 齊了 and (齊了[0][1] == (出 or [''])[-1]):
            動句, 收 = (齊了[0][0], 齊了[0][1].split(' has ')[0].removeprefix('Now '))
            句 = _問每個(句, 收)
            路 = re.search(' from .+ (?:in)?to .+(?=\\.$)', 動句)
            if ' of ' in 齊了[2]:
                句 = re.sub(f'\\b{齊了[2].split()[0]}\\b(?! of)', 齊了[2], 句)
            if 路 and (短 := re.fullmatch('(?P<頭>(?i:how) (?:many|much) [a-z]+(?: of [a-z]+)? (?:(?:are|is|were|was) [a-z]+|(?:does|do|did) (?:[A-Z][a-z]+\\.? ?)+ [a-z]+|(?!does|do|did)[a-z]+))(?: (?:in)?to (?P<去>[A-Za-z ]+))?\\?', 句)) and ((短['去'] or 收).lower() == 收.lower()):
                句 = f"{短['頭']}{路[0]}?"
            出.append(句)
        else:
            出.append(句)
    return ' '.join(出) if 齊了 or 換了 else 原題
