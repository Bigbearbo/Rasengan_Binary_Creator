# -*- coding: utf-8 -*-
import json
import os
import sys
import time
import uuid
from pathlib import Path
分層 = Path(__file__).resolve().parent
語法模組 = 分層.parent
量檔 = 分層 / '量_正版卡全部.py'
團隊系統 = '__internal__/團隊系統'

class 量跑失敗(RuntimeError):
    pass

def 核對(路, 跑號):
    p = Path(路)
    if not p.exists():
        raise 量跑失敗(f'結果檔不存在：{p}')
    d = json.loads(p.read_text(encoding='utf-8'))
    if d.get('跑號') != 跑號:
        raise 量跑失敗(f"{p.name} 的跑號 {d.get('跑號')!r} 不是這趟 {跑號!r}（舊檔或別人那趟），不准當這次結果")
    return d

def 找(跑號, 起=0.0):
    out = []
    for 夾 in (分層, 分層 / '局部結果'):
        for p in 夾.glob('result_正版卡全部*.json'):
            try:
                if p.stat().st_mtime < 起 - 1:
                    continue
                if json.loads(p.read_text(encoding='utf-8')).get('跑號') == 跑號:
                    out.append(p)
            except (OSError, ValueError):
                continue
    return out

def 跑(參數, 逾時秒, 版=None, 最多等分=None, 出檔=None, env=None):
    if 團隊系統 not in sys.path:
        sys.path.insert(0, 團隊系統)
    import 安全啟動
    跑號 = uuid.uuid4().hex[:12]
    等 = 最多等分 if 最多等分 is not None else max(0.5, 逾時秒 / 60 / 2)
    cmd = [sys.executable, '-B', '-X', 'utf8']
    if 版:
        cmd += [str(Path(團隊系統) / '鎖版跑.py'), f'--版={版}']
    cmd += [str(量檔)] + list(參數) + [f'--最多等分={等}']
    e = dict(os.environ if env is None else env, 量跑號=跑號, PYTHONIOENCODING='utf-8')
    出檔 = Path(出檔) if 出檔 else Path(os.environ.get('TEMP', '.')) / '量跑' / f'{跑號}.log'
    t0 = time.time()
    try:
        rc, 文 = 安全啟動.跑(cmd, 出檔, 逾時秒, cwd=語法模組, env=e, 排程=False)
    except 安全啟動.逾時 as x:
        raise 量跑失敗(f'跑號 {跑號} 逾時 {逾時秒} 秒（log {出檔}）：{x}')
    if rc:
        raise 量跑失敗(f'跑號 {跑號} rc {rc}（3＝排程沒排到），沒結果；log {出檔} 尾：{文[-600:]}')
    路們 = 找(跑號, t0)
    if len(路們) != 1:
        raise 量跑失敗(f'跑號 {跑號} rc 0 但跑號相符的結果檔有 {len(路們)} 份（{[p.name for p in 路們]}），不退回讀舊檔')
    return (路們[0], 核對(路們[0], 跑號))
if __name__ == '__main__':
    if sys.argv[1:2] == ['自測']:
        import tempfile
        d = Path(tempfile.mkdtemp(prefix='量跑自測_'))
        env = dict(os.environ, MEMSCHED_JSON=str(d / '排程.json'), MEMSCHED_MD=str(d / '排程.md'), MEMSCHED_AVAIL_MB='100')
        env.pop('MEMSCHED_HELD', None)
        try:
            跑(['--只問未知', '--方言', '--只題=train-1541', '--標籤=量跑自測'], 逾時秒=300, 最多等分=0.2, env=env)
        except 量跑失敗 as x:
            print('自測過：排不到 → 呼叫端直接失敗：', str(x)[:400])
            raise SystemExit(0)
        raise SystemExit('自測失敗：排不到卻沒丟 量跑失敗')
    print(__doc__)
