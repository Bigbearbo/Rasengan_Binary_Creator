# -*- coding: utf-8 -*-
import collections, functools, json, os, re, runpy, sys
from fractions import Fraction
from multiprocessing import Pool
from pathlib import Path
此 = Path(__file__).resolve().parent

def 環境少什麼(根=Path('.')) -> list:
    import subprocess, warnings
    少 = []
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        try:
            from nltk.corpus import wordnet as w
            if not w.synsets('apple'):
                少.append('WordNet 查不到 apple')
        except Exception as e:
            少.append(f'WordNet 讀不到（{type(e).__name__}）：nltk_data 的擁有者要是自己（chown -R 自己 ~/nltk_data），版本要跟桌機一樣 nltk 3.10.4')
        try:
            import spacy
            if spacy.__version__ != '3.8.18':
                少.append(f'spacy 是 {spacy.__version__}，桌機是 3.8.18')
        except Exception:
            少.append('沒有 spacy')
    單 = next((x for x in (根 / '分層/該有的檔_1225.txt', 此 / '該有的檔_1225.txt') if x.is_file()), None)
    if not 單:
        return 少 + ['沒有 分層/該有的檔_1225.txt，不知道該有哪些檔（主線上跑 python 開跑.py --寫清單）']
    該 = dict((x.split('\t') if '\t' in x else (x, '') for x in 單.read_text(encoding='utf-8').split('\n') if x))
    改 = 補丁動的(sys.argv[sys.argv.index('--補丁') + 1].split(',')) if '--補丁' in sys.argv else set()
    缺 = [x for x in 該 if not (根 / x).is_file()]
    舊 = [x for x, h in 該.items() if h and x not in 改 and (根 / x).is_file() and (指紋(根 / x) != h)]
    for 名, 們, 尾 in (('少', 缺, ''), ('內容跟清單不同', 舊, '。自己的補丁動到的，用 --補丁 甲.patch,乙.patch 說一聲')):
        if 們:
            少.append(f'{名} {len(們)} 個檔：' + '、'.join(們[:8]) + ('…' if len(們) > 8 else '') + 尾)
    return 少

def 疊壞了(根=Path('.')) -> list:
    sys.path.insert(0, str(此))
    import 守設計
    壞 = [f'有沒套上的補丁 {x.name}' for 夾 in ('', '概念', '基本') for x in (根 / 夾).glob('*.rej')]
    for 夾 in ('', '概念', '基本', '常識'):
        for x in sorted((根 / 夾).glob('*.py')):
            文 = x.read_text(encoding='utf-8-sig', errors='replace')
            if '<<<<<<< ' in 文 or '\n>>>>>>> ' in 文:
                壞.append(f'{夾}/{x.name} 還有衝突記號')
                continue
            if 守設計.略.search(x.name):
                continue
            try:
                f = 守設計.檔(根, str(x.relative_to(根)).replace('\\', '/'))
            except SyntaxError as e:
                壞.append(f'{夾}/{x.name} 第 {e.lineno} 行編不過')
                continue
            壞 += [f'{f.相} 第 {行} 行：{名} 寫了兩次，前面那個不會跑' for 行, 名 in [*((r, n) for r, _, n in 守設計.同名的(f)), *守設計.寫兩次的表(f)] if '守設計放行' not in f.行[行 - 1]]
    壞 += 三一一編不過([x for 夾 in ('', '概念', '基本', '常識', '工具') for x in sorted((根 / 夾).glob('*.py'))])
    return 壞

def 三一一編不過(檔們: list) -> list:
    import io, shutil, subprocess, tokenize
    if (機 := shutil.which('python3.11')):
        碼 = "import sys\nfor p in sys.stdin.read().split(chr(10)):\n    try: compile(open(p, encoding='utf-8-sig').read(), p, 'exec')\n    except SyntaxError as e: print(p, '第', e.lineno, '行 3.11 編不過：', e.msg)"
        return [l for l in subprocess.run([機, '-W', 'ignore', '-X', 'utf8', '-c', 碼], input='\n'.join(map(str, 檔們)), capture_output=True, text=True, encoding='utf-8').stdout.split('\n') if l]
    壞 = []
    for p in 檔們 if hasattr(tokenize, 'FSTRING_START') else []:
        裡 = []
        try:
            for t in tokenize.generate_tokens(io.StringIO(p.read_text(encoding='utf-8-sig')).readline):
                if t.type == tokenize.FSTRING_START:
                    裡.append(t.string.lstrip('rRfF'))
                elif t.type == tokenize.FSTRING_END:
                    裡.pop()
                elif 裡 and t.type == tokenize.STRING and ('\\' in t.string or (len(裡[-1]) == 1 and t.string.lstrip('rRbBuU')[0] == 裡[-1])):
                    壞.append(f'{p} 第 {t.start[0]} 行 3.11 編不過：f 字串裡面有反斜線或同一種引號')
        except (SyntaxError, tokenize.TokenError):
            pass
    return 壞
會自己長的 = ('詞類帳.jsonl', '團隊參數.json')

def 指紋(p) -> str:
    import hashlib
    return hashlib.sha1(p.read_bytes().replace(b'\r\n', b'\n')).hexdigest()[:12]

def 補丁動的(檔們) -> set:
    import re
    出 = set()
    for f in 檔們:
        for m in re.finditer('^(?:\\+\\+\\+|---|rename (?:from|to)|diff --git) "?(?:[ab]/)?(.+?)"?\\t?$', Path(f).read_text(encoding='utf-8', errors='replace'), re.M):
            名 = m[1].encode('latin-1', 'ignore').decode('unicode_escape').encode('latin-1', 'ignore').decode('utf-8', 'ignore') if '\\' in m[1] else m[1]
            if '語法模組/' in 名:
                出.add(名.split('語法模組/')[-1].strip('"'))
    return 出

def 寫清單(根=Path('.')):
    們 = sorted({p.relative_to(根).as_posix() for 式 in ('*.py', '*.json', '教材/讀者/**/*', '概念/**/*', '基本/**/*', '常識/**/*', '英文階梯/概念表_分/*') for p in 根.glob(式) if p.is_file() and '__pycache__' not in p.parts and (p.suffix in ('.py', '.json', '.jsonl', '.md', '.txt')) and ('驗收' not in p.name)})
    們 += ['../../../團隊參數.json']
    (根 / '分層/該有的檔_1225.txt').write_text('\n'.join((f"{x}\t{('' if x.endswith(會自己長的) else 指紋(根 / x))}" for x in 們)) + '\n', encoding='utf-8', newline='\n')
    print('寫了', len(們), '個檔')
if __name__ == '__main__':
    if '--寫清單' in sys.argv:
        寫清單()
        sys.exit()
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    if (壞 := 疊壞了()):
        sys.exit('補丁疊壞了，一題都沒跑：\n  ' + '\n  '.join(壞))
    if (少 := 環境少什麼()):
        sys.exit('這台少東西，先補齊再量，一題都沒跑：\n  ' + '\n  '.join(少))
    if sys.argv[1] != '-':
        os.environ['吃基本行'] = sys.argv[1]
    if '--整題' in sys.argv:
        os.environ['ZHENGTI_LINGJIAN'] = '交'
sys.path[:0] = ['.']

def 值(x):
    x = str(x).strip()
    if (m := re.fullmatch('(\\d{1,2})(?::(\\d\\d))?\\s*([ap])\\.?\\s*m\\.?', x, re.I)):
        return f"{int(m[1])}:{m[2] or '00'}{m[3].lower()}m"
    try:
        return Fraction(x.replace('$', '').replace(',', '').replace('%', '').split()[0])
    except Exception:
        return x.lower()

def 判(a, 標):
    們 = [x.strip() for x in str(標).split('&')]
    if a is None:
        return '拒對' if '拒' in 們 else '拒'
    return '對' if 值(a) in [值(x) for x in 們 if x != '拒'] else '錯'
叫到, _裝 = (set(), [])

def 看叫到():
    if _裝:
        return
    _裝.append(1)
    import importlib
    import 接基本行
    for n, d in 接基本行.登記()['部件'].items():
        模, _, 函 = (d.get('讀') or '').partition(':')
        if not 函:
            continue
        m = importlib.import_module(模)
        for 名 in (函, '讀全'):
            if not hasattr(m, 名):
                continue

            @functools.wraps(getattr(m, 名))
            def 包(*a, _原=getattr(m, 名), _n=n, **k):
                r = _原(*a, **k)
                r = r if isinstance(r, (list, tuple, dict, str)) or r is None else list(r)
                if r and (not isinstance(r, tuple) or any(r)):
                    叫到.add(_n)
                return r
            setattr(m, 名, 包)

def 跑(t):
    import 描述入口 as D
    from 概念 import 行成事實
    q, 標 = t
    o = []
    看叫到()
    叫到.clear()
    for 用 in (None, [行成事實.讀]):
        try:
            a = D.解(q, 用=用).get('答')
        except Exception:
            a = None
        o.append((判(a, 標), None if a is None else str(a)))
    return ([x[0] for x in o], [x[1] for x in o], sorted(叫到))
if __name__ == '__main__':
    看 = 此 / '看開關.py' if (此 / '看開關.py').is_file() else Path('工具/看開關.py')
    print('開關：', runpy.run_path(str(看))['一行']())
    題們 = []
    for l in open(sys.argv[2], encoding='utf-8'):
        if l.strip():
            d = json.loads(l)
            q = d.get('題') or d.get('題目')
            源 = str(d.get('標答來源') or '沒寫')
            真 = None if 源.startswith(('主線', '沒寫', '還沒核', '沒核')) else d.get('標答', d.get('標'))
            題們.append((q, str(真 if 真 is not None else d.get('主線答', d.get('標答', d.get('標')))), '真標答' if 真 is not None else '主線答'))
    with Pool(2) as p:
        R = p.map(跑, [x[:2] for x in 題們], chunksize=10)
    json.dump([[*t, *r] for t, r in zip(題們, R)], open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False)
    for 種 in ('真標答', '主線答'):
        C = [collections.Counter((r[0][i] for t, r in zip(題們, R) if t[2] == 種)) for i in (0, 1)]
        叫 = {'對': '對', '錯': '錯', '拒': '不答', '拒對': '該拒有拒'} if 種 == '真標答' else {'對': '跟主線一樣', '錯': '跟主線不一樣', '拒': '不答', '拒對': '都不答'}
        if sum(C[0].values()):
            print(f'{種} {sum(C[0].values())} 題｜入口 {{', '、'.join((f'{叫[k]} {v}' for k, v in sorted(C[0].items()))), '}｜只用新零件 {', '、'.join((f'{叫[k]} {v}' for k, v in sorted(C[1].items()))), '}')
    import 接基本行
    開 = [n for n, v in runpy.run_path(str(看))['現況']()['零件'].items() if v]
    次 = collections.Counter((n for r in R for n in r[2]))
    print('開著的零件讀出東西的題數：', '、'.join((f'{n} {次[n]}' + ('（沒叫到，不算）' if not 次[n] else '') for n in 開)))
