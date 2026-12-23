# -*- coding: utf-8 -*-
import re
_問二主 = re.compile('(?i)\\b(?:do|did|does|are|have|had|will|can) (?P<甲>[^.?]+?),? and (?P<乙>[^,.?]+?) (?:have|has|own|hold|contain|get|make|spend|weigh|sell|eat|collect|read|buy|pick)\\b(?:[^?.]|\\.\\d)*\\?\\s*$')
_合計 = re.compile('(?i)\\b(?:in total|in all|altogether|together|combined|total)\\b')
_帳 = re.compile('(人集合[A-Z]\\d*)\\.')
_字 = re.compile('[A-Za-z]+')
_虛 = {'the', 'a', 'an', 'both', 'his', 'her', 'their'}

def _同(片: str, 名: str) -> bool:
    片詞 = [w.lower() for w in _字.findall(片) if w.lower() not in _虛]
    名詞 = [w.lower() for w in _字.findall(名) if w.lower() not in _虛]
    return bool(片詞 and 名詞) and (片詞[-len(名詞):] == 名詞 or 名詞[-len(片詞):] == 片詞)

def _直接加的(題: str, 行們: list, 名: dict, 問: str, 問們: list, 各: list) -> str | None:
    加 = [m[1].split(',') for l in 行們 if (m := re.match(f'\\S+ 加總\\({re.escape(問)}\\s*,(.+)\\)$', l))]
    if len(加) != 1:
        return None
    格們 = [x.strip() for x in 加[0]]
    if (重 := next((x for x in 格們 if _帳.match(x) and 格們.count(x) > 1), None)):
        return f'【出口】合計把 {重} 加了兩次'
    員們 = [(_帳.match(x.strip()) or [None, None])[1] for x in 加[0]]
    if not all((k in 名 for k in 員們)):
        return None
    要 = set().union(*各)
    for k in 員們:
        末 = (_字.findall(名[k]) or [''])[-1]
        大 = 末.capitalize()
        if k not in 要 and 末 and re.search(f'\\b{大}\\b', 題) and (not re.search(f'\\b{末.lower()}\\b', 題)):
            return f"【出口】問 {'、'.join(問們)} 合計，表上加到了 {名[k]}"
    漏 = [x for x, ks in zip(問們, 各) if not ks & set(員們)]
    if 漏 and len(問們) > 2 and (set(員們) <= 要):
        return f"【出口】問 {'、'.join(問們)} 合計，表上沒加 {'、'.join(漏)}"
    return None
_問價 = re.compile('(?i)\\bhow much (?:do|does|did|will|would) (?:an?|one|each|the) ([a-z]+(?: [a-z]+)?) cost\\?\\s*$')
_問單位的 = re.compile('(?i)\\bhow many [a-z]+ of ([a-z]+(?: [a-z]+)?) (?:do|does|did|are|is|were|was|will|would|can)\\b[^?]*\\?\\s*$')

def _問一種答全部(題: str, 行們: list) -> str | None:
    if not (m := (_問價.search(題) or _問單位的.search(題))):
        return None
    import 大類小類
    import 詞形
    單 = lambda w: 詞形.單數(w.lower()) if hasattr(詞形, '單數') else re.sub('s$', '', w.lower())
    物 = 單(m[1].split()[-1])
    if 物 in ('them', 'it', 'these', 'those', 'item', 'thing', 'total'):
        return None
    問 = next((l[2:].strip() for l in 行們 if l.startswith('問 ')), '')
    待, 見, 總們 = ([問], {問}, [])
    while 待:
        v = 待.pop()
        for l in 行們:
            if (a := re.match(f'\\S+ 加總\\({re.escape(v)}\\s*,(.+)\\)$', l)):
                新 = [x.strip() for x in a[1].split(',')]
            elif (a := re.match(f'\\S+ 比較\\((\\S+), {re.escape(v)}, \\S+, 倍 換\\)$', l)):
                新 = [a[1]]
            elif re.match(f'\\S+ 率\\({re.escape(v)}\\s*,', l):
                總們.append(v)
                continue
            else:
                continue
            待 += [x for x in 新 if x not in 見]
            見 |= set(新)
    份 = len(set(總們)) or sum(('重複(' in l and m_物 in l for l in 行們)) if (m_物 := (re.search('\\.(物\\d+)', 問) or [None, None])[1]) else len(set(總們))
    if 份 < 2:
        return None
    身 = re.split('(?<=[.?!])\\s+', 題.strip())[:-1]
    身詞 = {單(w) for s in 身 for w in _字.findall(s)}
    import 共用線_價目
    if any((w != 物 and 大類小類._是一種(w, 物) for w in 身詞)) or (物 not in 身詞 and re.fullmatch('|'.join(共用線_價目._表['統稱']), m[1].split()[-1].lower())):
        return None
    return f'【出口】問的只是 {m[1]}，表上把 {份} 種加在一起' if 物 in 身詞 else f'【出口】題目沒說過 {m[1]}，表上卻拿別的東西加起來'

def 查(題: str, 表) -> str | None:
    if isinstance(表, str) and (因 := _問一種答全部(題, [l.split('#')[0].strip() for l in 表.splitlines()])):
        return 因
    m = _問二主.search(題.strip())
    if not m or not _合計.search(m[0]) or (not isinstance(表, str)):
        return None
    行們 = [l.split('#')[0].strip() for l in 表.splitlines()]
    名 = {x[1]: x[2].strip() for l in 行們 if (x := re.match('名 (人集合[A-Z]\\d*) = ([^;]+)', l))}
    問們 = [x.strip() for x in m['甲'].split(',') if x.strip()] + [m['乙'].strip()]
    各 = [{k for k, v in 名.items() if _同(x, v)} for x in 問們]
    if not all(各):
        return None
    問 = next((l[2:].strip() for l in 行們 if l.startswith('問 ')), '')
    if (因 := _直接加的(題, 行們, 名, 問, 問們, 各)):
        return 因
    到, 待 = (set(_帳.findall(問)), [w for w in re.findall('[\\w一-鿿]+', 問)])
    見 = set(待)
    while 待:
        v = 待.pop()
        for l in 行們:
            if l.startswith(('名 ', '量 ', '問 ')) or '(' not in l or v not in re.findall('[\\w一-鿿]+', l) or v.startswith(('人集合', '物', 't')):
                continue
            到 |= set(_帳.findall(l)) | set(re.findall('人集合[A-Z]\\d*', l))
            新 = {w for w in re.findall('[\\w一-鿿]+', l.split('(', 1)[1]) if re.match('[a-z一-鿿]+\\d+$', w)} - 見
            見 |= 新
            待 += 新
    if len(到) >= 2:
        return None
    return f"【出口】問 {'、'.join(問們)} 合計，表上只算到一個"
