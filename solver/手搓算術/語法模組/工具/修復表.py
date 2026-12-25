# -*- coding: utf-8 -*-
import ast
import collections
import glob
import json
import os
import re
import sys
這 = os.path.dirname(os.path.abspath(__file__))
模 = os.path.dirname(這)
白板 = os.path.normpath(os.path.join(模, '..', '..', '..', '白板'))
帳夾 = os.environ.get('事實表帳夾') or '__internal__/事實表帳'
原因們 = {'只會那一種說法': '修的時候只教了錯題那句；計劃第 5 條（不看錯題也該會的）沒做', '分在好幾處各寫各的': '同一個概念寫了幾份，只改到一份；併成一支', '沒讀懂卻沒說': '零件漏了字又不說沒讀，後面照樣給答案', '舊路接手答錯': '新的不懂就讓給舊路，舊路亂答', '修好了沒併進來': '補丁在等，正式版還是舊的', '做好了沒打開': '開關關著沒人知道，量出來像沒用；報「裝上沒差」以前先看那支有沒有被叫到（修理計劃 44）', '沒放進每次都考的題': '修了、題目沒進對抗尺，壞了沒人知道', '被後來的更新弄壞': '舊題本來對，後來變錯', '搬家漏搬': '舊路會、新零件沒帶過來；搬之前先列舊的會哪幾種，一種一種對', '東西只在一台電腦上': '字典、參數、路徑只有桌機有，換一台就默默當成沒有；載入走 載入.py，拿不到要說'}

def _提交時間(p) -> float:
    import subprocess
    try:
        o = subprocess.run(['git', '-C', 模, 'show', '-s', '--format=%ct', os.path.basename(p)[5:-6]], capture_output=True, text=True, timeout=20, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).stdout.strip()
        return float(o)
    except (ValueError, OSError, subprocess.SubprocessError):
        return os.path.getmtime(p)

def 讀帳(p) -> dict:
    出 = {}
    for l in open(p, encoding='utf-8'):
        try:
            x = json.loads(l)
        except ValueError:
            continue
        if '對抗' in x.get('尺', ''):
            f = x.get('事實表') or {}
            新 = (f.get('判') or '未驗', f.get('答'))
            出[x['號']] = 新 if 出.get(x['號'], 新) == 新 else ('未驗', None)
    return 出

def 最近判(帳們=None, 時間=_提交時間, 幾題=0) -> tuple:
    全 = sorted(glob.glob(os.path.join(帳夾, 'head_*.jsonl')), key=os.path.getmtime)[-20:] if 帳們 is None else 帳們
    for p in sorted(全, key=時間, reverse=True):
        判 = 讀帳(p)
        if 判 and len(判) >= 幾題 * 0.8:
            return (判, os.path.basename(p))
    return ({}, '')

def 歸(標答, 有) -> str:
    if 有 is None:
        return '沒量'
    判, 答 = 有
    容 = str(標答).split('&')
    if 判 in ('對', '錯'):
        return 判
    if 判 == '答':
        return '對' if str(答) in 容 else '錯'
    return '未驗' if 判 != '拒' else '該拒也拒' if '拒' in 容 else '不答'

def 類們(題們, 判) -> list:
    組 = collections.OrderedDict()
    for x in 題們:
        組.setdefault(x['題號'].rsplit('-', 1)[0], []).append(x)
    出 = []
    for 名, xs in 組.items():
        計 = collections.Counter((歸(x['標答'], 判.get(x['題號'])) for x in xs))
        出.append({'類': 名, '題': len(xs), '計': 計, '誰': str(xs[0].get('來源', ''))[:46], '例': f"{xs[0]['題目'][:110]} → {xs[0]['標答']}"})
    return 出

def 能力們() -> list:
    出 = []
    for p in sorted(glob.glob(os.path.join(模, '概念', '*.py'))):
        名 = os.path.basename(p)[:-3]
        if 名.startswith(('測試_', '試算_', '__')):
            continue
        try:
            說 = ast.get_docstring(ast.parse(open(p, encoding='utf-8').read())) or ''
        except SyntaxError:
            說 = '（讀不了）'
        出.append((名, 說.strip().split('\n')[0][:110]))
    return 出

def 復發() -> list:
    return [json.loads(l) for l in open(os.path.join(這, '復發紀錄.jsonl'), encoding='utf-8') if l.strip()]

def 寫() -> None:
    題們 = [json.loads(l) for l in open(os.path.join(模, '分層', '對抗尺_1218.jsonl'), encoding='utf-8') if l.strip()]
    判, 帳 = 最近判(幾題=len(題們))
    類 = 類們(題們, 判)
    復 = 復發()
    格 = lambda s: str(s).replace('|', '／').replace('\n', ' ')
    行 = ['# 修復與能力表（程式寫的，不要手改：工具/修復表.py）', '', '有錯題先查這裡：①「復發」有沒有同一種 ②「修過的類」有沒有這一類。找不到用 工具/修過又出現.py 比。', '', f'## 一、復發（人確認過，{len(復)} 筆）', '', '| 日期 | 哪一類 | 錯題 | 答／該 | 為什麼又錯 | 怎麼避免 |', '|---|---|---|---|---|---|']
    行 += [f"| {x['日期']} | {格(x['類'])} | {格(x['錯題'])} | {格(x['答'])}／{格(x['該'])} | {格(x['原因'])} | {格(x['怎麼避免'])} |" for x in 復]
    數 = collections.Counter((y for x in 復 for y in x['原因'].split('、')))
    行 += ['', '原因合計：' + '；'.join((f'{k} {n} 次' for k, n in 數.most_common())), '', f"## 二、修過的類（{len(類)} 類、{len(題們)} 題；成績只看最新一份全尺帳 {帳 or '沒有'}，不是現在重跑；那一份沒有的題寫沒量，不拿舊版補）", '', '現在還會錯的排前面，再來是還不會答的。', '', '| 類 | 題 | 對 | 錯 | 不答 | 該拒也拒 | 沒量 | 未驗 | 誰、哪天 | 例 |', '|---|---|---|---|---|---|---|---|---|---|']
    for x in sorted(類, key=lambda x: (-x['計']['錯'], -x['計']['不答'] / x['題'])):
        c = x['計']
        行.append(f"| {x['類']} | {x['題']} | {c['對']} | {c['錯']} | {c['不答']} | {c['該拒也拒']} | {c['沒量']} | {c['未驗']} | {格(x['誰'])} | {格(x['例'])} |")
    能 = 能力們()
    行 += ['', f'## 三、新學的能力（概念/，{len(能)} 支）', '', '| 哪一支 | 會什麼 |', '|---|---|', *(f'| {a} | {格(b)} |' for a, b in 能), '']
    with open(os.path.join(白板, '修復與能力表.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(行))
    合 = sum((x['計'] for x in 類), collections.Counter())
    print('類', len(類), '合計', dict(合), '有錯的類', [x['類'] for x in 類 if x['計']['錯']], '一題都不會的類', sum((1 for x in 類 if x['計']['不答'] and (not x['計']['對']))), '復發', len(復))

def _自測() -> int:
    題 = [{'題號': 'a-1', '題目': 'x', '標答': '3'}, {'題號': 'a-2', '題目': 'y', '標答': '拒'}, {'題號': 'a-3', '題目': 'z', '標答': '5'}, {'題號': 'b-1', '題目': 'w', '標答': '1'}]
    r = 類們(題, {'a-1': ('對', '3'), 'a-2': ('拒', None), 'a-3': ('拒', None)})
    import tempfile
    夾 = tempfile.mkdtemp()

    def 帳(名, 列):
        with open(os.path.join(夾, 名), 'w', encoding='utf-8', newline='\n') as f:
            f.writelines((json.dumps({'號': 號, '尺': '對抗尺', **({'事實表': {'判': 判, '答': 答}} if 判 else {})}, ensure_ascii=False) + '\n' for 號, 判, 答 in 列))
        return os.path.join(夾, 名)
    舊, 新, 衝 = (帳('head_a.jsonl', [('s-1', '對', '4'), ('s-2', '對', '5')]), 帳('head_b.jsonl', [('s-1', '錯', '7')]), 帳('head_c.jsonl', [('s-1', '錯', '7'), ('s-1', '對', '4'), ('s-2', None, None)]))
    時 = lambda p: 'abc'.index(os.path.basename(p)[5])
    表 = (('拒', ('答', '7'), '錯'), ('拒', ('拒', None), '該拒也拒'), ('拒', ('例外', None), '未驗'), ('拒', None, '沒量'), ('7&拒', ('答', '7'), '對'), ('7&拒', ('答', '9'), '錯'), ('7&拒', ('拒', None), '該拒也拒'), ('7', ('答', '7'), '對'), ('7', ('例外', None), '未驗'), ('7', ('拒', None), '不答'), ('7', ('對', '7'), '對'), ('7', ('錯', '9'), '錯'))
    帳驗 = [('只用最新一版，舊版不補', 最近判([舊, 新], 時) == ({'s-1': ('錯', '7')}, 'head_b.jsonl')), ('沒跑完的往前找', 最近判([舊, 新], 時, 2)[1] == 'head_a.jsonl'), ('同題號兩種結果、缺欄＝未驗', 讀帳(衝) == {'s-1': ('未驗', None), 's-2': ('未驗', None)}), *((f'標答 {標}、{有} → {該}', 歸(標, 有) == 該) for 標, 有, 該 in 表)]
    壞 = 0
    for 名, 好 in (*帳驗, ('分兩類', [x['類'] for x in r] == ['a', 'b']), ('該拒跟不會分開', r[0]['計'] == {'對': 1, '該拒也拒': 1, '不答': 1}), ('沒量要說沒量', r[1]['計'] == {'沒量': 1}), ('復發的原因都在表上', all((y in 原因們 for x in 復發() for y in x['原因'].split('、'))))):
        壞 += not 好
        print('過' if 好 else '★敗', 名)
    print('敗', 壞)
    return 壞
if __name__ == '__main__':
    sys.exit(_自測()) if '--自測' in sys.argv else 寫()
