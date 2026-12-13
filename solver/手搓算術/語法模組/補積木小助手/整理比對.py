# -*- coding: utf-8 -*-
import importlib.abc, importlib.machinery, importlib.util, json, os, runpy, subprocess, sys
from pathlib import Path
G = Path(__file__).resolve().parent.parent
量 = G / '分層' / '量_正版卡全部.py'

class _舊版(importlib.abc.MetaPathFinder, importlib.abc.Loader):

    def __init__(self, 名們):
        self.源 = {}
        根 = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=G, capture_output=True, text=True).stdout.strip()
        相 = (G / '分層').resolve().relative_to(Path(根).resolve()).as_posix()
        for n in 名們:
            r = subprocess.run(['git', 'show', f'HEAD:{相}/{n}.py'], cwd=G, capture_output=True)
            if r.returncode:
                raise SystemExit(f'HEAD 沒有 分層/{n}.py')
            self.源['分層.' + n] = r.stdout.decode('utf-8')

    def find_spec(self, name, path, target=None):
        if name in self.源:
            return importlib.util.spec_from_loader(name, self, origin=f'HEAD:{name}')
        return None

    def create_module(self, spec):
        return None

    def exec_module(self, m):
        m.__file__ = str(G / '分層' / (m.__name__.split('.')[-1] + '.py'))
        exec(compile(self.源[m.__name__], m.__file__, 'exec'), m.__dict__)

def 跑(臂, 名們, 參數):
    if os.environ.get('鎖版跑'):
        raise SystemExit('整理比對：不能在 鎖版跑 底下跑（新臂會變 HEAD，兩臂必 0 差）')
    掛 = None
    if 臂 == '舊':
        掛 = _舊版([n for n in 名們.split(',') if n])
        sys.meta_path.insert(0, 掛)
    sys.argv = [str(量)] + [a for a in 參數 if a != '--不鎖版'] + ['--不鎖版']
    g = runpy.run_path(str(量), run_name='__main__')
    if 掛 is not None and 掛.源 and (not any((isinstance(getattr(m, '__spec__', None), importlib.machinery.ModuleSpec) and m.__spec__.loader is 掛 for m in list(sys.modules.values())))):
        raise SystemExit('整理比對：舊臂的 HEAD 模組一個都沒載入（掛鉤沒生效）——結果不能用')
    if not g.get('R'):
        raise SystemExit('整理比對：量檔跑完沒有題（R 空）——結果不能用')

def 比(a, b):
    A, B = (json.load(open(p, encoding='utf-8')) for p in (a, b))
    d = lambda x: json.dumps(x, ensure_ascii=False, sort_keys=True)
    不同 = []
    for 欄 in sorted(set(A['結果']) | set(B['結果'])):
        ea, eb = (A['結果'].get(欄, {}), B['結果'].get(欄, {}))
        for 子 in ('統計', '各批', '錯題（不含批次2）'):
            if d(ea.get(子)) != d(eb.get(子)):
                不同.append((欄[:20], 子))
        qa, qb = (ea.get('逐題（不含批次2）', {}), eb.get('逐題（不含批次2）', {}))
        for k in set(qa) | set(qb):
            if d(qa.get(k)) != d(qb.get(k)):
                不同.append((欄[:20], k))
    for 頂 in ('各層拒因（不含批次2）', '拆卡逐題'):
        for k in set(A.get(頂, {})) | set(B.get(頂, {})):
            if d(A.get(頂, {}).get(k)) != d(B.get(頂, {}).get(k)):
                不同.append((頂, k))
    n = len(A.get('拆卡逐題', {}))
    print(f"欄 {len(A['結果'])}、題 {n}：不同 {len(不同)}\u3000{不同[:20]}")
    return 不同
if __name__ == '__main__':
    os.chdir(G)
    if sys.argv[1] == '比':
        比(sys.argv[2], sys.argv[3])
    else:
        i = sys.argv.index('--')
        跑(sys.argv[1], sys.argv[2] if sys.argv[2] != '-' else '', sys.argv[i + 1:])
