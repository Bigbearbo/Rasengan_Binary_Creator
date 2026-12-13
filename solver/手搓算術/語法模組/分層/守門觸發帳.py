# -*- coding: utf-8 -*-
import collections
import json
import re
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path
HERE = Path(__file__).resolve().parent
G = HERE.parent
sys.path[:0] = [str(G), str(G / '資訊句')]
from 分層 import 快驗 as Q
夾 = HERE / '.守門帳'
手判 = {'train-1249': ('缺積木', '反解未知／反比', '充 45 分到 25%，問還要幾分到 100%：要 45/25×75，積木只會乘率，把率當答案'), 'train-3346': ('缺積木', '反解未知／反比', '已知剩下求原有（1−1/5−1/4）×x−120=540，要方程反推'), 'train-1379': ('缺積木', '反解未知／反比', '多段時點的小貓收養帳，方程反推解出半隻'), 'train-3468': ('缺積木', '同主複合單位（呎＋吋）', '卡寫 have(pepe,foot,4)＋have(pepe,inch,6)＋常識 12 吋/呎（參考算法 4＋6/12＋1/2＋3＝8 對）；鏈只吃 foot 那格 → 4＋1/2＋3＝15/2，inch 6 沒用到（有事實沒用到／非整數 擋得對）。開發卡同形只 3468、2398，長尾'), 'train-2125': ('缺連結', '拆所求塌成已知格', '卡對（參考算法 3×7−3＝18）；拆所求 把 sub(mul(have(dog,year), rate(dog,year,…,human year)), have(max,year)) 拆成 ask(rate(-, year, ?, human year))＝卡上已寫的 7 → 現成數擋得對；要 拆所求 量綱 認 year·year/human year 減 year'), 'train-136': ('缺連結', '拆所求塌成已知格', '卡對（參考算法 12＋2×4＝20）；拆所求 把 add(have(small animal,stick), mul(have(she,large animal), rate(stick/large animal))) 拆成 ask(rate(-, stick, ?, small animal))＝卡上已寫的 2 → 現成數擋得對；問句 all the animals＝合計'), 'train-68': ('缺積木', '比例＋總和反推', '比例 10:45＋總和 440 先分配再取 3/4，R6F 擋的是子集備忘沒接上分配'), 'train-1818': ('缺積木', '子集比例接續', '辣椒總數 80 × (1−20%)：子集比例記了，乘回去那塊沒接'), 'train-1346': ('缺積木', '子集比例接續', '每畝 50 隻斑點棕蟾 ÷ 1/4 ÷ 25：子集比例倒推沒積木，答成 50'), 'train-2135': ('缺連結', '所求參照接不到事實', '平均：first two×12＋14.7＋9.3 再 ÷4；守門關掉時程式腦答 12 剛好等於標答（巧合，守門擋得對）'), 'train-910': ('量測時差', '兩臂之間程式變了（非守門）', '06:07 那輪現行臂跑完後 eaf7e906（量綱鏈 分數抵）才提交，全關臂用了新程式；HEAD 現行臂 --只題 已答 2（對）'), 'train-2711': ('量測時差', '兩臂之間程式變了（非守門）', '06:07 那輪同上；HEAD 現行臂 --只題 動詞量答 13600（對），守門沒擋'), 'train-598': ('缺連結', '所求參照接不到事實', '週需求 2×7 − 已吃 8 再 ÷ 剩 2 天，常識行 week／sunday to thursday 沒接上，答成 2'), 'train-3157': ('缺積木', '反解未知／反比', '帳單 65 − 月費 45 ÷ 每 GB 0.25：問超用幾 GB，是反解'), 'train-320': ('缺積木', '反解未知／反比', '問期初多少錢：花掉的＋找回的，倒推'), 'train-5': ('缺連結', '所求參照接不到事實', 'have(-, yellow…) 主詞是「-」，三色加總時 purple／green 接不到，答成 10'), 'train-55': ('量測時差', '兩臂之間程式變了（非守門）', '08:01 那輪全關臂開跑時 A3 4ab36478（部分網 網合比）剛提交；HEAD 現行臂 --只題 已答 75（對），守門沒擋'), 'train-3026': ('量測時差', '兩臂之間程式變了（非守門）', '同 train-55（4ab36478）；HEAD 現行臂 --只題 已答 64（對）'), 'train-3153': ('量測時差', '兩臂之間程式變了（非守門）', '同 train-55（4ab36478）；HEAD 現行臂 --只題 已答 60（對）'), 'train-1392': ('缺積木', '反解未知／反比', '54 本、第 1 週 6、第 2 週 3、之後每週 9，問幾週讀完：要 已過 2 週＋(54−6−3)÷9＝7；所求只接到 count(first week, second week)＝2，現成數擋得對'), 'train-598': ('缺積木', '反解未知／反比', 'A2 第十一任改判：配額反解 (目標率×週 − 已吃) ÷ 剩天數，量綱鏈／差額都沒這形'), 'train-2420': ('缺連結', '所求參照接不到事實', 'ask price(pineapple, ?, end up)＝(單價×12＋運費 21)÷12，所求的 end up 單價沒接到 buy／price(ship)；問題不是剛好一個（非守門擋）'), 'train-1496': ('缺積木', '主鏈帳本不收拿走（take／steal）', '12-03 末帳拿走守門擋對：放行答 8（標 6），主鏈帳本沒有把 take 記進帳；倉鼠帳本已收（F2 十三）'), 'train-1969': ('缺積木', '主鏈帳本不收拿走（take／steal）', '12-03 同 1496：放行答 25（標 21）'), 'train-6214': ('缺資訊', '原文數字沒進卡', '600 MPH、每人慢 2 MPH 只寫在 ask 算式裡，卡上沒有事實行；拆不了（非守門擋），卡問題只記不修')}
洞說明 = {'所求參照接不到事實': '只問未知把所求算式拿掉後，所求（總腳數、總頁數）沒接回它的組成（數量×每個），程式腦拿名字最像的一行字面數當答案', '率字面沒乘上量': '卡上 rate(…, div(a,b), …) 或分數本身被當答案，外面那個量（週數、人數）沒接上', '子集比例接續': 'subset／比例 記成備忘，但沒有積木把它乘回（或倒推回）總量', '反解未知／反比': '所求是期初／缺多少，要方程或反比才能解，正向積木只會順算', '比例＋總和反推': '給比例和總和，要先分配', '卡寫錯數或關係': '原文讀錯：數拆錯、主詞寫錯、關係方向反', '原文數字沒進卡': '原文有的數字卡上沒有任何一行寫到', '所求新名字沒定義': '只問未知把參考算法拿掉後，所求是卡上沒出現過的新名字（spend／pay／cost each），卡沒寫它由哪些量組成', '鏈算到一半就停': '所求是完整算式，但只接上一段，停在分數中間值（1/4 杯、3/2 磅）', '其他': '規則和手判都還沒歸類', '主鏈帳本不收拿走（take／steal）': '卡上 take／steal 從所求主人拿走同物，主鏈帳本沒有積木把拿走記進帳 → 末帳拿走守門擋；倉鼠帳本已收', '拆所求塌成已知格': '只問未知拆所求時量綱約錯，拆出的所求剛好是卡上已寫數的那一格（rate 或 have）→ 現成數守門擋；開發卡同形（所求格＝已知格）240 張、主鏈現行對 77，不能一律改拆不了', '同主複合單位（呎＋吋）': '同一主詞同一量寫成兩格不同單位（4 foot＋6 inch），鏈只取一格，另一格沒用到', '兩臂之間程式變了（非守門）': '現行臂跑完、全關臂開跑前有人提交了新積木；這題不是守門擋的，下輪重跑就會消失（見報告開頭的指紋比對）'}
洞類 = {'主鏈帳本不收拿走（take／steal）': '缺積木', '所求參照接不到事實': '缺連結', '率字面沒乘上量': '缺連結', '子集比例接續': '缺積木', '反解未知／反比': '缺積木', '比例＋總和反推': '缺積木', '所求新名字沒定義': '缺資訊', '鏈算到一半就停': '缺連結', '卡寫錯數或關係': '讀錯', '原文數字沒進卡': '缺資訊', '其他': '待人看', '兩臂之間程式變了（非守門）': '量測時差', '拆所求塌成已知格': '缺連結', '同主複合單位（呎＋吋）': '缺積木'}
分類 = {'有事實沒用到': ('b 選擇規則（事實全用）', '疑：訊息「第 None 句」；擋下正確值（1062、1990）後由別塊補答'), '現成數': ('b 選擇規則（現成數篩）', '無'), '非整數': ('b 選擇規則（整數篩）', '疑：價格題的合法小數答案也被擋'), 'R6F守門C': ('b 選擇規則（備忘取用）', '有：守門記帳把全功能那圈觸發記到最後一個跑的題（1251 記到別題的備忘）'), '只問防漏': ('e 量測衛生', '無'), '問單位': ('c/a 待單開對照', '疑：1245 擋下正確值 54'), '問差': ('c 擋真缺口', '無（795 擋對：式是 add 不是 sub）'), '合計名單': ('c/a 待單開對照', '疑：train-23 擋下正確的單價（div 商）'), '執行器嚴篩剔掉（寬對→嚴不對）': ('b 選擇規則（執行器篩）', '無'), '執行器候選被守門擋': ('b 選擇規則（執行器篩）', '無'), '帳本負餘額': ('c 擋真缺口', '無（開發卡 0 觸發；守恆帳本題包放行後 24 錯，不能放）'), '末帳拿走': ('c 擋真缺口', '無（1496、1969 放行後答 8、25，標 6、21）')}
_數字 = re.compile('(?<![\\w.])\\d+(?:\\.\\d+)?')

def _卡數(卡):
    s = set()
    for l in 卡:
        事 = str(l).split('"')[0]
        for m in _數字.findall(事):
            s.add(F(m))
    return s

def _原文數(卡):
    s = set()
    for l in 卡:
        t = str(l)
        if '"' in t:
            for m in _數字.findall(t.split('"')[1].replace(',', '')):
                s.add(F(m))
    return s

def _分(v):
    try:
        return F(str(v))
    except Exception:
        return None

def 判洞(題, 卡, 觸, 關值):
    if 題 in 手判:
        類, 洞, _ = 手判[題]
        return (洞, 類, '手判')
    守 = {t['守門'] for t in 觸}
    事 = ' '.join((str(l).split('"')[0] for l in 卡))
    卡數 = _卡數(卡)
    漏 = {n for n in _原文數(卡) - 卡數 if n not in (0, 1) and (not any((n * 100 == c or n == c * 100 for c in 卡數)))}
    v = _分(關值)
    if v is None:
        v = next((_分(t['值']) for t in 觸 if t['守門'] == '非整數' and t.get('值')), None)
    if 'R6F守門C' in 守:
        return ('子集比例接續', '缺積木', '規則')
    if '非整數' in 守 and v is not None and (v.denominator != 1):
        if re.search('rate\\([^)]*div\\(', 事) or any((v == c for c in 卡數 if c.denominator != 1)):
            return ('率字面沒乘上量', '缺連結', '規則')
        單問 = re.search('ask\\((\\w+)\\([^()]*\\?[^()]*\\)\\)', 事)
        if 'equation(' in 事 or (單問 and re.search('ask\\(\\w+\\([^()]*\\b(start|first|originally)\\b', 事)):
            return ('反解未知／反比', '缺積木', '規則')
        if 單問:
            return ('所求新名字沒定義', '缺資訊', '規則')
        if re.search('ask\\((mul|add|sub|div)\\(', 事):
            return ('鏈算到一半就停', '缺連結', '規則')
    if 守 & {'現成數', '有事實沒用到'} and (v is None or v in 卡數):
        if 漏:
            return ('原文數字沒進卡', '缺資訊', '規則')
        return ('所求參照接不到事實', '缺連結', '規則')
    if 漏:
        return ('原文數字沒進卡', '缺資訊', '規則')
    return ('其他', '待人看', '規則')

def 主欄(f):
    R = json.loads(Path(f).read_text(encoding='utf-8'))['結果']
    c = max((k for k in R if '拆不了' not in k), key=len)
    return R[c]['逐題（不含批次2）']

def 程式指紋():
    import hashlib
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:12] for p in sorted(HERE.glob('*.py'))}

def 指紋差():
    try:
        a, b = (json.loads((夾 / f'{模}.指紋.json').read_text(encoding='utf-8')) for 模 in ('現行', '全關'))
    except Exception:
        return None
    return sorted((k for k in set(a) | set(b) if a.get(k) != b.get(k)))

def 收根目錄舊結果(模, 根=None, 出=None):
    import time
    根 = Path(根 or HERE)
    出 = Path(出 or 夾) / '舊'
    搬 = []
    for f in sorted(根.glob(f'result_*守門帳{模}*.json')):
        出.mkdir(parents=True, exist_ok=True)
        戳 = time.strftime('%Y%m%d-%H%M%S', time.localtime(f.stat().st_mtime))
        目標 = 出 / f'{f.stem}_{戳}{f.suffix}'
        f.replace(目標)
        搬.append(目標.name)
    return 搬

def 跑():
    夾.mkdir(exist_ok=True)
    (夾 / '.gitignore').write_text('*\n', encoding='utf-8')
    版 = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=G, capture_output=True).stdout.decode('utf-8').strip()
    if not 版:
        raise SystemExit('守門觸發帳：取不到 HEAD')
    for 模 in ('現行', '全關'):
        保留數檔 = 夾 / f'{模}.保留題數.json'
        保留數檔.unlink(missing_ok=True)
        if (舊 := 收根目錄舊結果(模)):
            print(f"守門觸發帳 {模}：分層\\ 根目錄有舊結果檔，已搬進 {夾.name}\\舊\\：{'、'.join(舊)}", flush=True)
        for f in [夾 / f'觸發_{模}.jsonl', *夾.glob(f'result_*守門帳{模}*.json')] + (list(夾.glob('result_執行器_*.json')) if 模 == '現行' else []):
            f.unlink(missing_ok=True)
        (夾 / f'{模}.指紋.json').write_text(json.dumps(程式指紋(), ensure_ascii=False), encoding='utf-8')
        try:
            rc, _ = Q._安全().跑([sys.executable, '-B', '-X', 'utf8', str(Path('__internal__/鎖版跑.py')), f'--版={版}', str(HERE / '守門記帳.py'), 模, str(夾)], 夾 / f'{模}.log', 30 * 60, cwd=G, env={**__import__('os').environ, 'PYTHONHASHSEED': '0', 'PYTHONIOENCODING': 'utf-8'}, 排程={'誰': '守門觸發帳', '做什麼': '守門觸發帳 現行＋全關（方言只問未知全卡）', 'mb': 700, '分': 10})
        except Q._安全().逾時 as e:
            raise SystemExit(f'守門記帳 {模} 逾時：{e}')
        if rc:
            raise SystemExit(f"守門記帳 {模} 失敗，看 {夾 / (模 + '.log')}")
        觸檔 = 夾 / f'觸發_{模}.jsonl'
        if not 觸檔.exists() or (模 == '現行' and (not 觸檔.read_text(encoding='utf-8').strip())):
            raise SystemExit(f'守門記帳 {模}：{觸檔.name} 是空的或結果檔沒搬進 {夾.name}——掛鉤沒裝上（量檔被重開？），這輪報告不能用')
        if any((json.loads(l).get('題') is None for l in 觸檔.read_text(encoding='utf-8').splitlines() if l.strip())):
            raise SystemExit(f'守門記帳 {模}：{觸檔.name} 有 題＝None 的紀錄——量檔的 _守帳.目前 沒設到記帳模組（12-01 鎖版跑 exec 坑），這輪報告不能用')
        if any(HERE.glob(f'result_*守門帳{模}*.json')):
            raise SystemExit(f'守門記帳 {模}：結果檔還留在 分層\\（沒搬進 {夾.name}）——量檔可能被重開，報告會讀到舊結果')
        if len(list(夾.glob(f'result_正版卡全部_*守門帳{模}.json'))) != 1:
            raise SystemExit(f'守門記帳 {模}：{夾.name} 裡這一臂的主結果檔不是剛好 1 個——這輪報告不能用')
        if 模 == '現行' and len(list(夾.glob('result_執行器_方言*.json'))) != 1:
            raise SystemExit(f'守門記帳 現行：{夾.name} 裡 result_執行器_方言*.json 不是剛好 1 個（執行器影子沒寫進出夾）——這輪報告不能用')
        實 = (json.loads(next(夾.glob(f'result_正版卡全部_*守門帳{模}.json')).read_text(encoding='utf-8')).get('版') or {}).get('commit')
        if 實 != 版:
            raise SystemExit(f'守門記帳 {模}：結果檔鎖在 {str(實)[:8]}，不是開跑時的 {版[:8]}——兩臂不同版，這輪報告不能用')
        from 取題 import 是保留
        留, 濾 = ([], 0)
        for l in 觸檔.read_text(encoding='utf-8').splitlines():
            if not l.strip():
                continue
            if 是保留(json.loads(l).get('題')):
                濾 += 1
            else:
                留.append(l)
        觸檔.write_text('\n'.join(留) + ('\n' if 留 else ''), encoding='utf-8')
        保留數檔.write_text(json.dumps({'保留題觸發列數': 濾}), encoding='utf-8')

def _執行器檔():
    fs = list(夾.glob('result_執行器_方言*.json'))
    if len(fs) != 1:
        raise SystemExit(f'{夾.name} 裡 result_執行器_方言*.json 有 {len(fs)} 個（要 1 個）——重跑 守門觸發帳（不要 --不跑）')
    return fs[0]

def _現行保留觸發列數():
    try:
        記錄 = json.loads((夾 / '現行.保留題數.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    數 = 記錄.get('保留題觸發列數') if isinstance(記錄, dict) else None
    return 數 if type(數) is int and 數 >= 0 else None

def 報():
    開 = Q.開發題()
    R = {}
    for f in [G / '正版卡' / '正版卡_共用.jsonl'] + sorted((G / '正版卡').glob('批次*_寫手A.jsonl')):
        for l in f.read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                R.setdefault(x['題號'], x)
    a = 主欄(next(夾.glob('*_守門帳現行.json')))
    b = 主欄(next(夾.glob('*守門帳全關.json')))
    觸 = collections.defaultdict(list)
    for l in (夾 / '觸發_現行.jsonl').read_text(encoding='utf-8').splitlines():
        t = json.loads(l)
        if t['題'] in 開:
            觸[t['題']].append(t)
    保觸 = _現行保留觸發列數()
    執 = json.loads(_執行器檔().read_text(encoding='utf-8'))['逐題（只開發）']
    各守 = collections.Counter()
    for k, ts in 觸.items():
        for g in {t['守門'] for t in ts}:
            各守[g] += 1
    負餘 = sum((1 for k, x in a.items() if k in 開 and '負餘額' in str(x.get('拒因') or '')))
    各守['帳本負餘額'] = 負餘
    嚴剔 = [k for k, e in 執.items() if k in 開 and e.get('寬') == '對' and (e.get('嚴') != '對')]
    守擋 = [k for k, e in 執.items() if k in 開 and any((s.get('status') == '守門擋' for s in (e.get('各') or {}).values()))]
    各守['執行器嚴篩剔掉（寬對→嚴不對）'] = len(嚴剔)
    各守['執行器候選被守門擋'] = len(守擋)
    變 = collections.Counter()
    拒錯, 拒對, 對變 = ([], [], [])
    for k in a:
        if k not in 開 or k not in b:
            continue
        j1, j2 = (a[k]['判'], b[k]['判'])
        變[j1, j2] += 1
        if j1 == '拒' and j2 == '錯':
            拒錯.append(k)
        elif j1 == '拒' and j2 == '對':
            拒對.append(k)
        elif j1 == '對' and j2 != '對':
            對變.append(k)
    分 = {}
    for k in set(拒錯) | set(拒對) | {k for k in 觸 if a.get(k, {}).get('判') == '拒'}:
        分[k] = 判洞(k, R[k]['卡'], 觸.get(k, []), b.get(k, {}).get('值'))
    類計 = collections.Counter((v[1] for v in 分.values()))
    洞計 = collections.Counter((v[0] for v in 分.values()))

    def 一行(k):
        x = b.get(k, {})
        g = '、'.join(sorted({t['守門'] for t in 觸.get(k, [])})) or '（主欄拒因）' + str(a[k].get('拒因') or '')[:30]
        洞, 類, 源 = 分.get(k, ('', '', ''))
        理 = 手判.get(k, (None, None, ''))[2]
        return f"| {k} | {g} | {x.get('值')} | {x.get('標')} | {類} | {洞} | {理 or ('規則' if 源 == '規則' else '')} |"
    L = ['# 守門觸發帳（方言路・只問未知・開發卡）', '', f"產生：`分層\\守門觸發帳.py`（{__import__('time').strftime('%Y-%m-%d %H:%M')}）。每輪逐題解前重跑，看觸發往 0 走。", '「把守門員放開看看，然後回去補」。', '守門全關只是診斷量測，不改任何預設。', f'現行臂濾除的保留題觸發列數：{保觸} 列（同題可有多列）。' if 保觸 is not None else '現行臂濾除的保留題觸發列數：未記錄或摘要無效。', '']
    差 = 指紋差()
    if 差:
        L += [f"**注意：兩臂之間程式改了（{'、'.join(差[:8])}{(' 等' if len(差) > 8 else '')}）。第 2、6 節的「拒→對／拒→錯」可能是新積木救的、不是守門擋的；主欄拒因不是守門的那幾題先用 --只題 現行臂重跑確認，或等沒人提交時整份重跑。**", '']
    elif 差 is None:
        L += ['（這份 .守門帳 沒存程式指紋，不知道兩臂之間程式有沒有變。）', '']
    L += ['## 1. 各守門觸發（題數，同題多積木算一次）', '', '類（12-03 守門改報告，詳見 `守門分類盤點.md`）：a 防 bug 型→只報告／b 選擇規則（關掉改順位，不叫守門）／c 擋真缺口（先修根因）／d 讀英文側（交逐句讀）／e 量測衛生。', '', '| 守門 | 題數 | 類 | 本身 bug |', '|---|---|---|---|']
    L += [f"| {g} | {n} | {分類.get(g, ('?', '?'))[0]} | {分類.get(g, ('?', '?'))[1]} |" for g, n in 各守.most_common()]
    L += ['', '沒量到的：R8I 合後鏈／R9 合段鏈內部守門（預設關或未接線）、R4 問句守門 A/B（本來就關）。', '', '## 2. 守門全關 vs 現行（主欄，開發卡）', '', '| 現行→全關 | 題數 |', '|---|---|']
    L += [f'| {p}→{q} | {n} |' for (p, q), n in sorted(變.items(), key=lambda z: -z[1]) if p != q]
    L += ['', f'守門淨效益：擋下 {len(拒錯)} 題錯答、誤擋 {len(拒對)} 題好答案；另有 {len(對變)} 題現行對、全關後不對（關守門改變了積木順位，這些不是守門的帳）。', '', '## 3. 根因四類（拒→錯＋拒→對＋現行有觸發仍拒）', '', '| 類 | 題數 | 例 |', '|---|---|---|']
    for 類, n in 類計.most_common():
        例 = [k for k, v in 分.items() if v[1] == 類][:2]
        L.append(f"| {類} | {n} | {'、'.join(例)} |")
    L += ['', '## 4. 前 5 個洞（依可救題數）', '', '| 洞 | 類 | 可救題 | 說明 | 例 |', '|---|---|---|---|---|']
    for 洞, n in 洞計.most_common(5):
        例 = next((k for k in 拒錯 + 拒對 if 分.get(k, ('',))[0] == 洞), None) or next((k for k, v in 分.items() if v[0] == 洞))
        L.append(f'| {洞} | {洞類[洞]} | {n} | {洞說明[洞]} | {例} |')
    L += ['', '## 5. 拒→錯（守門原本擋下的錯答＝要回去補的清單）', '', '| 題 | 觸發的守門 | 全關答 | 標答 | 類 | 洞 | 理由 |', '|---|---|---|---|---|---|---|']
    L += [一行(k) for k in 拒錯]
    L += ['', '## 6. 拒→對（守門擋掉的好答案）', '', '| 題 | 觸發的守門 | 全關答 | 標答 | 類 | 洞 | 理由 |', '|---|---|---|---|---|---|---|']
    L += [一行(k) for k in 拒對] or ['（無）']
    L += ['', '## 7. 現行對、全關不對（參考）', ''] + [f"- {k}：全關 {b[k]['判']} 值 {b[k]['值']}（標 {b[k]['標']}）" for k in 對變]
    待 = [k for k, v in 分.items() if v[1] == '待人看']
    L += ['', f'## 8. 待人看（{len(待)} 題，看完寫進 手判 表再重跑）', '', '、'.join(sorted(待)[:60])]
    (HERE / '守門觸發帳.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    版 = json.loads(next(夾.glob('*_守門帳現行.json')).read_text(encoding='utf-8')).get('版') or {}
    (夾 / '摘要.json').write_text(json.dumps({'時間': __import__('time').time(), '版': 版.get('commit'), '拒→錯': sorted(拒錯), '拒→對': sorted(拒對), '對→不對': len(對變), '各守': dict(各守), '指紋差': 差, '保留題觸發列數': 保觸}, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n'.join(L[:60]))
鎖檔 = 夾 / '.執行鎖.json'
鎖殘秒 = 4 * 60 * 60

def _鎖活著(資):
    import time
    try:
        if time.time() - float(資.get('時', 0)) > 鎖殘秒:
            return False
        return bool(Q._安全()._活著(int(資['pid'])))
    except Exception:
        return False

def 取鎖(等分=90):
    import os
    import time
    夾.mkdir(exist_ok=True)
    限 = time.time() + 等分 * 60
    說過 = False
    while True:
        try:
            fd = os.open(str(鎖檔), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                json.dump({'pid': os.getpid(), '時': time.time(), '起': time.strftime('%Y-%m-%d %H:%M:%S')}, f)
            return
        except FileExistsError:
            pass
        try:
            資 = json.loads(鎖檔.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            資 = {}
        if not _鎖活著(資):
            print(f'守門觸發帳：接手殘鎖（{資}）', flush=True)
            try:
                鎖檔.unlink()
            except OSError:
                pass
            continue
        if time.time() > 限:
            raise SystemExit(3)
        if not 說過:
            print(f"守門觸發帳：.守門帳 被 pid {資.get('pid')}（{資.get('起')} 起）占用，等它跑完（最多 {等分} 分）", flush=True)
            說過 = True
        time.sleep(15)

def 放鎖():
    import os
    try:
        if json.loads(鎖檔.read_text(encoding='utf-8')).get('pid') == os.getpid():
            鎖檔.unlink()
    except (OSError, ValueError):
        pass
if __name__ == '__main__':
    取鎖(int(next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--鎖等分=')), 90)))
    try:
        if '--不跑' not in sys.argv:
            跑()
        報()
    finally:
        放鎖()
