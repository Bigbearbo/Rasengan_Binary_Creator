# -*- coding: utf-8 -*-
import contextlib, io, json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
語法 = '__internal__/語法模組'
團隊 = '__internal__/團隊系統'
src_p = os.path.join(語法, '分層', '量_正版卡全部.py')
收 = os.path.join(HERE, '收.jsonl')
出檔 = os.path.join(HERE, '主鏈結果.json')
sys.path.insert(0, 團隊)
import 鎖版跑
鎖版跑.自動鎖(__file__)
from 排程守門 import 守門
守門(os.environ.get('排程誰') or 'Claude子代理-反例獵人', '反例獵人 跑主鏈（收.jsonl）', mb=450, 分=4)

def _鎖版源(p):
    版 = os.environ.get('鎖版跑')
    if not 版:
        return open(p, encoding='utf-8').read()
    根 = subprocess.run(['git', '-C', os.path.dirname(p), 'rev-parse', '--show-toplevel'], capture_output=True).stdout.decode('utf-8').strip()
    rel = os.path.relpath(os.path.abspath(p), 根).replace(os.sep, '/')
    r = subprocess.run(['git', '-C', 根, 'show', f'{版}:{rel}'], capture_output=True)
    if r.returncode:
        raise SystemExit(f'鎖版 {版[:8]} 沒有 {rel}')
    return r.stdout.decode('utf-8').replace('\r\n', '\n')

def _換(s, 舊, 新, 名):
    if s.count(舊) != 1:
        raise SystemExit(f'量檔改不動（{名}：找到 {s.count(舊)} 處，要 1 處）——量檔改了，本檔要跟著改')
    return s.replace(舊, 新, 1)
if os.path.exists(出檔):
    os.remove(出檔)
開始 = time.time()
src = _鎖版源(src_p)
src = _換(src, '檔 = [卡夾 / "正版卡_共用.jsonl"] + sorted(map(Path, glob.glob(str(卡夾 / "批次*_寫手A.jsonl"))))', f'檔 = [Path(r"{收}")]', '卡檔清單')
src = _換(src, 'def 標答表():\n', 'def 標答表():\n    return dict(_標)\n', '標答表')
m = re.search('\\((?:Path\\(__file__\\)\\.resolve\\(\\)\\.parent|_出夾\\(\\)) / \\("result_正版卡全部"', src)
if not m or src.count('"題數": len(R)') != 1:
    raise SystemExit('量檔改不動（寫檔那行）——量檔改了，本檔要跟著改')
i = m.start()
src = src[:i] + '_FINAL = ({' + src[src.index('"題數": len(R)', i):]
src = _換(src, '}, ensure_ascii=False, indent=1), encoding="utf-8")', '})', '寫檔結尾')
標 = {}
for l in open(收, encoding='utf-8'):
    if l.strip():
        x = json.loads(l)
        標[x['題號']] = str(x['答'])
sys.argv = ['x', '--方言', '--只問未知']
os.chdir(語法)
sys.path.insert(0, 語法)
g = {'__file__': src_p, '__name__': '__main__', '_標': 標, '__快驗題': None}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(src, src_p, 'exec'), g)
F = g.get('_FINAL')
if not F or not F.get('結果'):
    raise SystemExit('量檔跑完沒有結果（_FINAL 空）——不寫 主鏈結果.json')
結果 = F['結果']
最後 = [k for k in 結果 if '拆不了' not in k][-1]
逐 = 結果[最後].get('逐題（不含批次2）', {})
層 = F.get('各層拒因（不含批次2）', {})
欄序 = [c for c in 結果 if '拆不了' not in c]
if not 逐 or not set(逐) & set(標):
    raise SystemExit(f'量檔結果裡沒有 收.jsonl 的題（逐題 {len(逐)}）——補丁沒生效，不寫 主鏈結果.json')

def 誰答(k):
    前 = ''
    for c in 欄序:
        d = 結果[c].get('逐題（不含批次2）', {}).get(k) or {}
        if d.get('判') in ('對', '錯'):
            return c[len(前):].lstrip('＋') or c
        前 = c
    return None
out = {k: {'判': 逐.get(k), '答者': 誰答(k), '層因': 層.get(k), '拆卡': F['拆卡逐題'].get(k)} for k in 標}
json.dump({'欄': 最後, '版': 鎖版跑.版資訊(__file__), '時間': time.strftime('%Y-%m-%d %H:%M:%S'), '秒': round(time.time() - 開始), '逐': out}, open(出檔, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
from collections import Counter
print(最後[-40:], Counter(((v['判'] or {}).get('判') for v in out.values())))
