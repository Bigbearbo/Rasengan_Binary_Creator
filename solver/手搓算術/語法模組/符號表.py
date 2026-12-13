# -*- coding: utf-8 -*-
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
這裡 = os.path.dirname(os.path.abspath(__file__))
詞表檔 = os.path.join(這裡, '..', '..', '倉鼠', '詞層', '詞表.py')
階梯檔 = os.path.join(這裡, '能力階梯.json')
產物檔 = os.path.join(這裡, '符號表.json')

def _讀源(p, 版=None):
    if 版 is None:
        with open(p, 'rb') as f:
            return f.read()
    根 = subprocess.run(['git', '-C', 這裡, 'rev-parse', '--show-toplevel'], capture_output=True).stdout.decode('utf-8').strip()
    rel = os.path.relpath(os.path.abspath(p), 根).replace(os.sep, '/')
    r = subprocess.run(['git', '-C', 根, 'show', f'{版}:{rel}'], capture_output=True)
    if r.returncode:
        raise SystemExit(f'符號表：{版} 沒有 {rel}')
    return r.stdout

def _詞表(版=None):
    if 版 is None:
        s = importlib.util.spec_from_file_location('倉鼠詞表', os.path.abspath(詞表檔))
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        return m.詞們
    g = {'__name__': '倉鼠詞表', '__file__': os.path.abspath(詞表檔)}
    exec(compile(_讀源(詞表檔, 版).decode('utf-8'), os.path.abspath(詞表檔), 'exec'), g)
    return g['詞們']

def _註(版=None):
    return {x['詞']: x for x in json.loads(_讀源(階梯檔, 版).decode('utf-8')).get('符號表註', [])}

def 產生(版=None):
    註 = _註(版)
    out = []
    for w in _詞表(版):
        n = 註.get(w['詞'], {})
        階 = w.get('階', n.get('階'))
        out.append({'詞': w['詞'], '階': 階, '量綱': n.get('量綱', '（待補註）'), '消耗': n.get('消耗', '（待補註）'), '來源': '詞表' if '階' in w else '註' if '階' in n else '缺'})
    return out

def _雜(x):
    return hashlib.sha256(x if isinstance(x, bytes) else json.dumps(x, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:16]

def 來源雜湊(版=None):
    return _雜(_雜(_讀源(詞表檔, 版)) + _雜(sorted(_註(版).items())))

def 寫產物(版='HEAD'):
    表 = 產生(版)
    with open(產物檔, 'w', encoding='utf-8') as f:
        json.dump({'說明': '快取，不准手改：來源 倉鼠\\詞層\\詞表.py＋能力階梯.json 符號表註（HEAD 版）；python -B -X utf8 符號表.py --寫', '來源雜湊': 來源雜湊(版), '內容雜湊': _雜(表), '符號表': 表}, f, ensure_ascii=False, indent=1)
    return 表

def 確保最新():
    try:
        with open(產物檔, encoding='utf-8') as f:
            d = json.load(f)
        if d.get('來源雜湊') != 來源雜湊('HEAD'):
            return 'HEAD 的詞表／符號表註 跟產物記的不一樣（跑 符號表.py --寫）'
        if d.get('內容雜湊') != _雜(d.get('符號表')):
            return '符號表.json 被手改（跑 符號表.py --寫）'
        return None
    except (OSError, ValueError):
        return '產物不存在或壞了（跑 符號表.py --寫）'
    except SystemExit as e:
        return str(e)

def 檢查(看產物=True):
    if 看產物:
        因 = 確保最新()
        if 因:
            print(f'符號表.json 過期（不擋、沒寫檔）：{因}', file=sys.stderr)
    錯 = []
    詞們, 註 = (_詞表(), _註())
    名 = {w['詞'] for w in 詞們}
    for w in 詞們:
        n = 註.get(w['詞'], {})
        if '階' not in w and '階' not in n:
            錯.append(f"""詞表的「{w['詞']}」沒有階（請在 倉鼠\\詞層\\詞表.py 那個詞標 "階"）""")
        if '階' in w and '階' in n and (w['階'] != n['階']):
            錯.append(f"「{w['詞']}」詞表階 {w['階']}、能力階梯 符號表註 階 {n['階']}，對不上")
    for k in 註:
        if k not in 名:
            錯.append(f'能力階梯 符號表註 有「{k}」，詞表沒有（孤兒註）')
    return 錯

def main(a):
    if '--寫' not in a:
        錯 = 檢查()
        print('符號表檢查（只檢查、沒寫檔；要從 HEAD 重產 符號表.json 加 --寫）：' + ('全部通過' if not 錯 else f'{len(錯)} 個錯'))
        for e in 錯:
            print('  ✗', e)
        return 1 if 錯 else 0
    表 = 寫產物('HEAD')
    錯 = 檢查()
    print(f"符號表 {len(表)} 詞（來源 詞表 {sum((x['來源'] == '詞表' for x in 表))}、註 {sum((x['來源'] == '註' for x in 表))}）；檢查" + ('通過' if not 錯 else f' {len(錯)} 個錯'))
    for e in 錯:
        print('  ✗', e)
    return 1 if 錯 else 0
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
