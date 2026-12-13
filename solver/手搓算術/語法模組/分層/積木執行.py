# -*- coding: utf-8 -*-
import collections
import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path
from 取題 import 是保留
HERE = Path(__file__).resolve().parent
import os as _os
_舊用到 = _os.environ.get('YANSHAI_OLD_USED') == '1'

def _數(s):
    out = set()
    for m in re.finditer('(?<![\\w.])(-?\\d[\\d,]*(?:\\.\\d+)?)(%?)(?:\\s*/\\s*(\\d+))?', str(s)):
        try:
            v = F(m.group(1).replace(',', ''))
            if m.group(3):
                v = v / F(m.group(3))
            out.add(v)
            if m.group(2):
                out.add(v / 100)
        except Exception:
            pass
    return out

def 卡數(卡行):
    out = set()
    for l in 卡行 or []:
        raw = str(l).strip()
        if re.match('(ask|參考算法)\\(', raw) or re.search('(常識|出處（無）)\\s*$', raw):
            continue
        body = re.sub('\\".*$', '', raw)
        body = re.sub('#\\s*\\d+\\s*$', '', body)
        m = re.match('^[^(]*\\((.*)\\)', body)
        if m:
            out |= _數(m.group(1))
    return out

def 式數(r):
    t = ' '.join((str(r.get(k, '')) for k in ('式', '展開', '對齊', '算式', '路')))
    out = _數(t)
    if _舊用到:
        return out
    for m in re.finditer('除\\s+(-?\\d+(?:\\.\\d+)?)\\s+(-?\\d+(?:\\.\\d+)?)(?![\\d./])', t):
        try:
            if F(m.group(2)) != 0:
                out.add(F(m.group(1)) / F(m.group(2)))
        except Exception:
            pass
    out |= {-v for v in out}
    return out

def 自查過(名, r, 宣告):
    if 宣告.get(名, {}).get('自查用到'):
        return True
    if _舊用到:
        return False
    s = r.get('式')
    return isinstance(s, list) and bool(s) and all((isinstance(x, (list, tuple)) for x in s))
嚴篩核對開 = '--不要A1嚴篩核對' not in sys.argv
_呼4 = re.compile('\\b[a-z_]+\\(\\s*([^(),\\"]+?)\\s*,\\s*([^(),\\"]+?)\\s*(?:,\\s*([^(),\\"]+?)\\s*)?(?:,\\s*([^(),\\"]+?)\\s*)?\\)')

def _單(s):
    s = ' '.join(str(s or '').lower().split())
    return s[:-2] if s.endswith('es') and s[:-2].endswith(('x', 's', 'ch', 'sh')) else s[:-1] if s.endswith('s') and (not s.endswith('ss')) else s

def 核對用到(卡行, 們):
    out = set()
    原 = [re.sub('\\".*$', '', str(l)) for l in 卡行 or []]
    呼們 = [m.groups() for l in 原 for m in _呼4.finditer(l)]
    for g in 呼們:
        U = _單(g[1])
        try:
            N = F(str(g[2]).strip())
        except Exception:
            continue
        if N.denominator != 1 or not 2 <= N <= 12 or (not U):
            continue
        名們 = set()
        for h in 呼們:
            for c in (h[0], h[3]):
                c2 = _單(c)
                if c2 and c2 != _單(g[0]) and c2.endswith(' ' + U):
                    名們.add(c2)
        if len(名們) == N:
            out.add(N)
    if any(('方程反推' in 名 or str(r.get('式', '')).startswith('方程反推') for 名, r in 們.items())):
        for l in 原:
            s = l.strip()
            if re.match('(ask|參考算法)\\(', s):
                continue
            if s.startswith('equation(') or re.search('\\(\\s*[^()]*\\?\\s*,', s.split('(', 1)[1] if '(' in s else ''):
                out |= 卡數([l])
    return out
推算係數開 = '--不要A1推算係數' not in sys.argv
量綱孤立開 = '--不要A1量綱孤立' not in sys.argv
_錢字 = re.compile('\\b(dollars?|usd|money|cents?|price|prices|cost|costs|pay|pays|paid|spend|spends|spent|earn|earns|earned|budget|wage|salary|profit|revenue)\\b|\\$')

def 推算係數用到(表, 用):
    from 分層 import 變數表 as VT
    名到 = {r['名']: r for r in 表}
    out = set()
    待 = [r for r in 表 if r.get('式') and r.get('值') is not None and (r['值'] in 用)]
    看過 = set()
    while 待:
        r = 待.pop()
        if r['名'] in 看過:
            continue
        看過.add(r['名'])
        out |= {x for x in (VT._數(m) for m in VT._字面數(r['式'])) if x is not None}
        for u in r.get('引用') or []:
            q = 名到.get(u)
            if q is not None and q.get('值') is not None:
                out.add(q['值'])
                if q.get('式'):
                    待.append(q)
    return out

def 量綱孤立用到(卡行):
    原 = []
    for i, l in enumerate(卡行 or []):
        s = re.sub('\\".*$', '', str(l)).strip()
        s = re.sub('#\\s*\\d+\\s*$', '', s).strip()
        if s and (not re.match('參考算法\\(', s)):
            原.append((i, s))
    價 = [i for i, s in 原 if s.startswith('price(')]
    if len(價) != 1:
        return set()
    if any((_錢字.search(s.lower()) for i, s in 原 if i != 價[0])):
        return set()
    return set(價)

def _值(r):
    try:
        return F(str(r.get('value')))
    except Exception:
        return None

def 篩(各, 卡行, 宣告, 守門C=None, 問句守門=None):
    卡 = 卡數(卡行)
    摘 = {}
    過a = {}
    for 名, r in 各.items():
        s = {'status': r.get('status'), 'value': r.get('value'), 'reason': str(r.get('reason', ''))[:100], '式': str(r.get('式', ''))[:120]}
        for 守 in ((lambda 卡行, r: 守門C(卡行, r)) if 守門C else None, (lambda 卡行, r, 名=名: 問句守門(名, 卡行, r)) if 問句守門 else None):
            if 守 is None or r.get('status') != 'ok' or s['status'] != 'ok':
                continue
            try:
                why = 守(卡行, r)
            except Exception:
                why = None
            if why:
                s['status'], s['reason'] = ('守門擋', why[:100])
        if s['status'] == 'ok' and _值(r) is not None:
            過a[名] = r
            if 自查過(名, r, 宣告):
                s['未用'] = []
            else:
                用 = 式數(r)
                s['未用'] = sorted((str(v) for v in 卡 if v not in 用 and v != 1 and (not any((v == u * 100 or v * 100 == u for u in 用)))))
        摘[名] = s

    def 決(留):
        if not 留:
            return {'status': '拒', 'reason': '沒有候選通過篩選', '來自': [], '衝突': None}
        值 = collections.defaultdict(list)
        for 名, r in 留.items():
            值[_值(r)].append(名)
        if len(值) == 1:
            v, 們 = next(iter(值.items()))
            return {'status': 'ok', 'value': str(v) if v.denominator != 1 else str(v.numerator), '來自': sorted(們), '衝突': None}
        return {'status': '拒', 'reason': '候選答案不一致', '來自': [], '衝突': {str(v): sorted(們) for v, 們 in 值.items()}}
    寬 = 決(過a)
    嚴單 = 決({名: r for 名, r in 過a.items() if not 摘[名].get('未用')})
    from 分層 import 變數表 as VT
    try:
        表 = VT.建(卡行)
    except Exception:
        表 = []
    組 = collections.defaultdict(dict)
    for 名, r in 過a.items():
        組[_值(r)][名] = r
    留 = {}
    for v, 們 in 組.items():
        if any((自查過(名, r, 宣告) for 名, r in 們.items())):
            留.update(們)
            continue
        用 = set()
        for r in 們.values():
            用 |= 式數(r)
        if not _舊用到:
            用 |= {F(len([x for x in m.split(',') if x.strip()])) for l in 卡行 or [] for m in re.findall('\\[([^\\[\\]]+)\\]', re.sub('\\".*$', '', str(l)))}
        if 嚴篩核對開 and (not _舊用到):
            用 |= 核對用到(卡行, 們)
        if 推算係數開 and (not _舊用到):
            用 |= 推算係數用到(表, 用)
        表2 = 表
        if 量綱孤立開 and (not _舊用到):
            孤 = 量綱孤立用到(卡行)
            表2 = [r for r in 表 if r.get('行') not in 孤]
        if not VT.被路徑用到(表2, 用):
            留.update(們)
    嚴 = 決(留)
    if 嚴['status'] != 'ok' and 過a and (not 留):
        嚴['reason'] = '每個答案的採用路徑合起來，都還有數說不出用途'
    return {'嚴': 嚴, '寬': 寬, '嚴單': 嚴單, '各': 摘}

def 路由(z, 主):
    if not z or z.get('拆不了'):
        return 主
    寬 = z['寬']
    if 寬.get('status') == 'ok':
        return {'status': 'ok', 'value': 寬['value'], '積木': '路由寬:' + '+'.join(寬.get('來自', [])), 'reason': ''}
    if 寬.get('衝突'):
        嚴 = z['嚴']
        if 嚴.get('status') == 'ok':
            return {'status': 'ok', 'value': 嚴['value'], '積木': '路由嚴:' + '+'.join(嚴.get('來自', [])), 'reason': ''}
    return 主

def _判(d, g):
    if d.get('status') != 'ok':
        return '拒'
    try:
        return '對' if g is not None and F(str(d['value'])) == F(str(g)) else '錯'
    except Exception:
        return '錯'

def 存(路, 影, 主鏈, gold, 來源, 選記, 特徵記):
    統 = {a: collections.Counter() for a in ('主鏈', '嚴', '寬', '嚴單')}
    保統 = {a: collections.Counter() for a in ('主鏈', '嚴', '寬', '嚴單')}
    逐 = {}
    for k, z in 影.items():
        g = gold.get(k)
        主 = 主鏈.get(k, {})
        判主 = _判(主, g) if not z.get('拆不了') else '拒'
        判 = {a: '拒' if z.get('拆不了') else _判(z[a], g) for a in ('嚴', '寬', '嚴單')}
        保 = 是保留(k.removesuffix('#猜'))
        桶 = 保統 if 保 else 統
        桶['主鏈'][判主] += 1
        for a, j in 判.items():
            桶[a][j] += 1
        if 保:
            continue
        e = {'標': g, '主鏈': {'判': 判主, '值': 主.get('value'), '積木': 主.get('積木'), '拒因': str(主.get('reason', ''))[:80]}, **判}
        if not z.get('拆不了'):
            e.update({'嚴決': z['嚴'], '寬決': z['寬'], '嚴單決': z['嚴單'], '各': z['各'], '選到': 選記.get(k, []), '特徵': 特徵記.get(k, {})})
        else:
            e['拆不了'] = True
        逐[k] = e
    out = {'路': 路, '開發': {a: dict(c) for a, c in 統.items()}, '保留（只報總數）': {a: dict(c) for a, c in 保統.items()}, '逐題（只開發）': 逐}
    局部 = any((a.startswith(('--只題', '--標籤', '--只檔', '--種子')) for a in sys.argv))
    (HERE / (f'result_執行器_{路}_局部.json' if 局部 else f'result_執行器_{路}.json')).write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    return out

def _報一路(d):
    L = []
    逐 = {}
    開統 = {a: collections.Counter() for a in ('主鏈', '嚴', '嚴單', '寬')}
    保統 = {a: collections.Counter(d['保留（只報總數）'][a]) for a in 開統}
    for k, e in d['逐題（只開發）'].items():
        保 = 是保留(k.removesuffix('#猜'))
        桶 = 保統 if 保 else 開統
        桶['主鏈'][e['主鏈']['判']] += 1
        for a in ('嚴', '嚴單', '寬'):
            桶[a][e[a]] += 1
        if not 保:
            逐[k] = e
    L.append(f"### {d['路']}")
    L.append('')
    L.append('| | 對 | 錯 | 拒 |')
    L.append('|---|---|---|---|')
    for a in ('主鏈', '嚴', '嚴單', '寬'):
        c = 開統[a]
        L.append(f"| 開發：{a} | {c.get('對', 0)} | {c.get('錯', 0)} | {c.get('拒', 0)} |")
    for a in ('主鏈', '嚴', '嚴單', '寬'):
        c = 保統[a]
        L.append(f"| 保留（總數）：{a} | {c.get('對', 0)} | {c.get('錯', 0)} | {c.get('拒', 0)} |")
    for 篩法 in ('嚴', '寬'):
        對拒 = [k for k, e in 逐.items() if e['主鏈']['判'] == '對' and e[篩法] == '拒']
        拒對 = [k for k, e in 逐.items() if e['主鏈']['判'] == '拒' and e[篩法] == '對']
        不同 = [k for k, e in 逐.items() if e['主鏈']['判'] != '拒' and e[篩法] != '拒' and (str(e['主鏈']['值']) != str((e.get(篩法 + '決') or {}).get('value')))]
        對錯 = [k for k, e in 逐.items() if e['主鏈']['判'] == '對' and e[篩法] == '錯']
        錯對 = [k for k, e in 逐.items() if e['主鏈']['判'] == '錯' and e[篩法] == '對']
        錯拒 = [k for k, e in 逐.items() if e['主鏈']['判'] == '錯' and e[篩法] == '拒']
        L += ['', f'**{篩法}篩 vs 主鏈**：主鏈對→執行器拒 {len(對拒)}；主鏈拒→執行器對 {len(拒對)}；兩邊都答但值不同 {len(不同)}（其中 主鏈對→執行器錯 {len(對錯)}、主鏈錯→執行器對 {len(錯對)}）；主鏈錯→執行器拒 {len(錯拒)}']
        for 名, 們 in (('主鏈對→執行器拒', 對拒), ('主鏈拒→執行器對', 拒對), ('值不同', 不同), ('主鏈錯→執行器拒', 錯拒)):
            if 們:
                L.append(f'- {名}：' + '、'.join(們[:40]) + (' …' if len(們) > 40 else ''))
    漏 = collections.Counter()
    漏例 = {}
    for k, e in 逐.items():
        if e['主鏈']['判'] == '對' and (not e.get('拆不了')):
            b = e['主鏈'].get('積木') or '全功能'
            if b not in (e.get('選到') or []):
                漏[b] += 1
                漏例.setdefault(b, k)
    L += ['', '**選取器漏掉（主鏈靠它答對、卻沒被選成候選）**：' + ('、'.join((f'{b} {n} 題（例 {漏例[b]}）' for b, n in 漏.most_common())) or '0')]
    衝 = collections.Counter()
    衝例 = {}
    衝題 = []
    for k, e in 逐.items():
        c = (e.get('寬決') or {}).get('衝突')
        if c:
            衝題.append(k)
            們 = tuple(sorted({n for ns in c.values() for n in ns}))
            衝[們] += 1
            衝例.setdefault(們, (k, c))
    L += ['', f'**衝突（寬篩：守門都過、答案不一樣）**：{len(衝題)} 題', '']
    for 們, n in 衝.most_common(10):
        k, c = 衝例[們]
        L.append(f"- {'＋'.join(們)}：{n} 題（例 {k}：" + '；'.join((f"{v}←{'、'.join(ns)}" for v, ns in c.items())) + f"；標答 {逐[k]['標']}）")
    缺 = collections.Counter()
    缺例 = {}
    for k, e in 逐.items():
        if e.get('拆不了'):
            continue
        if not any((s.get('status') == 'ok' for s in e['各'].values())):
            f = e.get('特徵') or {}
            鍵 = ('／'.join(f.get('形狀', [])) or '（無問句形狀）') + '｜' + '、'.join(sorted(f.get('謂詞', []))[:6])
            缺[鍵] += 1
            缺例.setdefault(鍵, k)
    L += ['', f'**缺口（沒有任何候選積木接得住）**：{sum(缺.values())} 題；前 10 群（問句形狀｜卡行種類）', '']
    for 鍵, n in 缺.most_common(10):
        L.append(f'- {鍵}：{n} 題（例 {缺例[鍵]}）')
    b剔 = collections.Counter()
    for k, e in 逐.items():
        for 名, s in (e.get('各') or {}).items():
            if s.get('status') == 'ok' and s.get('未用'):
                b剔[名] += 1
    L += ['', '**(b) 數沒用到被剔的次數（各積木）**：' + '、'.join((f'{n} {c}' for n, c in b剔.most_common())), '']
    return L

def 報告():
    L = ['# 積木執行器報告（自動產生）', '', '量：`量_正版卡全部.py --只問未知 [--方言] --執行器`；報告：`python -B -X utf8 -m 分層.積木執行 報告`。', '保留集依題塊帳本與範圍守門，只報總數。嚴＝守門＋同一答案的採用路徑合起來每個數都說得出用途（數不消耗，變數表.被路徑用到）＋答案一致；嚴單＝每條路徑各自要用光所有數（舊）；寬＝守門＋答案一致。', '']
    for 路 in ('方言', '翻譯'):
        p = HERE / f'result_執行器_{路}.json'
        if p.exists():
            L += _報一路(json.loads(p.read_text(encoding='utf-8')))
            L.append('')
    (HERE / '積木執行_報告.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    return L

def 量():
    import os
    import subprocess
    import time
    SCH = '__internal__/記憶體排程.py'
    MD = Path('__internal__/記憶體排程.md')
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    for 旗 in ('--方言 --只問未知 --執行器', '--只問未知 --執行器'):
        r = subprocess.run([sys.executable, SCH, '申請', '--who', 'Claude子代理-#361積木執行器', '--what', f'量_正版卡全部 {旗}', '--mem', '500', '--min', '4'], capture_output=True, text=True, encoding='utf-8', env=env)
        ID = re.search('M\\d+', r.stdout or '').group(0)
        while True:
            subprocess.run([sys.executable, SCH, '刷新'], capture_output=True, env=env)
            if '先別開：' + ID not in MD.read_text(encoding='utf-8'):
                break
            time.sleep(30)
        t0 = time.time()
        log = HERE / f"log_執行器_{('方言' if '方言' in 旗 else '翻譯')}.txt"
        if '__internal__/團隊系統' not in sys.path:
            sys.path.insert(0, '__internal__/團隊系統')
        import 安全啟動
        h = 安全啟動.開([sys.executable, '-B', '-X', 'utf8', str(HERE / '量_正版卡全部.py'), *旗.split()], log, 30 * 60, cwd=str(HERE.parent), env=dict(env, MEMSCHED_HELD=ID), 排程=False)
        subprocess.run([sys.executable, SCH, '開始', ID, '--pid', str(h.pid)], capture_output=True, env=env)
        try:
            rc = h.等()
        except 安全啟動.逾時 as e:
            rc = f'逾時（{e}）'
        subprocess.run([sys.executable, SCH, '結束', ID], capture_output=True, env=env)
        print(ID, 旗, 'rc', rc, '秒', round(time.time() - t0), flush=True)
        if rc:
            raise SystemExit(f'失敗：{旗}（看 {log}）')
    報告()
if __name__ == '__main__':
    if sys.argv[1:2] == ['報告']:
        print('\n'.join(報告()))
    elif sys.argv[1:2] == ['量']:
        量()
    else:
        print(__doc__)
