# -*- coding: utf-8 -*-
import re
from collections import namedtuple
import 螺旋語 as 語
段 = namedtuple('段', '缺 誰 收 動 只說有 是人 完整 自己 代 給代 人 群 每人 東西 缺東西 量 每個 容器 稱呼 自己變 比缺主 比的主')

def _男女(詞: str) -> str:
    from 基本.中文 import 詞庫
    from 補空格 import _性別
    義 = 詞庫._表()[0].get(詞, {}).get('義', '')
    return 義 and _性別(義.split('.')[0].replace('_', ' ')) or ''

def _只有稱呼(字: str) -> bool:
    from 基本.中文 import 詞庫
    return len(字) > 1 and 詞庫.查(字)['靠'] == 字

def _說的東西(行們, 詞: dict) -> tuple:
    from 基本.查 import 字的用處
    角, 修 = (語.取欄(行們, '角'), 語.取欄(行們, '修'))
    有數 = {n['跟'] for n in 語.取欄(行們, '數') if n['怎麼跟'] == '幾個' and n['值'] not in ('x', 'all')}
    受 = {r['誰'] for r in 角 if r['角色'] == '受'}
    數過 = [w for h, w in 詞.items() if h in 受 & 有數]
    全 = next(((m['號'], int(m['位'])) for m in 修 if '全部' in 字的用處(m['修']) and m['位']), None)
    每個 = next(((d['原字'], int(d['位']) + len(d['原字'])) for d in 詞.values() if d.get('線索', '').startswith('量詞') and any((n['跟'] == d['號'] and n['值'] == 'each' for n in 語.取欄(行們, '數'))) and (not any((r['角色'] == '受' and r['依據'] == '介詞' and (r['誰'] in 詞) for r in 語.取欄(行們, '角'))))), None)
    全 = 全 or next(((m['號'], int(m['位'])) for m in 修 if m['位'] and m['修'] in 均分的字() and any((r['號'] == m['號'] and r['角色'] == '到' for r in 角))), None)
    缺 = 全[1] if 全 and (not any((r['號'] == 全[0] and r['角色'] == '受' for r in 角))) else None
    受 -= {h for h in 受 - 有數 if 詞.get(h, {}).get('型別') == '錢'}
    if len(數過) != 1 or len(受 - 有數 & {*詞}) > 0:
        return (None, 缺, '', 每個)
    w = 數過[0]
    裡 = next((詞[r['誰']] for r in 角 if r['號'] == w['號'] and r['角色'] == '內' and (r['誰'] in 詞)), w)
    量 = [int(m['位']) + len(m['修']) for m in 修 if m['號'] == w['號'] and m['寫的'] == '量詞']
    return ((max(量, default=int(w['位'])), int(裡['位']) + len(裡['原字'])), 缺, next((m['修'] for m in 修 if m['號'] == w['號'] and m['寫的'] == '量詞'), w['原字'] if 裡 is not w else ''), 每個)

def 哪個容器(行們, 詞: dict) -> list:
    from 接基本行 import _字表
    修, 數, 角 = (語.取欄(行們, k) for k in ('修', '數', '角'))
    屬 = {r['號']: r['誰'] for r in 角 if r['角色'] == '屬' and r['誰'] in 詞 and (詞[r['誰']].get('型別') != '地方')}
    不算 = {n['跟'] for n in 數 if n['值'] != '1' or n['怎麼跟'] not in ('幾個', '一份')} | {r['號'] for r in 角 if r['角色'] == '內'}
    出 = []
    for h, w in 詞.items():
        if w.get('型別') not in ('容器', '家具', '車') or h in 不算 or h in 屬:
            continue
        頭 = w['原字'][:-1] if w['原字'][-1] == '子' and len(w['原字']) > 1 else w['原字']
        們 = [m['修'] for m in sorted((m for m in 修 if m['號'] == h and m['位'] and (m['寫的'] != '量詞') and (int(m['位']) < int(w['位']))), key=lambda m: int(m['位'])) if m['修'] not in _字表()['不算名字的形容詞']]
        前 = ''.join(們) + '的' if 們 else ''
        貼 = next((m['修'] + q['修'] for m in 修 for q in 修 if m['號'] == q['號'] == h and m['寫的'] != '量詞' and (q['寫的'] == '量詞') and m['位'] and q['位'] and (int(q['位']) == int(m['位']) + len(m['修']))), '')
        前 = 貼 or 前
        出.append((頭[-1], 前 + w['原字'] if 前 or len(頭) > 1 else '', int(w['位']), int(w['位']) + len(w['原字'])))
    return 出

def 說其餘(行們) -> tuple:
    角, 動 = (語.取欄(行們, '角'), {d['號']: d for d in 語.取欄(行們, '動')})
    形 = {d['號']: d['對誰'] for d in 語.取欄(行們, '連') if d['怎麼連'] == '形容' and any((r['號'] == d['號'] and r['角色'] == '剩' for r in 角))}
    代 = {d['號'] for d in 語.取欄(行們, '代')}
    做 = [d for h, d in 動.items() if h not in 形 and d['位'] and d['原字']]
    if len(做) != 1 or len(形) != 1 or (物 := next(iter(形.values()))) not in 代 or any((n['跟'] == 物 for n in 語.取欄(行們, '數'))) or any((r['號'] == 做[0]['號'] and r['角色'] == '主' and (r['誰'] not in (物, '空')) for r in 角)) or (min((int(d['位']) for d in 語.取欄(行們, '字') if d['位'])) != min((int(d['位']) for d in 動.values() if d['號'] in 形))):
        return ()
    中間 = [d for d in 語.取欄(行們, '字') if d['位'] and int(d['位']) < int(做[0]['位']) and (d['級'] in ('每', '數') or d['原字'] in ('平', '平均'))]
    return (0, min([int(做[0]['位']), *(int(d['位']) for d in 中間)]))

def 均分的字() -> set:
    from .每一個裡面 import 字表 as 每的字
    return {*每的字['均分']}

def _自己變了幾倍(分, 角) -> bool:
    from 概念 import 升降
    動 = [d for d in 分.get('動', []) if d['原字']]
    幾倍 = {n['跟'] for n in 分.get('數', []) if n['怎麼跟'] in ('倍', '省略')}
    return len(動) == 1 and (not 動[0]['原字'].isascii()) and (not any((r['角色'] == '受' for r in 角))) and (bool(升降.幾倍(動[0]['原形'])) or any((r['角色'] in ('變成', '量') and r['誰'] in 幾倍 for r in 角)))

def _比的是誰的(角, 詞) -> tuple:
    人 = lambda h: h in 詞 and (詞[h].get('型別') == '人' or 詞[h].get('線索', '').startswith('人'))
    比 = [r for r in 角 if r['角色'] == '比' and 人(r['誰'])]
    甲 = [r['誰'] for r in 角 if 比 and r['號'] == 比[0]['號'] and (r['角色'] == '主') and (r['誰'] in 詞)]
    if len(比) != 1 or len(甲) != 1 or 人(甲[0]) or (not 詞[甲[0]].get('型別')) or (詞[甲[0]]['型別'] in ('時間', '地方', '錢', '度量')):
        return (None, '')
    主 = [r for r in 角 if r['號'] == 甲[0] and r['角色'] in ('屬', '處')]
    return (int(詞[甲[0]]['位']) if not 主 else None, 詞[主[0]['誰']]['原字'] if len(主) == 1 and 人(主[0]['誰']) else '')

def 看一段(行們) -> 段:
    分: dict = {}
    for x in 行們:
        種 = 語.種類(x)
        if 種 in ('角', '詞', '代', '動', '類', '沒讀', '疑', '群', '數'):
            分.setdefault(種, []).append(語.拆(x)[1])
    角 = 分.get('角', [])
    代們 = {w['號'] for w in 分.get('代', []) if w['線索'] != '幾分之幾'}
    詞 = {w['號']: w for w in [*分.get('詞', []), *分.get('代', [])]}
    主 = [r for r in 角 if r['角色'] == '主']
    動 = {d['號'] for d in 分.get('動', [])} - {d['號'] for d in 語.取欄(行們, '連') if d['怎麼連'] == '形容'}
    有主, 有數 = ({r['號'] for r in 主 if r['誰'] != '空'}, {n['跟'] for n in 分.get('數', [])})
    做的 = lambda h: {r['誰'] for r in 角 if r['號'] == h and r['角色'] == '受'}
    當時 = {h for d in 語.取欄(行們, '連') if d['怎麼連'] in ('當時', '早於', '晚於') for h in (d['號'], d['對誰']) if h in 動 and h not in 有主 and (not 做的(h) & 有數)}
    動 -= 當時 if 動 - 當時 else set()
    類 = {c['類'] for c in 分.get('類', [])}
    引出 = {c['號'] for c in 分.get('類', []) if c['類'] == '有' and c['號'] in 動 - 有主 and any((r['誰'] in 做的(c['號']) and r['號'] in 動 and (r['號'] != c['號']) for r in 主))}
    動 -= 引出

    def 誰的(號: str) -> str:
        return next((誰的(r['誰']) for r in 角 if r['號'] == 號 and r['角色'] == '屬' and (r['誰'] in 詞) and (詞[r['誰']].get('型別', '人') not in ('地方', '容器', '家具', '車'))), 號)
    被 = any((r['依據'] == '介詞' for r in 主))
    前 = [r['誰'] for r in 主 if not 被] or [r['誰'] for r in 角 if 被 and r['角色'] == '受']
    前 = [x for x in 前 if x in 詞 and (not 被 or int(詞[x]['位']) < min((int(詞[r['誰']]['位']) for r in 主 if r['誰'] in 詞)))]
    們 = {誰的(x) for x in 前}
    缺 = not 前 and bool(動)
    們 = {x for x in 們 if not 詞[x].get('線索', '').startswith('量詞')}
    一個 = next(iter(們)) if len(們) == 1 else None
    是人 = bool(一個) and (詞[一個].get('型別') == '人' or 詞[一個].get('線索', '').startswith('人'))
    裝成 = {r['號'] for r in 角 if r['角色'] == '處' and r['寫的'] == '變成幾份'}
    每 = any((r['角色'] == '每' and r['號'] not in 裝成 and (詞.get(r['號'], {}).get('型別') != '錢') for r in 角))
    代 = {w['號']: (w['原字'], int(w['位']), {'男': 'm', '女': 'f'}.get(w['線索'].split()[-1], '')) for w in 分.get('代', []) if w['線索'].startswith('人 單') or w['線索'] == '同主'}
    好幾 = {n['跟'] for n in 分.get('數', []) if n['怎麼跟'] == '幾個' and n['值'].isdigit() and (int(n['值']) > 1)}
    每人 = next(((int(n['位']), int(詞[n['跟']]['位']) + len(詞[n['跟']]['原字'])) for n in 分.get('數', []) if n['值'] == 'each' and n['跟'] in 詞 and (詞[n['跟']]['原字'] == '人')), None)
    return 段(缺, None if len(們) > 1 or 每 else 詞[一個]['原字'] if 一個 else '', {詞[r['誰']]['原字'] for r in 角 if r['角色'] == '到' and r['誰'] in 詞 and (詞[r['誰']].get('型別', '人') == '人')}, {d['原形'] for d in 分.get('動', [])}, 類 == {'有'} and (not any((r['角色'] == '剩' for r in 角))), 是人, not any((k in 分 for k in ('沒讀', '疑'))) and all((g['誰'] in 詞 and g['誰'] not in 代們 for g in 分.get('群', []))) and bool(動) and (動 <= 有主 | {h for h in 動 if not any((r['號'] == h for r in 主)) and 做的(h)}), not 每, 代.get(一個) if not 每 else None, [v for k, v in 代.items() if k not in 們], {w['原字'] for w in 分.get('詞', []) if w['型別'] == '人' and w['單複'] != '多'}, {w['原字'] for w in 分.get('詞', []) if w['型別'] in ('人', '一群人') and (w['單複'] == '多' or w['號'] in 好幾)}, 每人, *_說的東西(行們, 詞), 哪個容器(行們, 詞), [(w['原字'], int(w['位'])) for w in 分.get('詞', []) if w['型別'] == '人' and _只有稱呼(w['原字']) and (not any((r['號'] == w['號'] and r['角色'] == '屬' for r in 角)))], _自己變了幾倍(分, 角), *_比的是誰的(角, 詞))

def 說分法(行們) -> bool:
    return any(((r['角色'], r['寫的']) == ('處', '變成幾份') for r in 語.取欄(行們, '角')))

class 說到誰:

    def __init__(我):
        我.現在, 我.前, 我.說過自己, 我.說過, 我.有人, 我.連著, 我.人, 我.代指, 我.群, 我.東西, 我.那群, 我.量, 我.容器, 我.在說人 = ('', None, set(), set(), False, False, set(), {}, set(), '', '', '', {}, False)

    def 補(我, 這, 問: bool=False) -> str:
        if 這.缺 and 這.缺東西 is not None:
            if 我.那群:
                return 我.那群
            if len(我.說過自己 - 這.收) > 1:
                return ''
        if not 這.缺 or not 我.現在 or (這.只說有 and (not 我.有人)):
            return ''
        if 問:
            return 我.現在 if 我.說過 == {我.現在} else ''
        收 = 我.前.收 if 我.前 else set()
        if not 收 or 我.連著 or 這.動 <= 我.前.動:
            return 我.現在
        們 = [x for x in {我.現在, *收} if x in 我.說過自己]
        return 們[0] if len(們) == 1 else ''

    def 指(我, 這, 代=None) -> str:
        字, _, 性 = 代 or 這.代 or ('', 0, '')
        if not 字 or not 性:
            return 字 and 我.現在
        們 = [x for x in 我.人 - 這.人 if _男女(x) in ('', 性)]
        return 我.代指[字] if 我.代指.get(字) in 們 else 們[0] if len(們) == 1 else ''

    def 全名(我, 這) -> tuple:
        for 形, 全, 起, 迄 in 這.容器:
            有 = 我.容器.get(形, set())
            長 = {x for x in 有 if 全 and x.endswith('的' + 全)}
            if not 全 and len(有) == 1 and ('' not in 有) or (全 and 全 not in 有 and (len(長) == 1)):
                return (next(iter(長 or 有)), 起, 迄)
        return ()

    def 哪一位(我, 這) -> tuple:
        for 字, 位 in 這.稱呼:
            們 = {x for x in 我.人 if x.endswith(字) and x != 字}
            if 們 and 字 not in 我.人:
                return (位, 位 + len(字), 們.pop() if len(們) == 1 else '他')
        return ()

    def 每人是(我, 這) -> str:
        return next(iter(我.群)) if 這.每人 and (not 這.群) and (len(我.群) == 1) else ''

    def 放回們(我, 問: bool=False) -> tuple:
        return (lambda 這: 這.每個 and 我.東西 and (這.每個[0] == 我.量) and (這.每個[1], 這.每個[1], 我.東西), 我.哪一位, lambda 這: 這.自己變 and 這.缺 and 我.東西 and (0, 0, (我.現在 and 我.現在 + '的') + 我.東西), lambda 這: 這.比缺主 is not None and 我.前 and 我.前.比的主 and (這.比缺主, 這.比缺主, 我.前.比的主 + '的'), lambda 這: (誰 := 我.補(這, 問)) and (0, 0, 誰), lambda 這: (誰 := 我.指(這)) and (這.代[1], 這.代[1] + len(這.代[0]), 誰), lambda 這: (群 := 我.每人是(這)) and (*這.每人, '每個' + 群), lambda 這: 這.缺東西 is not None and 我.東西 and (這.缺東西, 這.缺東西, '把那些' + 我.東西), lambda 這: (全 := 我.全名(這)) and (*全[1:], 全[0]))

    def 說(我, 這) -> None:
        for 形, 全, *_ in 這.容器:
            我.容器.setdefault(形, set()).add(全)
        我.群 |= 這.群
        if not 這.缺:
            我.那群 = next(iter(這.群)) if 這.誰 is None and len(這.群) == 1 and (not 這.自己) else ''
        新 = {代[0]: 誰 for 代 in 這.給代 if 代[2] and (誰 := 我.指(這, 代))}
        我.代指 = {**{k: v for k, v in 我.代指.items() if not 這.誰 or v == 這.誰}, **新}
        我.人 |= 這.人
        if 這.誰 is None:
            if 這.自己:
                我.現在, 我.連著 = ('', False)
                我.說過 |= {''}
        elif 這.誰 and (not 這.自己變):
            我.連著 = not 這.收 or (我.連著 and 我.現在 == 這.誰)
            我.現在, 我.在說人 = (這.誰, 這.是人)
            我.說過 |= {這.誰}
            我.有人 |= 這.是人
            if not 這.收:
                我.說過自己 |= {這.誰}
        我.前 = 這

def 有東西的地方(行們) -> list:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    return [詞[r['誰']]['原字'] for r in 語.取欄(行們, '角') if r['依據'] == '在那裡' and r['誰'] in 詞 and (詞[r['誰']]['型別'] in ('容器', '地方', '家具', '車'))]

def 接著放(句: str, 行們, 地方們: list, 問: str='') -> list:
    詞, 角 = ({d['號']: d for d in 語.取欄(行們, '詞')}, 語.取欄(行們, '角'))
    動 = sorted(語.取欄(行們, '動'), key=lambda d: int(d['位']))
    類 = {d['號']: d['類'] for d in 語.取欄(行們, '類')}
    if 句[-1:] in '？?' or len(動) != 2 or 類.get(動[1]['號']) != '放':
        return [句]
    隔 = 句[:int(動[1]['位'])].rstrip().endswith('，') and (not any((r['號'] == 動[1]['號'] and r['角色'] in ('主', '受') and (r['誰'] != '空') for r in 角)))
    誰做 = 動[0]['號'] if 隔 else 動[1]['號']
    主們, 物們 = ([r['誰'] for r in 角 if r['號'] == 誰做 and r['角色'] == 色 and (隔 or r['依據'] == '接著做的')] for 色 in ('主', '受'))
    if len(主們) != 1 or len(物們) != 1:
        return [句]
    主, 物 = (主們[0], 物們[0])
    數 = [n for n in 語.取欄(行們, '數') if n['跟'] == 物 and n['怎麼跟'] == '幾個']
    位, 尾 = (int(動[1]['位']), 句[-1] if 句[-1] in '。！' else '')
    if 主 not in 詞 or len(數) != 1 or (not int(動[0]['位']) < int(數[0]['位']) < 位):
        return [句]
    放, 前 = (句[位:len(句) - len(尾)], 句[:位].rstrip().rstrip('，') + (尾 or '。'))
    from 基本.中文.斷 import 表
    if 類.get(動[0]['號']) == '拿到' and 動[0]['原形'] in 表['做出來還是弄掉'].split():
        起 = int(動[0]['位'])
        前 = 前[:起] + 表['剪花就是'] + 前[起 + len(動[0]['原字']):]
    處 = [詞[r['誰']]['原字'] for r in 角 if r['號'] == 動[1]['號'] and r['角色'] in ('處', '到') and (r['誰'] in 詞)]
    if 處:
        if len(處) == 1 and 處[0] not in 地方們 and (處[0] not in 問) and (not any((r['角色'] == '屬' and 詞.get(r['號'], {}).get('原字') == 處[0] for r in 角))):
            return [前]
    elif (m := re.fullmatch('(.+?[進回到入])去了?', 放)) and len({*地方們}) == 1:
        放 = f'{m[1]}{地方們[0]}裡'
    return [前, f"{詞[主]['原字']}把 {句[int(數[0]['位']):位].strip().rstrip('，')}{放}{尾 or '。'}"]
