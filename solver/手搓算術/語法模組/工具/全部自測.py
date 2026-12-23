# -*- coding: utf-8 -*-
import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path
本 = Path(__file__).resolve().parent.parent
會被寫 = ['教材/上線.json', '英文階梯/實體閘門事件.jsonl', '英文階梯/概念表_分/詞類帳.jsonl', '造表線/查詢帳_WordNet.jsonl', '介面/讀不懂帳.jsonl']
_敗 = re.compile('(?:敗|錯|不合|沒過|失敗)[ ：:]*([1-9]\\d*)\\b|\\b([1-9]\\d*) 個沒過')

def 跑(檔: Path, 限: int):
    文 = 檔.read_text(encoding='utf-8', errors='replace')
    令 = [sys.executable, '-B', '-X', 'utf8']
    令 += ['-m', 'pytest', '-q', '-p', 'no:cacheprovider', 檔.name] if re.search('^def test_', 文, re.M) and '__main__' not in 文 else [檔.name]
    t = time.time()
    try:
        r = subprocess.run(令, cwd=檔.parent, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=限, env=dict(os.environ, PYTHONIOENCODING='utf-8'), creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        出, 碼 = (r.stdout.decode('utf-8', 'replace'), r.returncode)
    except subprocess.TimeoutExpired:
        出, 碼 = (f'逾時 {限} 秒', '逾時')
    行們 = [l for l in 出.splitlines() if l.strip()]
    壞 = 碼 != 0 or any((_敗.search(l) for l in 行們[-3:])) or any((l.startswith('敗 ') for l in 行們))
    return (壞, 碼, 行們, time.time() - t)

def 主():
    a = argparse.ArgumentParser()
    a.add_argument('--樹')
    a.add_argument('--只', default='')
    a.add_argument('--限', type=int, default=900)
    a = a.parse_args()
    根 = Path(a.樹) / '專案' / '手搓算術' / '語法模組' if a.樹 else 本
    原 = {f: (根 / f).read_bytes() for f in 會被寫 if (根 / f).exists()}
    檔們, 沒過 = (sorted((f for f in 根.glob('測試_*.py') if a.只 in f.name)), [])
    try:
        for f in 檔們:
            壞, 碼, 行們, 秒 = 跑(f, a.限)
            print('沒過' if 壞 else '過', f.stem, f'{秒:.0f} 秒', (行們[-1] if 行們 else '（沒有輸出）')[:160], flush=True)
            if 壞:
                沒過.append(f.stem)
                for l in [l for l in 行們 if l.startswith(('敗', '不過', '✗', '❌', 'FAILED', 'E '))][:6] or 行們[-3:]:
                    print('     ', l[:240], flush=True)
    finally:
        for f, 內 in 原.items():
            (根 / f).write_bytes(內)
    print(f"共 {len(檔們)} 支，沒過 {len(沒過)}：{'、'.join(沒過)}")
    return 1 if 沒過 else 0
if __name__ == '__main__':
    sys.exit(主())
