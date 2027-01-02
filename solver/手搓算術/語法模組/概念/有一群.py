# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from functools import lru_cache
import 文法部件
import 螺旋語 as 語
from 基本.查 import 字的用處, 數是, 查行, 用處的字
from 概念 import 容量
_不是東西 = {'度量', '錢', '時間'}
_又, _比 = (用處的字('又一份'), 用處的字('比多少'))
_不準 = {'最少', '最多', '不只', '不到', '大約', '分不出'}

@lru_cache(None)
def _是平均(字: str) -> bool:
    from 詞網帳 import wn
    return any((x.name() in ('average.n.01', 'average.v.01') for x in wn.synsets(字)[:3]))

@lru_cache(None)
def _是要(義: str) -> bool:
    from 詞網帳 import wn
    return any((x.name() in ('necessitate.v.01', 'desire.v.01') for p in wn.synset(義).hypernym_paths() for x in p)) if '.v.' in 義 else False

@lru_cache(None)
def _能裝(原形: str) -> bool:
    from 詞網帳 import wn
    return any((p.name() in ('container.n.01', 'containerful.n.01') for x in wn.synsets(原形, 'n') for q in x.hypernym_paths() for p in q))

def 只有一箱(料: 查行, h: str) -> bool:
    裝 = [r['號'] for r in 料.全部('角', 誰=h) if r['角色'] == '內' and r['號'] in 料.卡]
    return len(裝) == 1 and 料.卡[裝[0]].get('單複') == '單' and (not any((數是(m, '每一個') for m in 料.數.get(裝[0], []))))
_剛好 = {'exactly', 'only', 'just', 'whom', 'which'} | 用處的字('全部', '指前面那個', '每一個', '又一份', '是裡面的')

def _中間(料: 查行, a: int, b: int) -> bool:
    return any((d['位'] and a < int(d['位']) < b for 種 in ('詞', '代', '動', '數') for d in 料.全部(種)))

def 是單位的數(料, h, 值) -> bool:
    return bool(re.fullmatch('\\d+(\\.\\d+)?', 值)) and float(值) > 1 and (料.卡.get(h, {}).get('單複') == '單') and any(({'度量', '錢'} & set(文法部件.型別(m['修'].lower())) for m in 料.修.get(h, [])))

def 價的每(料: 查行, 頭) -> set:
    return {r['誰'] for r in 料.全部('角') if r['角色'] == '每' and r['號'] != 頭 and (料.卡.get(r['號'], {}).get('型別') == '錢') and (料.卡.get(r['誰'], {}).get('型別') not in ('時間', '人', '一群人', None))}

def 不剛好(料: 查行, n: dict) -> str:
    起 = int(n['位'] or 0)
    迄 = 起 + len(n['原字'])
    for d in 料.全部('用處'):
        if d['哪種'] in _不準 and d['位'] and (int(d['位']) < 起 and (not _中間(料, int(d['位']), 起)) or (2 <= int(d['位']) - 迄 <= 4 and d['哪種'] != '大約')):
            return d['原字']
    return ''

def 沒看懂的(料: 查行, n: dict) -> str:
    起 = int(n['位'] or 0)
    迄 = 起 + len(n['原字'])
    到 = min((int(g['起']) for g in 料.全部('群') if g['數的位'] == n['位'] and int(g['起']) > 迄), default=迄)
    有事 = {r['誰'] for r in 料.全部('角')} | {d['號'] for d in 料.全部('用處')} | {d['號'] for d in 料.全部('連')} | {g['誰'] for g in 料.全部('群')}
    for d in 料.全部('字'):
        a = int(d['位'] or 0)
        if d['位'] and (a + len(d['原字']) == 起 - 1 or 迄 < a < 到) and (d['號'] not in 有事) and (d['原字'].lower() not in _剛好) and (not d['原字'][:1].isdigit()):
            return d['原字']
    沒 = {d['號'] for d in 料.全部('沒讀')}
    for d in 料.全部('詞'):
        if d['號'] in 沒 and d['位'] and (int(d['位']) < 起) and (not _中間(料, int(d['位']), 起)) and (not any((x['位'] and int(d['位']) < int(x['位']) < 起 for x in 料.全部('字')))):
            return d['原字']
    return ''

def 一句(料: 查行, k: int) -> list:
    出 = []
    形 = {d['號']: d['情形'] for d in 料.動們}
    原形 = {d['號']: d['原形'].lower() for d in 料.動們}
    義 = {d['號']: d['依據'].split()[-1] for d in 料.全部('類') if d['依據']}
    裝得下 = {d['數位'] for d in 語.取欄(容量.看行(料.行們), '容量') if d['哪種'] != '也許滿'}
    平 = [h for h, d in 料.卡.items() if _是平均((d.get('原形') or d['原字']).lower())]
    掛 = [h for h in 平 if 料.角.get(h) or any((d['誰'] == h for d in 料.全部('角')))]
    散 = bool(平) and (not 掛)
    動均 = any((_是平均(d['原形'].lower()) for d in 料.動們)) or any((_是平均(m['修'].lower()) for 們 in 料.修.values() for m in 們))

    def 均的(h, 事) -> bool:
        if (裡 := [x for x in 掛 if h in 料.誰(x, '內')]):
            return any((數是(n, '一個') for x in 裡 for n in 料.數.get(x, [])))
        return 散 or (bool(掛 or 動均) and (not any((h in 料.誰(a, '主') for a in 事))))
    次 = {d['誰'] for d in 料.全部('角') if d['角色'] == '次'}
    比字 = {d['位'] for d in 料.全部('字') if d['級'] == '多少'}
    for n in 料.全部('數'):
        h, 單位 = (n['跟'], '')
        if h in 次:
            continue
        if (料.型別(h) == '度量' or (料.型別(h) == '時間' and any((d['角色'] == '受' and d['依據'] == '那裡有' and (d['誰'] == h) and (not 料.誰(d['號'], '剩')) for d in 料.全部('角'))))) and n['怎麼跟'] == '幾個' and (len((物 := [x for x in 料.誰(h, '內') if x in 料.卡 and (not 料.是代(x)) and (not x.startswith('字'))])) == 1):
            單位, h = (' '.join([*(m['修'].lower() for m in 料.修.get(h, [])), 料.卡[h]['原形'].lower()]), 物[0])
            if any((m['值'].isdigit() for m in 料.數.get(h, []))):
                continue
        錢 = 料.型別(h) == '錢' and n['怎麼跟'] == '幾個' and any((h in 料.誰(a, '受') and 料.類.get(a) != '是' and any((料.是人(x) or 料.是代(x) or 料.型別(x) in ('一群人', '組織', '店') for x in 料.誰(a, '主'))) for a in 形))
        if 錢:
            單位 = 料.卡[h]['原形'].lower()
        半 = n['怎麼跟'] == '幾個' and '/' in n['值'] and (單位 or (料.型別(h) == '容器' and 料.誰(h, '內')))
        if not (n['值'].isdigit() or 半) or 數是(n, '一個') or n['怎麼跟'] not in ('幾個', '省略', '其中') or (料.型別(h) in _不是東西 and (not 錢)):
            continue
        if not 單位 and 是單位的數(料, h, n['值']):
            continue
        頭 = n['跟']
        角們 = [r for r in 料.全部('角', 誰=頭)]
        事 = [r['號'] for r in 角們 if r['號'] in 形]
        if not 頭 or (n['怎麼跟'] == '省略' and any((r['角色'] in ('處', '時') for r in 角們))):
            continue
        伴 = [r['誰'] for a in 事 for r in 料.角.get(a, []) if r['誰'] not in (h, 頭) and r['誰'] in 料.卡 and (r['角色'] not in ('每', '共'))]
        裝 = [r['號'] for r in 角們 if r['角色'] == '內' and r['號'] not in 形 and (not r['號'].startswith('字'))]
        if any((料.型別(x) in ('動物', '人', '植物') for x in 裝)):
            continue
        每個 = lambda x: any((數是(m, '每一個') for m in 料.數.get(x, [])))
        指回 = lambda r: r['角色'] == '每' and len((據 := r['依據'].lower().split())) == 2 and (據[1] in 用處的字('每一個')) and any((x['角色'] == '受' for x in 角們))
        飾 = {m['修'].lower() for m in 料.修.get(h, [])}
        多出 = [m['修'] for m in 料.修.get(h, []) if m['位'] in 比字]
        位 = int(n['位'] or 0)
        跟人比 = any((r['角色'] == '比' for a in 事 for r in 料.角.get(a, [])))
        團 = []
        if 多出 and (not 跟人比) and all((not 原形[a] for a in 事)):
            continue
        前數 = any((m is not n and m['值'].isdigit() and (int(m['位'] or 0) < 位) for m in 料.數.get(頭, [])))
        if 前數 and any((r['角色'] == '比' for a in 事 for r in 料.角.get(a, []))) or (飾 & _比 - _又 and any((m['修'].lower() in _比 - _又 and int(m['位'] or 0) > 位 for m in 料.修.get(頭, [])))) or (飾 & _比 and any((r['角色'] == '比' for a in 事 for r in 料.角.get(a, [])))):
            情 = '比'
        elif 多出 and 跟人比:
            情 = '比'
        elif 每個(頭) and (not any((數是(m, '每一個') and m['怎麼跟'] == '其中' for m in 料.數.get(頭, [])))) or any((頭 in 料.誰(r['號'], '每') for r in 角們 if not 指回(r))) or any((每個(x) for x in 伴 + 裝)) or any((m['值'].isdigit() and int(m['值']) > 1 for x in 裝 for m in 料.數.get(x, []))) or any((料.卡.get(x, {}).get('單複') == '單' and _能裝(料.卡[x]['原形'].lower()) for x in 裝)) or 料.誰(h, '每') or any((頭 in 料.誰(a, '受') and any((x not in 價的每(料, 頭) for x in 料.誰(a, '每'))) for a in 事)):
            情 = '每'
        elif str(位) in 裝得下 or (n['值'] != '0' and 事 and all((形[a] not in ('發生', '沒說') for a in 事))):
            情 = '沒'
        elif 位 and any((m['修'].lower() in _比 and m['位'] and (m['位'] not in 比字) and (int(m['位']) < 位) for m in 料.修.get(頭, []))) or 不剛好(料, n) or any((m is not n and '沒說幾個' in 字的用處(m['值']) for m in 料.數.get(頭, []))):
            情 = '約'
        elif 均的(頭, 事):
            情 = '均'
        elif any((_是要(義.get(a, '')) for a in 事)):
            情 = '要'
        elif 飾 & _又 or 多出:
            情 = '又'
        elif (團 := [x for x in 裝 if n['怎麼跟'] == '省略' and 料.型別(x) == '一群人' and (not 料.修.get(x))]):
            情 = '有'
        elif 單位 and 料.誰(h, '屬') or n['怎麼跟'] != '幾個' or any((原形[a] == 'include' and h in 料.誰(a, '受') for a in 事)):
            情 = '裡' if n['怎麼跟'] != '省略' or any((頭 in 料.誰(a, '主') for a in 事)) else '是' if any((r['角色'] == '樣' for r in 角們)) else '省'
        else:
            情 = '有'
        名 = 料.卡[h].get('原形', '').lower() if h in 料.卡 and (not 料.是代(h)) and (not h.startswith('字')) else 料.卡[團[0]]['原形'].lower() if 情 == '有' and 團 else ''
        if n['怎麼跟'] != '幾個' and (not 團):
            名 = ''
        if 錢:
            名 = 'money'
        樣 = {料.卡[x].get('原形', 料.卡[x].get('原字', '')).lower() for x in 伴 if not 料.是代(x) and 料.型別(x) != '度量'} | 飾
        出.append(語.行('有', f'{h}@{k}', 名, n['值'], ' '.join(sorted(樣 - {''})), 情, k, 單位, f'{位}@{k}'))
    return 出

def 讀(行們: list, k: int=1) -> list:
    return 一句(查行(行們), k)

def 讀全(行們們: list) -> list:
    return [x for k, 行們 in enumerate(行們們, 1) for x in 讀(行們, k)]
