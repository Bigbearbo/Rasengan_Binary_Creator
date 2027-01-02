# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 尺寸句 as 法
import 數
import 螺旋語 as 語
import 詞形
from 基本 import 查
from 常識.集合 import 說樣子
from 數字前處理 import _序數 as 第幾
_不分 = ('錢', '時間', '單位')

def 底名(字: str) -> str:
    拿掉 = {*第幾, *查.用處的字('又一份', '其餘', '一個', '指前面那個')}
    *前, 末 = 字.lower().split() or ['']
    return ' '.join([w for w in 前 if w not in 拿掉] + [詞形.幹(末) or 末])

def 叫(底: str, n: int) -> str:
    return f'{next((w for w, k in 第幾.items() if k == n))} {底}'
_分得開的 = {'在哪': ('處', '從', '量'), '帶著': ('帶',)}

def _只是走了(動: str, 角: list, 基: list) -> bool:
    是走 = any((d['號'] == 動 and d['類'] == '移動' for d in 語.取欄(基, '類')))
    return 是走 and (not any((d['號'] == 動 and d['角色'] != '主' for d in 角))) and (len([d for d in 語.取欄(基, '數') if d['位']]) == 1)

def _說法(句: str, 基: list, 位: int, 字: str) -> dict:
    末 = (字.partition(' of ')[0].split() or [''])[-1].lower()
    中 = [d for d in 語.取欄(基, '詞') if d['位'] and 位 <= int(d['位']) < 位 + max(len(字), len(d['原字'])) + 1 and (末 in (d['原形'].lower(), d['原字'].lower(), 詞形.幹(d['原字'].lower())))]
    if not 中:
        return {}
    號, 角 = (中[0]['號'], 語.取欄(基, '角'))
    名 = {**{d['號']: d['原形'].lower() for d in 語.取欄(基, '詞')}, **{d['號']: f"代詞 {d['原字'].lower()}" for d in 語.取欄(基, '代')}}
    怎, 憑 = next(((d['怎麼'], d['憑'].lower()) for d in 語.取欄(基, '提到') if d['號'] == 號), ('', ''))
    出 = {'怎': 怎, '憑': 憑, '那個': 怎 == '另外' and 憑 in 查.用處的字('其餘'), '是主': any((d['誰'] == 號 and d['角色'] == '主' for d in 角)), '是受': any((d['誰'] == 號 and d['角色'] == '受' for d in 角)), '少掉': any((d['誰'] == 號 and d['角色'] == '受' and ({x['號']: x['類'] for x in 語.取欄(基, '類')}.get(d['號']) in ('交出去', '用錢換出去', '用掉', '拿到', '用錢換進來', '移動')) for d in 角)), '走了': any((d['誰'] == 號 and d['角色'] == '主' and _只是走了(d['號'], 角, 基) for d in 角)), '跟它比': any((d['誰'] == 號 and d['角色'] in ('比', '倍') for d in 角)), '東西': 怎 == '另外' and (中[0]['型別'] == '一群人' or 中[0]['原形'] in 法.說尺寸的字('說是什麼形')) or bool(中[0]['型別'] not in ('不明', '度量') and 'abstraction' not in 中[0]['屬於']), '問句': any((d['值'] == 'x' for d in 語.取欄(基, '數')))}
    修 = {}
    for d in 語.取欄(基, '修'):
        修.setdefault(d['號'], []).append(d['修'].lower())
    叫法 = lambda h: ' '.join([*修.get(h, []), 名[h]])
    屬 = {d['號']: d['誰'] for d in 角 if d['角色'] == '屬'}
    if 屬.get(號) in 名:
        出['誰的'] = ' '.join((名[h] for h in (屬.get(屬[號]), 屬[號]) if h in 名))
    for 欄, 色們 in _分得開的.items():
        if len((們 := {d['誰'] for d in 角 if d['號'] == 號 and d['角色'] in 色們 and (d['誰'] in 名)})) == 1:
            出[欄] = 叫法(們.pop())
    類們 = {d['號']: d['類'] for d in 語.取欄(基, '類')}
    if '在哪' not in 出 and 怎 == '前面的':
        處 = lambda v: sorted(((int(d['位']), d['號']) for d in 語.取欄(基, '詞') if d['位'] and any((r['號'] == v and r['角色'] == '處' and (r['誰'] == d['號']) for r in 角))))
        for d in 角:
            if d['誰'] == 號 and (d['角色'] == '受' and 類們.get(d['號']) not in ('移動', '放', '交出去') or d['角色'] in ('處', '到')):
                if (後 := [h for p, h in 處(d['號']) if p > int(中[0]['位'])]):
                    出['在哪'] = 叫法(後[0])
    有它 = [d['號'] for d in 角 if d['誰'] == 號 and d['角色'] == '受' and (類們.get(d['號']) in ('有', '拿到', '用錢換進來'))]
    if '誰的' not in 出 and 怎 in ('新的', '另外') and (len(有它) == 1) and (len((主 := [d['誰'] for d in 角 if d['號'] == 有它[0] and d['角色'] == '主'])) == 1) and (主[0] in 名):
        出['誰的'] = 名[主[0]]
    return 出

def _歸(帳) -> dict:
    出: dict = {}
    for d in 語.取欄(帳.行們, '歸'):
        出.setdefault(d['代號'], {})[d['哪種']] = d['值']
    return 出

def _名字們(基) -> list:
    稱 = {int(d['位']) + len(d['原字']) + 1: d['原字'] + ' ' for d in 語.取欄(list(基), '字') if d['原字'].endswith('.') and d['原字'][:1].isupper()}
    return [稱.get(int(d['位']), '') + d['原字'] for d in 語.取欄(list(基), '詞') if d['型別'] == '人' and d['原字'][:1].isupper() and (d['單複'] == '單')]

def _是誰的(說: dict, 句行人: list, 帳, 底: str='') -> dict:
    import 補空格
    主 = 說.get('誰的', '')
    if 主 not in ('代詞 his', '代詞 her'):
        return 說
    要 = 'm' if 主.endswith('his') else 'f'
    人們 = {x.字.lower() for x in 帳.提過.values() if x.類 == '人' and x.字[:1].isupper() and (not x.多)} | {w.lower() for w in 句行人}
    人們 = {w for w in 人們 if not any((w != o and w in o.split() for o in 人們))}
    候 = [w for w in 人們 if 補空格._性別(w.capitalize()) in (None, 要)]
    別人 = [x.字 for x in 帳.提過.values() if not x.多 and 底名(x.字) != 底 and (x.類 == '人' and x.字[:1].islower() and (補空格._性別(x.字) in (None, 要)) or (x.類 == '未定' and x.字[:1].isupper()))]
    return {**說, '誰的': 候[0], '代詞': 主.split()[1]} if len(候) == 1 and (not 別人) else 說

def _不同(甲: str, 乙: str) -> bool | None:
    if not 甲 or not 乙:
        return None
    return 甲 != 乙 if 甲.startswith('代詞') == 乙.startswith('代詞') else None

def 換了主人(句: str, 們: list, 位: int) -> bool:
    主 = lambda p: (m := re.search("\\b([A-Z][a-z]+)'s (?:[a-z]+ )?$", 句[:p])) and m[1]
    return bool(主(位)) and all((主(p) and 主(p) != 主(位) for p in 們))

def 歸行(句: str, 句行: str, 基: list, 帳, 誰寫: str, 說哪一個=(), 通稱們=()) -> list:
    出, 這句 = ([], re.findall('([^、=]+)=([^=]+)=(.+?)(·多)?@(\\d+)', 語.取欄([句行], '句')[0]['提到']))
    角, 名 = (語.取欄(基, '角'), {d['號']: d for d in [*語.取欄(基, '詞'), *語.取欄(基, '代')]})
    for 代, 類, 字, 多, 位 in 這句:
        if 多 or 類 in _不分 or 字[:1].isupper():
            continue
        說 = _是誰的(_說法(句, 基, int(位), 字), _名字們(基), 帳, 底名(字))
        出 += [語.行('歸', 代, k, 說[k], f'{字}@{位}', 誰寫) for k in ('誰的', '代詞', *_分得開的) if k in 說]
        if 說.get('怎') in ('另外', '前面的') and 代 not in 帳.提過:
            出.append(語.行('歸', 代, '叫', 說['怎'], f'{字}@{位}', 誰寫))
        if int(位) in 通稱們 and 說.get('怎') != '另外' and (not {'誰的', *_分得開的} & {*說}):
            出.append(語.行('歸', 代, '叫', '通稱', f'{字}@{位}', 誰寫))
        出 += [語.行('歸', 代, '說一個', '1', f"{d['原字']}@{d['位']}", 誰寫) for d in 語.取欄(基, '數') if d['位'] and int(d['位']) in 說哪一個 and (int(位) - 9 <= int(d['位']) <= int(位))]
    for v in (d['號'] for d in 語.取欄(基, '類') if d['類'] in ('移動', '放')):
        受, 到 = ([d['誰'] for d in 角 if d['號'] == v and d['角色'] == 色] for 色 in ('受', '到'))
        if len(受) != 1 or len(到) != 1 or 到[0] not in 名 or (受[0] not in 名):
            continue
        x = 名[受[0]]
        候 = [代 for 代, _, _, 多, 位 in 這句 if not 多 and int(位) <= int(x['位']) < int(位) + 40 and (句[int(位):int(x['位'])].count(' ') < 3)] if x['號'][:1] != '代' else [k for k in _歸(帳) if k in 帳.提過 and (not 帳.提過[k].多) and ('在哪' in _歸(帳)[k])]
        if len(候) == 1 and 名[到[0]].get('原形'):
            出.append(語.行('歸', 候[0], '在哪', 名[到[0]]['原形'].lower(), f"{x['原字']}@{x['位']}", 誰寫))
    return 出

def 都叫(問的: str, 這個: str) -> bool:
    字們 = lambda s: {詞形.單(w) or w for w in s.lower().split()}
    return 字們(問的) <= 字們(這個)

def 是另一個(甲: str, 乙: str) -> bool:
    頭, _, 尾 = 甲.lower().partition(' ')
    return 頭 in (*第幾, '又') and 尾 == 乙.lower()

def 是裡面的一個(甲: str, 乙: str) -> bool:
    return 是另一個(甲, 乙) or 甲.lower() == f'first {乙.lower()}'

def _第幾(x) -> int:
    return 第幾.get(x.字.split()[0].lower(), 1)

def _說過幾個(底: str, 帳) -> int:
    群 = {x.號 for x in 帳.提過.values() if 底名(x.字) == 底}
    return max((int(f[5]) for f in 帳.事實 if f[0] == '量' and f[4] in 群 and str(f[5]).isdigit()), default=0)

def _說過合起來(底: str, 帳) -> bool:
    群 = {x.號 for x in 帳.提過.values() if 底名(x.字) == 底}
    return any((f[0] == '率' and f[4] in 群 and str(f[3])[:1].isdigit() and (['性質', '上限'] not in f) for f in 帳.事實))

def _照歸屬(說: dict, 群: list, 歸: dict, 底: str) -> tuple | None:
    比 = {x.號: [_不同(說.get(k, ''), 歸.get(x.號, {}).get(k, '')) for k in ('誰的', *_分得開的)] for x in 群}
    同 = [x for x in 群 if False in 比[x.號] and True not in 比[x.號]]
    if len(同) == 1:
        return ('同', 同[0])
    if (說不準 := next((x for x in 群 if True not in 比[x.號] and 說.get('誰的') and 歸.get(x.號, {}).get('誰的')), None)):
        from 概念.行成事實_相似 import 是大小的字
        if len(群) == 1 and str(說['誰的']).startswith('代詞') and 是大小的字(底):
            return ('同', 群[0])
        return ('不清', f"{說['誰的']} 的 {底} 和 {歸[說不準.號]['誰的']} 的 {底} 是不是同一個，看不出來")
    return ('新', 叫(底, len(群) + 1)) if not 同 and all((True in v for v in 比.values())) else None

def _不只一個(基, 位: int, 字: str) -> bool:
    號 = {d['號'] for d in 語.取欄(list(基), '詞') if d['位'] and 位 <= int(d['位']) < 位 + len(字) + 1}
    return any((d['跟'] in 號 and d['怎麼跟'] == '幾個' and (re.fullmatch('\\d+', d['值']) and int(d['值']) > 1 or '/' in d['值']) for d in 語.取欄(list(基), '數')))

def 哪一邊(字: str) -> str:
    from 基本.共用 import 表
    頭 = 字.lower().split()[0]
    return 頭 if ' ' in 字 and 頭 in 表()['在的介詞'] else ''

def 主現在有(句: str, 位: int) -> bool:
    前 = re.findall('[a-z]+', 句[:位].lower())
    return bool({*前} & 查.用處的字('現在')) and bool({*前} & {'has', 'have'})

def 認(句: str, 位: int, 字: str, 類: str, 多: bool, 帳, 是主: bool, 表上有的, 基=(), 通稱=False, 抄的=()) -> tuple | None:
    if 類 == '單位' and re.fullmatch('[a-z]+', 字) and (字 not in {x.字.lower() for x in 帳.提過.values()}) and re.search('\\d $', 句[:位]) and (not re.match('[a-z]+ of\\b', 句[位:])):
        同單位 = [x for x in 帳.提過.values() if x.類 == '單位' and x.字.lower().startswith(字 + ' of ')]
        if len(同單位) == 1:
            return ('同', 同單位[0])
    if 類 in _不分 or 字[:1].isupper():
        return None
    if re.fullmatch('[a-z]+', 字) and 說樣子(字) and (同樣 := [x for x in 帳.提過.values() if x.類 != '單位' and len((詞 := x.字.lower().split())) == 2 and (詞[0] == 字)]):
        return ('同', 同樣[0]) if len(同樣) == 1 else ('不清', f"{字} 是哪一種沒說：{'、'.join((x.字 for x in 同樣))}")
    多 = 多 or _不只一個(基, 位, 字)
    底, 前字 = (底名(字), re.findall('[A-Za-z]+', 句[:位])[-2:])
    全 = [x for x in 帳.提過.values() if not x.多 and x.類 not in _不分 and x.字[:1].islower() and (底名(x.字) == 底)]
    有幾 = _說過幾個(底, 帳)
    if 有幾 > 1 and (not 多) and (not 是主) and ((說的 := _說法(句, list(基), 位, 字)).get('少掉') or (說的.get('走了') and 說的.get('憑') in ('one', '1'))):
        return None
    if 有幾 > 1 and (not 多) and (序 := next((第幾[w] for w in [*re.findall('[A-Za-z]+', 句[:位])[-1:], *字.split()[:-1]] if w.lower() in 第幾), 0)):
        if 序 > 有幾:
            return ('不清', f'只說有 {有幾} 個 {底}，沒有第 {序} 個')
        return next((('同', x) for x in 全 if _第幾(x) == 序), ('新', 叫(底, 序)))
    通稱 = 通稱 and (not _說過合起來(底, 帳))
    if 有幾 > 1 and (not 多) and (not 全) and (not 通稱) and ((看 := _說法(句, list(基), 位, 底)).get('憑') == 'one') and (not 看.get('問句')):
        return ('新', 叫(底, 1))
    if 有幾 > 1 and (not 多) and (not 全) and _說過合起來(底, 帳) and _說法(句, list(基), 位, 底).get('那個'):
        return ('新', 叫(底, 有幾))
    if not 全:
        長 = [x for x in 帳.提過.values() if not x.多 and x.類 not in _不分 and x.字[:1].islower() and (' ' in x.字) and (x.字.lower().endswith(' ' + 字.lower()) or x.字.lower().startswith(字.lower() + ' of ') or 字.lower().endswith(' ' + x.字.lower())) and (哪一邊(x.字) == 哪一邊(字))] if not 多 and 有幾 < 2 else []
        if len(長) == 1 and ' ' not in 字 and ((說它 := _說法(句, list(基), 位, 字)).get('怎') == '另外') and 說它['東西'] and (not 說它['那個']) and (not 有幾):
            return ('新', 叫(底, 2))
        return ('同', 長[0]) if len(長) == 1 and (看 := _說法(句, list(基), 位, 字)).get('怎') == '前面的' and (not {'誰的', *_分得開的} & {*看}) else None
    這序 = next((第幾[w] for w in 字.lower().split()[:-1] if w in 第幾), 0)
    if 抄的 and len(全) == 1 and 這序 and (這序 != _第幾(全[0])):
        return ('新', 叫(底, 這序))
    if 抄的 and len(全) == 1:
        return ('同', 全[0])
    if 抄的 and (not 多) and ({w.lower() for w in [*前字[-1:], *字.split()[:-1]]} <= {*抄的}):
        號們 = [x.號 for x in 帳.提到們[0][1]] if 帳.提到們 else []
        if (剛說 := [x for x in 全 if x.號 in 號們]):
            return ('同', 剛說[0]) if len(剛說) == 1 else None
    if 基 and (not 多) and (看 := _說法(句, list(基), 位, 字)) and (not 看['跟它比']):
        通稱 = 通稱 and 看['怎'] != '另外' and (not {'誰的', *_分得開的} & {*看})
        說的, 歸 = (_是誰的(看, _名字們(基), 帳, 底), _歸(帳))
        if (果 := (_照歸屬(說的, 全, 歸, 底) if {'誰的', *_分得開的} & {*說的} and 說的['東西'] and (說的['怎'] not in ('新的', '另外')) else None)):
            return 果
        if 說的.get('怎') == '新的' and (not 是主) and (說的.get('憑') in ('1', 'one')) and (有幾 > 1) and 主現在有(句, 位):
            return None
        if 說的.get('怎') == '新的' and (not 說的['問句']) and (not 通稱) and (not any((歸.get(x.號, {}).get('叫') == '通稱' for x in 全))) and 說的['東西']:
            return ('新', 叫(底, len(全) + 1))
        if 說的.get('怎') == '另外' and 說的['東西'] and (not 通稱) and (not (說的.get('少掉') and any((歸.get(x.號, {}).get('叫') == '通稱' for x in 全)))):
            前 = [x for x in 全 if 歸.get(x.號, {}).get('叫') == '另外']
            if 說的['那個'] and 有幾 > 2 and (len(全) == 有幾 - 1):
                return ('新', 叫(底, 有幾))
            if len(全) == 2 and len(前) == 1 and 說的['那個']:
                return ('同', 前[0])
            if len(全) == 2 and (not 前) and 說的['那個'] and (len((二 := [x for x in 全 if _第幾(x) == 2])) == 1):
                return ('同', 二[0])
            if not (說的['那個'] and len(全) > 1):
                return ('新', 叫(底, len(全) + 1))
    if 基 and (not 多) and 看.get('跟它比') and 看.get('誰的') and (果 := _照歸屬(_是誰的(看, _名字們(基), 帳, 底), 全, _歸(帳), 底)) and (果[0] == '同'):
        return 果
    說 = {w.lower() for w in [*前字[-1:], *字.split()[:-1]]}
    if not 多 and len(全) > 1 and (序 := next((第幾[w] for w in 說 if w in 第幾), 0)) and (len((那 := [x for x in 全 if _第幾(x) == 序])) == 1):
        return ('同', 那[0])
    群 = [x for x in 全 if x.號 in 表上有的]
    if not 群 and 類 == '未定' and ('another' in 說) and (not 多) and (not 通稱):
        return ('新', 叫(底, len(全) + 1))
    if not 群:
        return None
    if 說 & 查.用處的字('每一個'):
        return None
    if 多:
        幾 = [str(n.值) for n in 數.吃數(' '.join(前字))]
        return ('群', [x.號 for x in 群]) if 是主 and len(群) > 1 and (not 幾 or 幾[-1] == str(len(群))) else None
    if (序 := next((第幾[w] for w in 說 if w in 第幾), 0)):
        if all((x.字.lower().startswith(tuple((f'{w} ' for w in 第幾))) for x in 群)):
            return ('新', 叫(底, 序))
        return ('同', 群[序 - 1]) if 序 <= len(群) else ('新', 叫(底, 序)) if 序 == len(群) + 1 else ('不清', f'第 {序} 個 {底} 前面沒說過')
    if 'another' in 說 or (說 & 查.用處的字('其餘') and len(群) == 1) or (說 & 查.用處的字('一個') and 是主):
        return ('新', 叫(底, len(群) + 1))
    if len(群) > 1 and 基 and ((說的 := _說法(句, list(基), 位, 字)).get('怎') == '前面的') and ((歸 := _歸(帳)) is not None) and (len((那個 := [x for x in 全 if 歸.get(x.號, {}).get('叫') == '前面的'])) == 1) and all((x in 那個 or 歸.get(x.號, {}).get('叫') == '另外' for x in 全)):
        return ('同', 那個[0])
    return ('不清', f'有 {len(群)} 個 {底}，是哪一個沒說') if len(群) > 1 else None
