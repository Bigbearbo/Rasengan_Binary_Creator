# -*- coding: utf-8 -*-
import argparse
import collections
from fractions import Fraction
from functools import cache
import hashlib
import json
import os
from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from 引擎退回卡 import _判, _退, _尺, _sha

def _指紋(*值):
    資料 = json.dumps(值, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    return hashlib.sha256(資料).hexdigest()

def _評分指紋(標答, 截斷近):

    def 值(x):
        try:
            return str(Fraction(x))
        except (TypeError, ValueError, ZeroDivisionError):
            return x if x is None else str(x)
    原 = getattr(標答, '原', None)
    可 = sorted({值(x) for x in getattr(標答, '可', ())})
    return _指紋('評分v1', type(標答).__name__, 值(標答), 值(原), 可, 截斷近)

def _保留查詢():
    from 取題 import 是保留

    @cache
    def 保留(題號):
        try:
            return 是保留(題號)
        except (Exception, SystemExit):
            raise ValueError('取題保留狀態無法確認，停止逐題輸出') from None
    return 保留

def 快照(出):
    import 外池
    轉碼 = {v: k for k, v in _判.items()}
    截斷近 = '--不要讀解_二五截斷近' not in sys.argv
    保留 = _保留查詢()
    存 = {'版': os.environ.get('鎖版跑'), '英文取證版': 2}
    for 名, 題 in 外池._尺們():
        ids = [pid for _, pid, _, _ in 題]
        公開 = [not 保留(pid) for pid in ids] if 名 in _尺 else []
        結果 = 外池._跑([(q, g) for _, _, q, g in 題])
        判字 = ''.join((轉碼.get(j, '-') for j, _ in 結果))
        if len(ids) != len(判字):
            raise ValueError(f'{名}判分筆數不同')
        尺 = {'雜湊': hashlib.sha256('|'.join(ids).encode()).hexdigest()[:16], '判': 判字}
        if 名 in _尺:
            尺['ids'] = [pid if 可列 else None for pid, 可列 in zip(ids, 公開)]
            尺['逐題'] = [{'題面指紋': _指紋(s, q), '評分指紋': _評分指紋(g, 截斷近), '原文': q, '標答': str(g), '子集': s, '答': None if r.get('value') is None else str(r['value']), '拒因': r.get('拒因') or r.get('reason') or None, '路': r.get('路由'), '步驟': r.get('過程') or []} if 可列 else None for (s, _, q, g), (_, r), 可列 in zip(題, 結果, 公開)]
        存[名] = 尺
        print(f'{名}：{外池.格(collections.Counter((_判[c] for c in 判字)))}')
    try:
        import 量切半
        n, 壞 = 量切半.變形()
        存['變形'] = {'張': n, '壞': len(壞)}
        print(f'八例＋變形卡 {n} 張：壞 {len(壞)}')
    except Exception as e:
        存['變形'] = {'張': 0, '壞': 0, '錯誤': str(e)[:100]}
        print('八例＋變形卡 跑不起來：', str(e)[:100])
    with Path(出).open('x', encoding='utf-8') as f:
        json.dump(存, f, ensure_ascii=False)

def 只題(出, 目標):
    import 外池
    需求 = json.loads(Path(目標).read_text(encoding='utf-8'))
    保留 = _保留查詢()
    截斷近 = '--不要讀解_二五截斷近' not in sys.argv
    所見 = collections.defaultdict(list)
    for 名, 題 in 外池._尺們():
        if 名 not in _尺:
            continue
        for 來源, 題號, q, g in 題:
            d = 需求.get(題號)
            if d is not None and d['尺'] == 名 and (not 保留(題號)):
                所見[題號].append((來源, q, g))
    可跑 = []
    for 題號, 列 in 所見.items():
        if len(列) != 1:
            continue
        來源, q, g = 列[0]
        d = 需求[題號]
        if _指紋(來源, q) == d['題面指紋'] and _評分指紋(g, 截斷近) == d['評分指紋']:
            可跑.append((題號, q, g))
    結果 = 外池._跑([(q, g) for _, q, g in 可跑]) if 可跑 else []
    if len(結果) != len(可跑):
        raise ValueError('英文只題判分筆數不符')
    with Path(出).open('x', encoding='utf-8') as f:
        json.dump({'版': os.environ.get('鎖版跑'), '判': {i: j for (i, _, _), (j, _) in zip(可跑, 結果)}}, f, ensure_ascii=False)

def _讀尺(快照, 名, 保留):
    尺 = 快照.get(名, {})
    if not isinstance(尺, dict):
        return (None, {})
    ids, 判字, 詳 = (尺.get(k) for k in ('ids', '判', '逐題'))
    版 = 快照.get('英文取證版')
    if 版 not in (1, 2) or not isinstance(ids, list) or (not isinstance(判字, str)) or (not isinstance(詳, list)) or (len(ids) != len(判字)) or (len(ids) != len(詳)) or set(判字) - _判.keys() or any((not (版 == 2 and i is None or (isinstance(i, str) and i)) for i in ids)):
        return (None, {})
    次數, 保留數, 可列 = (collections.Counter(), collections.Counter(), {})
    for i, 判, 行 in zip(ids, 判字, 詳):
        if i is None or 保留(i):
            保留數[_判[判]] += 1
            continue
        次數[i] += 1
        可列[i, 次數[i]] = (判, 行 if 版 == 2 and isinstance(行, dict) else {})
    return (可列, dict(保留數))

def _不可比原因(a, b):
    if a is None or b is None:
        return '缺一臂題列'
    x, y = (a[1], b[1])
    if not all((_sha(r.get('題面指紋')) and _sha(r.get('評分指紋')) for r in (x, y))):
        return '缺題面或評分指紋'
    if x['題面指紋'] != y['題面指紋']:
        return '題面不同'
    if x['評分指紋'] != y['評分指紋']:
        return '評分不同'
    欄 = ('原文', '標答', '子集', '答', '拒因', '路', '步驟')
    if not all((all((k in r for k in 欄)) for r in (x, y))):
        return '缺逐題證據'
    if not all((_指紋(r['子集'], r['原文']) == r['題面指紋'] for r in (x, y))):
        return '題面指紋與內容不符'

def 寫卡(舊, 新, 出, 批, 段, 對照):
    比較, 卡 = ({}, [])
    計 = {k: 0 for k in _退.values()}
    保留 = _保留查詢()
    for 名 in _尺:
        a, 保留a = _讀尺(舊, 名, 保留)
        b, 保留b = _讀尺(新, 名, 保留)
        保留總數 = {'舊': 保留a, '新': 保留b}
        if a is None or b is None:
            比較[名] = {'狀態': '缺同次證據或欄位損毀', '保留總數': 保留總數}
            continue
        小計, 不可比 = (0, [])
        for key in dict.fromkeys((*a, *b)):
            原號, 次 = key
            i = 原號 if 次 == 1 else f'{原號}#{次}'
            左, 右 = (a.get(key), b.get(key))
            if (原因 := _不可比原因(左, 右)):
                不可比.append({'題號': i, '原因': 原因})
                continue
            小計 += 1
            (判a, x), (判b, y) = (左, 右)
            類 = _退.get(判a + 判b)
            if 類:
                值 = ('答', '拒因', '路', '步驟')
                計[類] += 1
                卡.append({'批': 批, '段': 段, '尺': 名, '類': 類, '題號': i, **{k: x[k] for k in ('題面指紋', '評分指紋', '原文', '標答', '子集')}, '舊': {'判': _判[判a], **{k: x[k] for k in 值}}, '新': {'判': _判[判b], **{k: y[k] for k in 值}}})
        比較[名] = {'狀態': '逐題比較', '題數': 小計, '不可比': 不可比, '保留總數': 保留總數}
    驗 = 對照.get('驗收半', {})
    比較['驗收半'] = {k: {n: v for n, v in 驗[k].items() if n in _判.values() and type(v) is int and (v >= 0)} for k in ('舊', '新') if k in 驗}
    頭 = {'頭': True, '批': 批, '段': 段, '線': '英文', '舊版': 舊.get('版'), '新版': 新.get('版'), '比較': 比較, '計': 計}
    出 = Path(出)
    出.parent.mkdir(parents=True, exist_ok=True)
    with 出.open('x', encoding='utf-8') as f:
        for x in (頭, *卡):
            f.write(json.dumps(x, ensure_ascii=False) + '\n')
    return {'計': 計, '比較': 比較}
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('命令', choices=('快照', '只題'))
    p.add_argument('--出', required=True)
    p.add_argument('--目標')
    a = p.parse_args()
    if a.命令 == '快照':
        快照(a.出)
    elif a.目標:
        只題(a.出, a.目標)
    else:
        p.error('只題要給 --目標')
