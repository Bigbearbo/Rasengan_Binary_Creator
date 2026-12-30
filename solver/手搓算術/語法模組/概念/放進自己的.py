# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_誰的 = "(?:his|her|their|the|a|an|[A-Z][a-z]+'s)"
_在 = '(?:in|on|inside)'

def _料(句: str) -> tuple:
    import 螺旋語 as 語
    from 基本 import 讀
    底 = list(讀(句))
    修 = {}
    for m in 語.取欄(底, '修'):
        if m['位']:
            修[m['號']] = min(int(m['位']), 修.get(m['號'], 999))
    return (語.取欄(底, '動'), {d['號']: d for k in ('詞', '代') for d in 語.取欄(底, k)}, 語.取欄(底, '角'), {n['跟']: n for n in 語.取欄(底, '數') if n['怎麼跟'] == '幾個' and n['值'].isdigit() and n['原字'][:1].isdigit()}, 修)

def _迄(d: dict) -> int:
    return int(d['位']) + len(d['原字'])

def _有幾個在(句: str) -> list:
    動們, 詞, 角們, 數, 修 = _料(句)
    出 = []
    for v in 動們:
        自 = [r for r in 角們 if r['號'] == v['號']]
        主 = next((詞[r['誰']] for r in 自 if r['角色'] == '主' and r['誰'] in 詞), None)
        受 = next((詞[r['誰']] for r in 自 if r['角色'] == '受' and r['誰'] in 詞 and (r['誰'] in 數)), None)
        處 = next((r for r in 自 if r['角色'] == '處' and r['依據'] in ('in', 'on', 'inside') and (r['誰'] in 詞)), None)
        if v['原形'] not in ('have', 'keep', 'store') or v['情形'] != '發生' or 主 is None or (受 is None) or (處 is None):
            return []
        那 = 詞[處['誰']]
        起 = int(數[受['號']]['位'])
        幾 = 句[起:句.rfind(f" {處['依據']} ", 起, int(那['位']))] if 起 < int(受['位']) else f"{句[起:].split()[0]} {受['原字']}"
        出.append({'誰': 主, '有': v['原字'], '過去': v['時態'] == '過去', '幾': 幾, '介': 處['依據'], '處': 句[min(int(那['位']), 修.get(那['號'], 999)):_迄(那)], '迄': _迄(那)})
    return 出 if 出 and 句[max((x['迄'] for x in 出)):] == '.' else []

def _裝著(句: str) -> tuple:
    動們, 詞, 角們, 數, 修 = _料(句)
    主 = next((詞[r['誰']] for r in 角們 if 動們 and r['號'] == 動們[0]['號'] and (r['角色'] == '主') and (r['誰'] in 詞)), None)
    if len(動們) != 1 or 動們[0]['原形'] != 'hold' or 動們[0]['情形'] == '能' or 動們[0]['原字'].endswith('ing') or (主 is None) or 主['原字'][:1].isupper() or (not any((r['號'] == 動們[0]['號'] and r['角色'] == '受' and (r['誰'] in 數) for r in 角們))):
        return ()
    if any((詞[r['誰']].get('型別') == '度量' for r in 角們 if r['角色'] == '受' and r['誰'] in 詞)):
        return ()
    起 = int(動們[0]['位'])
    return (句[min(int(主['位']), 修.get(主['號'], 999)):_迄(主)], f"{句[:起]}{('had' if 動們[0]['時態'] == '過去' else 'has')}{句[_迄(動們[0]):]}")

def _裡面本來有(句: str) -> tuple:
    動們, 詞, 角們, 數, 修 = _料(句)
    處 = next((r for r in 角們 if 動們 and r['號'] == 動們[0]['號'] and (r['角色'] in ('到', '處')) and (r['誰'] in 詞) and (詞[r['誰']]['號'][:1] != '代')), None)
    if 處 is None or 動們[0]['原形'] not in ('add', 'put', 'place'):
        return ()
    後動 = [v['號'] for v in 動們[1:] if any((r['號'] == v['號'] and r['角色'] == '主' and (r['誰'] == 處['誰']) for r in 角們))]
    裝 = next((詞[r['誰']] for r in 角們 if r['誰'] in 詞 and r['誰'] in 數 and (r['號'] == 處['誰'] and r['角色'] in ('內', '帶') or (r['號'] in 後動 and r['角色'] == '受'))), None)
    那 = 詞[處['誰']]
    if 裝 is None or 句[_迄(裝):] != '.':
        return ()
    起 = min(int(那['位']), 修.get(那['號'], 999))
    介位 = 句.rfind(f" {處['依據']} ", 0, 起)
    return (句[起:_迄(那)], 句[int(數[裝['號']]['位']):_迄(裝)], 句[:介位], 處['依據']) if 介位 > 0 else ()

def 照題(題: str) -> str:
    import 接基本行
    問地方 = re.search(f'(?i)\\bhow many\\b[^.?]*\\b{_在} {_誰的} |\\bhow many\\b[^.?]*\\b(?:does|do|did) {_誰的} [a-z ]+(?:have|hold|contain)\\b', 題)
    問別的 = re.search('\\bHow many [a-z ]+ (?:does|do|did) [A-Za-z ]+ (?:give|get|receive|sell|lose|use|eat)\\b[^.?]*\\?$', 題)
    if 接基本行.中文題(題) or (not 問地方 and (not 問別的)):
        return 題
    import 文法部件
    import 題文正規
    from . import 容量
    *身, 問 = 題文正規.切句(容量.照題(題))
    出, 處們, 主人 = ([], [], '')
    for k, 句 in enumerate(身):
        在們 = _有幾個在(句)
        if 在們 and '人' in 在們[0]['誰'].get('型別', '') and 在們[0]['誰']['原字'].islower():
            在們 = []
        if 在們 and any((_放過(身[k + 1:], x['處']) for x in 在們)):
            出 += [f"There {('were' if x['過去'] else 'are')} {x['幾']} {x['介']} the {x['處']}." for x in 在們]
            處們 += [x['處'] for x in 在們]
            主人 = 在們[0]['誰']['原字'] if 在們[0]['誰']['原字'][:1].isupper() and 在們[0]['誰']['號'][:1] != '代' else ''
        elif (裝 := _裝著(句)) and _是地方(文法部件, 裝[0]) and _放過(身[k + 1:], 裝[0]):
            出.append(裝[1])
            處們.append(裝[0])
        elif (本 := _裡面本來有(句)) and _是地方(文法部件, 本[0]) and re.search(f'\\b{本[0]}\\b', 問):
            出 = [f'There are {本[1]} in the {本[0]}.', *出, f'{本[2]} {本[3]} the {本[0]}.']
            處們.append(本[0])
        else:
            出.append(_叫名字(句, 主人) if 主人 else 句)
            主人 = '' if 出[-1] != 句 else 主人
    處們 = [x for x in 處們 if len({w.lower() for w in re.findall(f"\\b(his|her|their|[A-Z][a-z]+'s) {x}\\b", 題)}) <= 1]
    if len(處們) != len([*filter(None, 處們)]) or not 處們 or (not 問別的 and (not any((re.search(f'\\b(?:in|on|inside|to|into|onto) {_誰的} ', s) for s in [問])))):
        return 題
    新 = ' '.join([*出, 問])
    新 = re.sub('\\b(\\d+|all) of the (?:borrowed|new|bought|collected) [a-z]+s(?= (?:in|into|on|onto|to|inside) )', '\\1 of them', 新)
    新 = re.sub('\\b(borrows|borrowed)(?= \\d+ [a-z]+(?: and |\\.))', lambda m: 'gets' if m[1] == 'borrows' else 'got', 新)
    for x in 處們:
        新 = re.sub(f"\\b(?:his|her|their|[A-Z][a-z]+'s) {x}\\b", f'the {x}', 新)
    return 新

def _叫名字(句: str, 名: str) -> str:
    _, 詞, 角們, 數, _ = _料(句)
    有 = next((int(d['位']) for d in 詞.values() if d['原字'] == 名), None)
    代們 = sorted((d for 號, d in 詞.items() if 號.startswith('代') and '單' in d['線索'].split() and ('人' in d['線索'].split())), key=lambda d: int(d['位']))
    收 = {r['誰'] for r in 角們 if r['角色'] == '到' and r['依據'] == '兩個受詞'}
    if 有 is not None:
        代們 = [d for d in 代們 if d['號'] in 收 and int(d['位']) < 有]
    if not 代們:
        return 句
    那 = 代們[0]
    屬 = any((r['角色'] == '屬' and r['誰'] == 那['號'] for r in 角們))
    return f"{句[:int(那['位'])]}{名}{(chr(39) + 's' if 屬 else '')}{句[_迄(那):]}"

def _是地方(文法部件, 處: str) -> bool:
    尾 = 處.split()[-1]
    return bool({'容器', '地方'} & {*文法部件.型別(尾)}) or 尾 in ('collection', 'album', 'shelf', 'desk', 'table', 'pile', 'stack', 'set', 'display', 'bank')

def _放過(後們: list, 處: str) -> bool:
    import 螺旋語 as 語
    from 基本 import 讀
    from . import 動作
    from .成對動作 import _收放
    for 句 in 後們:
        動們, 詞, 角們, _, 修 = _料(句)
        到 = {r['號'] for r in 角們 if r['角色'] in ('到', '處') and r['誰'] in 詞 and (句[min(int(詞[r['誰']]['位']), 修.get(r['誰'], 999)):_迄(詞[r['誰']])] == 處)}
        if not 到:
            continue
        if any((d['哪種'] == '放' for d in 語.取欄(讀(句), '類') if '哪種' in d)) or any((d['原形'] in ('store', 'put', 'place', *_收放) or 動作.看(d['原形']).哪種 == '放' for d in 動們)):
            return True
    return False
