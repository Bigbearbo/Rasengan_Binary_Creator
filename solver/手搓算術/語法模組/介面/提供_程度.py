# -*- coding: utf-8 -*-
import importlib.util
import json
import os
import re
import sys
_區 = os.path.dirname(os.path.abspath(__file__))
_語 = os.path.dirname(_區)
_字典檔 = os.path.join(_語, '知識庫', '常用字典', '常用字典.py')
_識字檔 = os.path.join(_語, '英文階梯', '概念表_分', '識字.jsonl')
_快 = {}

def _字典():
    if '字典' not in _快:
        spec = importlib.util.spec_from_file_location('常用字典_查詢', _字典檔)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _快['字典'] = m
    return _快['字典']

def _卡主級(字):
    try:
        if _區 not in sys.path:
            sys.path.insert(0, _區)
        import 提供_字卡 as K
        卡 = K._找(字)
        return ((卡 or {}).get('程度') or {}).get('主') if 卡 else None
    except Exception:
        return None

def 程度(輸入):
    字 = 輸入.get('字') if isinstance(輸入, dict) else 輸入
    字 = str(字 or '').strip()
    r = _字典().查(字) if 字 else None
    out = {'字': 字.lower(), '程度': None, '小學字': None, 'CEFR': None, '來源': None, '詞性': None}
    if r:
        out.update({'字': r['字'], '程度': r['程度'], '小學字': r['小學字'], 'CEFR': r.get('CEFR'), '來源': r['來源'], '詞性': r['詞性']})
    卡級 = _卡主級(字)
    if 卡級:
        out['字卡級'] = 卡級
        out['CEFR'] = 卡級
        各 = set(((r or {}).get('來源') or {}).get('CEFR-J', {}).values())
        if r and 各 and (卡級 not in 各):
            out['衝突'] = f'字卡主級 {卡級}，常用字典 CEFR-J 各詞性 {sorted(各)}'
    return out

def 識字(輸入):
    字 = (輸入.get('字') if isinstance(輸入, dict) else 輸入) or ''
    字 = str(字).strip().lower()
    if '識字' not in _快:
        rows = []
        if os.path.exists(_識字檔):
            for l in open(_識字檔, encoding='utf-8'):
                if l.strip():
                    try:
                        rows.append(json.loads(l))
                    except ValueError:
                        pass
        _快['識字'] = rows
    列 = [x for x in _快['識字'] if str(x.get('詞', '')).lower() == 字 and '·' not in str(x.get('詞', ''))]
    return {'字': 字, '識字': 列, '程度': 程度(字)}

def 卡點們程度(卡點):
    字們 = re.findall("[A-Za-z']+", str(卡點))
    列 = []
    for w in 字們:
        r = 程度(w)
        列.append((w.lower(), r['程度'], r['小學字']))
    if not 列:
        return {'字們': [], '最高': None, '小學字': None}
    lv = [x[1] for x in 列]
    最高 = None if any((v is None for v in lv)) else max(lv)
    小 = None if any((x[2] is None for x in 列)) else all((x[2] for x in 列))
    return {'字們': [(a, b) for a, b, _ in 列], '最高': 最高, '小學字': 小}

def 衝突們():
    out = []
    for n in ('字卡.jsonl', '字卡_擴充.jsonl'):
        p = os.path.join(_區, n)
        if not os.path.exists(p):
            continue
        for l in open(p, encoding='utf-8'):
            if not l.strip():
                continue
            k = json.loads(l)
            主 = (k.get('程度') or {}).get('主')
            if not 主:
                continue
            r = _字典().查(k['字'])
            各 = set(((r or {}).get('來源') or {}).get('CEFR-J', {}).values())
            if r and 各 and (主 not in 各):
                out.append((k['字'], 主, sorted(各)))
    return out
if __name__ == '__main__':
    if sys.argv[1:2] == ['衝突']:
        c = 衝突們()
        print(f'字卡 vs 常用字典 CEFR 不一致 {len(c)} 張')
        for x in c:
            print(' ', x)
    else:
        for w in sys.argv[1:] or ['went', 'apple', 'xyzzy']:
            print(json.dumps(程度(w), ensure_ascii=False))
