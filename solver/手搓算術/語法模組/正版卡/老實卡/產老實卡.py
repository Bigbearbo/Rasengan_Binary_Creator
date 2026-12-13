# -*- coding: utf-8 -*-
import sys, json, re, glob, hashlib, collections
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
夾 = Path(__file__).resolve().parent
G = 夾.parent.parent
卡夾 = G / '正版卡'
出檔 = 夾 / '老實卡_v1.jsonl'
清單檔 = 夾 / '拆不了清單.json'
代號 = {'算式': '正版卡·算式', '老實': '正版卡·老實'}

def 正規尾(line):
    s = line.rstrip()
    s2 = re.sub('\\s*\\.?\\s*#?\\s*(常識|#\\d+)\\s*$', '', s)
    if s2 != s and (not re.search('[\\"」]\\s*$', s2)):
        return s2.rstrip('. ') + '. 出處（無）'
    return line

def 算式缺數(ls):
    import 解析 as J

    def 數葉(z, 出):
        if isinstance(z, dict):
            for y in z.get('參數', []):
                數葉(y, 出)
        elif isinstance(z, list):
            for y in z:
                數葉(y, 出)
        elif isinstance(z, str) and re.fullmatch('\\$?-?\\d[\\d,]*(?:\\.\\d+)?%?|\\d+/\\d+', z.strip()):
            t = z.strip().lstrip('$-').replace(',', '')
            try:
                出.add(F(t[:-1]) / 100 if t.endswith('%') else F(t))
            except Exception:
                pass
    try:
        ps = J.parse(list(ls))
    except Exception:
        return set()
    問數, 事數 = (set(), set())
    for p in ps:
        數葉(p, 問數 if p.get('概念') == '問題' else 事數)
    return {v for v in 問數 - 事數 if v not in (1, 100)}

def 雜湊(卡):
    return hashlib.sha256(json.dumps(卡, ensure_ascii=False).encode('utf-8')).hexdigest()[:12]

def 讀算式卡():
    R = {}
    for f in [卡夾 / '正版卡_共用.jsonl'] + sorted(map(Path, glob.glob(str(卡夾 / '批次*_寫手A.jsonl')))):
        for l in f.read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                R.setdefault(x['題號'], (list(x['卡']), f.stem))
    return R
_ask行 = re.compile('^(\\s*)ask\\((.*)\\)(\\s*\\.?\\s*(?:\\".*|#.*)?)$')
_所求 = re.compile('\\s*ask\\(((?:have|rate|differ)\\([^()]*\\))\\)')

def _前(卡):
    from 分層 import 拆所求 as S, 正版卡翻譯 as T
    無參 = [l for l in 卡 if not l.lstrip().startswith('參考算法(')]
    ls = T.翻([正規尾(l) for l in 無參])
    新, _, 狀 = S.拆卡(list(ls))
    return (ls, 新, 狀)

def _造(卡, q, 補行, 參式=None):
    原們 = [l for l in 卡 if not l.lstrip().startswith('參考算法(')]
    舊參 = [l for l in 卡 if l.lstrip().startswith('參考算法(')]
    out, 參 = ([], None)
    for l in 原們:
        m = _ask行.match(l)
        if m and 參 is None:
            號 = re.search('#\\s*\\d+\\s*$', m.group(3) or '')
            參 = f"參考算法({參式 or m.group(2)}) {(號.group(0) if 號 else '')}".rstrip()
            out.append(f'{m.group(1)}ask({q}){m.group(3)}')
        else:
            out.append(l)
    if 參 is None or 舊參:
        return None
    return out + list(補行) + [參]
值欄算式開 = '--不要K四值欄算式' not in sys.argv
_算子名 = {'add', 'sub', 'mul', 'div', 'ceil', 'floor', 'round', 'max', 'min', 'neg', 'abs'}

def _值欄算式(卡):
    if not 值欄算式開:
        return None
    from 分層 import 正版卡翻譯 as T
    a = [l for l in 卡 if l.lstrip().startswith('ask(')]
    if len(a) != 1 or not (m := _ask行.match(a[0])):
        return None
    try:
        t = T._切(m.group(2))
    except Exception:
        return None
    if not isinstance(t, T.呼) or t.名 in _算子名:
        return None
    a = list(t)
    式位 = [i for i, z in enumerate(a) if isinstance(z, T.呼)]
    if len(式位) != 1 or a[式位[0]].名 not in _算子名 or any((T._印(z) in ('?', '？') for z in a)):
        return None
    if t.名 == 'have' and (len(a) != 4 or 式位[0] != 2):
        return None
    q = f'{t.名}(' + ', '.join(('?' if i == 式位[0] else T._印(z) for i, z in enumerate(a))) + ')'
    return (q, T._印(a[式位[0]]))

def 轉(卡):
    from 分層 import 拆所求 as S
    try:
        ls, 新, 狀 = _前(卡)
    except Exception as e:
        return (None, '拆不了', f'例外：{type(e).__name__}')
    if 狀 in ('已是求什麼', '拆不了') and (值 := _值欄算式(卡)):
        新卡 = _造(卡, 值[0], [], 參式=值[1])
        try:
            _, _, 狀2 = _前(新卡) if 新卡 else (None, None, None)
        except Exception:
            狀2 = None
        if 狀2 == '已是求什麼':
            return (新卡, '拆好', '值欄算式')
        return (None, '拆不了', '值欄算式：換成 ? 後前處理不判已是求什麼')
    if 狀 in ('已是求什麼', '沒有所求'):
        return (list(卡), '照抄', 狀)
    if 狀 != '拆好':
        return (None, '拆不了', 狀)
    if 算式缺數(ls):
        return (None, '拆不了', '算式缺數（算式裡有事實行沒有的數）')
    主ask = next((l for l in 新 if l.lstrip().startswith('ask(')), '')
    m = _所求.match(主ask)
    if not m:
        return (None, '拆不了', '拆出的所求不是 have／rate 單格')
    補行 = [l for l in 新 if l not in ls and (not l.lstrip().startswith('ask('))]
    候選 = [m.group(1)]
    try:
        r新, _, r狀 = S.拆卡([正規尾(l) for l in 卡 if not l.lstrip().startswith('參考算法(')])
        rm = _所求.match(next((l for l in r新 if l.lstrip().startswith('ask(')), '')) if r狀 == '拆好' else None
        if rm and rm.group(1) != m.group(1):
            候選 = [rm.group(1)] + 候選 if '·' in m.group(1) else 候選 + [rm.group(1)]
    except Exception:
        pass
    第一 = None
    for q in 候選:
        新卡 = _造(卡, q, 補行)
        if not 新卡:
            continue
        第一 = 第一 or 新卡
        try:
            _, 新2, 狀2 = _前(新卡)
        except Exception:
            continue
        if 狀2 == '已是求什麼' and 新2 == 新:
            return (新卡, '拆好', '含翻譯名' if '·' in q else '')
    return (第一, '自驗不過', '自驗不過（老實卡再拆一次跟算式卡拆出的不一樣）')
螺旋宣告 = [{'名': '老實卡卡版切換', '檔': '正版卡\\老實卡\\產老實卡.py', '階': None, '吃': ['老實卡_v1.jsonl／老實卡_v2.jsonl（正規化卡.py 產）'], '禁': [], '寫': ['量檔、倉鼠只問未知 讀到的老實卡'], '來源洞': ['#372 P線第二任：buy 三欄／四欄、equation／have 記法並存，判句一算一致一算錯（train-1950／352）'], '開關': '--卡版=v2（預設 v1；環境變數 HONEST_CARD_VER 一起設，子程序／exec 的主鏈跟著吃）', '註': 'K線第三任 12-02；v2＝v1 照 記法等價.json 的 改卡 規則正規化，每次改寫記在 正規化 欄'}]

def 卡版():
    import os
    v = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--卡版=')), None)
    if v:
        os.environ['HONEST_CARD_VER'] = v
    v = (v or os.environ.get('HONEST_CARD_VER') or 'v1').strip().lower()
    if v not in ('v1', 'v2') and (not (v.startswith('試') and (夾 / f'老實卡_{v}.jsonl').exists())):
        raise SystemExit(f'--卡版 只收 v1／v2（或已產的 試* 版），收到 {v}')
    return v

def 載入():
    版 = 卡版()
    檔 = 出檔 if 版 == 'v1' else 夾 / f'老實卡_{版}.jsonl'
    if not 檔.exists():
        if 檔 != 出檔:
            raise SystemExit(f'--卡版=v2 但沒有 {檔.name}：先跑 正規化卡.py')
        return {}
    return {(r := json.loads(l))['題號']: r for l in 檔.read_text(encoding='utf-8').splitlines() if l.strip()}

def 主():
    sys.path[:0] = [str(G), str(G / '資訊句')]
    sys.path.insert(0, '__internal__/團隊系統')
    誰 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--who=')), None)
    if not 誰:
        raise SystemExit('要帶 --who=身分（記憶體排程）')
    from 排程守門 import 守門
    from 取題 import 是保留
    守門(誰, '產老實卡（全部正版卡拆所求＋自驗）', mb=400, 分=4)
    試 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--出=')), None)
    global 出檔, 清單檔
    if 試:
        if not 試.startswith('試'):
            raise SystemExit('--出= 只收 試 開頭的名字（正式 v1 不帶 --出）')
        出檔, 清單檔 = (夾 / f'老實卡_{試}.jsonl', 夾 / f'拆不了清單_{試}.json')
    R = 讀算式卡()
    保留 = {k for k in R if 是保留(k)}
    計 = collections.Counter()
    因計 = collections.Counter()
    清單 = []
    人審 = {}
    if (人審檔 := (夾 / '補老實ask_人審.jsonl')).exists():
        for l in 人審檔.read_text(encoding='utf-8').splitlines():
            if l.strip() and (d := json.loads(l)).get('人審') == '收':
                人審[d['題號']] = d
    with open(出檔, 'w', encoding='utf-8') as f:
        for k, (卡, 來) in R.items():
            新卡, 狀, 因 = 轉(卡)
            if 狀 == '拆不了' and k in 人審 and (人審[k].get('算式卡雜湊') == 雜湊(卡)):
                新卡, 狀, 因 = (list(人審[k]['卡']), '模型補', f"人審收（{人審[k].get('服務')}）：{人審[k].get('人審理由', '')[:60]}")
            群 = '保留' if k in 保留 else '開發'
            計[群, 狀] += 1
            if 狀 == '拆不了':
                if 群 == '開發':
                    因計[群, 因.split('：')[0]] += 1
                    清單.append({'題號': k, '來源': 來, '因': 因})
            elif 因 == '含翻譯名':
                計[群, '含翻譯名'] += 1
            候 = 新卡 if 狀 == '自驗不過' else None
            f.write(json.dumps({'題號': k, '代號': 代號['老實'], '來源': 來, '算式卡雜湊': 雜湊(卡), '老實狀': 狀, '因': 因, '卡': None if 候 else 新卡, **({'卡候': 候} if 候 else {})}, ensure_ascii=False) + '\n')
    清單檔.write_text(json.dumps({'說明': '老實卡 拆不了 的開發題（保留題只給數，不列題號）', '保留拆不了張數': sum((v for (g, s), v in 計.items() if g == '保留' and s == '拆不了')), '題': 清單}, ensure_ascii=False, indent=1), encoding='utf-8')
    for kk in sorted(計):
        print(kk, 計[kk])
    print('拆不了因', dict(因計))
    print('寫入', 出檔.name, len(R), '張；拆不了清單（開發）', len(清單), '張')
if __name__ == '__main__':
    主()
