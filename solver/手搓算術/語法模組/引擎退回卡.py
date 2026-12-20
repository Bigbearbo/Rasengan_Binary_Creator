# -*- coding: utf-8 -*-
from collections import Counter
import hashlib
import json
import re
_尺 = ('開發半', '外池')
_判 = {'O': '對', 'X': '錯', '-': '拒', 'D': '差', 'B': '壞', 'R': '近'}
_退 = {'OX': '對→錯', 'O-': '對→拒', '-X': '拒→錯'}

def _sha(值):
    return isinstance(值, str) and re.fullmatch('[0-9a-f]{64}', 值) is not None

def _資料(快照):
    指紋 = 快照.get('資料指紋')
    if not isinstance(指紋, dict):
        return None
    凍結, 訂正 = (指紋.get('凍結SHA256'), 指紋.get('訂正副本SHA256'))
    return (凍結, 訂正) if _sha(凍結) and (訂正 is None or _sha(訂正)) else None

def 唯一號(ids):
    ids = list(ids)
    保留 = set(ids)
    下次 = {}
    out = []
    for i in ids:
        if i not in 下次:
            out.append(i)
            下次[i] = 2
            continue
        k = 下次[i]
        while f'{i}#{k}' in 保留:
            k += 1
        out.append(f'{i}#{k}')
        下次[i] = k + 1
    return out

def _列(尺快照):
    if not isinstance(尺快照, dict):
        return None
    ids, 判, 指紋 = (尺快照.get(k) for k in ('ids', '判', '題面指紋'))
    if not isinstance(ids, list) or not isinstance(判, str) or (not isinstance(指紋, list)) or (len(ids) != len(判)) or (len(ids) != len(指紋)) or any((not isinstance(i, str) or not i for i in ids)) or set(判) - _判.keys() or (not all((_sha(f) for f in 指紋))):
        return None
    return dict(zip(唯一號(ids), zip(判, 指紋)))

def _答況(判, 詳, 版, fp):
    詳 = 詳 or {}
    欄 = '拒因' if 判 == '拒' else '答'
    同臂 = 版 and (詳.get('版'), 詳.get('題面指紋'), 詳.get('判')) == (版, fp, 判)
    值 = 詳.get(欄) if 同臂 else None
    if 值 is None or 值 == '':
        return {'判': 判, '答': None, '拒因': None, '待補': [欄]}
    return {'判': 判, '答': 值 if 欄 == '答' else None, '拒因': 值 if 欄 == '拒因' else None, '待補': []}

def _總數(驗):
    計 = 驗.get('計')
    if isinstance(計, dict) and all((k in _判.values() and type(v) is int and (v >= 0) for k, v in 計.items())):
        return dict(計)

def _雙版相符(原, 左, 右, 指紋):
    from fractions import Fraction
    if 原 is None:
        return False
    q, g, 階 = 原
    if 階 not in ('ASDIV', 'SVAMP') or type(g) not in (Fraction, int):
        return False
    欄 = (q, type(g).__name__, str(g), '', 階)
    舊式 = hashlib.sha256(json.dumps(欄, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()
    return {左, 右} == {舊式, 指紋(*原)}

def 產生(舊, 新, 題源, 題面指紋, *, 舊詳=None, 新詳=None, 首差=None, 舊旗=None, 新旗=None):
    報 = {'舊': {'版': 舊.get('版'), '旗標': 舊旗, '資料指紋': 舊.get('資料指紋')}, '新': {'版': 新.get('版'), '旗標': 新旗, '資料指紋': 新.get('資料指紋')}, '比較': {}, '逐題': {類: [] for 類 in _退.values()}}
    資料 = _資料(舊)
    if 舊.get('未補驗') or 新.get('未補驗') or 資料 is None or (資料 != _資料(新)):
        報['比較']['狀態'] = '待補驗或資料不可比'
        return 報
    舊驗, 新驗 = (快照.get('驗收半') or {} for 快照 in (舊, 新))
    舊總, 新總 = (_總數(舊驗), _總數(新驗))
    舊單 = 舊驗.get('雜湊')
    if 舊單 and 舊單 == 新驗.get('雜湊') and (舊總 is not None) and (新總 is not None):
        報['比較']['驗收半'] = {'舊總數': 舊總, '新總數': 新總, '狀態': '只存總數'}
    else:
        報['比較']['驗收半'] = {'狀態': '少一臂、計數損毀或題單不同'}
    舊詳, 新詳, 首差 = (舊詳 or {}, 新詳 or {}, 首差 or {})
    for 尺 in _尺:
        a, b = (_列(舊.get(尺)), _列(新.get(尺)))
        if a is None or b is None or a.keys() != b.keys() or (Counter(舊[尺]['ids']) != Counter(新[尺]['ids'])):
            報['比較'][尺] = {'狀態': '少一臂、欄位損毀或題面不同'}
            continue
        未核 = 0
        小計 = {類: 0 for 類 in _退.values()}
        for i, (舊判, fp) in a.items():
            新判, 新fp = b[i]
            key = (尺, i)
            原 = 題源.get(key)
            if fp != 新fp and (not (尺 == '外池' and _雙版相符(原, fp, 新fp, 題面指紋))):
                未核 += 1
                continue
            類 = _退.get(舊判 + 新判)
            if 類 is None:
                continue
            小計[類] += 1
            找到 = fp != 新fp or (原 is not None and 題面指紋(*原) == fp)
            報['逐題'][類].append({'尺': 尺, '題號': i, '題面指紋': 新fp, **({'舊題面指紋': fp, '新題面指紋': 新fp} if fp != 新fp else {}), '原文': 原[0] if 找到 else None, '標答': str(原[1]) if 找到 else None, '原題狀態': '指紋相符' if 找到 else '待核對凍結原題', '舊': _答況(_判[舊判], 舊詳.get(key), 舊.get('版'), fp), '新': _答況(_判[新判], 新詳.get(key), 新.get('版'), 新fp), '首差': 首差.get(key) or '待定位'})
        報['比較'][尺] = {'狀態': '已比', '退步數': 小計}
        if 未核:
            報['比較'][尺].update(狀態='部分可比' if 未核 < len(a) else '題面不同', 未核數=未核)
    return 報

def 題源():
    import 引擎 as E
    源 = {}
    for 名 in ('開發', '外池'):
        題們 = E.題集(名)
        for 號, (_, q, g, 階) in zip(唯一號([x[0] for x in 題們]), 題們):
            源[E._尺名[名], 號] = (q, g, 階)
    return 源

def 寫卡(舊, 新, 出, 批=None, 首差=None, 源=None, 題面指紋=None):
    import json
    from pathlib import Path
    if 源 is None or 題面指紋 is None:
        import 引擎 as E
        源 = 題源() if 源 is None else 源
        題面指紋 = 題面指紋 or E._題面指紋
    報 = 產生(舊, 新, 源, 題面指紋, 首差=首差)
    行們 = [json.dumps({'頭': True, '批': 批, '舊': 報['舊'], '新': 報['新'], '比較': 報['比較']}, ensure_ascii=False)]
    for 類, 題們 in 報['逐題'].items():
        行們 += [json.dumps({'批': 批, '類': 類, **x}, ensure_ascii=False) for x in 題們]
    出 = Path(出)
    出.parent.mkdir(parents=True, exist_ok=True)
    出.write_text('\n'.join(行們) + '\n', encoding='utf-8')
    return {類: len(v) for 類, v in 報['逐題'].items()}
if __name__ == '__main__':
    import json
    import sys
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    參 = dict((x[2:].split('=', 1) for x in sys.argv[1:] if x.startswith('--') and '=' in x))
    出 = 參.get('出') or (sys.argv[sys.argv.index('--出') + 1] if '--出' in sys.argv else None)
    a = [x for x in a if x != 出]
    if len(a) != 2 or not 出:
        sys.exit('用法：引擎退回卡.py <舊快照> <新快照> --出 <檔.jsonl> [--批=N] [--首差檔=<json 檔：{"尺|題號": 證據}>]')
    舊, 新 = (json.loads(open(p, encoding='utf-8').read()) for p in a)
    首差 = {tuple(k.split('|', 1)): v for k, v in (json.loads(open(參['首差檔'], encoding='utf-8').read()) if 參.get('首差檔') else {}).items()}
    計 = 寫卡(舊, 新, 出, 批=參.get('批'), 首差=首差)
    print('退回卡 ' + json.dumps(計, ensure_ascii=False))
