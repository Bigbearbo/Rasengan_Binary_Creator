# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
import 文法部件
import 詞形
from 基本.查 import 字的用處, 數是, 查行, 用處的字

def 裝的動詞():
    return _字()['裝']

@lru_cache(1)
def _字() -> dict:
    return json.loads((Path(__file__).resolve().parents[1] / '容量讀者.json').read_text(encoding='utf-8'))

@lru_cache(None)
def _進去(原形: str, 小字: tuple) -> bool:
    import 文法部件
    if 小字 and {'off', 'out', 'away'} & set(小字):
        return False
    if (向 := 文法部件.自己走(原形, 小字)[1]):
        return 向 == '進來'
    from 詞網帳 import wn
    return any((p.name() == 'enter.v.01' for x in wn.synsets(原形, 'v')[:3] for q in x.hypernym_paths() for p in q))

def _裝的(料: 查行, 號們: list) -> str:
    if len(號們) != 1 or 號們[0] not in 料.卡:
        return ''
    號 = 號們[0]
    if 料.是人(號) or (料.是代(號) and (not 料.卡[號]['線索'].startswith('東西'))) or 料.型別(號) in ('時間', '動物', '字') or 文法部件.是身體(料.卡[號]['原字'].split()[-1]):
        return ''
    數們 = 料.數.get(號, [])
    if any((n['值'] != '1' for n in 數們)) or 料.卡.get(號, {}).get('單複') == '多':
        return ''
    return 號

def _幾個(料: 查行, 頭: str):
    數們 = [n for n in 料.數.get(頭, []) if n['怎麼跟'] == '幾個']
    if len(數們) != 1 or not (數們[0]['值'] == 'x' or re.fullmatch('\\d+(?:[./]\\d+)?', 數們[0]['值'])) or 數是(數們[0], '一個') or (料.型別(頭) in ('時間', '錢')):
        return None
    裡 = 料.誰(頭, '內')
    if 料.型別(頭) == '度量':
        return (數們[0], 裡[0] if len(裡) == 1 else '空', 料.卡[頭].get('原形', 料.卡[頭]['原字']).lower())
    return (數們[0], 頭, '')

def _界(料: 查行, 數) -> set:
    return {d['哪種'] for d in 料.全部('用處') if d['位'] and 0 <= int(數['位']) - int(d['位']) - len(d['原字']) <= 1} - {'又一份', '比多少', '只有', '合起來'}

def _說了現在(料: 查行, 動: dict) -> bool:
    return 動['原字'].lower().endswith('ing') or any((d['原字'].lower() in _字()['現有副詞'] for d in 料.全部('字')))

def _人去裝(料: 查行, 動: dict, 受: list, 處: list) -> str:
    箱 = _裝的(料, [*處, *料.誰(動['號'], '到')])
    if not 箱 or 料.型別(箱) == '地方' or (not any((數是(n, '一個') for n in 料.數.get(箱, [])))) or (動['情形'] not in ('能', '發生')):
        return ''
    件 = next((x for 頭 in 受 if (x := _幾個(料, 頭)) and x[0]['值'] != 'x'), None)
    return 箱 if 件 and (_界(料, 件[0]) == {'最多'} or (動['情形'] == '能' and (not _界(料, 件[0])))) else ''

def _沒有一個(料: 查行, 動: dict, 主: list, 受: list) -> str:
    if 動['情形'] != '能' or len(主) != 1 or (not any((數是(n, '沒有') for n in 料.數.get(主[0], [])))) or 料.是人(主[0]):
        return ''
    return 主[0] if any(((x := _幾個(料, 頭)) and _界(料, x[0]) == {'不只'} for 頭 in 受)) else ''

def _一件(料: 查行, 動: dict) -> list:
    號, 字 = (動['號'], 動['原形'].lower())
    if 料.誰(號, '每') or 料.誰(號, '比'):
        return []
    主, 受, 處 = (料.誰(號, '主'), 料.誰(號, '受'), 料.誰(號, '處'))
    能 = 動['情形'] in ('能', '不能')
    裝, 本來 = (字 in _字()['裝'], 字 in _字()['本來就是裝得下'])
    頭們, 箱, 依 = ([], '', 動['原字'])
    人裝 = _人去裝(料, 動, 受, 處)
    沒個 = _沒有一個(料, 動, 主, 受) if 裝 or 本來 else ''
    空間 = [x for x in 受 if 料.卡.get(x, {}).get('原形', '').lower() in _字()['空間'] and (not any((n['值'].isdigit() and (not 數是(n, '一個')) for n in 料.數.get(x, []))))]
    if len(空間) == 1 and 動['情形'] == '發生':
        頭們, 箱, 依 = (料.誰(空間[0], '內') + 料.誰(號, '為') + 料.誰(號, '到'), _裝的(料, 主), 料.字(空間[0]))
    elif 沒個 or 人裝:
        頭們, 箱 = (受, 沒個 or 人裝)
    elif (裝 or 本來) and any((料.數.get(x) for x in 受)):
        頭們 = 受
        箱 = _裝的(料, 處) if any((料.是人(x) or (料.是代(x) and (not 料.卡[x]['線索'].startswith('東西'))) for x in 主)) else _裝的(料, 主)
    elif 能 and (本來 or 字 in _字()['擺'] or 料.類.get(號) == '移動'):
        頭們, 箱 = (主, _裝的(料, 處))
    elif 能 and 料.類.get(號) == '放':
        頭們, 箱 = (受, _裝的(料, 處))
    出 = []
    for 頭 in 頭們:
        if not (件 := _幾個(料, 頭)):
            continue
        數, 物, 單位 = 件
        又 = any(('又一份' in 字的用處(m['修']) for m in 料.修.get(頭, []) + 料.修.get(物, [])))
        界 = _界(料, 數)
        又 = 又 and (not 界)
        if 又 and 動['情形'] == '能':
            進 = 裝 or 本來 or 字 in _字()['擺'] or (料.類.get(號) == '放' and bool(處)) or _進去(字, tuple((m['修'].lower() for m in 料.修.get(號, []) if m['修'])) or tuple((r['依據'].lower() for r in 料.角.get(號, []) if r['角色'] == '處')))
            if 進 and (箱 or (not 處 and (not (裝 and 主 and (頭 in 受))))):
                出.append(語.行('容量', 箱 or '空', '還能', 物, 數['值'], 單位, 數['位'], 依))
            continue
        if not 又 and 箱 and (箱 in (沒個, 人裝)):
            出.append(語.行('容量', 箱, '上限', 物, 數['值'], 單位, 數['位'], 依))
            continue
        if 又 or not 箱 or (料.類.get(號) in ('移動', '放') and 字 not in _字()['裝'] and (字 not in _字()['擺'])):
            continue
        if 動['情形'] == '能' and 界 <= {'最多'} or (動['情形'] == '不能' and 界 == {'不只'}) or (動['情形'] == '發生' and (空間 and 界 <= {'最多'} or (本來 and 裝 and (字 != 'fit') and (界 <= {'最多'})) or (裝 and 界 == {'最多'}))):
            出.append(語.行('容量', 箱, '上限', 物, 數['值'], 單位, 數['位'], 依))
        elif 字 in _字()['裝著'] and 動['情形'] == '發生' and (動['時態'] == '現在') and (not 界) and (not 處) and (not 料.誰(號, '到')) and (not 料.是代(箱) or (bool(單位) and '問數' in 數.values())) and (not _說了現在(料, 動)):
            出.append(語.行('容量', 箱, '也許滿', 物, 數['值'], 單位, 數['位'], 依))
    return 出

def 看行(行們: list) -> list:
    料 = 查行(行們)
    出 = [x for 動 in 料.動們 for x in _一件(料, 動)]
    同 = [(d['誰'], d['哪種'], 料.卡.get(d['物'], {}).get('原形', '')) for d in 語.取欄(出, '容量')]
    return 出 if len(set(同)) == len(同) else []

def 做了又能裝(句: str) -> list:
    if 句.rstrip().endswith('?') or not 句.isascii():
        return []
    import 接基本行
    import 拆兩句
    行 = 接基本行.基本行(句)
    動們 = sorted((d for d in 語.取欄(行, '動') if d['位'].isdigit()), key=lambda d: int(d['位']))
    if len(動們) != 2 or (動們[0]['情形'], 動們[1]['情形']) != ('發生', '能'):
        return []
    (前, 後), 角 = (動們, 語.取欄(行, '角'))
    誰 = lambda d: {r['誰'] for r in 角 if r['號'] == d['號'] and r['角色'] == '主'}
    一, 二 = (int(前['位']), int(後['位']))
    字們 = sorted(((int(d['位']), int(d['位']) + len(d['原字'])) for 種 in ('詞', '字', '代', '動') for d in 語.取欄(行, 種) if d['位'].isdigit() and int(d['位']) < 二))
    縫 = 句[字們[-1][1]:二].split() if 字們 else []
    限 = [int(d['數位']) for d in 語.取欄(看行(行), '容量') if d['哪種'] == '上限']
    if not 誰(前) & 誰(後) or len(縫) != 2 or len(限) != 1 or (限[0] < 二):
        return []
    return 拆兩句.寫(句, [(0, 字們[-1][1])], [(0, 一), (句.rindex(縫[1], 0, 二), len(句))])

def 照題(題: str) -> str:
    import 接基本行
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    料們 = [查行(接基本行.基本行(句)) for 句 in 身]
    for i, 料 in enumerate(料們[:-1]):
        能, 裝 = _換成裝得下(身[i], 料)
        件 = next((_放進去幾個(身[k], 料們[k], 裝) for k in range(i + 1, len(身)) if _幾們(料們[k])), None) if 能 else None
        if 件 and int(件) <= int(裝['值']):
            return ' '.join([*身[:i], 能, *身[i + 1:], 問])
    return 題

def _幾們(料: 查行) -> list:
    return [n for n in 料.全部('數') if n['值'].isdigit() and (not 數是(n, '一個'))]

def _換成裝得下(句: str, 料: 查行) -> tuple:
    數們 = _幾們(料)
    if len(料.動們) != 1 or len(數們) != 1 or (not 料.動們[0]['位']) or 料.句裡有('每一個') or _說了現在(料, 料.動們[0]):
        return ('', {})
    動, 數 = (料.動們[0], 數們[0])
    件們 = [d for d in 語.取欄(看行(料.行們), '容量') if d['值'] == 數['值']]
    主, 原 = (料.誰(動['號'], '主'), 動['原形'].lower())
    頭 = 句[:int(動['位'])] + 'can '
    if 件們 and 件們[0]['哪種'] == '上限' and (原 == 'have'):
        return (f"{頭}hold {句[int(數['位']):]}", {'箱': 件們[0]['誰'], '物': 數['跟'], '值': 數['值'], '料': 料})
    只說裝 = 件們 and 件們[0]['哪種'] == '也許滿' or (not 件們 and 原 in _字()['本來就是裝得下'] and (len(主) == 1) and _裝的(料, 主) and (數['跟'] in 料.誰(動['號'], '受')))
    if not 只說裝 or 動['情形'] != '發生' or 動['時態'] != '現在' or (原 in _字()['說的是裡面有']):
        return ('', {})
    return (f"{頭}{原}{句[int(動['位']) + len(動['原字']):]}", {'箱': 件們[0]['誰'] if 件們 else 主[0], '物': 數['跟'], '值': 數['值'], '料': 料})

def _第一件(句: str, 料: 查行) -> tuple:
    數們 = sorted((int(n['位']) for n in _幾們(料)))
    段們 = sorted((tuple(map(int, x.split('-'))) for d in 料.全部('段') for x in d['字在哪'].split('、') if x.count('-') == 1))
    起, 迄 = next(((a, b) for a, b in 段們 if a <= 數們[0] <= b), (0, len(句)))
    if len(數們) > 1 and 數們[1] < 迄:
        迄 = max((int(d['位']) for d in 料.全部('字') if 數們[0] < int(d['位']) < 數們[1] and (not d['原字'].isdigit())), default=迄)
    return (句[起:迄].strip(' ,.') + '.', 起, 迄)

def _放進去幾個(段: str, 料: 查行, 裝: dict) -> str:
    from 概念 import 一進一出
    段, 起, 迄 = _第一件(段, 料)
    在 = lambda d: 起 <= int(d['位'] or -1) < 迄
    叫 = lambda 桌, 號: 桌.卡.get(號, {}).get('原字', '')
    if any((d['原字'].lower() in 用處的字('又一份') for d in 料.全部('字') if 在(d))) or any((加在原來上(v['原形']) for v in 料.動們 if 在(v))):
        return ''
    if (件 := 一進一出.一件(段, 叫(裝['料'], 裝['物']), 叫(裝['料'], 裝['箱']), '')):
        return 件[1] if 件[0] == '進' and 件[1].isdigit() else ''
    數們 = [n for n in _幾們(料) if 在(n)]
    for v in 料.動們:
        到 = [*料.誰(v['號'], '到'), *料.誰(v['號'], '處')]
        if 在(v) and 料.類.get(v['號']) == '放' and (v['情形'] == '發生') and (len(數們) == 1) and (數們[0]['跟'] in 料.誰(v['號'], '受')) and (叫(料, 數們[0]['跟']) == 叫(裝['料'], 裝['物'])) and (len(到) == 1) and (料.是代(到[0]) or 叫(料, 到[0]) == 叫(裝['料'], 裝['箱'])):
            return 數們[0]['值']
    return ''

def 加在原來上(動: str) -> bool:
    return (詞形.動詞原形(動.lower()) or 動.lower()) in _字()['加到原來的上面']
