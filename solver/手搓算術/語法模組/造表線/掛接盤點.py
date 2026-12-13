# -*- coding: utf-8 -*-
import os, re, json, ast, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
階段 = [('0 詞層（詞形／詞性／數字詞）', '詞形|詞性|數詞|數字詞|構詞|^還原\\.py|名詞|概念詞|動向|人名', '詞形|詞性|原形|lemma|WordNet|spaCy'), ('1 還原層（句面改寫：只換說法不算數）', '省略還原|倒裝|句面正規|不動帳|相對量|問合計|放入正規|拆接|落地|正規', '還原|改寫|正規化|倒裝|省略|句面'), ('2 子句／句子成分', '子句|句子成分|拆量|句構', '子句|切句|成分'), ('3a 幹·存量與移轉（事件）', '事件框架|事實表移轉|移轉|位置帳|流水', '移轉|得失|事件框架|位置'), ('3b 幹·比較／倍數', '倍數表|比較|關係列', '比較|倍數|more than|twice'), ('3c 幹·換算／每份（乘除）', '繼承量綱|換算|單位|分裝|餘數', '每份|換算|單位|餘數|平分|分裝'), ('3d 幹·率／時間', '時間帳|時點|時刻|率|速率', '每小時|速率|時間|時點|rate'), ('3e 幹·交易／價錢', '價目|交易|折扣|找零', '價|折扣|找零|買|賣|錢'), ('3f 幹·分數／百分（部分佔整體）', '分數|百分', '分數|百分|percent'), ('3g 幹·方程／未知數', '方程|數的關係|反推|目標', '方程|未知|反推'), ('4 問句（所求）', '問|所求|答案規格', '問句|所求|How many'), ('5 守門（只把答改拒）', '守|守恆|核對|驗', '守門|改拒|守恆|核對'), ('6 整題樣板（一個檔一批句型）', '英文樣板|英文讀解_A1|句型卡|樣板', '樣板|句型'), ('7 入口／合併／候選', '引擎|三線|候選|雙解|思考迴圈\\.py|英文讀解\\.py', '入口|合併|候選')]
已掛 = {'英文讀解_省略還原.py': '造表線\\省略還原.補物 直接呼叫它（v73）', '數詞.py': '造表線各檔共用（v53）', '概念詞.py': '造表線 動向／方向 查它', '因果模擬.py': '樹的執行器', '三線_造表線.py': '樹的常駐工人（引擎、三線共用）', '造表線接主答.py': '引擎 → 樹（v74）', '英文讀解.py': '造表線\\入口.py 的主線檔位；_lem／_動類 給樹查詞形和方向'}
try:
    sys.path.insert(0, HERE)
    import 掛接
    for 名, 模, 函, 類, 預設 in 掛接.還原枝:
        舊 = 已掛.get(模 + '.py', '')
        已掛[模 + '.py'] = (舊 + '；' if 舊 else '') + f"還原幹·{名}（{函}；{('預設開' if 預設 else '掛著、預設關')}）"
except Exception:
    pass
出 = []
for f in sorted(os.listdir(M)):
    if not f.endswith('.py'):
        continue
    p = os.path.join(M, f)
    try:
        src = open(p, encoding='utf-8').read()
    except Exception:
        continue
    if not re.search('英文|English|[A-Za-z]{4,} [a-z]{3,} \\d|How many', src[:6000]) and (not re.search('英文|事件框架|思考迴圈|句|詞|事實表|三線|守|樣板|數的關係|答案規格', f)):
        continue
    try:
        說 = (ast.get_docstring(ast.parse(src)) or '').strip().split('\n')[0][:160]
    except Exception:
        說 = ''
    if not 說:
        m = re.search('^#\\s*(.+)$', src, re.M)
        說 = (m.group(1) if m else '')[:160]
    類 = next((名 for 名, 檔式, _ in 階段 if re.search(檔式, f)), None) or next((名 for 名, _, 說式 in 階段 if re.search(說式, 說)), '9 未分類')
    if re.match('英文樣板|英文讀解_A1', f):
        類 = '6 整題樣板（一個檔一批句型）'
    出.append({'檔': f, '行': src.count('\n') + 1, '函式': len(re.findall('^def ', src, re.M)), '階段': 類, '說明': 說, '掛': 已掛.get(f, '')})
json.dump(出, open(os.path.join(HERE, '掛接表.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
組 = collections.defaultdict(list)
for d in 出:
    組[d['階段']].append(d)
L = ['摘要：主線處理英文的程式檔照樹的階段分類（自動粗分，視窗Claude 2026-12-10；`掛接盤點.py` 產生，逐檔校正寫在 掛接表_校正.md）。', '', f"共 {len(出)} 個檔、{sum((d['行'] for d in 出)):,} 行。已掛到樹上的 {sum((1 for d in 出 if d['掛']))} 個（其中預設在用的 {sum((1 for d in 出 if d['掛'] and '掛著、預設關' not in d['掛'].split('；')[-1] or '預設開' in d['掛']))} 個）。", '', '| 樹的階段 | 檔數 | 行數 | 已掛 |', '|---|---|---|---|']
for k in sorted(組):
    L.append(f"| {k} | {len(組[k])} | {sum((d['行'] for d in 組[k])):,} | {sum((1 for d in 組[k] if d['掛']))} |")
for k in sorted(組):
    L += ['', f'## {k}', '', '| 檔 | 行 | 說明（檔頭第一行） | 掛在樹的哪裡 |', '|---|---|---|---|']
    for d in sorted(組[k], key=lambda d: -d['行']):
        L.append(f"| `{d['檔']}` | {d['行']:,} | {d['說明'].replace('|', '｜')} | {d['掛'] or '還沒'} |")
open(os.path.join(HERE, '掛接表.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L[:24]))
