# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
_記 = {'<數>': '\\d+(?:\\.\\d+)?', '<份>': '(?:\\d+/\\d+|\\d+(?:\\.\\d+)?(?:%| percent)|(?:(?i:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:-[a-z]+)?|(?i:ten|fifteen)) percent|(?i:an?|one|two|three|four|five|six|seven)[ -](?:half|halves|thirds?|fourths?|quarters?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)|(?i:half))', '<名>': '(?!(?:How|What|There|The|In|On|At|Now|Then|Left|Each)\\b)[A-Z][a-z]+', '<物>': '(?:(?!and\\b|than\\b|are\\b|is\\b|more\\b|fewer\\b|of\\b)[a-z]+ )?(?!and\\b|than\\b|are\\b|is\\b|more\\b|fewer\\b|of\\b)[a-z]+', '<詞>': '(?!are\\b|were\\b|is\\b|was\\b|there\\b|sit\\b|lie\\b|stand\\b)[a-z]+', '<錢>': '(?:\\$\\d[\\d,]*(?:\\.\\d+)?|\\d+(?:\\.\\d+)? (?:dollars?|cents?))', '<誰>': '(?:(?!(?:How|What|There|In|On|At|Now|Then|Left|Each|If)\\b)[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|[Yy]ou|(?:[Tt]he|[Aa]n?) [a-z]+(?: [a-z]+)??)'}

@lru_cache(1)
def _表() -> dict:
    import 單位換算
    d = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
    量單 = {'<量單>': '(?:' + '|'.join(sorted((w for w in 單位換算.英文單位們() if 單位換算.單位(w).dim[:2] in ('重量', '容量', '體積') and w.isalpha()), key=len, reverse=True)) + ')'}
    頭話 = '(?:First|Finally|Then|Next|So|One day|After that|Later),? |[A-Z][a-z]+ing [^,.]*, |[A-Z][a-z]+ [^,.]*, (?=[A-Z][a-z]+ (?:decided|wanted))'
    背景 = [re.compile(x.replace('<頭話>', 頭話).replace('<誰們>', "(?:(?:The|A|An|His|Her|Their|My) [a-z]+(?: [a-z]+)?|[A-Z][A-Za-z.']+(?: [A-Z][a-z]+)?)(?: and (?:(?:his|her|their|the) )?[A-Za-z]+(?: [a-z]+)?)?")) for x in d['背景']]
    return {'背景': 背景, '背景不算': set(d['背景不算']), '分先後的字': d['分先後的字'], '寫法': [(re.compile(式), 出) for 式, 出 in d['寫法']]} | {k: [(re.compile(re.sub('(?<!\\?P)(?:' + '|'.join([*_記, *量單]) + ')', lambda m: {**_記, **量單}[m[0]], 式) + ('' if k == '問句' else '\\.')), 出, *別處) for 式, 出, *別處 in d[k]] for k in ('敘述', '問句')}
_多少錢一個 = re.compile('(?i)\\b([a-z]+) (?:costs?|is|sells for) (?:\\$ ?\\d|\\d[\\d.]* (?:dollars?|cents?))')
_那一樣 = re.compile('(?i)\\bthe (?:[a-z]+ )?([a-z]+)\\b')

def 照題(題: str) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題):
        return 題
    for 式, 出 in _表()['寫法']:
        題 = 式.sub(出, 題)
    句們 = 題文正規.切句(題)
    if len(句們) < 2 and (not 題.endswith('?')):
        return 題
    句們 = _拿掉背景(句們)
    新, 前 = (list(句們), {})
    for i, 句 in enumerate(句們):
        哪 = '問句' if 句.endswith('?') else '敘述'
        別 = ' '.join(句們[:i] + 句們[i + 1:])
        新[i] = _到底(句, 哪, 別, 前)
    if 新 == 題文正規.切句(題):
        return 題
    from . import 照順序配
    return 照順序配.第幾個補名字(' '.join(新))

def _拿掉背景(句們: list) -> list:
    import 句子成分
    import 英文拆接
    留, 名 = ([], '')
    for i, 句 in enumerate(句們):
        字們 = re.findall('[a-z]+', 句.lower())
        if i < len(句們) - 1 and 句.endswith('.') and (not re.search('\\d', 英文拆接.大數字(句, 1))) and (not _表()['背景不算'] & set(字們)) and any((x.fullmatch(句[:-1]) for x in _表()['背景'])) and (not _說是哪一樣(句, 句們)):
            人 = [w for w in re.findall('\\b[A-Z][a-z]+\\b', 句) if 句子成分.是人名(w)]
            名 = 人[0] if len(set(人)) == 1 else 名 if not 人 else ''
            continue
        if 名 and re.match('(?:He|She) ', 句):
            句 = 名 + 句[句.index(' '):]
        名 = ''
        留.append(句)
    return 留 if len(留) > 1 else 句們

def _說是哪一樣(句: str, 句們: list) -> bool:
    有價 = {m[1].lower() for x in 句們 if x is not 句 for m in _多少錢一個.finditer(x)}
    return len(有價) > 1 and any((w.lower() in 有價 for w in _那一樣.findall(句)))

def _到底(句: str, 哪: str, 別: str, 前: dict, 深: int=6) -> str:
    import 題文正規
    from . import 語序放正
    放 = 語序放正.放正(句)
    if not 深 or (下 := (放 if 放 != 句 else _換(句, 哪, 別, 前))) == 句:
        return 句
    return ' '.join((_到底(x, '問句' if x.endswith('?') else '敘述', 別, 前, 深 - 1) for x in 題文正規.切句(下)))

def _別處有(丟: str, 別: str) -> bool:
    import 文法部件
    import 詞形
    字們 = {w for w in re.findall('[a-z]{3,}', 丟.lower())} - {'for', 'the', 'during', 'his', 'her', 'their', 'with', 'and', 'some', 'was', 'were', 'had', 'while', 'that', 'from'}
    別們 = set(re.findall('[a-z]{3,}', 別.lower()))
    if 字們 & 別們 or {詞形.幹(w) or w for w in 字們} & {詞形.幹(w) or w for w in 別們}:
        return True
    先後 = set(_表()['分先後的字'])
    from 讀者寫行 import 字表 as 共用
    哪天 = set(共用()['哪天的字'])
    是時 = lambda 們: any((w in 先後 or w in 哪天 or '時間' in 文法部件.型別(w) for w in 們))
    if 字們 & 先後 or (是時(字們) and 是時(別們)):
        return True
    頭 = re.match('[A-Za-z]+', 丟)[0].lower()
    return 頭 in ('at', 'in', 'on', 'for', 'during', 'over') and bool(re.search(f'(?i)\\b{頭} (?:the|an?|his|her|their|its)\\b|(?:^|[.?!] )(?:At|In|On|For|During) ', 別))

def _是做事的(字: str) -> bool:
    import 文法部件
    return 文法部件.主型(_變(字, '單')) in ('人', '一群人', '動物')

def _各做各的(動: str) -> bool:
    import 詞形
    from 基本.查 import 動作類
    return 動作類(詞形.動詞原形(動) or 動) not in ('是', '不明', None)

def _變(字: str, 怎麼: str) -> str:
    import 詞形
    if 怎麼 == '一個':
        變 = 詞形.動詞變化(詞形.動詞原形(字) or 字) or {}
        return str(變.get('三') or '') if 變.get('原') == 字 and 變.get('過') != 字 else 字
    from 還剩幾個要做 import _單數
    if 怎麼 == '單':
        return _單數(字)
    if 怎麼 == '眾':
        return {'is': 'are', 'was': 'were'}.get(字, 字)
    if 怎麼 == '複':
        import 詞形通用
        return 詞形通用.生(_單數(字), 'n', '複') or ''
    if 怎麼 == '大':
        return 字[:1].upper() + 字[1:]
    if 怎麼 == '頭小':
        return 字[:1].lower() + 字[1:]
    if 怎麼 == '小':
        return 字.lower()
    if 怎麼 == '那':
        return re.sub('^(?:[Aa]n?|[Tt]he) ', 'The ', 字)
    if 怎麼 == '那小':
        return re.sub('^(?:[Aa]n?|[Tt]he) ', 'the ', 字)
    if 怎麼 in ('其餘', '多出'):
        from fractions import Fraction
        剩 = 100 - (Fraction(字[:-1]) if 字.endswith('%') else Fraction(字) * 100)
        剩 = -剩 if 怎麼 == '多出' else 剩
        return f'{剩}%' if 剩 > 0 and 剩.denominator == 1 else ''
    if 怎麼 == '主小':
        return {'him': 'he', 'her': 'she', 'them': 'they'}.get(字.lower(), 字)
    if 怎麼 == '主':
        return {'him': 'He', 'her': 'She', 'them': 'They'}.get(字.lower(), 字[:1].upper() + 字[1:])
    if 字.lower() == 'have':
        return 詞形.動詞變化('have')[怎麼]
    if not 詞形.查動詞(字.lower()):
        return ''
    表 = 詞形.動詞變化(詞形.動詞原形(字.lower()) or 字.lower()) or {}
    return str(表.get(怎麼) or '')

def _換(句: str, 哪: str, 別: str='', 前: dict | None=None) -> str:
    import 英文拆接
    前 = {} if 前 is None else 前
    for 文 in dict.fromkeys((句, 英文拆接.大數字(句, 2))):
        for 式, 出, *別處 in _表()[哪]:
            if not (m := 式.fullmatch(文)):
                continue
            格 = {k: v or '' for k, v in m.groupdict().items()}
            if 別處 and (not (別處有 := _別處這樣說(別處[0], 格, 別))):
                continue
            格 |= 別處有 if 別處 else {}
            if 別處 and 格.get('樣') and 格.get('物') and _是另一種(格['樣'], 格['物']):
                continue
            格.setdefault('有', 'had' if 格.get('是', '').startswith('w') else 'has')
            格.setdefault('做', 'did' if 格.get('是', '').startswith('w') else 'do' if re.match('the|they', 格.get('誰', '')) and 格['誰'].endswith(('s', 'they')) else 'does')
            if (丟 := 格.get('丟')) and (re.search('\\d|\\b(?:half|twice|each|every|per|doubl(?:e|es|ed|ing)|tripl(?:e|es|ed|ing)|halv(?:e|es|ed|ing))\\b', 英文拆接.大數字(丟, 1)) or _別處有(丟, 別 + ' ' + 文.replace(丟, ' ', 1))):
                continue
            if (人 := 格.get('故事裡的')) and 人.lower() not in ('him', 'her', 'them') and (not re.search(f'(?i)\\b{re.escape(人)}\\b', 別)):
                continue
            if (同 := 格.get('問的也是')) and (not re.search(f'(?i)\\bhow many (?:[a-z]+ )?{同}\\b', 別)):
                continue
            if (做 := 格.get('做的人')) and (not all((_是做事的(x.split()[-1]) for x in re.split(',? and |, ', 做)))):
                continue
            if (做 := 格.get('各做')) and (not _各做各的(做)):
                continue
            if '記物' in 格 and (not re.search('(?i)\\bhow (?:many|much|big|large)\\b[^?]*\\beach\\b', 別)):
                continue
            if 格.get('各組') and (not re.search(f"(?i)\\beach {格['各組']}\\b", 別)):
                continue
            if '{前物' in 出 and (not 前.get('物')):
                continue
            if len((地 := 格.get('地', '').split())) > 3 and 格.get('後'):
                import 詞形
                動形 = lambda w: (詞形.查動詞(w) or {}).get('形')
                if 地[-1] in ('is', 'are', 'was', 'were', 'has', 'have', 'had') or (動形(地[-1]) in ('原', '三', '過') and (not 動形(格['後'].split()[0]))):
                    格.update(地=' ' + ' '.join(地[:-1]), 後=f"{地[-1]} {格['後']}")
            try:
                寫 = re.sub('\\{([^{}|]+)(?:\\|([^{}]+))?\\}', lambda x: _格(前.get('物', '') if x[1] == '前物' else 格[x[1]], {'時': '過' if re.match('w|did', 格.get('是', '')) else '三'}.get(x[2], x[2])), 出)
            except LookupError:
                continue
            if '記物' in 格:
                前['物'] = 格['記物']
            return re.sub('\\b(?:in all|in total|altogether) in all\\b', 'in all', 寫) + ('' if 哪 == '問句' else '.')
    return 句

def _是另一種(甲: str, 乙: str) -> bool:
    import 詞形
    from 常識.兩半 import 另一種
    return 另一種(詞形.單(甲) or 甲, 'student') == (詞形.單(乙) or 乙)

def _別處這樣說(式: str, 格: dict, 別: str) -> dict | None:
    try:
        式 = re.sub('\\{([^\\W\\d]+)(?:\\|([^\\W\\d]+))?\\}', lambda x: re.escape(_格(格[x[1]], x[2])), 式)
    except LookupError:
        return None
    m = re.search(式, 別)
    return {'別處': '有', **{k: v or '' for k, v in m.groupdict().items()}} if m else None

def _格(字: str, 怎麼) -> str:
    if 怎麼 == '空':
        return 字 and 字 + ' '
    if 怎麼 == '大空':
        return 字 and 字.strip().capitalize() + ' '
    if 怎麼 and (not (字 := _變(字, 怎麼))):
        raise LookupError
    return 字
