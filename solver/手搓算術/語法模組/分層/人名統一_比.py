# -*- coding: utf-8 -*-
import importlib.util
import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import 題文正規

def _參(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
目標 = [('英文讀解_代指段', '_人名們', '題'), ('英文樣板_使用者規則一', '_十四名們', '句'), ('英文樣板_A1四十七', '_名們50', '句'), ('英文樣板_A1四十二', '人名們', '題'), ('英文讀解_比率表', '_人名', '題'), ('英文讀解_比率表', '_人們', '題'), ('英文樣板_A1四十', '_人名', '題'), ('英文讀解_A1八八', '_主詞', '句'), ('英文樣板_A1三十九', '_人線', '題'), ('英文讀解_A1百一', '_人名們', '題'), ('英文讀解_A1八九', '_主詞', '句'), ('英文讀解_問句', '_主詞', '句'), ('英文樣板_A1四十四', '名位', '題'), ('英文樣板_A1四十五', '_名們', '題'), ('英文樣板_A1四十六', '_名們', '題'), ('所求', '_八十多人', '題'), ('英文讀解_上位', '_主人', '題尾')]
_無窗 = 134217728 if os.name == 'nt' else 0

def _舊模組(名, 基準, 暫):
    src = subprocess.run(['git', 'show', f'{基準}:./{名}.py'], cwd=MOD, capture_output=True, creationflags=_無窗).stdout
    p = Path(暫) / f'_舊_{名}.py'
    p.write_bytes(src)
    spec = importlib.util.spec_from_file_location(f'_舊_{名}', p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def _規(x):
    if isinstance(x, set):
        return sorted(x, key=str)
    return x

def main():
    基準 = _參('--基準', 'HEAD')
    只 = set((_參('--只') or '').split(',')) - {''}
    前 = int(_參('--前', '0') or 0)
    暫 = Path(os.environ.get('TEMP', str(HERE))) / '人名統一_比_舊版'
    暫.mkdir(exist_ok=True)
    L = [json.loads(l)['question'] for l in open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    if 前:
        L = L[:前]
    差檔 = HERE / '人名統一_差異.jsonl'
    總 = Counter()
    t0 = time.time()
    with open(差檔, 'w', encoding='utf-8') as 差:
        for 模, 函, 入 in 目標:
            if 只 and 函 not in 只 and (f'{模}.{函}' not in 只):
                continue
            新模 = importlib.import_module(模)
            舊模 = _舊模組(模, 基準, 暫)
            if hasattr(新模, '_HERE'):
                舊模._HERE = 新模._HERE
            新f, 舊f = (getattr(新模, 函), getattr(舊模, 函))
            計 = Counter()
            例 = 0
            for i, q in enumerate(L):
                if 入 == '題':
                    參們 = [(q,)]
                elif 入 == '題尾':
                    參們 = [(q, len(q))]
                else:
                    參們 = [(s,) for s in 題文正規.切句(q, '舊') if s.strip()]
                題關異 = 題開異 = False
                for 參 in 參們:
                    os.environ['人名統一'] = '0'
                    try:
                        a = _規(舊f(*參))
                    except Exception as e:
                        a = f'例外 {type(e).__name__}'
                    try:
                        b = _規(新f(*參))
                    except Exception as e:
                        b = f'例外 {type(e).__name__}'
                    os.environ['人名統一'] = '1'
                    try:
                        c = _規(新f(*參))
                    except Exception as e:
                        c = f'例外 {type(e).__name__}'
                    os.environ['人名統一'] = '0'
                    if a != b:
                        題關異 = True
                    if a != c:
                        題開異 = True
                        if 例 < 40:
                            例 += 1
                            差.write(json.dumps({'函式': f'{模}.{函}', '題號': f'train-{i}', '輸入': str(參[0])[:300], '舊': a, '新': c}, ensure_ascii=False, default=str) + '\n')
                計['關異'] += 題關異
                計['開異'] += 題開異
            總[模, 函] = 計
            print(f"{模}.{函}（{入}）：關臂 {len(L) - 計['關異']}/{len(L)} 相同｜開臂 不同 {計['開異']} 題（{time.time() - t0:.0f} 秒）", flush=True)
    print('差異例：', 差檔)
if __name__ == '__main__':
    main()
