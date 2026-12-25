# -*- coding: utf-8 -*-
from __future__ import annotations
import sys
from pathlib import Path

def 檔們(夾, 尾: str='.jsonl') -> list:
    return sorted((p for p in Path(夾).glob('*' + 尾) if p.name[:-len(尾)].isdigit()), key=lambda p: int(p.name[:-len(尾)]))

def 寫到哪(夾, 尾: str='.jsonl', MB: float=20) -> Path:
    夾 = Path(夾)
    夾.mkdir(parents=True, exist_ok=True)
    有 = 檔們(夾, 尾)
    if 有 and 有[-1].stat().st_size < MB * 2 ** 20:
        return 有[-1]
    return 夾 / f'{(int(有[-1].name[:-len(尾)]) + 1 if 有 else 1):03d}{尾}'

def 加(夾, 行, 尾: str='.jsonl', MB: float=20) -> Path:
    p = 寫到哪(夾, 尾, MB)
    import 鎖追加_入口
    鎖追加_入口.追加(p, [行] if isinstance(行, str) else list(行))
    return p

def 全部(夾, 尾: str='.jsonl'):
    for p in 檔們(夾, 尾):
        with open(p, encoding='utf-8') as f:
            yield from (l.rstrip('\n') for l in f)

def 切(檔, MB: float=20) -> tuple:
    檔 = Path(檔)
    夾, 限, k, 大, 行數, 出 = (檔.with_suffix(''), int(MB * 2 ** 20), 0, 0, 0, None)
    if 檔們(夾, 檔.suffix):
        raise FileExistsError(f'{夾} 裡已經有切好的，不蓋掉')
    夾.mkdir(parents=True, exist_ok=True)
    with open(檔, 'rb') as f:
        for l in f:
            if 出 is None or 大 >= 限:
                if 出:
                    出.close()
                k, 大 = (k + 1, 0)
                出 = open(夾 / f'{k:03d}{檔.suffix}', 'wb')
            出.write(l)
            大, 行數 = (大 + len(l), 行數 + 1)
    if 出:
        出.close()
    if sum((p.stat().st_size for p in 檔們(夾, 檔.suffix))) != 檔.stat().st_size:
        raise RuntimeError('切完大小對不上（切的時候有人在寫？），重切一次')
    return (夾, k, 行數)

def _自測() -> int:
    import tempfile
    敗 = 0
    with tempfile.TemporaryDirectory() as t:
        夾, 一 = (Path(t) / '紀錄', 1 / 1024)
        for i in range(100):
            加(夾, f'第{i}筆 ' + 'x' * 40, MB=一)
        有 = 檔們(夾)
        敗 += len(有) < 3
        敗 += [l.split()[0] for l in 全部(夾)] != [f'第{i}筆' for i in range(100)]
        前 = 有[0].read_bytes()
        加(夾, ['甲', '乙'], MB=一)
        敗 += 有[0].read_bytes() != 前
        敗 += any((p.stat().st_size > 1024 + 60 for p in 有))
        大 = Path(t) / '大.jsonl'
        大.write_text(''.join((f'{i} 行\n' for i in range(500))), encoding='utf-8', newline='\n')
        果 = 切(大, 一)
        敗 += 果[2] != 500 or [l for l in 全部(果[0])] != [f'{i} 行' for i in range(500)] or (not 大.exists())
        for i in range(1, 1001):
            (Path(t) / '多').mkdir(exist_ok=True)
            (Path(t) / '多' / f'{i:03d}.jsonl').write_text('滿', encoding='utf-8') if i > 998 else None
        敗 += 寫到哪(Path(t) / '多', MB=0).name != '1001.jsonl'
    print('分檔 自測：敗', 敗)
    return 敗
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    a = sys.argv[1:]
    if a[:1] == ['切'] and len(a) > 1:
        夾, k, n = 切(a[1], float(a[a.index('--MB') + 1]) if '--MB' in a else 20)
        print(f'切成 {k} 個檔、{n} 行，放在 {夾}；原檔還在')
    else:
        sys.exit(_自測())
