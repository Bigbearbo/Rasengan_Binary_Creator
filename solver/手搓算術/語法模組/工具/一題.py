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
爭議跳過 = []

def 載題檔(p, 題欄=None, 標欄=None, 號欄=None, 組欄=None, 含爭議=False):
    out = _載題檔全(p, 題欄, 標欄, 號欄, 組欄)
    if 含爭議:
        return out
    sys.path.append(str(Path(__file__).resolve().parents[3] / '團隊系統'))
    import 爭議題
    爭議跳過[:] = [t['號'] for t in out if 爭議題.是(t['號'], t['題'])]
    return [t for t in out if t['號'] not in 爭議跳過]

def _載題檔全(p, 題欄=None, 標欄=None, 號欄=None, 組欄=None):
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
    if '&' in str(題['標']):
        判們 = [_判(r, {'標': x.strip(), '應拒': x.strip() == '拒'}) for x in str(題['標']).split('&')]
        return next((k for k in ('對', '拒', '錯') if k in 判們), '錯')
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
    if '--不查帳' in argv or any((a in argv for a in ('--只錯', '--組欄', '--因群', '--只'))):
        return None
    if any((k.startswith(('指揮前置_', '通用求解', '教材_', '因果模擬_', '鎖版')) for k in os.environ)):
        return None
    團 = '__internal__/團隊系統'
    if not os.path.exists(os.path.join(團, '版本指紋.py')):
        return None
    根 = str(Path(HERE).resolve().parents[3])
    try:
        import importlib.util as U

        def 載(名):
            s = U.spec_from_file_location('帳_' + 名, os.path.join(團, 名 + '.py'))
            m = U.module_from_spec(s)
            s.loader.exec_module(m)
            return m
        S, V = (載('Space回歸'), 載('版本指紋'))
        紋 = V.指紋(根)
        c = S._庫()
        import subprocess
        號 = subprocess.run(['git', '-C', 根, 'rev-parse', '--short=9', 'HEAD'], capture_output=True, text=True).stdout.strip()
        名 = {'agent共用': '主線', 'agent共用_測試版': '測試版'}.get(os.path.basename(根).lower(), os.path.basename(根))
        S.記名(c, 紋, f'{名} {號}' + ('' if V.指紋(號) == 紋 else '＋未提交'))
        S.詞庫 = V.詞庫版本(根)
        return (c, 紋, S, lambda: V.指紋(根))
    except Exception as e:
        print(f'（查帳開不了，照跑：{type(e).__name__}）')
        return None

def 標檔(argv):
    import 指揮前置 as Z
    p = argv[argv.index('--標檔') + 1]
    帳庫 = _查帳準備(argv)
    帳中, 詞異, 待入 = (0, 0, [])
    題們 = 載題檔(p, _參(argv, '--題欄'), _參(argv, '--標欄'), _參(argv, '--號欄'), _參(argv, '--組欄'), '--含爭議' in argv)
    if 爭議跳過:
        print(f"（爭議題不跑，跳過 {len(爭議跳過)} 題：{'、'.join(爭議跳過[:10])}；硬要跑加 --含爭議）")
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
            舊 = 帳庫[2].查帳(帳庫[0], 帳庫[1], 題['題'])
        if 舊 and 舊.get('verdict') in ('對', '錯', '拒'):
            帳中 += 1
            詞異 += 舊.get('lex') != 帳庫[2].詞庫
            r = {'因': 舊.get('reason') or '（帳）', '來源': 舊.get('source'), '答者': 舊.get('column') or '', '單位': 舊.get('unit'), '答顯示': 舊.get('display'), '答句': 舊.get('sentence')}
            r.update({'判': '拒'} if 舊.get('answer') in (None, '', 'None') else {'判': '答', '答': 舊.get('answer')})
        else:
            with contextlib.redirect_stdout(io.StringIO()):
                try:
                    r = Z.事實表答(題['題'])
                except Exception as e:
                    r = {'判': '拒', '因': f'【例外】{e!r}'}
            if 帳庫:
                k0 = _判(r, 題)
                答0 = r.get('答')
                y = {'verdict': k0, 'answer': None if r.get('判') != '答' else str(答0) if isinstance(答0, Fraction) else 答0, 'gold': 題['標'], 'column': r.get('答者') or Z.答者(r), 'reason': str(r.get('因') or '')[:300], 'source': str(r.get('來源') or '')[:200], 'unit': r.get('單位'), 'display': r.get('答顯示'), 'sentence': r.get('答句'), 'hw': '本機', 'lex': 帳庫[2].詞庫}
                待入.append((題['題'], y))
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
        c, 紋, S, 重算 = 帳庫
        if not 待入 or 重算() == 紋:
            for 文, y in 待入:
                S.入帳(c, 紋, 文, y)
            c.commit()
            話 = f'新入帳 {len(待入)}'
        else:
            話 = '跑的途中程式被改過，這次不入帳'
        c.close()
        if 詞異:
            print(f'（直接回的有 {詞異} 題是詞庫長大前跑的；要用現在的詞庫重跑加 --不查帳）')
        print(f'帳裡直接回 {帳中}／{len(題們)}，{話}（版本 {紋}；--不查帳 強制重跑）')
    else:
        print('（沒查帳：有改行為的旗標／環境變數、或加了 --不查帳、或這台電腦沒有帳）')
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
