# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
from 基本.查 import 字式
import 基本
import 螺旋語 as 語

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(項: str, 文: str):
    return re.search(f'(?i){字()[項]}', 文)

def _根(w: str) -> str:
    import 詞形
    return (詞形.幹(w.lower()) or w.lower()).split()[-1]

def _是人(名: str, 型: str='') -> bool:
    return 型 in ('人', '一群人') or 名 in 字()['人']

def _名單(句們: list) -> tuple:
    們 = {tuple(re.findall('[A-Z][a-z]+', m[0])) for s in 句們[:-1] or 句們 for m in re.finditer(字()['名單'], s)}
    return max(們, key=len) if 們 and all((set(a) <= set(max(們, key=len)) for a in 們)) else ()

def _每個什麼(問句: str) -> str:
    m = re.search('(?i)\\b(?:each|every)(?: one)?(?: of)?(?: the| his| her| their| these| those)?((?: [a-z]+){1,4})', 問句)
    if not m:
        return ''
    for w in m[1].split():
        if (根 := _根(w)) in 字()['人'] or _裝(根):
            return 根
    return _根(m[1].split()[0])

@lru_cache(512)
def _裝(w: str) -> bool:
    import 文法部件
    return w in 字()['一堆'] or bool({'容器', '一群人', '地方'} & {*文法部件.型別(w)})

def _認(題: str):
    from .認角色 import 讀數
    句們, 們, 問 = 讀數(題.replace('—', ', '))
    if not 句們:
        return None
    問句, 全 = (句們[-1], ' '.join(句們))
    頭 = re.split('(?i) (?:if|when|so that) ', re.split('(?i)\\b(?=how (?:many|much|big|large)|what )', 問句)[-1])[0]
    每 = _每個什麼(頭)
    名單 = _名單(句們)
    問物 = _根(m[1].split()[-1]) if (m := re.search('(?i)\\bhow many (?:more |of the |of |total )?((?:[a-z-]+ ){0,3}?[a-z]+)(?= (?:did|does|do|will|would|can|could|should|must|are|is|were|was|went|go|has|have|had|get|gets|in|on|each|to|he|she|they|we|be)\\b|\\?)', 頭)) else ''
    問物 = '' if 問物 in ('will', 'would', 'do', 'does', 'did', 'can', 'could', 'should') else 問物
    出 = {'句們': 句們, '頭': 頭, '名單': 名單, '一共': [], '分給': [], '每份': [], '留': [], '問物': 問物}
    for i, x in enumerate(們):
        句 = 句們[x.句]
        前, 後 = (句[:x.起], 句[x.迄:])
        名 = _根(x.名) if x.名 else ''
        近前 = re.split(字()['分界'], 前)[-1]
        近後 = re.split(字()['分界'], 後)[0]
        分給 = bool(名) and 名 != 問物 and (每 and 名 == 每 or (_是人(名, x.型) and (not 每 or 每 in 字()['人'])) or (每 and 名.endswith(每)) or (_裝(名) and (not 每 or 每 == 名 or 每 in ('one', 'them', 'container')))) and (x.型 != '錢')
        if 分給 and (not _有('每個後', 近後)):
            出['分給'].append(x)
        elif _有('自己留', 近前) and _有('給自己', 近後) or _有('剛留', 近前) or _有('剩幾個', 近後):
            出['留'].append(x)
        elif _有('每個後', 近後) or _有('每個前', 近前):
            出['每份'].append(x)
        else:
            出['一共'].append(x)
    在 = {(x.句, x.起) for x in 出['分給']}
    出['一共'] = [x for x in 出['一共'] if (x.句, x.起) not in 在]
    出['每'], 出['全'] = (每, 全)
    while (x := next((x for x in 出['一共'] if any((_並排(句們, x, y) for y in 出['分給']))), None)):
        出['一共'].remove(x)
        出['分給'].append(x)
    return 出

def _並排(句們: list, 甲, 乙) -> bool:
    if 甲.句 != 乙.句 or 甲.起 == 乙.起 or (not 甲.名) or (not 乙.名) or (_根(甲.名) == _根(乙.名)):
        return False
    前, 後 = sorted((甲, 乙), key=lambda x: x.起)
    同 = all((_裝(_根(x.名)) and x.型 != '一群人' for x in (甲, 乙))) or all((_是人(_根(x.名), x.型) for x in (甲, 乙)))
    return 同 and bool(re.fullmatch(' (?:[a-z]+ ){0,2}[a-z]+(?:,| and|, and) ', 句們[甲.句][前.迄:後.起]))

def _只看問的(認: dict) -> bool:
    from .每份連著乘 import _原形
    問字 = {_原形(w) for w in re.findall('[a-z]+', 認['頭'].lower())}
    if 認['問物'] and 認['一共'] and (認['問物'] not in {_根(x.名) for x in 認['一共'] if x.名}) and all((x.名 for x in 認['一共'])) and (not any((認['問物'] in _根們(' '.join(x.串)) for x in 認['一共']))):
        return False
    點樣 = [bool({_原形(w) for w in x.串} & 問字) for x in 認['一共'] if x.串]
    if any(點樣) and (not all(點樣)):
        return False
    名們 = {_根(x.名) for x in 認['一共'] if x.名}
    問到 = 名們 & 問字
    if len(名們) < 2 or len(問到) != 1:
        return True
    要 = 問到.pop()
    if len(認['分給']) < 2:
        return all((x.型 == '時間' for x in 認['一共'] if x.名 and _根(x.名) != 要))

    def 段(x):
        句 = 認['句們'][x.句]
        頭 = max((m.end() for m in re.finditer(字()['分界'], 句[:x.起])), default=0)
        return {_原形(w) for w in re.findall('[a-z]+', 句[頭:x.起].lower())}
    認['一共'] = [x for x in 認['一共'] if not x.名 or _根(x.名) == 要]
    認['分給'] = [x for x in 認['分給'] if not 段(x) & 名們 - {要}]
    return True

def _根們(文: str) -> set:
    return {_根(w) for w in re.findall('[a-z]+', 文.lower())}

def _同類(x, 認: dict) -> bool:
    return bool(_有('平分', 認['句們'][x.句])) or _是人(_根(x.名), x.型) or _裝(_根(x.名))

def _不相干(認: dict) -> None:
    from .每份連著乘 import _原形
    問字 = {_原形(w) for w in re.findall('[a-z]+', 認['頭'].lower())}
    主 = {_根(x.名) for x in 認['一共'] if x.名 and _根(x.名) in 問字}
    if 主:
        認['一共'] = [x for x in 認['一共'] if not x.名 or _根(x.名) in 主 or _同類(x, 認)]

def _照先後(們: list) -> list:
    return sorted(們, key=lambda x: (x.句, x.起))

def _幾個人(認: dict) -> int | None:
    if len(認['分給']) > 1 and all((_並排(認['句們'], a, b) for a, b in zip(_照先後(認['分給']), _照先後(認['分給'])[1:]))):
        return int(sum((x.值 for x in 認['分給']))) if all((x.值.denominator == 1 for x in 認['分給'])) else None
    分給 = {x.值 for x in 認['分給']}
    if len(分給) > 1:
        return None
    名單 = len(認['名單'])
    if not 分給:
        if 自己也分(認['全']) and (誰 := _分的那個人(next((x for x in 認['句們'][:-1] if _有('平分', x)), ''))) and (誰 not in 認['名單']):
            return 名單 + 1 if 名單 else None
        return 名單 if 名單 > 1 else None
    幾 = 分給.pop()
    if 幾.denominator != 1 or 幾 < 1:
        return None
    前 = 認['句們'][認['分給'][0].句][:認['分給'][0].起]
    if re.search('\\b(?!And\\b)[A-Z][a-z]+ and (?:his |her |their )?$', 前):
        return int(幾) + 1
    自己 = _有('自己也算', 認['全'])
    if 自己:
        後 = 認['全'][自己.end():]
        if 'sel' in 自己[0].lower() or _有('人頭', 後):
            return int(幾) + 1
    return int(幾)

def 自己也分(題: str) -> bool:
    return bool(_有('自己也算', 題))

def _沒有又給(題: str) -> str:
    段 = re.split('(?<=\\.) ', 題)
    名單 = set(_名單(段))
    留, 分過 = ([], False)
    for 句 in 段:
        m = re.search(字()['分完又給'], 句) if 分過 else None
        if not m or not {m['給'], m['收'] or m['收二']} <= 名單:
            留.append(句)
        分過 = 分過 or bool(_有('平分', 句))
    return ' '.join(留)

def _分的那個人(句: str) -> str:
    import 基本
    import 螺旋語 as 語
    行 = 基本.讀(句) if 句 else []
    人 = {d['號']: d['原字'] for d in 語.取欄(行, '詞') if d['型別'] == '人' and d['原字'][:1].isupper()}
    主 = [人.get(d['誰'], '') for d in 語.取欄(行, '角') if d['角色'] == '主']
    return 主[0] if len(主) == 1 else ''

def _拿別人的來分(句們: list, 物: list, 分句: str) -> bool:
    import 基本
    import 螺旋語 as 語

    def 誰(句) -> tuple:
        行 = 基本.讀(句)
        人 = {d['號']: d['原字'] for d in 語.取欄(行, '詞') if d['型別'] == '人' and d['原字'][:1].isupper()}
        主 = [人.get(d['誰'], '') for d in 語.取欄(行, '角') if d['角色'] == '主']
        大家 = any((d['角色'] == '受' and d['誰'].startswith('代') for d in 語.取欄(行, '角'))) or any((d['原形'] in ('all', 'both') for d in 語.取欄(行, '字')))
        return (主[0] if len(主) == 1 else '', {*人.values()}, 大家)
    分的人, _, 大家 = 誰(分句)
    return bool(分的人) and (not 大家) and any((人 not in ('', 分的人) and 分的人 not in 提 for 人, 提, _ in (誰(句們[x.句]) for x in 物)))

def 答(題: str) -> tuple:
    if not 題.replace('—', ', ').isascii() or not re.search('\\?\\s*$', 題) or (not _有('平分', 題)) or (not _有('一樣', 題)) or _有('不碰', _沒有又給(題)):
        return (None, '')
    if not (認 := _認(題)):
        return (None, '')
    if not _只看問的(認) or (_有('剩下的再分', 題) and (not 認['留'])) or re.search('(?i)\\bthemselves and\\b', 題):
        return (None, '')
    if 認['每'] and 認['每'] not in (*字()['人'], 'container') and (認['每'] not in _根們(' '.join(認['句們'][:-1]))):
        return (None, '')
    _不相干(認)
    頭, 全 = (認['頭'], 認['全'])
    if (幾 := _幾個人(認)) is None or len(認['每份']) > 1 or len(認['留']) > 1:
        return (None, '')
    留 = 認['留'][0].值 if 認['留'] else F(0)
    分句 = [i for i, 句 in enumerate(認['句們'][:-1]) if _有('平分', 句)]
    後們 = [x for x in 認['一共'] if 分句 and x.句 > 分句[-1]] if any((x.句 <= max(分句, default=-1) for x in 認['一共'])) else []
    後來 = {}
    for x in 後們:
        m = re.search(字()['分完又給'], 認['句們'][x.句])
        if not m or not {m['給'], m['收'] or m['收二']} <= set(認['名單']) or 認['每份'] or 認['留']:
            return (None, '')
        for 名, 變 in ((m['給'], -x.值), (m['收'] or m['收二'], x.值)):
            後來[名] = 後來.get(名, F(0)) + 變
    物 = [x for x in 認['一共'] if x not in 後們]
    from .認角色 import 分的那幾個
    from .每次一樣多 import 那幾天做的
    if len((這句 := [x for x in 物 if x.句 in 分句 and x.名 and ((m := 分的那幾個(題)) and m['數'] == str(x.值) or str(x.值) in 那幾天做的(認['句們'][x.句]))])) == 1 and len(物) > 1:
        物 = 這句
        認['留'] = [x for x in 認['留'] if x.值 != 這句[0].值]
        留 = 認['留'][0].值 if 認['留'] else F(0)
    from .每份連著乘 import _原形
    問字 = {_原形(w) for w in re.findall('[a-z]+', 頭.lower())}
    名們 = {_根(x.名) for x in 物 if x.名}
    if len(物) > 1 and (not 認['留']) and any((re.search(f"\\b{字式('其餘')}\\b", 認['句們'][i]) for i in 分句)):
        return (None, '')
    if len(名們) > 1 and (not 名們 <= 問字):
        return (None, '')
    if len(物) > 1 and 分句 and _拿別人的來分(認['句們'], 物, 認['句們'][分句[0]]):
        return (None, '')
    if len(物) > 1 and any((x.型 == '錢' and _有('花掉', 認['句們'][x.句][:x.起]) for x in 物)):
        return (None, '')
    if len(物) > 1 and any((n['怎麼跟'] == '修' and n['值'] == str(x.值) for x in 物 for n in 語.取欄(基本.讀(認['句們'][x.句]), '數'))):
        return (None, '')
    總 = sum((x.值 for x in 物), F(0))
    if {_根(x.名) for x in 認['分給'] if x.名} & {_根(x.名) for x in 認['每份']}:
        return (None, '')
    if 認['每份']:
        一份 = 認['每份'][0].值
        if 物 or _有('每個人', 頭) or (not re.search('(?i)\\b(?:how (?:many|much)|total)\\b', 頭)) or _有('剩', 頭):
            return (None, '')
        return (str(一份 * 幾 + 留), f'一人 {一份} × {幾} 人' + (f'＋自己留 {留}' if 留 else ''))
    if not 物 or (總.denominator != 1 and (not _連續(物[0]))):
        return (None, '')
    if 留:
        if 留 >= 總 or not (_有('先拿掉', 全) or _有('剩幾個', 認['句們'][認['留'][0].句][認['留'][0].迄:])):
            return (None, '')
        總 -= 留
    if _有('還要', 頭) and _有('還要什麼', 頭):
        return (str(-總 % 幾), f'{總} 分給 {幾}，還差幾個才一樣多')
    if _有('剩', 頭):
        return (str(總 % 幾), f'{總} 分給 {幾}，剩幾個')
    點名 = [w for w in 認['名單'] if re.search(f'\\b{w}\\b', 頭)]
    一份 = 總 / 幾
    if 後來:
        if len(點名) != 1 or _有('每個人', 頭) or (一份.denominator != 1 and (not _連續(物[0]))):
            return (None, '')
        return (str(一份 + 後來.get(點名[0], F(0))), f'{總} 平分給 {幾}，後來 {點名[0]} 變 {後來.get(點名[0], 0)}')
    if 一份.denominator != 1 and (not _連續(物[0])):
        if len(物) > 1 or (點名 and len(點名) < len(認['名單']) and (not _有('每個人', 頭))):
            return (None, '')
        from .分不完 import 餘行
        return (str(一份), 餘行(總, 幾))
    if _有('每個人', 頭) or _有('多大', 頭) or (_有('自己那份', 頭) and 自己也分(全)):
        return (str(一份), f'{總} 平分給 {幾}')
    if 點名 and len(點名) < len(認['名單']) and re.search('(?i)\\bhow (?:many|much)\\b', 頭):
        return (str(一份 * len(點名)), f'{總} 平分給 {幾}，{len(點名)} 個人的份')
    return (None, '')

def _連續(x) -> bool:
    import 換成問的單位
    return x.型 == '錢' or bool(x.名 and (u := 換成問的單位._單位(x.名)) and (u.dim != '個數'))
