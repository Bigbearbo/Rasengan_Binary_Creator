# -*- coding: utf-8 -*-
import ast
import glob
import json
import re
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
from . import 積木宣告 as 宣
核心謂詞 = {'have', 'rate', 'price', 'ask', '參考算法', 'subset', 'equation', 'ratio', 'rest', 'percent', 'count', 'is', 'same', 'equal', 'threshold', 'goal', 'need', 'want', 'scale', 'size', 'speed', 'distance', 'time', 'duration', 'age', 'cost', 'discount', 'partof', 'member', 'include', 'share', 'split', 'group', 'order', 'score'}
_事件 = None
_群體 = None

def _載問句():
    global _事件, _群體
    if _事件 is None:
        from . import 問句合計 as QS
        _事件 = set(QS.事件名) | {'earn', 'make', 'bake', 'cut', 'donate', 'pay', 'spend', 'save', 'collect', 'win', 'get'}
        _群體 = set(QS.群體主人)
    return (_事件, _群體)

def _體(raw):
    m = re.match('^(.*?\\))\\s*(?:\\.|\\s|\\"|#|出處|常識|$)', raw)
    return m.group(1) if m else raw

def 特徵(卡行):
    事件, 群體 = _載問句()
    謂 = []
    問句, 主, 物 = ('', None, None)
    事實身 = []
    for l in 卡行 or []:
        raw = str(l).strip()
        m = re.match('([A-Za-z_一-鿿][\\w一-鿿]*)\\(', raw)
        if not m:
            continue
        p = m.group(1)
        謂.append(p)
        if p == 'ask':
            q = re.search('\\"([^\\"]*)\\"', raw)
            問句 = q.group(1) if q else ''
            a = re.match('ask\\(\\s*\\w+\\(\\s*([^,()]*?)\\s*,\\s*([^,()]*?)\\s*,', raw)
            if a:
                主, 物 = (a.group(1).lower(), a.group(2).lower())
        elif p != '參考算法':
            事實身.append(_體(raw).lower())
    from . import 問句合計 as QS
    形 = set(QS.問句形狀(問句)) if 問句 else set()
    try:
        from . import 中間量展開 as M
        中 = M.有中間量(list(卡行 or []))
    except Exception:
        中 = any((re.search('\\w+\\([^()]*\\w+\\([^()]*\\?', s) for s in 事實身))
    ps = set(謂)
    有事件 = bool(ps & 事件)
    return {'謂詞': ps, '形狀': 形, '問句': 問句, '所求主': 主, '所求物': 物, '條件': {'所求無主人': 主 is not None and 主.strip() in 群體 | {'-', ''}, '有中間量': bool(中), '有自造動詞': bool(ps - 核心謂詞 - 事件), '所求物不在事實': bool(物) and 物 not in ' '.join(事實身), '有事件': 有事件, '沒有事件': not 有事件, '有equation': 'equation' in ps, '所求主人是名單': bool(主) and bool(re.search('\\s(and|&)\\s', 主 or ''))}}

def 選(卡行, 宣告=None):
    宣告 = 宣告 or 宣.宣告
    f = 特徵(卡行)
    事件, _ = _載問句()
    選到, 沒選 = ([], [])
    for 名, d in 宣告.items():
        t = d.get('觸發') or {}
        理 = []
        ok = True
        if t.get('形狀'):
            hit = f['形狀'] & set(t['形狀'])
            ok &= bool(hit)
            理.append('形狀有 ' + '、'.join(sorted(hit)) if hit else '形狀沒有 ' + '／'.join(t['形狀']))
        if t.get('卡行'):
            need = set(t['卡行']) | (事件 if '事件' in t['卡行'] else set())
            hit = f['謂詞'] & need
            ok &= bool(hit)
            理.append('卡上有 ' + '、'.join(sorted(hit)) if hit else '卡上沒有 ' + '／'.join(t['卡行']))
        for c in t.get('條件', []):
            v = f['條件'].get(c, False)
            ok &= v
            理.append(c if v else '不是「' + c + '」')
        (選到 if ok else 沒選).append((名, '；'.join(理) or '不設條件（一律候選）'))
    return (選到, 沒選)

def 可用(式, ns):
    import builtins
    try:
        t = ast.parse(式, mode='eval')
    except SyntaxError:
        return False
    參 = {a.arg for n in ast.walk(t) if isinstance(n, ast.Lambda) for a in n.args.args}
    for n in ast.walk(t):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and (n.id not in 參) and (n.id not in ns) and (not hasattr(builtins, n.id)):
            return False
    return True
量檔 = HERE / '量_正版卡全部.py'
_別名到名 = {'程式腦': '全功能'}
_閉包 = {'_動': '動詞量.py', '_齊': '名稱對齊.py', '_展': '中間量展開.py'}

def 鏈積木(src=None):
    src = src or 量檔.read_text(encoding='utf-8')
    別 = {}
    for m in re.finditer('from 分層 import ([^\\n]+)', src):
        for part in m.group(1).split(','):
            a = re.match('\\s*(\\w+)(?:\\s+as\\s+(\\w+))?', part)
            if a:
                別[a.group(2) or a.group(1)] = a.group(1)
    out, 前 = ([], 0)
    for i, m in enumerate(re.finditer('跑\\((.+?), x, \\"(\\w+)\\", \\"([^\\"]+)\\"\\)', src)):
        式, 欄, 名 = (m.group(1).strip(), m.group(2), m.group(3))
        段 = src[前:m.start()]
        前 = m.end()
        名 = _別名到名.get(名, 名)
        預設, 旗 = ('開', '')
        行們 = 段.splitlines()
        本行 = src[:m.start()].splitlines()[-1]
        跑縮 = len(本行) - len(本行.lstrip())
        包住 = []
        for j, ln in enumerate(行們):
            g0 = re.match('^(\\s*)if\\s+(.+?):\\s*$', ln)
            if not g0 or len(g0.group(1)) >= 跑縮:
                continue
            縮 = len(g0.group(1))
            if all((not x.strip() or len(x) - len(x.lstrip()) > 縮 for x in 行們[j + 1:])):
                包住.append(g0)
        for g0 in 包住:
            cond = g0.group(2).strip()
            if cond == '只問':
                continue
            v = re.fullmatch('(\\w+)', cond)
            if v:
                a = re.search('^\\s*' + v.group(1) + '\\s*=\\s*(\\"--[^\\"]+\\"\\s*(?:not\\s+)?in sys\\.argv)', src, re.M)
                cond = a.group(1) if a else cond
            m1 = re.fullmatch('\\"--不要([^\\"]+)\\"\\s+not\\s+in sys\\.argv', cond)
            m2 = re.fullmatch('\\"--([^\\"]+)\\"\\s+in sys\\.argv', cond)
            if m1:
                預設, 旗 = ('開', '--不要' + m1.group(1))
            elif m2:
                預設, 旗 = ('關', '--' + m2.group(1))
        a = re.search('\\b([A-Z]\\w*)\\.答', 式)
        if 名 == '全功能':
            模組 = '轉換層'
        elif re.fullmatch('_\\w+', 式) and 式 in _閉包:
            模組 = _閉包[式][:-3]
        elif a and a.group(1) in 別:
            模組 = 別[a.group(1)]
        else:
            模組 = None
        out.append({'名': 名, '順序': i, '函式式': 式, '欄': 欄, '預設': 預設, '旗': 旗, '模組': 模組})
    if not any((b['名'] == '全功能' for b in out)):
        out.insert(0, {'名': '全功能', '順序': -1, '函式式': 'C.答', '欄': '主', '預設': '開', '旗': '', '模組': '轉換層'})
    return out

def _拒因樣本(s, n=6):
    seen = []
    for m in re.finditer('(?:拒\\(\\s*f?|\\"reason\\":\\s*f?)\\"([^\\"{]{4,48})', s):
        t = m.group(1).strip()
        if t not in seen:
            seen.append(t)
        if len(seen) >= n:
            break
    return seen

def _模組開關(s):
    t = ast.parse(s)
    out = []
    for n in t.body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, bool):
            out.append(f'{n.targets[0].id}={n.value.value}')
    return out

def _暫解註(s):
    return sorted(set(re.findall('#\\s*暫解：屬於「([^」]+)」', s)))

def _測試檔(stem):
    if (HERE / f'測試_{stem}.py').exists():
        return [f'測試_{stem}.py']
    hits = []
    for f in sorted(HERE.glob('測試*.py')):
        try:
            t = f.read_text(encoding='utf-8')
        except Exception:
            continue
        if re.search('\\b' + re.escape(stem) + '\\b', t):
            hits.append(f.name)
    return hits[:4]

def _同概念(名):
    out = []
    for 族, 們 in 宣.概念族.items():
        if any((名 == x or x.startswith(名 + '（') for x in 們)):
            out += [x for x in 們 if x != 名 and (not x.startswith(名 + '（'))]
    return out

def 登記():
    src = 量檔.read_text(encoding='utf-8')
    鏈 = {b['名']: b for b in 鏈積木(src)}
    try:
        from . import 暫定規則 as 暫
        暫表 = 暫.表
    except Exception:
        暫表 = {}
    try:
        from . import 開關表 as 開表
        殼開關 = {k: {'檔': v[0], '層': v[1], '說明': v[2]} for k, v in 開表.表.items()}
    except Exception:
        殼開關 = {}
    積木 = []
    for 名, d in 宣.宣告.items():
        b = 鏈.get(名, {})
        stem = d['檔'][:-3]
        try:
            s = (HERE / d['檔']).read_text(encoding='utf-8')
        except Exception:
            s = ''
        段暫 = []
        if b:
            i = src.find(f'"{名}")')
            段 = src[max(0, i - 1500):i]
            段暫 = _暫解註(段)
        暫解 = sorted(set(_暫解註(s) + 段暫))
        暫11_29 = [f"{k} {v.get('名', '')}（{v.get('狀態', '')}）" for k, v in 暫表.items() if d['檔'] in str(v.get('在哪', ''))]
        狀態 = '預設關' if b.get('預設') == '關' else '暫解' if 暫解 or 暫11_29 else '一般' if b else '不在主鏈'
        積木.append({'名': 名, '種類': '主鏈積木', '檔': d['檔'], '順序': b.get('順序'), '欄': b.get('欄'), '開關': (b.get('旗') or '（無，一直開）') + '；預設' + b.get('預設', '—') if b else '執行器專用（主鏈沒有）' if d.get('執行器專用') else '不在主鏈', '模組開關': _模組開關(s) if s else [], '觸發': d.get('觸發') or {}, '產出': d.get('產出', ''), '自查用到': d.get('自查用到', False), '拒因樣本': _拒因樣本(s), '狀態': 狀態, '暫解': 暫解 + 暫11_29, '測試檔': _測試檔(stem), '概念族': d.get('概念族'), '同概念的其他積木': _同概念(名), '組合': d.get('組合', []), '宣告來源': d.get('宣告來源'), '殼開關': sorted(殼開關) if 名 == '全功能' else []})
    for 名, b in 鏈.items():
        if 名 not in 宣.宣告:
            積木.append({'名': 名, '種類': '主鏈積木', '檔': (b.get('模組') or '?') + '.py', '順序': b['順序'], '欄': b['欄'], '開關': (b['旗'] or '（無）') + '；預設' + b['預設'], '模組開關': [], '觸發': {}, '產出': '', '自查用到': False, '拒因樣本': [], '狀態': '沒有宣告', '暫解': [], '測試檔': [], '概念族': None, '同概念的其他積木': _同概念(名), '組合': [], '宣告來源': '沒有宣告', '殼開關': []})
    層們 = []
    try:
        from . import 概念表 as 概, 對應 as 對
        對.載入()
        點 = {}
        for 登記點, 層, fn in 對.來源:
            點.setdefault(層, []).append(f'{登記點}:{fn}')
        for L in 概.收集():
            層名 = L['層']
            短 = 層名[:-1] if 層名.endswith('層') else 層名
            層們.append({'名': 層名, '種類': '殼內概念層（在 全功能 裡跑）', '檔': 層名 + '.py', '說明': L['說明'], '概念': [c['概念'] for c in L['概念']], '對應登記點': 點.get(短, []) + (點.get(層名, []) if 層名 != 短 else []), '暫解': [f"{k} {v.get('名', '')}" for k, v in 暫表.items() if 層名 in str(v.get('在哪', ''))], '同概念的其他積木': _同概念(層名)})
        已 = {x['名'] for x in 層們} | {x['名'][:-1] for x in 層們}
        for 層, ps in sorted(點.items()):
            if 層 not in 已:
                層們.append({'名': '對應_' + 層, '種類': '殼內對應（在 全功能 裡跑）', '檔': f'對應_{層}.py', '說明': '', '概念': [], '對應登記點': ps, '暫解': [], '同概念的其他積木': _同概念('對應_' + 層)})
    except Exception as e:
        層們.append({'名': '（讀不到概念表／對應）', '種類': '錯誤', '說明': f'{type(e).__name__}: {e}'[:120]})
    暫全 = [{'編號': k, '名': v.get('名', ''), '狀態': v.get('狀態', ''), '在哪': v.get('在哪', '')} for k, v in 暫表.items()]
    表 = {'產生': '積木選取.登記()', '主鏈積木': 積木, '殼內概念層': 層們, '殼開關（開關表.表）': 殼開關, '暫定規則（11-29 起）': 暫全, '概念族': 宣.概念族}
    (HERE / '積木登記表.json').write_text(json.dumps(表, ensure_ascii=False, indent=1), encoding='utf-8')
    (HERE / '積木登記表.md').write_text(_md(表), encoding='utf-8')
    return 表

def _觸發字(t):
    p = []
    if t.get('形狀'):
        p.append('問句形狀∋' + '／'.join(t['形狀']))
    if t.get('卡行'):
        p.append('卡行∋' + '／'.join(t['卡行']))
    if t.get('條件'):
        p.append('＋'.join(t['條件']))
    return '；'.join(p) or '一律'

def _md(表):
    L = ['# 積木登記表（自動產生，勿手改）', '', '產生：`python -B -X utf8 -m 分層.積木選取 登記`（在 語法模組\\ 底下）。手寫的只有 `積木宣告.py`（觸發／產出／概念族）；其餘從 量_正版卡全部.py、各積木 .py、暫定規則.py、開關表.py、概念表.py、對應.py 讀出。', '', '## 主鏈積木（--只問未知；執行器的候選）', '', '| 順序 | 積木 | 檔 | 欄 | 開關 | 觸發（寬鬆） | 產出 | 自查用到 | 狀態 | 暫解 | 同概念的其他積木 | 測試檔 | 宣告來源 |', '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for b in sorted(表['主鏈積木'], key=lambda b: (b['順序'] is None, b['順序'] if b['順序'] is not None else 99)):
        L.append(f"| {(b['順序'] if b['順序'] is not None else '—')} | {b['名']} | {b['檔']} | {b['欄'] or '—'} | {b['開關']} | {_觸發字(b['觸發'])} | {b['產出'][:60]} | {('是' if b['自查用到'] else '否')} | {b['狀態']} | {'；'.join(b['暫解'])[:80] or '—'} | {'、'.join(b['同概念的其他積木']) or '—'} | {'、'.join(b['測試檔']) or '—'} | {b['宣告來源']} |")
    L += ['', '### 各積木的拒因樣本與模組開關', '']
    for b in 表['主鏈積木']:
        L.append(f"- **{b['名']}**：拒因 " + ('／'.join(b['拒因樣本']) or '—') + ('；模組開關 ' + '、'.join(b['模組開關']) if b['模組開關'] else '') + ('；組合 → ' + '、'.join(b['組合']) if b['組合'] else '') + ('；殼開關 ' + str(len(b['殼開關'])) + ' 個（見下）' if b['殼開關'] else ''))
    L += ['', '## 殼內概念層（11-29；在 全功能＝轉換層 殼裡跑，不單獨當候選）', '', '| 層 | 說明 | 概念 | 對應登記點 | 暫解 | 同概念的其他積木 |', '|---|---|---|---|---|---|']
    for x in 表['殼內概念層']:
        L.append(f"| {x['名']} | {x.get('說明', '')[:50]} | {'、'.join(x.get('概念', []))[:60] or '—'} | {'、'.join(x.get('對應登記點', []))[:80] or '—'} | {'；'.join(x.get('暫解', [])) or '—'} | {'、'.join(x.get('同概念的其他積木', [])) or '—'} |")
    L += ['', '## 殼開關（開關表.表，掛在 全功能）', '', '| 開關 | 檔級 | 層 | 說明 |', '|---|---|---|---|']
    for k, v in 表['殼開關（開關表.表）'].items():
        L.append(f"| {k} | {v['檔']} | {v['層']} | {v['說明'][:60]} |")
    L += ['', '## 暫定規則（11-29 起的暫解表；11-30 起的「# 暫解」註解在上面各積木的暫解欄）', '', '| 編號 | 名 | 狀態 | 在哪 |', '|---|---|---|---|']
    for x in 表['暫定規則（11-29 起）']:
        L.append(f"| {x['編號']} | {x['名'][:40]} | {x['狀態']} | {x['在哪'][:60]} |")
    L += ['', '## 概念族（同一個概念的積木；之後合併的候選）', '']
    for 族, 們 in 表['概念族'].items():
        L.append(f'- {族}：' + '、'.join(們))
    return '\n'.join(L) + '\n'
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['登記']:
        t = 登記()
        n = len(t['主鏈積木'])
        print('主鏈積木', n, '｜暫解', sum((1 for b in t['主鏈積木'] if b['暫解'])), '｜待補宣告', sum((1 for b in t['主鏈積木'] if '待補' in str(b['宣告來源']))), '｜沒有宣告', sum((1 for b in t['主鏈積木'] if b['宣告來源'] == '沒有宣告')), '｜殼內概念層', len(t['殼內概念層']))
    elif a[:1] == ['選'] and len(a) > 1:
        G = HERE.parent
        for f in [G / '正版卡' / '正版卡_共用.jsonl'] + sorted((Path(p) for p in glob.glob(str(G / '正版卡' / '批次*_寫手A.jsonl')))):
            for l in f.read_text(encoding='utf-8').splitlines():
                if l.strip() and json.loads(l)['題號'] == a[1]:
                    x = json.loads(l)
                    s, n = 選(x['卡'])
                    print('選到：', *[f'  {k}｜{r}' for k, r in s], sep='\n')
                    print('沒選：', *[f'  {k}｜{r}' for k, r in n], sep='\n')
                    raise SystemExit
        print('找不到', a[1])
    else:
        print(__doc__)
