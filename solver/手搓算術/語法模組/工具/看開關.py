# -*- coding: utf-8 -*-
import os, sys
from pathlib import Path
根 = Path(__file__).resolve().parents[1]
if not (根 / '接基本行.py').is_file():
    根 = Path.cwd()
sys.path[:0] = [str(根)]
import 接基本行

def 整題開著() -> str:
    from 概念 import 整題零件
    開法, 只 = 整題零件.開著的()
    return '關' if not 開法 else '只記不交' if 開法 != '交' else '開（會交答案）' + ('只開 ' + '、'.join(只) if 只 else '全部')

def 現況() -> dict:
    登 = 接基本行.登記()
    零件 = {n: 接基本行.開(n) for n in 登['部件']}
    附 = {n: 接基本行.開(n) for n in ('提到', '中文') if n in 登}
    return {'走新入口': {'1': '開'}.get(os.environ.get('走新入口', '1'), '關'), '整題零件': 整題開著(), '零件': 零件, '附': 附, '臨時設的': os.environ.get('吃基本行', '')}

def 一行() -> str:
    x = 現況()
    開 = [n for n, v in x['零件'].items() if v]
    return f"走新入口＝{x['走新入口']}｜整題零件＝{x['整題零件']}｜零件開 {len(開)}/{len(x['零件'])}：" + ('全部' if len(開) == len(x['零件']) else '、'.join(開) or '沒有') + ''.join((f"｜{n}＝{('開' if v else '關')}" for n, v in x['附'].items())) + (f"｜（臨時設 吃基本行={x['臨時設的']}）" if x['臨時設的'] else '')

def 沒交代(今天: str) -> list:
    sys.path.insert(0, str(根 / '工具'))
    from 守設計 import 欠交代
    return [(n, p.get('主人', ''), 欠) for n, p in 接基本行.登記()['部件'].items() if (欠 := 欠交代(p, 今天)[0])]
if __name__ == '__main__':
    print(一行())
    登 = 接基本行.登記()['部件']
    for n, v in 現況()['零件'].items():
        print('開' if v else '關', n, '｜', 登[n].get('主人', ''), '｜', 登[n].get('會', ''))
    sys.path.insert(0, str(根 / '工具'))
    import 誰收
    if (白 := 誰收.白開(接基本行.登記(), {n for n, v in 現況()['零件'].items() if v})):
        print(f'—— 開著、可是寫的行沒人收 {len(白)} 支（開了答案不會變；誰收寫在 部件登記.json「收件」，全部看 工具/誰收.py）')
        for n, 寫 in 白:
            print('  ', n, '寫', '、'.join(寫))
    import time
    if (欠 := 沒交代(time.strftime('%Y-%m-%d'))):
        print(f'—— 關著、還沒交代或過期的 {len(欠)} 支（考過就一直開、把那格刪掉；不然寫缺什麼、哪天再看，寫法 2026-12-27）')
        for x in 欠:
            print('  ', *x)
