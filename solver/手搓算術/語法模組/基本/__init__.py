# -*- coding: utf-8 -*-
from __future__ import annotations
import random
import re
from functools import lru_cache
import 數詞
import 文法部件
import 螺旋語 as 語
from 基本 import 動作的, 合理, 名詞的, 多義的, 數的, 小字的, 問的, 提到的, 旁邊的, 省的
from 基本.共用 import 動的號, 表
from 基本.查 import 字的用處
_在哪 = {名: getattr(檔, 名) for 檔 in (名詞的, 數的, 動作的, 小字的, 多義的, 問的, 提到的, 旁邊的) for 名 in vars(檔) if 名 in {p['名'] for p in 表()['零件']}}

def 檢查(零件=None) -> list:
    剩, 層們, 寫了 = (list(表()['零件'] if 零件 is None else 零件), [], set())
    會寫 = {x for p in 剩 for x in p['寫出']}
    for p in 剩:
        if (缺 := [x for x in p['需要'] if x not in 會寫]):
            raise ValueError(f"基本讀者：{p['名']} 需要 {'、'.join(缺)}，沒有零件會寫")
        if p['名'] not in _在哪:
            raise ValueError(f"基本讀者：登記了 {p['名']}，沒有程式")
        if (錯 := [x for x in p['寫出'] if x not in 語.格式()['行頭']]):
            raise ValueError(f"基本讀者：{p['名']} 要寫 {'、'.join(錯)}，螺旋語版本表沒有")
    while 剩:
        還沒寫完 = lambda x: any((x in q['寫出'] for q in 剩))
        層 = [p for p in 剩 if not any((還沒寫完(x) for x in p['需要']))]
        if not 層:
            raise ValueError(f"基本讀者：{'、'.join((p['名'] for p in 剩))} 互相等")
        層們.append(層)
        剩 = [p for p in 剩 if p not in 層]
        寫了 |= {x for p in 層 for x in p['寫出']}
    return 層們
_層們 = 檢查()

def 讀(句: str) -> list:
    return list(_讀過(句))

@lru_cache(maxsize=2048)
def _讀過(句: str) -> tuple:
    from 基本 import 挑, 片語
    行們 = 片語.認(數的.加乘號(_一字一份(挑.讀(句))), 句)
    return (*行們, *省的.是什麼(行們))

def _一字一份(行們: list) -> list:
    修位 = {(d['位'], d['修'].lower()): d['號'] for d in 語.取欄(行們, '修') if d['位']}
    多 = {d['號'] for d in 語.取欄(行們, '詞') if 修位.get((d['位'], d['原字'].lower()), d['號']) != d['號']}
    if not 多:
        return 行們
    自己的 = lambda x: 語.種類(x) in ('詞', '提到', '候')
    有事 = {格 for x in 行們 if not 自己的(x) for 格 in x.split('｜')[1:]}
    return [x for x in 行們 if not (自己的(x) and x.split('｜')[1] in 多 - 有事)]

def 照著讀(句: str, 亂: int | None=None, 當: dict | None=None) -> list:
    外, 旁 = _先整理(句, 當)
    段們 = _補省略(str(外))
    if 段們 == [str(外)]:
        段們 = [外]
    else:
        段們 = [_接位(x, 外) for x in 段們]
    出 = _讀一段(句, 亂) if str(段們[0]) == 句 and (not 當) else _合(句, [_讀一段(str(x), 亂) for x in 段們], 段們)
    for k, x in enumerate(出):
        if 語.種類(x) in ('數', '問') and (d := 語.取欄([x], 語.種類(x))[0])['位'] and (int(d['位']) in 外.原字):
            出[k] = 語.行(語.種類(x), *(d | {'原字': 外.原字[int(d['位'])]}).values())
            if 語.種類(x) == '數' and 'percent' in 外.原字[int(d['位'])]:
                出.append(語.行('要', 'x*100', 100, 外.原字[int(d['位'])], d['位'], '問數'))
        elif 語.種類(x) == '字' and (d := 語.取欄([x], '字')[0])['原形'] == 'together' and d['位'] and (int(d['位']) in 外.原字):
            出[k] = 語.行('字', *(d | {'原字': 外.原字[int(d['位'])]}).values())
        elif 語.種類(x) == '代' and (d := 語.取欄([x], '代')[0])['位'] and (int(d['位']) in 外.原字):
            出[k] = 語.行('代', *(d | {'原字': 外.原字[int(d['位'])]}).values())
        elif 語.種類(x) == '詞' and (d := 語.取欄([x], '詞')[0])['原形'] == 'sum' and d['位'] and (int(d['位']) in 外.原字):
            出[k] = 語.行('詞', *(d | {'原字': 外.原字[int(d['位'])]}).values())
    出 = 旁邊的.分哪一種(句, _換回來(出, 外, 當) if 當 else 出)
    return 出 + [語.行('旁', 句[a:b], a, '旁的話') for a, b in 旁]

def _換回來(行們: list, 外, 當: dict) -> list:
    import 詞形
    出, 定 = ([], set())
    for x in 行們:
        種 = 語.種類(x)
        d = 語.取欄([x], 種)[0] if 種 in ('詞', '字') else {}
        if d.get('位') and int(d['位']) in 當:
            字 = 外.原字[int(d['位'])]
            定.add(d['號'])
            x = 語.行(種, *(d | {'原字': 字, '原形': 字 if 當[int(d['位'])] == '人' and 字[0].isupper() else 詞形.幹(字) or 字} | ({'屬於': ''} if 種 == '詞' else {})).values())
        elif 種 == '提到' and (t := 語.取欄([x], 種)[0])['位'] and (int(t['位']) in 當) and (t['怎麼'] == '名字'):
            x = 語.行(種, *(t | {'憑': 外.原字[int(t['位'])]}).values())
        出.append(x)
    return [x for x in 出 if 語.種類(x) != '候' or 語.取欄([x], '候')[0]['號'] not in 定]

def _先整理(句, 當=None) -> tuple:
    import 補省略
    from 基本 import 換寫
    換們, 旁, 到, 塊 = ([], [], 0, [])
    for 做 in (換寫.夾在中間的合計, 換寫.有的合起來, 換寫.全部平分, 換寫.被給的每人, 換寫.零度以下, 換寫.幾十年, 換寫.鈔票, 換寫.存的錢, 換寫.比完又說一次, 換寫.用錢付, 換寫.還在, 換寫.燒完了, 換寫.上午下午, 換寫.裝滿時, 換寫.被放滿, 換寫.地方在前, 換寫.長乘寬, 換寫.長乘寬的東西, 換寫.一開始, 換寫.比的to, 換寫.每幾個配幾個, 換寫.兩色各是一種, 換寫.幾份的什麼, 換寫.比的第二種, 換寫.打幾折, 換寫.省掉的that_are, 換寫.比的空格, 換寫.又一半, 換寫.幾個半單位, 換寫.幾次每, 換寫.說是幾個, 換寫.幾倍的數目, 換寫.一半的, 換寫.倍的那個, 換寫.句首的時候, 換寫.在旁邊的說法, 換寫.大寫的不, 換寫.問幾成, 換寫.最多最少, 換寫.斜線的每, 換寫.沒寫零, 換寫.錢號在後, 換寫.縮寫比什麼, 換寫.每個除了幾個, 換寫.第幾頁, 換寫.另外多付, 換寫.還有多久, 換寫.第幾和第幾, 換寫.一個樣子一份, 換寫.句尾的編號, 換寫.除了的說法, 換寫.跟誰比, 換寫.列在後面, 換寫.每幾個有幾個, 換寫.幾個裡面幾個, 換寫.省掉的那是, 換寫.每一個的, 換寫.句尾單位, 換寫.走去哪裡每天, 換寫.旁的話, 換寫.速度縮寫, 換寫.幾點, 換寫.共用的名詞, 換寫.兩頭共用, 換寫.在用, 換寫.省掉的of, 換寫.省掉的that, 換寫.重說的有, 換寫.句尾的combined, 換寫.歲數的合計, 換寫.幾個的合計, 換寫.錢的合計, 換寫.有一共):
        換們 += [(a, b, 新, 做) for a, b, 新 in 做(句) if not any((a < y and x < b for x, y, *_ in 換們))]
    原字 = {}
    for 位, 型 in (當 or {}).items():
        字 = re.match('[A-Za-z]+', 句[位:])[0]
        原字[位] = 字
        換們.append((位, 位 + len(字), [(多義的.替身(字, 型, 句), 位)], 多義的.替身))
    for a, b, 新, 做 in sorted(換們, key=lambda x: x[:2]):
        塊 += [(句[到:a], 到), *新]
        if 做 in (換寫.旁的話, 換寫.重說的有, 換寫.歲數的合計, 換寫.有的合起來, 換寫.有一共, 換寫.存的錢, 換寫.比完又說一次, 換寫.被放滿) and re.search('\\w', 句[a:b]):
            m = re.search('\\w.*\\w', 句[a:b])
            旁.append((a + m.start(), a + m.end()))
        elif 做 is 換寫.全部平分:
            旁.append((a, a + len('All of')))
            原字[新[0][1]] = 句[新[0][1]:b]
        elif 做 is 換寫.幾倍的數目:
            if 新 and 新[0][1] == a:
                頭 = re.match('[A-Za-z]+', 句[a:])
                原字 |= {a: 頭[0]} if 頭 and 頭[0] != 新[0][0] and (頭[0] in 數詞.倍數詞) else {}
                旁 += [(a + m.start(), a + m.end()) for m in re.finditer('\\bthe (?:number|amount) of\\b', 句[a:b])]
            elif not 新 or 句[a:b] == 'that':
                旁.append((a + (句[a] == ' '), b))
        if 做 is 換寫.歲數的合計 and 新 and (新[0][1] is not None):
            原字[新[0][1]] = 句[新[0][1]:新[0][1] + 5]
        elif 做 is 換寫.零度以下:
            數塊 = next((x for x in 新 if x[1] is not None), 新[0])
            原字[數塊[1]] = 數塊[0].strip(' -')
            if 數塊[1] > a:
                旁.append((a, 數塊[1]))
        elif 做 in (換寫.幾點, 換寫.問幾成, 換寫.又一半, 換寫.幾個半單位, 換寫.幾次每, 換寫.說是幾個, 換寫.在用, 換寫.燒完了, 換寫.句尾的combined, 換寫.幾個的合計, 換寫.每幾個有幾個, 換寫.走去哪裡每天):
            原字[a] = 句[a:b]
        到 = b
    塊 = [x for x in [*塊, (句[到:], 到)] if x[0]]
    if 旁 and 塊 and 塊[0][1] and 塊[0][0][0].islower():
        塊[0] = (塊[0][0][0].upper() + 塊[0][0][1:], 塊[0][1])
    段 = 補省略.段(塊)
    段.原字 = 原字
    return (段, 旁)

def _接位(內, 外):
    import 補省略
    塊 = []
    for t, p in 內.塊 if hasattr(內, '塊') else [(內, 0)]:
        for i, 字 in enumerate(t):
            q = None if p is None else 外.原位(p + i)
            if 塊 and (塊[-1][1] is None and q is None or (塊[-1][1] is not None and q == 塊[-1][1] + len(塊[-1][0]))):
                塊[-1] = (塊[-1][0] + 字, 塊[-1][1])
            else:
                塊.append((字, q))
    return 補省略.段(塊)

def _補省略(句) -> list:
    import 補省略
    from 基本.分筆 import 冒號清單 as 分筆_清單, 代替的字 as 分筆_代替, 分筆, 兩句同動詞 as 分筆_同, 多長的字 as 分筆_長
    import 數
    import 骨架
    if (們 := 分筆_清單(句)):
        return 們
    件們 = [x for x, *_ in 補省略.補(句)] if ' and ' in 句 or ',' in 句 else [句] if 分筆_代替.search(句) or 分筆_長.search(句) or 分筆_同.search(句) else []
    if len(件們) > 1 and (not 數.吃數(str(件們[0]))) and (not any((t.pos_ in ('VERB', 'AUX') for t in 骨架._剖(str(件們[0]))))):
        件們 = [句]
    段們 = [y for x in 件們 for y in 分筆(x)]
    段們 = [補省略.段([*y.塊[:-1], (y.塊[-1][0][:-1], y.塊[-1][1]), (' .', None)]) if hasattr(y, '塊') and y.塊[-1][0][-1:] == '.' and re.search('[a-z] [A-Z]\\.$', str(y)) else y for y in 段們]
    return 段們 if len(段們) > 1 or (段們 and str(段們[0]) != 句) else [句]

def _合(句, 讀們, 段們) -> list:

    def 在原句(段, i):
        if (原 := 段.原位(i)) is None and (字 := re.match("\\w[\\w'-]*", str(段)[i:])) and (m := re.search(f'\\b{re.escape(字[0])}\\b', 句)):
            原 = m.start()
        return 原
    出, 有, 幾, 用過 = ([], {}, {}, set())
    for 行們, 段 in zip(讀們, 段們):
        換, 新 = ({'': '', '空': '空'}, [])
        帶數 = {}
        for d in 語.取欄(行們, '數'):
            帶數.setdefault(d['跟'], []).append(在原句(段, int(d['位'])))
        在 = [(在原句(段, int(d['位'])), d['號']) for d in 語.取欄(行們, '詞') if d['位']]
        補的 = {h for 原, h in 在 if 原 is not None and sum((x == 原 for x, _ in 在)) > 1}
        for d in 語.取欄(行們, '修'):
            if d['號'] in 補的 or (d['位'] and 在原句(段, int(d['位'])) is None):
                帶數.setdefault(d['號'], []).append(d['修'])
        for x in 行們:
            種 = 語.種類(x)
            d = 語.取欄([x], 種)[0]
            if '號' in d and '位' in d and (種 != '修') and (d['號'] not in 換):
                頭, 原 = (d['號'].rstrip('0123456789'), 在原句(段, int(d['位'])))
                鍵 = (頭, 原, *帶數.get(d['號'], [])) if 頭 != '動' and 原 is not None else (頭, 原, id(段), '' if 原 is not None else d['位'])
                if 頭 != '動' and 原 is not None and (len(鍵) == 2) and (len((同 := {v for k, v in 有.items() if k[:2] == 鍵})) == 1):
                    有[鍵] = next(iter(同))
                if 鍵 not in 有:
                    幾[頭] = 幾.get(頭, 0) + 1
                    有[鍵] = f'{頭}{幾[頭]}'
                換[d['號']] = 有[鍵]
        for x in 行們:
            種 = 語.種類(x)
            d = 語.取欄([x], 種)[0]
            for k in ('號', '跟', '誰', '對誰', '當成', '依據'):
                if k in d and d[k] in 換:
                    d[k] = 換[d[k]]
            if '號們' in d:
                d['號們'] = '、'.join((換.get(x, x) for x in d['號們'].split('、')))
            for k in ('數的位', '起', '迄'):
                if d.get(k):
                    原 = 在原句(段, int(d[k]) - (k == '迄'))
                    d[k] = '' if 原 is None else 原 + (k == '迄')
            if '位' in d and d['位']:
                原 = 在原句(段, int(d['位']))
                d['位'] = '' if 原 is None else 原
                if 原 is not None and '原字' in d and (句[原:原 + len(d['原字'])].lower() == d['原字'].lower()):
                    d['原字'] = 句[原:原 + len(d['原字'])]
                if 種 == '動' and 原 is not None and (整 := re.match('[A-Za-z]+', 句[原:])) and (整[0] != d['原字']) and (文法部件._原(整[0]) == d['原形']):
                    d['原字'] = 整[0]
            新.append(語.行(種, *d.values()))
        說過 = {d['號'] for d in 語.取欄(出, '提到')}
        出 += [x for x in 新 if x not in 出 and (not (語.種類(x) == '提到' and (d := 語.取欄([x], '提到')[0])['位'] == '' and (d['號'] in 說過)))]
        if len(段們) > 1:
            字在 = [段.原位(i) if 字.strip(' .?!,') else None for i, 字 in enumerate(str(段))]
            動們 = [d['號'] for d in 語.取欄(新, '動')]
            出.append(語.行('段', 段們.index(段) + 1, 動們[0] if 動們 else '', _連起來(set(字在) - {None}, 句), _連起來(set(字在) & 用過, 句), '切段'))
            用過 |= set(字在) - {None}
    return 出

def _連起來(位們, 句) -> str:
    塊 = []
    for i in sorted(位們):
        if 塊 and (not 句[塊[-1][1]:i].strip()):
            塊[-1][1] = i + 1
        else:
            塊.append([i, i + 1])
    return '、'.join((f'{a}-{b}' for a, b in 塊))

def _讀一段(句: str, 亂) -> list:
    from 基本.剖 import 剖, 換字剖
    文 = 剖(句)
    一 = _跑(句, 文, 亂)
    怪一 = 合理.怪(句, 文, 一)
    文二 = 換字剖(句, 文)

    def 再試():
        文三 = 換字剖(句, 文, 連不明=True)
        三 = _跑(句, 文三, 亂) if 文三 is not None else None
        return 三 if 三 is not None and (not 合理.怪(句, 文三, 三)) else 一 + 怪一
    根 = lambda x: next((t.pos_ for t in x if t.dep_ == 'ROOT'), '')
    if 文二 is None or (根(文) in ('VERB', 'AUX') and 根(文二) not in ('VERB', 'AUX')):
        return 再試() if 怪一 else 一
    二 = _跑(句, 文二, 亂)
    怪二 = 合理.怪(句, 文二, 二)
    附一, 附二 = (len(語.取欄(一, '附')), len(語.取欄(二, '附')))
    if not 怪一 and (not 怪二) and (附二 < 附一):
        return 二
    if 怪一 and (not 怪二) and (not 附二):
        return 二
    if 怪一 and (not 怪二):
        return 一 + 怪一
    if 怪一 or 怪二:
        return 再試() if 怪一 and 怪二 else 一 + 怪一
    if 樣子(一) == 樣子(二):
        return 一
    if (誰 := (_人不見了(一, 二) or _每個裡面(一, 二) or _指得清楚(一, 二) or _數跟得上(一, 二))):
        return 誰
    一, 二 = (_補連(一, 二), _補連(二, 一))
    一, 二 = (_補主(一, 二), _補主(二, 一))
    略 = _沒數的事(一, 二)
    不同 = _哪裡不一樣(一, 二, 略)
    return 一 + [語.行('疑', x, '換成普通的字再剖，誰對誰不一樣', '合理') for x in 不同] + [語.行('旁', d['原字'], d['位'], '兩次讀的不同，沒有數') for d in 語.取欄(一, '動') if d['位'] in 略 and 件(一, d) != 件(二, d)]

def _補連(這, 那) -> list:
    在 = lambda 行們: {d['號']: d['位'] for d in 語.取欄(行們, '動')}
    if 在(這) != 在(那) or 語.取欄(這, '連'):
        return 這
    return 這 + [x for x in 語_取(那, '連') if all((語.取欄([x], '連')[0][k] in 在(這) for k in ('號', '對誰')))]

def _人不見了(一, 二) -> list:
    人 = lambda 行們: {d['位'] for d in 語.取欄(行們, '詞') if d['型別'] == '人'}
    有 = lambda 行們: {d['位'] for d in 語.取欄(行們, '詞')}
    編號的 = lambda 行們: {d['位'] for d in 語.取欄(行們, '詞') if d['號'] in {n['跟'] for n in 語.取欄(行們, '數') if n['怎麼跟'] == '編號'}}
    動在 = lambda 行們: {d['位'] for d in 語.取欄(行們, '動')}
    少一, 少二 = (人(二) - 有(一) | 編號的(二) & 動在(一), 人(一) - 有(二) | 編號的(一) & 動在(二))
    return 一 if 少二 and (not 少一) else 二 if 少一 and (not 少二) else []

def _每個裡面(一, 二) -> list:

    def 對(行們):
        詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
        每 = {d['跟'] for d in 語.取欄(行們, '數') if d['值'] in ('each', 'every')}
        角 = 語.取欄(行們, '角')
        帶 = {(d['號'], d['誰']) for d in 角 if d['角色'] == '帶'}
        if any((d['角色'] == '每' and (d['誰'], d['號']) in 帶 for d in 角)):
            return True
        各 = {d['號'] for d in 語.取欄(行們, '字') if d['原字'].lower() == 'each'}
        if any((d['角色'] == '主' and d['誰'] in 各 and any((x['怎麼連'] == '形容' and x['號'] == d['號'] and (x['對誰'] in 詞) for x in 語.取欄(行們, '連'))) for d in 角)):
            return True
        return any((d['角色'] == '處' and d['誰'] in 每 and any((物 == d['號'] and 器 in 詞 and (詞[器]['原形'] == 詞[d['誰']]['原形']) for 器, 物 in 帶)) for d in 角))
    甲, 乙 = (對(一), 對(二))
    return 一 if 甲 and (not 乙) else 二 if 乙 and (not 甲) else []

def _數跟得上(一, 二) -> list:

    def 不合(行們):
        單 = {d['號']: d['原字'] for d in 語.取欄(行們, '詞') if d['單複'] == '單'}
        return any((d['值'].isdigit() and int(d['值']) > 1 and (單.get(d['跟'], d['原字']) != d['原字']) for d in 語.取欄(行們, '數')))
    甲, 乙 = (不合(一), 不合(二))
    return [] if 甲 == 乙 else 二 if 甲 else 一

def _指得清楚(一, 二) -> list:

    def 攤(行們):
        位 = {d['號']: d['位'] for 種 in ('詞', '代', '字', '動') for d in 語.取欄(行們, 種)}
        字 = {d['號']: d['原字'].lower() for d in 語.取欄(行們, '字')}
        角 = 語.取欄(行們, '角')
        那裡 = {d['號']: d['誰'] for d in 角 if d['角色'] == '受' and d['依據'] == '那裡有'}
        糊, 清 = (set(), set())
        for d in 角:
            格 = (位.get(d['號'], ''), d['角色'])
            if d['角色'] in ('主', '受', '到') and (字.get(d['誰']) in ('that', 'who', 'which', 'each') or (d['誰'].startswith('字') and d['誰'] not in 字)):
                糊.add(格)
            elif d['角色'] == '帶' and d['號'] in 那裡:
                糊.add((位.get(那裡[d['號']], ''), '帶', 位.get(d['誰'], '')))
            else:
                清.add((*格, 位.get(d['誰'], d['誰'])))
        return (糊, 清)
    糊一, 清一 = 攤(一)
    糊二, 清二 = 攤(二)
    if {d['位'] for d in 語.取欄(一, '動')} != {d['位'] for d in 語.取欄(二, '動')}:
        return []
    好 = lambda 糊, 清, 別糊, 別清: 糊 and (not 別糊) and all((any((c[:len(g)] == g for c in 別清)) for g in 糊)) and (清 <= 別清) and all((any((c[:len(g)] == g for g in 糊)) or c[1] == '每' for c in 別清 - 清))
    return 二 if 好(糊一, 清一, 糊二, 清二) else 一 if 好(糊二, 清二, 糊一, 清一) else []

def _補主(這, 那) -> list:
    動 = {d['位']: d for d in 語.取欄(這, '動')}
    if set(動) != {d['位'] for d in 語.取欄(那, '動')}:
        return 這
    那號 = {d['號']: d['位'] for d in 語.取欄(那, '動')}
    有主 = {d['號'] for d in 語.取欄(這, '角') if d['角色'] == '主'}
    補 = [(動[那號[d['號']]]['號'], x) for x in 語_取(那, '角') if (d := 語.取欄([x], '角')[0])['角色'] == '主' and d['依據'].startswith('跟 ') and (d['號'] in 那號)]
    補 = [(號, x) for 號, x in 補 if 號 not in 有主 and next((d for d in 動.values() if d['號'] == 號))['情形'] == '不知道']
    這詞, 那詞 = ({d['號']: d['位'] for 種 in ('詞', '代') for d in 語.取欄(行們, 種)} for 行們 in (這, 那))
    補 = [(號, x) for 號, x in 補 if 這詞.get((誰 := 語.取欄([x], '角')[0]['誰'])) == 那詞.get(誰)]
    號們 = {號 for 號, _ in 補}
    return [x for x in 這 if not (語.種類(x) == '連' and (d := 語.取欄([x], '連')[0])['號'] in 號們 and (d['怎麼連'] == '形容'))] + [語.行('角', *(語.取欄([x], '角')[0] | {'號': 號}).values()) for 號, x in 補]

def 件(行們, 動) -> set:
    我 = next((d for d in 語.取欄(行們, '動') if d['位'] == 動['位']), None)
    在 = {d['號']: d['位'] for 種 in ('詞', '代', '字', '動') for d in 語.取欄(行們, 種)}
    return {(d['角色'], 在.get(d['誰'], d['誰'])) for d in 語.取欄(行們, '角') if 我 and d['號'] == 我['號']} | {我 and 我['情形']}

def _沒數的事(一, 二) -> set:
    出 = None
    for 行們 in (一, 二):
        有數 = {d['跟'] for d in 語.取欄(行們, '數') if d['原字'].lower() not in ('a', 'an', 'the')}
        類 = {d['號']: d['類'] for d in 語.取欄(行們, '類')}
        碰 = {d['號'] for d in 語.取欄(行們, '角') if d['誰'] in 有數} | 有數
        沒 = {d['位'] for d in 語.取欄(行們, '動') if d['號'] not in 碰 and (類.get(d['號'], '') not in 表()['動到數量的類'] or d['情形'] == '不知道')}
        出 = 沒 if 出 is None else 出 & 沒
    return 出

def _哪裡不一樣(一, 二, 略=frozenset()) -> list:

    def 在哪(行們):
        return {d['號']: d['位'] for 種 in ('詞', '代', '字', '動') for d in 語.取欄(行們, 種)}

    def 件們(行們):
        位, 出 = (在哪(行們), set())
        那裡有 = {d['號'] for d in 語.取欄(行們, '當') if d['依據'] == '那裡有'}
        時間們 = {d['號'] for d in 語.取欄(行們, '詞') if d['型別'] == '時間'}
        for d in 語.取欄(行們, '角'):
            if 位.get(d['號'], '') in 略 and 動的號(d['號']):
                continue
            色 = '受' if d['角色'] == '量' else d['角色']
            色 = '久' if 色 == '受' and d['誰'] in 時間們 else 色
            if d['誰'] in 位 and 色 == '處' and (not 動的號(d['號'])) and any((x['角色'] == '處' and x['誰'] == d['誰'] and 動的號(x['號']) for x in 語.取欄(行們, '角'))):
                continue
            if d['誰'] in 位:
                出.add((位[d['誰']], 色, 位.get(d['號'], '')))
            elif d['誰'] == '空' and d['號'] not in 那裡有:
                出.add((位.get(d['號'], ''), 色, d['誰']))
            if 色 == '屬':
                出.add((位.get(d['號'], ''), 色, 位.get(d['誰'], '')))
        for d in 語.取欄(行們, '數'):
            出.add((位.get(d['跟'], d['位']), d['值'], d['怎麼跟'], d['位']))
        for d in 語.取欄(行們, '修'):
            出.add((d['位'], '修動作', '') if 動的號(d['號']) else (位.get(d['號'], ''), '修', d['修']))
        for d in 語.取欄(行們, '動'):
            if d['位'] not in 略:
                出.add((d['位'], '情形', d['情形']))
        for d in 語.取欄(行們, '連'):
            if d['怎麼連'] == '形容' and 位.get(d['號'], '') in 略:
                continue
            出 |= {(位.get(d[k], ''), '連', d['怎麼連']) for k in ('號', '對誰')}
        for d in 語.取欄(行們, '當'):
            出.add((位.get(d['號'], ''), '當', 位.get(d['當成'], d['當成'])))
        for d in 語.取欄(行們, '沒讀'):
            出.add((位.get(d['號'], ''), '沒讀', ''))
        return 出
    別的 = lambda 行們: sorted((x for x in 行們 if 語.種類(x) in ('要', '群', '段')))
    號在 = {p: h for h, p in 在哪(一).items()}
    位們 = {x[0] for x in 件們(一) ^ 件們(二)}
    return [''] if 別的(一) != 別的(二) or not 位們 <= set(號在) else [號在[p] for p in sorted(位們, key=int)]

def _跑(句, 文, 亂) -> list:
    行們 = []
    for 層 in _層們:
        層 = list(層)
        if 亂 is not None:
            random.Random(亂).shuffle(層)
        新 = []
        for p in 層:
            出 = _在哪[p['名']](句, 文, tuple(行們))
            if (外 := ({語.種類(x) for x in 出} - set(p['寫出']))):
                raise ValueError(f"基本讀者：{p['名']} 寫了沒登記的 {'、'.join(外)}")
            新 += 出
        if (重 := {x for x in 新 if 新.count(x) > 1}):
            新 = list(dict.fromkeys(新)) + [語.行('疑', 語.取欄([x], 語.種類(x))[0].get('號', ''), f"{語.拆(x)[1].get('寫的', '')} 把同一行寫了兩次", 語.拆(x)[1].get('寫的', '')) for x in sorted(重)]
        行們 += sorted(新, key=lambda x: _排(x, 文))
    return 行們

def _排(x: str, 文):
    d = 語.取欄([x], 語.種類(x))[0]
    位 = d.get('位') or next((t.idx for t in 文 if 文.user_data['號'][t.i] == d.get('號')), 0) if '起' not in d else d['起']
    return (int(位), 語.種類(x), x)

def 衝突(行們: list) -> list:
    格 = {}
    for x, d in zip(語_取(行們, '角'), 語.取欄(行們, '角')):
        if d['角色'] == '量' and {'往前', '往後'} & {*字的用處(d['依據'])}:
            continue
        格.setdefault((d['號'], d['角色']), {}).setdefault(d['寫的'], []).append((d['誰'], x))
    return [x for 們 in 格.values() if len({frozenset((g for g, _ in v)) for v in 們.values()}) > 1 and len(們) > 1 for v in 們.values() for _, x in v]

def 語_取(行們: list, 種: str) -> list:
    return [x for x in 行們 if 語.種類(x) == 種]

def 樣子(行們: list, 看='原形') -> str:
    詞 = {d['號']: d[看].lower() for d in 語.取欄(行們, '詞')} | {d['號']: d['原字'].lower() for 種 in ('字', '代') for d in 語.取欄(行們, 種)}
    東西 = {d['號'] for d in 語.取欄(行們, '詞')}
    同 = {d['號']: d['當成'] for d in 語.取欄(行們, '當') if d['當成'] in 東西}
    修, 數, 屬 = ({}, {}, {})
    for d in 語.取欄(行們, '修'):
        修.setdefault(d['號'], []).append(d['修'])
    for d in 語.取欄(行們, '數'):
        數.setdefault(d['跟'], []).append({'其中': '其中', '倍': '倍', '第幾': '第', '編號': '號', '除了': '除了', '修': '-', '合起來': '合起來', '比': '比'}.get(d['怎麼跟'], '') + d['值'])
    for d in 語.取欄(行們, '角'):
        if d['號'] in 東西 or d['號'].startswith('字'):
            屬.setdefault(同.get(d['號'], d['號']), []).append((d['角色'], d['誰']))
    省的 = {d['跟'] for d in 語.取欄(行們, '數') if d['值'] == 'x' and d['怎麼跟'] != '程度'}
    不 = {(d['號'], d['角色'], d['誰'], {'其中': '其中', '倍': '倍'}.get(n['怎麼跟'], '') + n['值']) for d in 語.取欄(行們, '不帶') for n in 語.取欄(行們, '數') if n['位'] == d['數的位'] and n['跟'] == d['誰']}

    def 角名(r, 過=()):
        原 = 數.get(r['誰'])
        if 原:
            數[r['誰']] = [x for x in 原 if (r['號'], r['角色'], r['誰'], x) not in 不]
        字 = 名(r['誰'], 過)
        if 原:
            數[r['誰']] = 原
        return 字

    def 名(h, 過=()):
        h = 同.get(h, h)
        if h in 過:
            return 詞.get(h, h)
        過 = (*過, h)
        if h.startswith('字') and h in 數:
            裡 = sorted((f'{色}{名(x, 過)}' for 色, x in 屬.get(h, [])))
            if re.fullmatch('[a-z]+', 詞.get(h, '')) and all((x.startswith('倍') or x == 'x' for x in 數[h])) and (h not in 省的):
                return ' '.join([*sorted(數[h]), 詞[h]])
            return ' '.join([*sorted(修.get(h, [])), '省略的' + ' '.join([*sorted(數[h]), *裡])])
        return ' '.join([*sorted(數.get(h, [])), *sorted((f"{色}{角名({'號': h, '角色': 色, '誰': x}, 過)}" for 色, x in 屬.get(h, []))), *sorted(修.get(h, [])), 詞.get(h, h)])
    當 = {d['號']: d['當成'] for d in 語.取欄(行們, '當') if d['當成'] not in 東西}
    件 = []
    for d in 語.取欄(行們, '動'):
        角 = sorted({f"{r['角色']}={(詞.get(r['依據'], r['依據'] if r['依據'] in ('before', 'after') else '') if r['角色'] == '量' else r['依據'] + ' ' if r['角色'] == '處' and r['依據'] in (*表()['在的介詞'], 'by') and (r['依據'] not in 表()['裝得下的介詞']) else '')}{角名(r)}" for r in 語.取欄(行們, '角') if r['號'] == d['號']})
        件.append(f"{' '.join([*sorted(修.get(d['號'], [])), 當.get(d['號'], d['原形'])])}·{d['情形']}（{'、'.join(角)}）")
    動名 = {d['號']: d['原形'] for d in 語.取欄(行們, '動')}
    件 += [f"{動名[d['號']]} {d['怎麼連']} {動名[d['對誰']]}" for d in 語.取欄(行們, '連') if d['怎麼連'] != '形容']
    漏 = sorted((動名.get(d['號']) or 名(d['號']) for d in 語.取欄(行們, '沒讀')))
    省, 要 = (sorted(數.get('', [])), [d['要'] for d in 語.取欄(行們, '要')])
    return '；'.join(sorted(件)) + (f"｜要 {'、'.join(要)}" if 要 else '') + (f"｜省略 {'、'.join(省)}" if 省 else '') + (f"｜附 {'、'.join(sorted((d['介'] + ' ' + 名(d['誰']) for d in 語.取欄(行們, '附'))))}" if 語.取欄(行們, '附') else '') + (f"｜沒讀 {'、'.join(漏)}" if 漏 else '') + (f'｜疑 {len(疑)}' if (疑 := 語.取欄(行們, '疑')) else '')

def 只留類(行們: list) -> list:
    出 = []
    for x in 行們:
        種 = 語.種類(x)
        if 種 == '候':
            continue
        d = 語.取欄([x], 種)[0]
        if 種 == '詞':
            d |= {'原字': '', '原形': '', '屬於': ''}
        出.append(語.行(種, *({**d, **{k: '' for k in ('位', '數的位', '起', '迄', '字在哪', '抄的') if k in d}}[k] for k in d)))
    return 出
