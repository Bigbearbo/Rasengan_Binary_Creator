# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 詞形
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本.查 import 字式

@lru_cache(None)
def 字表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _去的地方(行: list, 動號: str) -> list:
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    return [(詞[r['誰']]['原形'].lower(), int(詞[r['誰']]['位']) + len(詞[r['誰']]['原字']), r['依據']) for r in 語.取欄(行, '角') if r['號'] == 動號 and r['角色'] == '到' and (r['誰'] in 詞) and (詞[r['誰']]['型別'] != '人') and 詞[r['誰']]['位'].isdigit()]

def 各帶去(句: str) -> list:
    if 句.rstrip().endswith('?') or not 句.isascii():
        return []
    import 接基本行
    行 = 接基本行.基本行(句)
    動們, 段們 = ({d['號']: d for d in 語.取欄(行, '動')}, 語.取欄(行, '段'))
    if len(段們) < 2 or len(段們) != len(動們) or any((x['動'] not in 動們 or 動們[x['動']]['情形'] != '發生' for x in 段們)) or {d['原形'].lower() for d in 動們.values()} - {*字表()['帶著去']}:
        return []
    角 = 語.取欄(行, '角')
    主 = [{r['誰'] for r in 角 if r['號'] == x['動'] and r['角色'] == '主'} for x in 段們]
    if any((len(m) != 1 for m in 主)) or len({*map(frozenset, 主)}) != len(主) or any((r['角色'] not in ('主', '受', '到') for r in 角 if r['號'] in 動們)) or any((not any((r['號'] == x['動'] and r['角色'] == '受' for r in 角)) for x in 段們)):
        return []
    去 = [_去的地方(行, x['動']) for x in 段們]
    有到 = [any((r['號'] == x['動'] and r['角色'] == '到' for r in 角)) for x in 段們]
    if sum(map(bool, 去)) != 1 or 有到 != [bool(x) for x in 去]:
        return []
    import 拆兩句
    (_, 末, 介), = next((x for x in 去 if x))
    if any(('、' in x['字在哪'] for x in 段們)):
        return []
    格 = [tuple(map(int, x['字在哪'].split('-'))) for x in 段們]
    起 = next((a for (a, _), x in zip(格, 去) if x))
    介位 = 句.lower().rfind(f' {介.lower()} ', 起, 末)
    if 介位 < 0:
        return []
    return 拆兩句.寫(句, *([(a, b)] if x else [(a, b), ' ', (介位 + 1, 末)] for (a, b), x in zip(格, 去)))

def _問的地方(看) -> tuple:
    import 事實_升降
    import 接基本行
    行 = 接基本行.基本行(事實_升降.原問句(看))
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    說 = [詞[r['誰']] for r in 語.取欄(行, '角') if r['角色'] in ('處', '到', '內') and r['誰'] in 詞]
    return ({d['原形'].lower() for d in 說}, {d['原形'].lower() for d in 說 if d['型別'] in ('地方', '組織', '一群人', '活動')})

def _帶去的(g: list, 看) -> bool:
    提過 = 看.提過
    return g[0] == '移轉' and 看.動詞(g) in 字表()['帶著去'] and (g[3] in 提過) and (g[4] in 提過) and (提過[g[3]].類 == '人') and (提過[g[4]].類 not in ('人', '動物'))

def 還是他的(f: list, 看) -> list | None:
    if f[0] != '移轉' or 看.問:
        return None
    from 事實種類 import 分不清, 題目沒說
    事們 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    問的人 = {q for g in 事們 if {'x', '-x'} & {str(v) for v in g} for p, _ in 看.帳格(g) for q in str(看.換(p, 看.帳.填)).split('+')}
    if f[4] == '外' and (帶 := [g for g in 事們 if g[4] == f[3] and g[5] == f[5] and _帶去的(g, 看) and (int(g[2][1:]) < int(f[2][1:]))]) and (f[3] not in 問的人) and 問的人 & {g[3] for g in 帶}:
        if any((g[0] == '量' and g[3] == f[3] and (g[4] == f[5]) for g in 事們)):
            return None
        if len({g[3] for g in 帶}) > 1:
            raise 分不清(題目沒說(f'{看.叫(f[3])} 少掉的 {看.叫(f[5])} 是誰帶去的，沒說'))
        return [[*f[:3], 帶[0][3], *f[4:]]]
    if not _帶去的(f, 看) or f[3] not in 問的人 or f[4] in 問的人:
        return None
    誰, 處 = f[3:5]
    處名, (問處, 問的地) = ({*看.提過[處].字.lower().split()}, _問的地方(看))
    早有 = any((g[1] != f[1] and int(g[2][1:]) <= int(f[2][1:]) and (g[0] == '量' and g[3] == 誰 and (g[4] == f[5]) or (g[0] in ('移轉', '取分') and 誰 in g[3:5] and (g[5] == f[5]) and (not (_帶去的(g, 看) and g[3:5] == f[3:5])))) and (not {'x', '-x'} & {str(v) for v in g}) for g in 事們))
    if not 早有:
        if 問的地 and (not 問處 & 處名):
            raise 分不清(題目沒說(f'{看.叫(誰)} 帶到 {看.叫(處)} 的那些，在別的地方有幾個，沒說'))
        return [[*f[:3], '外', 誰, *f[5:]]]
    if not 問處 and {'合計', '擁有'} & {*看.問法} and ('剩下' not in 看.問法):
        return []
    if 處名 & 問處:
        raise 分不清(f'{看.叫(誰)} 本來就有的和帶到 {看.叫(處)} 的，還不會分開算')
    return None

def 只看那裡(表上: list, 問: list, 看) -> tuple:
    提過 = 看.提過
    if 問[0] != '量' or len(問) != 6 or 問[3] not in 提過:
        return (表上, 問)
    帶 = [f for f in 表上 if f[0] == '移轉' and f[5] == 問[4] and _帶去的(f, 看)]
    那樣 = [f for f in 表上 if f[0] in ('量', '移轉') and f[4 if f[0] == '量' else 5] == 問[4]]
    地 = {g[4] for g in 帶}
    if len(地) == 1 and all((f in 帶 or (f[0] == '移轉' and f[3] in 看.帳.未定 and (f[4] == '外')) for f in 那樣)):
        表上 = [[*f[:3], *地, *f[4:]] if f in 那樣 and f not in 帶 and (f[3] != '外') else f for f in 表上]
    早 = [f for f in 那樣 if 帶 and f not in 帶 and (int(f[2][1:]) <= min((int(g[2][1:]) for g in 帶))) and (f[3] == 帶[0][3] or (f[0] == '移轉' and f[4] == 帶[0][3]))]
    if not 早 or len({(g[3], g[4]) for g in 帶}) != 1:
        return (表上, 問)
    誰, 處 = 帶[0][3:5]
    if 問[3] == 誰 and {*提過[處].字.lower().split()} & _問的地方(看)[0]:
        return ([['量', f'{早[0][1]}', 't0', 誰, 問[4], '0'], *(['移轉', *f[1:3], '外', 誰, *f[5:]] if f in 帶 else f for f in 表上 if f not in 早)], 問)
    if 提過[問[3]].字.lower() in 字表()['家裡'] and (not any((問[3] in f for f in 表上))):
        return (表上, [*問[:3], 誰, *問[4:]])
    return (表上, 問)
_裡面一處 = re.compile(f"\\b(?:(?:at|on|in) the (?:very )?(?:bottom|middle|center|corner|back) of|inside(?: of)?) (?P<誰>(?:an?|the|his|her|its|their|{字式('每一個')}) (?:[a-z]+ ){{0,3}}?(?P<名>[a-z]+))(?=[.,;?]| (?:and|when|after|now)\\b)")

def 桶底就是桶裡(題: str) -> str:
    import 文法部件
    return _裡面一處.sub(lambda m: f"in {m['誰']}" if '容器' in 文法部件.型別(m['名']) else m[0], 題) if ' of ' in 題 or ' inside' in 題 else 題
_原路 = '(?:(?:along |on |by |down |up |over )?the same (?:path|trail|route|way|road|track|street|hill|course|river)\\b)'
_走回去 = re.compile(f'\\b(?P<動>[a-z]+) (?:back (?:(?:(?:down|up|over|out|across) )?{_原路}|(?:down|up|over|out|across)(?= (?:at|in|for|the same|on|\\d)\\b|[.,;?]))|{_原路} back(?: (?:down|up|over))?)')

def 走回去(題: str) -> str:
    from 基本.查 import 動作類
    return _走回去.sub(lambda m: f"{m['動']} back" if 動作類(詞形.動詞原形(m['動']) or m['動']) == '移動' else m[0], 題) if ' back ' in 題 else 題
_擺在 = re.compile('(?:(?<=^)|(?<=[.!?] ))(?P<介>In|On|Inside|Under|At|Beside|Near|Behind|Along) (?P<甲>(?:an?|the|his|her|their) [a-z ]+?),? (?P<群>\\d+ (?:[a-z]+ ){1,3}?(?:of [a-z]+ )?)(?P<是>are|were) (?P<怎>[a-z]+ing)(?P<又> (?:in|on|under) (?:an?|the) (?!(?:bottom|row|line)\\b)[a-z ]+)?(?: (?:on|at) the bottom| inside| there| in (?:neat |straight |long )?(?:rows|a row|a line|line|stacks|piles))?(?=\\.)')

def 擺在那裡(題: str) -> str:
    from .一進一出 import 待著的樣子

    def 換(m):
        又 = (m['又'] or '').strip()
        if not 待著的樣子(m['怎']) or (又 and m['介'] in ('In', 'On', 'Inside', 'Under')):
            return m[0]
        介 = m['介'].lower()
        return f"There {m['是']} {m['群']}{又 or ('in' if 介 == 'inside' else 介) + ' ' + m['甲']}"
    return _擺在.sub(換, 題) if re.search('\\d+ [a-z ]+ (?:are|were) [a-z]+ing\\b', 題) else 題
_拿去做 = re.compile('(?P<前>\\b(?:are|were|is|was) (?P<動>[a-z]+)(?: (?:out|away|off|up))?) for (?:an?|the|his|her|their) [a-z]+(?: [a-z]+)?(?=\\.)')
_先說拿去做 = re.compile('(?P<前>\\b(?P<動>[A-Za-z]+) (?:out|away|off|up)) for (?:an?|the|his|her|their) [a-z]+(?= (?:are|were) (?:\\d+|[a-z]+) )')

def 拿去做什麼(題: str) -> str:
    from 基本.查 import 動作類
    import 文法部件

    def 換(m):
        末 = m[0].split()[-1]
        return m['前'] if 動作類(詞形.動詞原形(m['動'].lower()) or m['動'].lower()) in ('移動', '拿到', '用掉', '交出去', '放') and len(re.findall(f'\\b{末}', 題)) == 1 and (not {'時間', '錢', '人', '度量'} & {*文法部件.型別(末)}) else m[0]
    if ' for ' not in 題:
        return 題
    return _拿去做.sub(換, _先說拿去做.sub(換, 題))

def 待在那裡(行: list) -> list:
    from 基本.查 import 動作類, 數是
    角, 詞 = (語.取欄(行, '角'), {d['號']: d for d in 語.取欄(行, '詞')})
    空的 = [r for r in 角 if r['角色'] == '主' and r['誰'] == '空' and (r['寫的'] == '那裡有')]
    if len(空的) != 1:
        return 行
    有 = 空的[0]['號']
    物 = {r['誰'] for r in 角 if r['號'] == 有 and r['角色'] == '受'}
    做 = [c['號'] for c in 語.取欄(行, '連') if c['怎麼連'] == '形容' and c['對誰'] in 物]
    動 = {d['號']: d['原形'] for d in 語.取欄(行, '動')}
    處 = [r for r in 角 if r['號'] in 做 and r['角色'] == '處' and (r['誰'] in 詞) and (r['依據'] in ('in', 'on', 'at', 'inside', 'under'))]
    if len(做) != 1 or 做[0] not in 動 or 動作類(動[做[0]]) == '移動' or (len(處) != 1) or (詞[處[0]['誰']]['單複'] != '單') or any((n['跟'] == 處[0]['誰'] and (not 數是(n, '一個')) for n in 語.取欄(行, '數'))):
        return 行
    return [語.行('角', 有, '主', 處[0]['誰'], '在那裡', '那裡有') if x.startswith(f'角｜{有}｜主｜空｜') else x for x in 行]
