# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 題文正規
import 每句出事實
拒因換白話表 = [('有數，沒有句型對上', '有數字，但這種說法還沒學過'), ('動詞方向查不到（(.+?)）', '不知道「\\1」是變多、變少還是不變'), ('動詞方向查不到', '不知道這個動詞是變多、變少還是不變'), ('代名詞沒有指向', '代名詞（it／they／them）不知道指誰'), ('移轉句沒寫物', '沒看懂是什麼東西在增減'), ('有得失事件但沒有?寫?數', '有增減，但沒說是多少'), ('分類句的帳主', '沒看懂這是誰的、哪一種東西'), ('or 二選一沒說是哪個', '兩個數字只能選一個，題目沒說是哪個'), ('問的(?:是)?哪一?個.*不明', '問的是哪一個，沒看懂'), ('問句型還沒做|這個說法還沒做|所求描述有|剩餘問句交率問卡', '這種問法還沒學過'), ('^【規則守門】沒有.*一定比例', '只說不是全部，沒說剩多少'), ('題給量不精確', '題目給的數不是確定的（more than、at least…）'), ('沒有帳|帳上沒有', '問的人或東西，對不上前面讀到的'), ('率量沒接到', '前面有一個數字不知道怎麼用'), ('解不出|模擬未定|對不上', '每句都讀懂了，但算式接不起來')]

def 拒因換成白話(因: str) -> str:
    因 = str(因 or '')
    for 式, 話 in 拒因換白話表:
        if (m := re.search(式, 因)):
            return m.expand(話)
    話 = re.sub('^(?:【[^】]*】)+', '', 因.split('｜')[0]).replace('（不猜）', '')
    return re.sub('：[A-Z][^：]*$', '', 話)[:80] or '這種說法還沒學過'

def 列出哪句沒懂(因: str, 題: str='') -> tuple[list[str], list[str]]:
    因 = str(因 or '')
    表 = {k: v for k, v in 每句出事實.讀跡表.items() if v}
    跡 = next((v for k, v in 表.items() if k and k in 因), None) or max(表.values(), key=len) if 表 else {}
    白, 細 = ([], [])
    for i, (句, 成, 試) in sorted(跡.items()):
        if 成:
            細.append(f'第{i + 1}句 ✓ {成}：{句}')
            continue
        細.append(f'第{i + 1}句 ✗ 讀不懂：{句}')
        略 = [名 for 名, x in 試 if str(x or '不歸').startswith('不歸') or '無匹配' in str(x)]
        細 += [f"\u3000\u3000{名}：{str(x).removeprefix(名 + '：')[:160]}" for 名, x in 試 if 名 not in 略]
        if 略:
            細.append('\u3000\u3000不是它們管的句型：' + '、'.join(略))
        if not 句.endswith('?'):
            內因 = next((str(x) for 名, x in 試 if 名 == '內建句型'), '')
            白 += [f'第{i + 1}句看不懂：{句}', f'\u3000沒懂的地方：{拒因換成白話(內因 or 因)}']
    if not 白:
        句們 = [s.strip() for s in 題文正規.切句(題.strip())] if 題.strip() else []
        尾 = 因.split('｜')[0].split('：')[-1].strip()[:30]
        指 = next((i for i, s in enumerate(句們) if s.rstrip('.?!') and (s.rstrip('.?!')[:60] in 因 or (len(尾) > 8 and 尾 in s))), len(句們) - 1)
        話 = 拒因換成白話(因)
        白 = [f"{('問句' if 指 == len(句們) - 1 else f'第{指 + 1}句')}沒接上：{句們[指]}", f'\u3000沒懂的地方：{話}'] if 句們 else [f'沒懂的地方：{話}']
    return (白, 細)
