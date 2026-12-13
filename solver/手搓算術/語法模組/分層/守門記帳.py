# -*- coding: utf-8 -*-
import json
import os
import re
import sys
import types
from pathlib import Path
HERE = Path(__file__).resolve().parent
G = HERE.parent
全關 = False
目前 = (None, None)
_出 = None
_候 = None

class _本模組:

    def __getattr__(self, k):
        try:
            return globals()[k]
        except KeyError:
            raise AttributeError(k)

    def __setattr__(self, k, v):
        globals()[k] = v
_本 = _本模組()

def 記(守門, 值, 拒因, 積木=None):
    題, 名 = 目前
    if _出 is None:
        return
    _出.write(json.dumps({'題': 題, '守門': 守門, '積木': 積木 or 名, '值': None if 值 is None else str(值), '拒因': str(拒因)[:160]}, ensure_ascii=False) + '\n')
_候序 = [0]

def 記候選(題, 名, r):
    if _候 is None or not isinstance(r, dict):
        return
    _候序[0] += 1
    _候.write(json.dumps({'序': _候序[0], '題': 題, '積木': 名, '判': r.get('status'), '值': None if r.get('value') is None else str(r.get('value')), '拒因': str(r.get('reason', ''))[:100], '被擋值': None if r.get('被擋值') is None else str(r.get('被擋值')), '守門報告': [g.get('守門') for g in r.get('守門報告') or []]}, ensure_ascii=False) + '\n')

def _源(p):
    import os
    import subprocess
    版 = os.environ.get('鎖版跑')
    磁碟 = {os.path.normcase(os.path.abspath(x)) for x in os.environ.get('鎖版磁碟', '').split(os.pathsep) if x.strip()}
    if not 版 or os.path.normcase(os.path.abspath(p)) in 磁碟:
        return p.read_text(encoding='utf-8')
    根 = subprocess.run(['git', '-C', str(p.parent), 'rev-parse', '--show-toplevel'], capture_output=True).stdout.decode('utf-8').strip()
    rel = os.path.relpath(os.path.abspath(p), 根).replace(os.sep, '/')
    r = subprocess.run(['git', '-C', 根, 'show', f'{版}:{rel}'], capture_output=True)
    if r.returncode:
        raise SystemExit(f'守門記帳：鎖版 {版[:8]} 沒有 {rel}')
    return r.stdout.decode('utf-8').replace('\r\n', '\n')

def _換(src, 舊, 新, 檔):
    n = src.count(舊)
    if n != 1:
        raise SystemExit(f'守門記帳：{檔} 找不到唯一的補丁位置（{n} 處）：{舊[:60]}')
    return src.replace(舊, 新)

def _裝轉換層():
    import 分層
    p = HERE / '轉換層.py'
    src = _源(p)
    if 全關:
        src = _換(src, 'raise 拒("答案為負")', 'raise 拒("答案為負") if not __import__("分層.守門記帳", fromlist=["x"]).全關 else None', '轉換層.py')
    m = types.ModuleType('分層.轉換層')
    m.__file__, m.__package__ = (str(p), '分層')
    sys.modules['分層.轉換層'] = m
    exec(compile(src, str(p), 'exec'), m.__dict__)
    分層.轉換層 = m
    原 = m.答

    def 答(parsed, 守門=True, *a, **k):
        if 全關:
            return 原(parsed, False, *a, **k)
        r = 原(parsed, 守門, *a, **k)
        if 守門 and isinstance(r, dict) and (r.get('status') == '拒'):
            try:
                r2 = 原(parsed, False, *a, **k)
            except Exception:
                r2 = None
            if isinstance(r2, dict) and r2.get('status') == 'ok':
                why = str(r.get('reason', ''))
                種 = '有事實沒用到' if why.startswith('有事實沒用到') else '非整數' if why.startswith('非整數') else '時間單位' if '時間' in why else '字面數出處' if '出處' in why or '自算' in why else '轉換層守門'
                記(種, r2.get('value'), why)
        return r
    m.答 = 答

def _裝問句守門():
    from 分層 import 問句守門 as Q
    原 = Q.守門C

    def 守門C(卡行, r):
        why = 原(卡行, r)
        if why:
            記('R6F守門C', (r or {}).get('value'), why)
            if 全關:
                return None
        return why
    Q.守門C = 守門C

def 跑量檔(出夾):
    global _出
    出夾 = Path(出夾)
    出夾.mkdir(parents=True, exist_ok=True)
    sys.path[:0] = [str(G), str(G / '資訊句')]
    _出 = open(出夾 / ('觸發_' + ('全關' if 全關 else '現行') + '.jsonl'), 'w', encoding='utf-8')
    global _候
    _候 = open(出夾 / ('候選_' + ('全關' if 全關 else '現行') + '.jsonl'), 'w', encoding='utf-8')
    _裝轉換層()
    _裝問句守門()
    from 分層 import 積木執行 as EX
    EX.HERE = 出夾
    p = HERE / '量_正版卡全部.py'
    src = _源(p)
    src = _換(src, 'def 跑(f, x, 欄, 名):\n    # 原卡守門', 'def 跑(f, x, 欄, 名):\n    _守帳.目前 = (x.get("題號"), 名)\n    # 原卡守門', '量檔')
    舊 = '            return {"status": "拒", "reason": "現成數：答案就是卡上直接寫的一個數，沒有經過任何運算"}\n'
    src = _換(src, 舊, '            _守帳.記("現成數", r.get("value"), "現成數：答案就是卡上直接寫的一個數")\n            if not _守帳.全關:\n    ' + 舊, '量檔')
    舊 = '            if res[k].get("status") == "ok" and (why := _QG.守門C(x.get("卡"), res[k])):\n'
    src = _換(src, 舊, '            _守帳.目前 = (k, "全功能R6F")\n' + 舊, '量檔')
    舊 = '\n\n拆狀題 = {k:'
    src = _換(src, 舊, '\n\n_跑原 = 跑\n\n\ndef 跑(f, x, 欄, 名):\n    r = _跑原(f, x, 欄, 名)\n    _守帳.記候選(x.get("題號"), 名, r)\n    return r\n' + 舊, '量檔')
    global 結果夾
    結果夾 = 出夾
    src = _換(src, 'def _出夾():\n', 'def _出夾():\n    return _守帳.結果夾\n\n\ndef _出夾_原():\n', '量檔')
    標 = '守門帳全關' if 全關 else '守門帳現行'
    sys.argv = [str(p), '--只問未知', '--方言', f'--標籤={標}'] + (['--不要帳本負餘額', '--不要R6F守門'] if 全關 else ['--執行器'])
    g = {'__name__': '__main__', '__file__': str(p), '_守帳': _本}
    try:
        exec(compile(src, str(p), 'exec'), g)
    finally:
        _出.close()
        _候.close()
if __name__ == '__main__':
    sys.modules.setdefault('分層.守門記帳', _本)
    全關 = sys.argv[1] == '全關'
    跑量檔(sys.argv[2])
