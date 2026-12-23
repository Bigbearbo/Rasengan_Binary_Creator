# -*- coding: utf-8 -*-
import collections
import os
import re
import sys
_根 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def 主(題檔: str, 開頭: str='') -> None:
    sys.path[:0] = [_根, os.path.join(_根, '工具')]
    題檔 = os.path.abspath(題檔)
    os.chdir(_根)
    os.environ['詞類帳寫'] = '0'
    import 入口逐題比
    import 描述入口 as 入
    句們 = list(dict.fromkeys((s for 號, 題, _ in 入口逐題比.讀題(題檔) if 號.startswith(開頭) for s in 入.切題(題)[0])))
    讀者們, 原 = (入.讀者們(), 入._沒交代)
    計, 卡 = (collections.Counter(), collections.Counter())
    for 句 in 句們:
        有數 = '有數' if 入.數們(句) else '沒數'
        果 = []
        for 查 in (原, lambda *_: []):
            入._沒交代 = 查
            行們 = [x for 組 in 入.讀一句(句, 讀者們) for x in 組]
            壞 = [d['詞'] for d in 入.語.取欄(行們, '不懂')]
            果.append(bool(行們) and (not 壞))
            if 查 is 原:
                詞 = 壞
        入._沒交代 = 原
        計[有數, '句'] += 1
        計[有數, '讀懂'] += 果[0]
        計[有數, '不查字會讀懂'] += 果[1]
        if 果[1] and (not 果[0]):
            卡.update(re.findall('[A-Za-z]+', '、'.join(詞).lower()))
    for 類 in ('有數', '沒數'):
        print(f"{類}的句子 {計[類, '句']}：讀懂 {計[類, '讀懂']}；不查每個字的話 {計[類, '不查字會讀懂']}")
    print('擋下的句子最常卡在：' + '、'.join((f'{w} {n}' for w, n in 卡.most_common(25))))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    主(*sys.argv[1:3])
