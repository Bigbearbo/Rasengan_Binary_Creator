# -*- coding: utf-8 -*-
import re
_問二主 = re.compile('(?i)\\b(?:do|did|does|are|have|had|will|can) (?P<甲>[^,?]+?) and (?P<乙>[^,?]+?) (?:have|has|own|hold|contain|get|make|spend|weigh|sell|eat|collect|read|buy|pick)\\b[^?]*\\?\\s*$')
_合計 = re.compile('(?i)\\b(?:in total|in all|altogether|together|combined|total)\\b')
_帳 = re.compile('(人集合[A-Z]\\d*)\\.')
_字 = re.compile('[A-Za-z]+')
_虛 = {'the', 'a', 'an', 'both', 'his', 'her', 'their'}

def _同(片: str, 名: str) -> bool:
    片詞 = [w.lower() for w in _字.findall(片) if w.lower() not in _虛]
    名詞 = [w.lower() for w in _字.findall(名) if w.lower() not in _虛]
    return bool(片詞 and 名詞) and (片詞[-len(名詞):] == 名詞 or 名詞[-len(片詞):] == 片詞)

def 查(題: str, 表) -> str | None:
    m = _問二主.search(題.strip())
    if not m or not _合計.search(m[0]) or (not isinstance(表, str)):
        return None
    行們 = [l.split('#')[0].strip() for l in 表.splitlines()]
    名 = {x[1]: x[2].strip() for l in 行們 if (x := re.match('名 (人集合[A-Z]\\d*) = ([^;]+)', l))}
    if not all((any((_同(m[k], v) for v in 名.values())) for k in ('甲', '乙'))):
        return None
    問 = next((l[2:].strip() for l in 行們 if l.startswith('問 ')), '')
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
    return f"【出口】問 {m['甲'].strip()} 和 {m['乙'].strip()} 合計，表上只算到一個"
