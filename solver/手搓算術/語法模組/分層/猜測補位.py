# -*- coding: utf-8 -*-
import re
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
螺旋宣告 = {'名': '猜測補位', '檔': '分層\\猜測補位.py', '階': 2, '吃': ['擁有', '速率', '式加', '式乘'], '禁': ['移轉', '購買', '賣出'], '寫': ['擁有', '速率'], '來源洞': ['train-46'], '前綴': '猜測·上位詞合計', '開關': '--不要猜測補位', '算': ['子物相加（式子，交主鏈算）'], '守': ['所求(主,物)卡上完全沒有帳', '同主人同頻率標籤同單位子物 ≥2', 'WordNet 明確不屬於＋結構線索不支持才否決'], '入口': '量_正版卡全部（卡改寫段 兩單位合併 之後）／猜測補位.載入', '註': '解不出報錯線；答案標推測；試過的假設與失敗原因寫進 診斷'}
開 = '--不要猜測補位' not in _sys.argv
_時間字 = ('second', 'minute', 'hour', 'day', 'week', 'month', 'year')
_大時間 = ('day', 'week', 'month', 'year')
_事件謂 = {'change', 'give', 'buy', 'sell', 'spend', 'lose', 'eat', 'take', 'steal', 'pay', 'earn', 'use', 'bring', 'donate', 'rest', 'transport', 'fill', 'miss', 'price', 'cost', 'remove', 'add', 'gain', 'receive', 'find', 'break', 'pick', 'drink', 'share'}
_度量字 = set(_時間字) | {'foot', 'feet', 'inch', 'yard', 'mile', 'meter', 'centimeter', 'kilometer', 'pound', 'ounce', 'kilogram', 'gram', 'gallon', 'quart', 'pint', 'liter', 'dollar', 'cent', 'usd', 'page', 'calorie'}

def _讀(lines):
    行 = []
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = EQ._切(raw[:k])
        except Exception:
            return None
        行.append((raw, t if isinstance(t, EQ.呼) else None, raw[k:]))
    return 行

def _字(x):
    return EQ._格(x) if not isinstance(x, EQ.呼) else None

def _含(t, 主, 物):
    if isinstance(t, EQ.呼):
        if len(t) >= 2 and (not isinstance(t[0], EQ.呼)) and (not isinstance(t[1], EQ.呼)) and (_字(t[0]) == 主) and (_字(t[1]) == 物):
            return True
        return any((_含(a, 主, 物) for a in t))
    return False

def _詞幹(s):
    return s.split()[-1] if s.split() else s

def _原句動詞們(尾):
    m = re.search('"(.+)"', 尾 or '')
    if not m:
        return set()
    try:
        from 語形 import 還原 as _還
        出 = set()
        for r in _還.還原(m.group(1)):
            if r.get('詞性') == 'v' or any((x.get('詞性') == 'v' for x in r.get('兩可', []))):
                出.add(str(r.get('原形', '')).lower())
        return 出
    except Exception:
        return set()

def _修(s):
    w = s.split()
    return ' '.join(w[:-1])

def _wn可(a, b):
    try:
        from 分層 import 圈
        return 圈.是子集(a, b)
    except Exception:
        return None

def _明確不屬於(sub修, U修):
    try:
        from 分層 import 圈
        if not U修 or not sub修 or (not 圈.類別們(U修)):
            return False
        if 圈.是子集(sub修, U修):
            return False
        return bool(圈.類別們(sub修)) or 圈._查(sub修) is not None
    except Exception:
        return False

def _替(t, 表, 深=0):
    if not isinstance(t, EQ.呼):
        return t
    if len(t) == 4 and all((not isinstance(a, EQ.呼) for a in t)):
        key = (t.名, _字(t[0]), _字(t[1]), _字(t[3]))
        if str(t[2]).strip() in ('?', '？') and key in 表 and (深 < 3):
            return _替(表[key], 表, 深 + 1)
    return EQ.呼(t.名, [_替(a, 表, 深) for a in t])

def _改謂(t, 新):
    if isinstance(t, EQ.呼):
        名 = 新 if t.名 in ('have', 'rate') and len(t) == 4 else t.名
        return EQ.呼(名, [_改謂(a, 新) for a in t])
    return t

def 補位(lines):
    行 = _讀(lines)
    if not 行:
        return None
    asks = [t for _, t, _ in 行 if t is not None and t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1 or (not isinstance(asks[0][0], EQ.呼)) or (len(asks[0][0]) != 4):
        return None
    q = asks[0][0]
    if any((isinstance(a, EQ.呼) for a in q)) or str(q[2]).strip() not in ('?', '？') or q.名 not in ('have', 'rate'):
        return None
    O, U, 問標 = (EQ._格(q[0]), EQ._格(q[1]), EQ._格(q[3]))
    if not re.fullmatch("[a-z][a-z' .-]*", O) or U in _時間字 or U in ('-', '—', ''):
        return None
    for _, t, _ in 行:
        if t is not None and t.名 not in ('ask', '參考算法') and _含(t, O, U):
            return None
    候 = []
    for i, (raw, t, 尾) in enumerate(行):
        if t is None or t.名 not in ('have', 'rate') or len(t) != 4 or isinstance(t[0], EQ.呼) or isinstance(t[1], EQ.呼) or isinstance(t[3], EQ.呼):
            continue
        if EQ._格(t[0]) != O or str(t[2]).strip() in ('?', '？'):
            continue
        物, 標 = (EQ._格(t[1]), EQ._格(t[3]))
        if 物 == U or 物 in _時間字 or 物 in ('-', '—', ''):
            continue
        候.append((i, t, 物, 標))
    if len(候) < 2:
        return None
    事 = sorted({t.名 for _, t, _ in 行 if t is not None and t.名 in _事件謂})
    if 事:
        return ('診斷', 'H1 上位詞合計：卡上有事件行（' + '、'.join(事) + '），子物數量會變，加總不等於所求 → 不補')
    if len({(x[2], x[3]) for x in 候}) < len(候):
        return ('診斷', 'H1 上位詞合計：同一個子物同一標籤寫了兩行（分不出是同一份還是兩份）→ 不補')
    試 = []
    組 = {}
    for i, t, 物, 標 in 候:
        同位 = _詞幹(物) == _詞幹(U) and _修(物) != '' and (_修(U) != '') and (_詞幹(U) in _度量字)
        wn = _wn可(物, U) or (_wn可(_修(物), _修(U)) if _修(物) and _修(U) else None)
        動 = _詞幹(物) == _詞幹(U) and _修(物) != '' and (_修(U) != '') and (_修(物) != _修(U)) and (_修(U) in _原句動詞們(行[i][2]))
        if 動:
            依 = f'動詞加總：原句動詞「{_修(U)}」用在「{_修(物)}」，同主人／同單位（{_詞幹(U)}）／同頻率（{標}）'
        elif wn:
            依 = 'WordNet：' + str(wn)
        elif 同位:
            依 = '結構：同主人／同單位字尾（' + _詞幹(U) + '）／同頻率標籤（' + 標 + '）'
        else:
            試.append(f'{物}：非同單位、WordNet 不認為是 {U} 的下位 → 不收')
            continue
        if _明確不屬於(_修(物), _修(U)) and (not wn):
            試.append(f'{物}：WordNet 明確不屬於 {U}，結構線索不支持 → 否決')
            continue
        組.setdefault(標, []).append((i, t, 物, 依))
    成 = {k: v for k, v in 組.items() if len(v) >= 2}
    if not 成:
        return ('診斷', 'H1 上位詞合計：' + (';'.join(試) if 試 else f'同主人同標籤的子物不到 2 個（候選 {[x[2] for x in 候]}）'))
    標, 子 = (標們 := sorted(成.items(), key=lambda kv: (kv[0] != 問標, min((x[0] for x in kv[1])))))[0]
    換量 = [t for _, t, _ in 行 if t is not None and t.名 == 'rate' and (len(t) == 4) and (EQ._格(t[0]) == O) and (EQ._格(t[1]) == 標)]
    轉率 = 標 in _大時間 and (bool(換量) or 問標 in _大時間)
    if not 轉率 and 標 != 問標 and (not {標, 問標} <= {'-', '—', ''}):
        return ('診斷', f'H1 上位詞合計：子物的標籤「{標}」和所求標籤「{問標}」不同，又不是可換量綱的時間率（時點不同不能直接加）→ 不補')
    表 = {}
    for i, t, 物, 依 in 子:
        if isinstance(t[2], EQ.呼):
            表[t.名, O, 物, 標] = t[2]
    謂 = 'rate' if 轉率 else 子[0][1].名
    引們 = [EQ.呼(t.名, [t[0], t[1], '?', t[3]]) for _, t, _, _ in 子]
    加 = EQ.呼('add', [_替(a, 表) for a in 引們])
    新行 = EQ.呼(謂, [q[0], q[1], _改謂(加, 'rate') if 轉率 else 加, 標])
    子號 = {i for i, *_ in 子}
    out = []
    内嵌 = {i for i, t, 物, 依 in 子 if isinstance(t[2], EQ.呼) and (not any((u is not None and u.名 not in ('ask', '參考算法') and (j not in 子號) and _含(u, O, 物) for j, (_, u, _) in enumerate(行))))}
    for i, (raw, t, 尾) in enumerate(行):
        if i in 内嵌:
            continue
        if i in 子號 and 轉率:
            out.append(EQ._印(_改謂(t, 'rate')) + 尾)
        elif i in 子號:
            out.append(raw)
        elif t is not None and t.名 == 'ask':
            out.append(raw)
        else:
            out.append(raw)
    首 = min(子號)
    尾首 = 行[首][2]
    位 = next((k for k, l in enumerate(out) if l.lstrip().startswith('ask(')), len(out))
    out.insert(位, EQ._印(新行) + 尾首)
    說 = f"{O}：{U} 沒有帳 → 子物 {'＋'.join((x[2] for x in 子))} 相加（" + '；'.join((f'{x[2]}←{x[3]}' for x in 子)) + '）' + ('；頻率 ' + 標 + ' 讀成率' if 轉率 else '')
    return (out, 說)

def 載入(R, 是保留):
    out = {}
    診斷表.clear()
    if not 開:
        return out
    for k, x in R.items():
        if 是保留(k):
            continue
        try:
            r = 補位([str(l) for l in x['卡']])
        except Exception:
            r = None
        if not r:
            continue
        if r[0] == '診斷':
            診斷表[k] = r[1]
        else:
            out[k] = (r[0], r[1])
    return out
診斷表 = {}
