# -*- coding: utf-8 -*-
import re
import 題文正規
import 詞形
_寫 = {'write', 'draw', 'doodle', 'sketch', 'scribble', 'print', 'paint', 'fill'}
_空 = '(?:(?:still|now|left) )?'
_不說 = re.compile('\\b(?:same|each|every|per|half|some|tears?|tore|torn|removes?|erases?|erased|twice|times)\\b|[%/]')

def _問空白(問: str) -> str:
    for 式 in ('How many (?P<物>[a-z]+) (?:are|remain|stay|will be) (?:still )?blank(?: now)?\\?', '(?:How many|Count the|Find the number of) (?:(?:still|remaining) )?blank (?P<物>[a-z]+)(?: (?:remain|are left|are there(?: now)?|left|still remain|does .+ have(?: left)?))?[?.]', 'How many (?:remain|are still|stay) blank(?: now)?\\?'):
        if (m := re.fullmatch(式, 問)):
            return m.groupdict().get('物') or '?'
    return ''

def 照題(題: str) -> str:
    if 'blank' not in 題 or not 題.isascii() or _不說.search(題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    物 = _問空白(問)
    if 物 == '?':
        物 = next((m[1] for x in 身 if (m := re.search('\\b\\d+ (?:blank )?([a-z]+s)\\b', x))), '')
    if not 物 or (詞形.單(物) or 物) == 物:
        return 題
    出, 用過 = ([], False)
    for x in 身:
        x = re.sub(f'^(?:An? )(?:empty|blank|new) (?=[a-z]+ (?:has|had|contains) \\d+ {物}\\b)', 'A ', re.sub(f'\\b(\\d+) blank {物}\\b', f'\\1 {物}', x))
        x = re.sub(f"^(?:Originally,? )?(\\d+) {物} of ([A-Za-z' ]+?) were blank\\.$", f'There were \\1 {物} in \\2.', x)
        if (m := re.fullmatch(f'(?:Now,? )?(\\d+) (?:of (?:the|those|these|them)(?: {物})?|{物}) (?:are|were|have been|got) (?:now |already )?(?:filled|used)(?: (?:in|up|with [a-z]+))?\\.', x)):
            出.append(f"{m[1]} {('more ' if 用過 else '')}{物} were used.")
            用過 = True
            continue
        件 = re.fullmatch(f'(?:Then |Later,? |Next,? )?(?P<誰>[A-Z][a-z]+|(?:The|A) [a-z]+) (?P<前>has \\d+ {物}[^.]*? and )?(?P<動>[a-z]+) (?:on |in )?(?P<幾>\\d+) (?:different |other |of (?:the|them) ?)?(?:{物})?(?P<尾>[^.\\d]*?)(?:,? and (?:(?P<又動>[a-z]+) on )?(?P<再>\\d+) (?:more |other |different )*(?:{物})?(?P<再尾>[^.\\d]*))?\\.', x)
        if 件 and (詞形.動詞原形(件['動']) or 件['動']) in _寫 and (not 件['又動'] or (詞形.動詞原形(件['又動']) or 件['又動']) in _寫):
            出 += ([f"{件['誰']} {件['前'][:-5]}."] if 件['前'] else []) + [f"{件['幾']} {('more ' if 用過 else '')}{物} were used."] + ([f"{件['再']} more {物} were used."] if 件['再'] else [])
            用過 = True
            continue
        if re.search(f'\\b\\d', x) and (not re.search(f'\\b\\d+ {物}\\b', x)) or re.search('\\bblank\\b', x):
            return 題
        出.append(x)
    return ' '.join([*出, f'How many {物} are unused?']) if 用過 else 題
