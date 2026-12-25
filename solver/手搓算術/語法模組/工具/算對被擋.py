# -*- coding: utf-8 -*-
import collections
import json
import re
import sys
from 對答案 import 同, 該拒

def _判(答, 標: str) -> str:
    if 答 is None:
        return '對' if 該拒(標) else '拒'
    return '對' if 同(str(答), 標) else '錯'

def 兩種(d: dict) -> tuple:
    標, 因 = (str(d['gold']), str(d.get('reason') or d.get('refusal') or ''))
    後 = _判(d['answer'] if d['verdict'] != '拒' else None, 標)
    if d['verdict'] != '拒':
        return (後, 後, '')
    條 = re.sub("「[^」]*」|[A-Za-z0-9/.,$'?: -]+", '…', 因.split('（原答')[0])[:46]
    if (m := re.search('（原答 ([^）]+)）', 因)):
        return (_判(m[1], 標), 後, 條)
    if (m := re.search('新舊兩條路答案不同（新 (.+?)、舊 (.+?)）', 因)):
        return (_判(m[1], 標), 後, '新舊不同（擋之前算新的那個）')
    return ('不明', 後, 條) if '規則守門' in 因 else (後, 後, '')

def 讀(檔: str) -> dict:
    return {d['題號']: d for d in map(json.loads, open(檔, encoding='utf-8'))}

def 一份(檔: str) -> None:
    出 = {k: 兩種(d) for k, d in 讀(檔).items()}
    for i, 名 in enumerate(('擋之前', '擋之後')):
        c = collections.Counter((v[i] for v in 出.values()))
        print(f"{名}：對 {c['對']}／錯 {c['錯']}／拒 {c['拒']}" + (f"／擋了但沒寫原答 {c['不明']}" if c['不明'] else ''))
    誤, 住 = (collections.defaultdict(list), collections.Counter())
    for k, (前, 後, 條) in 出.items():
        if 條 and 前 == '對' and (後 == '拒'):
            誤[條].append(k)
        elif 條 and 前 == '錯':
            住[條] += 1
    print(f'誤擋（算對卻被擋） {sum(map(len, 誤.values()))} 題，擋住錯的 {sum(住.values())} 題')
    for 條 in sorted(誤, key=lambda c: -len(誤[c])):
        print(f"  誤擋 {len(誤[條])}／擋住錯 {住[條]}｜{條}｜{' '.join(誤[條][:8])}")

def 比(前檔: str, 後檔: str) -> None:
    甲, 乙 = (讀(前檔), 讀(後檔))
    c = collections.defaultdict(list)
    for k in 甲.keys() & 乙.keys():
        (算甲, 交甲, _), (算乙, 交乙, _) = (兩種(甲[k]), 兩種(乙[k]))
        if (算甲, 交甲) == (算乙, 交乙):
            continue
        if 交乙 == '對' != 交甲:
            c['多會算了' if 算甲 != '對' else '放出來了（本來就算對，被擋著）'].append(k)
        elif 交甲 == '對' != 交乙:
            c['被擋掉了（還是算對）' if 算乙 == '對' else '算不出來或算錯了'].append(k)
        elif 交乙 == '錯' != 交甲:
            c['多答錯了'].append(k)
        elif 算乙 == '對' != 算甲:
            c['會算了，可是還被擋著'].append(k)
    for 名 in ('多會算了', '放出來了（本來就算對，被擋著）', '會算了，可是還被擋著', '被擋掉了（還是算對）', '算不出來或算錯了', '多答錯了'):
        print(f"{名} {len(c[名])} 題 {' '.join(sorted(c[名])[:12])}")
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1] == '--比':
        比(*sys.argv[2:4])
    else:
        for 檔 in sys.argv[1:]:
            print(f'── {檔}')
            一份(檔)
