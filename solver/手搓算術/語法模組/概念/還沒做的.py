# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 詞形

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(文: str, 們) -> bool:
    return any((re.search(f'(?i)(?<![\\w-]){re.escape(w)}(?![\\w-])', 文) for w in 們))

def _原形(w: str) -> str:
    頭, _, 尾 = w.partition(' ')
    return ' '.join((x for x in (詞形.動詞原形(頭) or 頭, 尾) if x))

def _動詞(w: str) -> bool:
    return bool(詞形.查動詞(w)) or w.endswith('ed')

def _過去樣(w: str) -> bool:
    return w not in 字()['看起來像做過'] and _動詞(w) and ((詞形.動詞變化(_原形(w)) or {}).get('過') == w)

def _問的(問: str) -> tuple:
    低 = 問.lower().rstrip('?.')
    沒 = re.search('\\bun([a-z]+)\\b', 低)
    沒 = 沒 and _動詞(沒[1]) and _原形(沒[1])
    沒 = 'finish' if 沒 in ('touch', 'do') else 沒
    沒 = 沒 or next((_原形(w) for w in re.findall("\\b(?:not|n't|yet)(?: yet)?(?: been)? ([a-z]+)\\b", 低) if _過去樣(w)), '')
    夠 = bool(沒) or _有(低, 字()['問還沒做的']) or bool(re.search('\\bbefore (?:he|she|they|it|[a-z]+) (?:finish|complete|reach)', 低))
    if not 夠 and (not _有(低, 字()['看全部那句才算'])):
        return None
    if re.search('\\bdid (?:[a-z]+ )?(?:he|she|they|it|[a-z]+) (?!need|have|still|not|yet|want|plan)[a-z]+\\b', 低) and (not re.search('\\b(?:left|remain|still|yet|not|short|need|to)\\b', 低)):
        return None
    if re.search('\\b(?:how many more|how much)\\b.*\\bthan\\b|\\bhow (?:long|old|tall)\\b|\\bhow much\\b', 低) or re.search('\\b(?:has|have|did|had) (?:he|she|they|[a-z]+) (?:already |so far )', 低):
        return None
    物 = re.search('(?:how many|number of) (?:more |of the |other )?((?:[a-z-]+ )*?[a-z-]+)(?= (?:are|is|do|does|did|has|have|had|still|remain|remains|left|must|will|should|that|need|needs|short|of|to|yet|not|can)\\b|$)', 低)
    if not 物 and (not re.search('\\bhow far\\b.*\\bfrom\\b|\\bhow many (?:more )?(?:are|is|do|does|did|has|have|still|remain|must)\\b', 低)):
        return None
    動 = 沒 or next((m[1] if 式.startswith('\\bto (') else _原形(m[1]) for 式 in ('\\bto be ([a-z]+)\\b', '\\b(?:not|yet)(?: yet)?(?: been)? ([a-z]+)\\b', '\\bto ([a-z]+)\\b', '\\bneed ([a-z]+ing)\\b', '\\b(?:must|should) (?:\\w+ ){1,2}([a-z]+)$') if (m := re.search(式, 低)) and _動詞(m[1]) and (m[1] not in ('be', 'been', 'yet', 'the', 'go'))), '')
    return (' '.join((w for w in (物[1] if 物 and 物[1].split()[0] not in ('are', 'do', 'does', 'did', 'has', 'have', 'still', 'more') else '').split() if not (沒 and w.startswith('un')))), 動, 夠)

def 照題(題: str) -> str:
    if not (認 := _認(題)) or not 認['全'] or (not 認['做']) or 認['沒做的人']:
        return 題
    全, 動 = (認['全'], 認['動'] if 認['動'] and 認['動'] not in ('arrive', 'go', 'finish', 'complete', *字()['不是做了']) else 'finish')
    if 認['問全部'] and len(re.findall('\\b(?:ha[sd]|have|needs?|needed) to\\b', 題)) > 2:
        return 題
    if 認['問全部']:
        return f'There are {全} tasks. How many tasks are there?'
    過, 叫 = (('finish', 'finished'), 'tasks') if 動 == 'finish' else _讀得懂的(動, 認['做'][0], 認['物'])
    return ' '.join([f'The workers need to {過[0]} {全} {叫}.', *(f'The workers {過[1]} {n} {叫}.' for n in 認['做']), f'How many {叫} are left to {過[0]}?'])

def 缺什麼(題: str) -> str:
    if not (認 := _認(題)) or 認['問全部']:
        return ''
    if 認['沒做的人']:
        return f"題目沒說 {認['沒做的人']} 做了幾個"
    if not 認['全']:
        from .塗掉幾成 import 塗
        if any((0 < x[0] < 1 for x in 塗(題)[1])):
            return ''
        return f"題目沒說一共有幾個 {認['物']}"
    if not 認['做']:
        from .塗掉幾成 import 塗
        if any((0 < x[0] < 1 for x in 塗(題)[1])):
            return ''
        return f"題目沒說 {認['物']} 做好了幾個"
    return '做好的比全部還多，數對不起來' if sum(map(int, 認['做'])) > int(認['全']) else ''

def _認(題: str) -> dict:
    import 接基本行
    import 換了還分得出
    import 英文拆接
    import 題文正規
    from 還剩幾個要做 import _單數, _名們
    *身, 問 = 題文正規.切句(換了還分得出.換成數字(英文拆接.大數字(題))) or ['']
    if not 身 or 接基本行.中文題(題):
        return {}
    問全部 = re.fullmatch('(?i)(how many .*?)(?:did|does|do) (\\w+ )(?:have|need) (to \\w+) (?:in all|altogether|in total|at first|originally)\\?', 問)
    if not (問的 := _問的(f'{問全部[1]}does {問全部[2]}still have {問全部[3]}?' if 問全部 else 問)):
        return {}
    物, 動, 夠 = 問的
    文 = ' '.join(身)
    if any((w.startswith('un') and _原形(w[2:]) == (動 or '') for w in re.findall('[a-z]+', 文.lower()))):
        return {}
    if re.search('[%$/]|\\d\\.\\d|\\d:\\d|\\d [a-z]+ an? [a-z]+', 文) or re.search('\\d', 問) or _有(文, 字()['還有別的算法']):
        return {}
    數們 = [m for m in re.finditer('(?<![\\w.-])\\d+(?![\\w]|\\.\\d)', 文)]
    數們 = 數們[:1] + [m for m in 數們[1:] if m[0] != 數們[0][0] or not re.search('\\bof the $', 文[:m.start()])]
    if not 數們:
        return {}
    段們 = _分段(文)
    全, 全的 = (數們[0], _後面的東西(文, 數們[0].end()))
    物 = 物 or 全的
    頭 = _單數(物.split()[-1]) if 物 else ''
    if not 頭 or 頭 not in {_單數(w) for w in 全的.split()}:
        return {}
    全句, 全前 = next(((s, 文[a:全.start()]) for a, b, s in 段們 if a <= 全.start() < b))
    if re.search('(?i)\\b(?:area|volume|perimeter)(?: of)? $', 全前):
        return {}
    if len(數們) == 1 and 夠 and 動 and (_原形(_做了什麼(全前, '')) == 動):
        return {'全': '', '做': [全[0]], '物': 物, '動': 動, '問全部': False, '沒做的人': ''}
    if (len(數們) == 1 or not 夠) and (not _有(全句, 字()['是要做完的'])) and (not any((詞形.動詞原形(w) == w for w in re.findall('\\bto ([a-z]+)\\b', 全句) if w != 'the'))):
        return {}
    名 = lambda t: {w for w in _名們(t + ' x') if w not in ('Ms', 'Mr', 'Mrs', 'Dr')}
    做的, 誰們, 上一個 = ([], 名(文[:全.start()]), '')
    for 前, m in zip(數們, 數們[1:]):
        a, b, 段 = next((x for x in 段們 if x[0] <= m.start() < x[1]))
        的 = _後面的東西(文, m.end())
        if 文[m.end():m.end() + 1] == '-':
            return {}
        if 的 and 頭 not in {_單數(w) for w in 的.split()}:
            return {}
        中間 = 文[max(a, 前.end()):m.start()]
        做 = _做了什麼(文[a:m.start()], 文[m.end():b]) or (上一個 if not any((w in ('has', 'have', 'had', 'is', 'are') or _過去樣(w) for w in re.findall('\\b[a-z]+\\b', 中間))) else '')
        上一個 = 做
        if _原形(做) in 字()['做了也不算'].get(動, ()):
            continue
        if not 做 or _是別件事(_原形(做), {動, *re.findall('\\b(?:to|of) ([a-z]+)\\b', 全句)}):
            return {}
        if re.search("(?i)\\bnot\\b|n't|^(?:and |but |then )?(?:his|her|their|its|my) [a-z]+ [a-z]+ $", 文[a:m.start()]):
            return {}
        做的.append(m[0])
        誰們 |= 名(文[a:m.start()])
    if any((re.search('\\d', s) is None and re.search('(?i)\\b(?:more|lost|added|canceled|cancelled|all)\\b', s) for _, _, s in 段們)):
        return {}
    沒提過 = ''.join(sorted(名(問) - 名(文))[:1])
    if not 沒提過 and len(誰們 | 名(問)) > 1:
        return {}
    return {'全': 全[0], '做': 做的, '物': 物, '動': 動, '問全部': bool(問全部), '沒做的人': 沒提過}

def _是別件事(做: str, 要做的: set) -> bool:
    import 文法部件
    向 = 文法部件._主線的動向().get(做)
    return 做 not in 要做的 and (not any((做 in 字()['做了就算'].get(w, ()) for w in 要做的))) and (做 in 字()['不是做了'] or (向 in ('得', '失') and 向 not in {文法部件.動向(_原形(w)) for w in 要做的 if w}))

def _分段(文: str) -> list:
    界 = [0, *(m.end() for m in re.finditer('[.;:]\\s+|,\\s+(?=and |but |so )|\\s(?=and (?:has|have|had|already|[a-z]+ed)\\b)|,\\s+(?=[a-z]+ (?:has|have|had)\\b)', 文)), len(文)]
    return [(a, b, 文[a:b]) for a, b in zip(界, 界[1:]) if a < b]

def _後面的東西(文: str, 位: int) -> str:
    m = re.match('(?:-|\\s+)((?:[A-Za-z-]+\\s*)*)', 文[位:])
    出 = []
    for w in m[1].split() if m else []:
        if w.lower() in 字()['後面不是東西']:
            break
        出.append(w.lower())
        if 文[位:位 + 1] == '-':
            break
    return ' '.join(出[:3])

def _做了什麼(前: str, 後: str) -> str:
    if (m := re.search('(?i)\\b(?:has|have|had)?\\s*(?:already |so far |just )?([a-z]+)( off| up| out)?(?: another| about)?\\s*$', 前)):
        if m[1].lower() not in ('and', 'the', 'of', 'are', 'is') and _動詞(m[1].lower()):
            return f"{m[1]}{m[2] or ''}".lower()
    if (m := re.match('\\s*(?:[a-z-]+ )*?(?:of them |of the [a-z]+ )?(?:are|is|were|was|have been|has been|have|has) (?:already |now |all )?(in place|ready|here|[a-z]+)\\b', 後)):
        return 'done' if m[1] in ('in place', 'ready', 'here', 'done') else m[1] if _動詞(m[1]) else ''
    return next((w for w in re.findall('[a-z]+', 後) if _過去樣(w)), '')

def _讀得懂的(動: str, 數: str, 物: str) -> tuple:
    import 接基本行
    import 移轉字
    import 螺旋語 as 語
    過 = f'{動}ed' if 動.endswith('ss') else (詞形.動詞變化(動) or {}).get('過') or ''
    行 = 接基本行.基本行(f'The workers {過} {數} {物}.') if 過 else []
    搬的 = {w for 們 in 移轉字.字.values() for w in (們 if isinstance(們, (list, dict)) else ())}
    型 = {d['型別'] for d in 語.取欄(行, '詞') if d['原字'] in 物.split()[-1:]}
    if 過 and ' ' not in 動 and (動 not in 搬的) and {d['類'] for d in 語.取欄(行, '類')} & {'做', '做出'} and ('容器' not in 型) and 型 and (not 型 & {'度量', '時間', '不明'}):
        return ((動, 過), 物)
    return (('finish', 'finished'), 'tasks')
