# -*- coding: utf-8 -*-
import os, sys
from pathlib import Path
根 = Path(__file__).resolve().parents[1]
if not (根 / '接基本行.py').is_file():
    根 = Path.cwd()
sys.path[:0] = [str(根)]
import 接基本行

def 現況() -> dict:
    登 = 接基本行.登記()
    零件 = {n: 接基本行.開(n) for n in 登['部件']}
    附 = {n: 接基本行.開(n) for n in ('提到', '中文') if n in 登}
    return {'走新入口': {'1': '開'}.get(os.environ.get('走新入口', '1'), '關'), '整題零件': {'交': '開（會交答案）', '': '關', None: '關'}.get(os.environ.get('ZHENGTI_LINGJIAN'), '只記不交'), '零件': 零件, '附': 附, '臨時設的': os.environ.get('吃基本行', '')}

def 一行() -> str:
    x = 現況()
    開 = [n for n, v in x['零件'].items() if v]
    return f"走新入口＝{x['走新入口']}｜整題零件＝{x['整題零件']}｜零件開 {len(開)}/{len(x['零件'])}：" + ('全部' if len(開) == len(x['零件']) else '、'.join(開) or '沒有') + ''.join((f"｜{n}＝{('開' if v else '關')}" for n, v in x['附'].items())) + (f"｜（臨時設 吃基本行={x['臨時設的']}）" if x['臨時設的'] else '')
if __name__ == '__main__':
    print(一行())
    登 = 接基本行.登記()['部件']
    for n, v in 現況()['零件'].items():
        print('開' if v else '關', n, '｜', 登[n].get('主人', ''), '｜', 登[n].get('會', ''))
