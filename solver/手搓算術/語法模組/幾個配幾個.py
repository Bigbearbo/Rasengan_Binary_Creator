# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 數詞
import 詞形
from 基本 import 共用
from 基本.查 import 字式, 用處的字
from 拆價 import 一筆錢
from 補省略 import 段

@lru_cache(1)
def 字表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _或(們) -> str:
    return '|'.join(sorted(map(re.escape, 們), key=len, reverse=True))
_字數 = _或((w for w in 數詞.整數詞() if w not in ('a', 'an', 'one', 'zero')))
_數 = f'(?:\\d+(?:\\.\\d+)?|a dozen|(?:(?:{_字數})-)?(?:{_字數}))'
_時 = 字式('一段時間')
_每 = 字式('每一個')
_寫每, _寫率, _寫價 = ('each', 'per', 'cost')
_哪一份 = f'(?:an?|the|one|{_每})'
_每一份 = f'(?:(?:to|{_每}) (?:{_哪一份} )?|(?:in|on|at|into|onto) (?:an?|one|{_每}) )'
_尾 = '(?P<尾>[.!]?)$'

def _原形(字: str) -> str:
    return 詞形.幹(字.lower()) or 字.lower()

def _多數(字: str) -> bool:
    return _原形(字) != 字.lower() or 字.lower() in _單複同形()

@lru_cache(1)
def _單複同形() -> frozenset:
    return frozenset(json.loads((Path(__file__).parent / '常識' / '動作配什麼.json').read_text(encoding='utf-8'))['單複同形'].split())

def _複數(字: str) -> str:
    if re.search('(?:[eo]a|e|a)[lr]?f$', 字) and _原形(字[:-1] + 'ves') == 字:
        return 字[:-1] + 'ves'
    return 字[:-1] + 'ies' if re.search('[^aeiou]y$', 字) else 字 + ('es' if re.search('(?:s|x|z|ch|sh)$', 字) else 's')

def _裝得下(字: str) -> bool:
    import 文法部件
    類 = {*文法部件.型別(_原形(字))}
    return bool(類 & {'容器', '東西', '車', '家具', '讀物'}) or not 類 & {'人', '一群人', '組織', '地方', '動物', '時間', '錢'}

def _抄(m, 名: str) -> tuple:
    return (m[名], m.start(名))

def _每份有(m) -> list:
    物 = m['物'][0].lower() + m['物'][1:]
    數 = '12' if m['幾'].lower() == 'a dozen' else m['幾'].lower()
    連 = [('值', '1', m.start('一'))] if '一' in m.groupdict() and m['一'].lower() == 'one' else []
    return [(段([(f'{_寫每.title()} ', None), (_原形(m['份']), m.start('份')), (' has ', None), (數, m.start('幾')), (' ', None), (物, m.start('物')), ('.', None)]), 連)]

def _兩種(式: str, 旗=0) -> tuple:
    return tuple((re.compile(式.replace('物物', 物), 旗) for 物 in ('[A-Za-z]+', '[A-Za-z]+ [a-z]+')))

def _配(式們: tuple, 句: str):
    不是 = {*字表()['只是有'], *共用.表()['代名詞']}
    return next((m for 式 in 式們 if (m := 式.match(句)) and (末 := m['物'].split()[-1].lower()) not in 不是 and _多數(末)), None)
_幾個一份 = _兩種(f'(?:The |These |Those )?(?P<物>物物) (?P<動>(?:(?:are|were|is|was) )?[a-z]+) (?P<幾>{_數})(?: (?P<又>[a-z]+))? (?:to|{_每}) (?:{_哪一份} )?(?P<份>[a-z]+){_尾}', re.I)
_那裡有 = _兩種(f'There (?:are|were) (?P<幾>{_數}) (?P<物>物物) (?:to|in|on) (?:the|one|an?) (?P<份>[a-z]+){_尾}')
_放幾個 = _兩種(f'(?P<前>[A-Z][A-Za-z. ]*?) (?P<動>[a-z]+) (?P<幾>{_數}) (?P<物>物物) (?:to|{_每}) (?:{_哪一份} )?(?P<份>[a-z]+){_尾}')
_一份裝 = _兩種(f'(?P<幾>{_數}) (?P<物>物物) (?P<動>[a-z]+) (?:in|on|into|onto|at) (?P<一>one|an?) (?P<份>[a-z]+){_尾}', re.I)
_任一個 = re.compile(f'Any (?P<後>(?P<份>[a-z]+) (?P<動>[a-z]+) {_數} .*)$')
_被分開 = _兩種(f'(?P<總>{_數}) (?P<物>物物) (?P<動>(?:(?:are|were) )?[a-z]+)(?P<處>(?: [a-z]+){{0,5}}), (?P<幾>{_數})(?: (?P<又>[a-z]+))? (?P<每>{_每一份})(?P<份>[a-z]+)(?:, until [a-z ]+)?{_尾}', re.I)
_把它分開 = _兩種(f"(?P<主>[A-Z][A-Za-z.' ]*?) (?P<動>[a-z]+)(?: (?:up|out|down))? (?P<總>{_數}) (?P<物>物物)(?P<處>(?: (?:in|on|into|onto|at) [a-z ]+)?), (?P<幾>{_數})(?: (?P<又>[a-z]+))? (?P<每>{_每一份})(?P<份>[a-z]+)(?:, until [a-z ]+)?{_尾}")
_一共幾元 = _兩種(f'(?P<前>(?P<總>{_數}) (?P<物>物物)) (?P<動>(?:(?:are|were) )?[a-z]+) (?:to|for) (?P<錢>{一筆錢}){_尾}', re.I)
_久在前 = re.compile(f'(?:Over|In|During|Within) (?P<久>{_數} {_時}s?),? (?P<身>[A-Za-z].*?\\b{_數}\\b.*?){_尾}')
_速 = f'{_數} [a-z]+(?: [a-z]+)?(?: of [a-z]+)? (?:(?:an?|{_每}) {_時}\\b|in {_數} {_時}s?\\b)'
_小字 = re.compile(f'\\b(?P<動>[a-z]+) (?P<副>out|up)(?= {_速})')
_能 = re.compile(f'\\b(?P<能>can|could) (?P<動>[a-z]+)(?: (?:out|up))?(?= {_速})')
_跨幾天 = re.compile(f'(?<=[a-z]) (?P<介>over|within)(?= {_數} {_時}s\\b)')
_一個多少 = re.compile(f'\\b{_數} (?P<單>[a-z]+?)(?:es|s)(?: of [a-z]+)?(?: [a-z]+)? (?:for|at) {一筆錢} (?P<換>(?:an?|{_每}) (?P=單))\\b')
_同價尾 = re.compile(', all (?:at|for) (?:one|the same) price(?=[.!]?$)')
_一段裡 = re.compile(f'(?<=[a-z]) (?P<換>in one)(?= {_時}\\b)')
_別段花多久 = re.compile(f'(?i)\\bin (?!one\\b|an?\\b|1\\b){_數} {_時}s\\b')
_半句裝 = re.compile(f'(?i)\\b{_數} (?P<物>[a-z]+(?: [a-z]+)?) (?P<動>[a-z]+) (?P<介>in|into|on|onto) (?P<換>an?|one)(?= (?P<份>[a-z]+)(?:[.,!]|$| and ))')
_半句份 = re.compile(f'(?i), (?:with )?{_數} [a-z]+(?: [a-z]+)? (?P<換>to (?:a|an|the|one))(?= (?P<份>[a-z]+)(?:[.,!]|$| and ))')
_半句放 = re.compile(f'(?i)\\b(?P<動>[a-z]+) {_數} [a-z]+(?: [a-z]+)? (?P<換>to (?:a|an|the|one))(?= (?P<份>[a-z]+)(?:[.,!]| and ))')
_一個花 = re.compile(f'\\b[a-z]+s {_數} {_時}s? (?:on|for) (?P<換>one)(?= (?:[a-z]+ )?(?P<份>[a-z]+)[.,!])')
_樣 = '(?:[a-z]+(?:-[a-z]+)* ){0,2}?'
_續 = '(?:,? and (?P<續>[a-z]+ .+?))?'
_夾在後 = re.compile(f"(?P<頭>(?P<主動>[A-Z][A-Za-z' ]*?) (?:(?P<總>{_數}) )?(?P<物>{_樣}[a-z]+)) (?P<幾>{_數}) (?:to|{_每}) (?:{_哪一份} )?(?P<份>{_樣}[a-z]+){_續}{_尾}")
_夾著帶 = re.compile(f"(?P<頭>(?:(?P<主動>[A-Z][A-Za-z' ]*?) )?(?P<總>{_數}) (?P<物>{_樣}[a-z]+)(?: (?:are|were) [a-z]+)?),? with (?P<幾>{_數}) (?P<又>{_樣}[a-z]+) (?:(?:in|on|to|into|at) {_每}|{_寫率}) (?P<份>{_樣}[a-z]+){_尾}", re.I)
_夾著裝 = re.compile(f"(?P<頭>(?P<主動>[A-Z][A-Za-z' ]*?) (?P<物>{_樣}[a-z]+)(?: (?:in|into|on|onto) {_樣}[a-z]+)?), [a-z]+ing (?P<幾>{_數}) (?P<又>{_樣}[a-z]+) (?:(?:in|on|to|into|at) {_每}|{_寫率}) (?P<份>{_樣}[a-z]+){_尾}")
_塞得下 = re.compile(f"(?P<主>[A-Z][A-Za-z' ]*?) (?:can|could) (?:fit|hold) (?P<幾>{_數}) (?P<物>{_樣}[a-z]+) (?:in|on|to|into|at) {_每} (?P<份>{_樣}[a-z]+){_尾}")
_一樣多 = re.compile(f'(?:(?:An?|The) [a-z]+ of )?(?P<總>{_數}) (?P<物>{_樣}[a-z]+) (?:was|were|is|are) [a-z]+ (?:into|among|across|between) (?P<幾>{_數}) (?P<份>{_樣}[a-z]+) of (?:equal|the same) size{_尾}', re.I)
_剩的留著 = re.compile('(?:,? and (?:keeps?|kept) (?:the )?(?:leftover|extra|remaining) [a-z]+(?: for (?:him|her|them)sel(?:f|ves))?|, leaving the (?:extras?|leftovers?|rest)(?: in [a-z ]+)?)(?=[.!]?$)')
_幾組 = f'(?P<組>{_數} (?P<組名>[a-z]+) of {_數} (?P<物>{_樣}[a-z]+))'
_又幾個 = f'(?P<又>{_數}) (?:(?P<多>[a-z]+) )?(?P<又物>{_樣}[a-z]+)(?P<處>(?: (?:by|at|in|on|near|beside|along|against|behind|outside) [a-z ]+)?)'
_組和又 = re.compile(f'(?P<頭>There (?:are|is|were|was)) {_幾組},? (?:and|plus|along with) {_又幾個}{_尾}')
_又和組 = re.compile(f'(?P<頭>There (?:are|is|were|was)) {_又幾個},? (?:and|plus|along with) {_幾組}{_尾}')
_兩批 = re.compile(f'(?P<頭>There (?:are|is|were|was)) {_幾組},? (?:and|plus|along with) (?P<又>{_數}) (?:(?P<多>[a-z]+) )?(?P<又組>[a-z]+ of {_數} {_樣}[a-z]+)(?P<處>(?: (?:by|at|in|on|near|beside) [a-z ]+)?){_尾}')
_排滿了 = re.compile(f'{_幾組} (?:fill|filled|cover|covered|line|lined|take up|took up) (?:the|a|an|its|his|her|their) [a-z ]+?,? (?:and|plus) (?P<又>{_數}) (?:(?P<多>[a-z]+) )?(?P<又物>{_樣}[a-z]+) (?:are|were|is|was) [a-z]+(?P<處> (?:by|at|in|on|near|beside|along|against|behind|outside) [a-z ]+){_尾}', re.I)
_帶幾個一排 = re.compile(f'\\b(?P<前>{_數} (?P<組名>[a-z]+)) with (?P<幾>{_數}) (?P<物>{_樣}[a-z]+) (?:in|on) {_每} (?P<份>[a-z]+)(?=,? (?:and|plus) {_數} (?:extra|more|spare|other|loose|single) )')
_組在前 = re.compile(f'(?P<頭>There (?:are|is|were|was)) {_幾組},? (?:and|but) (?P<後>{_數} (?:of (?:the|them)|{_樣}[a-z]+ (?:are|were|is|was)) .+?){_尾}')
_站幾排 = re.compile(f'(?P<物>[A-Z][a-z]+) (?:stand|stood|sit|are set|were set|are arranged|were arranged|are placed|were placed) in (?P<組>{_數} (?P<組名>[a-z]+) of {_數}),? (?:and|plus) (?P<又>{_數}) (?:more|others?|extra) (?:stand|stood|sit|are|were)(?: [a-z]+)?(?P<處> (?:by|at|in|on|near|beside|along|against) [a-z ]+){_尾}')

def _組和零散(句: str) -> list:
    if (m := (_組和又.fullmatch(句) or _又和組.fullmatch(句))):
        if not _多數(m['又物'].split()[-1]) or m['又物'].split()[-1] in ('rows',):
            return []
        又 = (m['又'], m.start('又'))
        多 = [] if not m['多'] else [(' ', None), _抄(m, '多')]
        甲 = (段([_抄(m, '頭'), (' ', None), _抄(m, '組'), ('.', None)]), [])
        乙 = (段([(m['頭'], None), (' ', None), 又, *多, (' ', None), _抄(m, '又物'), _抄(m, '處'), ('.', None)]), [])
        return [甲, 乙] if m.start('組') < m.start('又') else [乙, 甲]
    if (m := _兩批.fullmatch(句)):
        多 = [] if not m['多'] else [(' ', None), _抄(m, '多')]
        return [(段([_抄(m, '頭'), (' ', None), _抄(m, '組'), ('.', None)]), []), (段([(m['頭'], None), (' ', None), _抄(m, '又'), *多, (' ', None), _抄(m, '又組'), _抄(m, '處'), ('.', None)]), [])]
    if (m := _排滿了.fullmatch(句)) and _多數(m['又物'].split()[-1]):
        多 = [] if not m['多'] else [(' ', None), _抄(m, '多')]
        return [(段([('There are ', None), (m['組'][0].lower() + m['組'][1:], m.start('組')), ('.', None)]), []), (段([('There are ', None), _抄(m, '又'), *多, (' ', None), _抄(m, '又物'), _抄(m, '處'), ('.', None)]), [])]
    if (m := _組在前.fullmatch(句)):
        return [(段([_抄(m, '頭'), (' ', None), _抄(m, '組'), ('.', None)]), []), (段([(m['後'][0].upper() + m['後'][1:], m.start('後')), ('.', None)]), [])]
    if (m := _站幾排.fullmatch(句)):
        物 = m['物'].lower()
        return [(段([('There are ', None), _抄(m, '組'), (' ', None), (物, 0), ('.', None)]), []), (段([('There are ', None), _抄(m, '又'), (' ', None), (物, None), _抄(m, '處'), ('.', None)]), [])]
    return []

def _末(字們: str) -> str:
    return 字們.split()[-1].lower()

def _到動詞(文: str) -> int:
    for m in re.finditer('(?<= )[a-z]+', 文):
        原 = 詞形.動詞原形(m[0]) or ''
        變 = 詞形.動詞變化(原) or {} if 原 else {}
        if m[0] in (變.get('三'), 變.get('過')) or (m[0] == 原 and _多數(文[:m.start()].split()[-1])):
            return m.start()
    return -1

def _夾一份(句: str) -> list:
    m = _夾在後.fullmatch(句) or _夾著帶.fullmatch(句) or _夾著裝.fullmatch(句)
    if not m or not _多數(_末(m['物'])) or _多數(_末(m['份'])) or (_末(m['物']) in 共用.表()['代名詞']) or (not _裝得下(_末(m['份']))):
        return []
    格 = m.groupdict()
    物, 物位, 主 = (m['物'], m.start('物'), '')
    if 格.get('主動'):
        到動 = _到動詞(句[:m.start('總')] if 格.get('總') else m['頭'])
        if 到動 < 0:
            return []
        主, 動完 = (句[:到動 - 1], 到動 + len(句[到動:].split()[0]) + 1)
        if not 格.get('總'):
            物位 = max(動完, 物位)
            物 = 句[物位:m.end('物')]
            if not 物:
                return []
    if 格.get('又') and _末(格['又']) != _末(格['物']) or _原形(_末(m['份'])) in {*map(_原形, m['物'].lower().split())}:
        return []
    幾 = '12' if m['幾'].lower() == 'a dozen' else m['幾'].lower()
    *樣, 份 = m['份'].split()
    前樣 = [(' '.join(樣) + ' ', m.start('份'))] if 樣 else []
    份位 = m.end('份') - len(份)
    if 格.get('總'):
        出 = [(段([(m['總'][0].upper() + m['總'][1:], m.start('總')), (' ', None), _抄(m, '物'), (' are packed into ', None), *前樣, (_複數(_原形(份)), 份位), (' of ', None), (幾, m.start('幾')), (' ', None), (_末(m['物']), None), (f' {_寫每}.', None)]), [])]
    else:
        出 = [(段([(f'{_寫每.title()} ', None), *前樣, (份, 份位), (' has ', None), (幾, m.start('幾')), (' ', None), (物, 物位), ('.', None)]), [])]
    if 格.get('續'):
        出.append((段([(主, 0), (' ', None), _抄(m, '續'), ('.', None)]), []))
    return 出

def _說的是一份(m) -> bool:
    if _原形(m['物'].split()[-1]) == _原形(m['份']):
        return False
    動 = m['動'].split()[-1].lower()
    if re.match(f" {m['每'].split()[0].lower()} (?:an?|the) ", m['處'] or '') and m['每'].split()[0].lower() in ('in', 'on', 'into', 'onto') and (not re.search(_每, m['每'])):
        return False
    return (m['又'] or '').lower() in ('', m['物'].split()[-1].lower()) and (_裝得下(m['份']) or _複數(_原形(m['份'])) in m['處'].split()) and (動 not in 字表()['只是有'] or m['每'].split()[0] == 'to' or re.match(_每, m['每'].strip()))
_一群裡每個 = re.compile(f'(?P<每>(?i:{_每})) (?P<人>[a-z]+) (?P<在>in|on) (?P<群>(?:an?|the|his|her|their) [a-z]+) of (?P<幾>{_數}) (?P<做>[a-z][^.]*)\\.')
_給一群裡每個 = re.compile(f'(?P<做>[A-Z][^.]*? to (?i:{_每}) (?P<人>[a-z]+)) (?P<在>in|on) (?P<群>(?:an?|the|his|her|their) [a-z]+) of (?P<幾>{_數})\\.')

def _一群每個拆開(句: str) -> list:
    if (m := _給一群裡每個.fullmatch(句)) and re.search(f'(?i)\\b{_數}\\b', m['做']) and (not _多數(m['人'])):
        from 語形 import 構詞
        return [(段([('There are ', None), _抄(m, '幾'), (' ', None), (構詞.複數(m['人']), m.start('人')), (' ', None), _抄(m, '在'), (' ', None), _抄(m, '群'), ('.', None)]), []), (段([_抄(m, '做'), ('.', None)]), [])]
    m = _一群裡每個.fullmatch(句)
    if not m or not re.search(f'\\b{_數}\\b', m['做']) or _多數(m['人']):
        return []
    from 語形 import 構詞
    return [(段([('There are ', None), _抄(m, '幾'), (' ', None), (構詞.複數(m['人']), m.start('人')), (' ', None), _抄(m, '在'), (' ', None), _抄(m, '群'), ('.', None)]), []), (段([_抄(m, '每'), (' ', None), (m['人'], None), (' ', None), _抄(m, '做'), ('.', None)]), [])]

def 照句(句: str) -> list:
    if not 句.isascii() or 句.rstrip().endswith('?') or (not re.search(f'(?i)\\b{_數}\\b', 句)):
        return []
    if (出 := _一群每個拆開(句)):
        return 出
    for 式 in (_被分開, _把它分開):
        if (m := _配(式, 句)) and _說的是一份(m):
            物 = m['物'].split()[-1]
            箱 = [(' into ', None), (_複數(_原形(m['份'])), m.start('份')), (' of ', None), ('12' if m['幾'].lower() == 'a dozen' else m['幾'], m.start('幾')), (' ', None), (物, None), (f' {_寫每}.', None)]
            if 式 is _被分開:
                return [(段([_抄(m, '總'), (' ', None), _抄(m, '物'), (' are ', None), ('packed', m.end('動') - len(m['動'].split()[-1])), *箱]), [])]
            return [(段([_抄(m, '主'), (' ', None), ('packs' if m['動'].endswith('s') else 'packed', m.start('動')), (' ', None), _抄(m, '總'), (' ', None), _抄(m, '物'), *箱]), [])]
    if (m := _配(_幾個一份, 句)) and (m['又'] or m['物'].split()[-1]).lower() == m['物'].split()[-1].lower() and _裝得下(m['份']):
        return _每份有(m)
    if (m := _配(_那裡有, 句)) and _裝得下(m['份']) and re.search(' (?:to|in one|on one) ', 句):
        return _每份有(m)
    if (m := _配(_放幾個, 句)) and _裝得下(m['份']) and _換得進去(m):
        return _每份有(m)
    if (m := _配(_一共幾元, 句)) and m['動'].lower() not in 字表()['只是有']:
        return [(段([(m['前'], 0), (f' {_寫價} ', m.start('動') - 1), _抄(m, '錢'), ('.', None)]), [])]
    if (出 := (_夾一份(句) or _組和零散(句))):
        return 出
    if (m := _塞得下.fullmatch(句)) and _多數(_末(m['物'])) and (not _多數(_末(m['份']))):
        return [(段([(f'{_寫每.title()} ', None), _抄(m, '份'), (' has ', None), _抄(m, '幾'), (' ', None), _抄(m, '物'), ('.', None)]), [])]
    if (m := _一樣多.fullmatch(句)) and _多數(_末(m['物'])) and _多數(_末(m['份'])):
        return [(段([(m['總'][0].upper() + m['總'][1:], m.start('總')), (' ', None), _抄(m, '物'), (' are shared equally among ', None), _抄(m, '幾'), (' ', None), _抄(m, '份'), ('.', None)]), [])]
    if (m := _剩的留著.search(句)) and re.search('\\b(?:equally|evenly)\\b', 句[:m.start()]):
        return [(段([(句[:m.start()], 0), (句[m.end():] or '.', m.end())]), [])]
    if (m := _久在前.match(句)) and (not re.search(f'\\b(?:an? {_時}|{_每})\\b', m['身'])):
        return [(段([(m['身'][0].upper(), m.start('身')), (m['身'][1:], m.start('身') + 1), (' in ', None), _抄(m, '久'), ('.', None)]), [])]
    return _換幾個字(句)

def 照題(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    for i, 句 in enumerate(身):
        if (們 := (_夾一份(句) or _組和零散(句) or (照句(句) if _塞得下.fullmatch(句) or _剩的留著.search(句) else []))) and 題.count(句) == 1:
            新 = ' '.join((str(段們) for 段們, _ in 們))
            主 = 主的 if (主的 := (re.match("(An? [a-z ]+)'s ", 句) or [''])[0].removesuffix("'s ")) else 句[:max(_到動詞(句) - 1, 0)]
            下 = re.match('[A-Z][a-z]+\\b', 身[i + 1]) if i + 1 < len(身) else None
            下 = 下 if 下 and {*共用.表()['代名詞'].get(下[0].lower(), '東西').split()} & {'人', '多'} else None
            if 主 and 下 and (len(們) == 1) and str(們[0][0]).startswith(_寫每.title()):
                題 = 題.replace(身[i + 1], re.sub('^An? ', 'The ', 主) + 身[i + 1][下.end():], 1)
            題, 身[i] = (題.replace(句, 新), 新)
    身 = 題文正規.切句(題)[:-1]
    for 句 in 身:
        新 = str(照句(句)[0][0]) if _配(_幾個一份, 句) and 照句(句) else _每一個都(句, 題)
        if 新 and 題.count(句) == 1:
            題 = 題.replace(句, 新)
    題 = _帶幾個一排.sub(lambda m: f"{m['前']} of {m['幾']} {m['物']}" if _原形(m['組名']) == _原形(m['份']) else m[0], _裝滿的就是有(題))
    身 = 題文正規.切句(題)[:-1]
    for m in _小字.finditer(' '.join(身)):
        原 = 詞形.動詞原形(m['動']) or m['動']
        新 = re.sub(f"\\b({re.escape(原)}|{re.escape(m['動'])}) {m['副']}\\b", '\\1', 問)
        if 新 != 問 and 題.count(問) == 1:
            return 題.replace(問, 新)
    return 題
_裝滿幾份 = re.compile(f'(?P<前>[a-z]) (?P<動>fill|fills|filled) (?P<幾>{_數}) (?P<份>{_樣}[a-z]+)(?=[.,]| and | with )')

def _裝滿的就是有(題: str) -> str:
    import 題文正規
    from 基本.查 import 字式
    *身, 問 = 題文正規.切句(題) or ['']
    文 = ' '.join(身)
    們 = [*_裝滿幾份.finditer(文)]
    if len(們) != 1 or 題.count(文) != 1 or re.search(f"(?i)\\b(?:fill|filled|empty|full|{字式('收場時還在的')})\\b", 問 + 文[們[0].end():]):
        return 題
    m = 們[0]
    if not re.search(f"(?i)\\b(?:{_每}) {_樣}{re.escape(_原形(_末(m['份'])))}\\b", 文) or not re.search(f"(?i)\\b(?:{_每}) {_樣}{re.escape(_原形(_末(m['份'])))} (?:has|holds?|contains?|can hold) {_數}\\b|\\b{_數} {_樣}[a-z]+ (?:in|on|{_寫率}) (?:{_每}) ", 文):
        return 題
    裝的 = re.search(f'(?i)\\b(?:{_每}) {_樣}[a-z]+ (?:has|holds?|contains?|can hold) {_數} (?P<物>{_樣}[a-z]+)', 文)
    if 裝的 and re.search(f"{_數} {_樣}{re.escape(_末(裝的['物']))}\\b", 文[:裝的.start()] + 文[裝的.end():m.start()]):
        return 題
    有 = {'fill': 'have', 'fills': 'has', 'filled': 'had'}[m['動']]
    return 題.replace(文, 文[:m.start('動')] + 有 + 文[m.end('動'):], 1)
_他們 = _或(共用.表()['代名詞'])
_問句尾 = f"(?: (?:up|now|in (?:{_或((x for x in 用處的字('全部') if x.isascii()))})|{_或(用處的字('合起來'))}))*"
_問幾個 = re.compile(f'(?i)^(?P<頭>how many) (?P<物>{_樣}[a-z]+) (?:(?:are|were|is|was|will be|have been|had been) (?P<被>[a-z]+)|(?:did|do|does|will|can|could) (?:{_他們}|the [a-z ]+?|[A-Z][a-z]+) (?P<做>[a-z]+)){_問句尾}\\?$')

def 在那裡問(題: str) -> str:
    import 接基本行
    import 題文正規
    from 基本.查 import 動作類
    from 概念 import 每一個裡面
    import 螺旋語 as 語
    import 英文拆接
    原題, 題 = (題, 照題(英文拆接.大數字(題.strip(), 2)))
    *身, 問 = 題文正規.切句(題) or ['']
    問 = re.sub('(?i)(\\bleft(?: over)?) after [a-z]+ing [a-z ]+\\?$', '\\1?', 問)
    if 身 and 問 != 題文正規.切句(題)[-1]:
        return ' '.join([*身, 問])
    m = _問幾個.match(問)
    文 = ' '.join(身)
    另有 = 1 if re.search('(?i)\\d (?:extra|loose|spare) [a-z]+\\b', 文) else 0
    if not m or not 身 or len(re.findall('\\d+(?:\\.\\d+)?', 文)) != 2 + 另有 or re.search(f'(?i)\\b(?:{_字數})\\b', 文):
        return 原題
    動 = 詞形.動詞原形((m['被'] or m['做']).lower()) or (m['被'] or m['做']).lower()
    每份 = [d for d in 語.取欄(每一個裡面.讀全([接基本行.基本行(句) for 句 in 身]), '每份') if d['值'] and d['怎麼'] == '裝']
    if len(每份) != 1 or not _裝得下(_末(每份[0]['底'])):
        return 原題
    問的, 做過 = (_原形(_末(m['物'])), {詞形.動詞原形(w) for w in re.findall('[a-z]+', 文)})
    幾份 = [k for k in re.finditer(f'\\b{_數} (?P<份>{_樣}[a-z]+)', 文) if _原形(_末(k['份'])) == _原形(_末(每份[0]['底'])) and _多數(_末(k['份']))]
    if len(幾份) == 1 and 問的 == _原形(_末(每份[0]['物'])) and (not {*m['物'].lower().split()} & {'extra', 'more', 'other'}) and (動作類(動) in ('做出', '放') or (m['被'] and 動作類(動) == '有') or 動 in 字表()['裝進去']):
        return ' '.join([*身, f"How many {m['物']} are there?"])
    if not 幾份 and 問的 == _原形(_末(每份[0]['底'])) and _裝得下(問的) and (動 in 字表()['裝滿用掉']):
        return ' '.join([*身, f"How many {m['物']} are needed?"])
    return 原題

def 分掉的那一份(題: str) -> tuple:
    import 題文正規
    from 概念 import 認角色
    *身, 問 = 題文正規.切句(題.strip()) or ['']
    for i, 句 in enumerate(身):
        m = 認角色.只分一部分(句)
        if not i or not m or re.fullmatch('\\d+|most|some|part|many|several|a few', m['份'].lower()):
            continue
        問物 = re.match(f'(?i)how many (?P<物>{_樣}[a-z]+) ', 問)
        物 = m['物'] if m['物'] and _多數(m['物']) else _末(問物['物']) if 問物 and m['誰'] == 'them' else ''
        名 = next((w for w in ('Kim', 'Leo', 'Zoe') if w not in 題), '')
        if not 物 or not 名 or (not re.search(f'\\b{物}\\b', ' '.join(身[:i]))):
            return ()
        前, 後 = (' '.join(身[:i]), ' '.join([句[m.end('份'):], *身[i + 1:], 問]))
        句頭 = 句[:m.start('份')]
        return (f"{前} {名} gets {m['份'].lower()} of the {物}. How many {物} does {名} get?", f'{前} {句頭}', 後 if 句頭 else 後)
    return ()
_幾包各幾個 = re.compile(f'(?P<前>.*?\\b(?P<包數>{_數}) (?P<包>[a-z]+))(?: of (?P<裝>{_樣}[a-z]+))? with (?P<幾>{_數}) (?P<物>{_樣}[a-z]+) (?:in|on) {_每} (?P<份>[a-z]+)[.!]?$')
_幾包每包 = re.compile(f'(?P<前>.*?\\b{_數} (?P<包>[a-z]+)) of (?P<幾>{_數}) (?P<物>{_樣}[a-z]+)[.!]?$')
_分成幾堆 = re.compile(f"[A-Z][A-Za-z' ]*? (?P<動>[a-z]+) (?:(?P<代>them|these|those)|(?:all )?(?:of )?(?:the|his|her|their) (?P<物>{_樣}[a-z]+))(?: (?P<副>equally|evenly))? (?:into|among|between|across|in|onto|on) (?P<幾>{_數}) (?P<樣>{_樣})(?P<份>[a-z]+)[.!]?$")
_幾種合著分 = re.compile(f'(?P<甲>{_數} (?P<甲物>{_樣}[a-z]+)) and (?P<乙>{_數} (?P<乙物>{_樣}[a-z]+)) (?:are|were) [a-z]+ (?:equally|evenly) (?:into|among|between|across|in|onto|on) (?P<後>{_數} {_樣}[a-z]+)[.!]?$', re.I)
_一筆帳 = '(?:an?|the|their|its) (?:\\$(?P<錢{0}>\\d+(?:\\.\\d+)?)|(?P<元{0}>\\d+(?:\\.\\d+)?)[ -]dollar) (?P<物{0}>[a-z]+(?: (?!equally|evenly|and)[a-z]+)?)'
_分帳單 = re.compile(f"(?P<誰>(?P<幾人>{_數}) (?:[a-z]+ )?(?P<人>[a-z]+)) (?P<動>[a-z]+) {_一筆帳.replace('{0}', '甲')}(?: and {_一筆帳.replace('{0}', '乙')})?(?:,)? (?P<副>equally|evenly)[.!]?", re.I)
_分東西 = re.compile(f'(?P<幾人>{_數}) (?P<人>[a-z]+) [a-z]+ {_數} {_樣}[a-z]+ (?:equally|evenly)[.!]?', re.I)

def _分的是東西(身: list, 問: str) -> list:
    from 基本 import 多義的
    from 文法部件 import 動向
    if not any((動向(_原形(w)) == '得' for w in re.findall('[a-z]+', 問.lower()))):
        return []
    件 = [m[k] for 句 in 身 if (m := _分帳單.fullmatch(句)) for k in ('物甲', '物乙') if m[k]]
    return [x for x in 件 if set(多義的.候選(_末(x))) & {'東西', '食物', '飲料', '車', '家具', '穿戴'}]

def 分了幾個沒說(題: str) -> str:
    import 題文正規
    from 事實種類 import 分不清, 題目沒說
    from 概念 import 認角色
    *身, 問 = 題文正規.切句(題) or ['']
    if (帳 := _認分帳(身, 問)) and (not 帳[2]):
        raise 分不清(題目沒說(f'分的是 {帳[3]}，多少錢沒說'))
    if (件 := _分的是東西(身, 問)):
        raise 分不清(題目沒說(f"分的是 {'、'.join(件)}，不是錢；每人收到多少錢沒說"))
    m = 認角色.只分一部分(題[:-len(問)] if 問 else 題)
    if m and m['份'].lower() in ('most', 'some', 'part', 'many', 'several', 'a few') and re.search(f'(?i)\\b(?:{_每})\\b', 問):
        raise 分不清(題目沒說(f"{m['份']} of the {m['物'] or m['誰']} 是幾個，沒說"))
    return 題

def _帳(k: str) -> str:
    元, 名 = (f'(?:\\$(?P<錢{k}>\\d+(?:\\.\\d+)?)|(?P<元{k}>\\d+(?:\\.\\d+)?)[ -]dollars?)', '(?!equally|evenly|and\\b)[a-z]+(?: (?!equally|evenly|and\\b|of\\b)[a-z]+)?')
    前 = '(?:(?:an?|the|their|its) )?'
    return f"(?:{前}(?:{元} {名})|{前}{名} of {元.replace(f'錢{k}', f'錢{k}二').replace(f'元{k}', f'元{k}二')})"
_元字 = 'dollars?'

@lru_cache(maxsize=1)
def _分帳的樣子() -> tuple:
    表, 數 = (字表()['分帳'], '\\d+(?:\\.\\d+)?')
    填 = {'誰': f'(?P<誰>{_數} (?:[a-z]+ )?(?P<人>[a-z]+))', '副': '(?:equally|evenly)', '兩筆': f"{_帳('甲')}(?: and {_帳('乙')})?", '一筆': _帳('甲'), '分': f"(?:{_或(用處的字('大家分'))})(?:s|d)?", '是': '(?P<是>[a-z]+)', '是二': '(?P<是二>[a-z]+)', '費用': '(?:the (?:[a-z]+ )?(?P<費>[a-z]+) of )', '每': _每, '元': _元字, '錢甲': f'(?:\\$(?P<錢甲>{數})|(?P<元甲>{數}) {_元字})', '錢乙': f'(?:\\$(?P<錢乙>{數})|(?P<元乙>{數}) {_元字})'}
    排 = lambda 樣: re.compile(re.sub('<([^<>?]+)>', lambda m: 填.get(m[1], m[0]) if 樣[m.start() - 2:m.start()] != '?P' else m[0], 樣.replace('. ', '\\. ')), re.I)
    return (排(表['問']), tuple(((樣.count('. ') + 1, 排(樣 + '[.!]?')) for 樣 in 表['句'])))

def _認分帳(身: list, 問: str) -> tuple:
    from 基本 import 查
    from 概念 import 價錢
    表, (問式, 句式) = (字表()['分帳'], _分帳的樣子())
    if not (q := 問式.fullmatch(問)):
        return ()
    付, 價名 = ((q['付'] or q['付二'] or '').lower(), {*價錢.字表()['價名'], *表['那幾筆']})
    if 付 and 付 not in 表['也是付'] and (查.動作類(_原形(付)) != '交出去'):
        return ()
    文 = ' '.join(身)
    for 幾, 式 in 句式:
        if len(身) != 幾 or not (m := 式.fullmatch(文)) or (not _多數(m['人'])):
            continue
        d = {k: v or '' for k, v in m.groupdict().items()}
        if d.get('費') and _原形(d['費']) not in 價名 or any((d.get(k) and 查.動作類(d[k]) != '是' for k in ('是', '是二'))):
            continue
        錢 = [next((d[f'{頭}{k}{尾}'] for 頭 in ('錢', '元') for 尾 in ('', '二') if d.get(f'{頭}{k}{尾}')), '') for k in '甲乙']
        什麼 = (d.get('什麼') or d.get('什麼二') or '').lower()
        那筆 = [x for x, k in zip(錢, '甲乙') if 什麼 and d.get(f'物{k}', '').lower() == 什麼.split()[-1]]
        if 什麼 == 'it':
            錢 = [] if 錢[1] else 錢
        elif 那筆 or (什麼 and (not all((_原形(w) in 價名 or w in 價名 or w in 用處的字('全部') for w in 什麼.split())))):
            錢 = 那筆
        return (m['誰'], m['人'], [x for x in 錢 if x], 什麼)
    return ()

def 只分那筆(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    return 分帳單(題) if (帳 := _認分帳(身, 問)) and 帳[2] else 題

def 分帳單(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if (帳 := _認分帳(身, 問)) and 帳[2]:
        return ' '.join([*(f'{帳[0]} split {x} dollars equally.' for x in 帳[2]), f'How much does {_寫每} {_原形(帳[1])} pay?'])
    中 = [(i, m) for i, 句 in enumerate(身) if (m := _分帳單.fullmatch(句)) and _多數(m['人'])]
    每個誰 = lambda 人: re.sub(f'\\b(does|did|will|must|should) {_寫每}(?: one| person)? (?=[a-z]+\\?)', f'\\1 {_寫每} {_原形(人)} ', 問)
    if not 中 and len(身) == 1 and (m := _分東西.fullmatch(身[0])) and _多數(m['人']):
        return f"{身[0]} {每個誰(m['人'])}"
    if len(中) != 1 or _分的是東西(身, 問):
        return 題
    i, m = 中[0]
    錢們 = [x for x in (m['錢甲'] or m['元甲'], m['錢乙'] or m['元乙']) if x]
    身[i] = ' '.join((f"{m['誰']} {m['動']} {x} dollars {m['副']}." for x in 錢們))
    return ' '.join([*身, 每個誰(m['人'])])

def _沒分的那筆(題: str, 句: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    帳 = _認分帳(身, 問)
    return f'只分 {帳[3]}，別筆不算' if 帳 and 帳[2] and 帳[3] and (只分那筆(題) != 題) else ''
分帳單.說得出 = _沒分的那筆
_被平分 = re.compile(f'(?:All (?:of )?)?(?:the|his|her|their|these) (?P<物>{_樣}[a-z]+) (?:are|were) [a-z]+ (?P<副>equally|evenly) (?:into|among|between|across|in|onto|on) (?P<幾>{_數}) (?P<樣>{_樣})(?P<份>[a-z]+)[.!]?$', re.I)

def 全部平分(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題.strip()) or ['']
    問的 = re.match(f'(?i)how many (?P<物>{_樣}[a-z]+) (?:.*\\b)?{_每} (?P<份>{_樣}[a-z]+)\\b', 問)
    if not 問的 or not 身 or {*re.findall('[a-z]+', 問.lower())} & {*用處的字('一開始')}:
        return 題
    物, 份 = (_末(問的['物']), {_原形(w) for w in 問的['份'].lower().split()})
    新 = []
    for i, 句 in enumerate(身):
        if (m := _幾種合著分.match(句)) and _末(m['甲物']) == _末(m['乙物']) == 物 and (_原形(_末(m['後'])) in 份):
            新.append(f"There are {m['甲'][0].lower()}{m['甲'][1:]} and {m['乙']}. The {物} are shared equally among {m['後']}.")
        elif i and (m := _被平分.match(句)) and (_末(m['物']) == 物) and (_原形(m['份']) in 份) and _多數(m['份']):
            新.append(f"The {物} are shared equally among {m['幾']} {m['樣']}{m['份']}.")
        elif i and (m := _分成幾堆.match(句)) and (_到動詞(句) == m.start('動')) and (m['副'] or re.search('\\bequal\\b', m['樣'])) and (_原形(m['份']) in 份) and _多數(m['份']) and (m['代'] or _末(m['物']) == 物) and re.search(f'\\b{物}\\b', ' '.join(身[:i])):
            新.append(f"The {物} are shared equally among {m['幾']} {re.sub('equal ', '', m['樣'])}{m['份']}.")
        elif (m := _幾包每包.match(句)) and _多數(m['包']) and _裝得下(m['包']) and _多數(_末(m['物'])):
            新.append(f"{m['前']}. {_寫每.title()} {_原形(m['包'])} has {m['幾']} {m['物']}.")
        elif (m := _幾包各幾個.match(句)) and _原形(m['包']) == _原形(m['份']) and (not m['裝'] or _末(m['裝']) == _末(m['物'])):
            新.append(f"{m['前']}. {_寫每.title()} {m['份']} has {m['幾']} {m['物']}.")
        else:
            新.append(句)
    if 新 == 身 or not any(('shared equally among' in x for x in 新)):
        return 題
    return ' '.join([*新, f"How many {問的['物']} does {_寫每} {問的['份']} get?"])

def _每一個都(句: str, 題: str) -> str:
    好幾個 = lambda 份: bool(re.search(f'\\b{_複數(_原形(份))}\\b', 題.replace(句, '')))
    if (m := _配(_一份裝, 句)) and _平常這樣(m['動']) and 好幾個(m['份']):
        return str(_每份有(m)[0][0])
    if (m := next((m for m in _半句放.finditer(句) if _放(m['動']) and re.search(f"\\b{_複數(_原形(m['份']))}\\b", 題)), None)):
        return 句[:m.start('換')] + f'in {_寫每}' + 句[m.end('換'):]
    換們 = [m for m in _半句裝.finditer(句) if _平常這樣(m['動']) and _多數(m['物'].split()[-1]) and re.search(f"\\b{_複數(_原形(m['份']))}\\b", 題)]
    換們 += [m for m in _一個花.finditer(句) if 好幾個(m['份'])]
    for m in sorted(換們, key=lambda m: -m.start('換')):
        句 = 句[:m.start('換')] + _寫每 + 句[m.end('換'):]
    return 句 if 換們 else ''

def _換得進去(m) -> bool:
    if re.search(f' {_每} [a-z ]+\\W*$', m[0]):
        return False
    return _放(m['動'])

def _放(動: str) -> bool:
    from 基本.查 import 動作類
    原 = 詞形.動詞原形(動.lower()) or 動.lower()
    return 動作類(原) == '放' and 原 != 'add' or 原 in 字表()['裝進去']

def _平常這樣(動: str) -> bool:
    低 = 動.lower()
    return 低 not in 字表()['只是有'] and 詞形.動詞原形(低) == 低 and bool((詞形.動詞變化(低) or {}).get('三'))

def _流出來的(後: str) -> bool:
    from 事實_進出 import 是容量
    return 是容量(後.split()[1])

def _換幾個字(句: str) -> list:
    換們 = []
    if (m := _任一個.match(句)):
        換們.append((0, 3, _寫每.title()))
    for m in _能.finditer(句):
        前 = 句[:m.start()].split()
        單 = bool(前) and (not _多數(前[-1])) and (前[-1].lower() not in 共用.表()['代名詞']) and (' and ' not in 句[:m.start()])
        換們.append((m.start(), m.end(), (詞形.動詞變化(m['動']) or {}).get('三', m['動']) if 單 else m['動']))
    if 換們 and (m := re.search(f' (?:and|while) (?P<誰>[A-Z][a-z]+|(?:the|his|her) [a-z]+) (?:can|could) (?P<動>[a-z]+) {_數}(?=[.!]?$)', 句)):
        換們.append((m.end('誰') + 1, m.end('動'), (詞形.動詞變化(m['動']) or {}).get('三', m['動'])))
    存 = 字表()['存起來']
    for m in re.finditer(f'\\b(?P<存>{_或(存)})(?= {_速})', 句):
        換們.append((m.start(), m.end(), 存[m['存']]))
    換們 += [(m.start('副') - 1, m.end('副'), '') for m in _小字.finditer(句) if not _流出來的(句[m.end():])]
    換們 += [(m.start('介'), m.end('介'), 'in') for m in _跨幾天.finditer(句) if re.search(f'(?i)\\b{_數}\\b', 句[:m.start()])]
    換們 += [(m.start('換'), m.end('換'), _寫每) for m in _一個多少.finditer(句)]
    換們 += [(m.start('換'), m.end('換'), _寫率) for m in _一段裡.finditer(句) if not _別段花多久.search(句) and (前 := re.search(f'(?i)\\b(?P<動>[a-z]+) {_數} [a-z]+$', 句[:m.start()])) and (not 句[:前.start('動')].rstrip().lower().endswith((' a', ' an'))) and 詞形.動詞原形(前['動'].lower()) and (前['動'].lower() not in 用處的字('又一份')) and ((詞形.動詞變化(詞形.動詞原形(前['動'].lower())) or {}).get('過') != 前['動'].lower())]
    換們 += [(m.start(), m.end(), '') for m in _同價尾.finditer(句)]
    換們 += [(m.start('換'), m.end('換'), f'in {_寫每}') for m in _半句份.finditer(句) if _裝得下(m['份'])]
    換們 += [(m.start('換'), m.end('換'), f'in {_寫每}') for m in _半句放.finditer(句) if _裝得下(m['份']) and _放(m['動'])]
    if not 換們:
        return []
    塊, 到 = ([], 0)
    for a, b, 新 in sorted(換們):
        if a < 到:
            continue
        塊 += [(句[到:a], 到), (新, a)] if 新 else [(句[到:a], 到)]
        到 = b
    一小時 = [('每', '1', a + 3) for a, _, 新 in 換們 if 新 == _寫率]
    return [(段([*塊, (句[到:], 到)]), 一小時)]

def 只說都一樣(料) -> bool:
    from 基本.查 import 數是
    同字 = {k for k, w in 料.字.items() if w['原形'] == 'same'}
    if not 同字 or len(料.動) != 1 or any((not 數是(n, '每一個') and n['值'] not in ('all', '1') for n in 料.數)) or any((w['原形'] in ('as', 'not', 'if') for w in 料.字.values())):
        return False
    動 = next(iter(料.動.values()))
    受 = {*料.誰(動['號'], '受')}
    同的 = {m['號'] for m in 料.修 if m['修'].lower() == 'same'}
    跟誰 = any((r['號'] in 受 or (r['號'] == 動['號'] and r['角色'] not in ('主', '受')) for r in 料.角))
    return 動['情形'] == '發生' and 料.類.get(動['號']) in ('有', '是') and bool(料.誰(動['號'], '主')) and bool(受) and (受 <= 同的 | 同字) and (not 跟誰)
