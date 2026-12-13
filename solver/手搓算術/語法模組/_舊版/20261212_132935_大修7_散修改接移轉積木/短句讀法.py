# -*- coding: utf-8 -*-
import json
import os
import re
_HERE = os.path.dirname(os.path.abspath(__file__))
import 字組 as _字
_快 = {}

def _E():
    import 英文讀解 as E
    return E

def _動向(v):
    if '向' not in _快:
        try:
            _快['向'] = {k: x.get('方向') for k, x in json.load(open(os.path.join(_HERE, '介面', '數字詞表.json'), encoding='utf-8')).get('動詞', {}).items()}
        except Exception:
            _快['向'] = {}
    if '形' not in _快:
        形 = {}
        for 檔 in ('字卡.jsonl', '字卡_擴充.jsonl'):
            try:
                for l in open(os.path.join(_HERE, '介面', 檔), encoding='utf-8'):
                    if l.strip():
                        k = json.loads(l)
                        for f in k.get('詞形') or []:
                            形.setdefault(f, k['字'])
            except Exception:
                pass
        _快['形'] = 形
    原 = _快['形'].get(v, v)
    return _快['向'].get(原) or _快['向'].get(v)

def _名(s):
    return re.sub('^(?:the|a|an) ', '', s.strip().lower())

def 屬性(w, t):
    E = _E()
    if not E.開('屬性函數'):
        return False
    s = t.strip().rstrip('.')
    形 = '|'.join(map(re.escape, E._補詞['屬性形容']))
    倍 = '|'.join(map(re.escape, E._補詞['倍數值']))
    名 = "(?:[A-Z][a-z]+(?:'s [a-z]+)?|(?:[Tt]he|[Hh]is|[Hh]er) [a-z]+)"
    m = re.fullmatch('(?P<A>' + 名 + ') is (?P<k>' + 倍 + '|\\d+(?:\\.\\d+)? times) as (?P<f>' + 形 + ') as (?P<B>' + 名 + ')', s)
    if not m:
        return False
    屬 = E._補詞['屬性形容'][m.group('f')]
    k = m.group('k')
    kk = E._補詞['倍數值'].get(k.lower()) or E._n(k.split()[0])
    A, B = (_名(m.group('A')), _名(m.group('B')))
    if A == B:
        return False
    帳 = E._帳(w)
    候 = [x for x in 帳.帳 if x[0] in (B, B.split()[-1], B.split("'s ")[-1])]
    if len(候) == 1:
        u = 候[0][1]
        右 = 帳.帳[候[0]]
        單 = {'inch': 'inches', 'foot': 'feet'}.get(u, u + 's')
        w.函單位.add(E._符單位(單))
        w.寫(f'短句：（短句讀法·屬性倍）連結：{屬}({B}) ＝ {候[0][0]} 的 {u} 帳')
    elif not 候:
        右 = E.變(f'{屬}({B})')
    else:
        return False
    w.eqs.append(E.加(E.變(f'{屬}({A})'), 右, -kk))
    w.寫(f'短句：（短句讀法·屬性倍）{屬}({A}) = {k} × {屬}({B})')
    return True

def 步驟單項(w, t):
    E = _E()
    if not E.開('步驟覆寫') or not getattr(w, '活動', None):
        return False
    常詞 = E.詞('平常值覆寫')
    m = re.fullmatch('(?:It|it) (?P<u0>' + 常詞 + ')? ?takes (?P<S>[A-Z][a-z]+) (?P<n>' + E._NUM + ') (?P<u>' + _字.選('時段單位') + ') to (?P<v>[a-z]+)\\b.*', t.strip().rstrip('.'))
    if not m or re.search('\\d', t.split(' to ' + m.group('v'), 1)[1]):
        return False
    v = E._根(m.group('v'))
    步 = w.步.setdefault((w.活動, '平常'), {})
    if v in 步:
        return False
    單 = E._s(m.group('u'))
    if getattr(w, '步單位', None) and w.步單位 != 單:
        return False
    步[v] = E.常(E._n(m.group('n')))
    w.步名[v] = m.group('v')
    w.步單位 = 單
    w.寫(f"短句：（短句讀法·步驟）{('平常' if m.group('u0') else '')}步驟 {m.group('v')}：{m.group('n')} {m.group('u')}")
    return True

def 規格(w, t):
    E = _E()
    m = re.fullmatch('Each (?P<c>[a-z]+) ' + _字.選('規格動詞') + ' (?P<n>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+)', t.strip().rstrip('.'))
    if not m or not E.開('序數規格'):
        return False
    c = E._s(m.group('c'))
    if not re.fullmatch(E.詞('容器'), m.group('c')) and (not re.fullmatch(E.詞('容器'), c)):
        return False
    w.規格[c] = (E._n(m.group('n')), E._s(m.group('u')))
    w.末物 = c
    w.寫(f"短句：（短句讀法·規格）1 {c} = {m.group('n')} {m.group('u')}")
    return True

def 完成平均(w, t):
    E = _E()
    if not E._平均開():
        return False
    s = t.strip().rstrip('.')
    m = re.fullmatch(E._SUBJ + ' (?:has|have|had) (?:already )?' + E._完成動 + ' (?P<n>' + E._NUM + ') (?:other |previous |more )?(?P<x>[a-z][a-z\\- ]*)', s)
    if m:
        主 = E._主(w, m.group('s'))
        w.已見人.add(主)
        w._待均 = (主, m.group('n'), E._物(m.group('x')))
        w.寫(f"短句：（短句讀法·完成數）{主} 完成 {m.group('n')} 個 {E._物(m.group('x'))}（後句 those／them 指這一組）")
        return True
    m = re.fullmatch(E._SUBJ + ' (?:' + E._完成動 + '|did) ' + _字.選('指前一組') + '(?: [a-z]+)? (?:in|with|for) (?:an average of )?(?P<m>' + E._NUM + ') (?P<u>[a-z]+)(?: each)?(?: on average)?', s)
    if m and getattr(w, '_待均', None) and ('average' in s):
        主0, n, x = w._待均
        主 = E._主(w, m.group('s'))
        if 主 != 主0:
            return False
        B = E._帳(w)
        nn, M = (E._字(w, n), E._字(w, m.group('m')))
        B.平均 = dict(主=主, 物=x, 個=nn, 總=E._積(w, nn, M), 單=E._s(m.group('u')))
        w._待均 = None
        w.寫(f"短句：（短句讀法·平均）those＝{主} 的 {n} 個 {x}；總量 = {n} × {m.group('m')} {m.group('u')}")
        return True
    return False

def 被動失去(w, t):
    E = _E()
    m = re.fullmatch('(?:Only |Just )?(?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+(?: [a-z]+)?) (?:were|was) (?:actually |only |then )?(?P<v>[a-z]+)', t.strip().rstrip('.'))
    if not m or _動向(m.group('v')) != '-':
        return False
    物 = E._物(m.group('x'))
    B = E._帳(w)
    持 = sorted({k[0] for k in B.帳 if k[1] == 物 or E._頭(k[1]) == E._頭(物)})
    if len(持) != 1:
        return False
    k = E._找帳(w, 持[0], 物, 開新=False)
    if k is None:
        return False
    E._事件(w, k[0], k[1], E._根(m.group('v')), E._字(w, m.group('n')), '-')
    w.寫(f"短句：（短句讀法·被動失去）{m.group('n')} {k[1]} 被 {m.group('v')} → {k[0]} 的 {k[1]} − {m.group('n')}（唯一持有者）")
    return True

def 每個集合(w, t):
    E = _E()
    m = re.fullmatch('(?P<S>' + _字.選('稱謂') + ' [A-Z][a-z]+|[A-Z][a-z]+|He|She|They) (?P<v>' + _字.選('給動詞') + ') (?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+(?: of [a-z]+)?(?: [a-z]+)?) to each (?P<y>[a-z]+) in (?:the|his|her|their) (?P<z>[a-z]+)', t.strip().rstrip('.'))
    if not m:
        return False
    主 = E._主(w, m.group('S'))
    Z, Y = (E._物(m.group('z')), E._物(m.group('y')))
    k = E._找帳(w, Z, Y)
    if k is None:
        return False
    from 拆解第八步 import _八積
    B = E._帳(w)
    總 = _八積(w, m.group('n'), B.帳[k])
    if 總 is None:
        return False
    w.已見人.add(主)
    E._事件(w, 主, E._物(m.group('x')), E._根(m.group('v')), 總, '-')
    w.寫(f"短句：（短句讀法·each 集合）{主} 給 {Z} 裡每個 {Y} {m.group('n')} → 給出 = {m.group('n')} × {Z} 的 {Y} 數（{Z}.{Y} 帳，後句補值）")
    return True

def _依表讀(階段, w, t):
    import 概念觸發 as _觸
    E = _E()
    for _名, f in _觸.依序(階段, t):
        k = E._快(w)
        try:
            if f(w, t):
                return True
        except Exception:
            pass
        E._還(w, k)
    return False

def 讀先(w, t):
    if not _E().開('鬆讀') or not getattr(w, '全', None):
        return False
    return _依表讀('讀先', w, t)

def 讀後(w, t):
    if not _E().開('鬆讀'):
        return False
    return _依表讀('讀不出', w, t)
