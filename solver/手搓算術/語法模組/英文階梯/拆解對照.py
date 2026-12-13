# -*- coding: utf-8 -*-
import collections
import json
import os
import random
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
TEAM = '__internal__/團隊系統'
for p in (MOD, HERE, MOD / '資訊句', MOD / '讀題整合研究', TEAM):
    sys.path.insert(0, str(p))
os.environ.setdefault('英文讀解', '1')
誰 = '拆解對照'
類們 = ('資訊丟失', '缺常識', '猜錯', '讀錯', '缺句型')

def _數們(s):
    return [float(x.replace(',', '')) for x in re.findall('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?', s or '')]

def _欄(s):
    m = re.match('\\s*([^：:]+)[：:](.*)$', s)
    return (m.group(1).strip(), m.group(2).strip()) if m else (s.strip(), '')

def 讀md(text):
    out, cur = ([], None)
    for ln in text.splitlines():
        if ln.startswith('## '):
            m = re.match('##\\s*(\\S+?)\\s*[｜|]\\s*標答\\s*(\\S+)', ln)
            cur = {'題號': m.group(1) if m else ln[3:].strip(), '標答': m.group(2) if m else None, '句': {}, '問': {}, '猜': []}
            out.append(cur)
            continue
        if cur is None or not ln.strip():
            continue
        s = ln.strip()
        if s.startswith('題：') or s.startswith('題:'):
            cur['題'] = s[2:].strip()
        elif s.startswith('式：') or s.startswith('式:'):
            cur['式'] = s[2:].strip()
        elif s.startswith('答：') or s.startswith('答:'):
            cur['答'] = s[2:].strip()
        elif s.startswith('猜：') or s.startswith('猜:'):
            cur['猜'] = [x.strip() for x in re.split('[；;]', s[2:]) if x.strip()]
        elif re.match('句\\s*\\d+', s) or s.startswith('問'):
            parts = [x for x in re.split('[｜|]', s)]
            head = parts[0].strip()
            d = {}
            for f in parts[1:]:
                k, v = _欄(f)
                d[k] = v
            if head.startswith('問'):
                cur['問'] = d
            else:
                cur['句'][int(re.search('\\d+', head).group(0))] = d
    return out

def 讀jsonl(text):
    out = []
    for ln in text.splitlines():
        if not ln.strip():
            continue
        x = json.loads(ln)
        句 = {}
        for i, d in enumerate(x.get('句') or [], 1):
            句[i] = {'進': ', '.join(map(str, d.get('進') or [])), '不進': ', '.join(map(str, d.get('不進') or [])), '指': ', '.join((f'{k}={v}' for k, v in (d.get('指') or {}).items())), '短': '；'.join(d.get('短') or []), '常識': '；'.join(d.get('常識') or [])}
        問 = x.get('問') or {}
        if isinstance(問, str):
            問 = {'短': 問, '常識': '；'.join(x.get('常識') or [])}
        out.append({'題號': x.get('題號'), '標答': None if x.get('標答') is None else str(x['標答']), '題': x.get('題'), '句': 句, '問': 問, '式': x.get('式'), '答': None if x.get('答') is None else str(x['答']), '猜': x.get('猜') or []})
    return out

def 讀檔(path):
    t = Path(path).read_text(encoding='utf-8')
    return 讀jsonl(t) if str(path).endswith('.jsonl') else 讀md(t)

def _答值(s):
    try:
        return Fraction(str(s).replace(',', '').replace('＝', '=').split('=')[-1].strip())
    except Exception:
        return None

def 程式步驟(q, 主鏈=True):
    import 英文讀解 as ER
    t0 = time.time()
    r = ER.解(q)
    步 = {'r': r, '過程': list(r.get('過程') or []), '秒': 0.0, '主鏈': None}
    if 主鏈 and r['status'] != 'ok':
        try:
            import 考v2_程式讀題 as K
            a = K.主線(q)
            步['主鏈'] = {'status': a.get('status'), 'value': a.get('value'), '路由': a.get('路由')}
        except Exception as e:
            步['主鏈'] = {'status': '例外', 'value': None, '路由': f'{type(e).__name__}: {str(e)[:60]}'}
    步['秒'] = round(time.time() - t0, 2)
    return 步

def 分類行(行):
    import 英文讀解 as ER
    if '沒有句型對上' in 行 or '讀不出（含數字' in 行:
        return '缺句型'
    因 = ER.錯因分類([行])
    return 因[0] if 因 and 因[0] != '所求讀不出（搶救猜）' else '讀錯'

def 分類拒因(拒因, 有常識):
    if '讀不出' in 拒因:
        return '缺常識' if 有常識 else '缺句型'
    if '代名詞' in 拒因:
        return '猜錯'
    if '常識' in 拒因 or '查不到' in 拒因:
        return '缺常識'
    return '讀錯'
_詞 = lambda s: {w[:4] for w in re.findall('[a-z]{3,}', s.lower())} | {str(int(v)) if v == int(v) else str(v) for v in _數們(s)}
_略 = ('句面正規', '承諾', '背景', '場景')

def _程式數(行們):
    s = set()
    for x in 行們:
        if x.startswith(('【丟失】', '【缺常識】', '沒答')):
            continue
        if any((k in x for k in _略)):
            continue
        s |= set(_數們(x))
    return s

def _歸句(行, 句們, 前=0):
    for i, st in enumerate(句們, 1):
        if len(st) > 8 and st[:max(8, len(st) - 3)].rstrip('.?!') in 行:
            return i
    詞 = _詞(行)
    最 = (0, 前 or 1)
    for i, st in enumerate(句們, 1):
        if i < (前 or 1):
            continue
        c = len(詞 & _詞(st))
        if c > 最[0]:
            最 = (c, i)
    return 最[1]

def _拆解句摘(d):
    a = []
    if d.get('進'):
        a.append(f"進帳 {d['進']}")
    if d.get('不進'):
        a.append(f"不進帳 {d['不進']}")
    if d.get('短'):
        a.append(d['短'])
    if d.get('指'):
        a.append(f"指代 {d['指']}")
    if d.get('常識'):
        a.append(f"常識 {d['常識']}")
    return '；'.join(a) or '（沒寫）'

def 對照(拆, 步):
    import 英文讀解 as ER
    q = 拆.get('題') or ''
    句們 = ER._切句(q)
    r, 行們 = (步['r'], 步['過程'])
    分 = []
    歸 = []
    前 = 1
    for x in 行們:
        前 = _歸句(x, 句們, 前)
        歸.append(前)
    程數 = _程式數(行們)
    猜們 = ' '.join(拆.get('猜') or [])
    指 = {}
    for d in 拆['句'].values():
        for kv in re.split('[,，;；]', d.get('指', '')):
            if '=' in kv:
                a, b = kv.split('=', 1)
                指[a.strip().lower()] = b.strip().lower()

    def 讀成(i, 限=2):
        t = [x[:90] for x, j in zip(行們, 歸) if j == i and (not x.startswith('【丟失】'))]
        return '；'.join(t[:限]) or '（沒有對應步驟）'
    flagged = set()
    for x, i in zip(行們, 歸):
        d = 拆['句'].get(i, {})
        if x.startswith('【丟失】'):
            分.append((i, 分類行(x), _拆解句摘(d), x[len('【丟失】'):][:110]))
            flagged.add(i)
        elif x.startswith('【缺常識】'):
            分.append((i, '缺常識', _拆解句摘(d), x[len('【缺常識】'):][:110]))
            flagged.add(i)
        elif x.startswith('【推測'):
            m = re.search('指回最近提到的 (\\S+)', x)
            if m and 指:
                if all((v not in m.group(1).lower() and m.group(1).lower() not in v for v in 指.values())):
                    分.append((i, '猜錯', '指代 ' + '、'.join((f'{a}={b}' for a, b in 指.items())), x[len('【推測】'):][:110]))
            elif not 猜們:
                分.append((i, '猜錯', '（拆解沒寫猜測）', x[:110]))
        elif x.startswith('【預設】'):
            if not re.search('起點|預設|初|空', 猜們):
                分.append((i, '猜錯', '（拆解沒寫預設起點）', x[:110]))
    for i, d in sorted(拆['句'].items()):
        if i in flagged:
            continue
        for x in _數們(d.get('進', '')):
            if x not in 程數:
                分.append((i, '資訊丟失', f"進帳 {d.get('進')}", f'沒讀進 {x:g}；' + 讀成(i)))
                break
        for x in _數們(d.get('不進', '')):
            if x in 程數:
                分.append((i, '讀錯', f"不進帳 {d.get('不進')}", '讀成進帳：' + 讀成(i)))
                break
    問 = 拆.get('問') or {}
    拆答 = _答值(拆.get('答'))
    標 = _答值(拆.get('標答'))
    ok = r['status'] == 'ok'
    if not ok:
        分.append((0, 分類拒因(r.get('拒因', ''), bool(問.get('常識'))), '問：' + _拆解句摘(問) + f"；式 {拆.get('式')}；答 {拆.get('答')}", '拒答：' + r.get('拒因', '')))
    else:
        try:
            同 = 拆答 is not None and Fraction(r['value']) == 拆答
        except Exception:
            同 = False
        if not 同:
            c = ER.錯因分類(行們, q)
            分.append((0, c[0] if c[0] != '所求讀不出（搶救猜）' else '讀錯', f"答 {拆.get('答')}（式 {拆.get('式')}）", f"答 {r['value']}"))
    分.sort(key=lambda t: (t[0] == 0, t[0]))
    作廢 = 標 is not None and 拆答 != 標
    return {'分歧': 分, '第一': 分[0] if 分 else None, '作廢': 作廢, '程式答': r.get('value') if ok else None, '狀態': r['status'], '句數': len(句們), '拆解句數': len(拆['句']), '主鏈': 步.get('主鏈')}

def 印(拆, 結果, 完整=True):
    f = 結果['第一']
    頭 = f"[{拆['題號']}] 標答 {拆.get('標答')}｜拆解答 {拆.get('答')}｜程式 {('答 ' + str(結果['程式答']) if 結果['狀態'] == 'ok' else '拒')}"
    if 結果['作廢']:
        頭 += '｜拆解答案和標答不同 → 作廢'
    print(頭)
    if f is None:
        print('  無分歧')
    else:
        for k, (i, 類, a, b) in enumerate(結果['分歧']):
            if k and (not 完整):
                break
            位 = f'第 {i} 句' if i else '問句／答案'
            print(('  第一分歧｜' if k == 0 else '  後續分歧｜') + f'{位}【{類}】：拆解寫 {a}；程式讀成 {b}')
    m = 結果.get('主鏈')
    if m:
        print(f"  主鏈方言：{m['status']} {(m['value'] if m['value'] is not None else '')}（{m['路由']}）")

def _參(名, 預=None):
    a = sys.argv[1:]
    return a[a.index(名) + 1] if 名 in a else 預

def 命令_對照():
    path = sys.argv[2]
    只 = _參('--題')
    主 = '--不要主鏈' not in sys.argv
    完 = '--不要完整過程' not in sys.argv
    n = 0
    for 拆 in 讀檔(path):
        if 只 and 拆['題號'] != 只:
            continue
        步 = 程式步驟(拆['題'], 主)
        結 = 對照(拆, 步)
        印(拆, 結, 完)
        n += 1
    print(f'共 {n} 份拆解')
公開階 = ('MAWPS', 'ASDiv 1-2年級', 'ASDiv 3-4年級', 'SVAMP')
範本題號 = ('mawps-7o1SBZUSJ4Jf5nRN', 'asdiv-nluds-0050')
起草夾 = HERE / '起草'

def 送出名單(數, 主鏈=True):
    import 量切半 as L
    import 英文讀解 as ER
    import 抽題
    切 = 抽題.劃分()['階']
    候 = []
    for 名, 題 in L.全階():
        if 名 not in 公開階:
            continue
        dev, acc = (set(切[名]['開發']), set(切[名]['驗收']))
        for 號, q, g in 題:
            if 號 in dev and 號 not in acc and (號 not in 範本題號) and (g is not None):
                候.append((名, 號, q, g))
    random.Random(20261203).shuffle(候)
    送 = []
    for 名, 號, q, g in 候:
        if ER.解(q)['status'] != 'ok':
            送.append((名, 號, q, g))
        if 數 is not None and len(送) >= 數:
            break
    assert all((號 in set(切[名]['開發']) and 號 not in set(切[名]['驗收']) for 名, 號, q, g in 送)), '名單混進驗收半'
    return 送

def 標句(q):
    import 英文讀解 as ER
    return ' '.join((f'[{i}] {s}' for i, s in enumerate(ER._切句(q), 1)))

def _範例():
    例 = [('Marlee has 12 guests coming to her Halloween party. Each table will hold 3 guests. How many tables will Marlee need?', {'句': [{'進': ['12 guest'], '不進': [], '指': {}, '短': ['A=Marlee；預期事件：12 個客人到 party'], '常識': []}, {'進': ['3 guest'], '不進': [], '指': {}, '短': ['每桌 table 承載 3 guest（率）'], '常識': []}, {'進': [], '不進': [], '指': {}, '短': ['問：需要幾桌'], '常識': []}], '問': 'table 的個數', '式': '12/3', '答': 4, '猜': ['預期事件當成已達成，每個客人都要有位子']}), ('Mrs. Hilt gave 2 pieces of candy to each student in the group. The group had a total of 9 students in it. How many pieces of candy did Mrs. Hilt give away?', {'句': [{'進': [], '不進': [], '指': {}, '短': ['（Mrs. 的句點被切開，沒有數）'], '常識': []}, {'進': ['2 piece of candy'], '不進': [], '指': {}, '短': ['A 給 group 裡每個 student 2 piece of candy；each＝每個滿足條件的都發生一次'], '常識': []}, {'進': ['9 student'], '不進': [], '指': {}, '短': ['group 全部 9 個 student（in＝裡面）'], '常識': []}, {'進': [], '不進': [], '指': {}, '短': ['問：A 總共給出多少'], '常識': []}], '問': 'A 給出的 candy 總數', '式': '2*9', '答': 18, '猜': []}), ('Carter is twice as tall as his 24" tall dog. Betty is 12" shorter than Carter. How tall is Betty in feet?', {'句': [{'進': ['2 倍(twice)', '24 inch'], '不進': [], '指': {'his': 'Carter'}, '短': ['A=Carter, B=dog；tall(A)=2*tall(B)，tall(B)=24'], '常識': ['" 是英吋']}, {'進': ['12 inch'], '不進': [], '指': {}, '短': ['C=Betty；tall(C)=tall(A)-12'], '常識': []}, {'進': [], '不進': [], '指': {}, '短': ['問 tall(C)，單位 feet'], '常識': ['1 foot = 12 inch']}], '問': 'tall(C) 換成 feet', '式': '(2*24-12)/12', '答': 3, '猜': ['只寫一次的單位整題沿用']}), ('Matthew had 31 crackers. He has 23 crackers left after he gave equal numbers of crackers to his 5 friends. How many crackers did Matthew give to his friends?', {'句': [{'進': ['31 cracker'], '不進': [], '指': {}, '短': ['時間點1：A=Matthew 有 cracker 31'], '常識': []}, {'進': ['23 cracker'], '不進': ['5 friend（干擾數，所求不用）'], '指': {'He': 'Matthew'}, '短': ['事件：A 給 5 個 friend 一樣多；時間點2：A 剩 23'], '常識': []}, {'進': [], '不進': [], '指': {}, '短': ['問：A 給出的總數'], '常識': []}], '問': 'A 給出總數＝起始－剩下', '式': '31-23', '答': 8, '猜': []})]
    out = []
    for q, d in 例:
        out.append(f'題：{標句(q)}\n輸出：{json.dumps(d, ensure_ascii=False)}')
    return out
格式規則 = '你是英文數學題的拆解員。每題給你已經編好號的句子 [1] [2] …（句子可能被切在奇怪的地方，照編號走）。\n照使用者的拆法：短句、命名變數、等式；少用括號。每題輸出一行，行首是題號和句點，後面接「單行 JSON」，不要換行、不要程式碼框、不要其他文字。\nJSON 欄位：\n 句：陣列，剛好和題目的句子編號一一對應（第 k 項＝[k]，最後的問句也要有一項）。每項有\n   進：這句裡真的進帳的數（題文出現的數，一項寫「數 名詞」；沒有數就空陣列）\n   不進：這句裡出現但不進帳的數（容量、干擾數…），並寫理由\n   指：代名詞對應，例如 {"she":"Melissa"}\n   短：這句的短句拆解（誰、動作、量、時間點、單位）\n   常識：這句要用到的常識（上位詞、單位換算…）\n 問：所求是什麼\n 式：命名變數後的等式，可以直接算出答案\n 答：數字\n 猜：這題你自己做了哪些猜測（例如沒說的起始量當 0、拼錯字照條件句讀）；沒有就空陣列\n數字都用阿拉伯數字寫。打錯字的地方直接修，並寫進猜。答案一定要算出來。'

def 建任務(送, 輸入檔, 輸出檔, 服務=None):
    起草夾.mkdir(exist_ok=True)
    with open(輸入檔, 'w', encoding='utf-8') as f:
        for k, (名, 號, q, g) in enumerate(送, 1):
            f.write(f'{k}. {標句(q)}\n')
    return {'名稱': '對照器起草拆解', '類型': '通用', '輸入': str(輸入檔), '切塊': {'方式': '編號行', '每塊': 5}, '內容等級': '主討論', '提示模板': '{格式規則}\n範例：\n{範例}\n記憶：\n{記憶}\n參考：\n{相關段}\n內容：\n{塊}\n輸出 {n} 行：', '格式規則': 格式規則, '範例': _範例(), '參考檔': [], '記憶前文': 0, '行正規': '^\\d+\\.\\s*\\{.*\\}\\s*$', 'max_tokens': 6000, '服務': 服務.split(',') if 服務 else ['groq', 'nvidia', 'cloudflare', 'cohere'], '輸出': str(輸出檔)}

def 命令_起草():
    n = int(_參('--數', 30))
    主 = '--不要主鏈' not in sys.argv
    if '--不排程' not in sys.argv:
        from 排程守門 import 守門
        守門(誰, '拆解對照 起草（免費模型＋英文讀解）', mb=500, 分=15)
    t0 = time.time()
    送 = 送出名單(n, 主)
    輸入, 輸出 = (起草夾 / '起草題.txt', 起草夾 / '起草結果.txt')
    任務 = 建任務(送, 輸入, 輸出, _參('--服務'))
    import 免費派工 as FP
    摘要 = FP.run(任務, dry='--乾跑' in sys.argv)
    if 摘要 is None:
        return
    秒 = 摘要.get('總秒數', 0)
    行 = {}
    for ln in open(輸出, encoding='utf-8', errors='replace'):
        m = re.match('^\\s*(\\d+)\\.\\s*(\\{.*\\})\\s*$', ln)
        if m:
            try:
                行[int(m.group(1))] = json.loads(m.group(2))
            except Exception:
                pass
    結 = []
    報 = {'拆解答對': 0, '有拆解': 0, '找到分歧': 0, '作廢': 0, '分類': collections.Counter(), '首分歧句': collections.Counter()}
    壞 = []
    t1 = time.time()
    for k, (名, 號, q, g) in enumerate(送, 1):
        d = 行.get(k)
        if not d:
            壞.append((號, '模型沒給出可解析的拆解'))
            continue
        報['有拆解'] += 1
        句 = {}
        for i, x in enumerate(d.get('句') or [], 1):
            if not isinstance(x, dict):
                continue
            句[i] = {'進': ', '.join(map(str, x.get('進') or [])), '不進': ', '.join(map(str, x.get('不進') or [])), '指': ', '.join((f'{a}={b}' for a, b in (x.get('指') or {}).items())) if isinstance(x.get('指'), dict) else '', '短': '；'.join(map(str, x.get('短') or [])), '常識': '；'.join(map(str, x.get('常識') or []))}
        問 = d.get('問')
        拆 = {'題號': 號, '標答': str(g), '題': q, '句': 句, '問': {'短': str(問)} if not isinstance(問, dict) else 問, '式': d.get('式'), '答': str(d.get('答')), '猜': [str(x) for x in d.get('猜') or []]}
        步 = 程式步驟(q, 主)
        r = 對照(拆, 步)
        if r['作廢']:
            報['作廢'] += 1
            結.append({'題號': 號, '作廢': True, '拆解答': 拆['答'], '標答': str(g)})
            continue
        報['拆解答對'] += 1
        if r['第一']:
            報['找到分歧'] += 1
            報['分類'][r['第一'][1]] += 1
            報['首分歧句']['問句／答案' if r['第一'][0] == 0 else '第N句'] += 1
        結.append({'題號': 號, '作廢': False, '第一分歧': r['第一'], '分歧數': len(r['分歧']), '拆解': 拆})
        印(拆, r, 完整=False)
    對秒 = time.time() - t1
    with open(起草夾 / '起草報告.json', 'w', encoding='utf-8') as f:
        json.dump({'題數': len(送), '報': {k: dict(v) if isinstance(v, collections.Counter) else v for k, v in 報.items()}, '起草總秒': 秒, '每題起草秒': round(秒 / max(1, len(送)), 1), '每題對照秒': round(對秒 / max(1, len(送)), 2), '逐題': 結}, f, ensure_ascii=False, indent=1, default=str)
    print(f"\n總 {len(送)} 題：有拆解 {報['有拆解']}／拆解答對標答 {報['拆解答對']}（作廢 {報['作廢']}）／對照器找到分歧 {報['找到分歧']}")
    print('分歧類別分布：' + '、'.join((f'{k} {v}' for k, v in 報['分類'].most_common())))
    print(f'每題花：起草 {秒 / max(1, len(送)):.1f} 秒（含限速等待）、對照 {對秒 / max(1, len(送)):.2f} 秒；總 {time.time() - t0:.0f} 秒')
    for 號, 因 in 壞:
        print(f'  沒有拆解：{號}（{因}）')
逐題檔 = 起草夾 / '起草逐題.jsonl'
拒答檔 = 起草夾 / '拒答名單.json'

def _拆解化(d, 號, q, g):
    句 = {}
    for i, x in enumerate(d.get('句') or [], 1):
        if not isinstance(x, dict):
            continue
        句[i] = {'進': ', '.join(map(str, x.get('進') or [])), '不進': ', '.join(map(str, x.get('不進') or [])), '指': ', '.join((f'{a}={b}' for a, b in (x.get('指') or {}).items())) if isinstance(x.get('指'), dict) else '', '短': '；'.join(map(str, x.get('短') or [])), '常識': '；'.join(map(str, x.get('常識') or []))}
    問 = d.get('問')
    return {'題號': 號, '標答': str(g), '題': q, '句': 句, '問': {'短': str(問)} if not isinstance(問, dict) else 問, '式': d.get('式'), '答': str(d.get('答')), '猜': [str(x) for x in d.get('猜') or []]}

def _比一題(階, 號, q, g, d, 主):
    步 = 程式步驟(q, 主)
    rec = {'題號': 號, '階': 階, '題': q, '標答': str(g), '程式狀態': 步['r']['status'], '拒因': 步['r'].get('拒因', ''), '主鏈': 步.get('主鏈')}
    if d is None:
        rec['狀態'] = '無拆解'
        return rec
    拆 = _拆解化(d, 號, q, g)
    r = 對照(拆, 步)
    rec.update({'狀態': '作廢' if r['作廢'] else 'ok', '拆解答': 拆['答'], '第一分歧': r['第一'], '分歧數': len(r['分歧']), '拆解': 拆})
    return rec

def _讀草(輸出):
    行 = {}
    if os.path.exists(輸出):
        for ln in open(輸出, encoding='utf-8', errors='replace'):
            m = re.match('^\\s*(\\d+)\\.\\s*(\\{.*\\})\\s*$', ln)
            if m:
                try:
                    行[int(m.group(1))] = json.loads(m.group(2))
                except Exception:
                    pass
    return 行

def GSM8K開發名單():
    import 取題
    import 英文讀解 as ER
    送 = []
    for x in 取題.開發題(標答=True):
        號 = x['題號']
        if not str(號).startswith('train-'):
            continue
        g = Fraction(str(x['標答']).replace(',', ''))
        if ER.解(x['題目'])['status'] != 'ok':
            送.append(('GSM8K開發', 號, x['題目'], g))
    random.Random(20261203).shuffle(送)
    assert all((str(號).startswith('train-') for _, 號, _, _ in 送)), '名單混進非 train 題'
    return 送

def 命令_全量():
    import threading
    import 免費派工 as FP
    global 逐題檔, 拒答檔
    主 = '--不要主鏈' not in sys.argv
    池 = _參('--池', '開發半')
    if 池 not in ('開發半', 'GSM8K開發'):
        sys.exit(f'--池 只收 開發半／GSM8K開發，收到 {池}')
    檔尾 = '_GSM8K' if 池 == 'GSM8K開發' else ''
    if 檔尾:
        逐題檔 = 起草夾 / '起草逐題_GSM8K.jsonl'
        拒答檔 = 起草夾 / '拒答名單_GSM8K.json'
    批 = int(_參('--每緒', 15))
    服務組 = [s.split('+') for s in _參('--緒', 'groq+cloudflare+nvidia,cloudflare+groq+nvidia,nvidia+groq+cloudflare').split(',')]
    if '--不排程' not in sys.argv:
        from 排程守門 import 守門
        守門(誰, '拆解對照 全量起草（免費模型＋英文讀解，單程序多執行緒）', mb=700, 分=240)
    起草夾.mkdir(exist_ok=True)
    if 拒答檔.exists():
        全 = [tuple(x) for x in json.load(open(拒答檔, encoding='utf-8'))]
    else:
        全 = GSM8K開發名單() if 檔尾 else 送出名單(None, 主)
        json.dump(全, open(拒答檔, 'w', encoding='utf-8'), ensure_ascii=False, default=str)
    已 = set()
    if 逐題檔.exists():
        已 = {json.loads(l)['題號'] for l in open(逐題檔, encoding='utf-8') if l.strip()}
    待 = [x for x in 全 if x[1] not in 已]
    上限 = _參('--最多')
    if 上限:
        待 = 待[:int(上限)]
    print(f'[全量起草] {池}拒答 {len(全)} 題，已有 {len(已)}，待 {len(待)}；{len(服務組)} 緒 × 每緒 {批} 題', flush=True)
    t0 = time.time()
    輪 = 0
    while 待:
        輪 += 1
        分 = []
        for k in range(len(服務組)):
            分.append(待[:批])
            待 = 待[批:]
        結果 = {}

        def 工(k, 送):
            if not 送:
                return
            輸入, 輸出 = (起草夾 / f'全量{檔尾}_{k}_入.txt', 起草夾 / f'全量{檔尾}_{k}_出.txt')
            if 輸出.exists():
                輸出.unlink()
            任務 = 建任務(送, 輸入, 輸出, ','.join(服務組[k]))
            任務['名稱'] = f'對照器全量起草-{k}'
            try:
                FP.run(任務)
            except Exception as e:
                print(f'  緒 {k} 例外：{type(e).__name__}: {str(e)[:80]}', flush=True)
            結果[k] = _讀草(輸出)
        ts = [threading.Thread(target=工, args=(k, s)) for k, s in enumerate(分)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        with open(逐題檔, 'a', encoding='utf-8') as f:
            for k, 送 in enumerate(分):
                草 = 結果.get(k, {})
                for n, (階, 號, q, g) in enumerate(送, 1):
                    f.write(json.dumps(_比一題(階, 號, q, g, 草.get(n), 主), ensure_ascii=False, default=str) + '\n')
        print(f'[全量起草] 第 {輪} 輪完，剩 {len(待)} 題，已 {time.time() - t0:.0f} 秒', flush=True)

def 命令_刷新():
    global 逐題檔, 拒答檔
    主 = '--不要主鏈' not in sys.argv
    池 = _參('--池', '開發半')
    if 池 not in ('開發半', 'GSM8K開發'):
        sys.exit(f'--池 只收 開發半／GSM8K開發，收到 {池}')
    if 池 == 'GSM8K開發':
        逐題檔 = 起草夾 / '起草逐題_GSM8K.jsonl'
        拒答檔 = 起草夾 / '拒答名單_GSM8K.json'
    全 = GSM8K開發名單() if 池 == 'GSM8K開發' else 送出名單(None, 主)
    拒 = {x[1] for x in 全}
    舊 = [json.loads(l) for l in open(逐題檔, encoding='utf-8') if l.strip()] if 逐題檔.exists() else []
    新, 計 = ([], collections.Counter())
    for rec in 舊:
        if rec['題號'] not in 拒:
            計['已不拒（刪）'] += 1
            continue
        if rec.get('拆解'):
            步 = 程式步驟(rec['題'], 主)
            拆 = dict(rec['拆解'], 句={int(k): v for k, v in (rec['拆解'].get('句') or {}).items()})
            r = 對照(拆, 步)
            rec.update({'程式狀態': 步['r']['status'], '拒因': 步['r'].get('拒因', ''), '主鏈': 步.get('主鏈'), '狀態': '作廢' if r['作廢'] else 'ok', '第一分歧': r['第一'], '分歧數': len(r['分歧'])})
            計['重新對照'] += 1
        else:
            計['沒拆解（留）'] += 1
        新.append(rec)
    if 逐題檔.exists():
        (逐題檔.parent / (逐題檔.name + '.bak')).write_text(逐題檔.read_text(encoding='utf-8'), encoding='utf-8')
    with open(逐題檔, 'w', encoding='utf-8') as f:
        for rec in 新:
            f.write(json.dumps(rec, ensure_ascii=False, default=str) + '\n')
    json.dump(全, open(拒答檔, 'w', encoding='utf-8'), ensure_ascii=False, default=str)
    已 = {x['題號'] for x in 新}
    print(f'[刷新] {池} 目前拒答 {len(全)} 題；逐題檔 {len(舊)}→{len(新)}（' + '、'.join((f'{k} {v}' for k, v in 計.items())) + f'）；新增拒答（逐題檔沒有）{len([x for x in 全 if x[1] not in 已])} 題', flush=True)
    if '--送新' in sys.argv:
        命令_全量()
        if 池 == 'GSM8K開發':
            return
    if 池 == '開發半':
        命令_清單()

def _句型表(句們):
    c = collections.Counter()
    for s in 句們:
        c.update({w.lower() for w in re.findall('[A-Za-z]+', s)})
    常 = {w for w, n in c.items() if n >= max(4, 0.02 * len(句們))}
    return 常

def _句型(s, 常):
    out = []
    for k, w in enumerate(re.findall("[A-Za-z]+(?:'[a-z]+)?|\\d[\\d,.]*|[$%]", s)):
        if re.match('\\d', w):
            t = '#'
        elif w in '$%':
            t = w
        elif w[0].isupper() and k > 0:
            t = 'N'
        elif w.lower().rstrip('s') in 常 or w.lower() in 常:
            t = w.lower()
        else:
            t = 'w'
        if not (out and out[-1] == t and (t in ('w', 'N', '#'))):
            out.append(t)
    return ' '.join(out)

def 命令_清單():
    import 英文讀解 as ER
    錄 = [json.loads(l) for l in open(逐題檔, encoding='utf-8') if l.strip()]
    ok = [x for x in 錄 if x['狀態'] == 'ok' and x.get('第一分歧')]
    句子 = []
    for x in ok:
        i = x['第一分歧'][0]
        句們 = ER._切句(x['題'])
        x['_句'] = 句們[i - 1] if 0 < i <= len(句們) else 句們[-1] if 句們 else ''
        句子.append(x['_句'])
    常 = _句型表(句子)
    族 = collections.defaultdict(list)
    for x in ok:
        i, 類, a, b = x['第一分歧']
        if 類 == '缺常識':
            m = re.search('動詞 (\\S+) 不在', b)
            鍵 = '詞：' + m.group(1) if m else '問句：' + re.sub('\\d+', '#', x['拒因'])[:20] if i == 0 else _句型(x['_句'], 常)
        elif i == 0:
            鍵 = '問句｜' + _句型(x['_句'], 常) + '｜' + re.sub('[：:].*', '', x['拒因'])[:16]
        else:
            鍵 = _句型(x['_句'], 常)
        族[類, 鍵].append(x)
    狀 = collections.Counter((x['狀態'] for x in 錄))
    類計 = collections.Counter((x['第一分歧'][1] for x in ok))
    讀法 = [x for x in 錄 if x.get('主鏈') and x['主鏈'].get('status') == 'ok' and (_答值(x['主鏈'].get('value')) == _答值(x['標答']))]
    out = [f'# 分歧清單（開發半英文讀解拒答題；對照器線 12-03，供讀英文線第十任照族修）', '', f"起草 {len(錄)} 題：拆解答對標答（可用）{狀['ok']}、作廢 {狀['作廢']}（拆解答案和標答不同，不採用）、模型沒給拆解 {狀['無拆解']}。", '第一分歧類別（只算可用拆解）：' + '、'.join((f'{k} {v}' for k, v in 類計.most_common())), '排序：類別題數多的先、同類內依「族」（句型簽名：數字→#、人名→N、不常見詞→w）題數多的先。簽名只是粗分，同一句型常有多種動詞，修時看例句。', '']
    for 類, n in 類計.most_common():
        out += [f'## {類}（{n} 題）', '']
        fs = sorted(((k, v) for k, v in 族.items() if k[0] == 類), key=lambda t: -len(t[1]))
        for (c, 鍵), v in fs:
            e = v[0]
            i, _, a, b = e['第一分歧']
            out += [f'- **{len(v)} 題｜{鍵}**', f"  - 例 {e['題號']}（標答 {e['標答']}）第 {i or '問句'} 句：{e['_句'][:140]}", f'  - 拆解寫 {a[:140]}', f'  - 程式讀成 {b[:140]}', '  - 同族題號：' + '、'.join((x['題號'] for x in v[:12])) + ('…' if len(v) > 12 else '')]
        out.append('')
    out += [f'## 讀法來源：主鏈方言順手答對的題（{len(讀法)} 題）', '', '英文讀解拒答、主鏈（考v2_程式讀題.主線）答對標答；可以拿它的讀法對照，也可以當英文讀解補族的現成答案。', '']
    for x in 讀法:
        f1 = x.get('第一分歧')
        out.append(f"- {x['題號']}（標答 {x['標答']}，路由 {x['主鏈'].get('路由')}）：{x['題'][:110]}" + (f"｜英文讀解第一分歧：{f1[1]}，第 {f1[0] or '問句'} 句" if f1 else ''))
    out.append('')
    (起草夾 / '分歧清單_開發半.md').write_text('\n'.join(out), encoding='utf-8')
    print(f"起草 {len(錄)} 題；作廢 {狀['作廢']}；無拆解 {狀['無拆解']}；類別 " + '、'.join((f'{k} {v}' for k, v in 類計.most_common())))
    big = sorted(族.items(), key=lambda t: -len(t[1]))[:5]
    for (c, 鍵), v in big:
        e = v[0]
        print(f"  族 {len(v)} 題｜{c}｜{鍵}｜例 {e['題號']}：{e['_句'][:80]}")
    print(f'讀法來源 {len(讀法)} 題')
if __name__ == '__main__':
    if sys.stdout is not None and sys.stdout.encoding and (sys.stdout.encoding.lower() != 'utf-8'):
        sys.stdout.reconfigure(encoding='utf-8')
    動 = sys.argv[1] if len(sys.argv) > 1 else ''
    if 動 == '對照':
        命令_對照()
    elif 動 == '起草' and '--全部' in sys.argv:
        命令_全量()
    elif 動 == '起草':
        命令_起草()
    elif 動 == '清單':
        命令_清單()
    elif 動 == '刷新':
        命令_刷新()
    else:
        sys.exit(__doc__)
