# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '共用線_還差.json').read_text(encoding='utf-8'))
_或 = lambda 詞們: '(?:' + '|'.join(sorted(map(re.escape, 詞們), key=len, reverse=True)) + ')'
_數 = '(?P<元>\\$)?(?P<數>\\d+(?:\\.\\d+)?)'
_編 = lambda s: re.compile(s.replace('{主}', '(?:' + _表['主'] + ')').replace('{數}', _數))
_還差句 = [_編(s) for s in _表['還差句']]
_問現有, _問目標 = (_編(_表['問現有']), _編(_表['問目標']))
_要, _價, _買 = (re.compile(f"\\b{_或(_表['要'])}\\b", re.I), re.compile(f"\\b{_或(_表['價字'])}\\b"), re.compile(_表['買字']))
_動 = re.compile(f"\\bto ({_或(_表['做'] + _表['持'])})\\b")
_問更多 = re.compile(f"^How (?:many {_或(_表['更多'])} (?P<物>[a-z]+(?: (?:of )?(?!(?:does|do|did|must|should|will|would|is|are|to|in|for|he|she|they)\\b)[a-z]+){{0,3}})|much {_或(_表['更多'])}(?: (?P<錢>money))?)\\b(?P<後>[^?]*)\\?$")
_問短 = re.compile('^How (?:many (?P<物>[a-z]+)|much (?P<錢>money)) (?:short is (?P<主甲>[A-Za-z]+)|is (?P<主乙>[A-Za-z]+) short)\\?$')
_問需要, _問說不準, _說不準 = (re.compile(_表['問需要']), re.compile(_表['問說不準'], re.I), re.compile(_表['說不準'], re.I))
_現有說不準 = re.compile(_表['現有說不準'], re.I)
_問主 = re.compile('\\b(?:does|do|did|must|should|will|would) (?P<主>[A-Z][a-z]+(?: and [A-Z][a-z]+)?|he|she|they|the [a-z]+)\\b')

def _幹(w: str | None) -> str:
    import 詞形
    w = (w or '').split()[-1:] or ['']
    單 = 詞形.幹(w[0]) or w[0]
    return 'dollar' if 單 in _表['錢'] else 單

def _物(m) -> str:
    d = m.groupdict()
    return 'dollar' if d.get('元') or d.get('錢') else _幹(d.get('物'))

def _人們(句們: list[str]) -> set[str]:
    return {w.split()[-1] for s in 句們 for w in re.findall('\\b[A-Z][a-z]+(?: [A-Z][a-z]+)*\\b', s) if w.split()[-1] not in _表['非名']}

def _誰(主: str | None, 人: set[str]) -> str | None:
    主 = re.sub("'s$", '', 主 or '')
    if 主.lower() in _表['代名']:
        return next(iter(人)) if len(人) == 1 else None
    return (主[0].lower() + 主[1:] if 主.startswith('The ') else 主) or None

def _拆(句們: list[str]) -> list[str]:
    出 = []
    for k, s in enumerate(句們):
        if k == len(句們) - 1 and (m := re.match('^(?:If |Since |Because )?([^?]*?\\w)(?:,? so|,? and|,? then)?,? (how (?:many|much) [^?]+\\?)$', s)):
            出 += [*_拆身(m[1][0].upper() + m[1][1:] + '.'), 'H' + m[2][1:]]
        else:
            出 += [s] if s.endswith('?') else _拆身(s)
    return 出

def _拆身(s: str) -> list[str]:
    段 = re.split(', (?:and|but|so|then|and then|though) (?=(?:he|she|they|it|[A-Z][a-z]+)\\b)', s.rstrip('.'))
    return [x[0].upper() + x[1:] + '.' for x in 段]

def _填名(句們: list[str], 人: set[str]) -> list[str]:
    if len(人) != 1:
        return 句們
    名, 出, 見 = (next(iter(人)), [], False)
    for s in 句們:
        if not 見 and (not re.search(f'\\b{名}\\b', s)):
            s, n = re.subn('\\b([Hh]e|[Ss]he|[Tt]hey)\\b', 名, s, count=1)
            見 = bool(n)
        見 = 見 or bool(re.search(f'\\b{名}\\b', s))
        出.append(s)
    return 出

def _都算到(r: dict, 餘: list[str]) -> bool:
    import 指揮前置
    行們, 問 = ([], set())
    for x in str(r.get('表') or '').split('\n'):
        x = x.split('#')[0].strip()
        if (m := re.match('問 (\\S+)', x)):
            問.add(re.sub('@.*', '', m[1]))
        elif (m := re.match('量 (\\S+) = (.+)', x)):
            行們.append(({m[1]}, x))
        elif (m := re.match('t[\\d.]+ (?:量|移轉|比較|加總|率|積|整除|上整|下整)\\((.+)\\)$', x)):
            參 = [re.sub('@.*', '', a.strip()) for a in m[1].split(',')]
            物 = next((a for a in 參 if re.fullmatch('物\\d+', a)), None)
            行們.append(({f'{a}.{物}' if 物 and re.fullmatch('\\S+', a) and ('.' not in a) and (not re.match('[-\\d]', a)) else a for b in 參 for a in b.split(' -> ') if a != 物}, x))
    if not 問:
        return False
    到, 走 = (set(問), [])
    while (新 := [y for y in 行們 if y not in 走 and any((c in 到 or c.split('.')[0] in 到 for c in y[0]))]):
        走 += 新
        for 格, _ in 新:
            到 |= {c for c in 格 if not c.startswith('外.')} | {c.split('.')[0] for c in 格 if re.match('[a-z]+\\d+\\.', c)}
    要 = {F(x) for x in re.findall('\\d+(?:\\.\\d+)?', ' '.join(餘))}
    return 要 <= 指揮前置.出口覆蓋數([re.sub('物\\d+|人集合\\w|t[\\d.]+(?= )|@t\\d+|\\b[a-z]+\\d+\\b', '', x) for _, x in 走])

def _只看這種(餘: list[str], 物名: str, 標句: str) -> list[str]:
    問料 = re.fullmatch('[a-z]+ of ([a-z]+)', 物名)
    if not 問料:
        return 餘
    別 = {m for m in re.findall('\\d [a-z]+ of ([a-z]+)', 標句)} - {問料[1]}
    if not 別:
        return 餘
    別項 = f'\\d+(?:\\.\\d+)? [a-z]+ of {_或(別)}\\b'
    出 = []
    for s in 餘:
        s = re.sub(f'(?:,? and |, ){別項}', '', s)
        s = re.sub(f'{別項}(?:,? and |, )(?=\\d)', '', s)
        if not re.search(別項, s):
            出.append(s)
    return 出

def _現有(餘: list[str], 誰: str | None, 物名: str, 動: str | None, 要在手: bool=False):
    import 指揮前置
    做 = 動 in _表['做']
    if 誰:
        助 = 'do' if ' and ' in 誰 or 誰 == 'they' else 'does'
        問們 = [f'How many {物名} did {誰} {動} in total?', f'How many {物名} did {誰} {動}?'] if 做 else []
        問們.append(f'How many {物名} {助} {誰} have now?' if 誰 != 'they' else f'How many {物名} do they have in total?')
    else:
        問們 = [f'How many {物名} are there in total?', f'How many {物名} are there?']
    得 = []
    for 子 in 問們:
        r = 指揮前置._事實表答一(' '.join([*餘, 子]))
        if r.get('判') == '答' and re.fullmatch('\\d+(?:[./]\\d+)?', str(r['答'])):
            得.append((F(str(r['答'])), r, 子, _都算到(r, 餘)))
    if 要在手 and len({x[0] for x in 得}) > 1:
        得 = [x for x in 得 if x[2] == 問們[-1]]
    準 = [x[:3] for x in 得 if x[3]]
    return 準[0] if 準 and len({x[0] for x in 得}) == 1 else None

def _目標們(身: list[str], 物名: str, 錢: bool, 誰: str | None, 人: set[str]):
    出 = []
    貼 = re.compile('\\$(\\d+(?:\\.\\d+)?)|\\b(\\d+(?:\\.\\d+)?) dollars?\\b' if 錢 else f'(?<![\\d.$/])(\\d+(?:\\.\\d+)?) (?:[a-z]+ ){{0,3}}?{re.escape(物名)}\\b(?! of\\b)')
    for i, s in enumerate(身):
        if not (要 := _要.search(s)):
            continue
        們 = [m for m in 貼.finditer(s) if m.start() > 要.start()]
        數們 = [next(filter(None, m.groups())) for m in 們]
        if not 數們:
            continue
        if len(數們) != 1 or _說不準.search(s) or len(re.findall('\\d', s[:要.start()])):
            return None
        主 = {w for w in _人們([s[:要.start()]])}
        if 誰 and 主 and (誰 not in 主) and (not 主 <= set(誰.split(' and '))):
            return None
        動 = _動.search(s, 0, 們[0].start())
        出.append((i, F(數們[0]), 動[1] if 動 else None, 主))
    return 出

def 接(題: str) -> dict | None:
    import 共用線
    import 題文正規
    題 = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', 題.strip())
    句們 = [s.strip() for s in 題文正規.切句(題)]
    if len(句們) < 2 and (not re.match('(?:If|Since) ', 句們[0] if 句們 else '')):
        return None
    句們 = _拆(句們)
    if len(句們) < 2:
        return None
    身, 問 = (句們[:-1], 句們[-1])
    問差 = (m if (m := _問更多.match(問)) and _問需要.search(m['後']) else None) or _問短.match(問)
    if 問差:
        return _求差(身, 問差, _人們(句們))
    問有, 問標 = (_問現有.match(問), _問目標.match(問))
    if not (問有 or 問標):
        return None
    人 = _人們(句們)
    差們 = [(i, m) for i, s in enumerate(身) for 式 in _還差句 if (m := 式.match(s))]
    價們 = [(i, F(m[2])) for i, s in enumerate(身) if (m := re.search(f'({_價.pattern}) \\$?(\\d+(?:\\.\\d+)?)(?: dollars?)?\\.$', s))]
    if len(差們) != 1:
        return None
    i, 差 = 差們[0]
    誰, 差物 = (_誰(差['主'], 人), _物(差) or ('dollar' if 價們 else ''))
    if not 誰 or not 差物:
        return None
    名 = 'dollars' if 差物 == 'dollar' else 共用線._複(差物)
    if 問有:
        標 = _目標們([s for j, s in enumerate(身) if j != i], 名, 差物 == 'dollar', 誰, 人)
        標 = [x[1] for x in 標 or []] or ([v for _, v in 價們] if 差物 == 'dollar' else [])
        if _誰(問有['主'] or 問有['主2'], 人) != 誰 or _物(問有) != 差物 or len(標) != 1 or (len(身) != 2):
            return None
        值 = 標[0] - F(差['數'])
        return 共用線._成({}, 值, '還差', f"目標 {共用線._寫(標[0])} − 還差 {差['數']}") if 值 >= 0 else None
    貨 = 問標['貨'] or 問標['貨2']
    if 價們 or i != len(身) - 1 or (貨 and (差物 != 'dollar' or not (re.search(f'\\b{貨}\\b', 身[i]) or (re.search('\\bit\\b', 身[i]) and re.search(f'\\b{貨}\\b', ' '.join(身[:i])))))) or (not 貨 and 問標['所主'] != 'the' and (_誰(問標['所主'], 人) != 誰)):
        return None
    得 = _現有(_填名(身[:i], 人), 誰, 名, None)
    return 共用線._成(得[1], 得[0] + F(差['數']), '還差', f"{得[2]} → {共用線._寫(得[0])}，＋ 還差 {差['數']}") if 得 else None

def _求差(身, 問, 人):
    import 共用線
    d = 問.groupdict()
    後, 物名 = (d.get('後') or '', d.get('物') or '')
    問主 = _問主.search(後)
    代 = 問主['主'] if 問主 else d.get('主甲') or d.get('主乙')
    誰 = _誰(d.get('主甲') or d.get('主乙') or (問主['主'] if 問主 else None), 人)
    錢 = bool(d.get('錢')) or not 物名 or _幹(物名) == 'dollar'
    目 = re.fullmatch('(?P<前>.*? to have) (?P<數>\\d+(?:\\.\\d+)?)(?: ' + re.escape(物名) + ')?', 後)
    後 = 目['前'] if 目 else 後
    if _問說不準.search(後) or re.search('\\d', 後) or any((式.match(s) for s in 身 for 式 in _還差句)):
        return None
    物名 = 'dollars' if 錢 else 物名
    標們 = _目標們(身, 物名, 錢, 誰, 人)
    if 標們 is None or len(標們) > 1:
        return None
    if 代 and (not 誰):
        有主 = 標們[0][3] if 標們 else set()
        誰 = 'they' if 代 == 'they' and len(人) > 1 and (not 有主) else next(iter(有主)) if len(有主) == 1 and 代 != 'they' else None
        if not 誰:
            return None
    動 = m[1] if (m := _動.search(後)) else None
    if 標們:
        i, 值, 標動, _ = 標們[0]
        if 標動 in _表['做'] and 動 in _表['做'] and (標動 != 動):
            return None
        去, 動 = ({i}, 標動 if 標動 in _表['做'] else 動)
        if 目 and F(目['數']) != 值:
            return None
    elif 目:
        去, 值 = (set(), F(目['數']))
    elif 錢:
        價們 = [(i, m) for i, s in enumerate(身) if _價.search(s) and (m := re.search('\\$(\\d+(?:\\.\\d+)?)|(\\d+(?:\\.\\d+)?) dollars?', s))]
        if len(價們) != 1 or len(re.findall('\\d+(?:\\.\\d+)?', 身[價們[0][0]])) != 1 or _說不準.search(身[價們[0][0]]):
            return None
        i, m = 價們[0]
        買們 = {j for j, s in enumerate(身) if j != i and _買.search(s) and _要.search(s) and (not re.search('\\d', s))}
        if not 買們 and (not _買.search(後)) and (not 誰):
            return None
        去, 值, 動 = ({i, *買們}, F(m[1] or m[2]), None)
    else:
        return None
    餘 = [s for j, s in enumerate(身) if j not in 去]
    for 正, 同們 in _表['同動'].items():
        if 動 == 正 or any((re.search(f'\\b{x}\\b', 後) for x in 同們)):
            餘, 動 = ([re.sub(f'\\b{_或(同們)}(?= \\d)', 正 + 'ed', s) for s in 餘], 正)
    if 標們:
        餘 = _只看這種(餘, 物名, 身[標們[0][0]])
    if 標們 and (not 錢) and (形 := re.search(f'\\d ((?:[a-z]+ )+){re.escape(物名)}\\b', 身[標們[0][0]])):
        if any((x.strip() and x.split()[-1] != 形[1].split()[-1] for x in re.findall(f'\\d ((?:[a-z]+ )*){re.escape(物名)}\\b', ' '.join(餘)))):
            return None
    if not re.search('\\d', ' '.join(餘)) or _現有說不準.search(' '.join(餘)):
        return None
    得 = _現有(_填名(餘, 人), 誰, 物名, 動, bool(標們) and 標們[0][2] not in _表['做'])
    if not 得 or 得[0] > 值:
        return None
    return 共用線._成(得[1], 值 - 得[0], '還差', f'{得[2]} → {共用線._寫(得[0])}，目標 {共用線._寫(值)} − {共用線._寫(得[0])}')
