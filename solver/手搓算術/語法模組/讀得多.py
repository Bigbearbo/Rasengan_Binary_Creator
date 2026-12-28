# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 事實種類 import 拿
_不影響 = ('做量', '率', '價', '做', '目標')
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
    填 = {d['代號']: d['填了'] for d in 語.取欄(表.splitlines(), '填') if '代號' in d and '填了' in d}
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
    幾時 = lambda 行: int(re.match('\\(\\S+ \\S+ t(\\d+)', 行.strip())[1])
    數到 = max((幾時(行) for 種, 格, 行 in 事們 if 種 == '量' and 'x' not in 格 and all((x in 格 for x in 問的))), default=-1)
    for 種, 格, 行 in 有:
        if 拿(種).搬東西 and 幾時(行) <= 數到:
            continue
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

def _換掉的(表: str, 句們: list) -> set:
    from 概念.假設 import 換了
    return {i for d in 語.取欄(表.splitlines(), '丟') if 換了 in d.values() for i, 句 in enumerate(句們) if 句 in d.values()}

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
    換 = _換掉的(str(新.get('表') or ''), 句們)
    for m in re.finditer('(?<![\\d./])\\d+(?![\\d/]|\\.\\d)', 描述) if 新['答'] != '0' else ():
        if 第幾句(m.start()) in 換:
            continue
        if 再算(f'{描述[:m.start()]}{int(m[0]) + 1}{描述[m.end():]} {問句}') == 新['答'] and (not _第幾有用到(描述, m, 問句, 新['答'], 再算)) and (_同說法不同讀(第幾句(m.start()), 句們, 事們) or not _說得出(m[0], 第幾句(m.start()), 事們, str(新['答']), 名, 還在)):
            return f'新路沒用到 {m[0]}，也說不出為什麼'
    return ''

def _主人換成人(題: str) -> str:
    if not (m := re.match('(?:A|An|The) ((?:[a-z]+ )?[a-z]+) (?:has|had|have)\\b', 題)):
        return ''
    換 = re.sub(f"\\b(?:A|An|The|the) {re.escape(m[1])}\\b(?!'s)", 'Tom', 題)
    return re.sub('\\bit\\b', 'he', re.sub('\\bIt\\b', 'He', re.sub('\\b([Ii])ts\\b', lambda x: 'His' if x[1] == 'I' else 'his', 換)))

def _拿掉是他的誰(題: str) -> str:
    換 = re.sub("\\b(?:[Hh]er|[Hh]is|[Tt]heir|[A-Z][a-z]+'s) (?:[a-z]+ ){1,2}(?=(?:Mrs?\\. |Ms\\. )?[A-Z][a-z]+\\b)", '', 題)
    return 換 if 換 != 題 else ''

def 舊的少讀了(題: str, 新: dict, 舊答: str, 再算, 舊算) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    描述, 問句 = (' '.join(句們[:-1]), 句們[-1])
    for 沒 in [*(沒 for 沒, _ in _挑時候(問句)), *([沒] if (沒 := _這週.sub('', 問句)) != 問句 else [])]:
        if 舊算(f'{描述} {沒}') == 舊答 and 再算(f'{描述} {沒}') != 新['答']:
            return f'問句挑了時候，舊路沒看到：{問句[:80]}'
    if (錯 := _價錢變了算錯地方(描述, 句們, str(新.get('表') or ''), 新, 舊答, 再算, 舊算)):
        return 錯
    from 基本.查 import 字式
    if re.search(f"(?i)\\b(?:{字式('比多少')}|beat|exceed\\w*)\\b", 問句) and re.search('(?i)\\b(?:dollars|money|much)\\b', 問句) and (再算(f'{描述} What is the total cost?') == 舊答 != 新['答']):
        return '問差多少，舊路交的是合計'
    if (換 := _換掉的(str(新.get('表') or ''), 句們)) and 舊算(' '.join((x for i, x in enumerate(句們) if i not in 換))) == 新['答']:
        return f"問的是換一種做法，舊路把換掉的也算了：{'、'.join((句們[i] for i in sorted(換)))[:80]}"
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
    if (撞 := _兩個一樣的數(描述, 問句, 新['答'], 再算, 舊算)):
        return f'兩個 {撞} 舊路當成同一個：改掉一個，舊路就答不出來了'
    if (理由 := [字 for 字, 種們 in 理由 if not 種們 & 用到的]):
        return f'舊路算進了 {理由[0]}，新路的表上寫著為什麼不用'
    for m in re.finditer(f"(?<=\\d) (?:dollars )?((?:{字式('比多少')}|cheaper)(?: expensive)?)(?=[.,;])", 描述):
        沒有 = 描述[:m.start(1)].rstrip() + 描述[m.end(1):]
        if 舊算(f'{沒有} {問句}') == 舊答 and 再算(f'{沒有} {問句}') not in (None, 新['答']):
            return f'拿掉 {m[1]}，舊路答案一樣'
    for 換問 in _換一個問(描述, 問句):
        if 舊算(f'{描述} {換問}') == 舊答 and 再算(f'{描述} {換問}') not in (None, 新['答']):
            return f'問的換成另一個，舊路答案一樣：{換問[:80]}'
    for m in re.finditer('(?<![\\d./])\\d+(?=(?:st|nd|rd|th)\\b)', 描述):
        if _第幾有用到(描述, m, 問句, 新['答'], 再算) and (not _第幾有用到(描述, m, 問句, 舊答, 舊算)):
            return f'舊路沒看第 {m[0]} 個'
    for i in range(len(句們) - 1 if len(句們) > 2 else 0):
        少 = ' '.join(句們[:i] + 句們[i + 1:])
        if 舊算(少) == 舊答 and 再算(少) != 新['答']:
            return f'拿掉這句，舊路答案一樣：{句們[i][:80]}'
    for 做了, 換 in (('主人換成 Tom', _主人換成人(題)), ('只留名字', _拿掉是他的誰(題))):
        if 換 and 舊算(換) == 新['答'] == 再算(換):
            return f'{做了}，舊路就答得一樣：{換[:80]}'
    return ''

def _價錢變了算錯地方(描述: str, 句們: list, 表: str, 新: dict, 舊答: str, 再算, 舊算) -> str:
    from fractions import Fraction as F
    import 事實_變價
    if '(變價 ' not in 表:
        return ''
    if 事實_變價._跟原來差(句們[-1]) and 舊算(f'{描述} What is the final price?') == 舊答 and (再算(f'{描述} What is the final price?') not in (None, 新['答'])):
        return '問差多少，舊路交的是最後的價錢'
    們 = re.findall('\\(變價 S(\\d+)\\.\\d+ t\\d+ \\S+ 少成 (\\d+/\\d+)', 表)
    if len(們) == 1 and 0 < (第 := int(們[0][0])) < len(句們) - 1 and re.search('(?i)\\b(?:left|remain\\w*|change)\\b', 句們[-1]):
        沒折 = 舊算(' '.join(句們[:第] + 句們[第 + 1:]))
        if 沒折 and re.fullmatch('\\d+(?:[./]\\d+)?', 沒折) and re.fullmatch('\\d+(?:[./]\\d+)?', 舊答) and (F(沒折) * (1 - F(們[0][1])) == F(舊答)):
            return f'舊路把剩下的錢打折，折的是東西的價錢：{句們[第][:80]}'
    return ''

def _換一個問(描述: str, 問句: str) -> list:
    出 = []
    for m in re.finditer('\\b[Tt]he ([a-z]+|\\d+(?:st|nd|rd|th)) ([a-z]+)\\b', 問句):
        別 = dict.fromkeys((x for x in re.findall(f'\\b([a-z]+|\\d+(?:st|nd|rd|th)) {m[2]}\\b', 描述) if x not in (m[1], 'the', 'a', 'an', 'each', 'every', 'his', 'her', 'their')))
        出 += [f'{問句[:m.start(1)]}{x}{問句[m.end(1):]}' for x in 別]
    if (m := re.match('How many (?:more|fewer) (.+?) than .+? (were sold|are there|did|does|do|has|have)\\b(.*)\\?$', 問句)):
        出.append(f'How many {m[1]} {m[2]}{m[3]}?')
    if (m := re.match('How much (?:money )?.*\\b(?:from|on|for) (?:the )?([a-z-]+(?: [a-z-]+)?)\\?$', 問句)):
        出.append(f'How many {m[1]} were sold?')
    return 出[:3]

def _改數(描述: str) -> list:
    出 = [(m[0], m.start(), f'{描述[:m.start()]}{int(m[0]) + 1}{描述[m.end():]}') for m in re.finditer('(?<![\\d./])\\d+(?![\\d/]|\\.\\d)', 描述)]
    出 += [(m[0], m.start(), f'{描述[:m.start()]}1/4{描述[m.end():]}') for m in re.finditer('(?i)\\bhalf\\b(?=[ -](?:full|empty|of)\\b)', 描述)]
    出 += [(m[0], m.start(), f'{描述[:m.start()]}{m[1]}/{int(m[2]) + 1}{描述[m.end():]}') for m in re.finditer('(?<![\\d./])(\\d+)/(\\d+)(?![\\d/])', 描述)]
    return 出 + [(m[0], m.start(), f'{描述[:m.start()]}two{描述[m.end():]}') for m in re.finditer('(?i)\\bone\\b(?= [a-z])', 描述)]

def _兩個一樣的數(描述: str, 問句: str, 新答, 再算, 舊算) -> str:
    from fractions import Fraction as F
    們 = [*re.finditer('(?<![\\d./])\\d+(?![\\d/]|\\.\\d|(?:st|nd|rd|th)\\b)', 描述)]
    for m in 們:
        if sum((x[0] == m[0] for x in 們)) != 2:
            continue
        for 加 in range(1, 13):
            新描 = f'{描述[:m.start()]}{int(m[0]) + 加}{描述[m.end():]} {問句}'
            if (新的 := str(再算(新描))) != str(新答) and re.fullmatch('\\d+(?:/\\d+)?', 新的) and (F(新的).denominator == 1):
                if 舊算(新描) is None:
                    return m[0]
                break
    return ''

def _第幾有用到(描述: str, m, 問句: str, 答: str, 算) -> bool:
    return bool((尾 := re.match('(?:st|nd|rd|th)\\b', 描述[m.end():]))) and 算(f'{描述[:m.start()]}99th{描述[m.end() + 尾.end():]} {問句}') not in (None, 答)

def _重講的(數: str, 描述: str) -> bool:
    們 = [int(x) for x in re.findall('(?<![\\d./])\\d+(?![\\d/]|\\.\\d)', 描述)]
    return 數.isdigit() and any((sum(們[i:j]) == int(數) for i in range(len(們)) for j in range(i + 2, len(們) + 1)))

def 分數沒用到(題: str, 答: str, 算) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    return next((字 for 字, _, 新描 in _改數(' '.join(句們[:-1])) if not 字.isdigit() and 字.lower() != 'one' and (算(f'{新描} {句們[-1]}') == 答)), '')

def _改一個(題: str) -> list:
    出 = [題[:m.start()] + str(int(m[0]) + 1) + 題[m.end():] for m in re.finditer('(?<![\\w./])\\d+(?![\\w/]|\\.\\d)', 題)]
    for 甲, 乙 in (('half', 'a quarter'), ('a quarter', 'half')):
        出 += [題[:m.start()] + (乙[:1].upper() + 乙[1:] if m[0][:1].isupper() else 乙) + 題[m.end():] for m in re.finditer(f'\\b{甲}(?= of\\b)', 題, re.I)]
    出 += [題[:m.start()] + ('T' if m[0][0] == 'T' else 't') + 'hree times' + 題[m.end():] for m in re.finditer('\\btwice(?= as\\b)', 題, re.I)]
    return 出

def 乙全用到(題: str, 甲答, 乙答, 甲算, 乙算) -> bool:
    甲漏 = False
    for q in _改一個(題):
        if 乙算(q) in (None, 乙答):
            return False
        甲漏 = 甲漏 or 甲算(q) == 甲答
    return 甲漏

@lru_cache(1)
def 字表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def 寫成數字(題: str) -> str:
    import 數詞
    們 = {w: v for w, v in 數詞.整數詞().items() if 1 < v < 100}
    return re.sub(f'(?i)(?<![\\w-])(?:{數詞.串(們)})(?![\\w-])', lambda m: str(們[m[0].lower()]), 題)

def _這樣的沒讀(題: str, 同, 算) -> list:
    出 = []
    for m in re.finditer('\\b(two|three|four|five|six|seven|eight|nine|ten) such\\b', 題):
        別 = 'seven' if m[1] != 'seven' else 'three'
        if 同(算(f'{題[:m.start(1)]}{別}{題[m.end(1):]}')):
            出.append(m[1])
    return 出

def 漏了(題: str, 答: str, 算, 表: str='') -> list:
    import 答案整理
    import 題文正規
    同 = lambda x: x is not None and 答案整理.一樣(str(x), str(答))
    寫 = 寫成數字(題)
    if 寫 != 題 and (not 同(算(寫))):
        寫 = 題
    數們, 動了, 沒動 = ([*re.finditer('(?<![\\w./])\\d+(?![\\d/]|\\.\\d|(?:st|nd|rd|th)\\b)', 寫)], [], [])
    for m in 數們:
        有答 = False
        for v in (int(m[0]) + 1, int(m[0]) * 2, int(m[0]) + 60, *([int(m[0]) - 1] if int(m[0]) > 2 else [])):
            if (r := 算(f'{寫[:m.start()]}{v}{寫[m.end():]}')) is not None:
                有答 = True
                if not 同(r):
                    動了.append(m)
                    break
        else:
            沒動 += [m] if 有答 else []
    if 數們 and (not 動了) and (not 沒動):
        return ['湊巧']
    if (這樣的 := _這樣的沒讀(寫, 同, 算)):
        return 這樣的
    句們, 事們 = (題文正規.切句(寫), _事們(表))
    第幾 = lambda m: next((i for i in range(len(句們)) if m.start() < len(' '.join(句們[:i + 1]))), len(句們) - 1)
    用過的 = {w.lower() for 源 in re.findall('(?m)^\\s*\\(源 .*', 表) if any((re.search(f'"{m[0]}"\\)', 源) for m in 動了)) for w in re.findall('"([A-Za-z ]+)"', 源)}

    def 別的行要用(數: str) -> bool:
        源們 = [源 for 源 in re.findall('(?m)^\\s*\\(源 .*', 表) if f'"{數}")' in 源]
        import 詞形
        根 = lambda w: 詞形.幹(w.split()[-1].lower()) or w.split()[-1].lower()
        return bool({根(w) for 源 in 源們 for w in re.findall('\\(文 物@\\d+ "([^"]+)"', 源)} & {根(w) for w in 用過的 if w.strip()})
    出 = [m[0] for m in 沒動 if not (事們 and _說得出(m[0], 第幾(m), 事們, str(答)) and (not 別的行要用(m[0])))]
    return 出 + [m[0].strip() for m in re.finditer(字表()['每一個'], 寫) if 同(算(' '.join((寫[:m.start()] + 寫[m.end():]).split())))]

def 漏得少(甲漏: list, 乙漏: list) -> bool:
    from collections import Counter
    if '湊巧' in 甲漏:
        return False
    數 = lambda 們: Counter((x for x in 們 if x.isdigit()))
    if '湊巧' in 乙漏:
        return not 數(甲漏)
    甲, 乙 = (數(甲漏), 數(乙漏)) if 數(甲漏) != 數(乙漏) else (Counter(甲漏), Counter(乙漏))
    return 甲 < 乙

def _對得起來(字們: list) -> bool:
    if len(字們) != 3 or not all((str(x).isdigit() for x in 字們)):
        return False
    小, 中, 大 = sorted(map(int, 字們))
    return 小 + 中 == 大

def 誰讀得多(題: str, 甲: dict, 乙: dict, 甲算, 乙算, 倒也算: bool=True) -> str:
    import 題文正規
    甲沒, 乙沒 = (_這樣的沒讀(題, lambda x, 我=我: x is not None and str(x) == str(我['答']), 算) for 我, 算 in ((甲, 甲算), (乙, 乙算)))
    if bool(甲沒) != bool(乙沒):
        return '乙' if 甲沒 else '甲'
    甲沒, 乙沒 = (分數沒用到(題, str(我['答']), 算) for 我, 算 in ((甲, 甲算), (乙, 乙算)))
    if bool(甲沒) != bool(乙沒):
        return '乙' if 甲沒 else '甲'
    句們 = 題文正規.切句(題)
    描述, 問句 = (' '.join(句們[:-1]), 句們[-1])
    用甲, 用乙, 位, 倒 = (set(), set(), {}, {'甲': False, '乙': False})
    不通 = {'甲': set(), '乙': set()}
    for 字, 起, 新描 in _改數(描述):
        位[起] = 字
        得甲, 得乙 = (甲算(f'{新描} {問句}'), 乙算(f'{新描} {問句}'))
        用甲 |= {起} if 得甲 != 甲['答'] else set()
        用乙 |= {起} if 得乙 != 乙['答'] else set()
        倒['甲'], 倒['乙'] = (倒['甲'] or 得甲 is None, 倒['乙'] or 得乙 is None)
        不通['甲'] |= {起} if 得甲 is None else set()
        不通['乙'] |= {起} if 得乙 is None else set()
    if 倒也算 and 用甲 == 用乙 and (倒['甲'] != 倒['乙']) and (不通['甲' if 倒['甲'] else '乙'] == set(位)) and _對得起來(list(位.values())):
        return '甲' if 倒['甲'] else '乙'
    if 倒也算 and 用甲 == 用乙 and (倒['甲'] != 倒['乙']):
        return '乙' if 倒['甲'] else '甲'
    for 我, 用我, 算 in ((乙, 用乙, 乙算), (甲, 用甲, 甲算)):
        for 句 in {d for x in (甲 if 我 is 乙 else 乙).get('丟', ()) for d in [x] if d in 句們[:-1]}:
            if 算(' '.join((x for x in 句們 if x != 句))) != 我['答']:
                用我.add(句)
    if not (用甲 < 用乙 or 用乙 < 用甲):
        return ''
    誰, 少, 少的 = ('乙', 甲, 用乙 - 用甲) if 用甲 < 用乙 else ('甲', 乙, 用甲 - 用乙)
    事們 = _事們(str(少.get('表') or ''))
    問 = next((格 for _, 格, _ in reversed(事們) if 'x' in 格[1:] or 格[:1] == ['x']), None)
    問價 = lambda 起: 問 is not None and any((種 in ('率', '價') and 位[起] in 格 and all((x in 問 for x in 格 if not re.fullmatch('空\\d+|\\d+(?:[./]\\d+)?', x))) for 種, 格, _ in 事們))
    沒數 = lambda 格: [x for x in 格 if not re.fullmatch('\\d+(?:[./]\\d+)?', x)]
    問的數 = {x for 種, 格, _ in 事們 for x in 格 if x in re.findall('\\d+', 問句)}
    換了一個數 = lambda 起: any((種 == 種2 and 沒數(格) == 沒數(格2) and (位[起] in 格) and 問的數 & {*格2} for 種, 格, _ in 事們 for 種2, 格2, _ in 事們 if 格 != 格2))
    說 = lambda 起: 起 in 位 and (not 問價(起)) and (not 換了一個數(起)) and (_重講的(位[起], 描述) or (事們 and 位[起].isdigit() and _說得出(位[起], next((i for i in range(len(句們)) if 起 < len(' '.join(句們[:i + 1])))), 事們)))
    物 = 問[問.index('x') - 1] if 問 and 'x' in 問[1:] else ''
    借口不算 = bool(物) and any((位[起].isdigit() and (有 := [格 for _, 格, _ in 事們 if 位[起] in 格]) and (not any((物 in 格 for 格 in 有))) for 起 in 用甲 & 用乙 if 起 in 位))
    return '' if all(map(說, 少的)) and (not 借口不算) else 誰
