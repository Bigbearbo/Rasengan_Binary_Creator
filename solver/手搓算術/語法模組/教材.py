# -*- coding: utf-8 -*-
from __future__ import annotations
import hashlib
import importlib
import importlib.util
import json
import os
import re
import sys
import time
from pathlib import Path
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
夾 = HERE / '教材'
上線檔 = 夾 / '上線.json'
必檔 = ('說明.md', '觸發.json', '測試.jsonl')
種們 = ('模擬', '讀者')
_快: dict = {}

def 掃() -> list[dict]:
    if '掃' in _快:
        return _快['掃']
    out = []
    for 種 in 種們:
        for d in sorted((夾 / 種).glob('*')) if (夾 / 種).is_dir() else []:
            if not d.is_dir() or d.name.startswith(('_', '.')):
                continue
            缺 = [f for f in 必檔 if not (d / f).is_file()]
            觸 = {}
            if (d / '觸發.json').is_file():
                try:
                    觸 = json.loads((d / '觸發.json').read_text(encoding='utf-8'))
                except ValueError as e:
                    缺.append(f'觸發.json 壞：{e}')
            out.append({'名': 觸.get('名') or d.name, '種': 種, '夾': d, '觸發': 觸, '缺檔': 缺})
    out.sort(key=lambda x: (x['觸發'].get('序', 100), x['名']))
    _快['掃'] = out
    return out

def 找(名: str) -> dict | None:
    return next((x for x in 掃() if x['名'] == 名), None)
import 一題內記住

def 雜湊(e: dict) -> str:
    with os.scandir(e['夾']) as 們:
        簽 = tuple(sorted(((x.name, x.stat().st_mtime_ns, x.stat().st_size) for x in 們 if x.is_file())))
    有 = _雜湊過.get(str(e['夾']))
    if not 有 or 有[0] != 簽:
        有 = _雜湊過[str(e['夾'])] = (簽, _算雜湊(e))
    return 有[1]
_雜湊過 = {}

def _算雜湊(e: dict) -> str:
    h = hashlib.sha1()
    for p in sorted(e['夾'].glob('*')):
        if p.is_file() and p.suffix in ('.py', '.json', '.jsonl', '.md'):
            h.update(p.name.encode('utf-8'))
            h.update(p.read_bytes().replace(b'\r\n', b'\n'))
    return h.hexdigest()[:12]

def _上線表() -> dict:
    if '上線' not in _快:
        try:
            _快['上線'] = json.loads(上線檔.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            _快['上線'] = {}
    return _快['上線']
退回檔 = 夾 / '退回中.json'

def 退回表() -> dict:
    if '退回' not in _快:
        try:
            _快['退回'] = json.loads(退回檔.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            _快['退回'] = {}
    return _快['退回']

def 上線(名: str) -> bool:
    強 = os.environ.get('教材_驗', '')
    if 強 and (強 == '*' or 名 in 強.split(',')):
        return True
    if 名 in 退回表():
        return False
    e, d = (找(名), _上線表().get(名) or {})
    return bool(e and (not e['缺檔']) and (d.get('過') or d.get('冒煙')) and (d.get('雜湊') == 一題內記住.取('教材雜湊', 名, lambda: 雜湊(e))))

def 冒煙(名們, 印=print) -> dict:
    表 = {}
    for e in 掃():
        if e['名'] not in 名們:
            continue
        try:
            for 鍵 in ('讀句函式', '讀問函式', '模擬函式', '收尾函式'):
                if (e['觸發'] or {}).get(鍵) and (not 函式(e, 鍵)):
                    raise RuntimeError(f'{鍵} 拿不到')
            結 = 驗一(e, lambda *_: None)
        except Exception as x:
            印(f"{e['種']}／{e['名']}：冒煙不過 {type(x).__name__}: {x}")
            continue
        表[e['名']] = {'種': e['種'], '過': 結['過'], '冒煙': True, '註': '冒煙上線', '對': 結['對'], '題數': 結['題數'], '雜湊': 雜湊(e), '時': time.strftime('%m-%d %H:%M')}
        印(f"{e['種']}／{e['名']}：冒煙上線（自測 {結['對']}/{結['題數']}）")
    return _併寫上線(表)

def 函式(e: dict, 鍵: str):
    s = (e['觸發'] or {}).get(鍵)
    if not s:
        return None
    k = (e['名'], 鍵)
    if k not in _快:
        模, 函 = s.split(':')
        if 模 == '規則':
            spec = importlib.util.spec_from_file_location(f"教材_{e['種']}_{e['名']}", e['夾'] / '規則.py')
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
        else:
            m = importlib.import_module(模)
        _快[k] = getattr(m, 函)
    return _快[k]

def 規則(名: str):
    k = (名, '規則模組')
    if k not in _快:
        e = 找(名)
        if e is None:
            raise KeyError(f'沒有教材 {名}')
        spec = importlib.util.spec_from_file_location(f"教材_{e['種']}_{e['名']}", e['夾'] / '規則.py')
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _快[k] = m
    return _快[k]

def 先讀們() -> list:
    return [(e['名'], f) for e in 掃() if e['種'] == '讀者' and e['觸發'].get('先於敘') and 上線(e['名']) and (f := 函式(e, '讀句函式'))]

def 讀者們() -> list:
    return [(e['名'], f) for e in 掃() if e['種'] == '讀者' and (not e['觸發'].get('先於敘')) and 上線(e['名']) and (f := 函式(e, '讀句函式'))]

def 問優先讀者們() -> list:
    return [(e['名'], f) for e in 掃() if e['種'] == '讀者' and 上線(e['名']) and (f := 函式(e, '讀問優先函式'))]

def 問讀者們() -> list:
    return [(e['名'], f) for e in 掃() if e['種'] == '讀者' and 上線(e['名']) and (f := 函式(e, '讀問函式'))]

def 模擬(名: str):
    e = 找(名)
    return 函式(e, '模擬函式') if e and e['種'] == '模擬' and 上線(名) else None

def 收尾(讀者) -> str | None:
    for 名, 項 in getattr(讀者, '待收尾', None) or []:
        e = 找(名)
        f = 函式(e, '收尾函式') if e and 上線(名) else None
        if f is None:
            return f'【不支援】教材 {名} 沒上線，句子留的收尾做不了'
        因 = f(讀者, 項)
        if 因:
            return 因
    return None

def 註(簿, ID: str, *名們: str):
    舊 = 簿.行角色.get(ID, '')
    m = re.search('教材=(\\S+)', 舊)
    已 = m.group(1).split('+') if m else []
    新 = 已 + [x for x in 名們 if x not in 已]
    簿.行角色[ID] = (re.sub('\\s*教材=\\S+', '', 舊) + f" 教材={'+'.join(新)}").strip()

def 標記(簿):
    for e in 掃():
        前綴們 = tuple(e['觸發'].get('事實ID') or ())
        if not 前綴們 or not 上線(e['名']):
            continue
        for f in getattr(簿, '事實', []) or []:
            if str(f[1]).startswith(前綴們):
                註(簿, f[1], e['名'])

def 標(r: dict, q: str='') -> tuple[dict, list]:
    參 = {'模擬': [], '讀者': []}
    表 = str(r.get('表') or '')
    if r.get('判') == '答' and '教材=' in 表:
        import 因果模擬
        try:
            結們 = 因果模擬.模擬(表)
        except Exception:
            結們 = []
        行們 = 表.splitlines()
        for 結 in 結們:
            for s in 結.get('鏈') or []:
                m = re.match('(?:聯立 )?行(\\d+)｜', s)
                if not m or not 0 < int(m.group(1)) <= len(行們):
                    continue
                mt = re.search('教材=(\\S+)', 行們[int(m.group(1)) - 1])
                for 名 in mt.group(1).split('+') if mt else []:
                    e = 找(名)
                    種 = e['種'] if e else '模擬'
                    if 名 not in 參[種]:
                        參[種].append(名)
    已 = set(參['模擬']) | set(參['讀者'])
    候 = [e['名'] for e in 掃() if e['名'] not in 已 and q and any((re.search(p, q, re.I) for p in e['觸發'].get('題文') or []))]
    return (參, 候)

def 讀測試(e: dict) -> list[dict]:
    out = []
    for l in (e['夾'] / '測試.jsonl').read_text(encoding='utf-8').splitlines():
        if l.strip():
            out.append(json.loads(l))
    return out

def 驗一(e: dict, 印=print) -> dict:
    import 指揮前置 as 指
    舊 = os.environ.get('教材_驗')
    原 = os.environ.get('走新入口')
    os.environ['走新入口'] = '0'
    os.environ['教材_驗'] = ','.join((x for x in [舊, e['名'], *(e['觸發'].get('依賴') or [])] if x))
    _快.pop('掃', None)
    錯們 = []
    題們 = 讀測試(e) if not e['缺檔'] else []
    型們 = {t.get('型') for t in 題們}
    try:
        for t in 題們:
            r = 指.事實表答(t['題'])
            if t['標'] == '拒':
                ok = r.get('判') != '答'
                if not ok:
                    錯們.append(f"該拒卻答 {r.get('答')}｜{t['題'][:70]}")
                continue
            參 = r.get('教材') or {}
            用了 = e['名'] in (參.get(e['種']) or [])
            if t.get('型') == '不觸發':
                if 用了 or (r.get('判') == '答' and str(r.get('答')) != str(t['標'])):
                    錯們.append(f"不觸發題 {r.get('判')} {r.get('答')}（標 {t['標']}）{('教材誤參與' if 用了 else '')}｜{t['題'][:70]}")
                continue
            ok = r.get('判') == '答' and str(r.get('答')) == str(t['標']) and 用了
            if not ok:
                錯們.append(f"{r.get('判')} {r.get('答')}（標 {t['標']}）{('' if 用了 else '教材沒參與')}｜{t['題'][:70]}")
    finally:
        os.environ.pop('走新入口') if 原 is None else os.environ.__setitem__('走新入口', 原)
        if 舊 is None:
            os.environ.pop('教材_驗', None)
        else:
            os.environ['教材_驗'] = 舊
    缺型 = [x for x in ('正例', '換說法', '換數字', '缺欄必拒') if x not in 型們]
    結 = {'過': not 錯們 and (not 缺型) and (not e['缺檔']), '對': len(題們) - len(錯們), '題數': len(題們), '錯們': 錯們, '缺型': 缺型, '缺檔': e['缺檔']}
    印(f"{e['種']}／{e['名']}：{('過' if 結['過'] else '不過')} {結['對']}/{結['題數']}" + (f'｜缺型 {缺型}' if 缺型 else '') + (f"｜缺檔 {e['缺檔']}" if e['缺檔'] else ''))
    for x in 錯們:
        印('  ✗ ' + x)
    return 結

def 驗(名們=None, 寫=True, 印=print) -> dict:
    表, 新 = (dict(_上線表()), {})
    for e in 掃():
        if 名們 and e['名'] not in 名們:
            continue
        if e['名'] in 退回表():
            印(f"{e['種']}／{e['名']}：退回中，略過（{退回表()[e['名']]}）")
            continue
        結 = 驗一(e, 印)
        新[e['名']] = {'種': e['種'], '過': 結['過'], '對': 結['對'], '題數': 結['題數'], '雜湊': 雜湊(e), '時': time.strftime('%m-%d %H:%M')}
    表.update(新)
    if 寫:
        表 = _併寫上線(新)
    return 表

def _併寫上線(新: dict) -> dict:
    _快.pop('上線', None)
    表 = dict(_上線表())
    表.update(新)
    with open(上線檔, 'w', encoding='utf-8', newline='') as f:
        f.write(json.dumps(表, ensure_ascii=False, indent=1) + '\n')
    _快.pop('上線', None)
    return 表
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == '列':
        for e in 掃():
            print(f"{e['種']}／{e['名']}｜{('上線' if 上線(e['名']) else '未上線')}" + (f"｜缺檔 {e['缺檔']}" if e['缺檔'] else ''))
    elif a[0] == '驗':
        表 = 驗(a[1:] or None)
        sys.exit(0 if all((v.get('過') for k, v in 表.items() if not a[1:] or k in a[1:])) else 1)
    elif a[0] == '冒煙':
        冒煙(a[1:])
    elif a[0] == '標':
        import 指揮前置 as 指
        r = 指.事實表答(' '.join(a[1:]))
        print(r.get('判'), r.get('答'), '｜教材', r.get('教材'), '｜候選', r.get('教材候選'))
