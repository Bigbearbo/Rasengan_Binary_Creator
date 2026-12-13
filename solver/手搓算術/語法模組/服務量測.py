# -*- coding: utf-8 -*-
import json
import os
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
預設連線 = Path('__internal__/連線.json')

def 連線檔(argv=None):
    a = sys.argv if argv is None else argv
    for i, x in enumerate(a):
        if x == '--連線檔' and i + 1 < len(a):
            return a[i + 1]
        if x.startswith('--連線檔='):
            return x.split('=', 1)[1]
    v = os.environ.get('引擎服務連線檔')
    if v == '0':
        return None
    if v:
        return v
    return str(預設連線) if 預設連線.exists() else None

def 釘連線(檔):
    import atexit
    import tempfile
    內容 = Path(檔).read_bytes()
    fd, 暫 = tempfile.mkstemp(prefix='引擎服務釘_', suffix='.json')
    with os.fdopen(fd, 'wb') as f:
        f.write(內容)
    atexit.register(lambda: Path(暫).unlink(missing_ok=True))
    return 暫

def 服務在(檔=None):
    檔 = 檔 or 連線檔()
    if not 檔 or not Path(檔).exists():
        return None
    from 引擎服務 import 呼叫
    try:
        r = 呼叫(檔, '/status', {}, timeout=10)
        return (r['code'], r['rules'])
    except Exception:
        return None
自學連線 = 預設連線.with_name('連線_自學.json')
退回帳 = 預設連線.with_name('自學退回主服務.log')

def 自學連線檔(誰=''):
    v = os.environ.get('引擎服務連線檔')
    if v == '0':
        return None
    if v:
        return v
    if 服務在(str(自學連線)):
        return str(自學連線)
    if not 預設連線.exists():
        return None
    try:
        with open(退回帳, 'a', encoding='utf-8') as f:
            f.write(f"{time.strftime('%m-%d %H:%M:%S')} {誰 or Path(sys.argv[0]).stem} 自學服務{('叫不通' if 自學連線.exists() else '不在')}，退回主服務\n")
    except OSError:
        pass
    return str(預設連線)

class 遠端解:

    def __init__(self, 檔, 規則版=None, 開關=None):
        from 引擎服務 import 呼叫
        self.呼叫 = 呼叫
        self.檔 = 檔 = 釘連線(檔)
        狀 = 呼叫(檔, '/status', {}, timeout=15)
        self.程式版 = 狀['code']
        self.規則版 = 規則版 or 狀['rules']
        self.開關 = dict(開關 or {})
        self.題數 = 0
        self.秒 = 0.0

    def __call__(self, 題文, 開關=None, *, 取讀解=False):
        if 開關:
            raise ValueError('服務量測：開關請用 --服務開關 整批給')
        值 = {'question': 題文, 'rules': self.規則版}
        if self.開關:
            值['options'] = self.開關
        t = time.monotonic()
        回 = self.呼叫(self.檔, '/solve', 值)
        self.秒 += time.monotonic() - t
        self.題數 += 1
        if (回['code'], 回['rules']) != (self.程式版, self.規則版):
            raise RuntimeError(f"服務中途換版：{回['code'][:8]}/{回['rules'][:8]}（開跑 {self.程式版[:8]}/{self.規則版[:8]}）")
        r = 回['result']
        r.setdefault('標記', [])
        r.setdefault('步驟', [])
        r.setdefault('各路', {})
        return r

def _服務開關(argv):
    out = {}
    for i, x in enumerate(argv):
        if x == '--服務開關' and i + 1 < len(argv):
            名, _, 值 = argv[i + 1].partition('=')
            if 值 not in ('0', '1'):
                raise SystemExit(f'--服務開關 要 名=0|1（{argv[i + 1]}）')
            out[名] = 值 == '1'
    return out

def 量(argv=None):
    a = list(sys.argv if argv is None else argv)
    import 引擎
    檔 = 連線檔(a)
    if not 檔 or 服務在(檔) is None:
        raise SystemExit('服務量測：找不到常駐服務（先 引擎服務.py 啟動；或改跑 引擎.py 量）')
    規則版 = next((x.split('=', 1)[1] for x in a if x.startswith('--規則版=')), None)
    if '--規則版' in a:
        規則版 = a[a.index('--規則版') + 1]
    遠 = 遠端解(檔, 規則版, _服務開關(a))
    print(f'服務量測：程式 {遠.程式版[:12]}／規則 {遠.規則版[:12]}' + (f'／開關 {遠.開關}' if 遠.開關 else ''), flush=True)
    引擎.解 = 遠
    引擎._排程 = lambda *x, **k: None
    原 = sys.argv
    sys.argv = [原[0], '量', *[x for x in a[1:] if x != '量']]
    t = time.monotonic()
    解0 = _已解(遠)
    try:
        引擎.量()
    finally:
        sys.argv = 原
    牆 = time.monotonic() - t
    解1 = _已解(遠)
    別人 = None if 解0 is None or 解1 is None else 解1 - 解0 - 遠.題數
    print(f'服務量測 牆鐘 {牆:.0f} 秒（請求來回 {遠.秒:.0f} 秒，含排隊；{遠.題數} 題，平均來回 {遠.秒 / max(1, 遠.題數):.2f} 秒）', flush=True)
    if 別人 is not None:
        總 = 遠.題數 + max(0, 別人)
        print(f'  同期服務共解 {總} 題（別人插 {max(0, 別人)} 題）→ 服務端每題約 {牆 / max(1, 總):.2f} 秒' + ('；有人共用服務，來回時間含排隊，別拿來當解題速度' if 別人 > 0 else ''), flush=True)
    return 0

def _已解(遠):
    try:
        return int(遠.呼叫(遠.檔, '/status', {}, timeout=15)['solved'])
    except Exception:
        return None
if __name__ == '__main__':
    sys.exit(量())
