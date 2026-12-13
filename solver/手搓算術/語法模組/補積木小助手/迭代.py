# -*- coding: utf-8 -*-
import collections, json, os, re, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path[:0] = [str(MOD), str(MOD / '資訊句')]
層檔 = MOD / '分層'
參檔 = 層檔 / 'result_正版卡全部_方言_照參考算法.json'
只檔 = 層檔 / 'result_正版卡全部_方言_只問未知.json'
SCH = '__internal__/記憶體排程.py'
SCH_MD = '__internal__/記憶體排程.md'
層序 = ['問句改所求', '問句合計', '中間量展開', '骨架組合', '家族合計', '守恆帳本', '名稱對齊', '差額', '帳本反解', '動詞量', '量綱鏈', '全功能']
籠統 = ('解不出', '名稱對齊：沒有可對的', '中間量展開：沒有可展開的', '沒有事件', '不是帳本題', '沒有骨架', '骨架組合：沒有', '問句合計：所求有指定主人', '問句合計：所求不是一個', '問句合計：問句不是合計說法', '問句改所求：問句沒有剩下的說法', '問句改所求：所求不是')

def 量():
    for 旗 in ('--方言 --照參考算法', '--方言 --只問未知', '--只問未知'):
        r = subprocess.run([sys.executable, SCH, '申請', '--who', 'Claude子代理-小助手迭代', '--what', f'量_正版卡全部 {旗}', '--mem', '450', '--min', '3'], capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, PYTHONIOENCODING='utf-8'))
        ID = re.search('M\\d+', r.stdout or '').group(0)
        while True:
            subprocess.run([sys.executable, SCH, '刷新'], capture_output=True)
            if '先別開：' + ID not in Path(SCH_MD).read_text(encoding='utf-8'):
                break
            time.sleep(30)
        p = subprocess.Popen([sys.executable, '-B', '-X', 'utf8', str(層檔 / '量_正版卡全部.py'), *旗.split()], cwd=str(MOD), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run([sys.executable, SCH, '開始', ID, '--pid', str(p.pid)], capture_output=True)
        rc = p.wait()
        subprocess.run([sys.executable, SCH, '結束', ID], capture_output=True)
        if rc:
            raise SystemExit(f'量_正版卡全部 {旗} 失敗 rc={rc}')

def 大類(s):
    s = re.sub('\\d+(\\.\\d+)?', 'N', str(s or ''))
    s = re.sub('[（(][^（）()]*[）)]', '', s)
    return s.strip()[:48]

def 細因(層):
    for 名 in 層序:
        r = 層.get(名)
        if r and (not any((str(r).startswith(g) or g in str(r)[:30] for g in 籠統))):
            return (名, 大類(r))
    return ('全功能', 大類(層.get('全功能', '解不出')))

def 粗骨架(e, T):
    算 = {'add': '加', 'sub': '減', 'mul': '乘', 'div': '除'}
    if isinstance(e, T.呼):
        if e.名 in 算:
            子 = [粗骨架(a, T) for a in e]
            if e.名 in ('add', 'mul'):
                子 = sorted(子)
            return f"{算[e.名]}({','.join(子)})"
        return e.名
    return 'N'

def 保留(來):
    m = re.match('批次(\\d+)_', 來 or '')
    return bool(m) and (int(m.group(1)) == 2 or int(m.group(1)) >= 25)

def 卡們():
    卡夾 = MOD / '正版卡'
    檔 = [卡夾 / '正版卡_共用.jsonl'] + sorted(卡夾.glob('批次*_寫手A.jsonl'))
    R = {}
    for f in 檔:
        for l in f.read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                R.setdefault(x['題號'], (x, f.stem))
    return R

def 分群(前=10):
    from 分層 import 正版卡翻譯 as T, 拆所求 as S, 問句合計 as QS
    A = json.loads(參檔.read_text(encoding='utf-8'))
    B = json.loads(只檔.read_text(encoding='utf-8'))
    if A['輸入清單']['卡'] != B['輸入清單']['卡']:
        print('注意：兩份結果的卡雜湊不同（中間有改卡），差距會混到改卡的題')
    ka = [k for k in A['結果'] if '拆不了' not in k][-1]
    kb = [k for k in B['結果'] if '拆不了' not in k][-1]
    da, db = (A['結果'][ka]['逐題（不含批次2）'], B['結果'][kb]['逐題（不含批次2）'])
    層因 = B.get('各層拒因（不含批次2）', {})
    R = 卡們()
    差, 保 = ([], collections.Counter())
    for t, v in da.items():
        w = db.get(t, {})
        if v['判'] == '對' and w.get('判') in ('拒', '錯'):
            if 保留(R.get(t, (None, ''))[1]):
                保[w['判']] += 1
                continue
            差.append((t, w['判'], w.get('拒因')))
    列 = []
    for t, 判, 終 in 差:
        x = R[t][0]
        原參 = [l for l in x['卡'] if str(l).strip().startswith('參考算法(')]
        try:
            ls, 參行, _ = S.拆卡(list(x['卡']))
        except Exception:
            ls, 參行 = (list(x['卡']), None)
        s = str(原參[-1] if 原參 else 參行 or '').strip()
        骨 = '（沒有參考算法）'
        if s.startswith('參考算法('):
            body = s[len('參考算法('):]
            try:
                骨 = 粗骨架(T._切(body[:body.rfind(')')]), T)
            except Exception:
                骨 = '（參考算法讀不了）'
        層, 因 = 細因(層因.get(t, {}))
        if str(終).startswith('拆不了'):
            層, 因 = ('拆所求', '拆不了')
        問句, 所求主 = ('', '?')
        for l in ls:
            s2 = str(l).strip()
            if s2.startswith('ask('):
                m = re.search('\\"([^\\"]*)\\"', s2)
                問句 = m.group(1) if m else ''
                m2 = re.match('ask\\(\\s*\\w+\\(\\s*([^,()]*)\\s*,', s2)
                所求主 = ('-' if m2 and m2.group(1).strip() in ('-', '') else '指定') if m2 else '式子'
        說類, 說 = QS.問句說法(問句)
        列.append({'題號': t, '判': 判, '骨架': 骨, '停在': 層, '細拒因': 因, '終拒因': 大類(終), '問句說法': f"{說類 or '無'}：{說}" if 說 else 說類 or '無', '所求主人': 所求主})
    群 = collections.Counter(((r['停在'], r['細拒因'], r['骨架']) for r in 列))
    因群 = collections.Counter(((r['停在'], r['細拒因']) for r in 列))
    骨群 = collections.Counter((r['骨架'] for r in 列))
    例 = collections.defaultdict(list)
    for r in 列:
        例[r['停在'], r['細拒因'], r['骨架']].append(r['題號'])
        例[r['停在'], r['細拒因']].append(r['題號'])
        例[r['骨架']].append(r['題號'])
    說群 = collections.Counter(((r['問句說法'].split('：')[0], r['所求主人']) for r in 列))
    out0 = {'問句說法×所求主人': [{'說法類': a, '所求主人': b, '題數': n} for (a, b), n in 說群.most_common()]}
    out = {'日期': time.strftime('%Y-%m-%d %H:%M'), **out0, '差距題（開發）': len(列), '其中答錯': sum((r['判'] == '錯' for r in 列)), '保留集差距（只報總數）': dict(保), '細拒因群': [{'停在': a, '細拒因': b, '題數': n, '例': 例[a, b][:3]} for (a, b), n in 因群.most_common(前)], '骨架群': [{'骨架': k, '題數': n, '例': 例[k][:3]} for k, n in 骨群.most_common(前)], '細拒因＋骨架群': [{'停在': a, '細拒因': b, '骨架': c, '題數': n, '例': 例[a, b, c][:3]} for (a, b, c), n in 群.most_common(前)], '逐題': 列}
    (HERE / '差距群.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    L = [f"# 小助手差距群（{out['日期']}）", '', f"給參考算法對、只給所求拒／錯的開發卡：**{len(列)}** 題（其中答錯 {out['其中答錯']}）；保留集只報總數：{dict(保)}。", '', '## 照細拒因分（停在哪一層＋那層的拒因）', '', '| # | 停在 | 細拒因 | 題數 | 例 |', '|---|---|---|---|---|']
    L += [f"| {i + 1} | {g['停在']} | {g['細拒因']} | {g['題數']} | {'、'.join(g['例'])} |" for i, g in enumerate(out['細拒因群'])]
    L += ['', '## 問句說法有沒有傳進所求（英文問句的說法類 × 拆完後所求的主人）', '', '合計／一般＋主人「-」＝問句在講合起來、所求沒指定主人；反向＝more than／left／each…（所求形狀要另外對）。', '', '| 說法類 | 所求主人 | 題數 |', '|---|---|---|']
    L += [f"| {g['說法類']} | {g['所求主人']} | {g['題數']} |" for g in out['問句說法×所求主人']]
    L += ['', '## 照參考算法骨架分', '', '| # | 骨架 | 題數 | 例 |', '|---|---|---|---|']
    L += [f"| {i + 1} | `{g['骨架']}` | {g['題數']} | {'、'.join(g['例'])} |" for i, g in enumerate(out['骨架群'])]
    L += ['', '## 細拒因＋骨架', '', '| # | 停在 | 細拒因 | 骨架 | 題數 | 例 |', '|---|---|---|---|---|---|']
    L += [f"| {i + 1} | {g['停在']} | {g['細拒因']} | `{g['骨架']}` | {g['題數']} | {'、'.join(g['例'])} |" for i, g in enumerate(out['細拒因＋骨架群'])]
    (HERE / '差距群.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
    print('\n'.join(L[:30]))
    return out
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '量':
        量()
    分群()
