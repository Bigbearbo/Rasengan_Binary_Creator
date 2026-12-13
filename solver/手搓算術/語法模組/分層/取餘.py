# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
呼 = Z.呼
_行, _常識, _句 = (QC.卡行解析, QC.常識行, QC.取問句)
_整份句 = re.compile('\\bas many\\b[^.?!]*?\\bas (?:possible|(?:she|he|they|it|we|you|i|her \\w+|his \\w+|their \\w+|the \\w+) (?:can|could))\\b')
_剩字 = re.compile('\\b(remain|remains|remaining|left|leftover|left over|rest)\\b')

def 答(lines, 試們):
    lines = list(lines)
    原 = [(i, t, 尾) for i, (t, 尾) in enumerate(_行(lines))]
    asks = [(t, 尾) for _, t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        return {'status': '拒', 'reason': '取餘：所求不是一行'}
    問 = ' '.join(_句(asks[0][1]).lower().split())
    份行 = [(i, t) for i, t, 尾 in 原 if t.名 == 'have' and len(t) >= 3 and Z.是數(t[2]) and (not isinstance(t[0], 呼)) and _整份句.search(' '.join(_句(尾).lower().split()))]
    if len(份行) != 1:
        return {'status': '拒', 'reason': f'取餘：沒有剛好一行「盡量換成整份」（{len(份行)}）'}
    i0, T = 份行[0]
    d = Z.數值(T[2])
    if d <= 0 or d.denominator != 1:
        return {'status': '拒', 'reason': '取餘：一份的大小不是正整數'}
    東西 = Z.單數(str(T[0]))
    if _剩字.search(問):
        種 = '餘'
    elif re.search('\\bhow many\\b', 問) and 東西.split()[-1] in Z.單數(問).split():
        種 = '商'
    else:
        return {'status': '拒', 'reason': '取餘：問句不是問剩下，也不是問換到幾份'}
    raw = [l for l in lines]
    目標 = None
    k = 0
    for j, l in enumerate(raw):
        try:
            t = _行([l])
        except Exception:
            t = []
        if t:
            if k == i0:
                目標 = j
                break
            k += 1
    if 目標 is None:
        return {'status': '拒', 'reason': '取餘：找不到整份那一行'}
    新 = raw[:目標] + raw[目標 + 1:]
    出, 因 = ([], [])
    for 名, f, 種卡 in 試們:
        if 種卡 != '全':
            continue
        try:
            r = f(list(新))
        except Exception:
            因.append(f'{名}例外')
            continue
        if r.get('status') == 'ok':
            出.append((名, r))
        else:
            因.append(str(r.get('reason', ''))[:30])
    if not 出:
        return {'status': '拒', 'reason': '取餘：拿掉整份行後仍拒：' + '｜'.join(因[:3])}
    值們 = set()
    for _, r in 出:
        try:
            值們.add(F(str(r['value'])))
        except Exception:
            return {'status': '拒', 'reason': '取餘：答出的值不是數'}
    if len(值們) != 1:
        return {'status': '拒', 'reason': '取餘：兩路答出不同值（' + '、'.join((f"{n}={r['value']}" for n, r in 出[:3])) + '）'}
    B = 值們.pop()
    if B < 0 or B.denominator != 1:
        return {'status': '拒', 'reason': f'取餘：換之前的量不是非負整數（{B}）'}
    v = B % d if 種 == '餘' else B // d
    名, r = 出[0]
    結果 = {'status': 'ok', 'value': str(int(v)), '積木': '取餘', '式': f"{B} {('mod' if 種 == '餘' else '//')} {d}（{名}：{r.get('式', '')}）"[:200], '依據': f"整份行 {Z._印(T)[:40]}；問句問{('剩下' if 種 == '餘' else '換到幾份')}"}
    return _說(結果, 出, B, d, 種, T, raw[目標]) if 說開 else 結果
import sys as _sys
說開 = '--不要S十二取餘說式' not in _sys.argv

def _說(結果, 出, B, d, 種, T, 整份原行):
    try:
        import 說式
        if not 說式.開:
            return 結果
        from 說式 import 數 as N
    except ImportError:
        return 結果
    for _, r in 出:
        got = N.樹表.get(r.get('說'))
        if got is None or F(got[0]) != B:
            continue
        B說, ls = got
        d說 = N.說數(d, ('源', str(整份原行).strip(), str(T[2]).strip()))
        整 = N.取整(B說 / d說, '捨去')
        v說 = B說 - d說 * 整 if 種 == '餘' else 整
        if not isinstance(v說, N.說數):
            continue
        return N.交(結果, None if ls is None else list(ls) + [str(整份原行).strip()], v說, 格式=lambda z: str(int(z)))
    return dict(結果, 說式='未說：取餘 找不到前面那塊答案的說式樹')
