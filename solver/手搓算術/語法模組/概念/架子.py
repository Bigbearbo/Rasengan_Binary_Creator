# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
import 詞形
名 = '架子'
_不是東西 = {'錢', '時間', '度量', '單位', '數'}
_看得懂的行 = {'句', '字', '詞', '動', '角', '數', '提到', '修', '疑', '位', '併', '類', '候', '附', '型'}

def _數的(底: list) -> list:
    import 數詞
    詞 = {d['號']: d for d in 語.取欄(底, '詞')}
    return [(n, 詞.get(n['跟'])) for n in 語.取欄(底, '數') if n['原字'].lower() not in 數詞.冠]

def _同一種(甲: str, 乙: str) -> bool:
    from 常識 import 集合
    甲, 乙 = (x.lower().split(' of ')[0].split()[-1] for x in (甲, 乙))
    return 詞形.幹(甲) == 詞形.幹(乙) or any((集合.屬於(x, y)['值'] == 1 for x, y in ((甲, 乙), (乙, 甲))))

def 放在那(句: str, 底: list, 提過的) -> str:
    們, 角, 詞 = (_數的(底), 語.取欄(底, '角'), {d['號']: d for d in 語.取欄(底, '詞')})
    動們 = [d for d in 語.取欄(底, '動') if d['原形'] != 'be']
    if len(們) != 1 or len(動們) != 1 or 句.endswith('?') or (動們[0]['情形'] != '發生') or any((語.種類(x) not in _看得懂的行 | {'旁', '用處', '當', '連', '團體'} for x in 底)):
        return ''
    (數, 物), 動 = (們[0], 動們[0])
    我的 = [a for a in 角 if a['號'] == 動['號']]
    if not 物 or 數['怎麼跟'] != '幾個' or 物['型別'] in _不是東西 or (not any((a['角色'] == '主' and a['誰'] == '空' and ('by' in a['依據']) for a in 我的))) or (not any((a['角色'] == '受' and a['誰'] == 物['號'] for a in 我的))):
        return ''
    處 = [a for a in 我的 if a['角色'] == '處' and a['誰'] in 詞 and (a['依據'] in ('in', 'on', 'at', 'near', 'under', 'inside', 'beside', 'behind', 'along', 'by', 'outside', 'around', 'beneath', 'above', 'next to'))]
    if len(處) != 1 or {a['角色'] for a in 我的} - {'主', '受', '處', '時'} or any((d['修'].lower() in ('more', 'other', 'extra', 'additional', 'fewer', 'less', 'another', 'new') for d in 語.取欄(底, '修'))):
        return ''
    提過的 = [x.lower().split()[-1] for x in 提過的 if x]
    if 詞[處[0]['誰']]['原字'].lower() in 提過的 and any((_同一種(物['原形'], x) for x in 提過的)):
        return ''
    起, 尾, 動位 = (int(數['位']), int(物['位']) + len(物['原字']), int(動['位']))
    後 = 句[動位 + len(動['原字']):].rstrip('.')
    if not (m := re.match(f"\\s+{處[0]['依據']}\\s+[^,]*", 後)) or not 句[起:尾].strip() or 尾 > 動位:
        return ''
    前 = 句[:起].strip().rstrip(',') if 句[:起].lower().split()[:1] != ['there'] else ''
    頭 = f'{前}, there' if 前 else 'There'
    return f"{頭} {('was' if 物['單複'] == '單' else 'were')} {句[起].lower()}{句[起 + 1:尾]}{m[0]}."

def 有幾個(句: str, 底: list, 數過的: list, 有人坐: bool=False) -> str:
    們 = _數的(底)
    if len(們) != 1 or 句.endswith('?') or any((語.種類(x) not in _看得懂的行 for x in 底)):
        return ''
    數, 詞 = 們[0]
    if not 詞 or 數['怎麼跟'] != '幾個' or (not re.fullmatch('[0-9]+', 數['值'])) or (int(數['值']) < 2) or (詞['型別'] in _不是東西) or (詞['單複'] != '多'):
        return ''
    動們 = 語.取欄(底, '動')
    if not 動們 or any((d['情形'] != '發生' for d in 動們)) or (not any((a['誰'] == 詞['號'] and (a['角色'] == '主' or '被動' in a['依據']) for a in 語.取欄(底, '角')))):
        return ''
    from 基本.查 import 動作類
    if 有人坐 and 詞['型別'] in ('人', '一群人') and any((動作類(d['原形']) == '移動' for d in 動們)):
        return ''
    if 詞['原形'].split()[-1] in ('one', 'ones', 'other', 'others'):
        return ''
    起, 尾 = (int(數['位']), int(詞['位']) + len(詞['原字']))
    段 = 句[起:尾]
    if 起 != 0 or len(段.split()) > 3 or re.search('(?i)[,;]', 段) or any((d['修'].lower() in ('more', 'other', 'extra', 'additional', 'fewer', 'less') for d in 語.取欄(底, '修'))):
        return ''
    return '' if any((_同一種(詞['原形'], x) for x in 數過的)) else f'There are {段[0].lower()}{段[1:]}{_在哪(句, 底)}.'

def _在哪(句: str, 底: list) -> str:
    詞 = {d['號']: d for d in 語.取欄(底, '詞')}
    處 = [a for a in 語.取欄(底, '角') if a['角色'] == '處' and a['誰'] in 詞]
    if len(處) != 1 or 處[0]['依據'] not in ('in', 'on', 'inside'):
        return ''
    那 = 詞[處[0]['誰']]
    位, 介 = (int(那['位']), 處[0]['依據'])
    起 = 句[:位].rfind(f' {介} ')
    if 起 < 0 or 句[位 + len(那['原字']):].strip(' .') or (not 1 < len(句[起:位].split()) <= 4):
        return ''
    return f" {('in' if 介 == 'inside' else 介)}{句[起 + 1 + len(介):位 + len(那['原字'])]}"

def 問有幾個(問句: str, 底: list, 說過的動詞: set, 說過的字: set) -> str:
    動們 = [d for d in 語.取欄(底, '動') if d['原形'] not in ('do', 'be', 'must', 'need', 'have')]
    數 = [n for n in 語.取欄(底, '數')]
    詞 = {d['號']: d for d in 語.取欄(底, '詞')}
    if len(動們) != 1 or len(數) != 1 or 數[0]['值'] != 'x' or (數[0]['跟'] not in 詞) or (動們[0]['原形'] in 說過的動詞):
        return ''
    動, 物 = (動們[0], 詞[數[0]['跟']])
    if not (m := re.match(f"How many (?P<物>(?:[a-z-]+ )*?{re.escape(物['原字'])}) ", 問句)) or re.search('(?i)\\b(?:more|other|each|every|than|still|left)\\b', 問句):
        return ''
    if 動['情形'] == '必須' and any((x['號'] == 動['號'] and x['角色'] == '受' and (x['誰'] == 物['號']) for x in 語.取欄(底, '角'))):
        return f"How many {m['物']} are needed?"
    主 = any((x['號'] == 動['號'] and x['角色'] == '主' and (x['誰'] == 物['號']) for x in 語.取欄(底, '角')))
    尾 = 問句[int(動['位']) + len(動['原字']):].strip(' ?')
    if not 主 or 動['時態'] != '現在' or 動['情形'] != '發生' or (not re.match('(?:in|on|at)\\b', 尾)):
        return ''
    if not (地 := [w for w in re.findall('[a-z]+', 尾.lower())[1:] if w not in ('the', 'a', 'an', 's')]) or not {*地} <= 說過的字:
        return ''
    return f"How many {m['物']} are there {尾}?"
_還在 = ('stay', 'remain', 'keep')

def 問還在那裡(問句: str, 底: list, 說過的動詞: set, 說過的字: set) -> str:
    動們 = [d for d in 語.取欄(底, '動') if d['原形'] not in ('do', 'be')]
    數, 詞 = (語.取欄(底, '數'), {d['號']: d for d in 語.取欄(底, '詞')})
    if not 1 <= len(動們) <= 2 or len(數) != 1 or 數[0]['值'] != 'x' or (數[0]['跟'] not in 詞) or any((d['時態'] != '現在' and d['原形'] not in 說過的動詞 for d in 動們)):
        return ''
    物, 動 = (詞[數[0]['跟']], 動們[-1])
    if not (m := re.match(f"How many (?P<物>(?:[a-z-]+ )*?{re.escape(物['原字'])}) (?P<是>are )?(?P<還>still )?", 問句)) or re.search('(?i)\\b(?:more|other|each|every|than|left)\\b', 問句):
        return ''
    留 = 動們[0]['原形'] in _還在 and (not m['是'])
    尾 = 問句[int(動['位']) + len(動['原字']):].strip(' ?')
    if 留 and len(動們) == 1 and (尾 == 'behind'):
        return f"How many {m['物']} are left?"
    今 = 尾.endswith(' now')
    處 = [a for a in 語.取欄(底, '角') if a['號'] == 動['號'] and a['角色'] in ('處', '到', '對') and (a['誰'] in 詞)]
    if not (留 or m['還'] or 今) or (動['原形'] not in 說過的動詞 and (not (留 and len(動們) == 1))) or len(處) != 1:
        return ''
    地 = 尾.removesuffix(' now')
    介, _, 那 = 地.partition(' ')
    if 介 not in ('in', 'on', 'at', 'to') or not 那 or (not {w for w in re.findall('[a-z]+', 那.lower())} - {'the', 'a', 'an', 's'} <= 說過的字):
        return ''
    return f"How many {m['物']} are there {('at' if 介 == 'to' else 介)} {那} now?"

def 記一筆(句: str, 底: list, 說: str='') -> str:
    if 說 and 說 == 放在那(句, 底, ()):
        return 語.行('丟', 句, '怎麼放的不用記，只記那裡有幾個', 名)
    動 = '、'.join(dict.fromkeys((d['原形'] for d in 語.取欄(底, '動') if d['原形'] != 'be'))) or 'be'
    return 語.行('丟', 句, f"{動} 沒教過，只記有 {_數的(底)[0][0]['值']} 個", 名)

def 只是重複(行們: list, 答, 問底: list) -> str:
    問動 = {d['原形'] for d in 語.取欄(問底, '動')} - {'be', 'do', 'have'}
    for d in 語.取欄(行們, '丟'):
        if d['誰'] == 名 and (m := re.fullmatch('(.+) 沒教過，只記有 (\\d+) 個', d['為什麼'])) and (m[2] == str(答)) and (not {*m[1].split('、')} & 問動):
            return f'{m[1]} 是多了還是少了，還沒學過'
    return ''
