# -*- coding: utf-8 -*-
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
模組 = Path(__file__).resolve().parent.parent
共用 = Path('__internal__/Agent共用')
暫存 = Path('__internal__/暫存')
快取夾 = 暫存 / '公開集兩臂快取'
無窗 = 134217728

def _參(名, 預設=None):
    if 名 in sys.argv:
        i = sys.argv.index(名)
        return sys.argv[i + 1] if i + 1 < len(sys.argv) else 預設
    return 預設

def _git(*a):
    return subprocess.run(['git', '-C', str(共用), *a], capture_output=True, text=True, encoding='utf-8', creationflags=無窗).stdout.strip()

def _題號(集們):
    號 = []
    for 名 in 集們:
        for l in (模組 / '分層' / 名).read_text(encoding='utf-8').splitlines():
            if l.strip():
                d = json.loads(l)
                x = d.get('題號') or d.get('id')
                if x:
                    號.append(x)
    return 號

def _跑(根, 集們, 號們, 開關, 出):
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    env.update(開關)
    引擎 = Path(根) / '專案' / '手搓算術' / '語法模組' / '引擎.py'
    清單 = Path(str(出) + '.批清單.json')
    清單.write_text(json.dumps([{'批': '公開集', '題號': list(dict.fromkeys(號們))}], ensure_ascii=False), encoding='utf-8')
    r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(引擎), '只題', '--批清單', str(清單), '--公開集', ','.join(集們), '--出', str(出)], cwd=str(引擎.parent), env=env, capture_output=True, text=True, encoding='utf-8', creationflags=無窗)
    清單.unlink(missing_ok=True)
    if not Path(出).exists():
        raise SystemExit(f'只題失敗（{根}）：{(r.stderr or r.stdout)[-600:]}')
    結 = json.loads(Path(出).read_text(encoding='utf-8'))
    if isinstance(結, list):
        結 = 結[0]['判分']
        Path(出).write_text(json.dumps(結, ensure_ascii=False), encoding='utf-8')
    return 結

def _是題集(p):
    try:
        with open(p, encoding='utf-8') as f:
            d = json.loads(f.readline())
        return bool((d.get('題目') or d.get('question')) and ('標答' in d or 'answer' in d))
    except (OSError, ValueError, AttributeError):
        return False

def _補資料(樹):
    import shutil
    出 = subprocess.run(['git', '-C', str(共用), 'ls-files', '-o', '-i', '--exclude-standard', '-z', '專案/手搓算術/語法模組'], capture_output=True, creationflags=無窗).stdout.decode('utf-8', 'replace')
    n = 0
    for 相 in [x for x in 出.split('\x00') if x]:
        if '__pycache__' in 相 or '/局部結果/' in 相 or (not 相.endswith(('.jsonl', '.json', '.txt', '.csv', '.tsv', '.sqlite', '.pkl', '.npy'))):
            continue
        源, 標 = (共用 / 相, Path(樹) / 相)
        if 標.exists() or not 源.is_file():
            continue
        標.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(源, 標)
        except OSError:
            shutil.copy2(源, 標)
        n += 1
    print(f'  worktree 補資料檔 {n} 個（硬連結）')

def _分(v):
    v = '' if v is None else str(v)
    if v.startswith('例外'):
        return '例外'
    return v if v in ('對', '錯', '拒', '該拒而拒') else '其他'

def _同(a, b):
    return a == b or {a, b} == {'對', '該拒而拒'}

def main():
    集們 = [x for x in (_參('--集') or '').split(',') if x] or sorted((p.name for p in (模組 / '分層').glob('GPT*.jsonl') if _是題集(p)))
    for 名 in 集們:
        if not 名.startswith('GPT') or not 名.endswith('.jsonl'):
            raise SystemExit(f'只收 分層\\GPT*.jsonl：{名}')
    開關 = dict((x.split('=', 1) for x in sys.argv if '=' in x and (not x.startswith('--'))))
    基 = _參('--基')
    號們 = _題號(集們)
    暫存.mkdir(parents=True, exist_ok=True)
    快取夾.mkdir(parents=True, exist_ok=True)
    if 基:
        sha = _git('rev-parse', 基)
        tree = _git('rev-parse', sha + '^{tree}')
        鍵 = hashlib.sha1(json.dumps([tree, 集們], ensure_ascii=False).encode()).hexdigest()[:16]
        快 = 快取夾 / f'{鍵}.json'
        import msvcrt
        鎖檔 = open(快取夾 / f'{鍵}.lock', 'a+b')
        for 次 in range(540):
            try:
                鎖檔.seek(0)
                msvcrt.locking(鎖檔.fileno(), msvcrt.LK_LOCK, 1)
                break
            except OSError:
                if 次 == 0:
                    print(f'另一份正在跑同基準 {sha[:8]} 的舊臂，等它寫完快取')
        else:
            raise SystemExit('等同基準舊臂超過 90 分，放棄')
        try:
            if 快.exists():
                舊 = json.loads(快.read_text(encoding='utf-8'))
                print(f'舊臂 {sha[:8]} 取自快取')
            else:
                樹 = 暫存 / '兩臂樹' / sha[:8]
                if not 樹.exists():
                    _git('worktree', 'add', '--detach', str(樹), sha)
                    _補資料(樹)
                try:
                    舊 = _跑(樹, 集們, 號們, {}, 快)
                finally:
                    _git('worktree', 'remove', '--force', str(樹))
                print(f'舊臂 {sha[:8]} 跑完（{len(舊)} 題）')
        finally:
            try:
                鎖檔.seek(0)
                msvcrt.locking(鎖檔.fileno(), msvcrt.LK_UNLCK, 1)
            except OSError:
                pass
            鎖檔.close()
        新開關 = 開關
    else:
        if not 開關:
            raise SystemExit('要給 --基 <commit>，或給開關（名=0）做同版兩臂')
        舊 = _跑(共用, 集們, 號們, 開關, 暫存 / f'公開集兩臂_關臂_{os.getpid()}.json')
        print(f"關臂（{' '.join((f'{k}={v}' for k, v in 開關.items()))}）跑完")
        新開關 = {}
    新出 = 暫存 / f'公開集兩臂_新臂_{os.getpid()}.json'
    新 = _跑(共用, 集們, 號們, 新開關, 新出)
    單檔 = Path(str(新出) + '.單位.json')
    if 單檔.exists():
        try:
            sys.path.insert(0, str(模組))
            import 答案單位 as U
            單 = json.loads(單檔.read_text(encoding='utf-8'))
            行, 清 = U.彙總([dict(v, 題號=k) for k, v in 單.items()])
            print(f'新臂答案單位：{行}')
            if 清:
                print('  蒙對查錯清單：' + '；'.join((f"{x['題號']} 答 {x['答顯示']}／標答單位 {x['標答單位']}" for x in 清[:30])))
        except Exception as e:
            print(f'新臂答案單位：讀不到（{type(e).__name__}）')
        單檔.unlink(missing_ok=True)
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
    if _參('--出'):
        Path(_參('--出')).write_text(json.dumps({'舊': 舊, '新': 新, '變': 變}, ensure_ascii=False), encoding='utf-8')
if __name__ == '__main__':
    main()
