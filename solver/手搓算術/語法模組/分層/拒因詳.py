# -*- coding: utf-8 -*-
import re
import sys as _sys
螺旋宣告 = {'名': '拒因詳', '檔': '分層\\拒因詳.py', '階': 1, '吃': ['擁有', '速率', '問題'], '禁': [], '寫': [], '來源洞': ['train-46'], '前綴': '拒因·詳', '開關': '--不要拒因詳', '算': [], '守': ['只改拒因文字，不改答案'], '入口': '量_正版卡全部 逐題輸出／拒因詳.詳', '註': '解不出報錯線；籠統拒因換成 卡在／沒用到／缺 三段'}
開 = '--不要拒因詳' not in _sys.argv
_客套 = ('不適用', '沒有可對的', '沒有可展開的', '沒有事件', '不是帳本題', '沒有骨架', '不是「只有擁有', '所求句沒有差的字', '原句沒說到', '問句沒有剩下的說法', '沒有同一格寫兩次', '沒有同主同物多時點', '所求不是一本帳', '沒有剛好一行', '沒有比例', '沒有 equation', '段不到兩個', '分攤句不是剛好一句', '所求標籤不是合計', '問句形狀不是', '問句不是', '問的不是', '所求不是錢', '沒有剛好')
_近 = ('歧義', '有數的事實沒用到', '比例不在', '有量用不到', '單位鏈不出所求', '有事實沒用到', '出處守門', '沒有這個帳', '未讀', '頂替', '有未讀行', '有未讀句', '對不上', '用不到', '有算式行', '讀不懂', '拒：', '守門', '沒有這個時點', '推算行解不出')
_常見謂 = {'have', 'rate', 'ask', '參考算法', 'price', 'pay', 'give', 'buy', 'sell', 'spend', 'earn', 'lose', 'eat', 'take', 'steal', 'change', 'rest', 'cost', 'hire', 'equal', 'compare', 'divide', 'split', 'share', 'count', 'total', 'make', 'gain', 'add', 'use', 'find'}
_停 = {'a', 'an', 'the', 'of', '-', '—', '', '?', '？', 'x'}
_時 = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year'}

def _行們(卡):
    出 = []
    for l in 卡:
        s = str(l).strip()
        m = re.match('([A-Za-z_]+)\\((.*)\\)\\s*\\.?(?:\\s*\\".*)?(?:\\s*#.*)?$', s)
        if not m:
            continue
        參, 深, 當 = ([], 0, '')
        for ch in m.group(2):
            if ch == '(':
                深 += 1
            elif ch == ')':
                深 -= 1
            if ch == ',' and 深 == 0:
                參.append(當.strip())
                當 = ''
            else:
                當 += ch
        參.append(當.strip())
        出.append((m.group(1), 參, s))
    return 出

def _字們(s):
    return {w for w in re.findall('[a-z]+', str(s).lower()) if w not in _停 and w not in ('have', 'rate', 'mul', 'add', 'sub', 'div', 'ask')}

def 沒連到(卡):
    行 = _行們(卡)
    問 = [x for x in 行 if x[0] == 'ask']
    事 = [x for x in 行 if x[0] not in ('ask', '參考算法')]
    if not 問:
        return ([], set())
    連 = set().union(*[_字們(' '.join(p)) for _, p, _ in 問]) - _時
    用 = set()
    動 = True
    while 動:
        動 = False
        for i, (_, p, s) in enumerate(事):
            if i in 用:
                continue
            z = _字們(' '.join(p)) - _時
            if z & 連 or not z:
                用.add(i)
                連 |= z
                動 = True
    return ([事[i][2][:90] for i in range(len(事)) if i not in 用], _字們(' '.join(問[0][1])))

def _挑層(層因們, 嚴因):
    項 = [(n, str(w)) for n, w in (層因們 or {}).items() if w]
    for key in _近:
        for n, w in 項:
            首 = w.split('｜')[0]
            if key in 首 and (not any((c in 首 for c in _客套))):
                return (n, w)
    if 嚴因 and (not any((c in 嚴因 for c in _客套))):
        return ('全功能（嚴）', 嚴因)
    for n, w in 項:
        if not any((c in w for c in _客套)):
            return (n, w)
    return 項[0] if 項 else ('全功能', 嚴因 or '（無）')

def _缺(理由, 卡, 所求字, 子物們):
    w = 理由
    m = re.search('沒有這個帳[：:](.+?)／(.+)', w)
    if m:
        if 子物們:
            return ('缺連結', f"所求「{m.group(2).strip()}」卡上沒有帳，但同主人有 {'、'.join(子物們)}：補「所求＝這些子物相加（動詞加總／上位詞合計）」的連結（猜測補位 H0／H1 沒補上的原因見診斷）")
        return ('缺連結', f'所求「{m.group(2).strip()}」（主 {m.group(1).strip()}）卡上沒有帳：補一行把它接到卡上某個帳（同物異名／單位換算／代稱），或確認問句讀對了所求')
    m = re.search('歧義（(\\d+) 個值）', w)
    if m:
        return ('缺資訊（缺判斷依據）', f'鏈算得出但有 {m.group(1)} 種合法算法、答案不同：缺「用哪一個」的依據——比較句的方向（taller／shorter 是屬性函數 tall 的大小比較）、單位換算的方向（have(foot, inch, 12) 要除還是乘）、或哪個量是所求的同物；補一塊「屬性比較＋單位方向」積木，或在卡上把所求單位寫成與換算行同向')
    if '有數的事實沒用到（子集比例）' in w or '比例不在' in w:
        return ('缺積木', '卡上有子集比例行（subset(…, 40, percent)）沒被用：補「子集百分比的補集」——問的是另一份（adult＝非 juvenile）時用 (1−比例)，再配合已知那份反推總數；猜測補位 H2（補集；用 WordNet 反義 juvenile／adult 支持，標推測）還沒做，train-1009 是它的來源洞')
    if '有量用不到' in w:
        return ('缺連結', '鏈只用到部分量，其餘量沒連進去：補一行把沒用到的量接上鏈（常識換算 have(大, 小, k, -)、倍數、或同物異名），或確認那行是干擾數')
    if '單位鏈不出所求' in w or '單位對不上' in w or '所求時間單位對不上' in w:
        return ('缺連結', '所求單位和卡上單位之間少一段換算：補 have(大單位, 小單位, k, -)（常識換算）或讓所求改問卡上有的單位')
    if '有事實沒用到' in w:
        return ('缺積木或多餘事實', '答案算得出但有一行事實沒進式子：確認那行是干擾數（放行名單）還是缺一塊吃它的積木')
    if '頂替' in w:
        return ('缺連結', '所求的標籤（時點／月份）卡上沒有同名的量：補一行把卡上的標籤接到所求標籤（換量綱行 rate／時點對照）')
    if '未讀' in w or '出處守門' in w or '讀不懂' in w:
        return ('缺讀題', '有句子沒讀成螺旋語：看那句，補讀題規則（英文拆接／方言卡）或換說法')
    if '問題不是剛好一個' in w:
        return ('缺讀題', '沒有讀出剛好一個所求：問句沒讀成 ask 行（或讀出多個）')
    if '有算式行' in w:
        return ('缺積木', '卡上有「值是式子」的行，這條鏈不吃：補一塊吃式子行的積木，或先把式子展開成數（中間量展開）')
    if '解不出' in w or '資料不足' in w:
        return ('缺資訊', '所求不能由事實定出（欠定）：看哪個量沒有數也沒有式子能算它；補那個量的來源行，或確認題目靠常識／前句主詞補它')
    return ('缺積木', '沒有一塊積木接得住這個形狀：把這題的 所求＋事實行 形狀登記成新積木的來源洞')

def 詳(卡行, 層因們, 原拒因, 嚴因=None):
    if not 開:
        return 原拒因
    卡 = list(卡行 or [])
    層, 理 = _挑層(層因們, 嚴因)
    理短 = 理.split('｜')[0][:140]
    沒用, 所字 = 沒連到(卡)
    行 = _行們(卡)
    問 = [x for x in 行 if x[0] == 'ask']
    子物 = []
    if 問:
        內 = _行們([問[0][1][0]]) if 問[0][1] else []
        主 = 內[0][1][0].strip().lower() if 內 and 內[0][1] else ''
        物 = 內[0][1][1].strip().lower() if 內 and len(內[0][1]) > 1 else ''
        for n, p, s in 行:
            if n in ('have', 'rate') and len(p) == 4 and (p[0].strip().lower() == 主) and (p[1].strip().lower() not in _時) and (p[2] not in ('?', '？')) and (p[1].strip().lower() != 物):
                子物.append(p[1].strip().lower())
    子物 = sorted(set(子物))[:5]
    型, 議 = _缺(理, 卡, 所字, 子物 if len(子物) >= 2 else [])
    用 = '沒連到所求的事實行：' + ('；'.join(沒用[:4]) if 沒用 else '（全部事實行的名字都連得到所求；問題在算不出，不在漏讀）')
    m = re.search('用 (\\d+)／(\\d+) 個', 理)
    if m:
        用 += f'；鏈只用 {m.group(1)}／{m.group(2)} 個量（另 {int(m.group(2)) - int(m.group(1))} 個沒進鏈，看事實行的數）'
    少見 = sorted({n for n, _, _ in 行 if n not in _常見謂})
    if 少見:
        議 += f"；另外卡上有少見謂詞 {'、'.join(少見[:4])}（沒有積木專吃它，多半是真正缺的積木，先查它）"
    return f'{原拒因}｜卡在：{層}：{理短}｜沒用到：{用}｜缺：{型}：{議}'
