# -*- coding: utf-8 -*-
import sys, os, re, json, subprocess, tempfile, tarfile, io, collections, argparse
from pathlib import Path
from fractions import Fraction
這 = Path(__file__).resolve().parent
MOD = 這.parent
無窗 = 134217728 if os.name == 'nt' else 0
基準檔 = ['吸附.py', '英文階梯/概念表.jsonl', '英文階梯/概念表_分', '知識庫/人名性別.json', '知識庫/吸附_所屬部件.json', '語形']
禁字 = ('test', '保留', '驗收半', '盲測', '隨機驗收', '封存')

def 預設題():
    集 = []
    for p in sorted((MOD / '分層' / '吸附驗收').glob('*.jsonl')):
        集.append((p.name, 讀檔(p)))
    for rel in ('分層/換說法/Gemini換說法開發_1213.jsonl', '分層/螺旋語長成/GPT開發池_抽樣.jsonl', '分層/使用者範例運算/範例.jsonl', '分層/螺旋語長成/詞回歸.jsonl'):
        p = MOD / rel
        if p.exists():
            集.append((p.name, 讀檔(p)))
    for p in sorted((MOD.parents[2] / '交換' / '使用者測試').glob('GPT題_1215_*.txt')):
        列 = []
        for l in open(p, encoding='utf-8-sig'):
            m = re.match('^(\\d+)\\|(.+)\\|([^|]+)$', l.strip())
            if m:
                列.append({'題': m.group(2), '標': m.group(3).strip(), '可接受': []})
        集.append((p.name, 列))
    import importlib.util
    spec = importlib.util.spec_from_file_location('Kaggle兩臂', 這 / 'Kaggle兩臂.py')
    K = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(K)
    for 名 in ('公開集', '隨機開發'):
        集們 = K._預設集()[1] if 名 == '公開集' else []
        集.append((名, [{'題': d['題'], '標': d['標']} for d in K.建尺(名, 集們)]))
    return 集

def 讀檔(p):
    列 = []
    for l in open(p, encoding='utf-8-sig'):
        if not l.strip():
            continue
        d = json.loads(l)
        q = d.get('題') or d.get('文') or d.get('英') or d.get('題目') or d.get('question')
        if not q or d.get('標答存疑'):
            continue
        標 = next((d[k] for k in ('標', '標答', '答', 'answer') if d.get(k) is not None), None)
        列.append({'題': q, '標': str(標), '可接受': [str(a) for a in d.get('可接受') or []]})
    return 列

def 取基準(sha, 夾):
    repo = subprocess.run(['git', '-C', str(MOD), 'rev-parse', '--show-toplevel'], capture_output=True, text=True, creationflags=無窗).stdout.strip()
    前 = subprocess.run(['git', '-C', str(MOD), 'rev-parse', '--show-prefix'], capture_output=True, text=True, creationflags=無窗).stdout.strip()
    raw = subprocess.run(['git', '-C', repo, 'archive', '--format=tar', sha, '--', *[前 + x for x in 基準檔]], capture_output=True, check=True, creationflags=無窗).stdout
    with tarfile.open(fileobj=io.BytesIO(raw)) as tf:
        for m in tf.getmembers():
            if m.isfile():
                目 = Path(夾) / m.name[len(前):]
                目.parent.mkdir(parents=True, exist_ok=True)
                目.write_bytes(tf.extractfile(m).read())

def 臂(根, 題檔, 出檔):
    sys.path.insert(0, str(MOD))
    os.chdir(MOD)
    if 根:
        import 概念詞
        概念詞.分檔夾 = Path(根) / '英文階梯' / '概念表_分'
        概念詞.概念表檔 = Path(根) / '英文階梯' / '概念表.jsonl'
        import importlib.util
        spec = importlib.util.spec_from_file_location('吸附', Path(根) / '吸附.py')
        吸 = importlib.util.module_from_spec(spec)
        sys.modules['吸附'] = 吸
        spec.loader.exec_module(吸)
    else:
        import 吸附 as 吸
    答們 = []
    for q in json.load(open(題檔, encoding='utf-8')):
        try:
            r = 吸.解(q)
        except Exception:
            答們.append('EXC')
            continue
        if r and r.get('字答') is not None:
            答們.append(str(r['字答']).lower())
        elif r is None or r.get('值') is None:
            答們.append(None)
        else:
            v = Fraction(str(r['值']))
            答們.append(str(int(v)) if v == int(v) else str(float(v)))
    json.dump(答們, open(出檔, 'w', encoding='utf-8'), ensure_ascii=False)

def 正(x):
    return ' '.join((t[:-1] if len(t) > 3 and t.endswith('s') else t for t in re.sub('[^\\w\\s]', ' ', str(x).lower()).split() if t not in ('a', 'an', 'the')))

def 判(v, 標):
    if 標 == '拒':
        return '對' if v is None else '錯'
    if v is None:
        return '拒'
    if v == 'EXC':
        return 'EXC'
    try:
        return '對' if abs(float(v) - float(標)) < 1e-09 else '錯'
    except Exception:
        return '對' if 正(v) == 正(標) else '錯'

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('題檔', nargs='*')
    ap.add_argument('--基', default='HEAD')
    ap.add_argument('--臂', help=argparse.SUPPRESS)
    ap.add_argument('--根', help=argparse.SUPPRESS)
    ap.add_argument('--題', help=argparse.SUPPRESS)
    ap.add_argument('--出', help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.臂:
        return 臂(a.根 or None, a.題, a.出)
    for f in a.題檔:
        if any((k in f for k in 禁字)):
            raise SystemExit(f'不跑保留／盲測類題檔：{f}')
    集 = [(Path(f).name, 讀檔(Path(f))) for f in a.題檔] if a.題檔 else 預設題()
    with tempfile.TemporaryDirectory(prefix='吸附層全掃_') as 暫:
        根 = os.path.join(暫, '基準')
        取基準(a.基, 根)
        題檔 = os.path.join(暫, '題.json')
        json.dump([d['題'] for _, 列 in 集 for d in 列], open(題檔, 'w', encoding='utf-8'), ensure_ascii=False)
        env = dict(os.environ, 結果沿用='0', 讀不懂自動報='0', PYTHONIOENCODING='utf-8')
        程 = []
        for 名, 根們 in (('舊', 根), ('新', '')):
            cmd = [sys.executable, '-B', '-X', 'utf8', str(Path(__file__).resolve()), '--臂', 名, '--根', 根們, '--題', 題檔, '--出', os.path.join(暫, 名 + '.json')]
            程.append(subprocess.Popen(cmd, cwd=str(MOD), env=env, creationflags=無窗))
        for p in 程:
            if p.wait() != 0:
                raise SystemExit('有一臂跑失敗（看上面錯誤）')
        舊, 新 = (json.load(open(os.path.join(暫, n + '.json'), encoding='utf-8')) for n in ('舊', '新'))
    總, i, 新錯 = (collections.Counter(), 0, 0)
    for 名, 列 in 集:
        c = collections.Counter()
        for d in 列:
            a0, b0 = (舊[i], 新[i])
            i += 1
            標們 = d.get('可接受') or [d['標']]
            p, n = ('對' if any((判(v, t) == '對' for t in 標們)) else 判(v, d['標']) for v in (a0, b0))
            c['舊' + p] += 1
            c['新' + n] += 1
            if p != n:
                print(f"  {名[:20]} {p}→{n} 標{d['標']} 舊{a0} 新{b0} | {d['題'][:150]}")
                if n in ('錯', 'EXC'):
                    新錯 += 1
        print(名, dict(c))
        總.update(c)
    print('總', dict(總))
    print(f'新錯 {新錯}（{a.基} → 工作區）')
    sys.exit(1 if 新錯 else 0)
if __name__ == '__main__':
    main()
