# -*- coding: utf-8 -*-
import importlib
import json
import re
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
import 讀英文七六_掃 as 掃
組 = 掃._參('--組', '錢幣')
鍵 = {'錢幣': '英文讀解_七六錢幣', '漏算': '英文讀解_七七錢幣漏算', '蓋': '英文讀解_七七錢幣蓋'}[組]
M = importlib.import_module('英文讀解_七六錢幣')

def _觸(q):
    try:
        if 組 == '漏算':
            問 = (re.search('[^.?!]*\\?\\s*$', q.strip()) or re.search('$', '')).group(0)
            return M.適用(q) and bool(M._問錢.search(問)) and (not M._問枚.search(問))
        return M.改寫(q) is not None
    except Exception:
        return True

def _判(r, g):
    答 = r.get('答') if r.get('欄') == '主' else None
    if 答 is None:
        return (None, '拒')
    return (答, '對' if 掃._同(答, g) else '錯')

def main():
    import 服務量測 as 服
    出 = 掃._參('--出') or sys.exit('要 --出')
    掃._觸 = _觸
    檔 = 服.連線檔()
    關 = 服.遠端解(檔, None, {鍵: False})
    開 = 服.遠端解(檔, 關.規則版, {鍵: True})
    if 關.程式版 != 開.程式版:
        sys.exit('兩臂開跑時 code 不同，重來')
    print(f'走服務：程式 {關.程式版[:12]}／規則 {關.規則版[:12]}；開關 {鍵}', flush=True)
    t0 = time.time()
    計 = Counter()
    上限 = int(掃._參('--orca上限', '0'))
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in (掃._參('--池') or 'train,orca').split(','):
            n = 0
            for 號, q, g in 掃._train() if 名 == 'train' else 掃._orca(上限):
                n += 1
                try:
                    ra, rb = (關(q), 開(q))
                except Exception as e:
                    print(f'服務失敗（停手，整臂重量）最後一題 {名} {號}：{type(e).__name__} {e}', flush=True)
                    return
                a, ja = _判(ra, g)
                b, jb = _判(rb, g)
                t = f'{ja}→{jb}'
                計[名, t] += 1
                if t != '對→對' and (a != b or ja != jb):
                    print(f'  [{t}] {名} {號} {a}→{b} 標={g}｜{q[-170:]}', flush=True)
                f.write(json.dumps({'池': 名, '題號': 號, 't': t, '關': a, '開': b, '標': g, '改寫': (M.改寫(q) or [None])[0]}, ensure_ascii=False, default=str) + '\n')
                f.flush()
            print(f'{名}：觸發 {n}（{time.time() - t0:.0f} 秒）', flush=True)
    for k in sorted(計):
        print(k, 計[k])
    print(f'完成 {time.time() - t0:.0f} 秒')
if __name__ == '__main__':
    main()
