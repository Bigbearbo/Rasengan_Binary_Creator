# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
import 詞形
import 題文正規
_表 = json.loads((Path(__file__).resolve().parent / '事件說成名詞.json').read_text(encoding='utf-8'))
_做 = {名: 記['做'] for 名, 記 in _表['名詞'].items()}

def _有這性(名: str, 性: str) -> bool:
    return 性 in _表['名詞'][名.lower()]
_N = '(?:\\$ ?)?\\d+(?:\\.\\d+)?(?! ?%| percent)'
_件 = re.compile(f"(?i)\\b(?:a|an|the|another|his|her|their|its) (?:further |later |single )?(?P<名>{'|'.join(_做)}) of (?P<數>{_N})(?P<物>(?: (?!and\\b|from\\b|to\\b|by\\b|for\\b|on\\b|in\\b|at\\b|then\\b|per\\b|each\\b)[a-z]+){{0,3}})(?P<哪>(?: (?:from|to) (?:the |an? )?[A-Za-z]+(?: (?:[A-Z]|\\d+))?){{0,2}})(?=,| and\\b|[.?!]|$)")
_幾元的 = re.compile(f"(?i)\\b(?P<冠>an?|the|another) (?P<數>\\d+)-(?P<單>[a-z]+) (?P<名>{'|'.join(_做)})\\b(?! of\\b)")
_串 = f"(?:{_件.pattern[4:].replace('?P<名>', '?:').replace('?P<數>', '?:').replace('?P<物>', '?:').replace('?P<哪>', '?:')})"
_一串 = f'{_串}(?:(?:,| and|, and) (?:then )?{_串})*'
_前 = re.compile(f'(?i)^(?:after|following) (?P<串>{_一串}), (?P<剩>.+)$')
_後 = re.compile(f'(?i)^(?P<剩>.+?),? (?:after|following) (?P<串>{_一串})(?P<尾>[.?!])$')
_做了 = re.compile(f'(?i)^(?P<誰>.+?) (?P<動>makes?|made) (?P<件>{_一串})(?P<尾>\\.)$')
_件不看後面 = _件.pattern[4:].rsplit('(?=', 1)[0]
_被做了 = re.compile(f'(?i)^(?P<頭>(?:then|later|next),? )?(?P<件>{_件不看後面}) (?:is|was|are|were) (?:then |later )?(?P<動>made|received|recorded|taken out|given)\\.$')
_有 = re.compile(f'(?i)^(?P<頭>(?:then|later|next|today|yesterday),? )?there (?:is|was|are|were) (?P<串>{_一串})\\.$')
_餘 = re.compile('(?i)^the (?:(?:final|new|current|ending|resulting) )?(?:balance|total|count|number) (?:is|was) (?P<多>\\$?\\d+(?:\\.\\d+)?(?: [a-z]+)?)$')
_幾回 = f"(?P<幾>\\d+|[A-Za-z]+) (?:equal |separate |different )?(?P<名>{'|'.join(_做)})s of (?P<數>{_N})(?P<物>(?: (?!each\\b|and\\b|are\\b|is\\b|was\\b|were\\b|from\\b|to\\b)[a-z]+){{0,3}})(?: each)?"
_做幾回 = re.compile(f'^(?P<誰>.+?) (?P<動>makes?|made|receives?|received|gets?|got|has|had) {_幾回}\\.$')
_被做幾回 = re.compile(f'^{_幾回} (?:is|was|are|were) made(?: (?:in)?to| from)?(?: (?P<哪>an? (?:[a-z]+ )?[a-z]+) (?:that|which) (?P<有>has|had|holds|held) (?P<多>{_N}(?: [a-z]+)?))?(?:,? and then (?P<後>[^.]+))?\\.$')

def _幾回換(句: str) -> str:
    import 數詞
    m = _做幾回.match(句) or _被做幾回.match(句)
    if not m or not (m['幾'].isdigit() or m['幾'].lower() in 數詞.整數詞()) or _有這性(m['名'], '是誰做的才分得出進出') or _有這性(m['名'], '自己會動') or (m['數'].startswith('$') and (not _有這性(m['名'], '錢也這樣說'))) or (not m['數'].startswith('$') and (not m['物'])):
        return 句
    件 = lambda 形: f"{詞形.動詞變化(_做[m['名'].lower()])[形]} {m['數']}{m['物']} {m['幾'].lower()} times"
    if '誰' not in m.groupdict():
        前 = f"{m['哪'][0].upper() + m['哪'][1:]} has {m['多']}. " if m['哪'] else ''
        return f"{前}Someone {件('三')}." + (f" {m['後'][0].upper() + m['後'][1:]}." if m['後'] else '')
    if (有 := re.match(f'^(?P<哪>An? (?:[a-z]+ )?[a-z]+) (?:that|which) (?:has|had|holds|held) (?P<多>{_N}(?: [a-z]+)?)$', m['誰'])):
        return f"{有['哪']} has {有['多']}. Someone {件('三')}."
    if not m['動'].startswith('ma'):
        return 句
    return f"{m['誰']} {件({'make': '原', 'makes': '三', 'made': '過'}[m['動']])}."

def _地方(題: str) -> str:
    from 詞網帳 import wn
    m = re.match('(?:An?|The) ([a-z]+)(?: [a-z]+)? (?:has|had|have|starts?|started|begins?|began|owns?|owned|keeps?|kept)\\b', 題)
    if not m or not (s := wn.synsets(m[1], 'n')):
        return ''
    return '' if s[0].lexname() == 'noun.person' else 'the ' + m[1]

def _說(m, 物: str, 地方: str, 人: str) -> str:
    動, 數, 物 = (_做[m['名'].lower()], m['數'].replace('$ ', '$'), m['物'].strip() or 物)
    if not _有這性(m['名'], '錢也這樣說') if 數.startswith('$') else not 物:
        return ''
    誰 = 數 if 數.startswith('$') else f'{數} {物}'
    if _有這性(m['名'], '送過來') and 地方 and (not m['哪']):
        return f'{數} more {物} arrived.'
    if _有這性(m['名'], '自己會動'):
        return '' if 數.startswith('$') else f"{誰} {詞形.動詞變化(動)['過']}{m['哪']}."
    if m['名'].lower() == 'gift' and ' to ' not in m['哪']:
        return f"{人} got {誰}{m['哪']}." if 人 else ''
    if _有這性(m['名'], '是誰做的才分得出進出') and ' to ' not in m['哪']:
        if 動 == 'buy' and 數.startswith('$'):
            動 = 'spend'
        elif 動 in ('donate', 'buy') and 地方:
            return f"{地方.capitalize()} {('got' if 動 == 'donate' else 'bought')} {誰}{m['哪']}."
        else:
            return ''
    be = 'was' if 數 in ('1', '$1') or 數.startswith('$') else 'were'
    return f"{誰} {be} {詞形.動詞變化(動)['分']}{m['哪']}."

def _換一句(句: str, 地方: str) -> str:
    if (m := _做了.match(句)):
        出 = []
        for 件 in _件.finditer(m['件'] + '.'):
            原 = _做[件['名'].lower()]
            if 件['數'].startswith('$') and (not _有這性(件['名'], '錢也這樣說')) or (not 件['數'].startswith('$') and (not 件['物'])):
                return 句
            變 = 詞形.動詞變化('spend' if 原 == 'buy' and re.match('\\$| dollars?\\b', 件['數'] + 件['物']) else 原)
            出.append(f"{m['誰']} { {'make': 變['原'], 'makes': 變['三'], 'made': 變['過']}[m['動'].lower()]} {件['數']}{件['物']}{件['哪']}.")
        return ' '.join(出)
    if (m := _被做了.match(句)):
        return _說(next(_件.finditer(m['件'] + '.')), '', 地方, '') or 句
    if (m := _有.match(句)):
        件 = [_說(x, '', 地方, '') for x in _件.finditer(m['串'] + '.')]
        return ' '.join(件) if all(件) else 句
    m = _前.match(句) or _後.match(句)
    if not m:
        return 句
    剩 = m['剩'] + (m['尾'] if '尾' in m.re.groupindex else '')
    物 = next((x[1] for x in re.finditer('(?i)\\b(?:\\d+|how many) ([a-z]+s)\\b', 剩)), '')
    件 = [_說(x, 物, 地方, (re.match('([A-Z][a-z]+) (?:has|had) ', 剩) or re.search('\\b(?:does|did) ([A-Z][a-z]+) have\\b', 剩) or [''] * 2)[1]) for x in _件.finditer(m['串'])]
    if not all(件):
        return 句
    if 剩[-1] == '.':
        餘 = _餘.match(剩[:-1])
        多 = 餘['多'] if 餘 else ''
        剩 = f"There {('is' if 多.startswith('$') else 'are')} {多} now." if 餘 else 剩 if re.search('(?i)\\bnow\\b', 剩) else 剩[:-1] + ' now.'
    return ' '.join([*件, 剩[0].upper() + 剩[1:]])
_捐了 = re.compile('^(?:Another|Then|Later,?)? ?(?P<數>\\d+)(?: more| of the| of its| of them)?(?P<物>(?: [a-z]+){0,3}) (?P<be>are|were|is|was) (?:then |later |also )?donated\\.$')

def _捐出去(題: str) -> str:
    句們 = 題文正規.切句(題)
    有的 = [m for s in 句們 if (m := re.match('(?:(?:An?|The) (?P<哪>[a-z]+(?: [a-z]+)?)|[A-Z][a-z]+|He|She|They) (?:has|had|have|starts? with|started with|owns?|owned) \\d', s))]
    問剩 = re.search('(?i)\\b(?:left|remain(?:s|ing)?)\\b[^.]*\\?$', 題)
    if not 有的 or (not 問剩 and any((m['哪'] and m['哪'].split()[-1] in _表['收捐的地方'] for m in 有的))):
        return 題
    return ' '.join((f"{m['數']}{m['物']} {m['be']} given away." if (m := _捐了.match(s)) else s for s in 句們))

def 照題(題: str) -> str:
    題 = re.sub('(?i)\\b(?:after|following) [^.?!]+', lambda 段: _幾元的.sub(lambda m: f"{('a' if m['冠'].lower() in ('a', 'an') else m['冠'])} {m['名']} of {m['數']} {m['單']}s", 段[0]), 題)
    題 = ' '.join(map(_幾回換, 題文正規.切句(題))) if re.search(f"(?:{'|'.join(_做)})s of ", 題) else 題
    題 = _捐出去(題) if ' donated.' in 題 else 題
    if not _件.search(題):
        return 題
    地方 = _地方(題)
    return ' '.join((_換一句(s, 地方) for s in 題文正規.切句(題)))
照題.說得出 = lambda 題, 句: bool(_件.search(句)) and 'a withdrawal of 5 coins 就是 5 coins were withdrawn，換成一件事一句'
