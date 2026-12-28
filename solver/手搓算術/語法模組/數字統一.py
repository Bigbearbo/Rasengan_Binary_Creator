# -*- coding: utf-8 -*-
import re
import 螺旋語 as 語
from 數量正規 import 正規
_界 = re.compile("(?<![A-Za-z])'|'(?![A-Za-z])")

def 轉換(原文: str) -> str:
    頭, _, 題 = 原文.partition('\n')
    if 語.取(原文.splitlines(), '不懂'):
        return 原文

    def 讓位(原因):
        欄 = {'誰': '數字統一', '詞': 原因, '原句': 題.replace('\r', '').strip()}
        補 = 語.行('不懂', *(欄.get(k, '') for k in 語.格式()['欄']['不懂']))
        return 原文 + ('' if 原文.endswith('\n') else '\n') + 補
    try:
        包, 內 = 語.拆信(原文)
    except ValueError:
        return 讓位('缺版本或格式未知')
    if 語.取(內, '不懂'):
        return 原文
    表 = 語.版本表()
    上限 = {}
    for 詞 in 表['詞'].values():
        名 = 詞['包']
        上限[名] = max(上限.get(名, 0), 詞['起'])
    if '核心' not in 包 or any((not 1 <= v <= 上限.get(k, 0) for k, v in 包.items())):
        return 讓位('版本=' + 頭.strip())
    for 號, 格 in 表['格式'].items():
        前 = 格['行頭']['版']
        if 頭.startswith(前):
            宣告 = 頭[len(前):].split()
            if 宣告 == ([f'格式v{號}'] if 號 != '1' else []) + [f'{k}v{v}' for k, v in 包.items()]:
                break
    else:
        return 讓位('版本=' + 頭.strip())
    原行 = 題.splitlines(keepends=True)
    文 = 語.取(內, '文')
    if len(文) != 1 or not 文[0].strip() or any((語.種類(x) not in ('文', '掛') for x in 內)):
        return 讓位('需單行原題')
    段 = _界.split(文[0].rstrip('\r'))
    if len(段) % 2 == 0:
        return 讓位('一階標記未閉合')
    for i in range(0, len(段), 2):
        段[i], _, 原因 = 正規(段[i])
        if 原因:
            return 讓位(原因)
    for i, x in enumerate(原行):
        if 語.種類(x, int(號)) == '文':
            原行[i] = 格['行頭']['文'] + "'".join(段) + x[len(x.rstrip('\r\n')):]
            break
    return 頭 + '\n' + ''.join(原行)
