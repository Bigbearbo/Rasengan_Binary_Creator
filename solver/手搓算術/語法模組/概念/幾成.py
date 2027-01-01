# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本.查 import 字的用處, 查行, 變哪邊
from 移轉字 import 字 as 移轉字
_還沒 = ('沒做', '不知道', '打算', '不能', '必須', '能')
_減 = ('交出去', '用掉', '用錢換出去')
認領 = [('成', '值')]

@lru_cache(None)
def _漲跌字() -> dict:
    d = json.loads((Path(__file__).resolve().parents[1] / '漲跌讀者.json').read_text(encoding='utf-8'))
    return {**{w: '變多' for w in d['漲']}, **{w: '變少' for w in d['跌']}}

@lru_cache(None)
def _是混合(原形) -> bool:
    from 詞網帳 import wn
    return any((p.name() in ('mixture.n.01', 'solution.n.01') for x in wn.synsets(原形, 'n')[:1] for q in x.hypernym_paths() for p in q))

@lru_cache(None)
def _是價錢(原形) -> bool:
    from 概念.價錢 import 字表
    from 詞網帳 import wn
    if 原形 in {*字表()['價名']} - {'tag', 'amount'}:
        return True
    return any((p.name() in ('cost.n.01', 'monetary_value.n.01', 'financial_gain.n.01', 'sum.n.01', 'charge.n.01', 'discount.n.01') for x in wn.synsets(原形, 'n')[:3] for q in x.hypernym_paths() for p in q))

def 讀全(行們們: list) -> list:
    if any((isinstance(x, str) for x in 行們們)):
        raise TypeError('讀全 要一句一串：[基本.讀(句), …]。只有一句請叫 讀(行們)')
    出 = []
    for i, 一句 in enumerate(行們們, 1):
        料, 同句 = (查行(一句), '')
        for n in (_整群(料, n) for n in [*料.全部('數'), *_說動作全部(料)]):
            if n.get('整群') == '不知道':
                出.append(語.行('不懂', '幾成', f"{n['原字']} 前面有個字沒讀到", f'第{i}句'))
                continue
            if n.get('整群') or ((n['乘'] or re.fullmatch('\\d+/\\d+', n['值'])) and (n['怎麼跟'] in ('其中', '省略', '幾成', '除了') or _半群(料, n) or _成分(料, n))):
                r = _一個(料, n, i)
                種, 格 = 語.拆(r) if r else ('', {})
                if n['怎麼跟'] == '省略' and 種 == '成' and (格['怎麼'] == '佔') and (not 格['誰的']) and 同句:
                    r = 語.改(r, 誰的=同句)
                    格['誰的'] = 同句
                if 種 == '成' and 格['怎麼'] == '佔' and 格['誰的']:
                    同句 = 格['誰的']
                if r:
                    出.append(r)
                    if 種 == '成' and (再 := _再(料, n)):
                        出.append(語.行('再加', 再, 格['數位']))
    return 出

def _說動作全部(料) -> list:
    出 = []
    for m in 料.全部('修'):
        受們 = [r['誰'] for r in 料.全部('角') if r['號'] == m['號'] and r['角色'] == '受'] if m['號'] in 料.類 and '全部' in 字的用處(m['修']) else []
        if len(受們) == 1 and (not 料.數.get(受們[0])) and (int((料.卡.get(受們[0]) or {}).get('位') or 10 ** 6) < int(m['位'])):
            出.append({'值': 'all', '原字': m['修'], '位': m['位'], '跟': 受們[0], '怎麼跟': '幾個'})
    return 出

def _整群(料, n) -> dict:
    if not n['跟'] or n['怎麼跟'] not in ('其中', '幾個') or n['跟'].startswith('時間') or ('全部' not in 字的用處(n['原字']) and (not _一個不剩(料, n))):
        return n
    if any((m is not n and m['值'][:1].isdigit() for m in 料.數.get(n['跟'], []))):
        return n
    位 = int(n['位'] or 0)
    沒讀 = {d['號'] for d in 料.全部('沒讀')}
    前面有 = 位 == 0 or any((d.get('號') not in 沒讀 and d['位'] and (位 - int(d['位']) - len(d.get('原字') or d['修']) in (0, 1, 2)) for 頭 in ('字', '詞', '動', '代', '數', '修') for d in 料.全部(頭)))
    return {**n, '值': '1', '怎麼跟': '其中', '整群': '是' if 前面有 else '不知道'}

def _拿走(料, 動) -> bool:
    import 移轉部件
    頭 = 動 and 移轉部件.兩頭(料.行們, 動)
    return bool(頭) and 頭[0] != '外'

def _一個不剩(料, n) -> bool:
    return n['值'] in ('every', 'each') and len([m for m in 料.全部('數') if m['原字'].lower() not in ('a', 'an', 'one')]) == 1 and any((d['誰'] == n['跟'] and d['角色'] in ('受', '主') and _拿走(料, d['號']) for d in 料.全部('角')))

def _成分(料, n) -> bool:
    return n['怎麼跟'] == '幾個' and '/' in n['值'] and (F(n['值']) < 1) and (料.卡.get(n['跟'], {}).get('單複') == '單') and (not n['跟'].startswith(('度量', '時間'))) and any((d['誰'] == n['跟'] and d['角色'] == '樣' and (料.類.get(d['號']) == '是') for d in 料.全部('角')))

def _半群(料, n) -> bool:
    d = 料.卡.get(n['跟'], {})
    return n['怎麼跟'] == '幾個' and n['原字'].lower() == 'half' and (not n['跟'].startswith(('度量', '時間'))) and (d.get('單複') == '多' or (n['跟'].startswith('錢') and d.get('原形') == 'money'))

def _再(料, n) -> str:
    for m in 料.全部('數'):
        if m['怎麼跟'] == '省略' and re.fullmatch('\\d+', m['值']) and m['位'] and n['位'] and (int(m['位']) < int(n['位'])):
            中 = [d for d in 料.全部('字') + 料.全部('詞') + 料.全部('動') if d['位'] and int(m['位']) < int(d['位']) < int(n['位'])]
            比 = [d['原字'].lower() for d in 中 if '比多少' in 字的用處(d['原字'])]
            if 比 and all(('比多少' in 字的用處(d['原字']) or d['原字'].lower() == 'than' for d in 中)):
                return m['值'] if 比[0] == 'more' else f"-{m['值']}"
    return ''

@lru_cache(1)
def _二分字() -> frozenset:
    庫 = Path(__file__).resolve().parents[1] / '知識庫'
    讀檔 = lambda 名: json.loads((庫 / 名).read_text(encoding='utf-8'))
    return frozenset((w for d in [*讀檔('二分屬性.json')['屬性'], *讀檔('補集詞.json')['二分屬性補']['對']] for 邊 in d['值'] for w in 邊))

def _哪一邊(字) -> str:
    return next((w for w in (字, 字.removesuffix('ly')) if w in _二分字()), '')

def _一個(料, n, i):
    號們 = lambda xs: ' '.join((f'{x}@{i}' for x in dict.fromkeys(xs) if x != '空'))
    跟, 位 = (n['跟'], f"{n['位']}@{i}")
    角 = 料.全部('角')
    動位 = {v['號']: int(v['位']) for v in 料.動們}
    情形 = {v['號']: v['情形'] for v in 料.動們}
    值 = str(1 - 語.幾倍(n)) if n['怎麼跟'] == '除了' else n['值'].removesuffix('*')
    if 'quarter' in n['原字'].lower() and any((n['原字'] in d['為什麼'] for d in 料.全部('疑'))):
        return 語.行('不懂', '幾成', f"{n['原字']} 是四分之一還是硬幣，不知道", f'第{i}句')
    頭 = {跟} | {h for h, d in 料.卡.items() if n['位'] and d.get('位') and (int(n['位']) <= int(d['位']) < int(n['位']) + len(n['原字']))}
    不帶 = {(d['號'], d['角色'], d['誰'], d['數的位']) for d in 料.全部('不帶')}
    在 = sorted((d for d in 角 if 跟 and d['誰'] in 頭 and (d['號'] in 料.類) and ((d['號'], d['角色'], d['誰'], n['位']) not in 不帶)), key=lambda d: (情形.get(d['號'], '') in _還沒, 動位.get(d['號'], 0) > int(n['位'] or 0) and d['角色'] == '受' and (not _被動(角, d['號'])), -動位.get(d['號'], 0)))
    if 在 and 動位.get(在[0]['號'], 0) > int(n['位'] or 0) and (在[0]['角色'] == '受') and (not _被動(角, 在[0]['號'])) and _前面的動(料, n):
        在 = [{'號': _前面的動(料, n), '角色': '受', '誰': 跟}]
    動 = 在[0]['號'] if 在 else _前面的動(料, n)
    色 = 在[0]['角色'] if 在 else ''
    字 = lambda x: (料.卡.get(x, {}).get('原形') or 料.卡.get(x, {}).get('原字') or '').lower()
    其他 = lambda *色們: [d['誰'] for d in 角 if d['號'] == 動 and d['角色'] in 色們 and (d['誰'] not in 頭)]
    主 = [x for x in 其他('主') if x != '空']
    被動 = _被動(角, 動)
    樣們 = [x for x in 其他('樣')]
    滿 = [x for x in [*樣們, 跟] if 字(x) in ('full', 'empty')] or [d['號'] for d in 料.全部('字') if d['原形'] in ('full', 'empty') and 料.類.get(動) == '是' and (色 in ('', '樣'))]
    比 = 其他('比') or (n['怎麼跟'] == '幾成' and (料.修是(跟, '比多少') or 料.修是(跟, '又一份')))
    那堆 = 料.卡.get(跟, {}).get('原形', '').lower() in __import__('概念.比較', fromlist=['字表']).字表()['量名'] and any((d['號'] == 跟 and '那個數' in 字的用處(d['憑'].lower()) for d in 料.全部('提到')))
    if 比 or (那堆 and 色 in ('受', '比', '')):
        return None
    if n['怎麼跟'] == '省略' and (not (色 == '主' and 料.類.get(動) == '移動')) and ('off' in 料.有字 | {m['修'].lower() for ms in 料.修.values() for m in ms}):
        return None

    def 行(誰, 樣, 怎麼):
        return 語.行('成', f'{值}*', 誰, 樣, 怎麼, 動 or '', 位)
    if 滿:
        return 行(號們(主), '', '滿' if 字(滿[0]) == 'full' else '空')
    if 字(跟) == 'capacity':
        return 行(號們(料.誰(跟, '屬') or 主), '', '滿')
    原 = next((v['原形'] for v in 料.動們 if v['號'] == 動), '')
    變 = _漲跌字().get(原) or next((_漲跌字()[k] for m in 料.修.get(動, []) if (k := f"{原} {m['修'].lower()}") in _漲跌字()), None) or (色 == '量' and n['怎麼跟'] == '省略' and 變哪邊(原))
    if 變 and 料.類.get(動) == '放' and (色 == '受') and 其他('到'):
        變 = None
    if not 變 and 色 == '量' and (n['怎麼跟'] == '省略'):
        return 語.行('不懂', '幾成', f"{n['原字']} 不知道是變多還是變少", f'第{i}句')
    if 變 and n['怎麼跟'] != '幾成' and (色 in ('量', '受', '') or n['怎麼跟'] == '其中'):
        誰 = [跟] if n['怎麼跟'] == '其中' and 色 in ('量',) else [x for x in 其他('受') if not 料.數.get(x)] or 主
        if n['怎麼跟'] == '其中' and 色 == '受':
            誰 = [跟]
        if any((_是價錢(字(x)) or x.startswith('錢') for x in [*誰, *其他('受'), *主])):
            return None
        return 行(號們(誰), '', 變)
    if n['怎麼跟'] == '幾成' or _成分(料, n):
        if _是價錢(字(跟)):
            return None
        if 色 == '樣':
            return 行(號們(主), 號們([跟]), '成分')
        if 字(跟) in _漲跌字():
            return 行('', '', _漲跌字()[字(跟)])
        裝 = [d['號'] for d in 角 if d['角色'] == '內' and d['誰'] == 跟]
        if not 裝 and 色 != '受' or (色 == '受' and 料.類.get(動) != '有' and (not 裝)):
            return 語.行('不懂', '幾成', f"{n['原字']} 不知道是什麼的幾成", f'第{i}句')
        裝 = 裝 or (主 if 色 == '受' and 料.類.get(動) == '有' else [])
        料名 = [m['修'].lower() for m in 料.修.get(跟, [])]
        if 料名 and _是混合(字(跟)):
            return 行(號們(裝 + [跟]), 料名[-1], '成分')
        return 行(號們(裝), 號們([跟]), '成分')
    這時 = next((v['情形'] for v in 料.動們 if v['號'] == 動), '')
    if 料.動們 and 這時 in _還沒 and (not (這時 == '能' and 色 == '主')):
        return 語.行('不懂', '幾成', f"{n['原字']} 這件事還沒發生", f'第{i}句')
    誰 = [跟] if n['怎麼跟'] != '省略' else [d['誰'] for d in 角 if d['號'] == 跟 and d['角色'] == '內' and (d['誰'] in 料.卡)]
    走了 = 這時 != '能' and 料.類.get(動) in ('移動', *_減) and (色 == '主') and {m['修'].lower() for m in 料.修.get(動, [])} & {'away', 'out', 'off'}
    走了 = 走了 or (這時 != '能' and 色 == '主' and (not 被動) and (not 其他('受')) and (料.類.get(動) in ('移動', '做')) and _拿走(料, 動))
    換地方 = 料.類.get(動) in ('放', '拿到') and (其他('從') or (料.類[動] == '放' and (其他('到') or any((d['號'] == 動 and d['角色'] == '處' and (d['依據'] == '語序' or (not d['誰'].startswith(('時間', '人')) and d['依據'] in 移轉字['放進去的依據'])) for d in 角)))))
    對錯 = 色 == '受' and [w for m in 料.修.get(動, []) if (w := _哪一邊(m['修'].lower()))][:1]
    if ((料.類.get(動) in ('移動', *_減) or 換地方 or _拿走(料, 動) or (料.類.get(動) == '拿到' and '其餘' in 字的用處(字(跟)))) and 色 == '受' or 走了) and (not 其他('為')) and (not 對錯):
        return 行(號們(誰), '', '拿走')
    if 色 == '樣' and 誰:
        return 行(號們(誰), 號們(主), '佔')
    是人 = lambda x: 料.是代(x) or x.startswith('動物') or (x.startswith('人') and _真的是人(料.卡[x].get('屬於', ''), 字(x)))
    做的 = [x for x in 主 if not 是人(x) or 字_佔(next((v['原形'] for v in 料.動們 if v['號'] == 動), ''))]
    份 = 其他('樣', '帶', '為') or ([] if 被動 or 色 == '主' else 做的) or (其他('受') if 色 == '主' else [])
    份 = [x for x in 份 if 字(x)[:1].isalpha()]
    if not 份 and 色 == '受':
        份 = 對錯
        if 份:
            return 行(號們(誰), 份[0], '佔')
    if 色 == '到' and 誰 and (n['怎麼跟'] == '其中'):
        return 行(號們(誰), '', '佔')
    if not 在 or 色 in ('處', '從', '到'):
        return 語.行('不懂', '幾成', f"{n['原字']} 不知道是什麼的幾成", f'第{i}句')
    return 行(號們(誰), 號們(份), '佔')

def _被動(角, 號) -> bool:
    return any((d['號'] == 號 and d['角色'] == '主' and (d['誰'] == '空') for d in 角))

@lru_cache(None)
def 字_佔(原形) -> bool:
    d = json.loads((Path(__file__).resolve().parents[1] / '字義.json').read_text(encoding='utf-8'))['佔']['字']
    return 原形 in {x.split(' ')[0] for x in d}

@lru_cache(None)
def _真的是人(屬於, 原形) -> bool:
    from 詞網帳 import wn
    們 = wn.synsets(原形, 'n')[:2]
    return not 屬於 or not 們 or any((p.name() in ('person.n.01', 'social_group.n.01') for x in 們 for q in x.hypernym_paths() for p in q))

def _前面的動(料, n) -> str:
    前 = [v for v in 料.動們 if int(v['位']) < int(n['位'] or 0)]
    return 前[-1]['號'] if 前 else ''

def 讀(行們: list) -> list:
    return 讀全(行們 if 行們 and isinstance(行們[0], list) else [行們])
