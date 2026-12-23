# -*- coding: utf-8 -*-
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
此 = Path(__file__).resolve().parent
模 = 此.parent
頭 = '"""Tom has 2 dogs. How many legs?"""\n'
壞 = []

def 跑(碼: str, 測: str=None, 誰='電腦Codex', 多=None):
    with tempfile.TemporaryDirectory(prefix='測守_') as t:
        t = Path(t)
        for 名 in ('新', '舊'):
            (t / 名 / '工具').mkdir(parents=True)
            shutil.copytree(此 / '方言表', t / 名 / '工具' / '方言表')
            shutil.copy(模 / '數詞.py', t / 名 / '數詞.py')
        (t / '新' / '小讀者.py').write_text(頭 + 碼, encoding='utf-8')
        if 測:
            (t / '新' / '測試_小讀者.py').write_text(測, encoding='utf-8')
        for 人, 列 in (多 or {}).items():
            (t / '新' / '工具' / '方言表' / f'{人}.json').write_text(json.dumps({'誰': 人, '寫法': 列, '換過': []}, ensure_ascii=False), encoding='utf-8')
        r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(此 / '守設計.py'), '換', str(t / '新'), '--比', str(t / '舊'), '--誰', 誰, '--放', str(t)], capture_output=True, text=True, encoding='utf-8', env={**os.environ, 'PYTHONPATH': str(模)})
        報 = json.loads(next(t.glob('守設計報告_*/報告.json')).read_text(encoding='utf-8')) if list(t.glob('守設計報告_*/報告.json')) else {'換了': [], '沒換': [], '崩': r.stderr[-500:]}
        表 = t / '新' / '工具' / '方言表' / f'{誰}.json'
        return ((t / '新' / '小讀者.py').read_text(encoding='utf-8'), 報, r.returncode, json.loads(表.read_text(encoding='utf-8')) if 表.exists() else None)

def 值(碼: str, 式: str):
    with tempfile.TemporaryDirectory(prefix='測守_') as t:
        Path(t, '小讀者.py').write_text(碼, encoding='utf-8')
        r = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-c', f'import sys;sys.path[:0]=[{t!r},{str(模)!r}]\nimport 小讀者 as m\nprint({式})'], capture_output=True, text=True, encoding='utf-8')
        return r.stdout.strip() or r.stderr.strip()[-200:]

def 要(名, 真, 看=''):
    print(('過\u3000' if 真 else '沒過 ') + 名 + ('' if 真 else f'｜{看}'))
    if not 真:
        壞.append(名)
碼, 報, _, 表 = 跑('_打 = {"dozen": 12, "hundred": 100}\n\n\ndef 找(w):\n    return _打.get(w)\n')
要('① 只認 dozen 的表，換完 score 還是不認得', '數詞.倍' in 碼 and 值(碼, '[m.找("dozen"), m.找("score")]') == '[12, None]', [碼, 報])
要('換過的記進他的表', 表['換過'] and 表['換過'][0]['次'] == 1, 表)
碼, 報, *_ = 跑('_數 = {"one": 1, "two": 2}\n\n\ndef 找(w):\n    return _數.get(w)\n')
要('② 不認得的字換完還是 None，不是 0', '數詞.個' in 碼 and 值(碼, '[m.找("two"), m.找("zork")]') == '[2, None]', [碼, 報])
原 = '_幣 = {"penny": 1, "nickel": 5}\n'
碼, 報, *_ = 跑(原)
要('③ penny 是 1 分還是 1 枚看不出來：不換，問作者', 碼 == 頭 + 原 and 'penny' in str(報['沒換']), 報)
原 = '_分 = {"third": 3, "fourth": 4}\n'
碼, 報, *_ = 跑(原)
要('third 是第三還是三分之一：不換', 碼 == 頭 + 原 and 報['沒換'], 報)
碼, 報, _, 表 = 跑('def 甲(w):\n    return 倍率(w)\n\n\ndef 乙(w):\n    return 分母(w.lower())\n')
要('half：倍率是 1/2、分母是 2、不認得是 None', 值(碼, '[str(m.甲("half")), m.乙("HALF"), m.甲("zork")]') == "['1/2', 2, None]", [碼, 報])
要('括號裡的東西原封不動', '數詞.分母值.get(w.lower())' in 碼, 碼)
碼, 報, 離, _ = 跑('def 甲(w):\n    return 查數(w)\n')
要('查數：不換，問是哪個意思，不給過', '查數(w)' in 碼 and '倍率()' in str(報['沒換']) and (離 == 1), [報, 離])
碼, 報, *_ = 跑('def 倍率(w):\n    return 7\n\n\n甲 = 倍率("half")\n')
要('自己有寫一個 倍率()：不是方言，不碰', not 報['換了'] and (not 報['沒換']) and ('數詞' not in 碼), 報)
碼, 報, *_ = 跑('def 甲(w):\n    return 倍率(w)\n', 誰='視窗opus99號')
要('別人的方言不替我換，告訴我誰有', '倍率(w)' in 碼 and '電腦Codex 的表裡有' in str(報['沒換']), 報)
碼, 報, *_ = 跑('def 甲(a):\n    return 換算(a, "day")\n', 誰='視窗opus99號')
要('共用的大家都能用：一週 7 天', 值(碼, 'm.甲("week")') == '7', [碼, 報, 值(碼, 'm.甲("week")')])
原 = '_數 = {"one": 1, "two": 2}\n'
碼, 報, *_ = 跑(原, "print('失敗 1')\nraise SystemExit(1)\n")
要('自測換之前就沒過：不換，不能當成沒事', 碼 == 頭 + 原 and '換之前就沒過' in str(報['沒換']), 報)
碼, 報, *_ = 跑(原, "print(open('小讀者.py',encoding='utf-8').read().count('one'), len(open('小讀者.py',encoding='utf-8').read()))\nprint('全過')\n")
要('自測中間有一行變了、最後一行一樣：改回去', 碼 == 頭 + 原 and '自測結果變了' in str(報['沒換']), 報)
碼, 報, *_ = 跑('def 甲(w):\n    return 倍率(w)\n', "import 小讀者\nassert 小讀者.甲('half') == 2, '要 2'\n")
要('方言換完自測沒過（作者要的其實是 2）：改回去', '倍率(w)' in 碼 and '自測沒過' in str(報['沒換']), 報)
碼, 報, *_ = 跑('數詞 = 3\n\n\ndef 甲(w):\n    return 倍率(w)\n')
要('自己有東西叫 數詞：不換', '倍率(w)' in 碼 and '撞名' in str(報['沒換']), 報)
一 = {'寫': '幾打', '收': ['數'], '換成': '〔數〕 / 12', '匯入': 'import 數詞', '意思': '幾個 12', '查不到': ''}
with tempfile.TemporaryDirectory(prefix='測守_') as t:
    夾 = Path(t, '工具', '方言表')
    夾.mkdir(parents=True)
    for 人, 列 in (('甲', [一]), ('乙', [一, {**一, '寫': '半', '換成': '〔數〕 / 2'}]), ('丙', [{**一, '寫': '半', '換成': '〔數〕 * 2'}])):
        (夾 / f'{人}.json').write_text(json.dumps({'誰': 人, '寫法': 列, '換過': []}, ensure_ascii=False), encoding='utf-8')
    subprocess.run([sys.executable, '-B', '-X', 'utf8', str(此 / '守設計.py'), '方言', t], capture_output=True)
    果 = {p.stem: [x['寫'] for x in json.loads(p.read_text(encoding='utf-8'))['寫法']] for p in 夾.glob('*.json')}
    要('兩個人都這樣寫、意思一樣：搬到共用；意思不一樣：各留各的', 果 == {'甲': [], '乙': ['半'], '丙': ['半'], '共用': ['幾打']}, 果)
print(f"\n{('全過' if not 壞 else '沒過 ' + str(len(壞)) + ' 條')}")
raise SystemExit(bool(壞))
