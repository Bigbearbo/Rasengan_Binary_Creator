# -*- coding: utf-8 -*-
import sys, json, subprocess, os, time
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
G = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(G), str(G / '資訊句'), str(Path(__file__).resolve().parent)]
import 假設情境 as H
暫 = Path(os.environ.get('CLAUDE_JOB_DIR', str(G))) / 'tmp' if os.environ.get('CLAUDE_JOB_DIR') else G / '正版卡' / '_驗暫'
暫.mkdir(parents=True, exist_ok=True)
單 = H.載入()
兩 = H.載入兩世界()

def 寫(名, 表):
    p = 暫 / f'假設驗_{名}.jsonl'
    p.write_text(''.join((json.dumps({'題號': k, '卡': v}, ensure_ascii=False) + '\n' for k, v in 表.items())), encoding='utf-8')
    return p

def 跑(卡檔, 題們, 方言, 標):
    a = [sys.executable, '-B', '-X', 'utf8', str(G / '分層' / '量_正版卡全部.py'), '--只問未知', '--假設情境', f'--卡檔={卡檔}', f"--只題={','.join(題們)}", f'--標籤={標}'] + (['--方言'] if 方言 else [])
    env = dict(os.environ, PYTHONHASHSEED='0', PYTHONIOENCODING='utf-8')
    樣 = 'result_正版卡全部' + ('_方言' if 方言 else '') + '_只問未知*_只題' + f'_卡檔{Path(卡檔).stem}' + f'_{標}' + '.json'
    夾 = G / '分層' / '局部結果'
    for 舊 in 夾.glob(樣):
        舊.unlink()
    開 = time.time()
    r = subprocess.run(a, cwd=str(G), capture_output=True, env=env, timeout=900)
    if r.returncode:
        raise SystemExit(f"量檔失敗 rc={r.returncode}：{r.stderr.decode('utf-8', 'replace')[-600:]}")
    新 = [q for q in 夾.glob(樣) if q.stat().st_mtime >= 開 - 1]
    if len(新) != 1:
        raise SystemExit(f'量檔沒寫出這次的結果（{夾}\\{樣} 找到 {len(新)} 個新檔）')
    p = 新[0]
    d = json.loads(p.read_text(encoding='utf-8'))
    欄 = [k for k in d['結果'] if not k.endswith('（拆不了另報）')][-1]
    p.unlink()
    return (欄, d['結果'][欄]['逐題（不含批次2）'])

def 主():
    for 方言 in (False, True):
        路 = '方言' if 方言 else '翻譯'
        if 單:
            欄, r = 跑(寫('單', 單), list(單), 方言, 'R8J2單')
            for k in 單:
                x = r.get(k, {})
                print(路, 欄, k, '單卡', x.get('判'), x.get('值'), '標', x.get('標'), (x.get('拒因') or '')[:60])
        if 兩:
            _, ra = 跑(寫('甲', {k: v['甲'] for k, v in 兩.items()}), list(兩), 方言, 'R8J2甲')
            _, rb = 跑(寫('乙', {k: v['乙'] for k, v in 兩.items()}), list(兩), 方言, 'R8J2乙')
            for k in 兩:
                a, b = (ra.get(k, {}), rb.get(k, {}))
                va = a.get('值') if a.get('判') != '拒' else None
                vb = b.get('值') if b.get('判') != '拒' else None
                d = H.合兩世界(va, vb)
                標 = a.get('標')
                判 = '拒' if d is None else '對' if 標 is not None and F(str(d)) == F(str(標)) else '錯'
                print(路, k, '兩世界', 判, d, '標', 標, '｜甲', a.get('判'), va, (a.get('拒因') or '')[:50], '｜乙', b.get('判'), vb, (b.get('拒因') or '')[:50])
if __name__ == '__main__':
    主()
