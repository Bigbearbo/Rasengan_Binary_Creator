# -*- coding: utf-8 -*-
import re
from collections import namedtuple
import 螺旋語 as 語
段 = namedtuple('段', '缺 誰 收 動 只說有 是人 完整 自己 代 給代 人 群 每人 東西 缺東西 量 每個 容器 稱呼 自己變 比缺主 比的主 光量 數的 光說的 只缺主 收代 裝的 幾人 哪天 幾天 有幾個 做事 裡面的 每底 裝著 說一般的 幾個人 剩的 用掉的 得到 那種有 班上的人 那裡 的有幾個 有幾層 型 煮掉 只說價 時們 幾倍缺主 其中那種 合的 好幾 各省 放了 問放了 問一個 一份多少 大家 剩什麼 量多長')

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
    少受 = {c['號'] for c in 語.取欄(行們, '類') if c['類'] in ('交出去', '用掉', '放')} - {r['號'] for r in 角 if r['角色'] == '受'}
    全 = next(((m['號'], int(m['位'])) for m in 修 if '全部' in 字的用處(m['修']) and m['位'] and (m['號'] in 少受 or m['修'] not in 表們()['每個都這麼多']['字'].split())), None)
    每個 = next(((d['原字'], int(d['位']) + len(d['原字'])) for d in 詞.values() if d.get('線索', '').startswith('量詞') and any((n['跟'] == d['號'] and n['值'] == 'each' for n in 語.取欄(行們, '數'))) and (not any((r['角色'] == '受' and r['依據'] == '介詞' and (r['誰'] in 詞) for r in 語.取欄(行們, '角'))))), None)
    全 = 全 or next(((m['號'], int(m['位'])) for m in 修 if m['位'] and m['修'] in 均分的字() and any((r['號'] == m['號'] and r['角色'] in ('到', '處') for r in 角))), None)
    缺 = 全[1] if 全 and (not any((r['號'] == 全[0] and r['角色'] == '受' for r in 角))) else None
    受 -= {h for h in 受 - 有數 if 詞.get(h, {}).get('型別') == '錢'}
    if len(數過) != 1 or len(受 - 有數 & {*詞}) > 0:
        return (None, 缺, '', 每個)
    w = 數過[0]
    裡 = next((詞[r['誰']] for r in 角 if r['號'] == w['號'] and r['角色'] == '內' and (r['誰'] in 詞)), w)
    量 = [int(m['位']) + len(m['修']) for m in 修 if m['號'] == w['號'] and m['寫的'] == '量詞']
    量 = [] if any((r['角色'] == '主' and r['誰'] == w['號'] and any((q['號'] == r['號'] and q['角色'] == '量' for q in 角)) for r in 角)) else 量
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

def 堆們() -> set:
    from 基本.中文.斷 import 表
    return {*表['一排也是一樣東西'].split(), *表['量詞']['組'].split()}

def _光說量詞(行們, 分, 角, 詞) -> tuple:
    數 = {n['跟'] for n in 分.get('數', []) if n['怎麼跟'] == '幾個' and (n['值'].isdigit() or n['值'] == 'x')}
    成堆的 = {k for r in 角 for k in [詞.get(r['誰'], {}).get('原字')] if k in 堆們()}
    有東西的 = lambda h: h == '空' or (h in 詞 and (詞[h].get('型別') in ('人', '一群人', '動物', '容器', '地方', '家具', '車', '店', '組織') or 詞[h].get('線索', '').startswith('人') or 詞[h]['原字'] in 成堆的))
    受 = {r['誰'] for r in 角 if r['角色'] == '受' and all((有東西的(q['誰']) for q in 角 if q['號'] == r['號'] and q['角色'] == '主'))}
    類 = {c['號']: c['類'] for c in 分.get('類', [])}
    新的 = {r['誰'] for r in 角 if r['角色'] == '受' and (類.get(r['號'], '') in ('', '有', '做出', '用錢換進來') or any((q['號'] == r['號'] and q['角色'] == '比' for q in 角)))} | {n['跟'] for n in 分.get('數', []) if n['值'] == 'x'}
    說了 = frozenset((d['原字'] for d in 詞.values()))
    光的 = {h: (d['原字'], int(d['位']) + len(d['原字']), 說了) for h, d in 詞.items() if h in 數 & (受 | {r['誰'] for r in 角 if r['依據'] == '有誰做'}) and d.get('線索', '') == f"量詞 {d['原字']}"}
    光 = [x for h, x in 光的.items() if h in 新的]
    樣 = {m['號'] for m in 語.取欄(行們, '修') if m['寫的'] != '量詞'}
    數的 = {(m['修'], '' if m['號'] in 樣 else 詞[m['號']]['原字']) for m in 語.取欄(行們, '修') if m['寫的'] == '量詞' and m['號'] in 詞 and (詞[m['號']].get('型別') not in (None, '時間', '錢', '度量'))}
    裝了 = {r['號'] for r in 角 if r['角色'] == '內'}
    只說裝 = [(d['原字'], int(d['位']) + len(d['原字']), 說了) for h, d in 詞.items() if h in 數 & 受 and d.get('型別') == '容器' and (h not in 裝了) and any((r['誰'] == h and 類.get(r['號']) in ('用掉', '交出去', '拿到', '放') for r in 角))]
    光說 = [*光的.values()] or 只說裝
    return (光[0] if len(光) == 1 else (), 數的, 光說[0] if len(光說) == 1 else ())

def _裝的寫前面(分, 角, 詞) -> tuple:
    類 = {c['號']: c['類'] for c in 分.get('類', [])}
    內 = [r for r in 角 if r['角色'] == '內' and r['誰'] in 詞 and (r['號'] in 詞) and (not any((n['跟'] == r['誰'] for n in 分.get('數', []))))]
    有 = [r['號'] for r in 角 if len(內) == 1 and r['角色'] == '主' and (r['誰'] == 內[0]['號']) and (類.get(r['號']) == '有')]
    受 = [詞[r['誰']] for r in 角 if 有 and r['號'] == 有[0] and (r['角色'] == '受') and (r['誰'] in 詞)]
    if len(有) != 1 or len(受) != 1 or (not 詞[內[0]['誰']]['原字']) or 詞[內[0]['誰']]['原字'].isascii():
        return ()
    裝 = 詞[內[0]['誰']]
    if 受[0]['原字'] == 裝['原字']:
        return (int(裝['位']), int(裝['位']) + len(裝['原字']), '')
    return (int(受[0]['位']) + len(受[0]['原字']),) * 2 + (裝['原字'],) if 受[0].get('線索', '').startswith('量詞 ') else ()

def _連樣子(行們, 物) -> tuple:
    起 = min([int(物['位']), *(int(m['位']) for m in 語.取欄(行們, '修') if m['號'] == 物['號'] and m['寫的'] == '修飾' and m['位'] and (int(m['位']) < int(物['位'])))])
    return (起, ''.join((d['原字'] for d in sorted(語.取欄(行們, '字'), key=lambda d: int(d['位'])) if 起 <= int(d['位']) <= int(物['位']))))

def 表們() -> dict:
    from 基本.中文.斷 import 表
    return 表
_放得了東西 = ('容器', '家具', '地方', '植物', '車')

def _好幾個(行們, 分, 詞) -> tuple:
    數 = 分.get('數', [])
    出 = []
    for n in 數:
        w = 詞.get(n['跟'], {})
        if n['怎麼跟'] == '幾個' and n['值'].isdigit() and (int(n['值']) > 1) and (w.get('型別') not in (None, '時間', '錢', '度量')) and (not w.get('線索', '').startswith('量詞')):
            出.append((next((m['修'] for m in 語.取欄(行們, '修') if m['號'] == n['跟'] and m['寫的'] == '量詞'), ''), _連樣子(行們, w)[1], w['型別']))
    return tuple(出) if 數 else None

def _各省了誰(行們, 分, 角, 詞) -> tuple:
    動, 都 = ([d for d in 分.get('動', []) if d['原字']], 表們()['每個都這麼多'])
    各 = [d for d in 語.取欄(行們, '字') if '各' in d['級'].split('、') or d['原字'] in 都['字'].split()]
    if len(動) != 1 or len(各) != 1 or int(各[0]['位']) > int(動[0]['位']):
        return ()
    數 = {n['跟']: n['值'] for n in 分.get('數', [])}
    主, 受 = ([r['誰'] for r in 角 if r['號'] == 動[0]['號'] and r['角色'] == 色] for 色 in ('主', '受'))
    類 = next((c['類'] for c in 分.get('類', []) if c['號'] == 動[0]['號']), '')
    if len(主) != 1 or len(受) != 1 or 受[0] not in 詞 or (not 數.get(受[0], '').isdigit()) or (len(數) != 1) or (類 not in 都['動作'].split()):
        return ()
    前 = [d for d in 語.取欄(行們, '字') if int(d['位']) < int(各[0]['位'])]
    物 = '' if 詞[受[0]].get('線索', '').startswith('量詞') else 詞[受[0]]['原字']
    if all(('方位' in d['級'].split('、') for d in 前)) and 主[0] == '空' or (前 and 詞.get(主[0], {}).get('線索') == '地方'):
        return (0, 0, '裡' if 前 else '', 物, 類)
    w = 詞.get(主[0], {})
    if w.get('型別') not in _放得了東西 or int(w['位']) or any((r['號'] == 主[0] for r in 角)) or any((m['號'] == 主[0] for m in 語.取欄(行們, '修'))):
        return ()
    return (0, len(w['原字']), w['原字'], 物, 類)

def _問其中一個(行們, 分, 角, 詞) -> tuple:
    一 = [n for n in 分.get('數', []) if n['值'] == '1' and n['怎麼跟'] in ('幾個', '一份') and (n['跟'] in 詞) and any((r['角色'] == '主' and r['誰'] == n['跟'] for r in 角))]
    if len(一) != 1 or not any((n['值'] == 'x' for n in 分.get('數', []))):
        return ()
    w = 詞[一[0]['跟']]
    return (int(一[0]['位']), int(一[0]['位']) + len(一[0]['原字']), w['原字'])

def _一份有多少(分, 角, 詞) -> tuple:
    from 基本.中文.斷 import 表
    代 = {d['號']: d['原字'] for d in 分.get('代', []) if d['線索'].startswith('量詞')} | {h: d['原字'] for h, d in 詞.items() if d['原字'] in f"{表['一組人']} {表['一排也是一樣東西']}".split()}
    光的 = [n for n in 分.get('數', []) if n['值'] == '1' and n['跟'] in 代 and (int(n['位']) == 0) and any((r['角色'] == '主' and r['誰'] == n['跟'] for r in 角))]
    if len(光的) == 1 and any((n['值'] == 'x' or 詞.get(n['跟'], {}).get('型別') == '度量' for n in 分.get('數', []))):
        return (0, len(光的[0]['原字']), 代[光的[0]['跟']])
    一 = [n for n in 分.get('數', []) if n['值'] == '1' and n['怎麼跟'] in ('幾個', '一份') and (詞.get(n['跟'], {}).get('型別') == '容器')]
    量 = [r for r in 角 if r['角色'] in ('受', '量') and 詞.get(r['誰'], {}).get('型別') == '度量' and (len(一) == 1) and any((q['號'] == r['號'] and q['角色'] == '主' and (q['誰'] == 一[0]['跟']) for q in 角))]
    return (int(一[0]['位']), int(一[0]['位']) + len(一[0]['原字']), 詞[一[0]['跟']]['原字']) if 量 and len(分.get('數', [])) == 2 else ()

def 數過幾份(行們) -> set:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    分成的 = {d['原字'] for 種 in ('詞', '代') for d in 語.取欄(行們, 種) for r in 語.取欄(行們, '角') if r['誰'] == d['號'] and r['寫的'] == '變成幾份' for n in 語.取欄(行們, '數') if n['跟'] == d['號'] and n['值'].isdigit() and (int(n['值']) > 1)}
    return 分成的 | {詞[n['跟']]['原字'] for n in 語.取欄(行們, '數') if n['怎麼跟'] == '幾個' and (n['值'] == 'x' or (n['值'].isdigit() and int(n['值']) > 1)) and (詞.get(n['跟'], {}).get('型別') == '容器')}

def _問放了幾個(行們, 分, 角) -> tuple:
    動, 色 = (分.get('動', []), {r['角色']: r['誰'] for r in 角})
    if len(動) != 1 or [c['類'] for c in 分.get('類', [])] != ['放'] or 色.get('主') != '空' or ('共' not in 色) or {'處', '到', '從'} & {*色} or (not any((n['值'] == 'x' and n['跟'] == 色.get('受') for n in 分.get('數', [])))):
        return ()
    迄 = int(動[0]['位']) + len(動[0]['原字'])
    return (int(動[0]['位']), 迄 + sum((len(d['原字']) for d in 語.取欄(行們, '字') if int(d['位']) == 迄 and '做完' in d['級'].split('、'))))

def _問有幾個(行們, 分, 角, 詞, 開頭: str='') -> tuple:
    from 基本.中文 import 詞庫
    from 基本.中文.斷 import 表
    from 常識 import 中文往上
    動, 數 = ([d for d in 分.get('動', []) if d['原字']], 分.get('數', []))
    if len(動) != 1 or len(數) != 1 or (not (數[0]['值'] == 'x' or 數[0]['值'].isdigit())) or ([c['類'] for c in 分.get('類', [])] != ['有']):
        return ()
    主, 受 = ([r['誰'] for r in 角 if r['號'] == 動[0]['號'] and r['角色'] == 色] for 色 in ('主', '受'))
    別的 = [r for r in 角 if r['角色'] not in ('主', '受') and (not (r['號'] == 動[0]['號'] and r['角色'] == '共'))]
    if not 主 or (len(主) > 1 and 數[0]['值'] != 'x') or len(受) != 1 or 別的 or (not {*主} <= {*詞}) or (受 != [數[0]['跟']]):
        return ()
    物們, 量 = (sorted((詞[x] for x in 主), key=lambda d: int(d['位'])), 詞[受[0]])
    if 量.get('原字') in 表['只是數人的字'].split() and all((物.get('型別') == '人' for 物 in 物們)):
        數人 = 表['一個人的量詞'].split()[0]
    elif 量.get('線索', '').startswith('量詞 '):
        數人 = ''
    else:
        return ()
    if any((物.get('型別') == '人' and (not (數人 or 開頭 or 中文往上.往上(物['原字']))) or 物.get('型別') in (None, '容器', '地方', '家具', '不明', '一群人') or (物.get('型別') == '車' and 量['原字'] in 表['一個人的量詞'].split()) or (詞庫.數得了(數人 or 量['原字'], 物['原字']) != '是' and (not (量['原字'] in 表['數動物的量詞'].split() and 物['原字'] in 表['做成動物樣子的'].split()))) for 物 in 物們)):
        return ()
    全名 = [_連樣子(行們, 物) for 物 in 物們]
    if ''.join((d['原字'] for d in 語.取欄(行們, '字') if int(d['位']) < min(全名)[0])) != 開頭:
        return ()
    名們 = [名 for _, 名 in 全名]
    數字 = 數[0]['原字'] if 數[0]['值'] == 'x' else f" {數[0]['原字']} "
    合 = ''.join((d['原字'] for r in 角 if r['角色'] == '共' for d in 語.取欄(行們, '字') if d['號'] == r['誰']))
    return (0, int(量['位']) + len(量['原字']), 合 + 動[0]['原字'] + 數字 + (數人 or 量['原字']) + '和'.join(名們))

def _是一種(換: tuple, 群: str) -> bool:
    from 常識 import 中文往上
    return any((換[2].endswith(x) and 群 in 中文往上.往上(x) for x in (換[2][-n:] for n in range(1, len(換[2]))))) if 換 else False

def _說他怎麼樣(分, 角) -> bool:
    動 = 分.get('動', [])
    return len(動) == 1 and len(分.get('數', [])) == 1 and all((c['類'] in ('做', '交出去', '拿到') for c in 分.get('類', []))) and any((r['角色'] == '受' for r in 角)) and all((r['角色'] in ('主', '受') for r in 角))

def _裡面的幾個(分, 角, 詞) -> tuple:
    from 基本.中文.斷 import 表
    from 常識.兩半 import 另一半
    頭 = [n for n in 分.get('數', []) if n['值'].isdigit() and n['怎麼跟'] in ('幾個', '其中') and (n['跟'] in {r['誰'] for r in 角 if r['角色'] == '主'})]
    if any((k in 分 for k in ('沒讀', '疑'))) or len(頭) != 1 or (not {c['類'] for c in 分.get('類', [])} <= {'是'} and (not all((另一半(d['原形']) for d in 分.get('動', [])))) and (not _說他怎麼樣(分, 角))) or ((線 := 詞.get(頭[0]['跟'], {}).get('線索', ''))[:3] != '量詞 '):
        return ()
    寫了 = 頭[0]['怎麼跟'] == '其中'
    return (線[3:], 寫了) if int(頭[0]['位']) <= (len(表['前面那些裡的']) + 1 if 寫了 else 0) else ()

def _每一份幾個(分, 角, 詞) -> tuple:
    裝著 = {(詞[r['號']]['原字'], 詞[r['誰']]['原字']) for r in 角 if r['角色'] == '內' and r['號'] in 詞 and (r['誰'] in 詞)}
    每 = {n['跟'] for n in 分.get('數', []) if n['值'] == 'each'}
    底 = [(詞[甲['誰']]['原字'], 詞[乙['誰']]['原字'], int(詞[乙['誰']]['位']) + len(詞[乙['誰']]['原字'])) for 甲 in 角 for 乙 in 角 if 甲['號'] == 乙['號'] and 甲['角色'] == '主' and (乙['角色'] == '受') and (甲['誰'] in 每) and (甲['誰'] in 詞) and 詞.get(乙['誰'], {}).get('線索', '').startswith('量詞 ')]
    if not 底:
        底 = [(詞[甲['誰']]['原字'], '', int(詞[乙['誰']]['位']) + len(詞[乙['誰']]['原字'])) for 甲 in 角 for 乙 in 角 if 甲['號'] == 乙['號'] and 甲['角色'] == '主' and (乙['角色'] == '受') and (甲['誰'] in 每) and (甲['誰'] in 詞) and (詞.get(乙['誰'], {}).get('型別') == '容器') and (not any((r['角色'] == '內' and r['號'] == 乙['誰'] for r in 角)))]
    if not 底 and (not 裝著) and any((r['角色'] == '受' and 詞.get(r['誰'], {}).get('型別') == '錢' for r in 角)):
        底 = [(d['原字'], '', int(d['位']) + len(d['原字'])) for h, d in 詞.items() if h in 每 and d.get('型別') == '容器']
    數過 = {n['跟'] for n in 分.get('數', []) if n['值'].isdigit()}
    裝著 |= {(詞[甲['誰']]['原字'], 詞[乙['誰']]['原字']) for 甲 in 角 for 乙 in 角 if 甲['號'] == 乙['號'] and 甲['角色'] in ('主', '處') and (乙['角色'] == '受') and (甲['誰'] in 每) and (詞.get(甲['誰'], {}).get('型別') == '容器') and (乙['誰'] in 數過) and (乙['誰'] in 詞) and (not 詞[乙['誰']].get('線索', '').startswith('量詞 '))}
    return (底[0] if len(底) == 1 else (), 裝著)

def _數得了(量: str, 物: str) -> bool:
    from 基本.中文 import 詞庫
    return 詞庫.數得了(量, 物) == '是'

def _一個可以裝(分, 角, 詞) -> tuple:
    from 基本.中文.斷 import 表
    動 = {d['號']: d for d in 分.get('動', [])}
    數 = {n['跟']: n for n in 分.get('數', [])}
    出 = [數[甲['誰']] for 甲 in 角 for 乙 in 角 if 甲['號'] == 乙['號'] and 甲['角色'] == '主' and (乙['角色'] == '受') and (動.get(甲['號'], {}).get('情形') in ('能', '沒說')) and (動[甲['號']]['原形'] in 表['裝得下的動作'].split()) and (詞.get(甲['誰'], {}).get('型別') in ('容器', '車', '家具')) and (數.get(甲['誰'], {}).get('原字') == 表['裝得下的一']) and 數.get(乙['誰'], {}).get('值', '').isdigit()]
    return (int(出[0]['位']), int(出[0]['位']) + len(出[0]['原字']), 表['每字']) if len(出) == 1 else ()

def _說哪天(分, 角, 詞) -> tuple:
    from 基本.中文.斷 import 表
    頭, 尾 = (tuple(表['說是哪一天'][k].split()) for k in ('頭', '尾'))
    天 = [詞[r['誰']] for r in 角 if r['角色'] == '時' and r['誰'] in 詞 and (詞[r['誰']]['原形'].startswith(頭) or 詞[r['誰']]['原形'].endswith(尾))]
    數 = lambda d: [n for n in 分.get('數', []) if n['跟'] == d['號']]
    幾天 = [(int(數(d)[0]['位']), int(d['位']) + 1, int(數(d)[0]['值'])) for d in 天 if len(數(d)) == 1 and 數(d)[0]['怎麼跟'] == '幾個' and 數(d)[0]['值'].isdigit() and any((r['角色'] == '共' for r in 角))]
    哪 = [(數(d) or [{'值': ''}])[0]['值'] + d['原形'] for d in 天 if all((n['怎麼跟'] == '第幾' for n in 數(d)))]
    return (哪[0] if len(哪) == 1 else '' if 分.get('數') else None, 幾天[0] if len(幾天) == 1 else ())

def 看一段(行們) -> 段:
    分: dict = {}
    for x in 行們:
        種 = 語.種類(x)
        if 種 in ('角', '詞', '代', '動', '類', '沒讀', '疑', '群', '數'):
            分.setdefault(種, []).append(語.拆(x)[1])
    角 = 分.get('角', [])
    代們 = {w['號'] for w in 分.get('代', []) if w['線索'] != '幾分之幾'}
    詞 = {w['號']: w for w in [*分.get('詞', []), *分.get('代', [])]}
    只是形容 = {d['號'] for d in 語.取欄(行們, '連') if d['怎麼連'] == '形容'}
    主 = [r for r in 角 if r['角色'] == '主']
    主 = [r for r in 主 if r['號'] not in 只是形容] or 主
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
    是人 = bool(一個) and (詞[一個].get('型別') == '人' or 詞[一個].get('線索', '').startswith('人') or 詞[一個].get('線索') == '多')
    一份, 錢的 = ({n['跟'] for n in 分.get('數', []) if n['值'] == 'each'}, {n['跟'] for n in 分.get('數', []) if 詞.get(n['跟'], {}).get('型別') == '錢'})
    只說價 = 一個 in 一份 and (not 是人) and bool(錢的)
    裝成 = {r['號'] for r in 角 if r['角色'] == '處' and r['寫的'] == '變成幾份'}
    每 = any((r['角色'] == '每' and r['號'] not in 裝成 and (詞.get(r['號'], {}).get('型別') != '錢') and (not (一個 and 詞.get(r['誰'], {}).get('型別') == '時間')) for r in 角))
    代 = {w['號']: (w['原字'], int(w['位']), {'男': 'm', '女': 'f'}.get(w['線索'].split()[-1], '')) for w in 分.get('代', []) if w['線索'].startswith('人 單') or w['線索'] == '同主'}
    好幾 = {n['跟'] for n in 分.get('數', []) if n['怎麼跟'] == '幾個' and n['值'].isdigit() and (int(n['值']) > 1)}
    每人 = next(((int(n['位']), int(詞[n['跟']]['位']) + len(詞[n['跟']]['原字'])) for n in 分.get('數', []) if n['值'] == 'each' and n['跟'] in 詞 and (詞[n['跟']]['原字'] == '人')), None)
    return 段(缺, None if len(們) > 1 or 每 else 詞[一個]['原字'] if 一個 else '', {詞[r['誰']]['原字'] for r in 角 if r['角色'] == '到' and r['誰'] in 詞 and (詞[r['誰']].get('型別', '人') == '人')}, {d['原形'] for d in 分.get('動', [])}, 類 == {'有'} and (not any((r['角色'] == '剩' for r in 角))), 是人, not any((k in 分 for k in ('沒讀', '疑'))) and all((g['誰'] in 詞 and g['誰'] not in 代們 for g in 分.get('群', []))) and bool(動) and (動 <= 有主 | {h for h in 動 if not any((r['號'] == h for r in 主)) and 做的(h)}), not 每, 代.get(一個) if not 每 else None, [v for k, v in 代.items() if k not in 們], {w['原字'] for w in 分.get('詞', []) if w['型別'] == '人' and w['單複'] != '多'}, {w['原字'] for w in 分.get('詞', []) if w['型別'] in ('人', '一群人') and (w['單複'] == '多' or w['號'] in 好幾)}, 每人, *_說的東西(行們, 詞), 哪個容器(行們, 詞), [(w['原字'], int(w['位'])) for w in 分.get('詞', []) if w['型別'] == '人' and _只有稱呼(w['原字']) and (not any((r['號'] == w['號'] and r['角色'] == '屬' for r in 角)))], _自己變了幾倍(分, 角), *_比的是誰的(角, 詞), *_光說量詞(行們, 分, 角, 詞), 缺 and (not any((k in 分 for k in ('沒讀', '疑')))) and any((n['值'].isdigit() or n['值'] == 'x' for n in 分.get('數', []))) and all((g['誰'] in 詞 and g['誰'] not in 代們 for g in 分.get('群', []))) and all((any((r['號'] == h and (r['角色'] == '主' and r['誰'] != '空' or r['角色'] == '受') for r in 角)) for h in 動)), [v for k, v in 代.items() if any((r['誰'] == k and r['角色'] in ('到', '從') and any((q['號'] == r['號'] and q['角色'] == '主' and (詞.get(q['誰'], {}).get('型別') == '人') for q in 角)) for r in 角))], _裝的寫前面(分, 角, 詞), _幾個人一起(分, 主, 詞), *_說哪天(分, 角, 詞), _問有幾個(行們, 分, 角, 詞), bool(類 - {'有', '是', '不明', '移動', '放'}), _裡面的幾個(分, 角, 詞), *_每一份幾個(分, 角, 詞), _一個可以裝(分, 角, 詞), next(((int(d['位']), int(d['位']) + len(d['原字']), int(n['位']) + len(n['原字']) == int(d['位'])) for n in 分.get('數', []) if n['值'] == 'x' and n['怎麼跟'] == '幾個' and ((d := 詞.get(n['跟'], {})).get('原字') == '人') and (not any((r['角色'] in ('主', '受') and 詞.get(r['誰'], {}).get('型別') == '人' and (r['誰'] != n['跟']) for r in 角)))), ()), any((r['角色'] == '剩' for r in 角)), _用掉幾個(行們, 分, 角, 詞) if 是人 else (), bool(類 & {'有', '做出', '用錢換進來', '拿到'}), _那種有幾個(行們, 分, 角, 詞), _班上的人(行們, 分, 角, 詞), next((詞[r['誰']]['原字'] + 後['原字'] for r in 主 if r['依據'] == '在那裡' and r['誰'] in 詞 for 後 in 語.取欄(行們, '字') if int(後['位']) == int(詞[r['誰']]['位']) + len(詞[r['誰']]['原字']) and '方位' in 後['級']), ''), _的有幾個(行們, 分, 角, 詞), _有幾層(分, 角, 詞), 詞[一個].get('型別', '') if 一個 else '', _煮了幾個(行們, 分, 角, 詞), 只說價, tuple(sorted({(int(詞[x['誰']]['位']), 詞[x['誰']]['原字']) for x in 角 if x['角色'] == '時' and x['誰'] in 詞 and (詞[x['誰']]['原字'] != '天')})), any((d['為什麼'] == '幾倍說的是哪一樣，沒寫' for d in 分.get('疑', []))) and any((r['角色'] == '比' and r['誰'] in 詞 and (詞[r['誰']].get('型別') == '人') for r in 角)), _問有幾個(行們, 分, 角, 詞, 表們()['前面那些裡的']), {_連樣子(行們, 詞[n['跟']])[1] for n in 分.get('數', []) if n['怎麼跟'] == '合起來' and n['跟'] in 詞}, _好幾個(行們, 分, 詞), _各省了誰(行們, 分, 角, 詞), '放' in 類, _問放了幾個(行們, 分, 角), _問其中一個(行們, 分, 角, 詞), _一份有多少(分, 角, 詞), _大家(分, 角), _剩什麼(行們, 分, 角), any((r['角色'] == '量' and r['誰'].startswith('度量') for r in 角)))

def _大家(分, 角) -> tuple:
    們 = [w for w in 分.get('代', []) if w['線索'] == '多' and any((r['角色'] == '主' and r['誰'] == w['號'] for r in 角))]
    return (int(們[0]['位']), int(們[0]['位']) + len(們[0]['原字'])) if len(們) == 1 else ()

def _剩什麼(行們, 分, 角) -> int:
    字 = {int(d['位']): d for d in 語.取欄(行們, '字') if d['位']}
    剩, 是的 = ({r['號'] for r in 角 if r['角色'] == '剩'}, {c['號'] for c in 分.get('類', []) if c['類'] == '是'})
    們 = [w for w in 分.get('代', []) if any((r['角色'] == '受' and r['誰'] == w['號'] and (r['號'] in 剩) for r in 角)) and any((r['角色'] == '受' and r['誰'] == w['號'] and (r['號'] not in 剩 | 是的) and (r['依據'] == '介詞') for r in 角)) and (not any((n['跟'] == w['號'] for n in 分.get('數', []))))]
    if len(們) != 1:
        return 0
    迄 = int(們[0]['位']) + len(們[0]['原字'])
    return 迄 if 字.get(int(們[0]['位']), {}).get('級') == '的' else 迄 + 1 if 字.get(迄, {}).get('級') == '的' else 0

def _煮了幾個(行們, 分, 角, 詞) -> tuple:
    from 基本.中文.斷 import 表
    動, 數 = (分.get('動', []), 分.get('數', []))
    if len(動) != 1 or 動[0]['原形'] not in 表['做菜的動作'].split() or 動[0]['情形'] != '發生' or (len(數) != 1) or (not 數[0]['值'].isdigit()) or (數[0]['跟'] not in 詞) or any((m['修'] in 表['又做一次'].split() for m in 語.取欄(行們, '修'))) or (not any((r['角色'] == '受' and r['誰'] == 數[0]['跟'] for r in 角))):
        return ()
    物 = 詞[數[0]['跟']]
    光 = 物.get('線索', '').startswith('量詞 ')
    量 = 物['線索'][3:] if 光 else next((m['修'] for m in 語.取欄(行們, '修') if m['號'] == 物['號'] and m['寫的'] == '量詞'), '')
    return (int(動[0]['位']), int(動[0]['位']) + len(動[0]['原字']), 量, '' if 光 else 物['原字'])

def _有幾層(分, 角, 詞) -> tuple:
    from 基本.中文.斷 import 表
    數, 類 = (分.get('數', []), [c['類'] for c in 分.get('類', [])])
    主, 受 = ([詞[r['誰']] for r in 角 if r['角色'] == 色 and r['誰'] in 詞] for 色 in ('主', '受'))
    if 類 != ['有'] or len(數) != 1 or (not 數[0]['值'].isdigit()) or (len(主) != 1) or (len(受) != 1) or (len(角) != 2) or (主[0].get('型別') not in ('家具', '容器')) or (受[0].get('線索') not in {f'量詞 {x}' for x in 表['分成幾層的量詞'].split()}) or (受[0]['號'] != 數[0]['跟']) or int(主[0]['位']):
        return ()
    return (0, int(受[0]['位']) + len(受[0]['原字']), f"{表['就是有'].split()[0]} {數[0]['原字']} {受[0]['原字']}{主[0]['原字']}")

def _的有幾個(行們, 分, 角, 詞) -> tuple:
    from 基本.中文.斷 import 表
    字們, 數 = (語.取欄(行們, '字'), 分.get('數', []))
    有 = next((d for d in reversed(分.get('動', [])) if d['原字'] in 表['就是有'].split()), None)
    if 有 is None or len(數) != 1 or (not (數[0]['值'] == 'x' or 數[0]['值'].isdigit())) or (int(數[0]['位']) < int(有['位'])) or (not any((r['號'] == 有['號'] and r['角色'] == '受' and (r['誰'] == 數[0]['跟']) for r in 角))):
        return ()
    前 = [d for d in 字們 if int(d['位']) < int(有['位'])]
    if len(前) < 2 or 前[-1]['級'] != '的' or 前[0]['原字'] in 表['還差']['前面'].split() or any((r['角色'] == '受' and 詞.get(r['誰'], {}).get('線索') == '的後面省了' for r in 角)):
        return ()
    前 = 前[1:] if 前[0]['原字'] == 表['前面那些裡的'] else 前
    前動 = [d for d in 分.get('動', []) if d is not 有 and d['原字']]
    樣 = any((r['角色'] == '樣' for r in 角)) or not 前動
    物 = 詞.get(數[0]['跟'], {})
    尾 = int(物['位']) + len(物['原字']) if 物 else 0
    幾個 = ''.join((d['原字'] for d in 字們 if int(數[0]['位']) <= int(d['位']) < 尾))
    說 = ''.join((d['原字'] for d in 前[:None if 樣 else -1]))
    return (0, 尾, 幾個 + ('' if 前動 else 表['說是的那個字']) + 說) if 尾 and 前 else ()

def _班上的人(行們, 分, 角, 詞) -> tuple:
    from 基本.中文.斷 import 表
    們 = [(詞[r['誰']], 表['那裡的人是'].get(詞[甲['誰']]['原字'])) for r in 角 for 甲 in 角 if r['號'] == 甲['號'] and r['角色'] == '受' and (甲['角色'] == '主') and (r['誰'] in 詞) and (甲['誰'] in 詞) and (詞[r['誰']]['原字'] == '人')]
    if len(們) != 1 or not 們[0][1] or (not any((n['跟'] == 們[0][0]['號'] and n['怎麼跟'] == '幾個' for n in 分.get('數', [])))):
        return ()
    人, 是 = 們[0]
    有量 = any((m['號'] == 人['號'] and m['寫的'] == '量詞' for m in 語.取欄(行們, '修')))
    return (int(人['位']), int(人['位']) + len(人['原字']), ('' if 有量 else 表['一個人的量詞'].split()[0]) + 是)

def _那種有幾個(行們, 分, 角, 詞) -> tuple:
    from 基本.中文.斷 import 表
    動, 數 = (分.get('動', []), 分.get('數', []))
    if len(動) != 1 or len(數) != 1 or 數[0]['怎麼跟'] != '幾個' or (not (數[0]['值'].isdigit() or 數[0]['值'] == 'x')) or ([c['類'] for c in 分.get('類', [])] != ['有']) or any((k in 分 for k in ('沒讀', '疑'))):
        return ()
    主, 受 = ([詞[r['誰']] for r in 角 if r['角色'] == 色 and r['誰'] in 詞] for 色 in ('主', '受'))
    if len(主) != 1 or len(受) != 1 or len(角) != 2 or (受[0]['號'] != 數[0]['跟']) or (受[0].get('線索') not in {f'量詞 {x}' for x in 表['一個人的量詞'].split()} and 受[0]['原字'] != '人'):
        return ()
    個 = 表['一個人的量詞'].split()[0]
    話 = f"{動[0]['原字']}{數[0]['原字']}{個}{主[0]['原字']}" if 數[0]['值'] == 'x' else f" {數[0]['原字']} {個}{表['說是的那個字']}{主[0]['原字']}"
    中 = 表['前面那些裡的']
    頭 = 0 if any((m['修'] == 中 and m['位'] == '0' for m in 語.取欄(行們, '修'))) else int(主[0]['位'])
    return (頭, int(受[0]['位']) + len(受[0]['原字']), 話, 主[0]['原字'])

def _用掉幾個(行們, 分, 角, 詞) -> tuple:
    用 = {c['號'] for c in 分.get('類', []) if c['類'] == '用掉'}
    數 = [n for n in 分.get('數', []) if n['值'].isdigit() and n['怎麼跟'] == '幾個' and (n['跟'] in 詞)]
    if len(分.get('動', [])) != 1 or len(分.get('數', [])) != 1 or len(數) != 1 or (not any((r['號'] in 用 and r['角色'] == '受' and (r['誰'] == 數[0]['跟']) for r in 角))):
        return ()
    物 = 詞[數[0]['跟']]
    量 = 物['線索'][3:] if 物.get('線索', '').startswith('量詞 ') else next((m['修'] for m in 語.取欄(行們, '修') if m['號'] == 物['號'] and m['寫的'] == '量詞'), '')
    return (int(數[0]['位']), int(物['位']) + len(物['原字']), 量, '' if 物.get('線索', '').startswith('量詞 ') else 物['原字'], 數[0]['原字']) if 量 else ()

def _幾個人一起(分, 主, 詞) -> tuple:
    from 常識 import 中文數
    做的 = {r['誰'] for r in 主}
    for n in 分.get('數', []):
        w = 詞.get(n['跟'], {})
        if n['怎麼跟'] == '幾個' and n['值'].isdigit() and (n['跟'] in 做的) and (w.get('原字') == '人' or (w.get('型別') in ('人', '一群人') and w.get('單複') == '多')):
            return (int(n['位']), int(w['位']) + len(w['原字']), int(n['值']), '')
    for w in 詞.values():
        值 = 中文數.值(w['原字'][:1]) if w.get('型別') == '一群人' and w['號'] in 做的 and (len(w['原字']) > 1) else None
        if 值 and 值.isdigit():
            return (int(w['位']), int(w['位']) + len(w['原字']), int(值), w['原字'][1:])
    return ()

def 切成幾片(行們, 句: str) -> str:
    from 基本.中文.斷 import 表
    詞 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(行們, 種)}
    數 = {}
    for n in 語.取欄(行們, '數'):
        數.setdefault(n['跟'], []).append(n['值'])
    們 = [r for r in 語.取欄(行們, '角') if r['角色'] == '帶' and r['寫的'] == '變成幾份' and (r['號'] in 詞) and (r['誰'] in 詞)]
    if len(們) != 1 or 句[-1:] in '？?' or any((語.種類(x) in ('疑', '沒讀') for x in 行們)) or (數.get(們[0]['號'], ['1']) != ['1']) or (len((幾 := 數.get(們[0]['誰'], []))) != 1) or (not 幾[0].isdigit()) or (sum(map(len, 數.values())) > 2) or (len(語.取欄(行們, '動')) != 1):
        return ''
    return f"{表['就是有'].split()[0]} {幾[0]} {詞[們[0]['誰']]['原字']}{詞[們[0]['號']]['原字']}{句[-1]}"

def 裝到底(行們) -> bool:
    from 基本.中文.斷 import 表
    規 = 表['裝到底']
    動, 字 = (語.取欄(行們, '動'), {d['原字'] for d in 語.取欄(行們, '字')})
    新的 = [d for d in 語.取欄(行們, '詞') if d['型別'] not in ('容器', '時間') and d['原字'] not in 規['字'].split()]
    return bool(動) and {d['原形'] for d in 動} <= {*規['動作'].split()} and (not 新的) and all((n['值'] == '1' for n in 語.取欄(行們, '數'))) and bool(字 & {*規['字'].split()} or any((m['修'] in 規['字'].split() for m in 語.取欄(行們, '修'))))

def 每幾個一份(行們) -> bool:
    份 = {r['號'] for r in 語.取欄(行們, '角') if (r['角色'], r['寫的']) == ('處', '變成幾份')}
    each = {n['跟'] for n in 語.取欄(行們, '數') if n['值'] == 'each'}
    return any((r['號'] in 份 and r['誰'] in each for r in 語.取欄(行們, '角')))

def 問多長(行們) -> bool:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    return any((n['值'] == 'x' and 詞.get(n['跟'], {}).get('型別') == '度量' for n in 語.取欄(行們, '數')))

def 給幾個人(行們) -> bool:
    角, 動 = (語.取欄(行們, '角'), 語.取欄(行們, '動'))
    到 = {r['誰'] for r in 角 if r['角色'] == '到'}
    return len(動) == 1 and (not any((r['角色'] == '受' for r in 角))) and ({c['類'] for c in 語.取欄(行們, '類')} <= {'交出去', '做'}) and ([n['跟'] in 到 and n['值'].isdigit() and n['跟'].startswith('人') for n in 語.取欄(行們, '數')] == [True]) and (not any((m['修'] in 均分的字() for m in 語.取欄(行們, '修'))))

def 每人幾個(行們, 段: str) -> str:
    from 基本.中文.斷 import 表
    詞 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(行們, 種)}
    數 = {n['值']: n for n in 語.取欄(行們, '數')}
    幾 = next((n for v, n in 數.items() if v.isdigit()), None)
    if len(數) != 2 or 'each' not in 數 or 幾 is None or (詞.get(數['each']['跟'], {}).get('型別') != '人') or any((語.種類(x) in ('疑', '沒讀') for x in 行們)) or {c['類'] for c in 語.取欄(行們, '類')} - {'有', '拿到'} or int(數['each']['位']):
        return ''
    return 表['每字'] + '人 ' + 段[int(幾['位']):]

def _平分給誰(句: str, 行們, 詞, 問行們) -> str:
    from 基本.中文.斷 import 表
    動, 角 = (語.取欄(行們, '動'), 語.取欄(行們, '角'))
    每人 = any((n['值'] == 'each' and n['跟'].startswith('人') for n in 語.取欄(問行們, '數'))) and any((n['值'] == 'x' for n in 語.取欄(問行們, '數')))
    if not 每人 or len(動) != 1 or 動[0]['原形'] not in 表['分開的動作'].split() or (動[0]['情形'] == '沒做') or any((r['角色'] == '處' for r in 角)):
        return ''
    給, 主 = ([r['誰'] for r in 角 if r['角色'] == 色 and r['誰'] in 詞 and (詞[r['誰']].get('型別') == '人')] for 色 in ('到', '主'))
    均 = any((m['號'] == 動[0]['號'] and m['修'] in {*均分的字(), *表['平均的小字'].split()} for m in 語.取欄(行們, '修')))
    數 = {n['跟']: n['值'] for n in 語.取欄(行們, '數')}
    人們 = 給 or (主 if 均 else [])
    起, 迄 = (min((int(詞[h]['位']) for h in 人們)), max((int(詞[h]['位']) + len(詞[h]['原字']) for h in 人們))) if 人們 else (0, 0)
    分 = int(動[0]['位'])
    if len(給) == 1 and 數.get(給[0], '').isdigit() and (not 均):
        問的 = next((d['原字'] for n in 語.取欄(問行們, '數') if n['值'] == 'x' for d in 語.取欄(問行們, '詞') if d['號'] == n['跟']), '')
        省了 = 問的 and (not any((r['角色'] == '受' for r in 角)))
        return 句[:分] + (表['說的就是那些'] + 問的 if 省了 else '') + 表['分得一樣多'] + 句[分:]
    if len(人們) > 1 and (not {*人們} & {*數}) and (給 and 起 > 分 or (not 給 and 起 == 0)):
        給幾個 = f"給 {len(人們)} {表['一個人的量詞'].split()[0]}人"
        return 句[:起] + 給幾個[1:] + 句[迄:] if 給 else 表['分得一樣多'] + 動[0]['原字'] + 給幾個 + 句[-1]
    return ''

def 平均分(句: str, 行們, 問行們) -> str:
    詞 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(行們, 種)}
    if (換 := _平分給誰(句, 行們, 詞, 問行們)):
        return 換
    份 = [(r['號'], 詞[r['誰']]['原字']) for r in 語.取欄(行們, '角') if r['角色'] == '處' and r['寫的'] == '變成幾份' and (r['誰'] in 詞) and any((n['跟'] == r['誰'] and n['值'].isdigit() and (int(n['值']) > 1) for n in 語.取欄(行們, '數')))]
    問詞 = {d['號']: d['原字'] for 種 in ('詞', '代') for d in 語.取欄(問行們, 種)}
    每 = {問詞.get(n['跟']) for n in 語.取欄(問行們, '數') if n['值'] == 'each'}
    if len(份) != 1 or 份[0][1] not in 每 or (not any((n['值'] == 'x' for n in 語.取欄(問行們, '數')))) or any((m['號'] == 份[0][0] and m['修'] in 均分的字() for m in 語.取欄(行們, '修'))):
        return 句
    from 基本.中文.斷 import 表
    動 = next((d for d in 語.取欄(行們, '動') if d['號'] == 份[0][0]))
    return 句[:int(動['位'])] + 表['分得一樣多'] + 句[int(動['位']):] if 動['原形'] in 表['分開的動作'].split() else 句

def 相差多少(前們: list, 問: str) -> str:
    from 接基本行 import 基本行
    from 基本.中文.斷 import 表
    from 是誰的 import 是一種
    行 = 基本行(問)
    角, 數 = (語.取欄(行, '角'), [n for n in 語.取欄(行, '數') if n['值'] == 'x'])
    詞 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(行, 種)}
    誰們 = [_連樣子(行, 詞[r['誰']])[1] for r in 角 if r['角色'] == '主' and r['誰'] in 詞]
    if not any((r['角色'] == '樣' and r['依據'] in 表['相差'].split() for r in 角)) or len(數) != 1 or len({*誰們}) != 2 or (數[0]['跟'] not in 詞):
        return 問
    物 = 詞[數[0]['跟']]
    量 = next((m['修'] for m in 語.取欄(行, '修') if m['號'] == 物['號'] and m['寫的'] == '量詞'), '')
    有, 做的 = ({}, set())
    for s in 前們:
        行 = 基本行(s)
        詞2 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(行, 種)}
        主 = [詞2[r['誰']]['原字'] for r in 語.取欄(行, '角') if r['角色'] == '主' and r['誰'] in 詞2]
        們 = [n for n in 語.取欄(行, '數') if n['值'].isdigit() and (那 := 詞2.get(n['跟'], {}).get('原字')) and (那 == 物['原字'] or 是一種(那, 物['原字']) or (量 and 詞2[n['跟']].get('線索') == f'量詞 {量}'))]
        兩種 = [(名, int(n['值'])) for n in 語.取欄(行, '數') if n['值'].isdigit() and n['跟'] in 詞2 and ((名 := _連樣子(行, 詞2[n['跟']])[1]) in 誰們)]
        if len(兩種) == 2 and {k for k, _ in 兩種} == {*誰們} and (not 有):
            有, 做的 = ({k: [v] for k, v in 兩種}, {('有', '有')})
            continue
        if len(主) == 1 and 主[0] in 誰們 and (len(們) == 1):
            有.setdefault(主[0], []).append(int(們[0]['值']))
            做的 |= {(d['原形'], next((c['類'] for c in 語.取欄(行, '類') if c['號'] == d['號']), '')) for d in 語.取欄(行, '動')}
        elif {*主} & {*誰們}:
            return 問
    if {*有} != {*誰們} or any((len(v) != 1 for v in 有.values())):
        return 問
    大, 小 = sorted(誰們, key=lambda x: -有[x][0])
    if len(做的) != 1:
        return 問
    做, 做類 = 做的.pop()
    多, 做 = (表['差多少的樣子']['別的'], 做) if 做類 not in ('有', '是', '') else (表['差多少的樣子'].get(物['原字'], 表['差多少的樣子']['別的']), '')
    兩樣 = all((是一種(x, 物['原字']) for x in 誰們)) and 量
    return f"{大}{表['介詞']['比'].split()[0]}{小}{多}{做}{數[0]['原字']}{量}{('' if 兩樣 else 物['原字'])}？"

def 生的() -> list:
    from 基本.中文.斷 import 表
    return 表['煮以前就叫這個'].split()

def 用掉() -> str:
    from 基本.中文.斷 import 表
    return 表['沒做的有幾個']['用掉']

def 放進的() -> set:
    from 基本.中文.斷 import 表
    return {*表['放進的動作'].split()}

def 從那堆拿() -> set:
    from 基本.中文.斷 import 表
    return set(表['從那堆拿的動作'].split())

def 那裡面() -> str:
    from 基本.中文.斷 import 表
    return 表['一群裡面'].split()[0]

def 說分法(行們) -> bool:
    return any(((r['角色'], r['寫的']) == ('處', '變成幾份') for r in 語.取欄(行們, '角'))) or (any((r['角色'] == '到' for r in 語.取欄(行們, '角'))) and any((r['角色'] == '受' for r in 語.取欄(行們, '角'))) and any((m['修'] in 均分的字() for m in 語.取欄(行們, '修'))))

class 說到誰:

    def __init__(我):
        我.現在, 我.前, 我.說過自己, 我.說過, 我.有人, 我.連著, 我.人, 我.代指, 我.群, 我.東西, 我.那群, 我.量, 我.容器, 我.在說人, 我.量物, 我.日子, 我.換掉, 我.做過, 我.裝著, 我.沒主的 = ('', None, set(), set(), False, False, set(), {}, set(), '', '', '', {}, False, {}, set(), [], {}, {}, False)
        我.問的東西: dict = {}
        我.問多長 = False
        我.說過的行: list = []
        我.問的份 = ''
        我.問幾份 = ''
        我.分的東西: set = set()
        我.分好的份 = ''
        我.要找錢 = False
        我.份好了 = False
        我.量的 = ''
        我.那裡 = ''
        我.地方 = ''
        我.放進那裡 = ''
        我.箱裝: set = set()
        我.又放過: bool = False
        我.數過份: set = set()
        我.好幾過: set = set()
        我.好幾: tuple = ()
        我.合的: set = set()
        我.本來有: set = set()
        我.別人給過 = False
        我.時們: set = set()
        我.那堆: set = set()
        我.動手過: set = set()
        我.有過: set = set()

    def 補(我, 這, 問: bool=False) -> str:
        if 這.缺 and 這.缺東西 is not None:
            if 我.那群:
                return 我.那群
            if len(我.說過自己 - 這.收) > 1:
                return ''
        if 這.缺 and 這.剩的 and 我.分好的份 and (我.分好的份 == 我.現在):
            return ''
        if 這.缺 and 這.剩的 and (len(我.那堆) == 1) and (我.現在 not in 我.有過) and (not any((我.現在 in x for x in 我.那堆))):
            return next(iter(我.那堆))
        if 這.缺 and 這.只說有 and (not 問) and 我.放進那裡:
            return 我.放進那裡
        if 這.缺 and 這.只說有 and (not 我.有人) and (not 問) and 我.那裡 and (我.說過 == {我.現在}):
            return 我.那裡
        if not 這.缺 or not 我.現在 or (這.只說有 and (not 我.有人)):
            return ''
        if 問 and 這.光量 and 這.動 & {*買的字()} and (not 我.人):
            return ''
        if 問 and 這.剩的 and 我.份好了 and (not 我.在說人):
            return ''
        if 問:
            if 這.做事 and len(我.人) == 1 and (我.人 <= 我.說過):
                return next(iter(我.人))
            if 我.沒主的 and 這.剩的:
                return ''
            收的 = 我.說過自己 & (我.前.收 if 我.前 else set())
            if len((做 := 我.做過.get(next(iter(這.動 - {'有'}), ''), ()))) == 1 and (not 這.動 - {'有'} - {*我.做過}):
                return next(iter(做))
            return 我.現在 if 我.說過 == {我.現在} else next(iter(收的)) if 我.說過自己 == 收的 and len(收的) == 1 else ''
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

    def 簡稱的店(我, 這) -> tuple:
        if not 這.誰 or 這.是人 or (not 這.那裡) or (len(我.那堆) != 1) or 我.別人給過 or (這.誰 in 我.說過) or (這.型 not in ('地方', '容器', '家具')):
            return ()
        return (0, len(這.那裡), next(iter(我.那堆)))

    def 就是那幾天(我, 們: set) -> bool:
        from 基本.中文.斷 import 表
        一天, 裡 = (set(表['說是哪一天'][k].split()) for k in ('這一天', '一天裡的時候'))
        return len(我.時們) > 1 and '' not in 我.時們 and (們 == 我.時們 or (們 <= 一天 and 我.時們 <= 裡))

    def 每人是(我, 這) -> str:
        return next(iter(我.群)) if 這.每人 and (not 這.群) and (len(我.群) == 1) else ''

    def 放回們(我, 問: bool=False) -> tuple:
        from 常識.兩半 import 另一種
        return (lambda 這: 這.每個 and 我.東西 and (這.每個[0] == 我.量) and (這.每個[1], 這.每個[1], 我.東西), lambda 這: not 問 and 我.每一個的(這), lambda 這: 問 and 這.問放了 and (not 我.又放過) and (not 我.在說人) and (*這.問放了, 表們()['就是有'].split()[0]), lambda 這: not 問 and 這.光說的 and (len(我.箱裝) == 1) and (我.量物.get(這.光說的[0]) == 我.箱裝) and (這.光說的[1], 這.光說的[1], next(iter(我.箱裝))), lambda 這: 問 and 這.問一個 and 我.說過好幾個(這.問一個[2]) and (*這.問一個[:2], 表們()['每'].split()[0]), lambda 這: 這.一份多少 and 這.一份多少[2] in 我.數過份 and (*這.一份多少[:2], 表們()['每'].split()[0]), lambda 這: 這.說一般的, lambda 這: 這.裝的, 我.哪一位, lambda 這: 這.幾倍缺主 and 我.在說人 and 我.現在 and 我.東西 and (0, 0, 我.現在 + '的' + 我.東西), lambda 這: 這.自己變 and 這.缺 and 我.東西 and (0, 0, (我.現在 and 我.現在 + '的') + 我.東西), lambda 這: 這.比缺主 is not None and 我.前 and 我.前.比的主 and (這.比缺主, 這.比缺主, 我.前.比的主 + '的'), lambda 這: (誰 := 我.補(這, 問)) and (0, 0, 誰), lambda 這: (誰 := 我.指(這)) and (這.代[1], 這.代[1] + len(這.代[0]), 誰), lambda 這: next(((代[1], 代[1] + len(代[0]), 誰) for 代 in 這.收代 if (誰 := 我.指(這, 代))), ()), lambda 這: (群 := 我.每人是(這)) and (*這.每人, '每個' + 群), lambda 這: 這.的有幾個 and (我.群 or 我.量物) and (*這.的有幾個[:2], ('' if 問 else 我.其中()) + 這.的有幾個[2]), lambda 這: not 問 and 這.有幾層, lambda 這: not 問 and 這.煮掉 and (len((們 := 我.量物.get(這.煮掉[2], ()))) == 1) and (這.煮掉[3] in ('', *們)) and (們 <= {*生的()} & 我.本來有) and (*這.煮掉[:2], 用掉()), lambda 這: 這.班上的人, lambda 這: 這.那種有 and len(我.群) == 1 and 另一種(這.那種有[3], next(iter(我.群))) and (*這.那種有[:2], 這.那種有[2] if 問 else 我.其中() + 這.那種有[2]), lambda 這: not 問 and 這.裡面的 and (not 這.裡面的[1]) and (len(我.量物.get(這.裡面的[0], ())) == 1) and (0, 0, 我.其中()), lambda 這: 問 and 這.幾個人 and (not 我.人) and (len(我.群) == 1) and ('人' not in 我.群) and (*這.幾個人[:2], (這.幾個人[2] and next((量 for 量, 們 in 我.量物.items() if 們 == 我.群), '')) + next(iter(我.群))), lambda 這: 這.其中那種 and any((這.其中那種[2].endswith(x) for x in 我.合的)) and 這.其中那種, lambda 這: (問 or not 這.是人 or (not any((_是一種(這.有幾個, g) for g in 我.群)))) and 這.有幾個, lambda 這: 問 and 這.幾天 and ('' not in 我.日子) and (len(我.日子) == 這.幾天[2] > 1) and (*這.幾天[:2], ''), lambda 這: 問 and 這.時們 and 我.就是那幾天({字 for _, 字 in 這.時們}) and (這.時們[0][0], 這.時們[-1][0] + len(這.時們[-1][1]), ''), lambda 這: 這.每底 and len((們 := {x for x in 我.裝著.get(這.每底[0], ()) if not 這.每底[1] or _數得了(這.每底[1], x)})) == 1 and (這.每底[2], 這.每底[2], next(iter(們))), lambda 這: 這.光說的 and len((們 := {x for 裡 in 我.裝著.values() for x in 裡 if _數得了(這.光說的[0], x)})) == 1 and (我.量物.get(這.光說的[0], 們) <= 們) and (not 們 & 這.光說的[2]) and (這.光說的[1], 這.光說的[1], next(iter(們))), lambda 這: not 問 and 這.用掉的 and (len(我.有過 - {''}) == 1) and (這.誰 not in 我.有過) and (len((們 := 我.量物.get(這.用掉的[2], ()))) == 1) and (這.用掉的[3] in ('', *們)) and ('' not in 們) and (這.用掉的[0], 這.用掉的[1], 我.其中() + f' {這.用掉的[4]} {這.用掉的[2]}' + next(iter(們))), lambda 這: not 問 and 這.大家 and (not 我.人) and (not 我.群) and (*這.大家, 表們()['前面沒說過的他們']), lambda 這: 這.剩什麼 and 我.東西 and ({名 for 們 in 我.量物.values() for 名 in 們} == {我.東西}) and (這.剩什麼, 這.剩什麼, 我.東西), lambda 這: 這.幾人 and len((們 := ({x for x in 我.說過自己 if x.endswith(這.幾人[3])} if 這.幾人[3] else 我.人))) == 這.幾人[2] > 1 and (們 <= 我.說過自己) and (*這.幾人[:2], '和'.join(sorted(們))), lambda 這: 問 and 這.光量 and 這.動 & {*買的字()} and (not 我.人) and (這.光量[0] not in 我.量物) and 我.現在 and (not 我.在說人) and (這.光量[1], 這.光量[1], 我.現在), lambda 這: 這.光量 and len((們 := 我.量物.get(這.光量[0], ()))) == 1 and ('' not in 們) and (not 們 & 這.光量[2]) and (這.光量[1], 這.光量[1], next(iter(們))), lambda 這: 這.光說的 and 這.是人 and 我.前 and 我.前.是人 and (這.誰 != 我.前.誰) and (這.動 == 我.前.動) and (len(這.動) == 1) and (len((們 := 我.量物.get(這.光說的[0], ()))) == 1) and ('' not in 們) and (not 們 & 這.光說的[2]) and (這.光說的[1], 這.光說的[1], next(iter(們))), lambda 這: not 問 and 這.光說的 and ((我.分好的份 or 我.問的份) not in ('', 這.光說的[0])) and (len((們 := (我.問的東西.get(這.光說的[0]) or 我.分的東西))) == 1) and ('' not in 們) and (這.光說的[1], 這.光說的[1], next(iter(們))), lambda 這: not 問 and 這.光說的 and (這.光說的[0] not in 我.量物) and (not 我.量物) and (not 我.東西) and (not 我.本來有) and (not 我.裝著) and (len((們 := 我.問的東西.get(這.光說的[0], ()))) == 1) and ('' not in 們) and (not 們 & 這.光說的[2]) and (這.光說的[1], 這.光說的[1], next(iter(們))), lambda 這: 這.缺東西 is not None and 我.東西 and (這.缺東西, 這.缺東西, '把那些' + 我.東西), lambda 這: not 問 and 這.缺東西 is not None and (not 我.東西) and 我.量的 and (我.量的 == 我.現在) and (這.缺東西, 這.缺東西, 表們()['介詞']['受'].split()[0] + 我.現在), lambda 這: 這.剩的 and 我.簡稱的店(這), lambda 這: (全 := 我.全名(這)) and (*全[1:], 全[0]))

    def 說過好幾個(我, 名: str) -> bool:
        from 概念.中文補格 import 短名
        return any((名 == 過 or 短名(過) == 名 for 過 in 我.好幾過))

    def 每一個的(我, 這) -> tuple:
        from 概念.中文補格 import 短名
        if not 這.各省 or len(我.好幾) != 1:
            return ()
        (起, 迄, 名, 物, 類), (量, 全, 型) = (這.各省, 我.好幾[0])
        裝得了 = 型 in _放得了東西
        if 物 == 全 or (名 == '裡' and (not 裝得了)) or (迄 and (not (裝得了 and 短名(全).endswith(短名(名))))) or (類 == '放' and (not 裝得了) and (型 != '人')) or (類 not in ('有', '是', '放') and 型 != '人'):
            return ()
        return (起, 迄, 表們()['每'].split()[0] + 量 + 全)

    @staticmethod
    def 其中() -> str:
        from 基本.中文.斷 import 表
        return 表['前面那些裡的']

    def 說(我, 這) -> None:
        for 形, 全, *_ in 這.容器:
            我.容器.setdefault(形, set()).add(全)
        我.本來有 |= {名 for _, 名 in 這.數的} if 這.只說有 or 這.那裡 else set()
        for 量, 名 in 這.數的:
            我.量物.setdefault(量, set()).add(名)
        我.日子 |= {這.哪天} - {None}
        我.時們 |= {字 for _, 字 in 這.時們} or {''} if 這.光量 or 這.數的 or 這.量 or 這.用掉的 else set()
        我.別人給過 |= bool(這.收) and 這.誰 not in 我.那堆
        我.那堆 |= {這.那裡 or 這.誰 + (那裡面() if 這.型 in ('家具', '容器') else '')} if 這.誰 and (not 這.剩的) and (not 這.人 - {這.誰}) and (這.那裡 or (這.得到 and (not 這.動 & 從那堆拿()) and (這.量 or 這.數的))) else set()
        我.有過 |= ({這.誰} if 這.得到 and 這.是人 and (not (這.動 & 從那堆拿() and 我.那堆 and (not 我.人 & 我.那堆))) else set()) | 這.收
        我.沒主的 |= 這.缺 and 這.只說有 and (這.量 != '') and (not 我.現在)
        for 底, 物 in 這.裝著:
            我.裝著.setdefault(底, set()).add(物)
        if 這.誰 and 這.是人:
            for 動 in 這.動 - {'有'}:
                我.做過.setdefault(動, set()).add(這.誰)
        我.量的 = 這.誰 if 這.量多長 and 這.誰 and (not 這.是人) else 我.量的
        我.動手過 |= {這.誰} if 這.誰 and 這.做事 and (not 這.那裡) else set()
        我.群 |= 這.群
        我.合的 |= 這.合的
        我.又放過 |= 這.放了
        我.那堆 |= {這.那裡} if 這.那裡 and (not 這.誰) and (not 這.人) and 這.好幾 and any((型 in _放得了東西 for *_, 型 in 這.好幾)) else set()
        我.箱裝 |= {名 for _, 名, 型 in 這.好幾 if 型 not in _放得了東西} if 這.好幾 and any((型 in _放得了東西 for *_, 型 in 這.好幾)) else set()
        我.好幾過 |= {名 for _, 名, _ in 這.好幾 or ()}
        我.好幾 = 我.好幾 if 這.好幾 is None else 這.好幾
        if not 這.缺:
            我.那群 = next(iter(這.群)) if 這.誰 is None and len(這.群) == 1 and (not 這.自己) else ''
        新 = {代[0]: 誰 for 代 in 這.給代 if 代[2] and (誰 := 我.指(這, 代))}
        我.代指 = {**{k: v for k, v in 我.代指.items() if not 這.誰 or v == 這.誰}, **新}
        我.人 |= 這.人
        這 = 這._replace(收={我.代指.get(x, x) for x in 這.收})
        我.放進那裡 = 我.放進那裡 or 我.地方 if 這.動 & 放進的() and (我.放進那裡 or (我.說過 == {我.現在} and (not 我.在說人))) else ''
        if 這.誰 is None:
            if 這.自己:
                我.現在, 我.連著 = ('', False)
                我.說過 |= {''}
        elif 這.誰 and (not 這.自己變) and (這.誰 not in 我.裝著) and (not (這.只說價 and 我.現在 and 我.在說人)):
            我.連著 = not 這.收 or (我.連著 and 我.現在 == 這.誰)
            我.現在, 我.在說人 = (這.誰, 這.是人)
            我.那裡 = 這.那裡 or (這.誰 + 那裡面() if 這.型 in ('家具', '容器') else '')
            我.地方 = 我.那裡 or (這.誰 if 這.型 == '地方' else '')
            我.說過 |= {這.誰}
            我.有人 |= 這.是人
            if not 這.收:
                我.說過自己 |= {這.誰}
        我.前 = 這

def 有東西的地方(行們) -> list:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    return [詞[r['誰']]['原字'] for r in 語.取欄(行們, '角') if r['依據'] == '在那裡' and r['誰'] in 詞 and (詞[r['誰']]['型別'] in ('容器', '地方', '家具', '車'))]

def 買的字() -> list:
    from 基本.中文.斷 import 表
    return 表['動作']['用錢換進來'].split()

def 有找錢(行們) -> bool:
    from 基本.中文.斷 import 表
    return any((d['原形'] == 表['找錢'] for d in 語.取欄(行們, '動')))

def 付了多少去買(段: str, 行們, 記) -> list:
    from 基本.中文.斷 import 表
    規 = 表['拿錢去付']
    詞, 角, 類 = ({d['號']: d for d in 語.取欄(行們, '詞')}, 語.取欄(行們, '角'), {c['號']: c['類'] for c in 語.取欄(行們, '類')})
    動 = sorted(語.取欄(行們, '動'), key=lambda d: int(d['位']))
    數 = {n['跟']: n for n in 語.取欄(行們, '數') if n['值'].isdigit()}
    if not 動 or any((n['值'] == 'x' for n in 語.取欄(行們, '數'))):
        return [段]
    尾 = 動[-1]
    買 = 類.get(尾['號']) == '用錢換進來'
    價們 = [r for r in 角 if r['角色'] == '價' and r['誰'] in 數 and r['誰'].startswith('錢')]
    付 = [r['誰'] for r in 價們 if r['號'] == 尾['號'] and r['依據'] == '介詞'] if 買 else []
    if not 付 and len(動) > 1 and (動[0]['原形'] in 規['拿'].split()) and (買 or 尾['原形'] in 規['付帳'].split()):
        付 = [h for h, n in 數.items() if h.startswith('錢') and int(動[0]['位']) < int(n['位']) < int(尾['位'])]
    主 = {r['誰'] for r in 角 if r['角色'] == '主' and r['誰'] in 詞 and (詞[r['誰']]['型別'] == '人')}
    if len(付) != 1 or len(主) > 1 or (買 and (not 記.要找錢) and all((r['誰'] == 付[0] for r in 價們))):
        return [段]
    張們 = [r['誰'] for r in 角 if r['號'] == 付[0] and r['角色'] == '每']
    if 張們 and (not 買 or any((n['跟'] in 張們 and n['值'] != '1' for n in 語.取欄(行們, '數')))):
        return [段]
    名, 錢 = (詞[next(iter(主))]['原字'] if 主 else '', 數[付[0]])
    記.換掉 += [(f"{一['原字']}{代['原字']}", '') for r in 角 if r['號'] == 付[0] and r['角色'] == '每' for 代 in 語.取欄(行們, '代') if 代['號'] == r['誰'] for 一 in 語.取欄(行們, '數') if 一['跟'] == 代['號'] and 一['值'] == '1']
    return [f"{名}{規['寫成']} {錢['原字']} {詞[付[0]]['原字']}", *([f"{名}{段[int(尾['位']):]}"] if 買 else [])]

def 買幾個要多少(問: str, 行們) -> str:
    詞, 角 = ({d['號']: d for d in 語.取欄(行們, '詞')}, 語.取欄(行們, '角'))
    類 = {c['號']: c['類'] for c in 語.取欄(行們, '類')}
    買 = [d for d in 語.取欄(行們, '動') if 類.get(d['號']) == '用錢換進來']
    數 = {n['跟']: n for n in 語.取欄(行們, '數')}
    if len(買) != 1 or len(數) != 2 or any((d['級'] == '做完' for d in 語.取欄(行們, '字'))) or any((語.種類(x) in ('疑', '沒讀') for x in 行們)):
        return 問
    物 = [r['誰'] for r in 角 if r['號'] == 買[0]['號'] and r['角色'] == '受' and 數.get(r['誰'], {}).get('值', '').isdigit()]
    錢 = [h for h, n in 數.items() if n['值'] == 'x' and 詞.get(h, {}).get('型別') == '錢']
    if len(物) != 1 or len(錢) != 1 or 物[0] not in 詞 or any((r['角色'] not in ('主', '受', '價') for r in 角)):
        return 問
    from 基本.中文.斷 import 表
    起, 迄 = (int(數[物[0]]['位']), int(詞[物[0]]['位']) + len(詞[物[0]]['原字']))
    return f"{問[起:迄]}{表['拿錢去付']['要']}{問[int(數[錢[0]]['位']):]}"

def 拿出來的那些(句: str, 行們, 前面們: list) -> str:
    詞, 角 = ({d['號']: d for d in 語.取欄(行們, '詞')}, 語.取欄(行們, '角'))
    動 = sorted(語.取欄(行們, '動'), key=lambda d: int(d['位']))
    類 = {d['號']: d['類'] for d in 語.取欄(行們, '類')}
    if 句[-1:] in '？?' or len(動) != 2 or 類.get(動[0]['號']) != '拿到' or (類.get(動[1]['號']) != '放'):
        return 句
    物 = [x['對誰'] for x in 語.取欄(行們, '連') if x['號'] == 動[0]['號'] and x['怎麼連'] == '形容']
    誰 = [詞[r['誰']]['原字'] for r in 角 if r['號'] == 動[0]['號'] and r['角色'] == '主' and (詞.get(r['誰'], {}).get('型別') == '人')]
    數 = [n for n in 語.取欄(行們, '數') if 物 and n['跟'] == 物[0] and (n['怎麼跟'] == '幾個') and n['值'].isdigit()]
    if len(物) != 1 or len(誰) != 1 or len(數) != 1 or (not any((r['號'] == 動[1]['號'] and r['角色'] == '受' and (r['誰'] == 物[0]) for r in 角))) or (not int(動[0]['位']) < int(數[0]['位']) < int(動[1]['位'])):
        return 句
    那些, 放 = (句[int(數[0]['位']):int(動[1]['位'])], 句[int(動[1]['位']):])
    從 = next((詞[r['誰']]['原字'] for r in 角 if r['角色'] == '從' and r['誰'] in 詞), '')

    def 拿過(行) -> bool:
        拿 = {c['號'] for c in 語.取欄(行, '類') if c['類'] == '拿到'}
        名 = {d['號']: d['原字'] for d in 語.取欄(行, '詞')}
        return any((r['號'] in 拿 and r['角色'] == '主' and (名.get(r['誰']) == 誰[0]) for r in 語.取欄(行, '角'))) and any((n['值'] == 數[0]['值'] for n in 語.取欄(行, '數')))
    from 基本.中文.斷 import 表
    return f"{誰[0]}{表['介詞']['受'].split()[0]} {那些}{放}" if any(map(拿過, 前面們)) else f"{誰[0]}{(表['介詞']['從'].split()[0] + 從 + 那裡面() if 從 else '')}{動[0]['原字']}{表['自己拿出來'].split()[0]} {那些}{放}"

def 從哪裡拿出來(句: str, 行們, 地方們: list, 有過: set) -> str:
    from 基本.中文.斷 import 表
    詞, 角, 動 = ({d['號']: d for d in 語.取欄(行們, '詞')}, 語.取欄(行們, '角'), 語.取欄(行們, '動'))
    拿 = [d for d in 動 if any((m['號'] == d['號'] and m['修'] in 表['自己拿出來'].split() for m in 語.取欄(行們, '修'))) and any((c['號'] == d['號'] and c['類'] == '拿到' for c in 語.取欄(行們, '類')))]
    if 句[-1:] in '？?' or len(拿) != 1 or len({*地方們}) != 1 or any((r['號'] == 拿[0]['號'] and r['角色'] in ('從', '處') for r in 角)):
        return 句
    誰 = [詞.get(r['誰'], {}) for r in 角 if r['號'] == 拿[0]['號'] and r['角色'] == '主']
    物 = [詞.get(r['誰'], {}) for r in 角 if r['號'] == 拿[0]['號'] and r['角色'] == '受']
    if len(誰) != 1 or 誰[0].get('型別') != '人' or 誰[0]['原字'] in 有過 or any((w.get('型別') == '錢' for w in 物)):
        return 句
    起 = int(拿[0]['位'])
    return f"{句[:起]}{表['介詞']['從'].split()[0]}{地方們[0]}{那裡面()}{句[起:]}"

def 接著放(句: str, 行們, 地方們: list, 問: str='') -> list:
    詞, 角 = ({d['號']: d for d in 語.取欄(行們, '詞')}, 語.取欄(行們, '角'))
    動 = sorted(語.取欄(行們, '動'), key=lambda d: int(d['位']))
    類 = {d['號']: d['類'] for d in 語.取欄(行們, '類')}
    if 句[-1:] in '？?' or len(動) != 2 or 類.get(動[1]['號']) not in ('放', '交出去'):
        return [句]
    隔 = 句[:int(動[1]['位'])].rstrip().endswith('，') and (not any((r['號'] == 動[1]['號'] and r['角色'] in ('主', '受') and (r['誰'] != '空') for r in 角)))
    給 = 類.get(動[1]['號']) == '交出去'
    if 給 and 類.get(動[0]['號']) not in ('用錢換進來', '做出', '拿到'):
        return [句]
    誰做 = 動[0]['號'] if 隔 else 動[1]['號']
    主們, 物們 = ([r['誰'] for r in 角 if r['號'] == 誰做 and r['角色'] == 色 and (隔 or r['依據'] == '接著做的')] for 色 in ('主', '受'))
    if len(主們) != 1 or len(物們) != 1:
        return [句]
    主, 物 = (主們[0], 物們[0])
    數 = [n for n in 語.取欄(行們, '數') if n['跟'] == 物 and n['怎麼跟'] == '幾個']
    位, 尾 = (int(動[1]['位']), 句[-1] if 句[-1] in '。！' else '')
    if 主 not in 詞 or len(數) != 1 or (not int(數[0]['位']) < 位):
        return [句]
    先說東西 = int(數[0]['位']) < int(動[0]['位'])
    if 先說東西 and (物 not in 詞 or 類.get(動[0]['號']) != '拿到' or (not any((r['號'] == 動[0]['號'] and r['角色'] == '從' for r in 角)))):
        return [句]
    放, 前 = (句[位:len(句) - len(尾)], 句[:位].rstrip().rstrip('，') + (尾 or '。'))
    from 基本.中文.斷 import 表
    if 類.get(動[0]['號']) == '拿到' and 動[0]['原形'] in 表['做出來還是弄掉'].split():
        起 = int(動[0]['位'])
        前 = 前[:起] + 表['剪花就是'] + 前[起 + len(動[0]['原字']):]
    處 = [詞[r['誰']]['原字'] for r in 角 if r['號'] == 動[1]['號'] and r['角色'] in ('處', '到') and (r['誰'] in 詞)]
    if 處:
        換地方 = any((r['號'] == 動[0]['號'] and r['角色'] == '從' and (詞.get(r['誰'], {}).get('原字') in 地方們) for r in 角)) and 詞[主]['原字'] not in 問
        if 類.get(動[1]['號']) == '放' and (not 換地方) and (len(處) == 1) and (處[0] not in 地方們) and (處[0] not in 問) and (not any((r['角色'] == '屬' and 詞.get(r['號'], {}).get('原字') == 處[0] for r in 角))):
            return [前]
    elif (m := re.fullmatch('(.+?[進回到入])去了?', 放)) and len({*地方們}) == 1:
        放 = f'{m[1]}{地方們[0]}裡'
    if 給 and 動[0]['原形'] in 表['拿來送的拿'].split():
        前 = ''
    物迄 = int(詞[物]['位']) + len(詞[物]['原字']) if 先說東西 else 位
    return [*([前] if 前 else []), f"{詞[主]['原字']}把 {句[int(數[0]['位']):物迄].strip().rstrip('，')}{放}{尾 or '。'}"]
