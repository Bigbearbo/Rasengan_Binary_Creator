# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
from 基本.查 import 用處的字, 查行
from .集合帳 import _先後的字, 被動的樣, 記
from .試算_在裡面 import 說的是旁邊
from 常識 import 集合
from .類別卡 import _根, _硬幣, 不懂
from .總共 import 是一種
_每 = ('each', 'every', '每', '各')
_件 = {'pieces', 'items', 'articles'}

def _樣寫成修(行們: list) -> list:
    料 = 查行(行們)
    for 連 in 料.全部('連', 怎麼連='形容'):
        動, 角們 = (連['號'], 料.角.get(連['號'], []))
        樣們 = [料.字(r['誰']) for r in 角們 if r['角色'] == '樣']
        if 連['對誰'].startswith('字') or 連['對誰'] not in 料.卡 or 料.是代(連['對誰']) or (料.類.get(動) != '是') or (料.動的[動]['情形'] != '發生') or (len(樣們) != 1) or ({r['角色'] for r in 角們} != {'主', '樣'}) or (集合.換掉了嗎(樣們[0], 料.卡[連['對誰']]['原形']) is not False) or (not 集合.說樣子(樣們[0])):
            continue
        行們 = [x for x in 行們 if not (語.種類(x) in ('動', '角', '類', '連') and 語.取欄([x], 語.種類(x))[0]['號'] == 動)] + [語.行('修', 連['對誰'], 樣們[0], 料.動的[動]['位'], '修飾')]
    return 行們
_不挑的 = 用處的字('全部') | {'left', 'altogether', 'together', 'there', 'in', 'just', 'remaining', '還', '還有', '總共', '一共', '全部', '共', '剩', '剩下', '目前'}

def _問(料: 查行, k: int, 帳: 記, 有事: bool) -> tuple:
    問 = [n['跟'] for n in 料.全部('數') if n['值'] == 'x']
    樣動 = next((v for v in 料.動們 if v['情形'] in ('發生', '沒做') and ({r['角色'] for r in 料.角.get(v['號'], [])} == {'主', '樣'} and 料.類.get(v['號']) == '是' or 被動的樣(料, v))), None)
    if len(問) == 1 and len(料.動們) == 1 and 樣動 and (not 料.有字 & {'more', 'fewer', 'less', 'than'}) and (not 料.全部('沒讀')) and (not any((n['值'] != 'x' for n in 料.全部('數')))):
        return _問什麼樣(料, 問[0], 樣動, 帳)
    if len(問) != 1 or 問[0] not in 料.卡 or 問[0].startswith('字') or (料.型別(問[0]) in ('度量', '錢', '時間') and (not _硬幣(料.卡[問[0]]['原形']))):
        raise 不懂('問的不是一種東西有幾個')
    h = 問[0]
    每 = {n['位'] for n in 料.全部('數') if n['原字'].lower() in _每}
    if 料.全部('沒讀'):
        raise 不懂('問句有字沒讀到')
    那們 = {r['誰'] for r in 料.全部('角') if r['角色'] in ('主', '處')} & {d['號'] for d in 料.全部('提到') if d['怎麼'] == '前面的'}
    if any((n['值'] != 'x' and n['跟'] not in 那們 and (n['原字'].lower() not in ('a', 'an', 'the', 'both', 'all', *_每)) for n in 料.全部('數'))) or 料.有字 & {'more', 'fewer', 'less', 'than', 'did', 'other', 'own', 'owns', 'dozen', 'from', 'pair', 'pairs'}:
        raise 不懂('問的不是現在有幾個')
    if len(料.動們) != 1:
        raise 不懂('問句不只一件事')
    v = 料.動們[0]
    a, 類 = (v['號'], 料.類.get(v['號'], ''))
    分到 = {'到', '得'} if v['原形'] in ('分', '分配') or 類 == '拿到' else set()
    if 分到 & {m['修'] for m in 料.修.get(a, [])}:
        類 = '拿到'
    角 = 料.角.get(a, [])
    那裡有 = any((r['依據'] == '那裡有' for r in 角))
    if v['情形'] != '發生' or not (類 == '有' or 那裡有 or (類 == '拿到' and 每 and 帳.平分過)) or any((r['角色'] not in ('主', '受', '處', '共', '剩', '時') for r in 角)):
        raise 不懂('問的不是有幾個')
    if (漏 := [m['修'] for m in 料.修.get(a, []) if m['修'].lower() not in _先後的字 | _不挑的 | 分到]):
        raise 不懂(f'問句的 {漏[0]} 沒讀進去')
    if any((料.字(x).lower() not in ('now', 'still', 'left', 'then', '現在', '還', '後來') for x in 料.誰(a, '時'))):
        raise 不懂('問的是哪個時候，不會')
    if 帳.想過 and (料.有字 & {'left', 'still'} or 料.誰(a, '剩')):
        raise 不懂('只是想做，問的是做了以後的嗎，沒說')
    if 有事 and v['時態'] == '過去' and (not 料.有字 & {'now', 'left', 'still'}) and (not 料.誰(a, '剩')):
        raise 不懂('問的是以前還是現在，看不出來')
    主 = [x for x in 料.誰(a, '主') if x != '空' and x != h]
    if 類 == '有' and (not 主) and (not 料.誰(a, '共')) and (not (料.誰(a, '剩') and 帳.其中的)):
        raise 不懂('問誰有，看不出來')
    處 = 主 + [x for x in 料.誰(a, '處') if 那裡有]
    if len(處) > 1 and (not all((料.型別(x) == '人' for x in 處))):
        raise 不懂('問了不只一個地方')
    並 = [x for d in 料.全部('並列') for x in d['號們'].split('、')]
    只是量 = 料.字(h).lower() in _件 and len((內 := 料.誰(h, '內'))) == 1 and (料.卡[內[0]]['單複'] == '單') and (not 料.數.get(內[0])) and (集合.總稱(料.字(內[0])) or any((c.原 != (名 := _根(料.卡[內[0]]['原形'])) and 是一種(c.原, 名) for c in 帳.本.卡們)))
    if 只是量:
        h = 內[0]
        並 = []
    同問 = [h] + [x for x in 並 if x != h and h in 並 and (x in 料.卡)]
    if (沒 := [d['原字'] for x, d in 料.卡.items() if not x.startswith('字') and (not 料.是代(x)) and (x not in 處) and (x not in 同問) and (x != 問[0]) and (x not in 料.誰(a, '時')) and (not any((x in 料.誰(y, '屬') for y in 處)))]):
        raise 不懂(f'問句的 {沒[0]} 沒讀到')
    if 'and' in 料.有字 and len(同問) == 1 and (len(主) < 2):
        raise 不懂('問了兩種，只讀到一種')
    if v['原形'] == 'own':
        raise 不懂('借出去的還是他的')
    if 'both' in 料.有字 and len(主) > 1:
        raise 不懂('兩個人都有的，還是合起來，看不出來')
    說每 = lambda x: any((n['位'] in 每 for n in 料.數.get(x, [])))
    哪 = [c for x in 處 for c in (帳._底(料, k, x, h) if 說每(x) else 帳.本.認(料, k, x))] if 處 else None
    if 哪 and len(處) == len(哪) == 1 and 哪[0].單 and (哪[0].型 == '人') and (not 料.是代(處[0])) and (料.卡[處[0]]['單複'] == '多'):
        哪 = [c for c in 帳.本.卡們 if c.型 == '人' and c.單]
        if len(哪) != 2:
            raise 不懂(f'{料.字(處[0])} 有好幾個，是哪幾個看不出來')
    if any((sum((c.數 or 0 for c in 帳.本.認(料, k, x))) != int(n['值']) for x in 處 for n in 料.數.get(x, []) if x in 那們 and n['值'].isdigit())):
        raise 不懂('那幾個是哪幾個，數不對')
    if 哪 and any((c.句 == k for c in 哪)):
        raise 不懂(f'{哪[-1].原} 前面沒說過')
    if 每 and (len(哪 or []) != 1 or not any(map(說每, 處))):
        raise 不懂('問每一個，是哪一群看不出來')

    def 名(x):
        原, 樣 = (_根(料.卡[x]['原形']), 帳.本.樣子(料, x) - {'total'})
        稱 = next((s for m in sorted(樣) if (s := 集合.總稱(f'{m} {原}'))), None) or next((f'{m} {原}' for m in sorted(樣) if not any((m in c.樣 for c in 帳.本.卡們)) and any((是一種(c.原, f'{m} {原}') for c in 帳.本.卡們))), None)
        return (稱, 樣 - set(稱.split())) if 稱 and 稱 != 原 else (集合.總稱(原) or 原, 樣)
    return ([名(x) for x in 同問], 哪, bool(每), bool(料.誰(a, '剩') or 'left' in 料.有字))

def _問什麼樣(料: 查行, h, v, 帳: 記) -> tuple:
    樣們, 否 = ([料.字(x).lower() for x in 料.誰(v['號'], '樣')] or [v['原字'].lower()], v['情形'] == '沒做')
    if h not in 料.誰(v['號'], '主') + 料.誰(v['號'], '受') or not any((n['值'] == 'x' and n['原字'].lower() in ('how many', '幾', '多少') for n in 料.數.get(h, []))):
        raise 不懂('問的不是有幾個是那個樣子')
    有的 = [c for c in 帳.本.卡們 if set(樣們) & (c.樣 | c.不是樣)]
    if len(樣們) != 1 or not 有的:
        raise 不懂('問的那個樣子，前面沒說過')
    if h.startswith('字') or 料.是代(h):
        名們 = {c.原 for c in 有的}
        if len(名們) != 1:
            raise 不懂('問的是哪一種東西，看不出來')
        原, 樣 = (名們.pop(), frozenset())
    else:
        原, 樣 = (_根(料.卡[h]['原形']), 帳.本.樣子(料, h) - {'total'})
    return ([(集合.總稱(原) or 原, 樣 | {f'不:{樣們[0]}' if 否 else 樣們[0]})], None, False, 'left' in 料.有字)

def 答(題: str) -> tuple:
    import 接基本行
    import 題文正規
    from . import 傳行, 英文補格
    if 接基本行.中文題(題):
        from . import 中文補格
        前們, 問句, _ = 接基本行.中文切題(題)
        句們 = [*前們, 問句]
        基本們 = 中文補格.補([list(接基本行.基本行(x)) for x in 句們])
    else:
        句們 = 題文正規.切句(re.sub('\\b(Mr|Mrs|Ms|Dr)\\. ', '\\1 ', 題))
        基本們 = 英文補格.補([list(接基本行.基本行(x)) for x in 句們])
    if len(句們) < 2:
        return (None, '不歸它', [])
    if (旁 := 說的是旁邊(句們)):
        return (None, 旁, [])
    if any((x.rstrip().endswith(('?', '？')) for x in 句們[:-1])):
        return (None, '中間還有一個問句', [])
    if any((d['依據'] == 'between' for d in 語.取欄(基本們[-1], '角'))) and any((d['怎麼跟'] == '編號' for 行 in 基本們[:-1] for d in 語.取欄(行, '數'))):
        return (None, '問兩個號碼中間', [])
    if any((d['位'] == '' for 行 in 基本們 for d in 語.取欄(行, '動'))):
        return (None, '有省略的動作', [])
    if any((d['算什麼'] == '占多少' for d in 語.取欄(基本們[-1], '問'))):
        return (None, '問的是占多少，不是幾個', [])
    基本們 = [_樣寫成修(x) for x in 基本們]
    桌 = 傳行.傳(句們[:-1], 基本們=基本們[:-1])
    try:
        try:
            帳 = 記(基本們[:-1], 桌)
        except 不懂 as 原因:
            try:
                做 = (帳 := 記(基本們[:-1], 桌, 只記做過=True)).問做過(查行(基本們[-1]), len(句們), 只有這件=True)
            except 不懂:
                做 = None
            if 做 is None:
                raise 原因
            return (str(做), '', [r for _, _, r in 桌.行 if 語.種類(r) in ('有', '進出')] + [x for k, 行 in enumerate(基本們[:-1], 1) for x in 行 if 語.種類(x) == '數' and (k, 語.拆(x)[1]['位']) in 帳.用了])
        if (做 := 帳.問做過(查行(基本們[-1]), len(句們))) is not None:
            return (str(做), '', [r for _, _, r in 桌.行 if 語.種類(r) in ('有', '進出')] + [x for k, 行 in enumerate(基本們[:-1], 1) for x in 行 if 語.種類(x) == '數' and (k, 語.拆(x)[1]['位']) in 帳.用了])
        if (其他 := 帳.問其他的(查行(基本們[-1]), len(句們))) is not None:
            if 其他[0] is None:
                return (None, 其他[1], [])
            return (str(其他[0]), '', [r for _, _, r in 桌.行 if 語.種類(r) in ('有', '進出', '集')] + [x for k, 行 in enumerate(基本們[:-1], 1) for x in 行 if 語.種類(x) == '數' and (k, 語.拆(x)[1]['位']) in 帳.用了] + [x for x in 基本們[-1] if 語.種類(x) == '數' and 語.取欄([x], '數')[0]['值'].isdigit()])
        問們, 哪, 一個, 剩 = _問(查行(基本們[-1]), len(句們), 帳, bool(帳.扣的) or any(帳.進出.values()))
        if (疊 := [樣 for _, 樣 in 問們 if {m.removeprefix('不:') for m in 樣} & set(帳.另說)]):
            (原, 幾), = [帳.另說[m] for m in 疊[0] if m in 帳.另說] or [('', None)]
            if len(問們) != 1 or len(疊[0]) != 1 or 幾 is None or (問們[0][0] != 原) or 帳.扣的 or 帳.搬過:
                raise 不懂(f"{'、'.join(sorted(疊[0]))} 的跟別的樣子可能重疊，沒辦法算")
            return (str(幾), '', [])
        if not 查行(基本們[-1]).有字 & {'total', 'all', 'altogether'} and len({c.另外的 and c.原 for c in 帳.本.卡們 if c.另外的 and any((帳.本.算(c, 名, 樣) is not False for 名, 樣 in 問們))}) > 1:
            raise 不懂('另外說的那些算不算在裡面，看不出來')
        n, 因 = 帳.共(問們, 哪, 一個, 剩)
    except 不懂 as e:
        return (None, str(e), [])
    if n is None:
        return (None, 因, [])
    return (str(n), '', [r for _, _, r in 桌.行 if 語.種類(r) in ('有', '進出', '集')] + [x for k, 行 in enumerate(基本們[:-1], 1) for x in 行 if 語.種類(x) == '數' and (k, 語.拆(x)[1]['位']) in 帳.用了] + 帳.本.寫行([名 for 名, _ in 問們], 帳.扣的))
