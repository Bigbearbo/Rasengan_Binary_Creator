# -*- coding: utf-8 -*-
import re
import 螺旋語 as 語
from 事實種類 import 拿
_不影響 = ('做量', '率', '價', '做')
_這週 = re.compile('(?i)\\s*\\b(?:(?:this|last) (?:week|month|year|morning|afternoon|evening|season)|today|yesterday|tonight)\\b')

def _挑時候(問句: str) -> list:
    import 到哪
    from 概念 import 集合帳
    那時, 剩 = 到哪.那時候做的(問句.replace('’', "'"))
    出 = [(剩, True)] if 那時 else []
    起初 = '|'.join(sorted((w for w in 集合帳._起初的字 if w.isascii()), key=len, reverse=True))
    if (沒 := re.sub(f'(?i)\\s*\\b(?:{起初}|at first|at the beginning|in the beginning)\\b', '', 問句)) != 問句:
        出.append((沒, False))
    if (沒 := re.sub('(?i)\\s*\\b(?:on|in|during) (?:the )?(?:first|second|third|last) (?:day|week|month|year|hour|half|game|round)\\b', '', 問句)) != 問句:
        出.append((沒, True))
    return 出

def _事們(表: str) -> list:
    填 = {d['代號']: d['填'] for d in 語.取欄(表.splitlines(), '填') if '代號' in d and '填' in d}
    出 = []
    for 行 in 表.splitlines():
        if (m := re.match('\\((\\S+) \\S+ t\\d+ (.+)\\)$', 行.strip())):
            格 = [填.get(x, x) for x in re.findall('"[^"]*"|\\([^()]*\\)|\\S+', m[2])]
            出.append((m[1], 格, 行))
    return 出

def _有的(格: list, 物: str) -> list:
    return [格[i + 1] for i in range(len(格) - 1) if 格[i] == 物 and re.fullmatch('\\d+(?:[./]\\d+)?', 格[i + 1])]

def _說得出(數: str, 第幾句: int, 事們: list, 新答: str='', 名: dict={}, 還在=()) -> bool:
    if not any((數 in 格 for _, 格, _ in 事們)):
        return any(('沒發生' in 行 and re.match(f'\\(\\S+ S{第幾句}\\.', 行.strip()) for _, _, 行 in 事們))
    問種, 問 = next(((種, 格) for 種, 格, _ in reversed(事們) if 'x' in 格), ('', None))
    有 = [(種, 格, 行) for 種, 格, 行 in 事們 if 數 in 格]
    if 問 is None:
        return False
    問的 = [x for x in 問 if x not in ('x', '外', '_')]
    for 種, 格, 行 in 有:
        if 種 in _不影響 or '沒發生' in 行 or any((f' {段} ' in 行 for 段 in 還在)):
            continue
        if 種 == '份' or all((x in 格 for x in 問的)):
            return False
        for 物 in {x for x in 格 if x in 名 and x not in 問的} if 新答 else ():
            if any((_換得了(名[物], 名[y]) for y in 問的 if y in 名)):
                return False
            if 拿(種).搬東西 and (not 拿(問種).搬東西) and (_有的(格, 物) == [數]):
                前 = [v for 種2, 格2, _ in 事們 if 種2 not in _不影響 and (not 拿(種2).搬東西) for v in _有的(格2, 物)]
                if not 前 or 新答 in 前:
                    return False
    return True

def _用過還在的(表: str, 問句: str) -> set:
    import 移轉字
    if re.search('(?i)\\b(?:left|remain\\w*|clean|unused)\\b', 問句):
        return set()
    出 = set()
    for m in re.finditer('(?m)^\\(源 (\\S+) .*\\buse\\b.*?\\(文 物@\\d+ "([^"]+)"\\)', 表):
        if 移轉字.用過還在(m[2]):
            出.add(m[1])
    return 出

def _換得了(甲: str, 乙: str) -> bool:
    import 單位換算
    try:
        return 甲 != 乙 and bool(單位換算.倍(甲, 乙))
    except Exception:
        return False

def _同說法不同讀(第幾句: int, 句們: list, 事們: list) -> bool:
    種們 = lambda i: {種 for 種, _, 行 in 事們 if re.match(f'\\(\\S+ S{i}\\.', 行.strip())}
    字 = lambda i: re.findall("[A-Za-z']+|\\d+", 句們[i])
    return any((i != 第幾句 and len(字(i)) == len(字(第幾句)) > 3 and (sum((甲 != 乙 for 甲, 乙 in zip(字(i), 字(第幾句)))) <= 2) and (種們(i) != 種們(第幾句)) for i in range(len(句們) - 1)))

def 聽新的嗎(題: str, 新: dict, 再算) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    描述, 問句 = (' '.join(句們[:-1]), 句們[-1])
    第幾句 = lambda 位: next((i for i in range(len(句們)) if 位 < len(' '.join(句們[:i + 1]))))
    挑 = _挑時候(問句)
    for 沒, _ in 挑:
        果 = 再算(f'{描述} {沒}')
        if 果 == 新['答'] or (果 is None and (not 新.get('看了時候'))):
            return f'問句挑了時候，新路沒看到：{問句[:80]}'
    if any((只算那時 for _, 只算那時 in 挑)):
        return ''
    if (沒 := _這週.sub('', 問句)) != 問句 and 再算(f'{描述} {沒}') not in (新['答'], None):
        return ''
    事們 = _事們(str(新.get('表') or ''))
    名 = dict(re.findall('(?m)^名 (\\S+) = ([^;\\n]+?)(?: ;.*)?$', str(新.get('表') or '')))
    還在 = _用過還在的(str(新.get('表') or ''), 問句)
    for m in re.finditer('(?<![\\d./])\\d+(?![\\d/]|\\.\\d)', 描述) if 新['答'] != '0' else ():
        if 再算(f'{描述[:m.start()]}{int(m[0]) + 1}{描述[m.end():]} {問句}') == 新['答'] and (_同說法不同讀(第幾句(m.start()), 句們, 事們) or not _說得出(m[0], 第幾句(m.start()), 事們, str(新['答']), 名, 還在)):
            return f'新路沒用到 {m[0]}，也說不出為什麼'
    return ''

def _主人換成人(題: str) -> str:
    if not (m := re.match('(?:A|An|The) ((?:[a-z]+ )?[a-z]+) (?:has|had|have)\\b', 題)):
        return ''
    換 = re.sub(f"\\b(?:A|An|The|the) {re.escape(m[1])}\\b(?!'s)", 'Tom', 題)
    return re.sub('\\bit\\b', 'he', re.sub('\\bIt\\b', 'He', re.sub('\\b([Ii])ts\\b', lambda x: 'His' if x[1] == 'I' else 'his', 換)))

def 舊的少讀了(題: str, 新: dict, 舊答: str, 再算, 舊算) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    描述, 問句 = (' '.join(句們[:-1]), 句們[-1])
    for 沒 in [*(沒 for 沒, _ in _挑時候(問句)), *([沒] if (沒 := _這週.sub('', 問句)) != 問句 else [])]:
        if 舊算(f'{描述} {沒}') == 舊答 and 再算(f'{描述} {沒}') != 新['答']:
            return f'問句挑了時候，舊路沒看到：{問句[:80]}'
    第幾句 = lambda 位: next((i for i in range(len(句們)) if 位 < len(' '.join(句們[:i + 1]))))
    事們, 理由, 用到的 = (_事們(str(新.get('表') or '')), [], set())
    還在 = _用過還在的(str(新.get('表') or ''), 問句)
    for 字, 起, 新描 in _改數(描述):
        新動, 舊動 = (算(f'{新描} {問句}') != 答 for 算, 答 in ((再算, 新['答']), (舊算, 舊答)))
        if 新動 and (not 舊動):
            return f'舊路沒用到 {字}'
        if 新動:
            用到的 |= {種 for 種, 格, _ in 事們 if 字 in 格}
        if 舊動 and (not 新動):
            有 = [(種, 行) for 種, 格, 行 in 事們 if 字 in 格]
            if 有 and all((種 in _不影響 or '沒發生' in 行 or any((f' {段} ' in 行 for 段 in 還在)) for 種, 行 in 有)) or (not 有 and _說得出(字, 第幾句(起), 事們)):
                理由.append((字, {種 for 種, _ in 有}))
    if (理由 := [字 for 字, 種們 in 理由 if not 種們 & 用到的]):
        return f'舊路算進了 {理由[0]}，新路的表上寫著為什麼不用'
    for i in range(len(句們) - 1 if len(句們) > 2 else 0):
        少 = ' '.join(句們[:i] + 句們[i + 1:])
        if 舊算(少) == 舊答 and 再算(少) != 新['答']:
            return f'拿掉這句，舊路答案一樣：{句們[i][:80]}'
    if (換 := _主人換成人(題)) and 舊算(換) == 新['答'] == 再算(換):
        return f'主人換成 Tom，舊路就答得一樣：{換[:80]}'
    return ''

def _改數(描述: str) -> list:
    出 = [(m[0], m.start(), f'{描述[:m.start()]}{int(m[0]) + 1}{描述[m.end():]}') for m in re.finditer('(?<![\\d./])\\d+(?![\\d/]|\\.\\d)', 描述)]
    return 出 + [(m[0], m.start(), f'{描述[:m.start()]}two{描述[m.end():]}') for m in re.finditer('(?i)\\bone\\b(?= [a-z])', 描述)]

def _重講的(數: str, 描述: str) -> bool:
    們 = [int(x) for x in re.findall('(?<![\\d./])\\d+(?![\\d/]|\\.\\d)', 描述)]
    return 數.isdigit() and any((sum(們[i:j]) == int(數) for i in range(len(們)) for j in range(i + 2, len(們) + 1)))

def 誰讀得多(題: str, 甲: dict, 乙: dict, 甲算, 乙算) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    描述, 問句 = (' '.join(句們[:-1]), 句們[-1])
    用甲, 用乙, 位 = (set(), set(), {})
    for 字, 起, 新描 in _改數(描述):
        位[起] = 字
        if 甲算(f'{新描} {問句}') != 甲['答']:
            用甲.add(起)
        if 乙算(f'{新描} {問句}') != 乙['答']:
            用乙.add(起)
    if not (用甲 < 用乙 or 用乙 < 用甲):
        return ''
    誰, 少, 少的 = ('乙', 甲, 用乙 - 用甲) if 用甲 < 用乙 else ('甲', 乙, 用甲 - 用乙)
    事們 = _事們(str(少.get('表') or ''))
    說 = lambda 起: _重講的(位[起], 描述) or (事們 and 位[起].isdigit() and _說得出(位[起], next((i for i in range(len(句們)) if 起 < len(' '.join(句們[:i + 1])))), 事們))
    問 = next((格 for _, 格, _ in reversed(事們) if 'x' in 格[1:]), None)
    物 = 問[問.index('x') - 1] if 問 else ''
    借口不算 = bool(物) and any((位[起].isdigit() and (有 := [格 for _, 格, _ in 事們 if 位[起] in 格]) and (not any((物 in 格 for 格 in 有))) for 起 in 用甲 & 用乙))
    return '' if all(map(說, 少的)) and (not 借口不算) else 誰
