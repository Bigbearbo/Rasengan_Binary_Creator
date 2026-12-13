# -*- coding: utf-8 -*-
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path
模組 = Path(__file__).resolve().parent.parent
題檔 = 模組 / '造表線' / '量測' / 'GPT開發題.jsonl'
輸出 = Path('__internal__/量答句')
無窗 = 134217728

def _參(名, 預設=None):
    if 名 in sys.argv:
        i = sys.argv.index(名)
        return sys.argv[i + 1] if i + 1 < len(sys.argv) else 預設
    return 預設

def _題們():
    out = []
    for l in 題檔.read_text(encoding='utf-8').splitlines():
        if l.strip():
            d = json.loads(l)
            out.append(d)
    return out

def 工人(i, n, 前):
    sys.path.insert(0, str(模組))
    import 引擎
    題們 = _題們()
    if 前:
        題們 = 題們[:前]
    片 = 題們[i::n]
    出 = 輸出 / f'片{i}.jsonl'
    已 = set()
    if 出.exists():
        已 = {json.loads(l)['題號'] for l in 出.read_text(encoding='utf-8').splitlines() if l.strip()}
    with open(出, 'a', encoding='utf-8') as f:
        for d in 片:
            if d['題號'] in 已:
                continue
            q = d['題目']
            os.environ['答句'] = '0'
            os.environ['答案單位'] = '0'
            os.environ.pop('答句自檢重讀', None)
            try:
                r0 = 引擎.解(q)
            except Exception as e:
                r0 = {'欄': '例外', '答': None, '例外': repr(e)[:120]}
            os.environ.pop('答句', None)
            os.environ.pop('答案單位', None)
            os.environ['答句自檢重讀'] = '1'
            try:
                r1 = 引擎.解(q)
            except Exception as e:
                r1 = {'欄': '例外', '答': None, '例外': repr(e)[:120]}
            os.environ.pop('答句自檢重讀', None)
            判 = 引擎.判(r1.get('答'), d['標答'], r1.get('步驟') or ()) if r1.get('欄') == '主' and r1.get('答') is not None else '拒'
            f.write(json.dumps({'題號': d['題號'], '題': q, '標答': d['標答'], '判': 判, '臂0': [r0.get('欄'), None if r0.get('答') is None else str(r0.get('答'))], '臂1': [r1.get('欄'), None if r1.get('答') is None else str(r1.get('答'))], '臂0有單位欄': '單位' in r0 or '答句' in r0, '單位': r1.get('單位'), '單位來源': r1.get('單位來源'), '答句': r1.get('答句'), '答句自檢': r1.get('答句自檢'), '答句重讀': r1.get('答句重讀'), '答顯示': r1.get('答顯示')}, ensure_ascii=False) + '\n')
            f.flush()

def 彙總(抽=10):
    紀 = []
    for p in sorted(輸出.glob('片*.jsonl')):
        紀 += [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]
    N = len(紀)
    差 = [x for x in 紀 if x['臂0'] != x['臂1']]
    漏 = [x for x in 紀 if x['臂0有單位欄']]
    主對 = [x for x in 紀 if x['臂1'][0] == '主' and x['判'] == '對']
    有單位 = [x for x in 主對 if x['單位']]
    有句 = [x for x in 主對 if x['答句']]
    構符 = [x for x in 有句 if x['答句自檢'] == '符']
    構不 = [x for x in 有句 if x['答句自檢'] == '不符']
    重 = {k: sum((1 for x in 有句 if x['答句重讀'] == k)) for k in ('符', '不符', '未驗')}
    重未跑 = sum((1 for x in 有句 if x['答句重讀'] is None))
    print(f'題數 {N}；臂0／臂1 欄＋答 不同 {len(差)} 題；臂0 誤帶單位／答句欄 {len(漏)} 題')
    for x in 差[:10]:
        print('  差：', x['題號'], x['臂0'], '→', x['臂1'])
    print(f'臂1 主答欄答對 {len(主對)} 題')
    p = lambda a: f'{len(a)}（{len(a) * 100 / max(1, len(主對)):.1f}%）'
    print(f'  單位抽到 {p(有單位)}；答句產生 {p(有句)}；自檢（結構＋重讀）通過 {p(構符)}、不符 {len(構不)}')
    print(f"  答句重讀（只對結構符的跑）：符 {重['符']}、不符 {重['不符']}、未驗 {重['未驗']}、沒跑 {重未跑}")
    random.seed(444)
    for x in random.sample(有句, min(抽, len(有句))) if 有句 else []:
        print(f"\n[{x['題號']}] {x['題']}\n  標答 {x['標答']}｜答顯示：{x['答顯示']}｜自檢 {x['答句自檢']}／重讀 {x['答句重讀']}")
    (輸出 / '彙總.json').write_text(json.dumps({'題數': N, '臂差': len(差), '主對': len(主對), '單位': len(有單位), '答句': len(有句), '自檢符': len(構符), '自檢不符': len(構不), '重讀': 重}, ensure_ascii=False), encoding='utf-8')
if __name__ == '__main__':
    輸出.mkdir(parents=True, exist_ok=True)
    if '--彙總' in sys.argv:
        彙總(int(_參('--抽', '10')))
    elif '--工序' in sys.argv:
        工人(int(_參('--工序')), int(_參('--工', '3')), int(_參('--前', '0')))
    else:
        n = int(_參('--工', '3'))
        前 = _參('--前', '0')
        ps = [subprocess.Popen([sys.executable, '-B', '-X', 'utf8', str(Path(__file__)), '--工序', str(i), '--工', str(n), '--前', 前], creationflags=無窗) for i in range(n)]
        for p in ps:
            p.wait()
        彙總(int(_參('--抽', '10')))
