# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本.查 import 用處的字

@lru_cache(None)
def _表() -> dict:
    from 集合讀者 import 字表 as 集合的
    自己 = json.loads((Path(__file__).parent / '成了什麼樣.json').read_text(encoding='utf-8'))
    from 常識 import 兩半
    壞 = {*兩半.壞的字(), *(對[0] for 對 in 集合的()['反面'] if 對[0] not in 自己['反面裡不是壞的'])}
    return {**自己, '弄成這樣': 兩半.弄壞成(), '樣子': {**{w: w for w in 壞}, **自己['寫法']}}

def 字表() -> dict:
    return _表()

def 說的樣子(句: str) -> str:
    import 接基本行
    行 = 接基本行.基本行(句)
    字們 = [(int(d['位']), d['原字'].lower()) for 種 in ('字', '詞', '動') for d in 語.取欄(行, 種) if d['位'].isdigit()] + [(int(d['位']), d['修'].lower()) for d in 語.取欄(行, '修') if d['位'].isdigit()]
    中 = {_表()['樣子'][w] for _, w in 字們 if w in _表()['樣子']}
    中 = 中 or {_表()['樣子'][r['誰']] for r in 語.取欄(行, '角') if r['角色'] == '變成' and r['誰'] in _表()['樣子']}
    return 中.pop() if len(中) == 1 else ''

def 誰弄壞的(句: str) -> tuple:
    if 句.rstrip().endswith('?') or not 句.isascii() or ',' in 句:
        return ()
    import 接基本行
    行 = 接基本行.基本行(句)
    角, 詞, 代 = (語.取欄(行, '角'), {d['號']: d for d in 語.取欄(行, '詞')}, {d['號']: d for d in 語.取欄(行, '代')})
    數 = [n for n in 語.取欄(行, '數') if n['值'][:1].isdigit() and n['原字'].lower() not in ('a', 'an') and n['位'].isdigit()]
    if len(數) != 1 or any((d['原字'].lower() in 用處的字('不是在說樣子的') for 種 in ('字', '數', '旁') for d in 語.取欄(行, 種))):
        return ()
    物, 起 = (詞.get(數[0]['跟']) or 代.get(數[0]['跟']), int(數[0]['位']))
    動們 = [d for d in 語.取欄(行, '動') if d['位'].isdigit() and int(d['位']) < 起 and (d['原形'].lower() in _表()['弄成這樣']) and any((r['號'] == d['號'] and r['角色'] == '受' and (r['誰'] == 數[0]['跟']) for r in 角))]
    if 物 is None or len(動們) != 1 or 動們[0]['情形'] != '發生' or (物.get('型別') in ('人', '一群人', '時間', '錢', '度量')):
        return ()
    主 = [r['誰'] for r in 角 if r['號'] == 動們[0]['號'] and r['角色'] == '主']
    if any((x in 代 or 詞.get(x, {}).get('型別') in ('人', '一群人', '組織') for x in 主)) or (not 主 and int(動們[0]['位']) == 0):
        return ()
    類 = {d['類'] for d in 語.取欄(行, '類') if d['號'] == 動們[0]['號']}
    return ((起, int(物['位']) + len(物['原字'])), _表()['弄成這樣'][動們[0]['原形'].lower()], '用掉' in 類)

def 弄成的(句: str) -> list:
    import 拆兩句
    壞 = 誰弄壞的(句)
    return 拆兩句.寫(句, [壞[0], ' are ', 壞[1]]) if 壞 and (not 壞[2]) else []

def 問好的(問: str, 前文: str) -> str:
    import 接基本行
    import 題文正規
    from 常識 import 兩半
    from 集合讀者 import 字表 as 集合的
    if not 問.isascii():
        return ''
    行 = 接基本行.基本行(問)
    問的 = {d['跟'] for d in 語.取欄(行, '數') if d['值'] == 'x'}
    詞們 = [d for d in 語.取欄(行, '詞') if d['號'] in 問的]
    好 = [d['修'].lower() for d in 語.取欄(行, '修') if d['號'] in 問的 and d['修'].lower() in {*兩半.好的字(), *(對[1] for 對 in 集合的()['反面'])} - _表()['樣子'].keys()]
    角, 動們 = (語.取欄(行, '角'), 語.取欄(行, '動'))
    if len(詞們) != 1 or len(好) != 1 or len(動們) != 1 or any((d['值'][:1].isdigit() and d['原字'].lower() not in ('a', 'an') for d in 語.取欄(行, '數'))):
        return ''
    前 = [(句, 接基本行.基本行(句)) for 句 in 題文正規.切句(前文)]
    前 = [(句, 本) for 句, 本 in 前 if any((n['值'][:1].isdigit() and n['原字'].lower() not in ('a', 'an') for n in 語.取欄(本, '數')))]
    弄 = [x for 句, _ in 前 if (x := 誰弄壞的(句))]
    說 = [句 for 句, _ in 前 if not 誰弄壞的(句) and 說的樣子(句)]
    起, 末 = (問.lower().index(好[0]), int(詞們[0]['位']) + len(詞們[0]['原字']))
    動, 物 = (動們[0], 問[起 + len(好[0]):末].strip())
    if 起 >= 末 or not (弄 or 說) or (弄 and any((x[2] for x in 弄)) and (說 or not all((x[2] for x in 弄)))):
        return ''
    當 = {r['角色'] for r in 角 if r['號'] == 動['號'] and r['誰'] in 問的}
    還沒做 = 動['情形'] == '能' or (當 == {'主'} and 動['情形'] == '發生' and (動['時態'] == '現在') and (動['原形'].lower() != 'be'))
    if 還沒做 and 動['原形'].lower() in {d['原形'].lower() for _, 本 in 前 for d in 語.取欄(本, '動')}:
        return ''
    剩下 = any((d['原字'].lower() in 用處的字('剩下來') for 種 in ('動', '字') for d in 語.取欄(行, 種)))
    是有 = {d['類'] for d in 語.取欄(行, '類') if d['號'] == 動['號']} & {'有', '是'}
    if 弄 and 弄[0][2]:
        if 還沒做:
            return f'How many {物} are left?'
        新 = 問[:起] + 問[起 + len(好[0]):].lstrip()
        if 剩下 or not 是有:
            return 新 if 剩下 else ''
        return 新.rstrip('? ') + ' left?'
    return f'How many {問[起:末]} are there?' if 還沒做 else ''

def 照句(句: str) -> list:
    if 句.rstrip().endswith('?') or not 句.isascii() or ',' in 句 or (not (樣 := 說的樣子(句))):
        return []
    from .動作 import 看
    import 接基本行
    行 = 接基本行.基本行(句)
    數 = [n for n in 語.取欄(行, '數') if n['值'][:1].isdigit() and n['原字'].lower() not in ('a', 'an')]
    if len(數) != 1 or 數[0]['位'] != '0' or any((d['原字'].lower() in 用處的字('不是在說樣子的') for 種 in ('字', '數', '旁') for d in 語.取欄(行, 種))):
        return []
    詞, 代 = ({d['號']: d for d in 語.取欄(行, '詞')}, {d['號']: d for d in 語.取欄(行, '代')})
    主 = 詞.get(數[0]['跟']) or 代.get(數[0]['跟'])
    角 = 語.取欄(行, '角')
    動們 = [d for d in 語.取欄(行, '動') if d['位'].isdigit() and any((r['號'] == d['號'] and r['誰'] == 數[0]['跟'] for r in 角))]
    if 主 is None or not 動們 or 主.get('型別') in ('人', '一群人', '時間', '錢', '度量') or any((d['情形'] not in ('發生', '不知道') for d in 動們)):
        return []
    if any((d['類'] == '用掉' and v['號'] == d['號'] and (看(v['原形'].lower()).自己 == '離開') for d in 語.取欄(行, '類') for v in 動們)):
        return []
    if any((d['哪種'] == '每一個' for d in 語.取欄(行, '用處'))) or any((d['原形'].lower() in _表()['弄成這樣'] and 看(d['原形'].lower()).自己 == '離開' and any((r['號'] == d['號'] and r['角色'] == '主' and (r['誰'] == 數[0]['跟']) for r in 角)) and (not any((r['號'] == d['號'] and r['角色'] == '受' for r in 角))) for d in 動們)):
        return []
    if any((d['原形'].lower() not in _表()['弄成這樣'] and (看(d['原形'].lower()).東西 == '沒了' or d['類'] in ('用掉', '交出去', '移動')) for d in ({**v, '類': next((c['類'] for c in 語.取欄(行, '類') if c['號'] == v['號']), '')} for v in 語.取欄(行, '動')))):
        return []
    尾 = int(主['位']) + len(主['原字'])
    首 = min(動們, key=lambda d: int(d['位']))
    if int(首['位']) < 尾:
        return []
    if any((尾 <= int(d['位']) < int(首['位']) for d in 語.取欄(行, '用處') if d['哪種'] == '每一個' and d['位'].isdigit())):
        return []
    受 = [詞[r['誰']] for d in 動們 for r in 角 if r['號'] == d['號'] and r['角色'] == '受' and (r['誰'] in 詞) and (r['誰'] != 數[0]['跟'])]
    if any((x['原形'].lower() not in _表()['那樣東西的一部分'] and x['原字'].lower() not in _表()['樣子'] for x in 受)):
        return []
    import 拆兩句
    修在, 動號 = ({d['位']: d['號'] for d in 語.取欄(行, '修')}, {d['號'] for d in 語.取欄(行, '動')})
    位們 = [int(d['位']) for 種 in ('字', '詞', '動') for d in 語.取欄(行, 種) if d['位'].isdigit() and d['原字'].lower() in _表()['樣子']] + [int(d['位']) for d in 語.取欄(行, '修') if d['位'].isdigit() and d['修'].lower() in _表()['樣子']]
    from 集合讀者 import 字表 as 集合的
    if {d['修'].lower() for d in 語.取欄(行, '修') if d['號'] == 數[0]['跟']} & {w for 對 in 集合的()['反面'] for w in 對}:
        return []
    if any((p < 尾 for p in 位們)) or any((str(p) in 修在 and 修在[str(p)] in 詞 and (詞[修在[str(p)]] not in 受) for p in 位們)):
        return []
    新 = [(0, 尾), ' are ', 樣]
    return [] if 句.strip().rstrip('.').lower() == f'{句[:尾]} are {樣}'.lower() else 拆兩句.寫(句, 新)

def 只留樣子(句: str) -> list:
    if 句.rstrip().endswith('?') or not 句.isascii() or ',' in 句:
        return []
    import 拆兩句
    import 接基本行
    from 常識 import 兩半
    行 = 接基本行.基本行(句)
    數 = [n for n in 語.取欄(行, '數') if n['值'][:1].isdigit() and n['原字'].lower() not in ('a', 'an')]
    是 = [d for d in 語.取欄(行, '動') if d['原形'] == 'be' and d['位'].isdigit() and (d['情形'] == '發生')]
    if len(數) != 1 or 數[0]['位'] != '0' or (not 是) or any((d['原字'].lower() in 用處的字('不是在說樣子的') for 種 in ('字', '數', '旁') for d in 語.取欄(行, 種))):
        return []
    起 = int(是[0]['位']) + len(是[0]['原字']) + 1
    字們, 位 = ([], 起)
    for w in 句[起:].rstrip('.').split(' '):
        字們.append((w, 位))
        位 += len(w) + 1
    k = next((i for i, (w, _) in enumerate(字們) if 兩半.另一半(w) or any((w in 對 for 對 in 兩半.換得過去的對()))), None)
    if k is None or not all((w.endswith('ly') or w in 用處的字('不是在分哪一種') or w in 用處的字('收場時還在的') for w, _ in 字們[:k])):
        return []
    後 = [w for w, _ in 字們[k + 1:]]
    if not (字們[:k] or 後) or (後 and (not (後[0] == 'with' or (後[0] in 用處的字('接兩件事') and len(後) > 1 and (not 兩半.另一半(後[1]))) or 後 == ['tight']))):
        return []
    樣, 在 = 字們[k]
    return 拆兩句.寫(句, [(0, 起), (在, 在 + len(樣))])
