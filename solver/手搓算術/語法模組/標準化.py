# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import sys

def _提到(文: str) -> list:
    出 = []
    for 塊 in filter(None, str(文).split('、')):
        if (m := re.fullmatch('([^=]+)=([^=]+)=(.+?)(?:·多)?@(\\d+)', 塊)):
            出.append((m[1], m[2], m[3], int(m[4])))
    return 出

def 看(題: str) -> list:
    import 指揮
    import 描述入口
    import 螺旋語 as 語
    import 題文正規
    import 拆兩句
    import 詞形
    句們 = 題文正規.切句(題)
    短們 = [(句, 短) for 句 in 句們 for 短 in 拆兩句.拆(句)]
    行們 = 描述入口.解(題)
    號 = {d['號']: _提到(d['提到']) for d in 語.取欄([*行們['行們'], *行們['問行們']], '句')}
    出, 全 = ([], {})
    for k, (句, 短) in enumerate(短們):
        換, 類 = (短, {})
        for 代, _, 原, 位 in sorted(號.get(str(k), []), key=lambda x: -x[3]):
            字 = re.match('[A-Za-z$]+' + ' [A-Za-z]+' * (len(原.split()) - 1), 短[位:])
            if 字 and 詞形.單(字[0].split()[-1]).lower()[:2] == 原.split()[-1].lower()[:2]:
                換 = 換[:位] + 代 + 換[位 + len(字[0]):]
                類[代] = 原
        if 短.endswith('?'):
            for 代, 原 in 全.items():
                換 = re.sub('(?i)\\b[a-z]+\\b', lambda m: 代 if m[0][:1].isupper() == 原[:1].isupper() and 詞形.單(m[0]) == 原 else m[0], 換)
                類 |= {代: 原} if 代 in 換 else {}
        全 |= 類
        出.append({'原句': 句, '短句': 短, '換成': 換, '類別': 類})
    return 出
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for 一題 in sys.argv[1:]:
        for d in 看(一題):
            print(d['短句'], '→', d['換成'], '｜', '、'.join((f'{a}＝{b}' for a, b in d['類別'].items())))
