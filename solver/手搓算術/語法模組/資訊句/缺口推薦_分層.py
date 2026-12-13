# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import json
import os
import re
import sys
import tempfile
import zipfile
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
GM = HERE.parent
sys.path[:0] = [str(GM), str(HERE)]
import 解析 as J
import 範圍守門
import 缺口推薦v2 as G2
from 分層 import 閱讀測驗 as T, 轉換層 as C, 底層
ZIP = GM.parent.parent.parent / '視窗AI(APP)用' / '20261128_給視窗GPT_世界引擎輸入包_資訊句_校正版.zip'
OUT = GM / '讀題統合v2_視窗Claude' / '分層缺口推薦_20261129.json'
WHO = 'Claude子代理-拒因接缺口'
來源標記 = '分層拒因'
紀 = {'失': [], '收尾': None, '解': False}
_事實, _收尾, _解詳 = (C.轉.事實, C.轉.收尾, 底層.世界.解詳)

def _包事實(self, s):
    try:
        return _事實(self, s)
    except Exception as e:
        紀['失'].append((s, str(e)))
        raise

def _包收尾(self):
    紀['收尾'] = self.延後[0] if self.延後 else None
    return _收尾(self)

def _包解詳(self, 目標):
    紀['解'] = True
    return _解詳(self, 目標)
C.轉.事實, C.轉.收尾, 底層.世界.解詳 = (_包事實, _包收尾, _包解詳)
概念類 = ('轉換層未涵蓋', '式子不支援')
說法類 = ('沒有這個帳', '沒有這個率', '沒有這個時點', '沒有這個單價', '沒有這筆成本', '沒有這段時間', '接不出這個量', '部分的帳不明', '沒有整體的帳', '時點未綁定', '比例份的基準不明', '同帳兩個起始', '有事實沒用到', '有率沒用到', '解不出', '同一個整體有兩句', '部分整體的部分重複')
常識類 = ('換算表沒有', '主體帶量詞')
卡壞類 = ('問題不是剛好一個', '不是數字', '格式例外', '參數個數不對', '擁有 時點不明', '變化量未知', '移轉量未知', '式子裡有未知或空')
守門類 = ('矛盾', '非整數答案', '答案為負', '所求時間單位對不上', '出處守門', '率沒有乘上量', '分母')
星期 = ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'today', 'yesterday', 'tomorrow')
時間詞 = ('second', 'minute', 'hour', 'day', 'week', 'month', 'year', 'decade', 'weekend', 'birthday', 'night', 'morning')
說法白話 = {'沒有這個帳': '這一行參照的帳（誰的什麼）前面沒有句子建起來：缺一個把這說法接到既有帳的對應（指代／同義物名）', '沒有這個率': '這一行要用的「每…多少」前面沒有句子給：缺一個率的說法（或常識率）', '沒有這個時點': '這一行參照的時點前面沒有：缺時點說法（時態／序數日）', '沒有這個單價': '要用的單價沒有句子給：缺單價說法的對應', '沒有這筆成本': '要用的成本沒有句子給：缺成本說法的對應', '沒有這段時間': '要用的時間長度沒有句子給：缺時段說法的對應', '接不出這個量': '翻譯層找不到（或找到多條）路接出這個量', '部分的帳不明': '部分整體的「部分」對不到帳：缺部分名↔帳名的對應', '沒有整體的帳': '部分整體的「整體」前面沒有帳', '時點未綁定': '帳有帶時點的變動，但所求／擁有沒綁時點：缺時點說法', '比例份的基準不明': '比例份（half of…）不知道是哪個帳的幾分之幾', '同帳兩個起始': '同一個帳出現兩個起始值：缺時態（哪個先哪個後）的說法', '有事實沒用到': '這句讀成的事實和所求接不上：缺「這句怎麼接到所求」的說法（或它是多給的資訊）', '有率沒用到': '給了率但沒乘上時間／數量：缺率怎麼用的說法', '解不出': '每句都讀進去了但所求解不出（欠定）：還缺一條連結', '同一個整體有兩句': '同一個整體被兩句部分整體描述', '部分整體的部分重複': '部分整體的部分重複或不到兩個'}

def 頭(why):
    return re.split('[：:（(]', why, 1)[0].strip()

def 分類(why, s=None):
    h = 頭(why)
    c = C.概(s) if isinstance(s, dict) else None
    在 = f"（在{('所求' if c == '問題' else (c or '?') + '句')}）"
    if c == '問題':
        q = (s.get('參數') or [None])[0]
        在 = f"（所求＝{(C.概(q) if isinstance(q, dict) else '?')}）"
    帳 = [x.strip().lower() for x in why.split('：', 1)[-1].split('／')] if '：' in why else []
    if h.startswith(('沒有這個帳', '時點未綁定')) and 帳 and (帳[0] in 星期 or 帳[0] in 時間詞 or re.match('(last|next|this) ', 帳[0])):
        return ('說法', f'說法:時點寫成主體（On Monday…）', f'卡把時點（{帳[0]}）寫在主體欄：缺「On <星期>／last week」這類時點說法 → 時點欄（：動詞時態決定先後）')
    if h.startswith('同帳兩個起始') and len(帳) == 2:
        u = 帳[1]
        if u in ('mile', 'miles', 'kilometer', 'meter', 'km', 'foot', 'feet', 'yard'):
            return ('說法', '說法:同帳兩個起始（距離寫成擁有）', '兩段不同的距離都寫成 have(某人, mile)：缺「N miles away／a ride of N miles」→ 行程概念（距離屬於路段，不是擁有）')
        if u in 時間詞 or u.rstrip('s') in 時間詞:
            return ('說法', '說法:同帳兩個起始（時段寫成擁有）', '兩段不同的時間都寫成 have(某人, hour)：缺時段說法 → 時段概念')
        return ('說法', f'說法:同帳兩個起始{在}', 說法白話['同帳兩個起始'] + f'（物＝{u}）')
    if h in 概念類:
        x = why.split('：', 1)[-1].strip()
        return ('概念', f'概念:{x}', f'分層還沒有「{x}」這個概念的層／式子（{h}）')
    if h.startswith('換算表沒有'):
        x = why.split('：', 1)[-1].strip()
        return ('常識', f'常識:換算 {x}', f'單位換算 {x} 知識庫／換算表沒有')
    if h.startswith('主體帶量詞'):
        m = re.search('\\b(dozens?|pairs?|couple)\\b', why, re.I)
        return ('常識', f"常識:量詞 {(m.group(1).lower().rstrip('s') if m else '?')}", '主體名帶量詞（dozen／pair）沒換成數')
    for k in 說法類:
        if h.startswith(k):
            if k == '沒有這個率':
                p = why.split('：', 1)[-1].split('／')
                if len(p) == 2 and p[1].strip().lower() in 時間詞:
                    return ('常識', f'常識:時間率（每 {p[1].strip()} 幾次）{在}', f'「{p[0].strip()} 每 {p[1].strip()}」的次數題面沒寫：多半是常識（一年一次生日…）')
            if k == '有事實沒用到':
                m = re.search('有事實沒用到：(\\S+?)（', why)
                return ('說法', f"說法:有事實沒用到（{(m.group(1) if m else '?')}句）", 說法白話[k])
            return ('說法', f'說法:{k}{在}', 說法白話[k])
    for k in 卡壞類:
        if h.startswith(k):
            return ('讀題', f'卡寫壞:{k}', '卡本身寫壞（不是補資料庫的事；重讀／骨架由程式搭）')
    for k in 守門類:
        if h.startswith(k):
            return ('守門', f'守門:{k}', '守門擋下（多半讀錯，不是補資料庫的事）')
    return ('其他', f'其他:{G2._w(h, 24)}', why[:80])

def 未讀分類(reason, src):
    層, sig = G2._unread_sig(reason, src)
    if '隱含數' in sig:
        return ('常識', sig.replace('讀題:', '常識:'), '原句的數是詞（dozen／week／twice）隱含的：缺詞→數的常識')
    if 'LLM 寫 unread' in sig:
        return ('說法', sig.replace('讀題:LLM 寫 unread', '說法:讀卡人寫不出'), '讀卡的人找不到概念寫這句：缺這種說法的句型（說法→概念）')
    if '格式' in sig:
        return ('說法', sig.replace('讀題:格式', '說法:卡格式不在允許清單'), '卡上用了解析不收的寫法：缺這個寫法（或是讀卡寫壞）')
    return ('讀題', sig, '未讀句（多半是卡的出處／數字問題，不是補資料庫的事）')

def 行表(lines):
    out, objs = ({}, [])
    for ln in lines:
        try:
            xs = J.parse([ln])
        except Exception:
            continue
        for x in xs:
            out[len(objs)] = ln
            objs.append(x)
    return (objs, out)

def 找行(s, objs, 原行, lines):
    if s is None:
        return ''
    for i, x in enumerate(objs):
        if x is s:
            return 原行[i]
    n = s.get('句號')
    for i, x in enumerate(objs):
        if x.get('句號') == n and C.概(x) == C.概(s) and (str(x.get('參數')) == str(s.get('參數'))):
            return 原行[i]
    return next((ln for ln in lines if n is not None and ln.rstrip().endswith(f'#{n}')), '')

def 跑(d):
    lines = (d.get('reads', {}).get('A') or {}).get('lines') or []
    sents = d.get('sentences') or []
    G2.CTX['sents'] = sents
    rec = {'來源': 來源標記, '題號': d['id'], 'final': 'refused', '值': None, '讀': [], '讀法': 'A', '資訊句': lines[:40]}
    if not lines:
        rec.update(拒答類='讀題', 拒答原因='沒有卡', 簽名=[_sig('讀題', '卡寫壞:沒有卡', None, '', '讀法 A 沒有卡', '')])
        return rec
    try:
        objs, 原行 = 行表(lines)
        ps = J.parse(lines)
    except Exception as e:
        rec.update(拒答類='讀題', 拒答原因=f'解析例外：{type(e).__name__}', 簽名=[_sig('讀題', '卡寫壞:解析例外', None, '', f'解析例外：{type(e).__name__}', '')])
        return rec
    紀['失'].clear()
    紀['收尾'] = None
    紀['解'] = False
    r = T.算(ps)
    if r['status'] == 'ok':
        rec.update(final='ok', 值=r['value'])
        return rec
    why = str(r.get('reason') or '')
    rec.update(拒答類=頭(why), 拒答原因=why[:300])
    原 = lambda n: sents[n - 1] if isinstance(n, int) and 0 < n <= len(sents) else ''
    S = []
    if 頭(why) == '有未讀句':
        for x in ps:
            if C.概(x) == '未讀':
                理 = str((x.get('參數') or ['', ''])[-1])
                n = x.get('句號')
                k, sig, 缺 = 未讀分類(理, 原(n) or x.get('原文') or '')
                S.append(_sig(k, sig, n, 原(n) or x.get('原文') or '', f'{缺}｜{理[:120]}', 找行(x, objs, 原行, lines)))
    else:
        s = next((x for x, w in 紀['失'] if w == why), None)
        if s is None and 紀['收尾'] is not None and (not 紀['解']):
            s = 紀['收尾']
        m = re.search('第 (\\d+) 句', why)
        if s is None and m:
            n = int(m.group(1))
            m2 = re.search('有事實沒用到：(\\S+?)（', why)
            同句 = [x for x in ps if x.get('句號') == n and C.概(x) != '問題']
            s = next((x for x in 同句 if m2 and C.概(x) == m2.group(1)), 同句[0] if 同句 else None)
        if s is None and (not 紀['解'] or why.startswith('解不出')) and (頭(why) not in ('問題不是剛好一個',)) and (not why.startswith(('有未讀句', '所求時間單位'))):
            s = next((x for x in ps if C.概(x) == '問題'), None)
        k, sig, 缺 = 分類(why, s)
        n = s.get('句號') if s else None
        本 = lambda ln: ln.split(' "')[0].strip()
        卡 = 找行(s, objs, 原行, lines)
        if 頭(why).startswith('同帳兩個起始') and 卡 and (sum((本(x) == 本(卡) for x in lines)) > 1):
            k, sig, 缺 = ('讀題', '卡寫壞:同一行寫兩次', '卡把同一行抄了兩次，殼當成同帳兩個起始（請 Fable：殼先去掉完全相同的行）')
        if 頭(why).startswith('沒有這個帳') and '時點寫成主體' not in sig and re.search('share\\(\\s*(now|start)', 卡):
            k, sig, 缺 = ('說法', '說法:比例份的基準沒有帳（X% of …／half of …）', '「付 60%／扣 10%／一半」的基準（價錢×數量、收入×天數）沒有建成帳：缺「百分比 of <算出來的量>」的說法，基準要由程式先算出帳')
        if why.startswith('解不出') and s is not None and (C.概(s) == '問題') and any((re.match('have\\([^,]+,[^,]+,\\s*\\?\\s*,\\s*start\\)', 本(x)) for x in lines)):
            k, sig, 缺 = ('常識', '常識:起始量沒寫（卡寫 have(…, ?, start)）', '卡把沒提到的起始量寫成 ?：題目只講增減時起始多半是 0（或該刪掉這行）——要定一條常識規則，或請讀卡別寫這行')
        if why.startswith('解不出') and s is not None and (C.概(s) == '問題') and (k == '說法'):
            q = (s.get('參數') or [None])[0]
            物 = str(q['參數'][1]).lower() if isinstance(q, dict) and C.概(q) == '擁有' and (len(q.get('參數', [])) > 1) else ''
            if 物 and any((re.search('\\(\\s*[^,]+,\\s*[^,]+ ' + re.escape(物) + 's?\\s*,', x.lower()) for x in lines)):
                k, sig, 缺 = ('說法', '說法:類別加總（形容詞＋物名 → 上位物）', f'所求問「{物}」總數，卡上只有「<形容詞> {物}」各帳：缺「形容詞＋名詞 屬於 名詞」的說法（：pet 就是名詞跟形容詞的文法）')
        S.append(_sig(k, sig, n, 原(n), f'{缺}｜拒因原文：{why[:120]}', 找行(s, objs, 原行, lines)))
        if k == '說法':
            for x, w in 紀['失']:
                if w != why and 頭(w) in 概念類:
                    k2, sig2, 缺2 = 分類(w, x)
                    n2 = x.get('句號')
                    S.append(_sig(k2, sig2, n2, 原(n2), f'{缺2}｜這行被當名詞略過，之後才拒：{why[:80]}', 找行(x, objs, 原行, lines)))
    if not S:
        S = [_sig('其他', '其他:沒有簽名', None, '', why, '')]
    rec['簽名'] = list({x['簽名']: x for x in S}.values())
    return rec

def _sig(要補, sig, n, 原文, 缺, 卡行):
    return {'簽名': f'{來源標記}:{sig}', '層': 要補, '句號': n, '原文': 原文[:240], '缺什麼': 缺[:240], '卡行': 卡行[:300]}

def main():
    a = sys.argv[1:]
    z = Path(a[0]) if a and (not a[0].startswith('--')) else ZIP
    前 = int(a[a.index('--前') + 1]) if '--前' in a else 0
    P = [json.loads(l) for l in zipfile.ZipFile(z).open('problems.jsonl')]
    擋 = [d['id'] for d in P if not 範圍守門.可用(d['id'], d['question']) or not str(d['id']).startswith('train-')]
    P = [d for d in P if d['id'] not in set(擋)]
    if 前:
        P = P[:前]
    題 = collections.OrderedDict()
    for d in P:
        rec = 跑(d)
        題[f"{來源標記}|{d['id']}"] = rec
    snap = {'作者': WHO, '程式腦': '分層（' + C.__file__ + '）', '來源': [來源標記], '題數': len(題), '說明': '輸入包讀法 A 的卡交分層 閱讀測驗.算（全功能寬＋層守門）；拒因轉成 缺口推薦v2 的簽名。不含答案。', '題': 題}
    with tempfile.TemporaryDirectory() as tmp:
        G2.HERE = Path(tmp)
        sp = Path(tmp) / '快照.json'
        sp.write_text(json.dumps(snap, ensure_ascii=False), encoding='utf-8')
        _, rank = G2.build_list(sp, top_md=0)
    for e in rank:
        e['來源'] = 來源標記
        e['要補'] = e['層']
        keys = [x['鍵'] for x in e['題']]
        e['題號'] = [題[k]['題號'] for k in keys]
        e['例題號'] = ([題[k]['題號'] for k in keys if any((x['鍵'] == k and x['只差這一個'] for x in e['題']))] + e['題號'])[:3]
        e['例題號'] = list(dict.fromkeys(e['例題號']))[:3]
        for x in e['例']:
            s = next((y for y in 題[x['鍵']]['簽名'] if y['簽名'] == e['簽名']))
            x['卡行'] = s['卡行']
        del e['題']
    補庫 = [e for e in rank if e['要補'] in ('概念', '說法', '常識')]
    for i, e in enumerate(補庫, 1):
        e['補庫名次'] = i
    c = collections.Counter((r['final'] for r in 題.values()))
    層計 = collections.Counter()
    for r in 題.values():
        if r['final'] != 'ok':
            for s in r['簽名']:
                層計[s['層']] += 1
    doc = {'作者': WHO, '日期': '2026-11-29', '來源': 來源標記, '分層版': C.__file__, '輸入': f'{z.name} problems.jsonl 讀法 A', '範圍守門擋掉': len(擋), '題數': len(題), '結果': dict(c), '簽名次數_依要補': dict(層計), '排序說明': '沿用 缺口推薦v2.build_list：先看「只差這一個」（該題只有這一個簽名），再看總題數。分層遇到第一個拒因就停，所以「只差這一個」是樂觀估計：補上後可能露出下一個拒因。', '補庫排行': 補庫, '不是補庫的': [e for e in rank if e['要補'] not in ('概念', '說法', '常識')], '每題': {r['題號']: {k: r[k] for k in ('final', '值', '拒答原因', '簽名') if k in r} for r in 題.values()}}
    補充檔 = OUT.with_name('分層缺口推薦_補充.json')
    if 補充檔.exists():
        try:
            補 = json.loads(補充檔.read_text(encoding='utf-8'))
            補 = 補.get('補庫排行', []) if isinstance(補, dict) else 補
            doc['補充_不排名'] = 補
        except Exception as ex:
            doc['補充_不排名'] = [{'錯誤': f'補充檔讀不進來：{ex}'}]
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{len(題)} 題（範圍守門擋 {len(擋)}）：{dict(c)}；簽名依要補 {dict(層計)} → {OUT}')
    for e in 補庫[:25]:
        print(f"{e['補庫名次']:>3} {e['要補']} 救{e['只差這一個']:>4} 總{e['題數']:>4} {e['簽名']}  例 {e['例題號']}")
    return doc
if __name__ == '__main__':
    main()
