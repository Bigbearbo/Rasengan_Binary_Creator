# -*- coding: utf-8 -*-
import re
from 分層 import 兩層組式 as Z, 中間量展開 as M
呼, _切 = (Z.呼, Z._切)
問詞 = re.compile('\\b(how|what|which|calculate|find|by how)\\b')
問詞_差多 = re.compile('\\b(how|what|which|calculate|find)\\b')
錢詞式 = re.compile('(\\$|\\bmoney\\b|\\bdollars?\\b|\\bcents?\\b|\\bcost|\\bprice|\\bpay)')

def 問句段(句, 問詞式=問詞):
    s = ' ' + re.sub('\\s+', ' ', str(句 or '').lower()) + ' '
    s = re.sub('\\bif [^,?]*,', ' ', s)
    m = list(問詞式.finditer(s))
    if m:
        s = ' ' + s[m[-1].start():]
    s = re.sub('\\bif [^?]*', ' ', s)
    return s

def 卡行解析(lines):
    out = []
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = _切(raw[:k])
        except Exception:
            continue
        if isinstance(t, 呼):
            out.append((t, raw[k:]))
    return out

def 常識行(尾):
    return '常識' in (尾 or '') or '出處（無）' in (尾 or '')

def 取問句(尾):
    m = re.search('\\"([^\\"]*)\\"', 尾 or '')
    return m.group(1) if m else ''

def 分數字(v):
    return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'

def 單數小寫(w):
    return Z.單數(str(w).strip().lower())

def 同族(a, b):
    a, b = (單數小寫(a), 單數小寫(b))
    return bool(a) and bool(b) and (M._字頭同族(a, b) or M._字頭同族(b, a))
群體主人 = {'-', '', 'they', 'both', 'everyone', 'total', 'all', 'them', 'we', 'us'}
成員行 = {'partof', 'subset', 'member', 'include', 'includes', 'consist', 'made of', 'group', 'split', 'share', 'ratio'}
事件名 = {'change', 'give', 'buy', 'sell', 'spend', 'eat', 'lose', 'add', 'take', 'send', 'receive', 'pay', 'trade', 'lend', 'borrow', 'use', 'remove', 'put', 'drink', 'break'}
from . import 詞表 as _W
錢字_改所求 = _W.錢字_改所求
錢族_差多 = _W.錢族_差多
拿走_每份 = {'give', 'eat', 'lose', 'sell', 'spend', 'use', 'remove', 'take', 'throw', 'drink', 'break', 'donate', 'pay', 'send', 'lend'}
拿走名_差多 = {'spend', 'give', 'eat', 'lose', 'use', 'remove', 'throw', 'drink', 'break', 'donate', 'pay', 'send', 'lend', 'sell_out'}

def 包答(內答, 拒類, 前綴, lines):
    try:
        return 內答(list(lines))
    except 拒類 as e:
        return {'status': '拒', 'reason': str(e)}
    except M.拒 as e:
        return {'status': '拒', 'reason': 前綴 + str(e)}
