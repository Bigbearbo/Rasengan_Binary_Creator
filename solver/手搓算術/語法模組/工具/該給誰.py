# -*- coding: utf-8 -*-
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path
四問 = '要不要開新的一支：\n1. 有沒有哪一支的「管什麼」就是這個意思？有 → 補給它。只是換個說法、換個動詞，都算同一個意思。\n2. 是不是幾支舊的組起來的（雞兔同籠＝集合＋每隻幾隻腳）？是 → 不開，當組合考題。\n3. 是不是讀字、分類、換單位、單字對數字？是 → 給基本讀者、文法部件、單位換算、常識，不放零件。\n4. 都不是，而且寫得出一種新的行、三種以上說法寫成同一行、講得出不管什麼 → 開新的，先在 部件登記.json 登記再寫碼。'
根 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(根))
sys.stdout.reconfigure(encoding='utf-8')

def 表() -> dict:
    return json.loads((根 / '部件登記.json').read_text(encoding='utf-8'))

def 印表():
    print('| 零件 | 管什麼 | 寫哪種行 | 不管 → 給誰 | 主人 |\n|---|---|---|---|---|')
    for 名, p in 表()['部件'].items():
        print('| %s | %s | %s | %s | %s |' % (名, p['會'], '、'.join(p.get('寫', [])), '；'.join(('%s → %s' % x for x in p.get('不管', {}).items())) or '沒寫', p['主人']))

def 查() -> list:
    d = 表()
    出 = []
    誰寫 = {}
    for 名, p in d['部件'].items():
        if '寫' not in p:
            continue
        if not p.get('不管'):
            出.append('%s 沒寫不管什麼' % 名)
        出 += ['%s 的「%s」轉給 %s，沒有這支' % (名, k, v) for k, v in p.get('不管', {}).items() if v not in d['部件']]
        for 行 in p['寫']:
            誰寫.setdefault(行, []).append(名)
    return 出 + ['「%s」行有兩個主人：%s' % (k, '、'.join(v)) for k, v in 誰寫.items() if len(v) > 1 and k not in d['共寫']]

def 看(句們: list) -> tuple:
    from 概念 import 傳行
    不算 = ('疑', '不懂', '沒用', '沒乘')
    出, 誰 = ([], Counter())
    for 文 in 句們:
        b = 傳行.傳([s for s in re.split('(?<=[.!])\\s+', 文.strip()) if s])
        寫 = {}
        for p, _, r in b.行:
            if r.split('｜', 1)[0] not in 不算:
                寫.setdefault(p, []).append(r)
        誰.update(寫.keys())
        出.append((文, 寫, [字 for _, 字 in b.漏的數()] + [w for _, w in b.沒人寫()], [r for p, _, r in b.疑們 if p == '基本讀者']))
    n = len(句們)
    全, 半 = ([k for k, v in 誰.items() if v == n], ['%s（%d／%d 種）' % (k, v, n) for k, v in 誰.most_common() if v < n])
    漏 = [x for x in 出 if x[2] or not x[1]]
    if not 誰:
        話 = '沒有一支寫：可能是新概念，也可能是舊概念組起來的，照下面四問走。'
    elif 半:
        話 = '有的說法寫、有的沒寫：%s。先對它的「管什麼」，是同一個意思就補給它，不開新的。' % '、'.join(半)
    elif 漏:
        話 = '每種都有人寫（%s），但有 %d 種還有數沒人認領：先對這幾支管不管，都不管再照四問走。' % ('、'.join(全), len(漏))
    else:
        話 = '每種說法都寫了：%s。看行寫得對不對，不對就是它要改，多半不用開新的。' % '、'.join(全)
    if sum((bool(x[3]) for x in 出)) * 2 >= n:
        話 += '基本讀者自己也有疑，那幾句要先給基本讀者看。'
    return (話, 出)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['--查']:
        洞 = 查()
        print('\n'.join(洞) or '職權表沒有洞')
        sys.exit(1 if 洞 else 0)
    if not a:
        印表()
        print('\n' + 四問)
    elif len(a) < 3:
        sys.exit('同一個意思至少給 3 種說法，一句看不出是功能還是句型')
    else:
        os.chdir(根)
        話, 出 = 看(a)
        for 文, 寫, 漏, 疑 in 出:
            print('・' + 文)
            for p, 行們 in 寫.items():
                print('    %s：%s' % (p, '  '.join(行們)))
            print('    ' + ('沒人認領：' + '、'.join(漏) if 漏 else '數都有人認領') + ('；讀者有疑：' + '、'.join(疑) if 疑 else ''))
        print('→ ' + 話)
        if '四問' in 話:
            print(四問)
