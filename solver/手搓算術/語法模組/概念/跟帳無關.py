# -*- coding: utf-8 -*-
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本 import 查
_算數的 = ('發生', '沒說')

@lru_cache(None)
def _登記(名: str) -> frozenset:
    return frozenset(json.loads(Path(查.__file__).with_name('登記.json').read_text(encoding='utf-8'))[名])

def _同樣(料, 號, 問物) -> bool:
    return 號 in 料.代 or 料.詞.get(號, {}).get('原形', 料.詞.get(號, {}).get('原字')) in 問物

def _時間數(料) -> list:
    時 = {r['誰'] for r in 料.角 if r['角色'] in ('時', '久')}
    return [d for d in 料.數 if d['跟'] in 時 or 料.詞.get(d['跟'], {}).get('型別') == '時間' or 料.詞.get(d['跟'], {}).get('原形') in _登記('時刻的字') or (':' in d['原字'])]

def _算快慢(料) -> bool:
    return any((d['哪種'] == '快' or d['每'] for d in 料.桌.取('趟')))

def _打算(料, 問物) -> bool:
    import 數詞
    動們 = [v for v in 料.動.values() if v['原形'] not in _登記('只是想的動作')]
    幾個數 = len(料.數) + sum((v['原形'] in 數詞.倍數詞 for v in 動們))
    return bool(動們) and all((v['情形'] == '打算' for v in 動們)) and (幾個數 == 1) and all((料.動[k]['情形'] == '打算' or v['原形'] in _登記('只是想的動作') for k, v in 料.動.items())) and (not 語.取(料.行, '連'))

def _時候(料, 問物) -> bool:
    return bool(料.動) and len(料.數) == len(_時間數(料)) == 1 and (not 料.桌.取('進出')) and (not _算快慢(料)) and all((v['情形'] in _算數的 and 料.類.get(k) in ('做', '移動') for k, v in 料.動.items())) and (not any((_同樣(料, r['誰'], 問物) for r in 料.角 if r['角色'] == '受')))

def _喜歡(料, 問物) -> bool:
    return bool(料.動) and all((查.數是(d, '一個') for d in 料.數)) and (not 料.桌.取('進出')) and (not any((r['角色'] == '比' for r in 料.角))) and all((v['原形'] in _登記('喜歡的動作') and v['情形'] in _算數的 for v in 料.動.values()))

def _會指回(料, 想做) -> bool:
    return not 料.數 and any((v['原形'] in 想做 for v in 料.動.values())) or any((not d['線索'].startswith('人') for d in 料.代.values())) or bool(語.取(料.行, '群')) or any((v['原形'] == 'do' for v in 料.動.values())) or any(('/' in d['值'] for d in 料.數))

def 哪幾句(描述們: list, 問句: str) -> dict:
    from .行成事實 import _料
    問 = _料(問句)
    問物 = {d['原形'] or d['原字'] for d in 問.詞.values() if any((n['跟'] == d['號'] for n in 問.數))}
    問動 = {v['原形'] for v in 問.動.values()}
    if not 問物 or _時間數(問) or any((v['情形'] not in _算數的 for v in 問.動.values())) or 問動 & (_登記('只是想的動作') | _登記('喜歡的動作')):
        return {}
    問現在 = any((w in 問句.lower() for w in 查.用處的字('現在')))
    們 = [_料(s) for s in 描述們]
    出 = {}
    for i, 料 in enumerate(們):
        if _喜歡(料, 問物):
            出[i] = '只說喜歡'
        elif 問現在 and _打算(料, 問物) and (not any((_會指回(x, {v['原形'] for v in 料.動.values()}) for x in 們[i + 1:]))):
            出[i] = '還沒做，問的是現在'
        elif _時候(料, 問物):
            出[i] = '只說什麼時候、多久'
    只問有 = all((c in ('有', '是') for c in 問.類.values()))
    if any((x.桌.取('趟') or _時間數(x) if not 只問有 else _算快慢(x) or (_時間數(x) and '是' not in x.類.values()) for i, x in enumerate(們) if i not in 出)):
        出 = {i: 因 for i, 因 in 出.items() if 因 != '只說什麼時候、多久'}
    return 出
