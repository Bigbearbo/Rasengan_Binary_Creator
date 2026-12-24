# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 數
import 螺旋語 as 語
import 詞形
from 基本 import 查
from 數字前處理 import _序數 as 第幾
_不分 = ('錢', '時間', '單位')

def 底名(字: str) -> str:
    拿掉 = {*第幾, *查.用處的字('又一份', '其餘', '一個', '指前面那個')}
    *前, 末 = 字.lower().split() or ['']
    return ' '.join([w for w in 前 if w not in 拿掉] + [詞形.幹(末) or 末])

def 叫(底: str, n: int) -> str:
    return f'{next((w for w, k in 第幾.items() if k == n))} {底}'

def _說法(句: str, 基: list, 位: int, 字: str) -> dict:
    末 = 字.split()[-1].lower()
    中 = [d for d in 語.取欄(基, '詞') if d['位'] and 位 <= int(d['位']) < 位 + max(len(字), len(d['原字'])) + 1 and (末 in (d['原形'].lower(), d['原字'].lower(), 詞形.幹(d['原字'].lower())))]
    if not 中:
        return {}
    號, 角 = (中[0]['號'], 語.取欄(基, '角'))
    名 = {**{d['號']: d['原形'].lower() for d in 語.取欄(基, '詞')}, **{d['號']: f"代詞 {d['原字'].lower()}" for d in 語.取欄(基, '代')}}
    怎, 憑 = next(((d['怎麼'], d['憑'].lower()) for d in 語.取欄(基, '提到') if d['號'] == 號), ('', ''))
    出 = {'怎': 怎, '憑': 憑, '那個': 怎 == '另外' and 憑 in 查.用處的字('其餘'), '是主': any((d['誰'] == 號 and d['角色'] == '主' for d in 角))}
    for 欄, 色 in (('誰的', '屬'), ('在哪', '處')):
        if len((們 := {名[d['誰']] for d in 角 if d['號'] == 號 and d['角色'] == 色 and (d['誰'] in 名)})) == 1:
            出[欄] = 們.pop()
    return 出

def _歸(帳) -> dict:
    出: dict = {}
    for d in 語.取欄(帳.行們, '歸'):
        出.setdefault(d['代號'], {})[d['哪種']] = d['值']
    return 出

def _名字們(基) -> list:
    return [d['原字'] for d in 語.取欄(list(基), '詞') if d['型別'] == '人' and d['原字'][:1].isupper() and (d['單複'] == '單')]

def _是誰的(說: dict, 句行人: list, 帳) -> dict:
    import 補空格
    主 = 說.get('誰的', '')
    if 主 not in ('代詞 his', '代詞 her'):
        return 說
    要 = 'm' if 主.endswith('his') else 'f'
    人們 = {x.字.lower() for x in 帳.提過.values() if x.類 == '人' and x.字[:1].isupper() and (not x.多)} | {w.lower() for w in 句行人}
    候 = [w for w in 人們 if 補空格._性別(w.capitalize()) in (None, 要)]
    return {**說, '誰的': 候[0]} if len(候) == 1 else 說

def _不同(甲: str, 乙: str) -> bool | None:
    if not 甲 or not 乙:
        return None
    return 甲 != 乙 if 甲.startswith('代詞') == 乙.startswith('代詞') else None

def 歸行(句: str, 句行: str, 基: list, 帳, 誰寫: str, 說哪一個=()) -> list:
    出, 這句 = ([], re.findall('([^、=]+)=([^=]+)=(.+?)(·多)?@(\\d+)', 語.取欄([句行], '句')[0]['提到']))
    角, 名 = (語.取欄(基, '角'), {d['號']: d for d in [*語.取欄(基, '詞'), *語.取欄(基, '代')]})
    for 代, 類, 字, 多, 位 in 這句:
        if 多 or 類 in _不分 or 字[:1].isupper():
            continue
        說 = _是誰的(_說法(句, 基, int(位), 底名(字)), _名字們(基), 帳)
        出 += [語.行('歸', 代, k, 說[k], f'{字}@{位}', 誰寫) for k in ('誰的', '在哪') if k in 說]
        if 說.get('怎') in ('另外', '前面的') and 代 not in 帳.提過:
            出.append(語.行('歸', 代, '叫', 說['怎'], f'{字}@{位}', 誰寫))
        出 += [語.行('歸', 代, '說一個', '1', f"{d['原字']}@{d['位']}", 誰寫) for d in 語.取欄(基, '數') if d['位'] and int(d['位']) in 說哪一個 and (int(位) - 9 <= int(d['位']) <= int(位))]
    for v in (d['號'] for d in 語.取欄(基, '類') if d['類'] in ('移動', '放')):
        受, 到 = ([d['誰'] for d in 角 if d['號'] == v and d['角色'] == 色] for 色 in ('受', '到'))
        if len(受) != 1 or len(到) != 1 or 到[0] not in 名 or (受[0] not in 名):
            continue
        x = 名[受[0]]
        候 = [代 for 代, _, _, 多, 位 in 這句 if not 多 and int(位) <= int(x['位']) < int(位) + 40 and (句[int(位):int(x['位'])].count(' ') < 3)] if x['號'][:1] != '代' else [k for k in _歸(帳) if k in 帳.提過 and (not 帳.提過[k].多) and ('在哪' in _歸(帳)[k])]
        if len(候) == 1:
            出.append(語.行('歸', 候[0], '在哪', 名[到[0]]['原形'].lower(), f"{x['原字']}@{x['位']}", 誰寫))
    return 出

def _第幾(x) -> int:
    return 第幾.get(x.字.split()[0].lower(), 1)

def _說過幾個(底: str, 帳) -> int:
    群 = {x.號 for x in 帳.提過.values() if 底名(x.字) == 底}
    return max((int(f[5]) for f in 帳.事實 if f[0] == '量' and f[4] in 群 and str(f[5]).isdigit()), default=0)

def _照歸屬(說: dict, 群: list, 歸: dict, 底: str) -> tuple | None:
    比 = {x.號: [_不同(說.get(k, ''), 歸.get(x.號, {}).get(k, '')) for k in ('誰的', '在哪')] for x in 群}
    同 = [x for x in 群 if False in 比[x.號] and True not in 比[x.號]]
    if len(同) == 1:
        return ('同', 同[0])
    if (說不準 := next((x for x in 群 if True not in 比[x.號] and 說.get('誰的') and 歸.get(x.號, {}).get('誰的')), None)):
        return ('不清', f"{說['誰的']} 的 {底} 和 {歸[說不準.號]['誰的']} 的 {底} 是不是同一個，看不出來")
    return ('新', 叫(底, len(群) + 1)) if not 同 and all((True in v for v in 比.values())) else None

def 認(句: str, 位: int, 字: str, 類: str, 多: bool, 帳, 是主: bool, 表上有的, 基=()) -> tuple | None:
    if 類 in _不分 or 字[:1].isupper():
        return None
    底, 前字 = (底名(字), re.findall('[A-Za-z]+', 句[:位])[-2:])
    全 = [x for x in 帳.提過.values() if not x.多 and x.類 not in _不分 and x.字[:1].islower() and (底名(x.字) == 底)]
    有幾 = _說過幾個(底, 帳)
    if 有幾 > 1 and (not 多) and (序 := next((第幾[w] for w in [*re.findall('[A-Za-z]+', 句[:位])[-1:], *字.split()[:-1]] if w.lower() in 第幾), 0)):
        if 序 > 有幾:
            return ('不清', f'只說有 {有幾} 個 {底}，沒有第 {序} 個')
        return next((('同', x) for x in 全 if _第幾(x) == 序), ('新', 叫(底, 序)))
    if 有幾 > 1 and (not 多) and (not 全) and 是主 and (_說法(句, list(基), 位, 底).get('憑') == 'one'):
        return ('新', 叫(底, 1))
    if not 全:
        return None
    if 基 and (not 多):
        說的, 歸 = (_是誰的(_說法(句, list(基), 位, 底), _名字們(基), 帳), _歸(帳))
        if (果 := (_照歸屬(說的, 全, 歸, 底) if {'誰的', '在哪'} & {*說的} and (類 != '物品' or any((x.號 in 表上有的 for x in 全))) else None)):
            return 果
        if 說的.get('怎') == '另外' and (說的['是主'] or 是主):
            前 = [x for x in 全 if 歸.get(x.號, {}).get('叫') == '另外']
            if len(全) == 2 and len(前) == 1 and 說的['那個']:
                return ('同', 前[0])
            if not (說的['那個'] and len(全) > 1):
                return ('新', 叫(底, len(全) + 1))
    群 = [x for x in 全 if x.號 in 表上有的]
    if not 群:
        return None
    說 = {w.lower() for w in [*前字[-1:], *字.split()[:-1]]}
    if 說 & 查.用處的字('每一個'):
        return None
    if 多:
        幾 = [str(n.值) for n in 數.吃數(' '.join(前字))]
        return ('群', [x.號 for x in 群]) if 是主 and len(群) > 1 and (not 幾 or 幾[-1] == str(len(群))) else None
    if (序 := next((第幾[w] for w in 說 if w in 第幾), 0)):
        return ('同', 群[序 - 1]) if 序 <= len(群) else ('新', 叫(底, 序)) if 序 == len(群) + 1 else ('不清', f'第 {序} 個 {底} 前面沒說過')
    if 'another' in 說 or (說 & 查.用處的字('其餘') and len(群) == 1) or (說 & 查.用處的字('一個') and 是主):
        return ('新', 叫(底, len(群) + 1))
    if len(群) > 1 and 基 and (說的.get('怎') == '前面的') and (len((那個 := [x for x in 全 if 歸.get(x.號, {}).get('叫') == '前面的'])) == 1) and all((x in 那個 or 歸.get(x.號, {}).get('叫') == '另外' for x in 全)):
        return ('同', 那個[0])
    return ('不清', f'有 {len(群)} 個 {底}，是哪一個沒說') if len(群) > 1 else None
