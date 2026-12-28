# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
_表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(項: str, 文: str) -> bool:
    return re.search(f"(?i)\\b(?:{'|'.join(_表[項])})\\b", 文) is not None

def _字們(文: str) -> set:
    import 詞形
    文 = re.sub('(?<=[a-z] )([A-Z])\\b', lambda m: f'代{m[1].lower()}', 文)
    return {詞形.幹(w) or w for w in re.findall('代?[a-z]+', re.sub("['’]s\\b", '', 文.lower()))} - {*_表['不算的字']}

def _比(段: str) -> tuple:
    大, 小 = ('|'.join(sorted(_表[x], key=len, reverse=True)) for x in ('比的字大', '比的字小'))
    乙 = '(?P<乙>(?:(?! and | but | while |[,;.]).)+)'
    for 式 in (f'(?P<甲>.*?)\\b(?P<n>\\d+(?:\\.\\d+)?) (?P<中>(?:[a-z]+ ){{0,3}}?)(?P<比>{大}|{小})\\b(?P<後>(?: [a-z]+){{0,6}}?) (?:than|compared (?:to|with)) {乙}', f'(?P<甲>.*?)\\b(?P<n>\\d+(?:\\.\\d+)?) (?P<中>(?:[a-z]+ )??)(?P<比>past|above|over|ahead of|beyond|below|under|behind|short of) {乙}', f'(?P<甲>.*?)\\b(?P<比>exceed(?:s|ed)?|outnumber(?:s|ed)?|tops|topped|beats?|falls? short of|fell short of) {乙[:-1]}?) by (?P<n>\\d+(?:\\.\\d+)?)(?P<中>)', f'(?P<甲>.*?)\\b(?P<比>{大}|{小})(?P<中>(?: [a-z]+)?) than {乙[:-1]}?) by (?P<n>\\d+(?:\\.\\d+)?)'):
        if (m := re.match(式, 段, re.I)):
            前 = re.split("[,;.] | and (?=[a-z' ]*$)| if | but | while ", m['甲'])[-1]
            if re.search('(?i)\\b(?:one|another|other|first|second)\\b', m['甲']) and re.search('(?i)\\b(?:the other|another|one)\\b', m['乙']):
                return (m['n'], set(), set())
            前 = re.sub(' [a-z]+ ?$', ' ', 前) if len(前.split()) > 1 and 式.startswith('(?P<甲>.*?)\\b(?P<n>') else 前
            甲, 乙字 = (_字們(f"{前} {m['中']} {m.groupdict().get('後') or ''}"), _字們(m['乙']))
            少 = re.fullmatch(f'(?i){小}|below|under|behind|short of|falls? short of|fell short of', m['比'])
            return (m['n'], 乙字 - 甲, 甲 - 乙字) if 少 else (m['n'], 甲 - 乙字, 乙字 - 甲)
    return ()

def _哪個(問: str, 多: set, 少: set) -> str:
    問字 = _字們(問)
    在多, 在少 = (bool(多 & 問字), bool(少 & 問字))
    剩 = ' '.join((w for w in re.findall('[A-Za-z]+', 問) if not _字們(w) & (多 | 少)))
    大, 小 = (_有('大的', 剩), _有('小的', 剩))
    if 大 != 小 and (not (在多 and 小 or (在少 and 大))):
        return '大' if 大 else '小'
    return '' if 在多 == 在少 or 大 != 小 else '大' if 在多 else '小'

def 先換(題: str, 問一題) -> str:
    import 和差的認字
    import 文法還原
    import 題文正規
    from . import 一進一出 as 進出
    題 = 文法還原.直接問(re.sub('\\$ ?(\\d+(?:\\.\\d+)?)', '\\1 dollars', 題.replace('’', "'")))
    if _有('不碰', 題):
        return ''
    *身, 問 = [進出.寫成數字(x.strip()) for x in 題文正規.切句(題) if x.strip()] or ['']
    if (m := re.match('(?i)((?:if|when) .*\\d.*?), ((?:how|what|which|find) .+)$', 問)):
        身, 問 = ([*身, m[1] + '.'], m[2])
    elif (m := re.match('(?i)((?:how|what) .+?),? (?:if|when|given that) (.*\\d.*)\\?$', 問)):
        身, 問 = ([*身, m[2] + '.'], m[1] + '?')
    問 = 和差的認字.問成平句(re.sub('\\b(?:2|two) ([a-z]+s)\\b', '\\1', 問))
    if not 身 or re.search('\\d', 問) or (not 問.endswith('?')) or _有('問差或和', 問):
        return ''
    身 = [re.sub('\\b(?:2|two) (?=(?:[a-z]+ ){0,2}[a-z]+s?\\b)', '兩 ', re.sub('\\b[Pp]air of ', '', x)) for x in 身]
    if len(re.findall('\\d+(?:\\.\\d+)?', ' '.join(身))) != 2 or re.search('\\b(?!(?:[Tt]ogether|[Aa]ltogether|[Cc]ombined|all|total)\\b)\\w+, (?:the )?\\w+,? and (?:the )?\\w+', ' '.join(身)):
        return ''
    問數 = re.match('(?i)how many ((?:[a-z]+ ){0,3}?)(?:is|are|was|were|do|does|did|has|have|in|on)\\b', 問)
    數的 = _字們((問數[1] if 問數 else '') + ' ' + ' '.join(re.findall('\\d+(?:\\.\\d+)? ([a-z]+)', ' '.join(身))))
    for 段們 in _切法(身):
        for 和段, 差段 in (段們, 段們[::-1]):
            和 = re.findall('\\d+(?:\\.\\d+)?', 和段)[0]
            差, 多, 少 = _比(差段.replace('兩 ', '')) or ('', set(), set())
            多, 少 = (多 - 數的, 少 - 數的)
            if not 差 and _有('差', 差段):
                差 = re.findall('\\d+(?:\\.\\d+)?', 差段)[0]
            if not 差 or _比(和段) or _有('差', 和段):
                continue
            和字 = _字們(和段)
            重 = {w for w in 和字 if len(re.findall(f'(?i)\\b{w}(?:s|es)?\\b', 和段)) > 1}
            多, 少 = (多 - 重, 少 - 重)
            甲鍵, 乙鍵 = ('|'.join(map(re.escape, x & 和字)) for x in (多, 少))
            兩邊都有 = bool(甲鍵 and 乙鍵 and re.search(f'(?i)\\b(?:{甲鍵})\\w*\\b[^,;]* and [^,;]*\\b(?:{乙鍵})|\\b(?:{乙鍵})\\w*\\b[^,;]* and [^,;]*\\b(?:{甲鍵})', 和段))
            if bool(甲鍵) != bool(乙鍵) or (甲鍵 and (not 兩邊都有)) or (not (兩邊都有 or _有('和', 和段) or ((_有('兩個一起', 和段) or '兩 ' in 和段) and 多 | 少))) or ((多 or 少) and (not (兩邊都有 or (多 and 少) or re.search('(?i)\\bother\\b', 差段)))):
                continue
            哪 = _哪個(re.sub('(?i)^how many [a-z]+', '', 問), 多, 少)
            if 哪 and float(差) <= float(和):
                import 標準問
                名們 = {x['名'] for x in 標準問.數們(f'{和段} {差段}')} - {'', 'dollar', 'number', 'one'}
                if '.' not in 和 + 差 and (int(和) - int(差)) % 2 and any((not 標準問.單位名(x) for x in 名們)):
                    return ''
                return _寫(和, 差, 哪)
    return ''

def _切法(身: list):
    有數 = [x for x in 身 if re.search('\\d', x)]
    if len(有數) == 2:
        yield 有數
    elif len(有數) == 1:
        句 = 有數[0]
        if len(re.findall('\\d+(?:\\.\\d+)?', 句)) != 2:
            return
        一, 二 = re.finditer('\\d+(?:\\.\\d+)?', 句)
        for m in re.finditer('[;,] (?:and |but |while |with |where )?| (?:and|but|while|where|with) ', 句):
            if 一.end() <= m.start() and m.end() <= 二.start():
                yield [句[:m.start()], 句[m.end():]]

def _寫(和: str, 差: str, 哪: str) -> str:
    物 = 'dollars' if '.' in 和 + 差 or (float(和) + float(差)) % 2 else 'marbles'
    return f"Ann and Ben have {和} {物} in all. Ann has {差} more {物} than Ben. How many {物} does {('Ann' if 哪 == '大' else 'Ben')} have?"
