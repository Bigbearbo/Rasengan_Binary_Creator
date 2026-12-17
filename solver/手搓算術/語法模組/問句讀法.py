# -*- coding: utf-8 -*-
import json
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_檔 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '英文階梯', '概念表_分', '問句殼.jsonl')
_表 = None

def 載():
    global _表
    if _表 is None:
        殼們, 詞 = ([], {})
        with open(_檔, encoding='utf-8') as f:
            for L in f:
                if not L.strip():
                    continue
                d = json.loads(L)
                if '殼' in d:
                    殼們.append((d['殼'], d['運算']))
                for k in ('泛詞', '份詞', '合計詞', '末詞', '起詞'):
                    if k in d:
                        詞[k] = d[k]
        殼們.sort(key=lambda x: -len(x[0]))
        _表 = {'殼們': 殼們, **詞}
    return _表
_虛 = {'are', 'is', 'were', 'was', 'be', 'there', 'in', 'of', 'the', 'a', 'an', 'does', 'do', 'did', 'have', 'has', 'had', 'own', 'owns', 'hold', 'holds', 'keep', 'keeps', 'get', 'gets', 'contain', 'contains', 'with', 'by', 'on', 'at', 'for', 'to', 'that', 'which', 'will', 'would', 'can', 'could', 'they', 'he', 'she', 'his', 'her', 'their', 'its', 'it', 'them', 'all', 'both', 'and', 'much', 'many', 'end', 'up', 'belonging', 'owned', 'held'}

def 拆殼(問):
    表 = 載()
    q = re.sub('\\s+', ' ', 問.strip().rstrip('?').strip())
    for 殼, 運 in 表['殼們']:
        if q.lower().startswith(殼 + ' '):
            return (運, q[len(殼) + 1:])
    return (None, None)

def 讀描述(描述):
    表 = 載()
    d = ' ' + 描述 + ' '
    合計 = any((re.search('\\b' + re.escape(w) + '\\b', d, re.I) for w in 表.get('合計詞', [])))
    for w in 表.get('合計詞', []):
        d = re.sub('\\b' + re.escape(w) + '\\b', ' ', d, flags=re.I)
    時 = '末'
    if any((re.search('\\b' + re.escape(w) + '\\b', d, re.I) for w in 表.get('起詞', []))):
        時 = '起'
    for w in 表.get('起詞', []) + 表.get('末詞', []):
        d = re.sub('\\b' + re.escape(w) + '\\b', ' ', d, flags=re.I)
    每 = None
    份 = '|'.join(map(re.escape, 表.get('份詞', [])))
    m = re.search("\\b(?:1|one|a|an|each|every) ([a-z]+)'s (?:" + 份 + ')\\b', d) if 份 else None
    if m:
        每, d = (m.group(1), d[:m.start()] + ' ' + d[m.end():])
    m = re.search('\\b(?:in|on|for|into) (?:each|every) ([a-z]+)\\b|\\beach ([a-z]+) (?:get|gets|receive|receives|have|has|hold|holds)\\b', d)
    if m and (not 每):
        每, d = (m.group(1) or m.group(2), d[:m.start()] + ' ' + d[m.end():])
    持 = None
    m = re.search("\\b([A-Z][a-z]+)'s\\b", d)
    if m:
        持, d = (m.group(1), d[:m.start()] + ' ' + d[m.end():])
    if not 持:
        m = re.search('\\b(?:of|in|with|belonging to|owned by|held by) ([A-Z][a-z]+|the [a-z]+)\\b', d) or re.search('\\b(?:does|do|did) ([A-Z][a-z]+|the [a-z]+|he|she|they)\\b', d)
        if m:
            持, d = (m.group(1), d[:m.start()] + ' ' + d[m.end():])
    if not 持:
        m = re.search('(?:^|\\s)(his|her|their)\\b', d, re.I)
        if m:
            持 = m.group(1).lower()
    詞們 = [w for w in re.findall('[A-Za-z]+', d) if w.lower() not in _虛 and w[:1].islower()]
    泛 = set(表.get('泛詞', []))
    實 = [w for w in 詞們 if w not in 泛 and (not re.fullmatch('(?:have|own|hold|keep|get|spend|cover|covers|need|needs|sell|sold|buy|bought)', w))]
    物 = 實[-1] if 實 else None
    修 = 實[-2] if len(實) >= 2 else None
    return {'物': 物, '修': 修, '持': 持, '每': 每, '合計': 合計, '時': 時, '餘': 實[:-2]}

def _幹(w):
    import 每句出事實 as M
    return M._幹(w)

def 簿帳們(簿):
    人反 = {v: k for k, v in 簿.人.items()}
    物反 = {v: k for k, v in 簿.物.items()}
    out = set()

    def _加(人, 物):
        if 人 in 人反 and 物 in 物反 and (人反[人] not in ('*', '外')):
            out.add((人反[人], 物反[物]))
    for f in 簿.事實:
        if f[0] == '量' and len(f) > 4:
            _加(f[3], f[4])
        elif f[0] == '移轉' and len(f) > 5:
            _加(f[3], f[5])
            _加(f[4], f[5])
        elif f[0] == '比較' and len(f) > 5:
            for x in (f[3], f[4]):
                m = re.fullmatch('([^.@]+)\\.([^.@]+)(?:@.*)?', str(x))
                if m:
                    _加(m.group(1), m.group(2))
                else:
                    _加(str(x), f[5])
    return out

def 改寫(問, 讀):
    import 事實行說話 as S
    運, 描述 = 拆殼(問)
    if 運 is None:
        return (None, None)
    g = 讀描述(描述)
    if g['餘']:
        return ('拒', f"【不支援】所求描述有沒對上簿的詞：{g['餘']}（不猜）")
    合計 = g['合計'] or 運 == '合計'
    見 = sorted(set(讀.見) | 簿帳們(讀.簿))
    物 = _幹(g['物']) if g['物'] else None

    def _同物(o):
        return 物 is None or o == 物 or o.endswith(' ' + 物)
    if g['每']:
        份們 = [(y, o) for y, o in getattr(讀, '平分份', {}) if (_幹(g['每']) == y or 物 is None) and _同物(o)]
        if len(份們) != 1:
            return ('拒', f"【關係讀錯】問每份，簿上平分的格不唯一：{份們 or '沒有'}")
        y, o = 份們[0]
        import 每句出事實 as M
        if M._平分後有事(讀, (y, o)):
            return ('拒', '【不支援】平分之後每份又有事件這版不接')
        return ('改', f'How many {S.複(o)} are in each {y}?')
    持 = g['持']
    複數持 = 持 in ('they', 'their')
    if 複數持:
        持, 合計 = (None, True)
    人們 = sorted({p for p, o in 見 if _同物(o)})
    if 複數持 and len(人們) < 2:
        return ('拒', f'【關係讀錯】問句說 they／their（多人），簿上這個物只有 {人們} 有帳（不猜）')
    if 持 in ('he', 'she', 'his', 'her'):
        具 = [p for p in 人們 if p[:1].isupper()] or 人們
        if len(具) != 1:
            return ('拒', f'【關係讀錯】問句代名詞 {持} 指誰不唯一：{具}')
        持 = 具[0]
    elif 持:
        持 = re.sub('^the ', '', 持)
        if 持 not in 人們 and (not any((p == 持 for p, _ in 見))):
            return ('拒', f'【關係讀錯】問的持有者 {持} 簿上沒有帳')
    if not 持:
        if not 人們:
            return ('拒', f'【關係讀錯】問的物 {物} 簿上沒有帳')
        if len(人們) == 1:
            持 = 人們[0]
        else:
            頭們 = {o.split()[-1] for p, o in 見 if _同物(o)}
            if len(頭們) != 1:
                return ('拒', f'【關係讀錯】合計的物不唯一：{sorted(頭們)}')
            return ('改', f'How many {S.複(頭們.pop())} are there in total?')
    物們 = sorted({o for p, o in 見 if p == 持 and _同物(o)})
    頭們 = {o.split()[-1] for o in 物們}
    if not 物們:
        return ('拒', f'【關係讀錯】{持} 在簿上沒有 {物} 的帳')
    if 物 is None and len(頭們) != 1:
        return ('拒', f'【關係讀錯】{持} 有多種物（{sorted(物們)}），問句沒指定')
    頭 = 物 if 物 else 頭們.pop()
    修 = g['修'] if g['修'] and f"{g['修']} {頭}" in 物們 else None
    if g['修'] and (not 修):
        return ('拒', f"【關係讀錯】{持} 沒有 {g['修']} {頭} 這個子類帳（不猜）")
    名 = 持 if 持[:1].isupper() else 'the ' + 持
    return ('改', f"How many {(修 + ' ' if 修 else '')}{S.複(頭)} does {名} have {('at first' if g['時'] == '起' else 'now')}?")
if __name__ == '__main__':
    for q in sys.argv[1:]:
        print(拆殼(q), 讀描述(拆殼(q)[1] or ''))
