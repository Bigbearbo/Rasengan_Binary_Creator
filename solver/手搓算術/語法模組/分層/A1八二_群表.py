# -*- coding: utf-8 -*-
import json
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def 主():
    出 = _參('--出') or sys.exit('要 --出')
    限 = int(_參('--限', '0'))
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    解 = 服.遠端解(服.連線檔(), None, {})
    t0 = time.time()
    已 = set()
    if '--續' in sys.argv and Path(出).exists():
        舊 = [json.loads(l) for l in open(出, encoding='utf-8') if l.strip()]
        舊 = [d for d in 舊 if not str(d['路']).startswith('例外')]
        已 = {(d['尺'], d['題號']) for d in 舊}
        Path(出).write_text(''.join((json.dumps(d, ensure_ascii=False) + '\n' for d in 舊)), encoding='utf-8')
    with open(出, 'a' if 已 else 'w', encoding='utf-8') as f:
        for 名 in (_參('--尺') or '隨機開發,尺二').split(','):
            L = 倍.題們(名)
            if 限:
                L = L[:限]
            for x in L:
                if (名, x[0]) in 已:
                    continue
                try:
                    r = 解(x[1])
                except Exception as e:
                    r = {'答': None, '欄': '拒', '路': f'例外 {e}', '步驟': [], '拒因': None}
                答 = r['答'] if r['欄'] == '主' else None
                j = 倍._判(名, 答, x[2], r['步驟'])
                f.write(json.dumps({'尺': 名, '題號': x[0], '題': x[1], '標': str(x[2]), '判': j, '欄': r['欄'], '路': r['路'], '答': None if r['答'] is None else str(r['答']), '拒因': r.get('拒因')}, ensure_ascii=False, default=str) + '\n')
                f.flush()
            print(名, len(L), f'{time.time() - t0:.0f}s', flush=True)
if __name__ == '__main__':
    主()
