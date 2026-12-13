# -*- coding: utf-8 -*-
import re

def _E():
    import 英文讀解 as E
    return E

def 收到(w, B, 主, x):
    E = _E()
    篩 = [e for e in B.事 if e.get('對方') == 主 and e['類'] == '-' and (x is None or e['物'] == x or E._頭(e['物']) == E._頭(x))]
    if 篩:
        w.寫(f'短句：（收到＝別人給 {主} 的事件）')
    return 篩
import 字組 as _字
_加入RE = re.compile('(?P<s>[A-Z][a-z]+|He|She|They|We|I|You)(?: then| also| later)? ' + _字.選('加入動詞') + ' (?P<n>\\d+)(?: more)? (?P<x>(?:[a-z\\-]+ ){0,2}[a-z\\-]+) (?:to|into|in) (?:the|his|her|their) (?P<loc>[a-z\\-]+(?: [a-z\\-]+)?)')

def 加入場所(w, t0):
    E = _E()
    m加 = _加入RE.fullmatch(t0.strip(' .'))
    if m加 and ('@' + E._物(m加.group('loc')), E._物(m加.group('x'))) in w.帳.帳:
        場, 物 = ('@' + E._物(m加.group('loc')), E._物(m加.group('x')))
        主 = E._主(w, m加.group('s'))
        w.已見人.add(主)
        w.寫(f"短句：（加入場所）{主} 把 {m加.group('n')} {物} 加進 {場} → {場} 得 {m加.group('n')}")
        E._事件(w, 場, 物, 'add', E._字(w, m加.group('n')), '+')
        return True
    return None

def 剩餘指代(x, 前物):
    if ' ' not in x:
        return (x, 前物)
    import 拆解前處理 as _拆層
    頭, 尾 = x.split(' ', 1)
    if (_拆層.槽(頭) or {}).get('指代') == '剩餘':
        錢 = (_拆層.槽(尾) or {}).get('單位') if (_拆層.槽(尾) or {}).get('指代') == '錢' else None
        return ('rest', 錢 or _E()._物(尾))
    return (x, 前物)
_流出RE = re.compile('(?i)\\b' + _字.選('流動動詞') + '\\s+out\\b|\\b' + _字.選('流出動詞') + '\\b')
_流入RE = re.compile('(?i)\\b' + _字.選('流動動詞') + '\\s+(?:in|into)\\b|\\b' + _字.選('流入動詞') + '\\b')

def 流向相反(全):
    return bool(_流出RE.search(全) and _流入RE.search(全))

def 流向止錯(w, V):
    return len(V['率']) > 1 and _E().開('四七零流向') and 流向相反(getattr(w, '十三全文', '') or '')

def 平均止(陳):
    止 = _E().開('四七零平均')
    return (止, bool(止 and re.search('\\bratios?\\b|\\d\\s*(?:to|:)\\s*\\d', 陳.lower())))

def 平均期數RE(止):
    return ' (?!(?:to|and|or|of|by|times|more|less|than)\\b)[a-z]' if 止 else ' [a-z]'
