# -*- coding: utf-8 -*-
import sys, os, re, json, itertools, collections, time, hashlib
from pathlib import Path
根 = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(根))
sys.path.insert(0, str(根 / '英文階梯'))
預設快照 = 根 / '分層' / '實驗小助手_引擎上批.json'
快取檔 = 根 / '分層' / '巧合檢查快取.json'
報表檔 = 根 / '分層' / '巧合檢查報表.txt'
卡檔 = 根 / '分層' / '變形卡' / '巧合檢查卡.jsonl'
對字 = set('ORD')
數字式 = re.compile('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?')

def 取數字(q, 上限=6):
    out = []
    for m in 數字式.finditer(q):
        s = m.group(0).replace(',', '')
        try:
            out.append((m.start(), m.end(), float(s)))
        except ValueError:
            pass
    return out[:上限]

def 標答值(g):
    try:
        return float(str(g).replace(',', ''))
    except Exception:
        try:
            from fractions import Fraction
            return float(Fraction(str(g)))
        except Exception:
            return None

def 近(a, b):
    return a is not None and b is not None and (abs(a - b) <= 1e-06 * max(1.0, abs(b)))

def _二元(a, b):
    r = [('{0}+{1}', a + b), ('{0}-{1}', a - b), ('{1}-{0}', b - a), ('{0}*{1}', a * b)]
    if b != 0:
        r.append(('{0}/{1}', a / b))
    if a != 0:
        r.append(('{1}/{0}', b / a))
    return r

def 候選(nums):
    n = len(nums)
    out = []
    二運 = ['+', '-', '*', '/']
    for i, j in itertools.permutations(range(n), 2):
        for op in 二運:
            if op in '+*' and i > j:
                continue
            out.append(('二', op, i, j))
    三型 = ['(a+b)*c', 'a*b+c', 'a*b-c', 'a*b*c', '(a+b)/c', '(a-b)*c', '(a-b)/c', 'a/b+c', 'a/b-c', 'a+b+c', 'a+b-c', 'a-b-c', 'a*b/c', 'a/(b+c)', 'a/b/c', '(a+b)-c*0']
    三型 = [t for t in 三型 if not t.endswith('*0')]
    for i, j, k in itertools.permutations(range(n), 3):
        for t in 三型:
            if t in ('(a+b)*c', 'a*b+c', 'a*b-c', 'a*b*c', '(a+b)/c', 'a+b+c', 'a+b-c', 'a*b/c') and i > j:
                continue
            if t in ('a+b+c', 'a*b*c') and (i > j or j > k):
                continue
            if t in ('a/b/c', 'a/(b+c)') and t == 'a/(b+c)' and (j > k):
                continue
            out.append(('三', t, i, j, k))
    return out

def 算(cand, nums):
    try:
        if cand[0] == '二':
            _, op, i, j = cand
            a, b = (nums[i], nums[j])
            if op == '+':
                return a + b
            if op == '-':
                return a - b
            if op == '*':
                return a * b
            if op == '/':
                return a / b if b != 0 else None
        else:
            _, t, i, j, k = cand
            a, b, c = (nums[i], nums[j], nums[k])
            if t == '(a+b)*c':
                return (a + b) * c
            if t == 'a*b+c':
                return a * b + c
            if t == 'a*b-c':
                return a * b - c
            if t == 'a*b*c':
                return a * b * c
            if t == '(a+b)/c':
                return (a + b) / c if c else None
            if t == '(a-b)*c':
                return (a - b) * c
            if t == '(a-b)/c':
                return (a - b) / c if c else None
            if t == 'a/b+c':
                return a / b + c if b else None
            if t == 'a/b-c':
                return a / b - c if b else None
            if t == 'a+b+c':
                return a + b + c
            if t == 'a+b-c':
                return a + b - c
            if t == 'a-b-c':
                return a - b - c
            if t == 'a*b/c':
                return a * b / c if c else None
            if t == 'a/(b+c)':
                return a / (b + c) if b + c else None
            if t == 'a/b/c':
                return a / b / c if b and c else None
    except Exception:
        return None
    return None

def 顯示(cand, nums):

    def f(x):
        return str(int(x)) if abs(x - round(x)) < 1e-09 else '%g' % x
    if cand[0] == '二':
        _, op, i, j = cand
        return f"{f(nums[i])}{ {'*': '×', '/': '÷', '-': '−'}.get(op, op)}{f(nums[j])}"
    _, t, i, j, k = cand
    s = t.replace('a', '{a}').replace('b', '{b}').replace('c', '{c}')
    s = s.replace('{a}', f(nums[i])).replace('{b}', f(nums[j])).replace('{c}', f(nums[k]))
    return s.replace('*', '×').replace('/', '÷').replace('-', '−')

def 去重值(cands, nums):
    return [(c, 算(c, nums)) for c in cands]

def 命中(nums, 標):
    res = []
    for c in 候選(nums):
        v = 算(c, nums)
        if v is not None and 近(v, 標):
            res.append(c)
    return res
_ER = None

def _讀解(q):
    global _ER
    if _ER is None:
        import 英文讀解 as ER
        _ER = ER
    try:
        r = _ER.解(q)
    except Exception as e:
        return {'status': 'err', '過程': [], '拒因': repr(e)[:80]}
    return r
_樣板尾 = re.compile('（([^（）]*?)\\s*樣板）')

def 取族(過程):
    for 行 in reversed(過程 or []):
        m = _樣板尾.search(str(行))
        if m:
            return m.group(1).strip()
    for 行 in 過程 or []:
        s = str(行)
        if s.startswith('所求：'):
            t = re.sub("[A-Za-z][A-Za-z_ ']*", 'X', s[3:])
            t = re.sub('\\d+', 'N', t)
            t = re.sub('(X\\s*)+', 'X', t)
            return '通用:' + t.strip()[:36]
        if s.startswith('時間軸'):
            return '通用:時間軸'
    return '通用:其他'

def 載題():
    import 外池 as W
    題 = {}
    for 半, 階, 號, q, g in W.切半題():
        if 半 == '開發':
            題[號] = (q, g, 階)
    for s, pid, q, g in W.外池題():
        題[pid] = (q, g, s)
    return 題

def 載快照(路徑):
    d = json.load(open(路徑, encoding='utf-8'))
    快 = d['快照']
    對題 = []
    for 名 in ('開發半', '外池'):
        v = 快[名]
        for i, j in zip(v['ids'], v['判']):
            if j in 對字:
                對題.append(i)
    return (d.get('版', ''), 對題, None)

def 載快取():
    try:
        return json.load(open(快取檔, encoding='utf-8'))
    except Exception:
        return {}

def 存快取(c):
    tmp = str(快取檔) + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(c, f, ensure_ascii=False)
    os.replace(tmp, 快取檔)

def _換(q, 數們, 位, 新值):
    起, 止, _ = 數們[位]
    s = str(int(新值)) if abs(新值 - round(新值)) < 1e-09 else str(新值)
    return q[:起] + s + q[止:]

def _新值們(原值們, 位):
    原 = 原值們[位]
    用過 = set(原值們)
    out = []
    for v in (3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 15, 16, 17, 19, 21, 23, 25, 30, 40):
        if v not in 用過:
            out.append(float(v))
    if 原 == int(原):
        out.sort(key=lambda x: abs(x - 原))
    return out

def 辨讀法(q, g, 數們, 命中們):
    nums = [x[2] for x in 數們]
    試 = 0
    for 位 in range(len(數們)):
        for nv in _新值們(nums, 位)[:6]:
            新nums = list(nums)
            新nums[位] = nv
            vs = [算(c, 新nums) for c in 命中們]
            if any((v is None for v in vs)):
                continue
            if len({round(v, 6) for v in vs}) < len(vs):
                continue
            if any((v <= 0 or abs(v - round(v)) > 1e-09 for v in vs)) and all((abs(算(c, nums) - round(算(c, nums))) < 1e-09 for c in 命中們)):
                continue
            試 += 1
            r = _讀解(_換(q, 數們, 位, nv))
            if r.get('status') != 'ok':
                continue
            try:
                rv = float(r.get('value'))
            except Exception:
                continue
            吻 = [c for c, v in zip(命中們, vs) if abs(v - rv) < 1e-06]
            if len(吻) == 1:
                return (吻[0], [c for c in 命中們 if c is not 吻[0]], f'換第{位 + 1}個數字為{int(nv)}後讀解答{rv:g}')
            if 試 >= 4:
                return (None, 命中們, '換數字重讀仍認不出唯一讀法')
    return (None, 命中們, '讀解器對換數字題拒答，認不出讀法')

def 產卡(q, 數們, 讀, 巧, 題號):
    nums = [x[2] for x in 數們]
    for 位 in range(len(數們)):
        for nv in _新值們(nums, 位):
            新 = list(nums)
            新[位] = nv
            a = 算(讀, 新)
            if a is None or a <= 0 or abs(a - round(a)) > 1e-09:
                continue
            b们 = [算(c, 新) for c in 巧]
            if any((v is None for v in b们)) or any((近(a, v) for v in b们)):
                continue
            return {'題號': f'變形-巧合-{題號}', '族': '巧合檢查', '類': '換數字', '題': _換(q, 數們, 位, nv), '期望': str(int(round(a))), '另算式值': [round(v, 4) for v in b们], '說明': f'巧合檢查：原題 {題號} 讀出的算式 {顯示(讀, nums)} 與 ' + '、'.join((顯示(c, nums) for c in 巧)) + ' 同答；第' + str(位 + 1) + f'個數字換成 {int(nv)} 後兩者分開；期望用讀出的算式算（尚需人判哪個算式合題意）'}
    return None

def 報(argv):
    族篩 = None
    快照路徑 = 預設快照
    不跑讀解 = '--不跑讀解' in argv
    if '--族' in argv:
        族篩 = argv[argv.index('--族') + 1]
    if '--快照' in argv:
        快照路徑 = Path(argv[argv.index('--快照') + 1])
    版, 對題, _ = 載快照(快照路徑)
    題 = 載題()
    快取 = 載快取()
    if 快取.get('_版') != 版:
        快取 = {'_版': 版}
    t0 = time.time()
    新 = 0
    for k, i in enumerate(對題):
        if i not in 題 or i in 快取:
            continue
        if 不跑讀解:
            continue
        q, g, 階 = 題[i]
        r = _讀解(q)
        快取[i] = {'族': 取族(r.get('過程')) if r.get('status') == 'ok' else '通用:讀解未答'}
        新 += 1
        if 新 % 300 == 0:
            存快取(快取)
            print(f'  讀解 {新} 題（{time.time() - t0:.0f} 秒）', flush=True)
    if 新:
        存快取(快取)
    族題 = collections.defaultdict(list)
    風險 = []
    卡們 = []
    n風險無卡 = 0
    for i in 對題:
        if i not in 題 or i not in 快取:
            continue
        q, g, 階 = 題[i]
        族 = 快取[i]['族']
        數們 = 取數字(q)
        nums = [x[2] for x in 數們]
        族題[族].append((i, tuple(sorted(nums)), q, g, 階))
    for 族, 列 in 族題.items():
        for i, 組, q, g, 階 in 列:
            if 族篩 and 族篩 not in 族:
                continue
            標 = 標答值(g)
            數們 = 取數字(q)
            nums = [x[2] for x in 數們]
            if 標 is None or len(nums) < 2:
                continue
            hits = 命中(nums, 標)
            seen, uniq = (set(), [])
            for c in hits:
                if c[0] == '二':
                    key = ('二', c[1], tuple(sorted((nums[c[2]], nums[c[3]]))) if c[1] in '+*' else (nums[c[2]], nums[c[3]]))
                else:
                    key = ('三', c[1], nums[c[2]], nums[c[3]], nums[c[4]])
                if key in seen:
                    continue
                seen.add(key)
                uniq.append(c)
            if len(uniq) < 2:
                continue
            讀, 巧, 備 = (None, uniq, '不跑讀解') if 不跑讀解 else 辨讀法(q, g, 數們, uniq)
            風險.append({'題號': i, '族': 族, '子集': 階, '標答': g, '題': q, '數': nums, '讀出': 顯示(讀, nums) if 讀 else None, '巧合': [顯示(c, nums) for c in 巧], '備註': 備})
            if 讀:
                卡 = 產卡(q, 數們, 讀, 巧, i)
                if 卡:
                    卡們.append(卡)
                    風險[-1]['卡'] = 卡
                    continue
            n風險無卡 += 1
    足, 查 = ([], [])
    for 族, 列 in sorted(族題.items(), key=lambda kv: -len(kv[1])):
        組們 = {x[1] for x in 列}
        (足 if len(列) >= 3 and len(組們) >= 3 else 查).append((族, len(列), len(組們)))
    風險族 = collections.Counter((r['族'] for r in 風險))
    行 = [f"巧合檢查報表（快照版 {版[:8]}；{time.strftime('%Y-%m-%d %H:%M')}）", f'範圍：開發半＋外池答對題 {len(對題)}（驗收半不碰）；已有族資料 {sum((len(v) for v in 族題.values()))} 題', f'族總數 {len(族題)}；真題充足 {len(足)} 族；需檢查 {len(查)} 族；巧合風險 {len(風險)} 題（其中產出換數字卡 {len(卡們)} 張，認不出讀法／無法換 {n風險無卡} 題只列清單）', '']
    if 族篩:
        行.append(f'--族 {族篩}：只列名稱含此字的族')
    行.append('== 族的真題數（族｜答對題數｜互異數字組合｜判定｜風險題數）==')
    for 名, 判 in (('真題充足', 足), ('需檢查', 查)):
        for 族, n, m in 判:
            if 族篩 and 族篩 not in 族:
                continue
            行.append(f'{族}｜{n}｜{m}｜{名}｜{風險族.get(族, 0)}')
    行.append('')
    行.append('== 需檢查族清單 ==')
    for 族, n, m in 查:
        if 族篩 and 族篩 not in 族:
            continue
        行.append(f'{族}（答對 {n} 題）')
    行.append('')
    行.append('== 巧合風險題 ==')
    for r in 風險:
        行.append(f"【巧合風險】{r['題號']}｜族 {r['族']}｜標答 {r['標答']}｜數字 {r['數']}")
        行.append(f"  讀出的算式：{r['讀出'] or '（認不出）'}｜巧合算式：{'、'.join(r['巧合'])}｜{r['備註']}")
        if r.get('卡'):
            行.append(f"  換數字卡：{r['卡']['題']} → 期望 {r['卡']['期望']}（另算式值 {r['卡']['另算式值']}）")
    報表檔.write_text('\n'.join(行) + '\n', encoding='utf-8')
    if 卡們:
        卡檔.parent.mkdir(exist_ok=True)
        卡檔.write_text('\n'.join((json.dumps(c, ensure_ascii=False) for c in 卡們)) + '\n', encoding='utf-8')
    print('\n'.join(行[:4] + [f'報表：{報表檔}', f"換數字卡：{(卡檔 if 卡們 else '（無）')}"]))
    if 族篩:
        print('\n'.join((l for l in 行 if 族篩 in l)))

def main():
    a = sys.argv[1:]
    if not a or a[0] != '報':
        print(__doc__)
        return
    報(a[1:])
if __name__ == '__main__':
    main()
