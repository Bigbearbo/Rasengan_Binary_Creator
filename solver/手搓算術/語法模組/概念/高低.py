# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from .傳行 import 清憑
我 = '高低'

@lru_cache(None)
def 字表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

@lru_cache(None)
def 升降(動: str, 刻: str) -> int:
    from 詞網帳 import wn
    from . import 價錢
    表 = 字表()
    if 動 in 表['升'][刻]:
        return 1
    if 動 in 表['降'][刻]:
        return -1
    if (向 := 價錢.向(動, True)):
        return 1 if 向 == '漲' else -1
    for s in wn.synsets(動, 'v')[:2]:
        上 = {y.name() for p in s.hypernym_paths() for y in p}
        if 上 & {'rise.v.01', 'ascend.v.01'}:
            return 1
        if 上 & {'descend.v.01', 'fall.v.01'}:
            return -1
    return 0

def _往哪(行們, 動, 刻: str) -> int:
    from . import 價錢
    if (v := 升降(動['原形'], 刻)):
        return v
    向們 = {價錢.向(w) for w in [d['修'].lower() for d in 語.取欄(行們, '修') if d['號'] == 動['號']] + [d['原字'].lower() for d in 語.取欄(行們, '字') if int(動['位']) < int(d['位'] or 0) < int(動['位']) + len(動['原字']) + 6] if w in ('up', 'down')}
    return 0 if len(向們) != 1 or 動['原形'] not in 字表()['看後面'] else 1 if 向們 == {'漲'} else -1

class _不懂(Exception):
    pass

def _刻度(行們, 詞們) -> tuple:
    import 詞形
    名 = {d['原形'] for d in 詞們.values()} | {詞形.幹(w) or w for d in 語.取欄(行們, '字') if (w := d['原字'].lower()).startswith('degree')}
    for 刻, 們 in 字表()['刻度'].items():
        if 名 & set(們):
            return (刻, True)
    零 = any((d['原字'].lower() in 字表()['零點'] for 種 in ('字', '詞') for d in 語.取欄(行們, 種))) and any((d['角色'] == '處' for d in 語.取欄(行們, '角')))
    for 刻, 們 in 字表()['單位'].items():
        if 名 & set(們):
            return (刻, 零 and 刻 != '存款')
    return ('', False)

def 讀(行們) -> list:
    詞們 = {d['號']: d for d in 語.取欄(行們, '詞')}
    刻, 點名 = _刻度(行們, 詞們)
    if not 刻:
        return []
    try:
        return _讀(行們, 詞們, 刻, 點名)
    except _不懂 as e:
        return [語.行('不懂', 我, str(e), '')]

def _讀(行們, 詞們, 刻, 點名) -> list:
    表 = 字表()
    動們, 角們 = (語.取欄(行們, '動'), 語.取欄(行們, '角'))
    數們 = [d for d in 語.取欄(行們, '數') if d['原字'].lower() not in ('a', 'an')]
    問 = [d for d in 數們 if d['值'] == 'x']
    數們 = [d for d in 數們 if d['值'] != 'x']
    if not 問 and (not 數們):
        return [] if not 點名 else [語.行('不懂', 我, '說到刻度，可是沒說多少', '')]
    單們 = [d for d in 詞們.values() if d['原形'] in 表['單位'][刻]]
    有向 = [(d, v) for d in 動們 if (v := _往哪(行們, d, 刻))]
    它 = [d for d in 語.取欄(行們, '代') if d['原字'].lower() == 'it']
    點名 = 點名 or (刻 != '存款' and any((d['值'].startswith('-') for d in 數們))) or (刻 == '溫度' and bool(它) and ({d['原形'] for d in 動們} == {'be'}))
    if not 點名 and (not 有向):
        return []
    if any((d['情形'] not in ('發生', '沒說') for d in 動們)) or any((d['角色'] == '每' for d in 角們)) or any((d['哪種'] == '每一個' for d in 語.取欄(行們, '用處'))):
        raise _不懂('沒發生、或說每次多少，還不會')
    if (旁 := [d['原字'] for d in 動們 if not _往哪(行們, d, 刻) and d['原形'] not in 表['在']]):
        raise _不懂(f'{旁[0]} 這件事讀不懂')
    for d in 數們:
        try:
            F(d['值'])
        except ValueError:
            raise _不懂(f"{d['原字']} 沒說是多少") from None
    if 問:
        return _問(行們, 刻, 詞們, 有向, 數們)
    單 = {d['原形'] for d in 單們} or ({'dollar'} if 刻 == '存款' and any(('$' in d['原字'] for d in 數們)) else {'degree'} if 刻 == '溫度' and 點名 else set())
    if len(單) != 1:
        raise _不懂('單位沒說，或不只一種')
    單 = {'money': 'dollar'}.get((x := 單.pop()), x)
    全字 = {d['原字'].lower(): int(d['位']) for 種 in ('字', '詞') for d in 語.取欄(行們, 種) if d['位']}
    零數 = [d for d in 數們 if d['原字'].lower() == 'zero' and d['值'] == '0']
    數們 = [d for d in 數們 if d not in 零數] or 零數
    零數 = [d for d in 零數 if d not in 數們]
    if any(('/' in d['值'] and '/' not in d['原字'] and ('.' not in d['原字']) or d['怎麼跟'] in ('幾成', '倍', '第幾', '次數') for d in 數們)):
        raise _不懂('說的是幾成、幾倍、第幾')
    下上 = [d['依據'].lower() for d in 角們 if d['角色'] == '處' and d['依據'].lower() in 表['零點下'] + 表['零點上'] and ((詞們.get(d['誰']) or next((z for z in 語.取欄(行們, '字') if z['號'] == d['誰']), {'原字': ''}))['原字'].lower() in 表['零點'])]
    if set(下上) & set(表['零點下']) and set(下上) & set(表['零點上']):
        raise _不懂('在上面又在下面')
    零下 = bool(set(下上) & set(表['零點下']))
    if not 下上 and set(全字) & {*表['零點下'], *表['零點上']}:
        raise _不懂('在什麼上面、下面，沒讀到')
    if 有向:
        if len(有向) != len(數們) or 下上 or len(動們) != len(有向):
            raise _不懂('升降幾次、各多少，對不起來')
        if any((d['角色'] == '到' and d['誰'] in {n['跟'] for n in 數們} for d in 角們)):
            raise _不懂('升到、降到多少，還不會')
        順 = sorted(有向, key=lambda x: int(x[0]['位']))
        數順 = sorted(數們, key=lambda d: int(d['位']))
        if any((int(a['位']) > int(n['位']) for (a, _), n in zip(順, 數順))) or any((int(n['位']) > int(b['位']) for n, (b, _) in zip(數順, 順[1:]))):
            raise _不懂('升降幾次、各多少，對不起來')
        if any((F(n['值']) < 0 for n in 數們)):
            raise _不懂('升了負的')
        return [語.行('高低', 刻, '變', F(n['值']) * v, 單, n['值'], n['位']) for (_, v), n in zip(順, 數順)] + _清(行們)
    if len(數們) != 1:
        raise _不懂('一句說了兩個位置')
    n = 數們[0]
    if 零下 and F(n['值']) < 0:
        raise _不懂('零下負幾度，兩邊都說了')
    return [語.行('高低', 刻, '在', -F(n['值']) if 零下 else F(n['值']), 單, ' '.join((d['值'] for d in (n, *零數))), ' '.join((d['位'] for d in (n, *零數))))] + _清(行們)

def _問(行們, 刻, 詞們, 有向, 數們) -> list:
    表 = 字表()
    if 數們:
        raise _不懂('問句裡還有數')
    if any((d['原字'].lower() in ('than', 'between') for d in 語.取欄(行們, '字'))):
        raise _不懂('問的是兩個比起來差多少')
    if 有向:
        if len(有向) != 1:
            raise _不懂('問了兩件事')
        return [語.行('求高低', 刻, '升' if 有向[0][1] > 0 else '降', '', '', '')]
    時 = {d['修'].lower() for d in 語.取欄(行們, '修')} | {d['原字'].lower() for d in 詞們.values() if d['型別'] == '時間'}
    時 -= {*表['哪個現在'], *表['刻度']['存款'], 'bank'}
    依 = {d['依據'].lower() for d in 語.取欄(行們, '角')} | {d['原字'].lower() for 種 in ('字', '串') for d in 語.取欄(行們, 種)}
    何 = [k for k, 字 in (('下面', '零點下'), ('上面', '零點上')) if 依 & {*表[字]}]
    if len(何) > 1:
        raise _不懂('問在上面還是下面，看不懂')
    時 -= {*表['零點下'], *表['零點上'], *(w for z in 表['零點'] for w in z.split())}
    return [語.行('求高低', 刻, 何[0] if 何 else '現在', ' '.join(sorted(時)), '', '')]

def _清(行們) -> list:
    度 = {d['號'] for d in 語.取欄(行們, '詞') if d['原字'].lower() in ('celsius', 'fahrenheit')}
    return [r for d in 語.取欄(行們, '疑') if d['號'] in 度 for r in 清憑(行們, d, 我)] + [r for d in 語.取欄(行們, '疑') if d['為什麼'].endswith(('沒有跟到東西', '沒讀到', '沒進任何一件事', '不是剛好這麼多', '寫的是一個數', '誰對誰不一樣')) for r in 清憑(行們, d, 我)]
