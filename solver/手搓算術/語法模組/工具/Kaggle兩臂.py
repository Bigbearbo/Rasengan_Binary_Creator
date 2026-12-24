# -*- coding: utf-8 -*-
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import time
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
REPO = Path('__internal__/Agent共用')
團隊 = REPO / '專案' / '團隊系統'
工作夾 = Path(os.environ.get('Kaggle兩臂夾', '__internal__/twoarm'))
範本 = HERE / 'Kaggle兩臂_範本.py'
讀檔表 = HERE / 'Kaggle兩臂_讀檔.json'
放行檔 = HERE / 'Kaggle兩臂_放行.json'
判定檔 = HERE / '汙染判定.jsonl'
帳號 = 'linhuijang'
無窗 = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
用量帳 = 團隊 / 'Kaggle' / '用量.jsonl'
用量日檔 = REPO / 'Kaggle-用量.json'
快取夾 = Path('__internal__/公開集兩臂快取')
sys.path.insert(0, str(團隊))
import 雲端量測 as 雲
禁名 = re.compile('(測試|test|封存|驗收|保留|盲測|切半|隨機尺|指紋|金鑰|學生|\\.env|secret|token|credential)', re.I)

def 尺檔名(名):
    return {'公開集': 'set_public.jsonl', '隨機開發': 'set_traindev.jsonl'}[名]

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def _git(*a, text=True):
    p = subprocess.run(['git', '-C', str(REPO), '-c', 'core.quotepath=off', *a], capture_output=True, creationflags=無窗)
    return p.stdout.decode('utf-8').strip() if text else p.stdout

def _解版(x):
    if x == '上批':
        行 = [l for l in (MOD / '分層' / '實驗小助手紀錄.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
        x = json.loads(行[-1])['新']
    sha = _git('rev-parse', '--verify', f'{x}^{{commit}}')
    if not sha:
        raise SystemExit(f'不認得的版：{x}')
    return sha

def _預設集():
    import importlib.util
    spec = importlib.util.spec_from_file_location('公開集兩臂', HERE / '公開集兩臂.py')
    T = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(T)
    return (T, sorted((p.name for p in (MOD / '分層').glob('GPT*.jsonl') if T._是題集(p))))

def _要帶(path, 讀過):
    return path != 雲.題檔 and 雲._要帶(path, 讀過)

def 打包臂(sha, 出, 掃):
    記檔 = 出.with_suffix('.json')
    if 出.exists() and 記檔.exists():
        return dict(json.loads(記檔.read_text(encoding='utf-8')), 沿用=True)
    讀過 = set(json.loads(讀檔表.read_text(encoding='utf-8'))) if 讀檔表.exists() else set()
    剔除, 問題 = ([], [])
    ls = _git('ls-tree', '-r', '-l', sha, *雲.樹, *雲.外加, text=False).decode('utf-8')
    選 = []
    for l in ls.splitlines():
        meta, path = l.split('\t', 1)
        sz = int(meta.split()[3]) if meta.split()[3].isdigit() else 0
        if _要帶(path, 讀過) and (sz <= 雲.資料上限 or path in 讀過):
            選.append(path)
    出.parent.mkdir(parents=True, exist_ok=True)
    tmp = 出.with_suffix(f'.{os.getpid()}.part')
    with tarfile.open(tmp, 'w:gz') as out:
        for i in range(0, len(選), 400):
            raw = subprocess.run(['git', '-C', str(REPO), 'archive', '--format=tar', sha, '--', *選[i:i + 400]], capture_output=True, check=True, creationflags=無窗).stdout
            with tarfile.open(fileobj=io.BytesIO(raw)) as tf:
                for m in tf.getmembers():
                    if not m.isfile():
                        continue
                    b = tf.extractfile(m).read()
                    壞 = 掃.查檔(m.name, b)
                    if 壞:
                        if m.name.endswith('.py') or m.name in 讀過 or '金鑰' in 壞:
                            問題.append(f'{m.name}：{壞}')
                        else:
                            剔除.append(f'{m.name}：{壞}')
                            continue
                    out.addfile(m, io.BytesIO(b))
    r = {'檔數': len(選) - len(剔除), '剔除': 剔除, '問題': 問題}
    try:
        tmp.replace(出)
    except PermissionError:
        tmp.unlink(missing_ok=True)
        if 出.exists():
            return dict(r, 沿用=True)
        raise
    記檔.write_text(json.dumps(r, ensure_ascii=False, indent=0), encoding='utf-8')
    return r

def 建尺(名, 集們):
    列 = []
    if 名 == '公開集':
        池, 序 = ({}, [])
        for 檔 in 集們:
            for l in (MOD / '分層' / 檔).read_text(encoding='utf-8').splitlines():
                if not l.strip():
                    continue
                d = json.loads(l)
                號, q = (d.get('題號') or d.get('id'), d.get('題目') or d.get('question'))
                g = d.get('標答') if d.get('標答') is not None else d.get('answer')
                if 號:
                    序.append(號)
                if 號 and q:
                    池[號] = {'號': 號, '題': q, '標': str(g), '子集': 檔}
        列 = [池[k] for k in dict.fromkeys(序) if k in 池]
    elif 名 == '隨機開發':
        尺 = json.load(open(MOD / '英文階梯' / '隨機池.json', encoding='utf-8'))['開發']
        要, 題, 標 = (set(尺), {}, {})
        for i, l in enumerate(open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8')):
            if l.strip():
                d = json.loads(l)
                k = d.get('id') or f'train-{i}'
                if k in 要:
                    題[k] = d['question']
                    m = re.search('####\\s*(-?[\\d,\\.]+)', d.get('answer', ''))
                    標[k] = m.group(1).replace(',', '') if m else None
        列 = [{'號': k, '題': 題[k], '標': 標[k], '子集': '隨機開發'} for k in 尺]
    else:
        raise SystemExit(f'--尺 只接 公開集／隨機開發：{名}')
    return 列

def _禁題():
    sys.path.insert(0, str(MOD))
    import 抽題 as 抽
    禁 = []
    train = [json.loads(l) for l in open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    尺 = json.load(open(MOD / '英文階梯' / '隨機池.json', encoding='utf-8'))
    驗 = set(尺['驗收'])
    for i, d in enumerate(train):
        if (d.get('id') or f'train-{i}') in 驗:
            禁.append(('隨機驗收', 抽._片段(d['question']), _sha12(d['question'])))
    try:
        sys.path.insert(0, str(MOD / '資訊句'))
        import 範圍守門
        保留, _ = 範圍守門.排除()
        禁 += [('保留', 抽._片段(train[i]['question']), _sha12(train[i]['question'])) for i in sorted(保留) if i < len(train)]
    except BaseException as e:
        print('  （範圍守門讀不到，略過保留題檢查：', type(e).__name__, '）')
    try:
        sys.path.insert(0, str(MOD / '英文階梯'))
        import 外池
        禁 += [('驗收半', 抽._片段(q), _sha12(q)) for 半, _, _, q, _ in 外池.切半題() if 半 == '驗收']
    except BaseException as e:
        print('  （切半讀不到，略過驗收半檢查：', type(e).__name__, '）')
    d = json.loads((MOD / '正版卡' / 'test指紋.json').read_text(encoding='utf-8'))
    for hs in d['片段']:
        禁.append(('test', set(hs), None))
    return (禁, 抽)

def _sha12(q):
    return hashlib.sha256(q.encode()).hexdigest()[:12]

def _放行表():
    try:
        d = json.loads(放行檔.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return set()
    return {(x['sha12'], f) for x in d.get('放行', []) for f in x.get('檔', [])}

def 卡文雜湊(文):
    return _sha12(re.sub('\\s+', ' ', str(文)).strip())

def 判官放行表():
    判 = {}
    try:
        for l in 判定檔.read_text(encoding='utf-8').splitlines():
            if l.strip():
                d = json.loads(l)
                判.setdefault((d['卡sha12'], d['禁sha12']), set()).add(d['判定'])
    except (OSError, ValueError, KeyError):
        return set()
    return {k for k, v in 判.items() if v == {'剛好像'}}
_金鑰樣 = re.compile(b'(sk-[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{30,}|nvapi-[A-Za-z0-9_-]{20,}|KGAT_[A-Za-z0-9]{16,}|gsk_[A-Za-z0-9]{20,})')

class 掃描器:

    def __init__(self):
        self.禁, self.抽 = _禁題()
        self.放行 = _放行表()
        self.判放 = 判官放行表()
        self.已放行 = []
        self.倒文, self.倒雜 = ({}, {})
        for i, (src, s, _) in enumerate(self.禁):
            for x in s:
                (self.倒雜 if src == 'test' else self.倒文).setdefault(x, []).append(i)

    def 查文(self, 文, 檔=None):
        抽 = self.抽
        w = 抽._詞(文)
        if len(w) < 抽.N_GRAM:
            return {}
        中 = {}
        for x in {' '.join(w[i:i + 抽.N_GRAM]) for i in range(len(w) - 抽.N_GRAM + 1)}:
            for j in self.倒文.get(x, ()):
                中[j] = 中.get(j, 0) + 1
            for j in self.倒雜.get(抽._h(x), ()):
                中[j] = 中.get(j, 0) + 1
        壞 = {}
        卡h = 卡文雜湊(文) if 檔 is None else None
        for j, n in 中.items():
            if n / max(1, len(self.禁[j][1])) >= 0.8:
                src, _, h = self.禁[j]
                if h and 檔 and ((h, 檔) in self.放行):
                    self.已放行.append((h, 檔))
                    continue
                if h and 卡h and ((卡h, h) in self.判放):
                    self.已放行.append((h, '判官'))
                    continue
                壞[src] = 壞.get(src, 0) + 1
        return 壞

    def 查檔(self, 名, b):
        壞 = {}
        教材自測 = re.search('/語法模組/教材/(?:模擬|讀者)/[^/]+/測試\\.jsonl$', 名)
        if 禁名.search(名.rsplit('/', 1)[-1]) and (not 名.endswith('.py')) and (not 教材自測):
            壞['檔名'] = 1
        if _金鑰樣.search(b):
            壞['金鑰'] = 1
        if os.path.splitext(名)[1].lower() in ('.json', '.jsonl', '.txt', '.tsv', '.csv', '.md', '.py'):
            壞.update(self.查文(b.decode('utf-8', 'replace'), 名))
        return 壞

def 掃描(包們, 尺檔們, 掃):
    問題, n檔 = ([], 0)
    for 包 in 包們:
        with tarfile.open(包) as tf:
            for m in tf.getmembers():
                if m.isfile():
                    n檔 += 1
                    壞 = 掃.查檔(m.name, tf.extractfile(m).read())
                    if 壞:
                        問題.append(f'{包.name}:{m.name}：{壞}')
    for p in 尺檔們:
        for l in p.read_text(encoding='utf-8').splitlines():
            d = json.loads(l)
            壞 = 掃.查文(d['題'])
            if 壞:
                問題.append(f"{p.name}:{d['號']}：{壞}")
    print(f'  整包再掃 {n檔} 檔＋{len(尺檔們)} 尺；禁題 {len(掃.禁)}（含 test 指紋）；問題 {len(問題)}；放行（已記帳 7 題、限原檔）命中 {len(set(掃.已放行))} 組')
    return 問題

def _任務夾(任務):
    d = 工作夾 / 任務
    if not (d / 'task.json').exists():
        raise SystemExit(f'找不到任務 {任務}（{d}）')
    return (d, json.loads((d / 'task.json').read_text(encoding='utf-8')))

def 送():
    基, 新 = (_解版(_參('--基') or sys.exit('要給 --基')), _解版(_參('--新') or 'HEAD'))
    尺們 = [x for x in (_參('--尺') or '公開集').split(',') if x]
    T, 預設集 = _預設集()
    集們 = [x for x in (_參('--集') or '').split(',') if x] or 預設集
    for 名 in 集們:
        if not 名.startswith('GPT') or not 名.endswith('.jsonl'):
            raise SystemExit(f'只收 分層\\GPT*.jsonl：{名}')
    開關 = dict((x.split('=', 1) for x in sys.argv[2:] if '=' in x and (not x.startswith('--'))))
    if '--並行' not in sys.argv and 工作夾.exists():
        未回 = [p.name for p in 工作夾.iterdir() if p.is_dir() and p.name.startswith(f'twoarm-') and (f'-{基[:7]}-' in p.name) and (not any(p.glob('兩臂_*.json'))) and (not (p / '作廢').exists()) and (time.time() - p.stat().st_mtime < 14 * 3600)]
        if 未回:
            raise SystemExit(f'同基準 {基[:7]} 還有未取回的任務 {未回}——等它回來再送最新版（中間版通常白跑）；要並行加 --並行')
    任務 = f"twoarm-{time.strftime('%m%d-%H%M')}-{基[:7]}-{新[:7]}"
    d = 工作夾 / 任務
    (d / 'ds').mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    掃 = 掃描器()
    剔 = {}
    for 臂, sha in (('base', 基), ('new', 新)):
        包 = 工作夾 / 'packs' / f'{sha[:12]}.bin'
        r = 打包臂(sha, 包, 掃)
        剔[臂] = len(r['剔除'])
        print(f"  {臂} {sha[:9]}：{('沿用舊包' if r.get('沿用') else '打包')} {r['檔數']} 檔，{包.stat().st_size / 1000000.0:.1f} MB；含禁題剔除 {len(r['剔除'])} 檔")
        if r['問題']:
            print('\n'.join(('  ✗ ' + x for x in r['問題'][:40])))
            raise SystemExit(f'{臂} 有 .py 或引擎會讀的資料檔含禁題／金鑰，不上傳（要人看）')
        (d / 'ds' / f'{臂}.bin').unlink(missing_ok=True)
        os.link(包, d / 'ds' / f'{臂}.bin')
    尺檔們 = []
    for 名 in 尺們:
        列 = 建尺(名, 集們)
        p = d / 'ds' / 尺檔名(名)
        p.write_text(''.join((json.dumps(x, ensure_ascii=False) + '\n' for x in 列)), encoding='utf-8')
        尺檔們.append(p)
        print(f'  尺 {名}：{len(列)} 題')
    問題 = 掃描([d / 'ds' / 'base.bin', d / 'ds' / 'new.bin'], 尺檔們, 掃)
    if 問題:
        print('\n'.join(('  ✗ ' + x for x in 問題[:40])))
        raise SystemExit('掃描沒過，不上傳')
    if '--不煙霧' not in sys.argv:
        缺 = 煙霧(d, 尺檔們[0])
        if 缺:
            print('\n'.join(('  ✗ ' + x for x in 缺)))
            raise SystemExit('煙霧測試沒過，不上傳（缺檔就把檔加進 團隊系統\\雲端量測.py 的 資料檔／白名單；要略過加 --不煙霧）')
    任 = {'任務': 任務, '基': 基, '新': 新, '尺': 尺們, '集': 集們, '開關': 開關, '後備秒': _參('--後備秒'), '剔除檔數': 剔, '套件版本': 雲._套件版本(), '時間': time.strftime('%Y-%m-%d %H:%M'), '打包秒': round(time.time() - t0, 1)}
    (d / 'task.json').write_text(json.dumps(任, ensure_ascii=False, indent=1), encoding='utf-8')
    (d / 'ds' / 'task.json').write_text(json.dumps(任, ensure_ascii=False, indent=1), encoding='utf-8')
    ds名 = 'tads-' + 任務[len('twoarm-'):]
    json.dump({'title': ds名, 'id': f'{帳號}/{ds名}', 'licenses': [{'name': 'other'}]}, open(d / 'ds' / 'dataset-metadata.json', 'w', encoding='utf-8'), indent=1)
    kd = d / 'kernel'
    kd.mkdir(exist_ok=True)
    (kd / 'twoarm.py').write_text(範本.read_text(encoding='utf-8'), encoding='utf-8')
    json.dump({'id': f'{帳號}/{任務}', 'title': 任務, 'code_file': 'twoarm.py', 'language': 'python', 'kernel_type': 'script', 'is_private': True, 'enable_gpu': False, 'enable_tpu': False, 'enable_internet': True, 'dataset_sources': [f'{帳號}/{ds名}'], 'competition_sources': [], 'kernel_sources': []}, open(kd / 'kernel-metadata.json', 'w', encoding='utf-8'), indent=1)
    rc, out = 雲._kaggle('datasets', 'create', '-p', 'ds', '--dir-mode', 'skip', cwd=str(d))
    print('  資料集', ds名, rc, out.strip()[-300:])
    if rc != 0:
        raise SystemExit('資料集建立失敗')
    print(f'任務 {任務}')
    推(任務, 等='--等完' in sys.argv or '--等' in sys.argv)
    if '--等完' in sys.argv:
        等完(任務)

def _例外末行(根, 題, 秒=60):
    碼 = "import sys,traceback,os\nsys.path.insert(0,'.')\nimport 引擎\ntry:\n    引擎.解(sys.argv[1])\nexcept Exception:\n    print(traceback.format_exc().strip().splitlines()[-1])\n"
    try:
        p = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-c', 碼, 題], cwd=str(根 / '專案' / '手搓算術' / '語法模組'), capture_output=True, text=True, encoding='utf-8', errors='replace', creationflags=無窗, timeout=秒, env=dict(os.environ, PYTHONIOENCODING='utf-8'))
        return ((p.stdout or '').strip().splitlines() or [''])[-1]
    except subprocess.TimeoutExpired:
        return ''

def 煙霧(d, 尺, 秒=60):
    import shutil
    問題 = []
    首 = next((l for l in 尺.read_text(encoding='utf-8').splitlines() if l.strip()))
    尺1 = d / 'smoke_set.jsonl'
    尺1.write_text(首 + '\n', encoding='utf-8')
    for 臂 in ('base', 'new'):
        根 = d / f'smoke_{臂}'
        shutil.rmtree(根, ignore_errors=True)
        with tarfile.open(d / 'ds' / f'{臂}.bin') as tf:
            tf.extractall(根)
        shutil.copy2(範本, 根 / 'twoarm.py')
        出, 缺檔 = (d / f'smoke_{臂}.json', d / f'smoke_{臂}_缺檔.txt')
        出.unlink(missing_ok=True)
        缺檔.unlink(missing_ok=True)
        env = dict(os.environ, PYTHONIOENCODING='utf-8', 兩臂_根=str(根), 兩臂_尺=str(尺1), 兩臂_出=str(出), 兩臂_缺檔=str(缺檔))
        try:
            p = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(根 / 'twoarm.py'), '--臂'], env=env, cwd=str(根), capture_output=True, text=True, encoding='utf-8', errors='replace', creationflags=無窗, timeout=秒)
        except subprocess.TimeoutExpired:
            問題.append(f'{臂}：煙霧 1 題逾時 {秒} 秒')
            continue
        末 = ((p.stderr or '').strip().splitlines() or [''])[-1]
        缺 = 缺檔.read_text(encoding='utf-8').strip() if 缺檔.exists() else ''
        if not 出.exists():
            問題.append(f'{臂}：沒產出結果（rc={p.returncode}）{末}')
            continue
        if p.returncode != 0:
            問題.append(f'{臂}：子程序回傳碼 {p.returncode}（非 0）{末}')
            continue
        try:
            結 = json.loads(出.read_text(encoding='utf-8'))
        except ValueError as e:
            問題.append(f'{臂}：結果 JSON 讀不回（{e}）')
            continue
        if not isinstance(結, dict) or not 結:
            問題.append(f'{臂}：結果是空的（空 JSON）')
            continue
        號 = str(json.loads(首).get('號'))
        if 號 not in {str(k) for k in 結}:
            問題.append(f'{臂}：結果沒有預期題號 {號}（只有 {list(結)[:3]}）')
            continue
        壞 = {k: v for k, v in 結.items() if _分(v) not in ('對', '錯', '拒', '該拒而拒', '例外')}
        if 壞:
            問題.append(f'{臂}：分類不是 對／錯／拒／該拒而拒：{dict(list(壞.items())[:3])}')
            continue
        for k, v in 結.items():
            if str(v).startswith('例外'):
                if not 末:
                    末 = _例外末行(根, json.loads(首)['題'])
                問題.append(f'{臂} 第 {k} 題 {v}' + (f'；traceback 末行：{末}' if 末 else '') + (f'；缺檔：{缺[:300]}' if 缺 else ''))
        print(f"  煙霧 {臂}：{('有例外' if any((x.startswith(臂) for x in 問題)) else '過')}")
    return 問題

def 推(任務, 等=False):
    d, 任 = _任務夾(任務)
    ds名 = 'tads-' + 任務[len('twoarm-'):]
    for 次 in range(20 if 等 else 1):
        rc, out = 雲._kaggle('datasets', 'status', f'{帳號}/{ds名}')
        if 'ready' in out.lower():
            break
        if 等:
            time.sleep(15)
    else:
        print(f'  資料集還在處理（{out.strip()}）；稍後跑：python -B -X utf8 工具\\Kaggle兩臂.py 推 {任務}')
        return False
    rc, out = 雲._kaggle('kernels', 'status', f'{帳號}/{任務}')
    if any((s in out.upper() for s in ('RUNNING', 'QUEUED'))):
        print(f'  已有版本在跑／排隊，不重送：{out.strip()}')
        return True
    rc, out = 雲._kaggle('kernels', 'push', '-p', 'kernel', cwd=str(d))
    print('  push', rc, out.strip()[-400:])
    任['送出'] = time.strftime('%Y-%m-%d %H:%M')
    (d / 'task.json').write_text(json.dumps(任, ensure_ascii=False, indent=1), encoding='utf-8')
    return rc == 0

def 狀態(任務):
    out = 雲._kaggle('kernels', 'status', f'{帳號}/{任務}')[1].strip()
    print(out)
    return out

def 等完(任務):
    for _ in range(240):
        time.sleep(60)
        out = 狀態(任務).upper()
        if 'COMPLETE' in out or 'ERROR' in out or 'CANCEL' in out:
            break
    取(任務)

def _分(v):
    v = '' if v is None else str(v)
    if v.startswith('例外'):
        return '例外'
    return v if v in ('對', '錯', '拒', '該拒而拒') else '其他'

def _同(a, b):
    return a == b or {a, b} == {'對', '該拒而拒'}

def 有效題數(臂結果, 號們):
    臂結果 = 臂結果 or {}
    return sum((1 for k in 號們 if _分(臂結果.get(k)) in ('對', '錯', '拒', '該拒而拒')))

def 缺和重複(臂們: dict, 號們: list) -> list:
    次 = {}
    for h in 號們:
        次[h] = 次.get(h, 0) + 1
    重 = [h for h, n in 次.items() if n > 1]
    話 = [f'題集重複 {len(重)} 個題號：{重[:10]}'] if 重 else []
    for 臂, 果 in 臂們.items():
        缺, 多 = ([h for h in 次 if h not in (果 or {})], [h for h in 果 or {} if h not in 次])
        if 缺 or 多:
            話.append(f'{臂}臂 缺 {len(缺)}：{缺[:10]}、多出 {len(多)}：{多[:10]}，這一臂還沒比完')
    return 話

def 摘要(舊, 新, 號們):
    計舊, 計新, 變 = ({}, {}, [])
    for k in 號們:
        a, b = (_分(舊.get(k)), _分(新.get(k)))
        計舊[a] = 計舊.get(a, 0) + 1
        計新[b] = 計新.get(b, 0) + 1
        if not _同(a, b):
            變.append((k, a, b))
    print(f'總 {len(號們)}：舊 {計舊} → 新 {計新}')
    for 類 in ('對→錯', '對→拒', '拒→錯', '該拒而拒→錯', '對→例外', '拒→例外', '錯→例外', '該拒而拒→例外', '例外→對', '例外→拒', '例外→錯', '拒→對', '錯→對', '錯→拒'):
        x = [k for k, a, b in 變 if f'{a}→{b}' == 類]
        if x:
            print(f"  {類} {len(x)}：{', '.join(x[:20])}{(' …' if len(x) > 20 else '')}")
    return 變

def _記用量(任, log, 成功, 錯):
    try:
        秒 = float(log.get('total_secs') or 0)
        題 = sum((len([l for l in (工作夾 / 任['任務'] / 'ds' / 尺檔名(名)).read_text(encoding='utf-8').splitlines() if l.strip()]) for 名 in 任['尺'])) * 2
        with open(用量帳, 'a', encoding='utf-8') as f:
            f.write(json.dumps({'時間': time.strftime('%Y-%m-%d %H:%M'), '題數': 題, '耗秒': 秒, '成功': 成功, '錯誤': 錯, '說明': f"Kaggle兩臂 {任['任務']} CPU（不計 GPU 週時數）尺 {','.join(任['尺'])}（Kaggle兩臂.py 取）"}, ensure_ascii=False) + '\n')
        import datetime as dt
        日 = (dt.datetime.now() - dt.timedelta(hours=8)).strftime('%Y-%m-%d')
        try:
            u = json.loads(用量日檔.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            u = {}
        if u.get('日') != 日:
            u.update({'日': 日, '今天CPU分': 0, '今天件數': 0})
        u['今天CPU分'] = round(u.get('今天CPU分', 0) + 秒 / 60, 1)
        u['今天件數'] = u.get('今天件數', 0) + 1
        u.setdefault('每日目標CPU分', 120)
        u['更新'] = time.strftime('%Y-%m-%d %H:%M')
        u['_說明'] = 'Kaggle 用量（Kaggle兩臂.py 取 時累加）：CPU 筆記本不計 GPU 週配額（約 30 GPU 時／週另記 用量.jsonl）；每日目標CPU分＝自訂目標，供 每日資源提醒／外部資源補用 判斷落後'
        用量日檔.write_text(json.dumps(u, ensure_ascii=False, indent=1), encoding='utf-8')
    except Exception as e:
        print('用量記帳失敗：', e)

def 取(任務):
    d, 任 = _任務夾(任務)
    o = d / 'out'
    o.mkdir(exist_ok=True)
    rc, out = 雲._kaggle('kernels', 'output', f'{帳號}/{任務}', '-p', 'out', '--force', '--file-pattern', '^(結果\\.json|log\\.json|缺檔_.*\\.txt|臂_.*\\.log|.*\\.log)$', cwd=str(d))
    print('取回', rc, out.strip()[-300:])
    try:
        log = json.loads((o / 'log.json').read_text(encoding='utf-8'))
        結果 = json.loads((o / '結果.json').read_text(encoding='utf-8'))
    except (OSError, ValueError) as e:
        print('沒有結果（還沒跑完或失敗）：', e)
        if '--記錯' in sys.argv:
            _記用量(任, {}, False, str(e))
        return
    if log.get('基') != 任['基'] or log.get('新') != 任['新']:
        print(f"⚠ 版本不符：Kaggle 跑 {log.get('基', '')[:9]}→{log.get('新', '')[:9]}，任務是 {任['基'][:9]}→{任['新'][:9]}")
    print(f"Kaggle {任務}：基 {任['基'][:9]} → 新 {任['新'][:9]}；總 {log.get('total_secs')} 秒（準備 {log.get('準備秒')} 秒）；各臂 {log.get('臂')}")
    錯 = ''
    for 名 in 任['尺']:
        r = 結果.get(名) or {}
        if '錯' in r or not r:
            錯 += f"{名}: {r.get('錯', '缺')}；"
            print(f"[{名}] 失敗：{r.get('錯', '缺')}")
            continue
        號們 = [json.loads(l)['號'] for l in (d / 'ds' / 尺檔名(名)).read_text(encoding='utf-8').splitlines() if l.strip()]
        有效 = min(有效題數(r.get('舊'), 號們), 有效題數(r.get('新'), 號們))
        if 有效 < 0.9 * len(號們):
            print(f'⚠ [{名}] 結果不可用：有效題數 {有效}/{len(號們)}（< 90%，其餘是例外或缺）')
            錯 += f'{名}: 不可用 有效 {有效}/{len(號們)}；'
        print(f'[{名}] 有效題數 {有效}/{len(號們)}')
        for 話 in 缺和重複({'舊': r.get('舊'), '新': r.get('新')}, 號們):
            print(f'⚠ [{名}] {話}')
            錯 += f'{名}: {話}；'
        變 = 摘要(r['舊'], r['新'], 號們)
        (d / f'兩臂_{名}.json').write_text(json.dumps({'舊': r['舊'], '新': r['新'], '變': 變, '有效題數': 有效, '總': len(號們), '不可用': 有效 < 0.9 * len(號們)}, ensure_ascii=False), encoding='utf-8')
        if r.get('秒'):
            (d / f'秒_{名}.json').write_text(json.dumps(r['秒'], ensure_ascii=False), encoding='utf-8')
            新秒 = sorted(((v, k) for k, v in (r['秒'].get('新') or {}).items() if v is not None), reverse=True)
            if 新秒:
                print('  新臂每題秒最慢：' + '；'.join((f"{k} {v:.1f}s（{(r['新'] or {}).get(k)}）" for v, k in 新秒[:10])))
        if r.get('單位'):
            sys.path.insert(0, str(MOD))
            import 答案單位 as U
            行, 清 = U.彙總([dict(v, 題號=k) for k, v in r['單位'].items()])
            print(f'  新臂答案單位：{行}')
            if 清:
                print('  蒙對查錯清單：' + '；'.join((f"{x['題號']} 答 {x['答顯示']}／標答單位 {x['標答單位']}" for x in 清[:40])))
            (d / f'單位_{名}.json').write_text(json.dumps(r['單位'], ensure_ascii=False), encoding='utf-8')
    缺 = sorted({l.strip() for p in o.glob('缺檔_*.txt') for l in p.read_text(encoding='utf-8').splitlines() if l.strip() and '__pycache__' not in l})
    if 缺:
        print(f'缺檔 {len(缺)}（打包漏帶？）：', 缺[:15])
    if not (d / '已記用量').exists():
        _記用量(任, log, not 錯, 錯)
        (d / '已記用量').write_text(time.strftime('%Y-%m-%d %H:%M'), encoding='utf-8')

def 比(任務):
    d, 任 = _任務夾(任務)
    if '公開集' not in 任['尺']:
        raise SystemExit('比 目前只比 公開集（本機快取只有公開集）')
    r = json.loads((d / '兩臂_公開集.json').read_text(encoding='utf-8'))
    本 = {}
    if _參('--本機'):
        x = json.loads(Path(_參('--本機')).read_text(encoding='utf-8'))
        本 = {'舊': x['舊'], '新': x['新']} if '舊' in x else {'新': x}
    else:
        for 臂, sha in (('舊', 任['基']), ('新', 任['新'])):
            tree = _git('rev-parse', sha + '^{tree}')
            鍵 = hashlib.sha1(json.dumps([tree, 任['集']], ensure_ascii=False).encode()).hexdigest()[:16]
            p = 快取夾 / f'{鍵}.json'
            if p.exists():
                本[臂] = json.loads(p.read_text(encoding='utf-8'))
                print(f'本機{臂}臂 {sha[:9]}：快取 {p.name}')
            else:
                print(f'本機{臂}臂 {sha[:9]}：沒有快取（可先本機跑 公開集兩臂.py --基 {sha[:9]}，或給 --本機 檔）')
    for 臂, 本臂 in 本.items():
        雲臂 = r[臂]
        同 = [k for k in 雲臂 if k in 本臂 and 雲臂[k] == 本臂[k]]
        異 = [(k, 本臂.get(k), 雲臂[k]) for k in 雲臂 if k in 本臂 and 雲臂[k] != 本臂[k]]
        缺 = [k for k in 雲臂 if k not in 本臂]
        print(f'{臂}臂：逐題一致 {len(同)}、不一致 {len(異)}、本機缺 {len(缺)}')
        for k, a, b in 異[:30]:
            print(f'  {k}：本機 {a} ｜Kaggle {b}')

def 本機(任務):
    import shutil
    d, 任 = _任務夾(任務)
    臂 = _參('--臂') or 'new'
    名 = _參('--尺') or 任['尺'][0]
    根 = d / f'local_{臂}'
    if not 根.exists():
        with tarfile.open(d / 'ds' / f'{臂}.bin') as tf:
            tf.extractall(根)
        shutil.copy2(範本, 根 / 'twoarm.py')
    尺 = d / 'ds' / 尺檔名(名)
    if _參('--只'):
        要 = set(_參('--只').split(','))
        尺2 = d / f'local_{名}_只.jsonl'
        尺2.write_text(''.join((l + '\n' for l in 尺.read_text(encoding='utf-8').splitlines() if json.loads(l)['號'] in 要)), encoding='utf-8')
        尺 = 尺2
    出 = d / f'local_{名}_{臂}.json'
    env = dict(os.environ, PYTHONIOENCODING='utf-8', 兩臂_根=str(根), 兩臂_尺=str(尺), 兩臂_出=str(出))
    if 臂 == 'new':
        env.update(任.get('開關') or {})
    if 任.get('後備秒') not in (None, ''):
        env['引擎後備秒'] = str(任['後備秒'])
    p = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(根 / 'twoarm.py'), '--臂'], env=env, cwd=str(根), capture_output=True, text=True, encoding='utf-8', errors='replace', creationflags=無窗)
    print((p.stdout or '')[-400:], (p.stderr or '')[-800:])
    if 出.exists():
        本 = json.loads(出.read_text(encoding='utf-8'))
        r = json.loads((d / f'兩臂_{名}.json').read_text(encoding='utf-8')) if (d / f'兩臂_{名}.json').exists() else None
        if r:
            雲臂 = r['舊' if 臂 == 'base' else '新']
            異 = [(k, v, 雲臂.get(k)) for k, v in 本.items() if 雲臂.get(k) != v]
            print(f'本機同包 {臂}：{len(本)} 題，與 Kaggle 不一致 {len(異)}：{異[:20]}')

def 清單():
    for p in sorted(工作夾.glob('twoarm-*/task.json')):
        t = json.loads(p.read_text(encoding='utf-8'))
        print(t['任務'], t['尺'], '送出' if t.get('送出') else '未推', '已取' if (p.parent / 'out' / 'log.json').exists() else '')
if __name__ == '__main__':
    指 = sys.argv[1] if len(sys.argv) > 1 else ''
    任 = sys.argv[2] if len(sys.argv) > 2 else ''
    if 指 == '送':
        送()
    elif 指 == '推':
        推(任, 等='--等' in sys.argv)
    elif 指 == '狀態':
        狀態(任)
    elif 指 == '取':
        取(任)
    elif 指 == '比':
        比(任)
    elif 指 == '本機':
        本機(任)
    elif 指 == '清單':
        清單()
    else:
        print(__doc__)
