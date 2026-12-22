# -*- coding: utf-8 -*-
import collections
import contextlib
import io
import json
import os
import re
import sys
from fractions import Fraction
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

def _參(argv, 名, 預設=None):
    return argv[argv.index(名) + 1] if 名 in argv and argv.index(名) + 1 < len(argv) else 預設

def _取(d, 指定, 候選):
    for k in ([指定] if 指定 else []) + 候選:
        if k in d:
            return d[k]
    return None

def 載題檔(p, 題欄=None, 標欄=None, 號欄=None, 組欄=None):
    p = Path(p)
    if p.suffix == '.txt':
        t = p.read_text(encoding='utf-8')
        return [{'號': str(i), '題': q.strip(), '標': None if g.strip() in ('拒', 'None', '') else g.strip(), '應拒': g.strip() in ('拒', 'None', ''), '組': ''} for i, (q, g) in enumerate(re.findall('(.+?)\\nAnswer:\\s*([^\\n]+)', t.strip()), 1)]
    rows = json.loads(p.read_text(encoding='utf-8')) if p.suffix == '.json' else [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]
    out = []
    for i, d in enumerate(rows, 1):
        if isinstance(d, list):
            d = {'題號': d[0], '題目': d[1], '標答': d[2]}
        g = _取(d, 標欄, ['標答', '標', 'gold', 'answer'])
        應拒 = bool(d.get('應拒') or d.get('該拒答') or d.get('should_reject')) or str(g) in ('None', '', '拒')
        out.append({'號': str(_取(d, 號欄, ['題號', '號', 'id']) or i), '題': _取(d, 題欄, ['題目', '題', '文', 'q', 'question']), '標': None if 應拒 else str(g), '應拒': 應拒, '組': str(d.get(組欄, '')) if 組欄 else ''})
    return out

def _值(x):
    return Fraction(str(x).strip().split()[0].replace('$', '').replace(',', '').rstrip('%'))

def _判(r, 題) -> str:
    if 題['應拒']:
        return '錯' if r.get('判') == '答' else '對'
    if r.get('判') != '答':
        return '拒'
    try:
        return '對' if _值(r.get('答')) == _值(題['標']) else '錯'
    except (ValueError, ZeroDivisionError, IndexError):
        return '對' if str(r.get('答')).strip() == str(題['標']).strip() else '錯'

def 因群鍵(因):
    因 = re.sub('\\d+(?:[./]\\d+)?', 'N', 因 or '')
    m = re.match('\\s*(【[^】]*】)?([^：]*)', 因)
    return ((m.group(1) or '') + (m.group(2) or ''))[:50]

def _查帳準備(argv):
    import subprocess
    if '--不查帳' in argv or any((a in argv for a in ('--只錯', '--組欄', '--因群', '--只'))):
        return None
    if any((k.startswith(('指揮前置_', '通用求解', '教材_', '因果模擬_')) for k in os.environ)):
        return None
    根 = Path(HERE).resolve().parents[3]
    槽 = {'agent共用': '主線', 'agent共用_測試版': '測試版'}.get(根.name.lower())
    if not 槽:
        return None

    def g(*a):
        return subprocess.run(['git', '-C', str(根), *a], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60).stdout
    for ln in g('status', '--porcelain', '--untracked-files=no', '--', '專案/手搓算術/語法模組').splitlines():
        f = ln[3:].strip().strip('"')
        名 = os.path.basename(f)
        if f.endswith(('.jsonl', '.txt', '.md')) or re.search('狀態|暫存|監看|基準|帳|快取|會讀詞', 名):
            continue
        if 名 == '上線.json':
            if not [x for x in g('diff', '-U0', '--', f).splitlines() if x[:1] in '+-' and (not x.startswith(('+++', '---'))) and ('"時"' not in x)]:
                continue
        return None
    v = g('rev-parse', 'HEAD').strip()[:12]
    if not v:
        return None
    sys.path.insert(0, str(根 / '專案' / '團隊系統'))
    try:
        import Space回歸 as S
        return (S._庫(), v, 槽, S)
    except Exception:
        return None

def 標檔(argv):
    import 指揮前置 as Z
    p = argv[argv.index('--標檔') + 1]
    帳庫 = _查帳準備(argv)
    帳中 = 0
    題們 = 載題檔(p, _參(argv, '--題欄'), _參(argv, '--標欄'), _參(argv, '--號欄'), _參(argv, '--組欄'))
    只 = _參(argv, '--只')
    if 只:
        題們 = [t for t in 題們 if re.search(只, t['題'] or '')]
    組前 = int(_參(argv, '--組前', '0') or 0)
    列 = {'錯'} if '--只錯' in argv else set((_參(argv, '--列', '') or '').split(',')) - {''} or {'對', '錯', '拒'}
    帳出, 尺名 = (_參(argv, '--帳'), _參(argv, '--尺名', Path(p).stem))
    計 = collections.defaultdict(collections.Counter)
    因群, 因例, 帳行 = (collections.Counter(), {}, [])
    路計, 舊錯 = ({False: collections.Counter(), True: collections.Counter()}, [])
    for 題 in 題們:
        舊 = None
        if 帳庫:
            c, v, 槽, S = 帳庫
            row = c.execute('select 結果 from 結果 where 版本=? and 版=? and 題鍵=?', (v, 槽, S._鍵(題['題']))).fetchone()
            if row:
                try:
                    舊 = json.loads(row[0])
                except ValueError:
                    舊 = None
        if 舊 and 舊.get('verdict') in ('對', '錯', '拒'):
            帳中 += 1
            r = {'判': '拒', '因': '（帳）', '答者': 舊.get('column') or ''} if 舊.get('answer') in (None, '', 'None') else {'判': '答', '答': 舊.get('answer'), '因': '（帳）', '答者': 舊.get('column') or ''}
        else:
            with contextlib.redirect_stdout(io.StringIO()):
                try:
                    r = Z.事實表答(題['題'])
                except Exception as e:
                    r = {'判': '拒', '因': f'【例外】{e!r}'}
            if 帳庫:
                c, v, 槽, S = 帳庫
                k0 = _判(r, 題)
                答0 = r.get('答')
                y = {'verdict': k0, 'answer': None if r.get('判') != '答' else str(答0) if isinstance(答0, Fraction) else 答0, 'gold': 題['標'], 'column': r.get('答者') or Z.答者(r)}
                c.execute('insert or replace into 結果 values(?,?,?,?,?,?)', (v, 槽, S._鍵(題['題']), 題['題'], json.dumps(y, ensure_ascii=False, default=str), __import__('time').strftime('%m-%d %H:%M')))
        k = _判(r, 題)
        組 = 題['組'][:組前] if 組前 else 題['組']
        計[組][k] += 1
        計['合計'][k] += 1
        者 = r.get('答者') or Z.答者(r)
        路計[者 in Z.舊路答者][k] += 1
        if k == '錯' and 者 in Z.舊路答者:
            舊錯.append(f"{題['號']}（{者}）")
        if k in 列:
            print(f"{題['號']} {k} {r.get('答')} 標 {題['標']}  {(題['題'] or '')[:80]}｜{(r.get('因') or '')[:100]} {r.get('來源') or ''}｜答者 {者}")
        if r.get('判') != '答':
            g = 因群鍵(r.get('因'))
            因群[g] += 1
            因例.setdefault(g, 題['題'])
        答值 = r.get('答')
        帳行.append({'號': 題['號'], '尺': 尺名, '事實表': {'判': k, '答': str(答值) if isinstance(答值, Fraction) else 答值, '類': r.get('類') or '', '因': r.get('因') or '', '表': r.get('表') or '', '答者': 者, '單位': r.get('單位'), '答顯示': r.get('答顯示'), '答句': r.get('答句')}})
    if '--因群' in argv:
        for g, n in 因群.most_common():
            print(n, g, '\n     例:', (因例[g] or '')[:120])
    for 組 in sorted(計, key=lambda x: (x == '合計', x)):
        c = 計[組]
        print(f"{組 or '（無組）'}\t對 {c['對']}／錯 {c['錯']}／拒 {c['拒']}")
    新, 舊 = (路計[False], 路計[True])
    print(f"新路（事實表）對 {新['對']}／錯 {新['錯']}｜舊路（後備）對 {舊['對']}／錯 {舊['錯']}｜拒 {新['拒'] + 舊['拒']}")
    if 帳庫:
        帳庫[0].commit()
        帳庫[0].close()
        print(f'帳裡直接回 {帳中}／{len(題們)}（{帳庫[2]} {帳庫[1]}；--不查帳 強制重跑）')
    else:
        print('（沒查帳：工作樹有改動、或有改行為的旗標／環境變數、或加了 --不查帳）')
    if 舊錯:
        print('舊路錯（不擋提交，靠事實表學會來消）：' + '、'.join(舊錯))
    if 帳出:
        with open(帳出, 'w', encoding='utf-8', newline='\n') as f:
            for x in 帳行:
                f.write(json.dumps(x, ensure_ascii=False) + '\n')
    return 1 if 新['錯'] else 0

def main(argv):
    if '--標檔' in argv:
        return 標檔(argv)
    看表 = '--表' in argv
    argv = [a for a in argv if a != '--表']
    if argv[:1] == ['--檔']:
        題們 = [l.strip() for l in open(argv[1], encoding='utf-8') if l.strip()]
    else:
        題們 = argv
    import 指揮前置 as Z
    for q in 題們:
        r = Z.事實表答(q)
        print(f"{r.get('判')} {r.get('答')} ｜{str(r.get('因'))[:160]}｜{r.get('來源')}｜答者 {r.get('答者')}｜{q[:90]}")
        for s in r.get('逐句拒因細' if '--細' in sys.argv else '逐句拒因') or []:
            print('   ', s)
        if 看表 and r.get('表'):
            print(r['表'])
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
