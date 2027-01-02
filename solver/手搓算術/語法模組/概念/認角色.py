# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from collections import namedtuple
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
數 = namedtuple('數', '句 值 起 迄 名 型 串')
_人 = ('人', '一群人')

@lru_cache(1)
def 字表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(項: str, 文: str):
    return re.search(f'(?i){字表()[項]}', 文)

def 讀數(題: str) -> tuple:
    import 基本
    import 題文正規
    from 基本.查 import 數是
    for 樣, 換 in 字表()['先換']:
        題 = re.sub(樣, 換, 題)
    句們, 出, 問 = ([x.strip()[:1].upper() + x.strip()[1:] for x in 題文正規.切句(題) if x.strip()], [], ('', ''))
    for i, 句 in enumerate(句們):
        行 = 基本.讀(句)
        卡 = {d['號']: d for d in 語.取欄(行, '詞')}
        for d in 語.取欄(行, '數'):
            名 = 卡.get(d['跟'], {})
            if d['值'] == 'x':
                問 = (名.get('原形', ''), 名.get('型別', ''))
            elif d['位'] and d['原字'].lower() not in ('one', 'once') and (re.fullmatch('\\d+(?:\\.\\d+)?', d['值']) or (re.fullmatch('\\d*\\.\\d+', d['原字']) and re.fullmatch('\\d+/\\d+', d['值']))) and (not 數是(d, '一個')) and (d['怎麼跟'] != '編號'):
                迄 = int(d['位']) + len(d['原字'])
                單 = re.match('-([a-z]+)', 句[迄:])
                出.append(數(i, F(d['值']), int(d['位']), 迄, 單[1] if 單 else 名.get('原形', ''), 名.get('型別', ''), 句[迄:int(名['位'])].lower().split() if 名.get('位') else []))
    return (句們, 出, 問)

def _同(甲: str, 乙: str) -> bool:
    甲, 乙 = (甲.lower(), 乙.lower())
    return bool(甲 and 乙) and (甲 == 乙 or (len(min(甲, 乙, key=len)) > 3 and (甲.endswith(乙) or 乙.endswith(甲))))

def 問成問句(題: str) -> str:
    題 = re.sub(字表()['從這從那'], 'and \\g<那>', 題)
    return re.sub(字表()['叫你算'], lambda m: m['前'] + (f"What is {m['問']}" if m['問'].startswith('the') else m['問'][:1].upper() + m['問'][1:]) + '?', 題.rstrip())

def _是一份(x: 數, 句: str, 全: str='') -> tuple:
    表 = 字表()
    前, 後 = (re.sub(f"(?i){表['最多']}", '', 句[:x.起]), 句[x.迄:])
    每個 = re.search(f"(?i)\\b(?:each|every) (?:[a-z-]+ ){{1,4}}(?:{表['每個要用']}) $", 前)
    if 每個 or ((m := re.search(f"(?i)\\b(?:{表['一份']}) (?:[a-z-]+ ){{1,4}}?(?P<助>(?:can |could |will |has |have |with |that )*)(?P<裝>{表['裝']}) $", 前)) and (m['助'] or not re.fullmatch(表['裝的原形'], m['裝'].lower()))) or re.search(f"(?i)\\b[a-z]+ (?:(?:that|which) (?:each |can |could |only |will |has |have )*(?:{表['裝']})|holding|seating|carrying) $", 前):
        return ('一份', 3)
    if re.match("(?i)[ -]*(?:[\\w'-]+ ){0,4}?(?:in|into|on|onto|to|for|per|at) (?:each|every)\\b|[ -]*(?:(?!so\\b|that\\b|and\\b)[\\w'-]+ ){0,3}?(?:per|apiece|each|at a time)\\b", 後):
        return ('一份', 3)
    if re.match('-[a-z]+(?:-[a-z]+)* [a-z]+', 後) and re.search('(?i)\\b(?:as many|full|complete|fills?|filled|packs?|packed)(?: (?:full|whole|complete))? $', 前):
        return ('一份', 3)
    if re.search('(?i)\\b[a-z]{2,}(?:s|ves) of $', 前):
        return ('一份', 3)
    if re.search(f"(?i)\\b(?:{表['分']}) (?:the |his |her |their |its |my |our |all )?$", 前) and _有('一樣多', 句):
        return ('幾份', 2)
    if re.match('(?i) (?:equal|identical|even)\\b', 後) and re.search('(?i)\\b(?:into|forms?|makes?) $', 前):
        return ('幾份', 2)
    if re.search('(?i)\\b(?:into|onto|on|in) $', 前) and _有('一樣多', 全) or (re.search('(?i)\\ball $', 前) and re.match('(?i) (?:[a-z]+ ){1,2}(?:hold|get|have|receive|contain)s? the same\\b', 後)):
        return ('幾份', 2)
    if not 前.strip() and re.match('(?i) (?:[a-z]+ ){1,2}(?:share|split|divide)\\b', 後) and (x.型 in _人) and _有('一樣多', 句):
        return ('幾份', 2)
    最多 = bool(re.search(f"(?i){表['最多']}$", 句[:x.起]) or re.match('(?i) (?:[a-z]+ ){1,3}at (?:most|maximum)\\b', 後))
    if 最多 and re.search('(?i)\\b(?:each|every|a single|one|an?|any) [^.,;]*$', 句[:x.起]):
        return ('一份', 2)
    if re.match("(?i)[ -]*(?:[\\w'-]+ ){0,4}?(?:in|into|on|onto|to|for|at) (?:a|an|one|any)\\b", 後):
        return ('一份', 2 if 最多 else 1)
    return ('一份', 1) if 最多 else ('', 0)

def _總和份(句們, 們, 可以不夠=False) -> tuple:
    種 = {}
    for x in 們:
        種.setdefault(x.值, []).append(x)
    if len(種) != 2 or any((a.名 and b.名 and (not _同(a.名, b.名)) or (not a.名 and (re.search('(?i)\\b(?:family|household) of $', 句們[a.句][:a.起]) or (re.match(' of (?:them|those|these)\\b', 句們[a.句][a.迄:]) and b.起 != a.起))) for xs in 種.values() for a in xs for b in xs if a is not b)):
        return ()
    if len(們) > 2:
        from 兩個在動 import 數們
        快慢 = [值 for 句 in 句們 for 起, 迄, 值, 類, 單 in 數們(句) if 類 == '速']
        if len(快慢) != len(set(快慢)):
            return ()
    認 = {v: max((_是一份(x, 句們[x.句], ' '.join(句們)) for x in xs), key=lambda k: k[1]) for v, xs in 種.items()}
    總, 份 = sorted(認, key=lambda v: 認[v][1])
    if 認[總][1] == 認[份][1]:
        return ()
    甲, 乙 = (種[總][0], 種[份][0])
    if 認[份][0] != '幾份' and (not (_同(甲.名, 乙.名) or 乙.名 in 甲.串 or (甲.型 in _人 and 乙.型 in _人) or (not 乙.名))):
        return ()
    return (總, 份, 認[份][0]) if (總 > 份 or 可以不夠) and 總.denominator == 份.denominator == 1 else ()

def _又用掉(句: str, 總, 份) -> bool:
    import 基本
    import 螺旋語 as 語
    行 = 基本.讀(句)
    走 = {d['號'] for d in 語.取欄(行, '類') if d['類'] in ('用掉', '交出去')}
    受 = {d['誰'] for d in 語.取欄(行, '角') if d['角色'] == '受' and d['號'] in 走}
    名 = {d['號']: d['原形'] for d in 語.取欄(行, '詞')}
    段 = {名.get(d['跟']) for d in 語.取欄(行, '數') if d['值'] == str(份) and d['跟'] not in 受}
    return any((d['跟'] in 受 and d['值'].isdigit() and (int(d['值']) != 總) and (d['原字'].lower() not in ('a', 'an') or 名.get(d['跟']) in 段) for d in 語.取欄(行, '數')))

def _兩個數(句們, 們, 問) -> tuple:
    文 = re.sub(f"(?i){字表()['可以有']}|{字表()['最多']}", ' ', ' '.join(句們))
    import 出口檢查
    if 出口檢查.說除了(句們[-1]) or _有('不碰', 文) or (not (得 := _總和份(句們, 們))):
        return (None, '')
    (總, 份, 種), 問句, 份數 = (得, 句們[-1], [x for x in 們 if x.值 == 得[1]])
    總數 = [x for x in 們 if x.值 == 總]
    問的, 問句 = (問[0], re.sub(f"(?i),? {字表()['為了都有']}[^?]*", '', 問句))
    器句 = ' '.join((句們[x.句] for x in 份數)).lower()
    import 詞形
    器們 = {詞形.幹(w) or w for w in re.findall('[a-z]+', 器句)} | set(re.findall('[a-z]+', 器句))
    問器 = bool(問的) and (not any((_同(問的, x.名) for x in 們))) and (any((_同(問的.split()[-1], w) for w in 器們)) or bool(_有('一趟', 問的) and _有('一次', 器句)))
    if 種 != '幾份' and 問器 and re.search('(?i)\\bhow many (?:full|complete|completely (?:full|filled)|whole) ', 問句):
        from 概念 import 取整
        if 取整.看(re.sub('(?i)^how many (?:full|complete|completely (?:full|filled)|whole) ', '', 問句)) == '往上':
            return (str(取整.取(總 / 份, '往上')), f'要幾份：總共 {總}、一份 {份}')
        return (str(總 // 份), f'裝滿幾份：總共 {總}、一份 {份}')
    if 種 != '幾份' and (not re.search('(?i)\\bhow much\\b', 問句)) and _有('要幾份', 問句) and (not _有('不是要幾份', 問句)):
        if 問器:
            return (str(-(-總 // 份)), f'要幾份：總共 {總}、一份 {份}')
        return (None, '')
    剩 = _有('剩', 問句) or (not _有('問每一個', 問句) and _有('剩下去哪', ' '.join(句們[:-1])))
    if 剩:
        from 概念 import 裝滿幾份
        if any((裝滿幾份._有('一直在走', 句們[x.句]) for x in 份數)) and (not re.search('(?i)\\blast\\b', 問句)):
            return (None, '')
    if 剩 and (not _有('要幾份', 問句)) and _有('裝到不能再裝', ' '.join(句們)) and (not 問的 or any((_同(問的, x.名) for x in 總數)) or re.search('(?i)\\bhow many (?:will|are|would|does|do)\\b', 問句)):
        if any((_又用掉(s, 總, 份) for s in 句們[:-1])):
            return (None, '')
        return (str(總 % 份), f'剩幾個：總共 {總}、一份 {份}')
    return (None, '')

def _照一樣(句們, 們, 問) -> tuple:
    前, 後 = (們[:2], 們[2:])
    全 = ' '.join(句們)
    if len(前) != 2 or len(後) != 1 or 前[0].句 != 前[1].句 or (後[0].句 == 前[1].句) or (not _有('照一樣', 全)) or _有('照一樣不碰', 全):
        return (None, '')
    b, 問句 = (後[0], 句們[-1])
    if b.句 != len(句們) - 1 and (not re.search('(?i)\\b(?:needs?|wants?|has|have) to\\b|^(?:if|suppose)\\b', 句們[b.句])):
        return (None, '')
    if _有('剩', 問句) and (not _有('那幾個', 問句)) or any((x.值 == b.值 for x in 前)):
        return (None, '')
    同 = [x for x in 前 if _同(x.名, b.名)]
    份 = 前[1]
    if 同 == [份] and _是一份(份, 句們[份.句]) == ('一份', 3) and _同(問[0], 前[0].名) and re.search('(?i)\\bhow many\\b', 問句) and ((b.值 / 份.值).denominator == 1):
        return (str(b.值 / 份.值), f'一份 {份.值}，{b.值} 是幾份')
    if len(同) != 1 or any(((k := _是一份(x, 句們[x.句]))[0] == '一份' and k[1] > 1 for x in 前 if not re.search('(?i)\\b(?:stack|pack|box|set|group|a total) of $|\\bfor $|\\binto $', 句們[x.句][:x.起]))):
        return (None, '')
    a, m = (同[0], next((x for x in 前 if x is not 同[0])))
    做的, 久 = (a, m) if m.型 == '時間' else (m, a) if a.型 == '時間' else (None, None)
    句首 = re.compile("(?i)\\s*(?:[a-z' -]*, )?(?:it (?:takes|took) |if )?$")
    if 做的 and (做的.型 in _人 or _有('會做事的', 做的.名)) and 句首.match(句們[做的.句][:做的.起]):
        問久 = _有('問多久', 問句) if 做的 is a else _同(問[0], m.名)
        if _有('人多也不會快', 全) or not 問久 or 前[0].句 != 前[1].句:
            return (None, '')
        得 = a.值 * m.值 / b.值
        return (str(得), f'越多越快：{做的.值} 個做 {久.值}，換成 {b.值}')
    if m.型 == '時間' and _有('一起做', 問句):
        return (str(m.值), f'一起做：還是 {m.值}') if a.值 == 1 else (None, '')
    if m.型 == '時間' and a.型 in ('不明', '東西', '車') and 句首.match(句們[a.句][:a.起]):
        return (None, '')
    if 做的 and (做的.型 in _人 or 做的 is m) and (not _有('被做好的', 句們[做的.句][做的.迄:])) and (句首.match(句們[做的.句][:做的.起]) or _有('一隊人', 句們[做的.句][:做的.起])):
        return (None, '')
    問字 = {w for w in re.findall('[a-z]+', 問句.lower())}
    import 詞形
    對 = _同(問[0], m.名) or (m.名 and m.名.split()[-1].lower() in {詞形.幹(w) or w for w in 問字}) or (m.型 == '錢' and (_有('多少錢', 問句) or 問[1] == '錢'))
    return (str(m.值 * b.值 / a.值), f'照一樣的來：{a.值} 份 {m.值}，{b.值} 份') if 對 else (None, '')

def _只說有一些(身: list) -> set:
    from 基本.查 import 字的用處
    只, 有數 = (set(), set())
    for 段 in (x.lower() for s in 身 for x in re.split('[,;]| and ', s.rstrip('.'))):
        字 = re.findall('[\\w-]+', 段)
        起 = next((i for i, w in enumerate(字) if '沒說幾個' in 字的用處(w)), None)
        if 起 is None:
            有數.update(字)
        elif 字[起 + 1:起 + 2] == ['of']:
            只.update((字[k + 1] for k in range(起 + 2, len(字) - 1) if 字[k] in ('is', 'are', 'was', 'were')))
        else:
            只.update(字[起 + 1:起 + 2])
    return 只 - 有數

def 問的樣沒說過(身: list, 問: str, 受詞也看=False) -> str:
    from 基本 import 讀
    from 基本.查 import 字的用處
    行 = 讀(問)
    問的 = {d['跟'] for d in 語.取欄(行, '數') if d['值'] == 'x'}
    看 = 問的 | ({r['誰'] for r in 語.取欄(行, '角') if r['角色'] == '受'} if 受詞也看 else set())
    說過 = {w for s in 身 for w in re.findall('[a-z]+', s.lower())} - _只說有一些(身)
    import 移轉字
    import 詞形
    失 = lambda w: (移轉字.動詞表().get(詞形.動詞原形(w) or w) or ('', ''))[1]
    被 = {r['號'] for r in 語.取欄(行, '角') if r['角色'] == '受' and r['寫的'] == '被動' and (r['誰'] in 問的)}
    沒發生 = next((d['原字'].lower() for d in 語.取欄(行, '動') if d['號'] in 被 and 失(d['原形']) == '失'), '')
    if 沒發生 and (not any((失(w) for w in 說過))):
        return 沒發生
    return next((d['修'].lower() for d in 語.取欄(行, '修') if d['號'] in 看 and d['修'].isalpha() and (d['修'].lower() not in 說過) and (not _有('剩', d['修'])) and (not 字的用處(d['修'].lower())) and (d['修'].lower() not in 字表()['不是種類的字'])), '')

def _沒說過(句們, 問的: str, 們的一起說了: bool=False) -> bool:
    前, 問句 = (' '.join(句們[:-1]).lower(), 句們[-1])
    人們 = [w for w in re.findall('(?<=[a-z,] )[A-Z][a-z]+', 問句) if w.lower() not in 前]
    if 人們 and 們的一起說了:
        import 基本
        if not any((d['型別'] == '人' and d['原字'][:1].isupper() for x in 句們[:-1] for d in 語.取欄(基本.讀(x), '詞'))):
            人們 = []
    return bool(人們) or bool(問的 and 問的樣沒說過(句們[:-1], 問句))

def _那天沒說(題: str) -> str:
    import 題文正規
    from 事實_率 import 哪天的字
    from 文法部件 import 型別
    *身, 問 = 題文正規.切句(題) or ['']
    字 = lambda 文: {*re.findall('[a-z]+', 文.lower())}
    前, 後 = (字(' '.join(身)), 字(問))
    問天, 說天 = (後 & 哪天的字(), 前 & 哪天的字())
    if len(問天) != 1 or not 說天 or 問天 & 說天 or any((w in ('day', 'days', 'week', 'weeks', 'weekend', 'weekday') for w in 前 | 後)) or any(({*_用處(w)} & {'接著那段', '又一份', '比多少', '其餘'} for w in 前 | 後)) or any(('每一個' in _用處(甲) and 乙 in 哪天的字() for 甲, 乙 in zip(re.findall('[a-z]+', 題.lower()), re.findall('[a-z]+', 題.lower())[1:]))):
        return ''
    if len(說天) != 1 or ('人' in 型別(next(iter(問天)).capitalize()) and next(iter(問天)) in ('may', 'june', 'april', 'august')):
        return ''
    return f'{next(iter(問天))} 那天做了多少，題目沒說'

def _有一些沒說幾個(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if not (樣 := 問的樣沒說過(身, 問)) or 樣 not in _只說有一些(身):
        return ''
    字 = {*re.findall('[a-z]+', 題.lower())}
    推得出 = any(({*_用處(w)} & {'其餘', '比多少', '又一份', '剩下'} for w in 字)) or 'left' in 字
    別種 = re.search(f'\\b\\d+ (?:of (?:the |them )?)?(?:[a-z]+ )?(?:are|were|is|was) (?!{樣}\\b)[a-z]+\\b', ' '.join(身))
    return '' if 推得出 or 別種 else f'{樣} 的有幾個，題目沒說'

def _用處(字: str):
    from 基本.查 import 字的用處
    return 字的用處(字)

def _空了幾份(題: str) -> str:
    from . import 其餘幾個 as 群
    句們, 數們, 問 = 讀數(題)
    if len(數們) != 2 or not 問[0]:
        return ''
    全, 每 = 數們
    if 全.句 >= 每.句 or 每.句 >= len(句們) - 1 or (not 全.名) or (not 每.值) or (not _同(每.名, 問[0])):
        return ''
    句 = 句們[每.句]
    料 = 群._讀(句)
    段 = 群._哪一段(句, 料)
    if not 段 or 段[2] != 全.名 or (not 群._每在這小句(句, 料, 段)) or (每.起 < 段[1]):
        return ''
    是 = {v['號'] for v in 料['動'] if v['原形'] == 'be' and int(v['位']) < 段[0]}
    主 = {r['誰'] for r in 料['角'] if r['角色'] == '主' and r['號'] in 是}
    樣 = {r['誰'] for r in 料['角'] if r['角色'] == '樣' and r['號'] in 是}
    箱 = [t for t in 料['詞'] if t['號'] in 主 and t['原形'] == 全.名]
    if len(箱) != 1:
        return ''
    前 = [w for w in 料['字'] if int(w['位']) < int(箱[0]['位'])]
    後 = [w for w in 料['字'] if int(箱[0]['位']) < int(w['位']) < 段[0]]
    if None not in 群._說過幾個(料, 全.名, 段[:2]) and (not (前 and '沒說幾個' in _用處(前[-1]['原形']))):
        return ''
    if 後 and 後[0]['號'] in 樣 and ('裡面沒東西' in _用處(後[0]['原形'])):
        return f'{全.名} 空了幾個沒說，不知道其餘有幾個'
    return ''

def 少了什麼(題: str) -> str:
    if 題.isascii() and (少 := (_那天沒說(題) or _有一些沒說幾個(題) or _空了幾份(題))):
        return 少
    if not 題.isascii() or not (_有('固定費', 題) or _有('後面那段', 題)):
        return ''
    句們, 們, 問 = 讀數(題)
    if len(們) == 3 and 們[2].句 == len(句們) - 1 and _有('後面那段', 句們[-1]) and (not _有('照一樣', 題)) and _有('前面那段', ' '.join(句們[:-1])) and any((_同(x.名, 們[2].名) for x in 們[:2])):
        return f'後面那段 {們[2].名} 是不是跟前面一樣快，沒說'
    if len(們) != 3 or 問[1] != '錢' or 們[2].句 != len(句們) - 1 or (not _有('照一樣', 題) and (not re.search('(?i)\\bincluding\\b|\\bplus\\b', 題))):
        return ''
    if not _有('固定費', 題):
        return ''
    費 = _有('固定費', 題)[0]
    return '' if re.search('\\d', 費) else f'{費} 是多少，沒說'

def _答(題: str) -> tuple:
    if not 題.isascii() or not 題.rstrip().endswith('?'):
        return (None, '')
    句們, 們, 問 = 讀數(題)
    if not 句們 or (len(句們) > 1 and _沒說過(句們, 問[0], bool(_有('那幾個', 句們[-1])) or (len({x.值 for x in 們}) == 2 and any((x.句 == len(句們) - 1 for x in 們))))) or (not re.search('(?i)\\bhow many\\b|\\bhow much\\b|\\bwhat\\b', 句們[-1])):
        return (None, '')
    幾種 = len({x.值 for x in 們})
    if 幾種 < len(們) and any((x.值 == y.值 and x.名 and y.名 and (not _同(x.名, y.名)) for i, x in enumerate(們) for y in 們[:i])):
        return (None, '')
    if 幾種 == 2 and (得 := _兩個數(句們, 們, 問))[0] is not None:
        return 得
    return _照一樣(句們, 們, 問) if len(們) == 3 else (None, '')

def 只分一部分(文: str):
    return _有('只分一部分', 文)

def 分的那幾個(文: str):
    m = _有('分的那幾個', 文)
    return m if m and re.search('\\d', 文[:m.start()]) else None

def 後面只講一份(題: str) -> str:
    if not (m := _有('裡面有一份', 題)):
        return ''
    樣, 後 = ((m['樣甲'] or m['樣乙']).lower(), 題[m.end():].lower())
    return 樣 if f'the {樣} ' in 後 else 其[0] if (其 := _有('剩下那份', 後)) else ''

def 沒做的(題: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    import 題文正規
    for 句 in 題文正規.切句(題)[:-1]:
        if not re.search('\\d', 句) or not re.search("(?i)\\bnot\\b|n't\\b|\\bnever\\b", 句):
            continue
        底 = 接基本行.基本行(句)
        沒 = {d['號'] for d in 語.取欄(底, '動') if d['情形'] == '沒做' and d['原形'] != 'be'}
        數的 = {d['跟'] for d in 語.取欄(底, '數') if d['值'].isdigit() and d['原字'].lower() not in ('a', 'an')}
        if any((a['號'] in 沒 and a['角色'] == '受' and (a['誰'] in 數的) for a in 語.取欄(底, '角'))):
            return True
    return False

def 答(題: str) -> tuple:
    from 概念 import 同一件事幾次, 裝滿幾份
    from 概念 import 沒說幾個
    if 只分一部分(題) or 分的那幾個(題):
        return (None, '')
    if 沒做的(題) or __import__('做幾個用掉多少').說了料可是沒做(題):
        return (None, '')
    if 後面只講一份(題):
        return (None, '')
    if 沒說幾個.一起做的問多久(題):
        return (None, '')
    if re.search('(?i)\\b(?:multiples? of|divisible)\\b[^.?]*\\?$', 題.strip()):
        return (None, '')
    if 裝滿幾份.料不合(題) or 裝滿幾份.問的沒提過(題):
        return (None, '')
    if 裝滿幾份.只知道至少(題):
        return (None, '')
    題 = 裝滿幾份.不算剩的(裝滿幾份.各人合起來(題))
    得 = _答(題)
    if 得[0] is None:
        得 = next((r for 支 in (裝滿幾份, 同一件事幾次) if (r := 支.答(題))[0] is not None), 得)
    return 得
