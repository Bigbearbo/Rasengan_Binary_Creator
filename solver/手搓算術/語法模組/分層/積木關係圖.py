# -*- coding: utf-8 -*-
import ast
import json
import re
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
略 = ('測試', '比_', '量_')
刻意不合 = [('拒（例外類別）×12', '轉換層、中間量展開、兩層組式、問句合計、問句差多、問句改所求、問句每份、多步換算、帳本反解、方程反推、比例鏈…', '內容都是空類別，但各層只接自己的拒；合成一個類別，別層丟的拒會被提早接住，答案會變（帳本群 11-30 已驗）。'), ('單數() ×3', '兩層組式（逐字拆）、常識工具（多 ses→s、整串一次）、詞形（查詞典，查不到才用小規則）', '三種結果不同（例：buses、glasses、多字詞），換成同一個會改到換算與比對。'), ('錢字詞表 ×8', '量綱鏈.錢名、動詞量.錢單位（少 cash）、問句共用.錢字_改所求／錢族_差多、動詞概念收表.錢詞、對應_一錢帳._錢字、方言._錢字（含中文「錢」）、拆所求.錢字（正則，含動詞）', '每份收的字不同（有的含 price／cost 這類動詞名詞、有的含 euro），各自配合自己的判斷；合了會改到觸發。'), ('起／今 時間詞', '方言._起詞/_今詞、正規句._起詞/_今詞、轉換層._起別名/_末別名、守恆帳本._末別名', '收的字不同（方言把 total、remaining 也當期末），合了會改到讀卡。'), ('空（空格記號）', "說.空＝(—, -, '', None)（方言、說正規句 已 import 它）；轉換層.空＝(—, -)", "轉換層刻意不把 '' 和 None 當空。"), ('時間單位', '圈.時間鏈（有順序的 list）、量綱鏈.基本時間單位（set）', '內容一樣但一個要順序（大小包含）、一個只查有沒有；先不合。'), ('守恆層／對應_守恆 vs 帳本群', '守恆層、對應_守恆 vs 帳、守恆帳本、帳本反解、方程反推', '11-29 概念層架構（查概念庫的方式不同），帳本群是逐行帳；不是同一個功能。'), ('三種帳鍵', '守恆帳本（一行事實）、帳本反解（帶值格位置的一行）、方程反推（一本帳）', '粒度不同，不是同一個功能。'), ('方程反推把 x 當未知', '方程反推', '另外兩個帳本檔不會；合了會讓 x 變未知。'), ('產出層、行程層 vs 量綱鏈', '產出層、行程層（底層世界的方程概念）vs 量綱鏈（單位鏈搜尋）', '兩套互不呼叫；行走是產出的特例，合了要改概念登記。'), ('解推算分數 vs 解推算', '多步換算.解推算分數（自己用分數算）vs 量綱鏈.解推算（交程式腦、中間值非整數就拒）', '用途不同。'), ('多步換算的單複數小表 vs 詞形.單數', '多步換算', '換成 詞形.單數 的話 kilometers 這類複數也會進換算，結果會變。'), ('差額._量們 vs 量綱鏈.量們', '差額、量綱鏈', '差群範圍，兩份收的事實不同（差額要分邊）。')]

def _檔們():
    return sorted((p for p in HERE.glob('*.py') if not p.name.startswith(略) and p.name != '__init__.py'))

def _import們(樹, 自己):
    內 = {p.stem for p in HERE.glob('*.py')}
    out = []

    def 記(名, 位):
        if 名 in 內 and 名 != 自己:
            out.append((名, 位))

    def 走(n, 頂):
        for c in ast.iter_child_nodes(n):
            位 = '頂' if 頂 else '晚'
            if isinstance(c, ast.ImportFrom):
                m = c.module or ''
                if c.level >= 1 and (not m):
                    for a in c.names:
                        記(a.name, 位)
                elif c.level >= 1:
                    記(m.split('.')[0], 位)
                elif m == '分層':
                    for a in c.names:
                        記(a.name, 位)
                elif m.startswith('分層.'):
                    記(m.split('.')[1], 位)
            elif isinstance(c, ast.Import):
                for a in c.names:
                    if a.name.startswith('分層.'):
                        記(a.name.split('.')[1], 位)
            走(c, 頂 and (not isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))))
    走(樹, True)
    return sorted(set(out))

def 產生():
    圖, 被 = ({}, defaultdict(set))
    本體註 = []
    for p in _檔們():
        src = p.read_text(encoding='utf-8')
        try:
            樹 = ast.parse(src)
        except SyntaxError:
            continue
        imps = _import們(樹, p.stem)
        圖[p.stem] = imps
        for m, 位 in imps:
            被[m].add(p.stem)
        for i, line in enumerate(src.splitlines(), 1):
            if '#361 整理' in line and '本體' in line:
                本體註.append((p.stem, i, line.split('#', 1)[1].strip()[:110]))
    表 = json.loads((HERE / '積木登記表.json').read_text(encoding='utf-8'))
    族 = defaultdict(list)
    for 種 in ('主鏈積木', '殼內概念層'):
        for b in 表.get(種) or []:
            if isinstance(b, dict):
                族[b.get('概念族') or '（未分族）'].append((b.get('名'), b.get('檔'), 種))
    L = ['# 積木關係圖（自動產生，別手改）', '', '產生：`python -B -X utf8 -m 分層.積木關係圖`（在 語法模組\\ 底下）。資料：積木登記表.json＋程式語法樹＋程式註解。', '整理紀錄：問句群 f4766c42、部分群 a70140ca、差群 ef60ad70、帳本群／率群 cd2097d7、整理R2（12-01）。', '', '## ① 概念族：每族有哪些積木、在哪個檔', '']
    for k in sorted(族, key=lambda x: (-len(族[x]), x)):
        L.append(f'- **{k}**：' + '、'.join((f'{n}（{f}）' for n, f, _ in 族[k])))
    L += ['', '## ① 本體：共用的東西放在哪（程式註解裡寫「本體」的行）', '']
    for f, i, t in 本體註:
        L.append(f'- `{f}.py:{i}` {t}')
    L += ['', '## ② 誰 import 誰（只列 分層 內；「晚」＝函式裡才 import）', '', '| 模組 | import 了 | 被誰 import |', '|---|---|---|']
    for m in sorted(圖):
        a = '、'.join((f"{x}{('' if 位 == '頂' else '(晚)')}" for x, 位 in 圖[m])) or '—'
        b = '、'.join(sorted(被.get(m, ()))) or '—'
        L.append(f'| {m} | {a} | {b} |')
    hub = sorted(被.items(), key=lambda kv: -len(kv[1]))[:8]
    L += ['', '被 import 最多（底座）：' + '、'.join((f'{m}（{len(s)}）' for m, s in hub)), '', '## ③ 刻意不合（合了會改答案或不是同一個功能）', '', '| 項目 | 在哪 | 為什麼留著 |', '|---|---|---|']
    for a, b, c in 刻意不合:
        L.append(f'| {a} | {b} | {c} |')
    (HERE / '積木關係圖.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    return (len(圖), len(本體註))
if __name__ == '__main__':
    n, m = 產生()
    print(f'已寫 積木關係圖.md：{n} 個模組、{m} 條本體註解')
