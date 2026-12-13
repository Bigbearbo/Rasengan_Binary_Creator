# -*- coding: utf-8 -*-
import re
from 分層 import 問句合計 as QS
形狀要運算 = {'差多': '減', '差少': '減', '缺': '減', '平均': '除', '每': '除'}
_群體 = QS.群體主人 | {'—', 'group', 'family', 'class', 'team'}

def 問句原文(卡行):
    for s in 卡行 or []:
        t = str(s).strip()
        if t.startswith('ask('):
            m = re.search('"([^"]+)"', t)
            return m.group(1) if m else ''
    return ''
_ask單 = re.compile('^ask\\(\\s*have\\(\\s*([^,()]+?)\\s*,\\s*([^,()]+?)\\s*,\\s*[?？]\\s*(?:,\\s*[^()]*)?\\)\\s*\\)')

def 單一主人所求(卡行):
    行 = [str(s).strip() for s in 卡行 or [] if str(s).strip().startswith('ask(')]
    if len(行) != 1:
        return None
    m = _ask單.match(行[0])
    if not m:
        return None
    主, 物 = (m.group(1).strip().lower(), m.group(2).strip().lower())
    if 主 in _群體 or not re.fullmatch("[a-z][a-z' .-]*", 主):
        return None
    return (主, 物)

def _式字(r):
    式 = r.get('式')
    if isinstance(式, dict):
        return {'減'} if 式.get('扣') else set()
    if isinstance(式, list):
        return {'除', '乘'}
    return set(str(式 or '').split())

def 守門A(卡行, r):
    標 = set(QS.問句形狀(問句原文(卡行)))
    要 = {形狀要運算[n] for n in 標 if n in 形狀要運算}
    if not 要 or 單一主人所求(卡行) is None:
        return None
    if not 標 & {'差多', '差少'} and 要 <= _式字(r):
        return None
    名 = '、'.join(sorted((n for n in 標 if n in 形狀要運算)))
    return f"問句守門A：問句是「{名}」，所求卻只是單一主人的 have，式子裡也沒有對應的{'／'.join(sorted(要))}"

def _同字(a, b):
    a, b = (a.rstrip('s'), b.rstrip('s'))
    return a == b or a.endswith(' ' + b) or b.endswith(' ' + a)

def 守門B(卡行, r):
    沒用 = r.get('沒用行') or []
    求 = 單一主人所求(卡行)
    if not 沒用 or 求 is None:
        return None
    主, 物 = 求
    for 句, 字 in 沒用:
        字 = [w for w in 字 if isinstance(w, str)]
        有主 = any((w == 主 or re.search(f'(?:^|\\s){re.escape(主)}(?:\\s|$)', w) for w in 字))
        if not 有主 and 標籤同主開:
            有主 = any((w.startswith(主 + '｜') for w in 字))
        if 有主 and any((_同字(w, 物) for w in 字)):
            return f'問句守門B：第 {句} 句是 {主} 的 {物}，和所求同主同物卻沒用到'
    return None
守門C種類 = {'子集比例'}
import sys as _sys
子集比例行開 = '--不要A1二一子集比例行' not in _sys.argv
標籤同主開 = '--不要A1二三標籤同主' not in _sys.argv

def 守門C(卡行, r):
    for 種, 鍵, 句 in r.get('沒用備忘') or []:
        if str(種) in 守門C種類:
            return f'問句守門C：第 {句} 句記了「{種}」（{鍵}）卻到最後沒用到'
    if 子集比例行開:
        for 句, 字 in r.get('沒用行') or []:
            字 = [w for w in 字 if isinstance(w, str)]
            if any((re.match('subset[ ·]', w) for w in 字)) and any((re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', w) for w in 字)):
                return f"問句守門C：第 {句} 句是子集比例行（{'／'.join(字)[:40]}）卻到最後沒用到"
    if 標籤同主開:
        求 = 單一主人所求(卡行)
        if 求 is not None:
            主, 物 = 求
            for 句, 字 in r.get('沒用行') or []:
                字 = [w for w in 字 if isinstance(w, str)]
                if any((w.startswith(主 + '｜') for w in 字)) and any((_同字(w, 物) for w in 字)):
                    return f"問句守門C：第 {句} 句是 {主} 帶標籤的 {物}（{'／'.join(字)[:30]}），和所求同主同物卻沒用到"
    return None

def 檢查(卡行, r, 舊層=False):
    if r.get('status') != 'ok':
        return None
    why = 守門A(卡行, r)
    if why:
        return why
    if 舊層:
        return 守門B(卡行, r)
    return None
