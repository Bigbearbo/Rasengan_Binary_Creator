# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import 擋下
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '名目.json').read_text(encoding='utf-8'))
_名 = '(?P<名>' + '|'.join(sorted(map(re.escape, _表['名目']), key=len, reverse=True)) + ')'

def _編(s: str, 旗=0):
    for k, v in (('{動}', f"(?:(?P<出>{_表['出動']})|(?P<入>{_表['入動']}))"), ('{名}', _名), *((f'{{{k}}}', _表[k]) for k in ('錢', '主', '副', '尾', '入給', '出動', '入動'))):
        s = s.replace(k, v)
    return re.compile(s, 旗)
_句們 = [_編(s) for s in _表['句']]
_沒說多少 = _編(_表['沒說多少'])
_拆尾 = _編(_表['拆尾'])
_底句們 = [_編(s if i == 0 else '^' + s) for i, s in enumerate(_表['底句'].split('|^'))]
_底收 = _編(_表['底收'])
_付問, _收問, _問不含, _題不含 = (re.compile(_表[k], re.I) for k in ('付問', '收問', '問不含', '題不含'))
_有名 = re.compile('\\b' + _名 + '\\b', re.I)
_代 = {'he', 'she', 'they', 'i', 'we'}
_非人 = {'The', 'There', 'How', 'What', 'In', 'On', 'At', 'If', 'Each', 'Every', 'One', 'Then', 'After', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'His', 'Her', 'Their', 'He', 'She', 'They', 'It', 'We', 'A', 'An', 'I', 'This', 'That', 'For', 'Today', 'Yesterday'}

def _額(m) -> F:
    return F(m['錢甲'] or m['錢乙'])

def 讀句(句: str) -> dict | None:
    for 式 in _句們:
        m = 式.match(句)
        if m:
            g = m.groupdict()
            return {'名': g['名'], '額': _額(m), '主': g.get('主') or g.get('給'), '向': '出' if g.get('出') else '入' if g.get('入') or g.get('給') else None}
    return None

def _拆(句: str) -> list[str]:
    for m in _拆尾.finditer(句):
        前, 後 = (句[:m.start()].rstrip(' ,'), 句[m.end():])
        主 = re.match('([A-Z][a-z]+)\\b', 句)
        if not 主 or not re.search('\\d', 前):
            continue
        for 試 in (f'{主[1]} {後}', f'{主[1]} pays {後}'):
            if 讀句(試):
                return [前 + '.', 試]
    m = re.search(',? and (?=(?:he|she|they) )', 句)
    if m and re.search('\\d', 句[:m.start()]) and 讀句(句[m.end():][0].upper() + 句[m.end():][1:]):
        return [句[:m.start()].rstrip(' ,') + '.', 句[m.end():][0].upper() + 句[m.end():][1:]]
    return [句]

def 加減(題: str, 解, 深=None):
    import 共用線
    import 題文正規
    if 共用線._深[0] or not _有名.search(題) or _題不含.search(題):
        return None
    句們 = [s.strip() for s in 題文正規.切句(題.strip())]
    問 = 句們[-1]
    if _問不含.search(問):
        return None
    式 = '付' if _付問.match(問) and (not re.search('\\b(?:is|was|be|get) paid\\b|\\bget paid\\b|\\b(?:is|was) [A-Z]?[a-z]+ paid\\b', 問)) else '收' if _收問.match(問) else None
    if not 式:
        return None
    for s in 句們[:-1]:
        m = _沒說多少.match(s)
        if m and _表['名目'][m['名']].get(式) and (not re.search('\\d', ' '.join((t for t in 句們 if t is not s and _有名.search(t))))):
            return {'判': '拒', '答': None, '類': '漏讀', '因': f"【漏讀】有一筆 {m['名']}，沒說多少錢：{s}", '表': '', '來源': '共用線·名目'}
    餘, 項 = ([], [])
    for s in 句們[:-1]:
        for t in _拆(s) if _有名.search(s) else [s]:
            r = 讀句(t)
            號 = _表['名目'][r['名']].get(式) if r else None
            if r and 號 and (r['向'] != ('入' if 式 == '付' and 號 > 0 or (式 == '收' and 號 < 0) else '出' if r['名'] != 'gift card' else '')):
                項.append((r, 號))
            else:
                餘.append(t)
    只問 = re.search('\\bfor the (?:[a-z]+ )?([a-z]+)\\?$', 問)
    if 只問 and any((r['名'] in ('delivery', 'shipping', 'parking') for r, _ in 項)) and (re.search(f'\\d+ (?:[a-z]+ )?{只問[1]}\\b', ' '.join(餘)) or 只問[1] in {r['名'] for r, _ in 項}):
        return None
    if not 項 or not 餘 or _有名.search(' '.join(餘)):
        return None
    人 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', ' '.join(句們)) if w not in _非人}
    問人 = next((w for w in re.findall('\\b[A-Z][a-z]+\\b', 問[4:]) if w not in _非人), None)
    for r, _ in 項:
        主 = r['主']
        if 主 and 主.lower() not in _代 | {'him', 'her', 'them'} and 問人 and (主 != 問人):
            return None
        if len(人) > 1:
            return None
    底 = _底(餘, 式)
    子r = None
    if 底 is None:
        共用線._深[0] += 1
        try:
            子r = 解(' '.join([*餘, 問])) or {}
        finally:
            共用線._深[0] -= 1
        if 子r.get('判') != '答' or not re.fullmatch('-?\\d+(?:[./]\\d+)?', str(子r.get('答'))):
            return None
        底 = F(str(子r['答']))
    值 = 底 + sum((號 * r['額'] for r, 號 in 項))
    說 = f'{共用線._寫(底)}' + ''.join((f" {('＋' if 號 > 0 else '－')} {共用線._寫(r['額'])}（{r['名']}）" for r, 號 in 項))
    if 值 < 0:
        return 擋下.擋(dict(子r or {}, 答=str(值)), f'【漏讀】扣的比要付的還多：{說}', '漏讀', '共用線·名目')
    return 共用線._成(子r or {}, 值, '名目', 說)

def _底(餘: list[str], 式: str) -> F | None:
    if len(餘) != 1:
        return None
    們 = [m for 底式 in (_底句們 if 式 == '付' else [_底收]) if (m := 底式.match(餘[0]))]
    if 們 and (not 們[0].groupdict().get('期')):
        return _額(們[0])
    return None
