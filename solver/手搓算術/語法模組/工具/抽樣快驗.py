# -*- coding: utf-8 -*-
import sys
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MOD / '分層'))

def main(a):
    if not a or a[0] in ('-h', '--help') or '--基' not in a:
        print(__doc__)
        return 2
    取 = lambda k, d=None: a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else d
    import 事實表量測 as 量
    受 = None if '--號' not in a else [x for x in (取('--號', '') or '').split(',') if x]
    種子 = 取('--種子')
    r = 量.抽樣快驗(取('--基'), 受, int(取('--抽', 200)), int(種子) if 種子 else None, 取('--標籤', '抽樣'), 取('--樹讀者', '全部'), 樣們=[a[i + 1] for i, x in enumerate(a) if x == '--樣' and i + 1 < len(a)], 前帳=取('--前帳'), 機=取('--機', '本機'))
    print('過' if r == 0 else '未過' if r == 1 else '沒量成')
    return r
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
