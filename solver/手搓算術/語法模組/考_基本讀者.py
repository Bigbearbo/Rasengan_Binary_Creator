# -*- coding: utf-8 -*-
import sys
import 基本

def 考(檔, 說=False) -> dict:
    分, 組 = ({'一樣的對': 0, '一樣的沒對': 0, '不同的分得開': 0, '不同的混了': 0, '整組全對': 0, '組': 0}, [])
    for 塊 in open(檔, encoding='utf-8').read().split('\n\n'):
        句們 = [x for x in 塊.strip().splitlines() if x and (not x.startswith('#'))]
        if not 句們:
            continue
        準 = 基本.樣子(基本.讀(句們[0]))
        全 = '沒讀' not in 準
        if 說:
            print('＝', 句們[0], '→', 準)
        for 句 in 句們[1:]:
            異 = 句.startswith('≠ ')
            得 = 基本.樣子(基本.讀(句.removeprefix('≠ ')))
            好 = 得 != 準 if 異 else 得 == 準
            全 &= 好
            分[('不同的分得開' if 好 else '不同的混了') if 異 else '一樣的對' if 好 else '一樣的沒對'] += 1
            if 說 and (not 好):
                print('  ✗', 句, '→', 得)
        分['組'] += 1
        分['整組全對'] += 全
    return 分
if __name__ == '__main__':
    print(考(sys.argv[1], '-v' in sys.argv))
