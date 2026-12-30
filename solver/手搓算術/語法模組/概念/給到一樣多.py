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

    def 攤(式: str) -> str:
        for _ in range(3):
            for 名, 值 in d['代'].items():
                式 = 式.replace(名, 值)
        return 式
    return {'齊': [re.compile(f"(?P<前>.+?),? {d['接']} {攤(x)}(?: again)?[.?]") for x in d['齊']] + [re.compile(f"(?P<前>.+?),? {攤(d['弄成'])}[.?]")], '齊於': re.compile(f"(?P<前>.+?),? {d['接']} {攤(d['齊於'])}[.?]"), '看': re.compile('\\b(?:same|equal|equally|even|identical|matching|as many|as much)\\b')}

def _讀(句: str) -> dict:
    import 接基本行
    import 螺旋語 as 語
    底 = list(接基本行.基本行(句))
    return {k: 語.取欄(底, k) for k in ('詞', '動', '角', '數', '代')}

def _兩邊(前文: list) -> list:
    import 拆兩句
    出 = []
    for 句 in 前文:
        for 短 in 拆兩句.拆(句):
            if (m := re.match('((?:[A-Z][a-z]+(?: [A-Z])?|(?:His|Her|The|A|An) [a-z]+(?: [A-Z][a-z]*)?)) (?:already |also |now )?(?:has|had|have|holds|held|contains|contained|owns|owned) (?:only )?(?:\\$ ?)?(?:\\d|no )', 短)):
                名 = m[1] if re.fullmatch('[A-Z][a-z]+', m[1]) else m[1][0].lower() + m[1][1:]
                名 = re.sub('^an? ', 'the ', 名)
                if 名 not in 出:
                    出.append(名)
    return 出 if len(出) == 2 else 舊._人們(前文)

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
    m = re.match('(?i)how (?P<多>many|much) (?P<物>[a-z]+(?: of [a-z]+)?)?\\s*(?:must|should|does|do|did|will|would|can|could|needs?) (?P<誰>[A-Z][a-z]+(?: [A-Z]\\b)?|(?:his|her|the) [a-z]+|he|she) (?:need(?:s)? to |have to |has to |be able to )?(?P<動>[a-z]+)(?P<後> .+)?$', 問)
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
    兩 = _兩邊(前文)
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
    新 = re.sub('\\b(?:are|is) (?:now )?in each(?: [a-z]+)?\\b', f'does {收} have', 新)
    return re.sub('(?: now| then| in the end| at the end| after that| afterwards?)*\\?$', ' now?', 新) if 新 != 問 else 問

def 照題(題: str) -> str:
    if not _表()['看'].search(題):
        return 題
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題):
        return 題
    句們, 出, 齊了 = (題文正規.切句(題), [], None)
    for i, 句 in enumerate(句們):
        是問 = i == len(句們) - 1 and 句.endswith('?')
        新, 新問, 兩, 物 = _一句(句, 句們[:i], 是問) if _表()['看'].search(句) else ([], '', [], '')
        if 新:
            齊了 = (新, 兩, 物)
            出 += [*新, *([新問] if 新問 else [])]
        elif 是問 and 齊了 and (齊了[0][1] == (出 or [''])[-1]):
            動句, 收 = (齊了[0][0], 齊了[0][1].split(' has ')[0].removeprefix('Now '))
            句 = _問每個(句, 收)
            路 = re.search(' from .+ (?:in)?to .+(?=\\.$)', 動句)
            if ' of ' in 齊了[2]:
                句 = re.sub(f'\\b{齊了[2].split()[0]}\\b(?! of)', 齊了[2], 句)
            if 路 and re.fullmatch('(?i)how (?:many|much) [a-z]+(?: of [a-z]+)? (?:(?:are|is|were|was) [a-z]+|[a-z]+)\\?', 句):
                句 = 句[:-1] + 路[0] + '?'
            出.append(句)
        else:
            出.append(句)
    return ' '.join(出) if 齊了 else 題
