# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from functools import lru_cache
import 螺旋語 as 語
import 詞形
名 = '閒話'
_因 = '沒有數、沒有講多少，讀不懂也不影響'
_講多少 = frozenset('all some any no none every each both half quarter third double twice triple thrice more less fewer most least rest remaining other others another same equal equally only few several many much enough pair pairs dozen couple total average left again together everything nothing everyone them it its'.split())

def _量詞表() -> tuple[frozenset[str], frozenset[str]]:
    import 數詞
    from 基本 import 查 as _基本查
    分母 = {str(w).lower() for w in getattr(數詞, '分母字', ())}
    分母根 = {w[:-1] for w in 分母 if len(w) >= 5 and w.endswith('s')}
    共用 = {str(w).lower() for 類 in ('其餘', '又一份', '全部') for w in _基本查.用處的字(類) if isinstance(w, str) and w.isascii()}
    倍 = {str(w).lower() for w in getattr(數詞, '倍數詞', ())}
    全 = frozenset(_講多少 | 倍 | 分母 | 分母根 | 共用)
    幹 = frozenset((詞形.幹(w) for w in 全 if len(w) >= 4))
    return (全, 幹)

def 只是想知道(底: list) -> bool:
    from 基本.共用 import 表
    from 基本.查 import 用處的字
    清楚, 想, 動們 = (用處的字('弄清楚的動作'), 表()['只是想的動作'], 語.取欄(底, '動'))
    清 = [d for d in 動們 if d['原形'] in 清楚 and (d['原形'] not in ('find', 'figure') or any((m['號'] == d['號'] and m['修'].lower() == 'out' for m in 語.取欄(底, '修'))))]
    return len(動們) == 2 and len(清) == 1 and all((d['原形'] in 想 for d in 動們 if d not in 清)) and ([n['原字'].lower() for n in 語.取欄(底, '數')] == ['number'])

def 天天這樣(底: list) -> set:
    from 事實_做量 import 是一趟
    from 基本.查 import 動作類, 數是
    詞, 動們 = ({d['號']: d for d in 語.取欄(底, '詞')}, 語.取欄(底, '動'))
    每 = [n for n in 語.取欄(底, '數') if 數是(n, '每一個')]
    別的 = [n for n in 語.取欄(底, '數') if n not in 每]
    一趟 = lambda h: 是一趟(詞.get(h, {}).get('原形', ''))
    if len(每) != 1 or 詞.get(每[0]['跟'], {}).get('型別') != '時間' or len(動們) != 1 or (動們[0]['情形'] != '發生'):
        return set()
    受 = [r['誰'] for r in 語.取欄(底, '角') if r['號'] == 動們[0]['號'] and r['角色'] == '受' and (r['誰'] in 詞)]
    走 = 動作類(動們[0]['原形']) == '移動' and (not 受) or (受 and all(map(一趟, 受)))
    if not 走 or any((詞.get(n['跟'], {}).get('型別') not in ('地方',) and (not 一趟(n['跟'])) or not 數是(n, '一個') for n in 別的)):
        return set()
    return {每[0]['原字'].lower()}

def 是(句: str, 底: list) -> bool:
    import 數詞
    from . import 某個數
    if 某個數.拆(句):
        return False
    每 = 天天這樣(底)
    為了 = bool(re.match('To [a-z]+ ', 句)) and len((動們 := 語.取欄(底, '動'))) == 1 and (動們[0]['位'] == '3')
    每 |= {'one'} if 為了 else set()
    if 句.endswith('?') or not 語.取欄(底, '動') or (any((n['原字'].lower() not in (*數詞.冠, *每) for n in 語.取欄(底, '數'))) and (not 只是想知道(底)) and (not 數都是名字(底))):
        return False
    if re.search('\\d', 句) and (not 數都是名字(底)) or re.search('(?i)^if\\b', 句):
        return False
    if 為了:
        return True
    if any((t.get('怎麼') == '另外' for t in 語.取欄(底, '提到'))):
        return False
    全, 幹 = _量詞表()
    字 = {*re.findall('[a-z]+', 句.lower())} - ({'it', 'its'} if 數都是名字(底) else set()) - 只是挪一挪(底) - 每
    詞根 = {d['原形'].lower() for d in 語.取欄(底, '動') if d.get('原形')} | {d['原形'].lower() for d in 語.取欄(底, '詞') if d.get('原形')}
    if (字 | 詞根) & 全:
        return False
    if {詞形.幹(w) for w in 字 | 詞根 if len(w) >= 4} & 幹:
        return False
    return True

def 只是挪一挪(底: list) -> set:
    動們, 角 = ([d for d in 語.取欄(底, '動') if d['位'].isdigit()], 語.取欄(底, '角'))
    if len(動們) != 1:
        return set()
    動, 類, 詞 = (動們[0], {d['號']: d['類'] for d in 語.取欄(底, '類')}, {d['號']: d for d in 語.取欄(底, '詞')})
    誰 = lambda *色: [r['誰'] for r in 角 if r['號'] == 動['號'] and r['角色'] in 色]
    受, 代 = (誰('受'), {d['號']: d['原字'].lower() for d in 語.取欄(底, '代')})
    if 動['原形'] == 'leave' and (not 受) and (len((主 := 誰('主'))) == 1) and (主[0] in 詞) and (詞[主[0]]['單複'] == '單') and (詞[主[0]]['型別'] != '一群人'):
        return {動['原字'].lower()}
    if len(受) != 1 or 受[0] not in 代 or (類.get(動['號']) not in ('移動', '放', '做') and (not (類.get(動['號']) == '做出' and 誰('到')))) or any((x in 代 or 詞.get(x, {}).get('型別') in ('人', '一群人', '動物', '容器', '車') for x in 誰('到', '處'))):
        return set()
    return {代[受[0]]} if not any((m['修'].lower() in ('away', 'out', 'off', 'apart') for m in 語.取欄(底, '修') if m['號'] == 動['號'])) else set()
因名字 = '裡面的數只是門牌、第幾頁、哪一天、幾歲這種，不是有幾個'

def 數都是名字(底: list) -> bool:
    數們, 角 = ([n for n in 語.取欄(底, '數') if n['原字'].lower() not in __import__('數詞').冠], 語.取欄(底, '角'))
    詞, 字 = ({d['號']: d for d in 語.取欄(底, '詞')}, {d['號']: d for d in 語.取欄(底, '字')})
    動 = {d['原形'] for d in 語.取欄(底, '動')}

    def 只是名字(n):
        物, 接 = (詞.get(n['跟'], {}), {字.get(r['依據'], 字.get(r['誰'], {})).get('原形', r['依據']) for r in 角 if n['跟'] in (r['誰'], r['號'])})
        return n['怎麼跟'] == '編號' or (n['怎麼跟'] == '第幾' and 物.get('型別') == '時間') or 物.get('原形') == "o'clock" or (n['怎麼跟'] == '省略' and re.fullmatch('1\\d{3}|20\\d\\d', n['值']) and any((r['誰'] == n['跟'] and r['角色'] == '時' for r in 角))) or (物.get('型別') == '時間' and {'ago', 'old'} & 接) or (物.get('型別') == '度量' and 動 == {'live'})
    from 基本.查 import 動作類
    if any((r['角色'] == '時' and r['依據'] == 'from' and (詞.get(r['誰'], {}).get('型別') == '時間') for r in 角)) and any((r['角色'] == '時' and r['依據'] in ('through', 'to') and (詞.get(r['誰'], {}).get('型別') == '時間') for r in 角)):
        return False
    return bool(數們) and all((只是名字(n) for n in 數們)) and (not {動作類(v) for v in 動} & {'交出去', '用掉'})
因沒再變 = '說的是沒有再做別的，帳不變'
_有例外 = frozenset('but except besides until unless only than'.split())

def 沒再變(句: str, 底: list) -> bool:
    from 基本.查 import 字的用處
    from 數詞 import 倍數詞, 分母字, 冠
    動們, 字 = (語.取欄(底, '動'), re.findall('[a-z]+', 句.lower()))
    用 = {k for w in 字 for k in 字的用處(w)}
    if 全留著(句, 底) or 放著沒變(句, 底):
        return True
    if len(動們) == 2 and 動們[0]['情形'] == '沒做' and (not 句.endswith('?')) and (not 語.取欄(底, '數')) and (not {*字} & _有例外) and (not 有動作的(動們[1]['原形'])) and any((r['號'] == 動們[1]['號'] and r['寫的'] == '借主語' for r in 語.取欄(底, '角'))):
        return True
    沒有的 = {n['跟'] for n in 語.取欄(底, '數') if n['值'] == 'no'}
    if len(動們) == 1 and 動們[0]['原形'] in ('make', 'take') and (len(沒有的) == 1) and (not 句.endswith('?')) and any((d['號'] in 沒有的 and 'event' in d['屬於'].split() for d in 語.取欄(底, '詞'))):
        return True
    if 句.endswith('?') or len(動們) != 1 or any((n['原字'].lower() not in {*冠, 'no', 'any'} for n in 語.取欄(底, '數'))) or {*字} & (_有例外 | {*倍數詞} | {*分母字}) or 用 & {'一半', '每一個'} or ('比多少' in 用 and '又一份' not in 用) or (字 and '看情形才算' in 字的用處(字[0])):
        return False
    動 = 動們[0]
    if 動['原形'] in ('have', 'be', 'remain', 'leave', 'need'):
        return False
    if '其餘' in 用 and 'still' in 字 and ('全部' not in 用):
        return not 有動作的(動['原形']) and 動['情形'] == '發生'
    return (沒人做(句) or 動['情形'] == '沒做') and '全部' not in 用

def 放著沒變(句: str, 底: list) -> bool:
    from 基本.查 import 用處的字
    from 數詞 import 冠
    動們, 詞 = (語.取欄(底, '動'), {d['號']: d for d in 語.取欄(底, '詞')})
    if 句.endswith('?') or len(動們) != 1 or 動們[0]['原形'] not in (*用處的字('留著'), 'store') or (動們[0]['情形'] != '發生'):
        return False
    角 = [r for r in 語.取欄(底, '角') if r['號'] == 動們[0]['號']]
    受 = [r['誰'] for r in 角 if r['角色'] == '受']
    處 = [r for r in 角 if r['角色'] == '處' and r.get('依據') in ('in', 'on', 'at', 'inside', 'under')]
    代 = {d['號']: d['原字'].lower() for d in 語.取欄(底, '代')}
    字們 = {d['原字'].lower() for d in 語.取欄(底, '字')}
    if not (受 and 處) or 字們 & _有例外 or any((d['原字'].lower() not in 冠 for d in 語.取欄(底, '數'))):
        return False
    return all((代.get(h, 詞.get(h, {}).get('原字', '').lower()) in ('them', 'it') for h in 受))

def 全留著(句: str, 底: list) -> bool:
    import 是誰的
    from 基本.查 import 用處的字
    動們, 全 = (語.取欄(底, '動'), 用處的字('全部'))
    if 句.endswith('?') or len(動們) != 1 or (not (動們[0]['原形'] in 用處的字('留著') or 是誰的.只是弄一弄(動們[0]['原形'], ''))) or (動們[0]['情形'] != '發生'):
        return False
    受 = {d['誰'] for d in 語.取欄(底, '角') if d['角色'] == '受'}
    字們 = {d['原字'].lower() for d in 語.取欄(底, '字')}
    return bool(受 and 字們 & 全) and (not 字們 & _有例外) and all((d['原字'].lower() in 全 for d in 語.取欄(底, '數')))

def 沒人做(句: str) -> bool:
    from 基本.查 import 字的用處
    字 = re.findall('[a-z]+', 句.lower())
    return 字[:1] in (['nobody'], ['nothing']) or 字[:2] == ['no', 'one'] or (字[:1] == ['no'] and any(('其餘' in 字的用處(w) for w in 字)))

def 有動作的(原: str) -> bool:
    from 基本.查 import 動作類
    return 動作類(原) in ('拿到', '交出去', '用掉', '移動')

def 記一筆(句: str, 因: str='') -> str:
    import 接基本行
    return 語.行('丟', 句, 因 or (因名字 if 數都是名字(接基本行.基本行(句)) else _因), 名)

def _早就說過(丟: dict, 問的: set) -> bool:
    import 接基本行
    底 = 接基本行.基本行(丟['丟的'])
    前面 = {d['號'] for d in 語.取欄(底, '提到') if d['怎麼'] == '前面的'}
    return 丟['為什麼'] == 因名字 and all((d['號'] in 前面 for d in 語.取欄(底, '詞') if 詞形.幹(d['原形']) in 問的))

def _問到名字(句: str, 問底: list, 描述: list) -> bool:
    import 接基本行
    量 = lambda 底: {(n['值'], d['原形']) for d in 語.取欄(底, '詞') if d['型別'] in ('時間', '度量') for n in 語.取欄(底, '數') if n['跟'] == d['號']}
    這 = 量(接基本行.基本行(句))
    這單 = {單 for _, 單 in 這}
    別 = {d['原形'] for s in 描述 for 底 in [接基本行.基本行(s)] if not 這 <= 量(底) for d in 語.取欄(底, '詞')}
    說歲 = lambda 底: {d['原形'].lower() for 種 in ('詞', '字') for d in 語.取欄(底, 種)} & {'old', 'age', 'ago'}
    問歲 = 說歲(問底) or (說歲(接基本行.基本行(句)) and any(({'age', 'old'} & 說歲(接基本行.基本行(s)) for s in 描述 if not 這 <= 量(接基本行.基本行(s)))))
    碼 = {詞形.幹(d['原形']) or d['原形'] for d in 語.取欄(問底, '詞')} & {詞形.幹(d['原形']) or d['原形'] for n in 語.取欄(接基本行.基本行(句), '數') if n['怎麼跟'] in ('編號', '第幾') for d in 語.取欄(接基本行.基本行(句), '詞') if d['號'] == n['跟']}
    問時 = 這單 & {d['原形'] for d in 語.取欄(問底, '詞')} or (這 and (問歲 or any((d['原字'].lower() in ('far', 'when') for d in 語.取欄(問底, '字')))))
    return bool(碼 or 這單 & 別 or 問時)

def 不看名字句(題: str) -> str:
    import 題文正規
    掉 = 放旁邊的(題)
    return ' '.join((s for s in 題文正規.切句(題) if s not in 掉)) if 掉 else 題

def 記放旁邊的(題: str, 果: dict) -> dict:
    行們 = [記一筆(s) for s in 放旁邊的(題)]
    return {**果, '行們': [*行們, *(x for x in 果.get('行們') or [] if x not in 行們)]} if 行們 else 果

def _只是背景(底: list, 別的: str) -> bool:
    from 詞網帳 import wn
    from 基本.查 import 字的用處, 用處的字
    動們, 詞們, 修們 = (語.取欄(底, '動'), 語.取欄(底, '詞'), 語.取欄(底, '修'))
    if len(動們) != 1 or 動們[0]['情形'] != '發生' or 語.取欄(底, '不懂') or any((d['怎麼'] == '另外' for d in 語.取欄(底, '提到'))):
        return False
    代主 = bool(語.取欄(底, '代')) and any((r['角色'] == '主' and r['誰'].startswith('代') for r in 語.取欄(底, '角')))
    天氣 = 代主 and any((s.lexname() == 'verb.weather' for s in wn.synsets(動們[0]['原形'], 'v')[:1]))
    if not (天氣 or all((d['類'] == '是' for d in 語.取欄(底, '類')))):
        return False
    別字 = {詞形.幹(w) for w in re.findall('[a-z]+', 別的.lower())}
    if 別字 & {詞形.幹(w) for w in 用處的字('看情形才算')}:
        return False
    時們 = [d for d in 詞們 if d['型別'] == '時間']
    樣們 = [*(d['修'].lower() for d in 修們), *(d['原形'].lower() for d in 語.取欄(底, '字'))]
    if len(時們) > 1 or any((d['單複'] == '多' for d in 時們)) or any((詞形.幹(d['原形'].lower()) in 別字 for d in 詞們 if d not in 時們 or not 代主)):
        return False
    指 = 用處的字('指前面那個')
    return all((w in 指 or (not 字的用處(w) and 詞形.幹(w) not in 別字 and any((s.pos() in 'asr' for s in wn.synsets(w)))) for w in 樣們))

@lru_cache(maxsize=256)
def 放旁邊的(題: str) -> tuple:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題):
        return ()
    句們 = 題文正規.切句(題)
    描述, 問底, 留 = (句們[:-1], 接基本行.基本行(句們[-1]) if 句們 else (), [])
    掉 = []
    for i, s in enumerate(描述):
        底 = 接基本行.基本行(s)
        if all((n['原字'].lower() in __import__('數詞').冠 for n in 語.取欄(底, '數'))) and len(句們) > 2 and _只是背景(底, ' '.join((x for j, x in enumerate(句們) if j != i))):
            代主 = any((r['角色'] == '主' and r['誰'].startswith('代') for r in 語.取欄(底, '角')))
            if 代主 or not 語.取欄(接基本行.基本行(句們[i + 1]), '代'):
                掉.append(s)
        elif 數都是名字(底) and 是(s, 底) and (not _問到名字(s, 問底, 描述)):
            前字 = {詞形.幹(w) for w in re.findall('[a-z]+', ' '.join(描述[:i]).lower())}
            新的 = any((詞形.幹(d['原形'].lower()) not in 前字 for d in 語.取欄(底, '詞') for r in 語.取欄(底, '角') if r['誰'] == d['號'] and (r['角色'] == '主' or r['依據'] == '被動的主詞')))
            if not (新的 and 語.取欄(接基本行.基本行(句們[i + 1]), '代')):
                掉.append(s)
                continue
        留.append(s)
    return tuple(掉) if 留 else ()

def _先說有哪幾種(句: str, 描述: list) -> bool:
    import 接基本行
    動 = lambda s: {d['原形'] for d in 語.取欄(接基本行.基本行(s), '動')}
    字 = lambda s: {*re.findall('[A-Za-z]+', s)}
    第 = next((i for i, s in enumerate(描述) if 字(句) <= 字(s)), None)
    後 = [] if 第 is None else 描述[第 + 1:]
    if __import__('概念.行成事實_兩種', fromlist=['只列種類']).只列種類(接基本行.基本行(句)):
        return True
    return bool(後) and (not any((re.search('\\d', s) for s in 描述[:第]))) and (動(句) <= {'have'} | {w for s in 後 if re.search('\\d', s) for w in 動(s)})

def _還沒說多大(句: str, 行們: list, 問到: set, 描述: list) -> bool:
    import 接基本行
    from 讀者寫行 import 數們
    字 = lambda x: {*re.findall('[a-z]+', x.lower())}
    第幾 = next((i for i, x in enumerate(描述) if 字(句) <= 字(x) or 字(x) <= 字(句)), None)
    if 第幾 is None or not any((isinstance(x, str) and x.startswith('(尺寸') for x in 行們)):
        return False
    底 = 接基本行.基本行(句)
    新 = {t['號'] for t in 語.取欄(底, '提到') if t['怎麼'] == '新的'}
    return any((d['號'] in 新 and 詞形.幹(d['原形']) in 問到 for d in 語.取欄(底, '詞'))) and (not any((n.字.isdigit() for x in 描述[:第幾 + 1] for n in 數們(x))))

def _切成的後面才說(底: list, 前面: list) -> bool:
    import 接基本行
    import 單位換算
    新 = {t['號'] for t in 語.取欄(底, '提到') if t['怎麼'] == '新的'}
    受 = {r['誰'] for r in 語.取欄(底, '角') if r['角色'] == '受'}
    return any((d['號'] in 新 & 受 and d['單複'] == '多' for d in 語.取欄(底, '詞'))) and (not any((單位換算.單位(d['原形']) for 行 in [底, *map(接基本行.基本行, 前面)] for d in 語.取欄(行, '詞'))))

def _變完說了(行們: list) -> list:
    事 = [(i, x.split()) for i, x in enumerate(行們) if isinstance(x, str)]
    原 = {x[4] for _, x in 事 if x[0] == '(尺寸' and len(x) > 5}
    現 = {x[5]: i for i, x in 事 if x[0] == '(量值' and '現))' in x}
    return 行們[min(現.values()):] if 原 and 原 <= {*現} else 行們

def _動到大小(行們: list, 問到: set, 描述: list=(), 現在: bool=False) -> str:
    if not any((isinstance(x, str) and x.startswith('(尺寸') for x in 行們)):
        return ''
    import 接基本行
    import 事實_尺寸
    from . import 接和剪, 稜架
    from 移轉字 import 得失
    水 = any((isinstance(x, str) and x.startswith('(尺寸') and (' 水深 ' in x) for x in 行們))
    for d in 語.取欄(行們, '丟'):
        if d['誰'] == 名 and (not _還沒說多大(d['丟的'], 行們, 問到, 描述)) and 問到 & {詞形.幹(w) for w in re.findall('[a-z]+', d['丟的'].lower())} and any((水 and 得失(v['原形']) or 事實_尺寸.會改大小(v['原形']) for v in 語.取欄(接基本行.基本行(d['丟的']), '動'))):
            return d['丟的']
    if 現在 and any((d['誰'] == 名 and 接和剪.剪掉一段(接基本行.基本行(d['丟的'])) for d in 語.取欄(行們, '丟'))):
        return next((d['丟的'] for d in 語.取欄(行們, '丟') if d['誰'] == 名 and 接和剪.剪掉一段(接基本行.基本行(d['丟的']))))
    if any((isinstance(x, str) and x.startswith(('(切', '(佔', '(升降')) for x in 行們)):
        return ''
    import 單位換算
    from 詞網帳 import wn
    掉 = {'separate.v.01', 'separate.v.02', 'destroy.v.01'}
    弄掉 = lambda v: any((x.lexname() == 'verb.consumption' or 掉 & {y.name() for p in x.hypernym_paths() for y in p} for x in wn.synsets(v, 'v')[:1]))
    for k, 句 in enumerate(描述):
        底 = 接基本行.基本行(句)
        if 稜架.看(底) or _切成的後面才說(底, 描述[:k]):
            continue
        詞, 動 = ({d['號']: d for d in 語.取欄(底, '詞')}, {d['號']: d for d in 語.取欄(底, '動')})
        的 = {r['號']: r['誰'] for r in 語.取欄(底, '角') if r['角色'] == '內' and r['依據'] == 'of' and (r['誰'] in 詞)}
        if any((r['角色'] == '受' and r['號'] in 動 and (r['誰'] in 詞) and (詞形.幹(詞[的.get(r['誰'], r['誰'])]['原形']) in 問到) and (not 單位換算.單位(詞[r['誰']]['原形'])) and 弄掉(動[r['號']]['原形']) for r in 語.取欄(底, '角'))):
            return 句
    return ''

def _後面講過它(行們: list, 問底: list) -> bool:
    詞 = {d['號']: d for d in 語.取欄(問底, '詞')}
    字 = lambda s: {詞形.幹(w) for w in re.findall('[a-z]+', s.lower())}
    問的 = [字(' '.join([*(m['修'] for m in 語.取欄(問底, '修') if m['號'] == n['跟']), 詞[n['跟']]['原形']])) for n in 語.取欄(問底, '數') if n['值'] == 'x' and n['跟'] in 詞]
    講過 = [字(t) for x in 行們 if isinstance(x, str) and x.startswith('(源') for t in re.findall('"([^"]*)"', x)]
    return all((any((q <= t for t in 講過)) for q in 問的))

def 回來沒算到(行們: list, 問底: list, 描述: list) -> str:
    from 基本.查 import 動作類, 字的用處
    import 移轉字
    from .來回 import 是長度
    詞 = {d['號']: d for d in 語.取欄(問底, '詞')}
    量 = {字的用處(詞[n['跟']]['原形']) & {'一段時間'} and '時' or ('長' if 是長度(詞[n['跟']]['原形']) else '') for n in 語.取欄(問底, '數') if n['值'] == 'x' and n['跟'] in 詞}
    if any((r['角色'] == '量' and r['依據'] == 'how' for r in 語.取欄(問底, '角'))) and any((d['原形'] == 'far' for d in 語.取欄(問底, '字'))):
        量.add('長')
    走 = any((動作類(d['原形']) == '移動' for d in 語.取欄(問底, '動')))
    if not ('長' in 量 or ('時' in 量 and 走)) or any((isinstance(x, str) and (x.startswith('(去回') or (x.startswith('(源') and ('來回_' in x or '·第2段' in x))) for x in 行們)):
        return ''
    import 接基本行
    for 句 in 描述:
        底 = 接基本行.基本行(句)
        動們 = 語.取欄(底, '動')
        回 = [d for d in 語.取欄(底, '修') if d['位'] and {'回來', '回家'} & 字的用處(d['修']) and any((d['號'] == v['號'] and 動作類(v['原形']) in ('移動', '拿到') for v in 動們))]
        回 += [d for d in 語.取欄(底, '詞') if d['位'] and '回家' in 字的用處(d['原形']) and any((v['位'] and 動作類(v['原形']) == '移動' and (int(v['位']) + len(v['原字']) + 1 == int(d['位'])) for v in 動們))]
        回 += [v for v in 動們 if v['位'] and v['原形'] in 移轉字.字['還'] and (not any((r['號'] == v['號'] and r['角色'] == '受' for r in 語.取欄(底, '角'))))]
        有數 = {n['跟'] for n in 語.取欄(底, '數') if n['原字'].lower() not in ('a', 'an', 'one')}
        回的 = [v['號'] for v in 動們 if v['位'] and int(v['位']) <= int(回[0]['位'])][-1:] if 回 else []
        if 回 and (not any((r['號'] in 回的 and r['誰'] in 有數 for r in 語.取欄(底, '角')))):
            return 句
        if 回 and (not 語.取欄(底, '不懂')) and any((isinstance(x, str) and x.startswith('(尺寸') for x in 行們)):
            return 句
    return ''
_也 = frozenset('also too another other second third else'.split())
_還在 = frozenset('be have leave remain contain hold stay do empty'.split())

def _往哪動(底: list, 修們: set) -> set:
    from 基本.查 import 動作類, 字的用處
    向 = set()
    依 = {(r['依據'] or '').lower() for r in 語.取欄(底, '角')} | 修們
    for v in 語.取欄(底, '動'):
        用, 類 = (字的用處(v['原形']), 動作類(v['原形']))
        if '抽走' in 用 or 類 == '用掉' or (類 in ('移動', '放') and {'out', 'off', 'away'} & 依):
            向.add(-1)
        elif '灌進去' in 用 or 類 in ('拿到', '交出去') or ('流動' in 用 and {'in', 'into', 'to'} & 依):
            向.add(1)
    return 向

def 另外還在變(行們: list, 問底: list, 描述: list) -> str:
    流們 = [x.rstrip(')').split() for x in 行們 if isinstance(x, str) and x.startswith('(做流 ')]
    if not 流們 or {d['原形'] for d in 語.取欄(問底, '動')} - _還在:
        return ''
    import 接基本行
    from 基本.查 import 用處的字
    from 讀者寫行 import 字表
    說過向 = {1 if '外' in f[-2:-1] else -1 for f in 流們}
    有數 = [接基本行.基本行(s) for s in 描述 if re.search('\\d', s)]
    名詞 = lambda 底: {(d['原形'], d['型別']) for d in 語.取欄(底, '詞') if d['型別'] not in ('時間', '人')}
    講的 = {x for 底 in 有數 for x in 名詞(底)}
    動過 = {v['原形'] for 底 in 有數 for v in 語.取欄(底, '動')}
    for s in 描述:
        if re.search('\\d', s):
            continue
        底 = 接基本行.基本行(s)
        動 = {v['原形'] for v in 語.取欄(底, '動')}
        字 = {*re.findall('[a-z]+', s.lower())}
        又一條 = bool(_也 & 字)
        if 又一條 and any((w in {*字表()['整天不停的東西'], *動過} for w, _ in 名詞(底))) and (動 <= {'have', 'be'}):
            return s
        if 動 <= {'have', 'be'} and any((w in 用處的字('會漏的洞') for w, _ in 名詞(底))):
            return s
        向 = _往哪動(底, {m['修'].lower() for m in 語.取欄(底, '修')})
        同樣 = {w for w, _ in 名詞(底)} & {w for w, _ in 講的} or '錢' in {k for _, k in 名詞(底)} & {k for _, k in 講的}
        主 = {d['原形'] for d in 語.取欄(底, '詞') if d['號'] in {r['誰'] for r in 語.取欄(底, '角') if r['角色'] == '主'}}
        if not 向 and 又一條 and 主 & {w for w, _ in 講的} and 動 - {'be', 'have'}:
            return s
        if 向 and 同樣 and (又一條 or 向 - 說過向) and (not (動 & 動過 and (not 又一條))):
            return s
    return ''

def 人在動沒說幾個(行們: list, 問底: list, 描述: list) -> str:
    if not any((isinstance(x, str) and x.startswith('(裝載 ') for x in 行們)) or {d['原形'] for d in 語.取欄(問底, '動')} - _還在:
        return ''
    import 接基本行
    from 基本.查 import 動作類, 用處的字
    for s in 描述:
        底 = 接基本行.基本行(s)
        人 = {d['號'] for d in 語.取欄(底, '詞') if d['型別'] in ('人', '一群人')} & {n['跟'] for n in 語.取欄(底, '數') if n['值'].lower() in 用處的字('沒說幾個')}
        走 = {v['號'] for v in 語.取欄(底, '動') if v['情形'] == '發生' and 動作類(v['原形']) == '移動'}
        if any((r['號'] in 走 and r['角色'] == '主' and (r['誰'] in 人) for r in 語.取欄(底, '角'))):
            return s
    return ''

def _問整件(問底: list, 動們) -> set:
    if 語.取欄(問底, '修') or 語.取欄(問底, '沒讀') or len(語.取欄(問底, '動')) != 1 or {r['角色'] for r in 語.取欄(問底, '角')} - {'主', '受', '量'}:
        return set()
    幾 = [n for n in 語.取欄(問底, '數') if n['值'] == 'x']
    return 動們(問底) if [n['原字'].lower() for n in 幾] in (['how many'], ['how far']) else set()

def 又做一次沒說多少(題: str) -> dict:
    import 接基本行
    from 基本.查 import 是一個字, 用處的字
    from .行成事實 import 是快慢的字
    字們 = lambda 底: {d['原字'].lower() for 種 in ('字', '詞', '代') for d in 語.取欄(底, 種)} | {m['修'].lower() for m in 語.取欄(底, '修')}
    動們 = lambda 底: {v['原形'] for v in 語.取欄(底, '動') if v['情形'] == '發生'}
    有數 = lambda 底: any((n['值'][:1].isdigit() and n['原字'].lower() not in ('a', 'an') for n in 語.取欄(底, '數')))
    import 題文正規
    if not re.search('(?i)\\bagain\\b', 題):
        return {}
    *描述, 問句 = 題文正規.切句(題) or ['']
    合 = bool({*re.findall('[a-z]+', 問句.lower())} & {*用處的字('合起來'), *用處的字('全部'), 'both'})
    問做 = set() if 合 else _問整件(接基本行.基本行(問句), 動們)
    if not 合 and (not 問做):
        return {}
    開著 = {'work', *__import__('字義')._詞['整段期間']['機器']}
    底們 = [接基本行.基本行(s) for s in 描述]
    for i, 底 in enumerate(底們):
        if not 字們(底) & 用處的字('又做一次') or 有數(底) or len((做 := 動們(底))) != 1:
            continue
        詞 = {d['號']: d for d in 語.取欄(底, '詞')}
        一樣 = any((m['修'].lower() in 用處的字('一模一樣') and (not 是快慢的字(詞[m['號']]['原形'].lower())) for m in 語.取欄(底, '修') if m['號'] in 詞))
        前 = [動們(x) for x in 底們[:i] if 有數(x)]
        開了 = 做 & 開著 and (not any((d.get('型別', d.get('線索', '')).startswith('人') for d in [*語.取欄(底, '詞'), *語.取欄(底, '代')] if any((r['誰'] == d['號'] and r['角色'] == '主' for r in 語.取欄(底, '角'))))))
        if any(((v & 做 or 開了) and (合 or v & 問做) for v in 前)) and (not any((有數(x) for x in 底們[i + 1:]))):
            因 = f"又做了一次，{('跟前面一樣，還不會算' if 一樣 else '做多少沒說')}：{描述[i][:80]}"
            return {'因': 因, '說了算': 因, **({} if 一樣 else {'題目沒說': True})}
    return {}

@__import__('functools').lru_cache(1)
def _喜歡() -> frozenset:
    from 詞網帳 import wn
    return frozenset((l.name() for x in ('prefer.v.01', 'like.v.02', 'love.v.01', 'enjoy.v.01') for l in wn.synset(x).lemmas()))

def _說喜歡哪種(句: str, 問底: list) -> bool:
    import 接基本行
    底 = 接基本行.基本行(句)
    動, 修 = (語.取欄(底, '動'), 語.取欄(底, '修'))
    主 = {r['誰'] for r in 語.取欄(底, '角') if r['角色'] == '主'}
    if len(動) == 1 and 動[0]['原形'] in _喜歡() and (not 語.取欄(底, '數')) and (動[0]['原形'] not in {v['原形'] for v in 語.取欄(問底, '動')}):
        return True
    問物 = {d['原形'] for d in 語.取欄(問底, '詞') for n in 語.取欄(問底, '數') if n['跟'] == d['號'] and n['值'] == 'x'}
    最愛 = {d['原形'] for d in 語.取欄(底, '詞') if d['號'] in 主}
    if {v['原形'] for v in 動} == {'be'} and len(動) == 1 and any((r['號'] in 主 and r['修'].lower() in ('favorite', 'favourite') for r in 修)) and 問物 and (not 問物 & 最愛) and (最愛 <= {'color', 'colour'}):
        return not {r['修'].lower() for r in 語.取欄(問底, '修')} & {d['原字'].lower() for 欄 in ('詞', '字') for d in 語.取欄(底, 欄)}
    if {v['原形'] for v in 動} != {'be'} or len(動) != 1 or (not any((r['號'] in 主 and r['修'].lower() in ('favorite', 'favourite') for r in 修))):
        return False
    說到 = {r['修'].lower() for r in 修} | {d['原形'] for d in 語.取欄(底, '詞') if d['號'] not in 主 and d['型別'] != '人'}
    return not 說到 & ({r['修'].lower() for r in 語.取欄(問底, '修')} | {d['原形'] for d in 語.取欄(問底, '詞')})

def _只是收著(句: str) -> bool:
    import 接基本行
    from 讀者寫行 import 字表
    行 = 接基本行.基本行(句)
    動 = 語.取欄(行, '動')
    return bool(動) and all((v['原形'] in 字表()['東西沒動的動作'] and v['情形'] in ('發生', '沒說') for v in 動)) and all((n['原字'].lower() in ('a', 'an') for n in 語.取欄(行, '數')))

def 每個不一樣(句: str) -> bool:
    import 接基本行
    import 尺寸句
    from .重 import 字 as 重的字
    底 = 接基本行.基本行(句)
    格 = {d['號'] for d in 語.取欄(底, '詞') if d['原形'] in {*重的字('名'), *尺寸句.說尺寸的字('屬'), 'size', 'price'}}
    return any((m['號'] in 格 and m['修'].lower() == 'different' for m in 語.取欄(底, '修')))

def 可能動到(行們: list, 問底: list, 描述: list=()) -> str:
    行們 = [x for x in _變完說了(行們) if not ('I think of a number.' in x and 語.種類(x) == '丟')]
    各異 = {d['丟的'] for d in 語.取欄(行們, '丟') if d['誰'] == 名 and 每個不一樣(d['丟的'])}
    if 各異 and __import__('問平均').讀問句(問底):
        行們 = [x for x in 行們 if not any((d['丟的'] in 各異 for d in 語.取欄([x], '丟')))]
    elif 各異 and any((n['值'] != 'x' for n in 語.取欄(問底, '數'))):
        return min(各異)
    詞 = {d['號']: d for d in 語.取欄(問底, '詞')}
    問號 = {n['跟'] for n in 語.取欄(問底, '數') if n['值'] == 'x' and n['跟'] in 詞}
    問號 |= {r['誰'] for r in 語.取欄(問底, '角') if r.get('角色') == '內' and r.get('號') in 問號 and (r.get('誰') in 詞)}
    問的 = {詞形.幹(詞[h]['原形']) for h in 問號}
    from 基本.查 import 用處的字
    現在 = not {d['原字'].lower() for d in 語.取欄(問底, '字')} & 用處的字('一開始')
    if (壞 := _動到大小(行們, {詞形.幹(d['原形']) for d in 詞.values() if d['型別'] != '人'}, 描述, 現在)):
        return 壞
    import 一次拿幾成
    import 接基本行
    from . import 多少沒說, 能丟嗎
    問錢 = any((d['型別'] == '錢' for d in 詞.values()))
    問動 = {v['原形'] for v in 語.取欄(問底, '動')}
    for d in 語.取欄(行們, '丟'):
        if d['誰'] == 名 and d['為什麼'] == 因沒再變 and 問動 & {v['原形'] for v in 語.取欄(接基本行.基本行(d['丟的']), '動')}:
            return d['丟的']
    for d in 語.取欄(行們, '丟'):
        if d['誰'] == 名 and any((類 == '倍數' or (類 in ('還回去', '一筆錢或一批東西') and 問錢) for _, 類 in 能丟嗎.哪幾個(d['丟的'], 接基本行.基本行(d['丟的'])))):
            return d['丟的']
    沒做 = lambda 句: bool((動 := 語.取欄(接基本行.基本行(句), '動'))) and all((v['情形'] in ('沒做', '還沒') for v in 動))
    _只是說道 = lambda 句: 能丟嗎.說道的(句) and (not 能丟嗎.哪幾個(句, 接基本行.基本行(句)))
    from 基本.查 import 動作類
    for d in 語.取欄(行們, '丟'):
        if d['誰'] == 名 and d['為什麼'] == 因名字 and _問到名字(d['丟的'], 問底, 描述):
            return d['丟的']
    問類 = {動作類(v) for v in 問動}
    別件 = lambda 句: 問類 <= {'交出去', '用掉', '放'} and bool(問類) and ({動作類(v['原形']) for v in 語.取欄(接基本行.基本行(句), '動')} == {'拿到'})
    return next((d['丟的'] for d in 語.取欄(行們, '丟') if d['誰'] == 名 and d['為什麼'] != 因沒再變 and (not 只是想知道(接基本行.基本行(d['丟的']))) and (not 沒做(d['丟的'])) and (not _只是收著(d['丟的'])) and (not _說喜歡哪種(d['丟的'], 問底)) and (not 一次拿幾成.都還在(d['丟的'], 問底)) and (not 別件(d['丟的'])) and (not 多少沒說.別人的事(d['丟的'], 問底, 描述)) and (not _只是說道(d['丟的'])) and (not _早就說過(d, 問的)) and (not _還沒說多大(d['丟的'], 行們, 問的, [*描述])) and (not _先說有哪幾種(d['丟的'], [*描述])) and (問的 & {詞形.幹(w) for w in re.findall('[a-z]+', d['丟的'].lower())})), '')
