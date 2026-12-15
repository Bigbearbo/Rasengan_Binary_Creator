# -*- coding: utf-8 -*-
import json
import os
import sys
import time

def _符號連結(MOD, 根):
    for 字, 真 in (('__internal__/團隊參數.json', '團隊參數.json'), ('__internal__/團隊系統', '專案/團隊系統'), ('__internal__/語法模組', '專案/手搓算術/語法模組'), ('__internal__/轉換庫', '專案/手搓算術/轉換庫'), ('__internal__/詞層', '專案/倉鼠/詞層'), ('__internal__/Agent共用', '')):
        p = os.path.join(MOD, 字)
        try:
            if not os.path.lexists(p):
                os.symlink(os.path.join(根, 真) if 真 else 根, p)
        except OSError:
            pass

def _缺檔監看(根, 出):
    見 = set()

    def hook(ev, args):
        if ev != 'open' or not args or (not isinstance(args[0], str)):
            return
        p = args[0]
        if p in 見 or '__pycache__' in p or (len(args) > 1 and isinstance(args[1], str) and ('w' in args[1] or 'a' in args[1])):
            return
        if ('手搓算術' in p or 'Agent共用' in p or p.startswith(根)) and (not os.path.exists(p)):
            見.add(p)
            try:
                with open(出, 'a', encoding='utf-8') as f:
                    f.write(p + '\n')
            except Exception:
                pass
    sys.addaudithook(hook)

def 讀尺(p):
    池, 號們 = ({}, [])
    for l in open(p, encoding='utf-8'):
        if l.strip():
            d = json.loads(l)
            池[d['號']] = (d['號'], d['題'], d['標'], d.get('子集'))
            號們.append(d['號'])
    return (池, 號們)

def 臂跑():
    根, 尺檔, 出 = (os.environ['兩臂_根'], os.environ['兩臂_尺'], os.environ['兩臂_出'])
    MOD = os.path.join(根, '專案', '手搓算術', '語法模組')
    if os.name != 'nt':
        _符號連結(MOD, 根)
    if os.environ.get('兩臂_缺檔'):
        _缺檔監看(根, os.environ['兩臂_缺檔'])
    os.chdir(MOD)
    sys.path.insert(0, MOD)
    sys.argv = [os.path.join(MOD, '引擎.py'), '只題']
    import 引擎
    引擎._批次 = True
    池, 號們 = 讀尺(尺檔)
    文秒, 深 = ({}, [0])
    原解 = 引擎.解

    def 計時解(q, *a, **k):
        深[0] += 1
        s = time.perf_counter()
        try:
            return 原解(q, *a, **k)
        finally:
            深[0] -= 1
            if 深[0] == 0:
                文秒[q] = round(time.perf_counter() - s, 3)
    引擎.解 = 計時解
    t = time.time()
    try:
        結 = 引擎._只題判分(池, 號們)
    finally:
        引擎.解 = 原解
    json.dump(結, open(出, 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump({號: 文秒.get(池[號][1]) for 號 in 號們 if 號 in 池}, open(出 + '.秒.json', 'w', encoding='utf-8'), ensure_ascii=False)
    if getattr(引擎, '_單位明細', None):
        json.dump(引擎._單位明細, open(出 + '.單位.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'{os.path.basename(尺檔)} {len(結)} 題 {time.time() - t:.0f} 秒', flush=True)

def _裝套件(版本, 記):
    import subprocess
    import importlib.metadata as md

    def 版(名):
        try:
            return md.version(名)
        except Exception:
            return None
    要 = [f'{名}=={版本[名]}' for 名 in ('spacy', 'nltk', 'sympy') if 版本.get(名) and 版(名) != 版本[名]]
    if 要:
        p = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', *要], capture_output=True, text=True)
        記['pip'] = {'要': 要, 'rc': p.returncode, '尾': p.stderr[-600:]}
    em = 版本.get('en_core_web_sm')
    if em and 版('en_core_web_sm') != em:
        url = f'https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-{em}/en_core_web_sm-{em}-py3-none-any.whl'
        p = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-deps', url], capture_output=True, text=True)
        記['模型'] = {'url': url, 'rc': p.returncode, '尾': p.stderr[-600:]}
    nd = os.path.expanduser('~/nltk_data')
    os.makedirs(nd, mode=448, exist_ok=True)
    os.environ['NLTK_DATA'] = nd
    try:
        import nltk
        nltk.data.path.insert(0, nd)
        for 名, 路 in (('wordnet', 'corpora/wordnet.zip'), ('omw-1.4', 'corpora/omw-1.4.zip')):
            try:
                nltk.data.find(路)
            except LookupError:
                記[f'{名}下載'] = bool(nltk.download(名, download_dir=nd, quiet=True))
    except Exception as e:
        記['nltk'] = f'{type(e).__name__}: {e}'
    記['裝後版本'] = {名: 版(名) for 名 in ('spacy', 'nltk', 'sympy', 'en_core_web_sm', 'numpy')}

def _分(v):
    v = '' if v is None else str(v)
    if v.startswith('例外'):
        return '例外'
    return v if v in ('對', '錯', '拒', '該拒而拒') else '其他'

def _同(a, b):
    return a == b or {a, b} == {'對', '該拒而拒'}

def kaggle主():
    import glob
    import subprocess
    import tarfile
    t0 = time.time()
    記 = {'開始': time.strftime('%Y-%m-%d %H:%M:%S'), 'cpu': os.cpu_count(), 'python': sys.version}
    任 = json.load(open(glob.glob('/kaggle/input/**/task.json', recursive=True)[0], encoding='utf-8'))
    記.update({'任務': 任['任務'], '基': 任['基'], '新': 任['新'], '尺': 任['尺'], '開關': 任.get('開關', {})})
    根們 = {}
    for 臂 in ('base', 'new'):
        包 = glob.glob(f'/kaggle/input/**/{臂}.bin', recursive=True)
        根 = f'/tmp/{臂}'
        with tarfile.open(包[0]) as tf:
            tf.extractall(根)
        根們[臂] = 根
    _裝套件(任.get('套件版本') or {}, 記)
    記['準備秒'] = round(time.time() - t0, 1)
    英名 = {'公開集': 'public', '隨機開發': 'traindev'}
    尺檔 = {名: glob.glob(f'/kaggle/input/**/set_{英名[名]}.jsonl', recursive=True)[0] for 名 in 任['尺']}
    procs = []
    for 名 in 任['尺']:
        for 臂 in ('base', 'new'):
            env = dict(os.environ, PYTHONIOENCODING='utf-8', 兩臂_根=根們[臂], 兩臂_尺=尺檔[名], 兩臂_出=f'/tmp/out_{名}_{臂}.json', 兩臂_缺檔=f'/kaggle/working/缺檔_{名}_{臂}.txt')
            if 臂 == 'new':
                env.update(任.get('開關') or {})
            if 任.get('後備秒') not in (None, ''):
                env['引擎後備秒'] = str(任['後備秒'])
            log = open(f'/kaggle/working/臂_{名}_{臂}.log', 'w', encoding='utf-8')
            p = subprocess.Popen([sys.executable, '-B', '-X', 'utf8', __file__, '--臂'], env=env, stdout=log, stderr=subprocess.STDOUT, cwd='/tmp')
            procs.append((名, 臂, p, time.time()))
    秒們 = {}
    for 名, 臂, p, t in procs:
        p.wait()
        秒們[f'{名}_{臂}'] = {'rc': p.returncode, '秒': round(time.time() - t, 1)}
    結果 = {}
    for 名 in 任['尺']:
        try:
            舊 = json.load(open(f'/tmp/out_{名}_base.json', encoding='utf-8'))
            新 = json.load(open(f'/tmp/out_{名}_new.json', encoding='utf-8'))
        except OSError as e:
            結果[名] = {'錯': str(e)}
            continue
        _, 號們 = 讀尺(尺檔[名])
        變 = [(k, _分(舊.get(k)), _分(新.get(k))) for k in 號們 if not _同(_分(舊.get(k)), _分(新.get(k)))]
        結果[名] = {'舊': 舊, '新': 新, '變': 變}
        秒 = {臂: json.load(open(f'/tmp/out_{名}_{臂}.json.秒.json', encoding='utf-8')) for 臂 in ('base', 'new') if os.path.exists(f'/tmp/out_{名}_{臂}.json.秒.json')}
        if 秒:
            結果[名]['秒'] = {'舊': 秒.get('base'), '新': 秒.get('new')}
        if os.path.exists(f'/tmp/out_{名}_new.json.單位.json'):
            結果[名]['單位'] = json.load(open(f'/tmp/out_{名}_new.json.單位.json', encoding='utf-8'))
    json.dump(結果, open('/kaggle/working/結果.json', 'w', encoding='utf-8'), ensure_ascii=False)
    記.update({'臂': 秒們, 'total_secs': round(time.time() - t0, 1)})
    json.dump(記, open('/kaggle/working/log.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(記, ensure_ascii=False))
if __name__ == '__main__':
    if '--臂' in sys.argv:
        臂跑()
    elif os.path.isdir('/kaggle/input'):
        kaggle主()
