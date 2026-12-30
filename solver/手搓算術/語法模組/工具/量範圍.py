# -*- coding: utf-8 -*-
import os
import re
import sys
模 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path[:0] = [模, os.path.dirname(os.path.abspath(__file__))]
os.chdir(模)

def 同類(字: str) -> dict:
    from 基本.查 import 字的用處, 用處的字
    import 換類別
    出 = {}
    for 用 in 字的用處(字.lower()):
        if (們 := [w for w in sorted(用處的字(用)) if w.isascii() and w != 字.lower() and (len(w.split()) == len(字.split()))]):
            出['用處：' + 用] = 們
    if not 出:
        出['各類東西'] = [w for w in dict.fromkeys(換類別.類們.values()) if w != 字.lower()]
    return 出

def 換(題: str, 字: str, 新: str) -> str:
    return re.sub(f'\\b{re.escape(字)}\\b', lambda m: 新[0].upper() + 新[1:] if m[0][0].isupper() else 新, 題)

def 主(a: list) -> None:
    自列 = a.pop(a.index('--換') + 1).split(',') if '--換' in a else None
    a = [x for x in a if x != '--換']
    (該, 題), 字 = (a[0].split('|', 1), a[1])
    import 指揮前置
    from 一題 import _判

    def 對嗎(q):
        r = 指揮前置.事實表答(q) or {}
        標 = None if 該 == '拒' else 該
        判 = _判({'判': '答' if r.get('答') is not None else '拒', **r}, {'標': 標, '應拒': 標 is None})
        return (判 == '對' or (判 == '拒' and 標 is None), r.get('答'))
    原 = 對嗎(題)
    print('原句', '對' if 原[0] else '不對', '答', 原[1], '' if not 原[0] else '｜原句沒有錯，下面只看同類的字')
    if re.search(f'(?:^|[.!?] ){re.escape(字)}\\b', 題) and 字[0].isupper():
        中 = re.sub(f'(^|[.!?] ){re.escape(字)}\\b', lambda m: f'{m[1]}Later, {字.lower()}', 題, count=1)
        中果 = 對嗎(中)
        print('放到句中', '對' if 中果[0] else '不對', '答', 中果[1], '｜句首錯、句中對 → 大小寫的問題，所有字都會，改共用的一個地方')
    for 因, 們 in ({'自己列的': 自列} if 自列 else 同類(字)).items():
        果 = [(w, *對嗎(換(題, 字, w))) for w in 們[:12]]
        錯 = [f'{w}（{答}）' for w, 對, 答 in 果 if not 對]
        比 = len(錯) / len(果)
        層 = '同類都好的' if 原[0] and (not 錯) else '所有字：改基本層或中層一個地方' if 比 >= 0.8 else '一類字：改共用表或讀那一類的一支' if 比 >= 0.2 else '一個字：在表裡加字就好'
        print(f'{因}：換 {len(果)} 個字，錯 {len(錯)} 個 → {層}' + ('｜' + '、'.join(錯) if 錯 else ''))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    主(sys.argv[1:])
