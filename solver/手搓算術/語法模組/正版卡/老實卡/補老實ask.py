# -*- coding: utf-8 -*-
import sys, os, re, json, time, random, collections
from pathlib import Path
sys.dont_write_bytecode = True
夾 = Path(__file__).resolve().parent
G = 夾.parent.parent
sys.path[:0] = [str(夾), str(G), str(G / '資訊句')]
import 產老實卡 as H
候選檔 = 夾 / '補老實ask_候選.jsonl'
待審檔 = 夾 / '補老實ask_待審.jsonl'
記帳檔 = 夾 / '補老實ask_記帳.jsonl'
時字 = {'-', 'start', 'end', 'now', 'before', 'after', 'initially'}
算子字 = re.compile('\\b(add|sub|mul|div|ceil|floor|round|max|min|neg)\\(')
提示 = 'You turn a math word problem\'s QUESTION into one target line. Do NOT compute anything and do NOT write a formula.\nWrite exactly one line, either\n  ask(have(OWNER, ITEM, ?, TIME))      -- "how many / how much ITEM does OWNER have (at TIME)"\n  ask(rate(OWNER, ITEM, ?, PER))       -- "how many ITEM per PER"\n  ask(differ(A, B, ITEM, ?))           -- "how many more / fewer ITEM does A have than B" (A, B are owners or time words)\nUse only words from the word lists below (copy them exactly). Use - for OWNER if the question names nobody or a group/total,\nand - for TIME if no time point is meant. Money is usd.\nExamples:\n  Question: "How many pages does James write a year?"  owners: james, letter  items: page, letter, friend, week, year  times: -\n  Answer: ask(have(james, page, ?, year))\n  Question: "How much money does Penny have left?"  owners: penny  items: usd, bubblegum  times: start, end\n  Answer: ask(have(penny, usd, ?, end))\n\nQuestion: "{問}"\nowners: {主}\nitems: {物}\ntimes: {時}\nAnswer:'

def 字們(卡):
    主, 物, 時 = (set(), set(), set())
    for l in 卡:
        s = l.strip()
        if s.startswith(('ask(', '參考算法(')):
            continue
        頭 = re.split('[\\"#]', s, 1)[0]
        呼們 = []
        while (m := re.search('\\b([a-z_]+)\\(([^()]*)\\)', 頭)):
            呼們.append((m.group(1), m.group(2)))
            頭 = 頭[:m.start()] + '＠' + 頭[m.end():]
        for 名, 內 in 呼們:
            a = [x.strip() for x in 內.replace('[', '').replace(']', '').split(',')]
            a = [x if '＠' not in x else '' for x in a]
            if 名 in ('count', 'mul', 'add', 'sub', 'div'):
                if 名 == 'count':
                    物.update(a)
                continue
            if len(a) >= 2:
                主.add(a[0])
                物.add(a[1])
            if len(a) >= 4:
                (物 if 名 == 'rate' else 時).add(a[3])
    淨 = lambda s: {x for x in s if x and (not re.fullmatch('[-\\d./%$?]+', x))}
    return (淨(主), 淨(物), 淨(時) | 時字)

def 單(w):
    w = (w or '').strip().lower()
    return w[:-1] if w.endswith('s') and (not w.endswith('ss')) else w

def 驗(行, 卡):
    d = re.fullmatch('\\s*ask\\(differ\\(([^(),]+),\\s*([^(),]+),\\s*([^(),]+),\\s*\\?\\s*\\)\\)\\s*\\.?\\s*', 行 or '')
    if d:
        甲, 乙, 物 = (x.strip() for x in d.groups())
        主們, 物們, 時們 = 字們(卡)
        全 = {單(x) for x in 主們 | 物們 | 時們}
        問 = ' '.join(re.findall('\\"([^\\"]*)\\"', next((l for l in 卡 if l.lstrip().startswith('ask(')), ''))).lower()
        字全 = 全 | {w for x in 主們 | 時們 for w in x.lower().split()}
        for x in (甲, 乙):
            if 單(x) not in 字全 or not re.search(f'\\b{re.escape(x.lower())}\\b', 問):
                return (False, f'差的兩邊 {x} 不在卡上或問句裡')
        if 單(物) not in 全 and 物 != 'usd':
            return (False, f'物 {物} 不在卡上')
        return (True, f'differ({甲}, {乙}, {物}, ?)')
    m = re.fullmatch('\\s*ask\\((have|rate)\\(([^(),]+),\\s*([^(),]+),\\s*\\?\\s*,\\s*([^(),]+)\\)\\)\\s*\\.?\\s*', 行 or '')
    if not m:
        return (False, '格式不對（要 ask(have|rate(主, 物, ?, 時))）')
    謂, 主, 物, 時 = (m.group(1), *(x.strip() for x in m.group(2, 3, 4)))
    主們, 物們, 時們 = 字們(卡)
    全 = {單(x) for x in 主們 | 物們}
    if 主 != '-' and 單(主) not in 全:
        return (False, f'主人 {主} 不在卡上')
    if 單(物) not in 全 and 物 != 'usd':
        return (False, f'物 {物} 不在卡上')
    if 謂 == 'rate' and 單(時) not in 全:
        return (False, f'每 {時} 不在卡上')
    if 謂 == 'have' and 單(時) not in {單(t) for t in 時們} and (not re.fullmatch('t\\d+', 時)):
        return (False, f'時點 {時} 不合法')
    return (True, f'{謂}({主}, {物}, ?, {時})')

def 換上(卡, q):
    新卡 = H._造(卡, q, [])
    if not 新卡:
        return (None, '原卡沒有 ask 行或已有參考算法行')
    try:
        _, _, 狀 = H._前(新卡)
    except Exception as e:
        return (None, f'前處理例外 {type(e).__name__}')
    return (新卡, '') if 狀 == '已是求什麼' else (None, f'前處理判 {狀}')

def 主():
    sys.path.insert(0, '__internal__/團隊系統')
    誰 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--who=')), None)
    if not 誰:
        raise SystemExit('要帶 --who=身分（記憶體排程）')
    from 排程守門 import 守門
    守門(誰, '補老實ask（免費模型讀問句＋程式驗）', mb=300, 分=10)
    乾 = '--乾跑' in sys.argv
    服務 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--服務=')), 'nvidia,groq').split(',')
    只題 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--只題=')), None)
    sys.path[:0] = ['__internal__/ai-call', '__internal__/三方討論']
    import 隱私篩
    import 免費AI池 as pool
    sys.path.insert(0, str(G))
    import 取題
    清單 = json.loads(H.清單檔.read_text(encoding='utf-8'))['題']
    if (題單 := next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--題單=')), None)):
        清單 = [{'題號': k} for k in json.loads(Path(題單).read_text(encoding='utf-8'))]
    R = H.讀算式卡()
    計 = collections.Counter()
    候, 待 = ([], [])
    for e in 清單:
        k = e['題號']
        if 只題 and k not in 只題.split(',') or 取題.是保留(k) or k not in R:
            continue
        卡 = R[k][0]
        a = next((l for l in 卡 if l.lstrip().startswith('ask(')), '')
        q = re.search('\\"([^\\"]+)\\"', a)
        if not q:
            待.append({'題號': k, '因': 'ask 行沒有英文問句'})
            計['沒問句'] += 1
            continue
        主們, 物們, 時們 = 字們(卡)
        p = 提示.format(問=q.group(1), 主=', '.join(sorted(主們)) or '-', 物=', '.join(sorted(物們)) or '-', 時=', '.join(sorted(時們)))
        ok, p2, why = 隱私篩.check(p)
        if not ok:
            待.append({'題號': k, '因': f'隱私篩不送：{why}'})
            計['隱私篩'] += 1
            continue
        if 乾:
            print(p2)
            return
        回, 用 = (None, None)
        for s in 服務:
            try:
                回 = pool.ask(s, p2, max_tokens=400, no_think=True)
                用 = s
                if 回 and 'ask(' in 回:
                    break
            except Exception as ex:
                計[f'錯:{s}'] += 1
                time.sleep(2)
        time.sleep(random.uniform(3.0, 6.0))
        行 = next((l.strip() for l in (回 or '').splitlines() if l.strip().startswith('ask(')), (回 or '').strip()[:200])
        with open(記帳檔, 'a', encoding='utf-8') as f:
            f.write(json.dumps({'時間': time.strftime('%Y-%m-%d %H:%M:%S'), '題號': k, '服務': 用, '回': (回 or '')[:300]}, ensure_ascii=False) + '\n')
        過, 因 = 驗(行, 卡)
        新卡 = None
        if 過:
            新卡, 因2 = 換上(卡, 因)
            if not 新卡:
                過, 因 = (False, 因2)
        if 過:
            候.append({'題號': k, '代號': H.代號['老實'], '來源': R[k][1], '算式卡雜湊': H.雜湊(卡), '老實狀': '模型補', '服務': 用, 'ask': 因, '卡': 新卡})
            計['驗過'] += 1
        else:
            待.append({'題號': k, '服務': 用, '模型回': 行, '因': 因})
            計['待審'] += 1
    做過 = {r['題號'] for r in 候 + 待}
    檔們 = ((候選檔, 候), (待審檔, 待))
    if 題單:
        尾 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--標=')), Path(題單).stem)
        檔們 = ((夾 / f'補老實ask_候選_{尾}.jsonl', 候), (夾 / f'補老實ask_待審_{尾}.jsonl', 待))
    for 檔, rows in 檔們:
        舊 = [json.loads(l) for l in 檔.read_text(encoding='utf-8').splitlines() if l.strip()] if 檔.exists() and (只題 or 題單) else []
        rows = [r for r in 舊 if r['題號'] not in 做過] + rows
        檔.write_text(''.join((json.dumps(r, ensure_ascii=False) + '\n' for r in rows)), encoding='utf-8')
    print(dict(計), f'候選 {len(候)} → {候選檔.name}；待審 {len(待)} → {待審檔.name}')
if __name__ == '__main__':
    主()
