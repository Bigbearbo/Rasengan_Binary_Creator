# -*- coding: utf-8 -*-
import os
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
L1版 = 1
L1欄 = ('詞', '時點', '主', '對', '物', '量', '值', '角色', '實現')

def _名表(表):
    return {m.group(1): m.group(2).strip() for m in re.finditer('(?m)^名 (\\S+) = (.+?) ;', 表 or '')}

def _L1(L, 名):
    身 = L.split('#')[0].strip()
    註 = L.split('#', 1)[1].strip() if '#' in L else ''
    d = dict.fromkeys(L1欄, '')
    d['實現'] = '預設' if '【預設】' in 註 else '實際'
    n = lambda c: 名.get(c, c)

    def 量值(s):
        s = s.strip()
        if '=' in s:
            a, b = s.split('=', 1)
            return (a, '' if b == '?' else b)
        return (s, '') if re.fullmatch('[xy]\\d+', s) else ('', s)
    m = re.match('^(t\\d+) 量\\((\\S+?), (\\S+?), (.+)\\)$', 身)
    if m:
        q, v = 量值(m.group(4))
        d.update(詞='存量', 時點=m.group(1), 主=n(m.group(2)), 物=n(m.group(3)), 量=q, 值=v, 角色='持有量')
        return d
    m = re.match('^(t\\d+) (移[轉動])\\((\\S+?) -> (\\S+?), (\\S+?), (.+)\\)$', 身)
    if m:
        q, v = 量值(m.group(6))
        d.update(詞=m.group(2), 時點=m.group(1), 主=n(m.group(3)), 對=n(m.group(4)), 物=n(m.group(5)), 量=q, 值=v, 角色='事件變化量')
        return d
    m = re.match('^(t\\d+) 比較\\((\\S+?), (\\S+?), (\\S+?), (差|倍) (.+)\\)$', 身)
    if m:
        q, v = 量值(m.group(6))
        d.update(詞='比較' + m.group(5), 時點=m.group(1), 主=n(m.group(2).split('.')[0]) + m.group(2)[len(m.group(2).split('.')[0]):].replace('.' + m.group(4), ''), 對=n(m.group(3).split('.')[0]) + m.group(3)[len(m.group(3).split('.')[0]):].replace('.' + m.group(4), ''), 物=n(m.group(4)), 量=q, 值=v, 角色='比較·' + m.group(5))
        return d
    m = re.match('^(t\\d+) 加總\\((\\S+?)(?:=\\?)?, (.+)\\)$', 身)
    if m:
        d.update(詞='加總', 時點=m.group(1), 量=m.group(2), 對='＋'.join((n(x.strip().split('.')[0]) + ('·' + n(x.strip().split('.')[1]) if '.' in x else '') for x in m.group(3).split(','))), 角色='總量')
        return d
    m = re.match('^(t\\d+) 重複\\((.+?), (移[轉動])\\((\\S+?) -> (\\S+?), (\\S+?), (.+)\\)\\)$', 身)
    if m:
        q, v = 量值(m.group(7))
        次 = m.group(2)
        次q, 次v = 量值(次) if '.' not in 次 else (n(次.split('.')[0]) + '·' + n(次.split('.')[1].split('@')[0]), '')
        d.update(詞='重複', 時點=m.group(1), 主=n(m.group(4)), 對=n(m.group(5)), 物=n(m.group(6)), 量=q, 值=v, 角色='每份量 × 次數（' + (次q or 次v) + ('=' + 次v if 次q and 次v else '') + '）')
        return d
    m = re.match('^量 (\\S+) = (.+)$', 身)
    if m:
        d.update(詞='未知量' if m.group(2).strip() == '?' else '常數', 量=m.group(1), 值='' if m.group(2).strip() == '?' else m.group(2).strip())
        return d
    m = re.match('^問 (.+)$', 身)
    if m:
        t = m.group(1)
        mm = re.match('^(\\S+?)\\.(\\S+?) @ (t\\d+)$', t)
        if mm:
            d.update(詞='所求', 時點=mm.group(3), 主=n(mm.group(1)), 物=n(mm.group(2)), 角色='所求')
        else:
            d.update(詞='所求', 量=t, 角色='所求')
        return d
    d['詞'] = 身
    return d

def _說法(d):
    k = d['詞']
    數 = d['值'] or (d['量'] + '（還不知道）' if d['量'] else '?')
    if k == '存量':
        return f"{d['主']} 在 {d['時點']} 有 {數} 個 {d['物']}" + ('（題目沒說，從 0 起算）' if d['實現'] == '預設' else '')
    if k in ('移轉', '移動'):
        return f"{d['時點']} {數} 個 {d['物']} 從 {d['主']} 到 {d['對']}"
    if k == '比較差':
        return f"{d['主']} 比 {d['對']} 多 {數}（{d['物']}）"
    if k == '比較倍':
        return f"{d['主']} 是 {d['對']} 的 {數} 倍（{d['物']}）"
    if k == '加總':
        return f"{d['量']} ＝ {d['對']} 加起來"
    if k == '重複':
        return f"{d['時點']} 每次 {數} 個 {d['物']} 從 {d['主']} 到 {d['對']}，{d['角色']}"
    if k == '未知量':
        return f"{d['量']} 是還不知道的量"
    if k == '常數':
        return f"{d['量']} ＝ {d['值']}"
    if k == '所求':
        return f"{d['主']} 在 {d['時點']} 有幾個 {d['物']}" if d['主'] else f"{d['量']} 是多少"
    return k

def 黑板(q):
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import 造表2 as Z
    句子 = []

    def 說(誰, 做, 關於, 內容, 依據='—', L1=None):
        句子.append({'號': len(句子) + 1, '誰': 誰, '做': 做, '關於': 關於, '內容': str(內容), '依據': 依據, 'L1': L1})
        return len(句子)
    try:
        v, 表 = Z.解(q)
    except Exception as e:
        v, 表 = (None, '例外 ' + repr(e)[:80])
    原句 = list(getattr(Z, '原句們', []) or [])

    def 句號(文):
        文 = (文 or '').strip()
        for i, s in enumerate(原句, 1):
            if 文 and (文 == s.strip() or 文.rstrip('.?') in s or s.rstrip('.?') in 文):
                return f'句{i}'
        return None
    for 名, q2 in getattr(Z, '掛救', []) or []:
        說('主線還原/' + 名, '改', '題', q2, '題')
    看過, 改自 = (set(), {})
    for r in getattr(Z, '還原記', []) or []:
        if len(r) >= 2 and isinstance(r[0], str) and isinstance(r[1], str) and (r[0].strip() != r[1].strip()) and ((r[0], r[1]) not in 看過):
            看過.add((r[0], r[1]))
            k = 句號(r[0]) or 改自.get(r[0].strip()) or '題'
            改自[r[1].strip()] = k
            說('還原', '改', k, r[1], k)
    列源, 列源號 = (list(getattr(Z, '列源', []) or []), dict(getattr(Z, '列源號', {}) or {}))
    行句 = {}
    for i, (_子, 行們) in enumerate(列源):
        for L in 行們:
            行句.setdefault(str(L).split('#')[0].strip(), 列源號.get(i))
    if v is None:
        因 = str(表).split('\n')[0]
        殘表 = '\n'.join(str(表).split('\n')[1:])
        名 = _名表(殘表)
        格 = {}
        for L in 殘表.splitlines():
            if L.startswith('名 ') or not L.strip() or L.startswith('問'):
                continue
            d = _L1(L, 名)
            h = 行句.get(L.split('#')[0].strip())
            格[L.split('#')[0].strip()] = 說('造表', '說', f'格{len(格) + 1}', _說法(d), f'句{h}' if h else '—', d)
        if 因.startswith('模擬不答') or 因.startswith('模擬例外'):
            說('因果模擬', '不懂', '所求', 因, '、'.join((f'話{n}' for n in 格.values())) or '—')
        else:
            卡 = getattr(Z, '_當前句號', None)
            卡 = (卡[0] if 卡 else None) if isinstance(卡, (list, tuple)) else 卡
            是問 = 因.startswith('問') or '問句' in 因
            說('造表', '不懂', '所求' if 是問 else f'句{卡}' if 卡 else '題', 因, f'句{len(原句)}' if 是問 and 原句 else f'句{卡}' if 卡 else '—')
        return {'句': 句子, '答': None, '文': 文(句子)}
    名 = _名表(表)
    行 = [L for L in str(表).splitlines()]
    格號, 話號 = ({}, {})
    for i, L in enumerate(行, 1):
        if L.startswith('名 ') or not L.strip() or L.startswith('問'):
            continue
        d = _L1(L, 名)
        h = 行句.get(L.split('#')[0].strip())
        格號[i] = len(格號) + 1
        話號[i] = 說('造表', '說', f'格{格號[i]}', _說法(d), f'句{h}' if h else '—', d)
    問列 = next((L for L in 行 if L.startswith('問')), '問 ?')
    問話 = 說('造表', '問', '所求', _說法(_L1(問列, 名)), f'句{len(原句)}' if 原句 else '—', _L1(問列, 名))
    鏈話 = []
    try:
        import 因果模擬 as CS
        R = CS.模擬(表)
        鏈行 = sorted(set((int(x) for x in re.findall('行(\\d+)', ' '.join((str(c) for c in R[0].get('鏈') or []))))))
        鏈話 = [話號[i] for i in 鏈行 if i in 話號]
    except Exception:
        pass
    說('因果模擬', '答', '所求', v, '、'.join((f'話{n}' for n in [問話] + 鏈話)))
    for t in getattr(Z, '通報記', []) or []:
        m = re.search('第 (\\d+) 行', str(t))
        i = int(m.group(1)) if m else None
        說('造表', '疑', f'格{格號[i]}' if i in 格號 else '題', re.sub('：第 \\d+ 行.*$', '', str(t)), f'話{話號[i]}' if i in 話號 else '—')
    return {'句': 句子, '答': v, '文': 文(句子)}

def 文(句子):
    return '\n'.join((f"{s['號']} {s['誰']}｜{s['做']}｜{s['關於']}｜{s['內容']}｜{s['依據']} 。" for s in 句子))
if __name__ == '__main__':
    b = 黑板(' '.join(sys.argv[1:]))
    print(b['文'])

def _複(名):
    詞 = 名.split()
    w = 詞[-1]
    if w.endswith(('s', 'x', 'ch', 'sh')):
        w += 'es'
    elif w.endswith('y') and len(w) > 1 and (w[-2] not in 'aeiou'):
        w = w[:-1] + 'ies'
    elif w.endswith('f'):
        w = w[:-1] + 'ves'
    elif w.endswith('fe'):
        w = w[:-2] + 'ves'
    else:
        w += 's'
    return ' '.join(詞[:-1] + [w])

def _表(q):
    import 造表2 as Z
    v, 表 = Z.解(q)
    return (v, 表)

def 英文自表(表):
    名 = _名表(表)
    位 = {m.group(1) for m in re.finditer('(?m)^名 (\\S+) = .+? ; 位置', 表 or '')}
    那裡 = next((c for c, n in 名.items() if n == '那裡'), None)

    def 主(c):
        n = 名.get(c, c)
        m_ = re.fullmatch('(.+) of ([a-z]+)', n)
        if c in 位 and m_ and (m_.group(2) in {v_ for k_, v_ in 名.items() if k_.startswith('人')}):
            return m_.group(2).capitalize() + "'s " + m_.group(1)
        n = re.sub('^(?:otherwise |completely |nearly )?empty ', '', n)
        if c in 位:
            return n if re.match('^(?:another|one|each) ', n) else 'the ' + n
        return n[:1].upper() + n[1:] if n.split()[0] not in ('back', 'front', 'upper', 'lower', 'north', 'south', 'east', 'west', 'left', 'right', 'top', 'bottom', 'first', 'second', 'third', 'red', 'blue', 'green', 'white', 'big', 'small') else 'the ' + n

    def 物(c, 複=True):
        n = 名.get(c, c)
        詞 = n.split()
        if len(詞) >= 2 and 詞[0] not in 名字們:
            try:
                import 詞形通用 as _G說
                讀 = _G說.讀法們(詞[0])
                if 讀 and all((p_ == 'v' for p_, _l, _f in 讀)) or 詞[0] in ('sold', 'cut', 'set', 'put', 'shelve', 'sort', 'pour', 'place', 'arrange', 'shape', 'draw', 'fold', 'pack', 'paint', 'sew', 'plant', 'bake', 'count', 'collect', 'record', 'make', 'build'):
                    n = ' '.join(詞[1:])
            except Exception:
                pass
        詞 = n.split()
        if len(詞) >= 2 and 詞[-1] in ('gram', 'kilogram', 'milliliter', 'liter', 'meter', 'centimeter', 'kilometer', 'ounce', 'pound', 'cup', 'gallon', 'foot', 'inch', 'mile'):
            return (_複(詞[-1]) if 複 else 詞[-1]) + ' of ' + ' '.join(詞[:-1])
        return _複(n) if 複 else n

    def 數(s):
        s = s.strip()
        m = re.fullmatch('x\\d+=(.+)', s)
        return m.group(1) if m else s if re.fullmatch('-?\\d+(?:\\.\\d+)?(?:/\\d+)?', s) else None
    名字們 = set()
    行 = [L.split('#')[0].strip() for L in str(表 or '').splitlines()]
    預設 = {L.split('#')[0].strip() for L in str(表 or '').splitlines() if '【預設】' in L}
    行 = [L for L in 行 if L and (not L.startswith('名 '))]
    if any(('~' in n or ' and ' in n or n in ('age', 'spend', 'cost', 'price') for n in 名.values())):
        return None
    事主 = {}
    未知 = {m.group(1) for L in 行 for m in [re.match('^量 (\\S+) = \\?$', L)] if m}
    比 = {}
    句, 問句 = ([], None)
    for L in 行:
        if L in 預設 or re.match('^量 \\S+ = \\?$', L):
            continue
        m = re.match('^t0 量\\((\\S+?), (\\S+?), (.+)\\)$', L)
        if m:
            N = 數(m.group(3))
            if N is None:
                return None
            if m.group(1) == 那裡:
                句.append(f'There are {N} {物(m.group(2))}.')
            else:
                句.append(f'There are {N} {物(m.group(2))} in {主(m.group(1))}.' if m.group(1) in 位 else f'{主(m.group(1))} has {N} {物(m.group(2))}.')
            continue
        m = re.match('^t\\d+ 比較\\((\\S+?), (\\S+?), (\\S+?), (差|倍) (.+)\\)$', L)
        if m:
            甲, 乙, k = (m.group(1), m.group(2), 數(m.group(5)))
            if k is None:
                return None
            if 甲 in 未知 and 乙 in 事主:
                比[甲] = ('倍' if m.group(4) == '倍' else '多', 乙, k)
            elif 乙 in 未知 and 甲 in 事主 and (m.group(4) == '差'):
                比[乙] = ('少', 甲, k)
            elif re.fullmatch('(?:人|處)\\d+', 甲) and re.fullmatch('(?:人|處)\\d+', 乙) and (那裡 not in (甲, 乙)):
                X = 物(m.group(3))
                if m.group(4) == '倍':
                    if '/' in k and k != '1/2':
                        return None
                    句.append(f'{主(甲)} has half as many {X} as {主(乙)}.' if k == '1/2' else f'{主(甲)} has {k} times as many {X} as {主(乙)}.')
                else:
                    句.append(f'{主(甲)} has {k} more {X} than {主(乙)}.')
            else:
                return None
            continue
        m = re.match('^t\\d+ (移[轉動])\\((\\S+?) -> (\\S+?), (\\S+?), (.+)\\)$', L)
        if m:
            a, c, X, 量 = (m.group(2), m.group(3), 物(m.group(4)), m.group(5).strip())
            N = 數(量)
            if N is None and 量 in 比 and (a == '外') and (c not in 位):
                法, 對照, k = 比[量]
                對主, _ = 事主[對照]
                if 對主 == c:
                    return None
                句.append(f'{主(c)} gets {k} times as many {X} as {主(對主)}.' if 法 == '倍' else f"{主(c)} gets {k} {('more' if 法 == '多' else 'fewer')} {X} than {主(對主)}.")
                事主[量] = (c, m.group(4))
                continue
            if N is None or 那裡 in (a, c):
                return None
            名量 = 量.split('=')[0] if '=' in 量 else None
            if a == '外':
                句.append(f'Someone puts {N} more {X} in {主(c)}.' if c in 位 else f'{主(c)} gets {N} {X}.')
                if 名量 and c not in 位:
                    事主[名量] = (c, m.group(4))
            elif c == '外':
                句.append(f'Someone removes {N} {X} from {主(a)}.' if a in 位 else f'{主(a)} loses {N} {X}.')
            elif a in 位 and c in 位:
                句.append(f'Someone moves {N} {X} from {主(a)} to {主(c)}.')
            elif a not in 位 and c not in 位:
                句.append(f'{主(a)} gives {N} {X} to {主(c)}.')
            else:
                return None
            continue
        m = re.match('^t\\d+ 重複\\((\\S+?)\\.(\\S+?)@t\\d+, 移[轉動]\\(外 -> (\\S+?), (\\S+?), (.+)\\)\\)$', L)
        if m and m.group(1) == m.group(3):
            N = 數(m.group(5))
            if N is None:
                return None
            句.append(f'Each {物(m.group(2), 複=False)} has {N} {物(m.group(4))}.')
            continue
        m = re.match('^t\\d+ 加總\\((\\S+?)(?:=\\?)?, (.+)\\)$', L)
        if m:
            格 = [x.strip().split('.') for x in m.group(2).split(',')]
            if any((len(g) != 2 for g in 格)) or len({g[1] for g in 格}) != 1 or 那裡 in [g[0] for g in 格]:
                return None
            誰 = [主(g[0]) for g in 格]
            串 = 誰[0] if len(誰) == 1 else ', '.join(誰[:-1]) + ' and ' + 誰[-1]
            if 數(m.group(1)) is not None:
                if any((g[0] in 位 for g in 格)):
                    return None
                句.append(f'{串} have {數(m.group(1))} {物(格[0][1])} altogether.')
                continue
            問句 = f'How many {物(格[0][1])} are in {串} altogether?' if all((g[0] in 位 for g in 格)) else f'How many {物(格[0][1])} do {串} have altogether?' if not any((g[0] in 位 for g in 格)) else None
            if 問句 is None:
                return None
            continue
        m = re.match('^問 (\\S+?)\\.(\\S+?) @ t\\d+$', L)
        if m:
            if m.group(1) == 那裡:
                問句 = f'How many {物(m.group(2))} are there in total?'
            else:
                問句 = f'How many {物(m.group(2))} are in {主(m.group(1))} now?' if m.group(1) in 位 else f'How many {物(m.group(2))} does {主(m.group(1))} have now?'
            continue
        if re.match('^問 \\S+$', L) and 問句:
            continue
        return None
    if not 句 or not 問句:
        return None
    句 = list(dict.fromkeys(句))
    return ' '.join((s_[:1].upper() + s_[1:] for s_ in 句 + [問句]))

def 英文(q):
    try:
        v, 表 = _表(q)
    except Exception:
        return (None, None)
    if v is None:
        return (None, None)
    return (英文自表(表), v)

def 往返(q):
    import 造表2 as Z
    from fractions import Fraction
    簡, 原答 = 英文(q)
    if 簡 is None:
        return {'原答': 原答, '簡文': None, '回答': None, '同': None}
    try:
        v2, _t = Z.解(簡)
    except Exception:
        v2 = None
    return {'原答': 原答, '簡文': 簡, '回答': v2, '同': v2 is not None and Fraction(str(v2)) == Fraction(str(原答))}
