# -*- coding: utf-8 -*-
import collections
import json
import os
import sys
_根 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [_根, os.path.join(_根, '工具')]
import 換問句

def 跑(題檔: str, 只錯: bool=False) -> collections.Counter:
    計 = collections.Counter()
    for 行 in open(題檔, encoding='utf-8'):
        對 = json.loads(行)
        印, 果 = ([], {})
        for 邊 in ('敘', '問'):
            題, 標 = 對[邊]
            r = 換問句.指揮.解一題(題)
            果[邊] = 換問句.判(r, 標)
            計[邊 + 果[邊]] += 1
            答 = r.get('答') if r.get('判') == '答' else '拒：' + str(r.get('因'))[:110]
            印.append(f"   {邊} {果[邊]}｜標 {標}｜{答}｜{r.get('答者') or '-'}｜{題}")
        計['對數'] += 1
        計['兩邊都對'] += 果['敘'] == 果['問'] == '對'
        計['只會敘述'] += 果['敘'] == '對' != 果['問']
        計['只會問句'] += 果['問'] == '對' != 果['敘']
        if not (只錯 and 果['敘'] == 果['問'] == '對'):
            print(f"◆ {對['類']}", *印, sep='\n')
    print(f"\n{計['對數']} 對：兩邊都對 {計['兩邊都對']}、只會敘述 {計['只會敘述']}、只會問句 {計['只會問句']}；敘述 對 {計['敘對']}／錯 {計['敘錯']}／拒 {計['敘拒']}，問句 對 {計['問對']}／錯 {計['問錯']}／拒 {計['問拒']}")
    return 計
if __name__ == '__main__':
    檔 = [x for x in sys.argv[1:] if x.endswith('.jsonl')]
    跑(檔[0] if 檔 else os.path.join('分層', '敘問成對_1223.jsonl'), '--錯' in sys.argv)
