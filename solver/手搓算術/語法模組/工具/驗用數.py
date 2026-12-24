# -*- coding: utf-8 -*-
import importlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
根 = Path(__file__).resolve().parent.parent
句們 = ['Ann gave Tom 3 pens.', 'Mia lost 7 keys at school.', 'Leo bought 4 lamps.', 'Ann has 6 more pens than Tom.', 'Tom has 5 fewer cups than Mia.', 'There are 24 cars in the lot.', '9 of the cars are red.', 'Each box holds 8 pens.', 'Ben has 5 boxes.', 'A pen costs 7 dollars.', 'The price rose by 3 dollars.', 'There are 6 cats and 9 birds in the barn.', 'The box has 5 red balls and 8 blue balls.', 'Tom packed 4 bags with 7 apples each.', 'There are 30 roses in the garden. 9 of the roses are red. The rest are pink.', 'A class has 28 students. 12 of them are boys.', 'The rope is 9 feet long.', 'Tom ran 5 miles in 2 hours.', 'Each stool has 3 legs. There are 4 stools and 6 chairs.']

def 跑(名: str, 加: int) -> list:
    碼 = f'\nimport sys, os, json, re, inspect\nsys.path.insert(0, {str(根)!r}); os.environ["詞類帳寫"] = "0"\nimport 基本\n真 = 基本.讀\ndef 假(句, *a, **k):\n    出 = []\n    for y in 真(句, *a, **k):\n        g = y.split("｜")\n        if g[0] == "數" and re.fullmatch(r"\\d+", g[1]) and g[2].lower() not in ("a", "an"):\n            g[1] = str(int(g[1]) + {加})\n        出.append("｜".join(g))\n    return 出\n基本.讀 = 假\nimport importlib\nm = importlib.import_module({名!r})\n吃 = next(iter(inspect.signature(m.讀).parameters))          # 句、句們、行們、行們們\n一句 = 吃 == "句"\n果 = []\nfor s in {句們!r}:\n    try:\n        段 = re.split(r"(?<=\\.) ", s)\n        if 一句 and len(段) > 1:\n            果.append([]); continue\n        多句 = [基本.讀(x) for x in 段]\n        r = m.讀(s) if 吃 == "句" else m.讀(段) if 吃 == "句們" else []\n        if 吃 in ("行們", "行們們"):          # 有的收一句的行，有的收好幾句的，名字看不出來：兩種都試\n            for 給 in (多句, 多句[0]):\n                try:\n                    r = r or m.讀(給)\n                except Exception:\n                    pass\n        果.append([str(x) for x in r])\n    except Exception as e:\n        果.append(["當掉 " + repr(e)[:120]])\nprint("〔果〕" + json.dumps(果, ensure_ascii=False))\n'
    r = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-W', 'ignore', '-c', 碼], cwd=根, capture_output=True, text=True, encoding='utf-8', timeout=300)
    行 = [l for l in r.stdout.split('\n') if l.startswith('〔果〕')]
    if not 行:
        raise RuntimeError(r.stderr.strip()[-200:])
    return json.loads(行[0][3:])

def 驗(名: str) -> tuple:
    前, 後 = (跑(名, 0), 跑(名, 1000))
    好, 壞 = (0, [])
    for s, a, b in zip(句們, 前, 後):
        n = [x for x in re.findall('\\d+', s)]
        甲 = ' '.join(a)
        if not a or 甲.startswith(('不懂', '當掉')) or (not any((re.search(f'(?<!\\d){x}(?!\\d)', 甲) for x in n))):
            continue
        if a == b:
            壞.append(f'{s}\u3000基本行改了，它還是寫：{甲[:110]}')
        else:
            好 += 1
    return (好, 壞)

def 主(名們: list) -> int:
    if not 名們:
        名們 = ['移轉部件'] if (根 / '移轉部件.py').exists() else []
        名們 += [f'概念.{p.stem}' for p in sorted((根 / '概念').glob('*.py')) if not p.stem.startswith(('測試_', '試算_', '_')) and re.search('(?m)^def 讀\\(', p.read_text(encoding='utf-8'))]
    敗 = 0
    for 名 in 名們:
        try:
            好, 壞 = 驗(名)
        except RuntimeError as e:
            print(f'{名}：跑不起來\u3000{e}')
            敗 = 1
            continue
        print(f"{名}：{('過' if 好 and (not 壞) else '驗不到（它不寫數，或這些句子都不歸它）' if not 壞 else '沒過')}\u3000跟著變 {好} 句、沒跟著變 {len(壞)} 句")
        for x in 壞:
            print('  -', x)
        敗 |= bool(壞)
    return int(敗)
if __name__ == '__main__':
    raise SystemExit(主(sys.argv[1:]))
