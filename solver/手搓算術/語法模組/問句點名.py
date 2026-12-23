# -*- coding: utf-8 -*-
import json
import os
import re
import 每句出事實 as 主線
_表快 = None

def _表() -> dict:
    global _表快
    if _表快 is None:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '問句點名.json'), encoding='utf-8') as f:
            d = json.load(f)
        單 = d['誰']
        換 = {'〔主〕': f'{單}(?:(?:, and |, | and ){單})*', '〔動〕': d['動'], '〔比〕': '(?:' + '|'.join(d['比較詞']) + ')'}
        長單 = 單.replace('(?: [a-z]+)??', ' [a-z]+')
        長 = {**換, '〔主〕': f'{長單}(?:(?:, and |, | and ){長單})*'}

        def 編(式, 換):
            for k, v in 換.items():
                式 = 式.replace(k, v)
            return re.compile(re.sub('^\\^(how|what|find)', lambda m: f'^(?i:{m[1]})', 式))
        for 欄 in ('殼', '差殼', 'than後'):
            d[欄] = [(編(x, 換), 編(x, 長) if '〔主〕' in x and '〔動〕' in x else None) for x in d[欄]]
        d['合計式'] = re.compile('(?i),? ?\\b(?:' + '|'.join(d['合計詞']) + ')\\b,? ?')
        d['差式'] = re.compile('(?i)^how (?:many|much) ' + 換['〔比〕'] + '\\b')
        d['不歸式'] = re.compile('(?i)(?<![a-z])(?:' + '|'.join(map(re.escape, d['不歸我'])) + ')(?![a-z])')
        _表快 = d
    return _表快

def 認類(問句: str) -> tuple:
    d, s = (_表(), re.sub('\\s+', ' ', 問句.strip()).rstrip(' ?.'))
    if d['不歸式'].search(s):
        return (None, s)
    淨 = s
    for 式, 成 in d['合計殼']:
        淨 = re.sub('(?i)' + 式, 成, 淨)
    有詞 = 淨 != s
    去 = re.sub('\\s+', ' ', d['合計式'].sub(' ', 淨)).strip()
    if d['差式'].match(去):
        return ('差', 去)
    if 有詞 or 去 != 淨:
        return ('合計', 去)
    return ('並列' if re.search('(?<!\\d) and |, ', s) else None, s)

def 讀問(讀者, 問句: str) -> str | None:
    類, s = 認類(問句)
    if 類 is None and (m := re.search(_表()['幾個地方'], s)):
        有 = {p for p, _ in 讀者.見 if p and p.lower().split()[-1] == 主線._幹(m['群'].lower())}
        類 = '合計' if len(有) == (_表()['幾個'].get(m['n'].lower()) or int(m['n'])) else None
    if 類 is None:
        return '不歸'
    快 = 主線._簿快照(讀者)
    因 = _讀差(讀者, s) if 類 == '差' else _讀合計(讀者, s, 類 == '合計')
    if 因:
        主線._簿還原(讀者, 快)
    return 因

def _對殼(殼們, s):
    for 短, 長 in 殼們:
        for 式 in (短, 長):
            if (m := (式 and 式.match(s))):
                片 = {k: (v or '').strip() for k, v in m.groupdict().items()}
                if _時(片.get('尾') or '') is not None and (式 is 短 or 片['動'].lower() in {*主線._方向(), *_表()['持有動詞']}):
                    return 片
    return None

def _拆物(讀, 物: str) -> list:
    片 = [x.strip() for x in re.split(', and |, | and ', re.sub('^(?:the|of the) ', '', 物)) if x.strip()]
    片 = ['dollars' if x == 'money' else x for x in 片]
    if len(片) < 2:
        return 片
    頭 = 片[-1].split()[-1]
    類們 = 讀.子類.get(主線._幹(頭), ())
    return [f'{x} {頭}' if ' ' not in x and x.lower() in 類們 else x for x in 片]

def _攤成小類(讀, 物們: list, 動: str) -> list:
    if not 動 or 動 in _表()['持有動詞']:
        return 物們
    出, 帳物 = ([], {o for _, o in 讀.見})
    for w in 物們:
        o = 讀.物名(w)
        小 = sorted((x for x in 帳物 if x.endswith(' ' + o)))
        出 += 小 if 小 and o not in 帳物 and ({x[:-len(o) - 1] for x in 小} == set(讀.子類.get(o, ()))) else [w]
    return 出

def _時(尾: str):
    d, 尾 = (_表(), re.sub('^(?:away|out|off)\\b ?', '', 尾.strip()))
    if not 尾 or 尾 in d['現在']:
        return ('末', '')
    if 尾 in d['起初']:
        return ('初', '')
    m = re.fullmatch('to ([A-Z][a-z]+(?: [A-Z][a-z]+)?|him|her)', 尾)
    return ('末', m[1]) if m else None

def _誰們(讀, 主: str, 物們: list, 動: str) -> tuple:
    片 = [x for x in re.split(', and |, | and ', 主) if x]
    if len(片) > 1:
        return ([_一個主(讀, w, 物們, 受=i > 0) or w for i, w in enumerate(片)], None)
    d, 主 = (_表(), re.sub('^((?:the |all )+\\d+)$', '\\1 of them', 主))
    g = re.match(d['群主'], 主)
    群 = 主.lower() in d['全體'] or bool(g and (g['n'] or g['n1'] or 主.endswith('of them')))
    if not 群:
        p = _一個主(讀, 主, 物們) if 主 else None
        return ([p], None) if p else ([], f'「{主}」指誰')
    有, 缺 = _有的人(讀, 物們, 動)
    if 缺:
        return (有, 缺)
    n = 2 if g and g['n1'] else None
    if g and (字 := (g['n'] or '').strip()):
        n = d['幾個'].get(字) or int(字)
    if 主.lower() in d['全體'] and len(有) == 1 and (len(讀.具名人們()) == 1) and (not 有[0][:1].isupper()):
        return (有, None)
    if len(有) < 2 or (n and len(有) != n):
        沒 = sorted(讀.具名人們() - set(有))
        return (有, f"{'、'.join(沒) or ('另一個人' if 有 else 主 + '（一個人的都沒有）')} 的 {'、'.join(物們)}" + (f"（問 {n} 個，帳上只有 {'、'.join(有) or '0 個'}）" if n else ''))
    return (有, None)

def _有的人(讀, 物們, 動) -> tuple:
    有 = []
    for p in sorted({p for p, _ in 讀.見 if p and p != '外'}):
        格們 = [_格(讀, p, w, 動, '末', '', 寬=True) for w in 物們]
        if (模 := next((q for _, q in 格們 if q and q.endswith('分不出）')), None)):
            return (有, 模)
        if any((g for g, _ in 格們)):
            有.append(p)
    return (有, None)

def _一個主(讀, w: str, 物們, 受=False):
    p = 讀.主(w, 受=受)
    帳們 = {o for _, o in 讀.見}
    有 = {q for q, o in 讀.見 if q and any((o == 讀.物名(x) or o.endswith(' ' + 讀.物名(x)) for x in 物們))}
    if p in 有 or (p and w[:1].isupper() and (w.lower() not in 主線._主代們())):
        return p
    if w.lower() in 主線._主代們():
        候 = 有 if p is None and (not getattr(讀, '未接', None)) else set()
    else:
        候 = {q for q in 有 if q.lower().split()[-1:] == [主線._幹(w.split()[-1])] or q.lower().split()[-1:] == [w.lower().split()[-1]]}
    return 候.pop() if len(候) == 1 else p if 帳們 else None

def _格(讀, 人, 物片, 動, 時, 給, 寬=False) -> tuple:
    簿, 物 = (讀.簿, 讀.物名(物片))
    缺 = f'{人} 的 {物片}'
    if 動 and 動 not in _表()['持有動詞']:
        r = _事件格(讀, 人, 物, 動, 給)
        起 = any((f[0] == '量' and f[2] == 0 and (f[3:5] == (簿.人號(人), 簿.物號(物))) and (not isinstance(f[5], str)) for f in 簿.事實)) if (人, 物) in 讀.見 else False
        return (r, None) if r else (None, f"{缺}{('（有起始量）' if 起 else '')}（{動} 的那幾筆{('分不出' if r is None else '')}）")
    if ' ' not in 物 and (因 := 主線.問子集未證(主線.題文正規.切句(讀.原文 or '', '舊問句前')[0], 物片, '', {o for _, o in 讀.見})):
        return (None, 因.split('】')[-1])
    if 時 == '初':
        return ([f'{簿.人號(人)}.{簿.物號(物)}@t0'], None) if (人, 物) in 讀.見 else (None, 缺)
    格 = 主線._帳格(讀, 人, 物) or ([f'{簿.人號(人)}.{簿.物號(o)}' for o in 讀.子帳(人, 物)] if 寬 and (人, 物) not in 讀.見 else [])
    return (格, None) if 格 else (None, 缺)

def _事件格(讀, 人, 物, 動, 給):
    簿, 句們, 形 = (讀.簿, 主線._句們(讀.原文 or ''), 主線._同動形(動))
    if (人, 物) not in 讀.見:
        return ''
    向們 = {主線._方向().get(w) for w in 形} & {'得', '失'}
    向 = 向們.pop() if len(向們) == 1 else None
    形 = 形 | set(_表()['也算'].get(動, ()))
    我, 號 = (簿.人號(人), 簿.物號(物))
    收 = 簿.人號(讀.主(給, 受=True) or 給) if 給 else None
    泛收 = 動 in 主線._泛收動詞()

    def 句(f):
        m = re.match('[A-Z](\\d+)\\.', str(f[1]))
        return int(m[1]) if m and int(m[1]) < len(句們) else None

    def 有動(f):
        return 句(f) is not None and any((re.search('\\b' + re.escape(w) + '\\b', 句們[句(f)], re.I) for w in 形))
    動帳 = [f for f in 簿.事實 if f[0] in ('移轉', '取分') and f[5] == 號 and (我 in f[3:5])]
    中 = [f for f in 動帳 if (有動(f) or (泛收 and f[4] == 我)) and (收 is None or f[4] == 收)]
    if 中 and (not 向):
        return None
    中 = [f for f in 中 if (f[4] == 我) == (向 == '得')]
    if 中:
        if any((句(f) == 句(g) for f in 中 for g in 動帳 if g not in 中)) or len({f[2] for f in 中}) != len(中):
            return None
        for i in {句(f) for f in 中}:
            if sum((句(f) == i for f in 中)) > 1 and {主線._方向().get(w.lower()) and w.lower() for w in re.findall('[a-z]+', 句們[i])} - {None} - 形:
                return None
        差 = [(f[2] - 1, f[2]) if 向 == '失' else (f[2], f[2] - 1) for f in sorted(中, key=lambda f: f[2])]
        return ' + '.join((f'({我}.{號}@t{a} - {我}.{號}@t{b})' for a, b in 差))
    格 = f'{我}.{號}'
    寫 = [f for f in 簿.事實 if f[0] == '量' and f[3:5] == (我, 號) or (f[0] == '比較' and {我, 格} & set(f[3:5]) and (f[5] == 號)) or (f[0] == '加總' and f[3] == 格)]
    if not 動帳 and (not 收) and (向 == '得') and (len(寫) == 1) and (寫[0][0] == '比較') and 有動(寫[0]) and _比的是做了幾個(簿, 寫[0], 我, 號, 有動):
        return [格]
    if any((f[0] == '比較' for f in 寫)) and any((g[0] == '移轉' and g[5] == 號 and 有動(g) for g in 簿.事實)):
        return None
    return [格] if not 動帳 and (not 收) and 寫 and all((有動(f) for f in 寫)) else ''

def _比的是做了幾個(簿, 比, 我, 號, 有動) -> bool:
    他 = next((x for x in 比[3:5] if x != 我), None)
    帳 = [f for f in 簿.事實 if f[0] in ('移轉', '取分') and f[5] == 號 and (他 in f[3:5])]
    本來 = [f[5] for f in 簿.事實 if f[0] == '量' and f[3:5] == (他, 號)]
    if not 帳 or not all((f[0] == '移轉' and f[4] == 他 and (f[2] <= 比[2]) and 有動(f) for f in 帳)) or (not all((isinstance(x, str) and 簿.量角色.get(x, {}).get('預設候選') for x in 本來))):
        return False
    簿.量名.update(dict.fromkeys(本來, 0))
    return True

def _讀合計(讀, s: str, 有合計詞: bool):
    m = _對殼(_表()['殼'], s)
    if not m:
        return '不歸'
    物們 = ['dollar'] if m.get('錢') else _拆物(讀, m['物'])
    人片 = re.split(', and |, | and ', m.get('主') or '')
    時 = _時(m.get('尾') or '')
    if 時 is None or not 物們:
        return '不歸'
    if not 有合計詞:
        if len(人片) < 2 and (len(物們) < 2 or (len({x.split()[-1] for x in 物們}) == 1 and all((' ' in x for x in 物們)) is False)):
            return '不歸'
        頭數 = len(re.findall('\\b' + re.escape(物們[-1].split()[-1]) + '\\b', m.get('物') or ''))
        if len(人片) > 1 or len({x.split()[-1] for x in 物們}) > 1 or 頭數 > 1:
            return '【不支援】問兩個以上的人或東西，沒寫合計詞：合計或各自分不清'
    動, 省 = ((m.get('動') or '').lower(), False)
    if not m.get('主') and (not 動) and (len(物們) == 1) and (' ' in 物們[0]):
        前, 末 = 物們[0].rsplit(' ', 1)
        帳物 = {o for _, o in 讀.見}
        if 末.lower() in 主線._方向() and 讀.物名(前) in 帳物 and (讀.物名(物們[0]) not in 帳物):
            物們, 動, 省 = ([前], 末.lower(), True)
    物們 = _攤成小類(讀, 物們, 動)
    if m.get('主'):
        人們, 缺 = _誰們(讀, m['主'], 物們, 動)
    else:
        人們, 缺 = _有的人(讀, 物們, 動)
        if 省 and len(人們) > 1:
            return f"【不支援】問 {物們[0]} {動} 的合計，沒說是 {'、'.join(人們)} 哪一個的"
        缺 = 缺 or (None if 人們 else f"{'、'.join(物們)}（沒有人有）")
    if 缺:
        return f'【關係讀錯】問合計，缺 {缺} 的帳' + _懸著(讀)
    格們, 缺們 = ([], [])
    for p in 人們:
        各 = [_格(讀, p, w, 動, *時, 寬=len(人們) > 1) for w in 物們]
        if len(物們) > 1 and len(人們) > 1 and any((g for g, _ in 各)):
            各 = [x for x in 各 if x[0]]
        格們 += [g for g, _ in 各 if g]
        缺們 += [q for g, q in 各 if not g]
    if 缺們:
        return f"【關係讀錯】問合計，缺 {'、'.join(缺們)} 的帳" + _懸著(讀)
    讀.簿.問 = _加起來(讀, 格們)
    if 讀.簿.問 in 讀.簿.量角色:
        讀.簿.量角色[讀.簿.問].update({'文': s, '角色': '所求·合計'})
    return None

def _讀差(讀, s: str):
    d = _表()
    m = _對殼(d['差殼'], s)
    if not m:
        return '不歸'
    向, 二 = (d['比較詞'][m['比'].lower()], m.get('二') or '')
    時 = _時(m.get('尾') or '')
    if 時 is None:
        return '不歸'
    物 = m['物']
    動 = (m.get('動') or '').lower()
    if m.get('主') and (not 讀.見):
        return '不歸'
    if 二 and (not m.get('主')):
        甲有, 乙有 = (_有的人(讀, _拆物(讀, x), '')[0] for x in (物, 二))
        if 甲有 != 乙有:
            return f"【關係讀錯】問差，有 {物} 的是 {'、'.join(甲有) or '沒人'}、有 {二} 的是 {'、'.join(乙有) or '沒人'}，不是同一批" + _懸著(讀)
        甲, 乙 = (('', 物, '', 時), ('', 二, '', 時))
    elif not 二:
        他 = sorted({p for p, o in 讀.見 if p and p != '外' and (o == 讀.物名(物))} - {讀.主(m['主'])})
        if len(他) != 1 or not any((o == 讀.物名(物) and p == 讀.主(m['主']) for p, o in 讀.見)) or getattr(讀, '未知事件', None):
            return '不歸'
        甲, 乙 = ((m['主'], 物, 動, 時), (他[0], 物, 動, 時))
    else:
        甲 = (m['主'], 物, 動, 時)
        t = _對殼(d['than後'], 二)
        二是人 = bool(t) and (_是人(讀, t['主']) or bool(t.get('動')))
        if 二是人:
            時二 = _時(t.get('尾') or '')
            if 時二 is None:
                return '不歸'
            主二 = m['主'] if t['主'].lower() in 主線._主代們() and _是人(讀, m['主']) and (t.get('動') or t.get('尾')) else t['主']
            動二 = (t.get('動') or '').lower() or ('have' if t.get('尾') else 動)
            if 時二[0] == '初' and (not t.get('動')) and (not m.get('尾')) and (主二 != m['主']):
                if not re.match('(?i)how (?:many|much) .+? did ', s):
                    return '【不支援】問差：起初是只說一個人還是兩個人都是，分不清'
                甲 = (*甲[:3], 時二)
            乙 = (主二, 物, 動二, 時二)
        else:
            乙 = (m['主'], 二, 動, 時)
    邊 = []
    for 主, 物片, v, 何時 in (甲, 乙):
        g, 缺 = _一邊(讀, 主, 物片, v, 何時)
        if 缺:
            return f'【關係讀錯】問差，缺 {缺} 的帳' + _懸著(讀)
        邊.append(g)
    大, 小 = 邊 if 向 > 0 else 邊[::-1]
    簿 = 讀.簿
    if '@' in 大 + 小 or '(' in 大 + 小:
        簿.問 = f'({大}) - ({小})'
        return None
    名 = 簿.新量名('d')
    簿.量名[名] = None
    簿.事實.append(('加總', f'Q.{len(簿.事實) + 1}', 讀.t, 大, [小, 名]))
    簿.量角色[名] = {'句': -1, '文': s, '角色': '所求·差', '由': []}
    簿.問 = 名
    return None

def _是人(讀, 片: str) -> bool:
    return 片.lower() in 主線._主代們() | {'him', 'her', 'them'} or 片[:1].isupper() or any((q and q.lower().split()[-1] == 片.lower().split()[-1] for q, _ in 讀.見))

def _一邊(讀, 主, 物片, 動, 時) -> tuple:
    物們 = _拆物(讀, 物片)
    if 主:
        人們, 缺 = _誰們(讀, 主, 物們, 動)
    else:
        人們, 缺 = _有的人(讀, 物們, 動)
        缺 = 缺 or (None if 人們 else 物片)
    if 缺:
        return ('', 缺)
    格們 = []
    for p in 人們:
        for w in 物們:
            g, q = _格(讀, p, w, 動, *時)
            if not g:
                return ('', q)
            格們.append(g)
    return (_加起來(讀, 格們), None)

def _加起來(讀, 格們: list) -> str:
    if all((isinstance(g, list) for g in 格們)):
        return 主線._合計名(讀, [c for g in 格們 for c in g])
    return ' + '.join((主線._合計名(讀, g) if isinstance(g, list) else g for g in 格們))

def _懸著(讀) -> str:
    文 = [str(讀.簿.量角色.get(x, {}).get('文') or 讀.簿.量名.get(x) or x) for x in sorted(getattr(讀, '未接', None) or ())]
    return f"；沒接上主人的數：{'、'.join(文)}" if 文 else ''
