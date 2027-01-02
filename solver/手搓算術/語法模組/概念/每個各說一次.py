# -*- coding: utf-8 -*-
import 拆兩句
import 接基本行
import 螺旋語 as 語
import 詞形
兩個都 = 'both'

def _每一個(行們: list) -> list:
    return [d for d in 語.取欄(行們, '用處') if d['哪種'] == '每一個' and d['位']]

def _有幾個的群(行們: list) -> dict:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞') if d['位']}
    return {d['跟']: (詞[d['跟']], d) for d in 語.取欄(行們, '數') if d['位'] and d['跟'] in 詞 and (詞[d['跟']]['單複'] == '多') and (詞[d['跟']]['型別'] not in ('錢', '度量', '時間')) and (d['值'].isdigit() and int(d['值']) > 1 or d['值'] == 兩個都)}

def _兩句(句: str, 詞: dict, 數: dict, 後塊: list, 止: int=0) -> list:
    先, 後 = 拆兩句.寫(句, [*_有幾個那句(句, 詞, 數, 止), '.'], 後塊)
    位 = int(數['位'])
    return [(先[0], [*先[1], *([('值', '2', 位)] if 數['值'] == 兩個都 else []), ('就是有幾個', 數['原字'], 位)]), 後]

def _有幾個那句(句: str, 詞: dict, 數: dict, 止: int=0) -> list:
    迄 = int(數['位']) + len(數['原字'])
    幾 = 'two' if 數['值'] == 兩個都 else (int(數['位']), 迄)
    return ['There are ', 幾, (迄, 止 or int(詞['位']) + len(詞['原字']))]

def _形容詞加單數(句: str, 詞: dict, 數: dict) -> str:
    return 句[int(數['位']) + len(數['原字']):int(詞['位'])].strip() + (' ' if 句[int(數['位']) + len(數['原字']):int(詞['位'])].strip() else '') + 詞['原形']

def _單數動詞(動: dict) -> str:
    原 = 動['原字']
    if 動['情形'] not in ('發生', '') or 動['時態'] != '現在' or 原.lower() != 動['原形']:
        return {'are': 'is', 'were': 'was'}.get(原.lower(), 原)
    return 詞形.動詞變化(原.lower())['三']

def 拆(句: str) -> list:
    if 'x' in 句.split() or 句.rstrip().endswith('?'):
        return []
    行們 = 接基本行.基本行(句)
    每們 = [d for d in _每一個(行們) if d['原字'].lower() == 'each']
    動們 = [d for d in 語.取欄(行們, '動') if d['位']]
    群們 = _有幾個的群(行們)
    if len(每們) != 1 or len(動們) != 1 or (not 群們):
        return []
    起, 動, 尾 = (int(每們[0]['位']), 動們[0], len(句))
    止 = 起 + len('each')
    角 = [r for r in 語.取欄(行們, '角') if r['號'] == 動['號']]
    if 句[止:止 + 4] == ' of ':
        後 = [(詞, 數) for 詞, 數 in 群們.values() if int(數['位']) > 止 and 句[止 + 4:int(數['位'])].strip() in ('', 'the', 'these', 'those')]
        if len(後) != 1:
            return []
        詞, 數 = 後[0]
        return _兩句(句, 詞, 數, [(0, 止), ' ' + _形容詞加單數(句, 詞, 數), (int(詞['位']) + len(詞['原字']), 尾)])
    if 句[止:止 + 1] not in ('.', ' ', ',') or any((int(d['位']) == 止 + 1 for d in 語.取欄(行們, '詞') if d['位'] and d['單複'] == '單')):
        return []
    主們 = [r['誰'] for r in 角 if r['角色'] == '主' and r['誰'] in 群們 and (int(群們[r['誰']][0]['位']) < int(動['位']))]
    收們 = [r['誰'] for r in 角 if r['角色'] == '到' and r['誰'] in 群們]
    受們 = [r['誰'] for r in 角 if r['角色'] == '受' and r['誰'] in 群們]
    前詞 = next((d for d in 語.取欄(行們, '詞') if d['位'] and int(d['位']) + len(d['原字']) + 1 == 起), None)
    if 受們 and 前詞 and (前詞['型別'] in ('錢', '度量')) and (起 > int(動['位'])):
        return []
    if len(主們) + len(收們) != 1:
        return []
    詞, 數 = 群們[(主們 or 收們)[0]]
    去 = lambda 甲, 乙: [(甲, 起 - 1), (止, 乙)] if 甲 < 起 <= 乙 else [(甲, 乙)]
    if 收們:
        後起 = int(詞['位']) + len(詞['原字'])
        return _兩句(句, 詞, 數, [(0, int(數['位'])), 'each ' + _形容詞加單數(句, 詞, 數), *去(後起, 尾)])
    if 句[:int(數['位'])].strip() not in ('', 'The'):
        return []
    詞止, 動起 = (int(詞['位']) + len(詞['原字']), int(動['位']))
    中 = 句[詞止:起 - 1].strip() if 詞止 < 起 < 動起 else ''
    前 = (句[詞止:動起].replace('each', '') if 詞止 < 起 < 動起 else 句[詞止:動起]).strip()
    if 中 and 中 != 前:
        return []
    if not 中 and 前.startswith('of ') and any((r['角色'] == '內' and r['號'] == 詞['號'] or (r['角色'] == '屬' and r['號'] == 詞['號']) for r in 語.取欄(行們, '角'))):
        return _兩句(句, 詞, 數, [f'Each {_形容詞加單數(句, 詞, 數)} ' + _單數動詞(動), *去(動起 + len(動['原字']), 尾)], 詞止 + len(句[詞止:動起].rstrip()))
    return _兩句(句, 詞, 數, [f'Each {_形容詞加單數(句, 詞, 數)} ' + (前 + ' ' if 前 else '') + _單數動詞(動), *去(動起 + len(動['原字']), 尾)])
