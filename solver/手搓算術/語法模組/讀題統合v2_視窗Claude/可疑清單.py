# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 略過名詞化 as Z
_尾 = ' Answer with words copied from the text, or UNKNOWN.'

def _點(n, s, 類, 片段, 來源, 問=None, 候選=None):
    return {'句號': n, '原句': s, '類': 類, '片段': 片段, '候選': 候選 or [], '來源': 來源, '可問': bool(問), '問': 問 or []}

def _找句(sents, frag):
    f = str(frag).strip()
    if not f:
        return []
    rx = re.compile('(?<![\\d./])' + re.escape(f) + '(?![\\d/]|\\.\\d)') if re.fullmatch('[\\d./%$-]+', f) else re.compile(re.escape(f), re.I)
    return [i for i, s in enumerate(sents, 1) if rx.search(s)]

def _問數(s, n):
    return [f'In the sentence "{s}", {n} is the number of what?' + _尾, f'Read: "{s}" What thing does the number {n} count or measure?' + _尾]

def _從多路(多路):
    out = []
    for r in (多路 or {}).get('逐句', []):
        if r.get('判') == '衝突':
            cand = [{'路': k, '讀': v} for k, v in r['路'].items()]
            opts = ' '.join((f"({chr(65 + i)}) {'; '.join(c['讀'])}" for i, c in enumerate(cand)))
            out.append(_點(r['句號'], r['原句'], '衝突', '', '逐句多路', 候選=cand, 問=[f'''Sentence: "{r['原句']}" Which reading says the same thing? {opts} ({chr(65 + len(cand))}) none of these. Answer with one letter.''', f'''Sentence: "{r['原句']}" State who has or changes what, and by how much.''' + _尾]))
        elif r.get('判') == '沒讀出':
            out.append(_點(r['句號'], r['原句'], '未讀句', '', '逐句多路', 問=[f'''Sentence: "{r['原句']}" Does this sentence give or change any amount? Answer YES or NO, then copy the amount words.''', f'''Sentence: "{r['原句']}" Who is it about, and what number goes with what thing?''' + _尾]))
    return out
_UNREAD = re.compile('^unread\\((?:"((?:[^"\\\\]|\\\\.)*)"|([^,]*)),\\s*"?(.*?)"?\\)\\.?\\s*(?:"|$)', re.S)

def _從讀法(lines, sents):
    out = []
    for l in lines or []:
        if not l.startswith('unread('):
            continue
        m = _UNREAD.match(l)
        if not m:
            continue
        s = (m.group(1) or m.group(2) or '').replace('\\"', '"').strip()
        why = m.group(3).strip()
        k = re.search('#(\\d+)\\s*$', l)
        n = int(k.group(1)) if k else sents.index(s) + 1 if s in sents else None
        kind, _, frag = why.partition('：')
        if kind == '數字無出處':
            q = [f'Sentence: "{s}" Which numbers are written in this sentence? Copy them exactly, or answer NONE.', f'Sentence: "{s}" Does this sentence itself contain the number {frag}? Answer YES or NO.']
        elif kind == '角色無出處':
            q = [f'Sentence: "{s}" Who is doing the action here? Answer with a name from the problem, or UNKNOWN.', f'In "{s}", who does the pronoun or subject refer to? Answer with a name from the problem, or UNKNOWN.']
        elif kind == '數字與單位不符':
            num = frag.split()[0] if frag else ''
            q = _問數(s, num)
        elif kind.startswith('skip'):
            q = [f'Sentence: "{s}" Does any number here change an amount the question asks about? Answer YES or NO, then copy the words.', f'Sentence: "{s}" Is this sentence only background, or does it give a needed quantity? Answer BACKGROUND or NEEDED.']
        elif kind == 'no ask target' or kind == '純字面運算':
            q = [f'Question: "{s}" What quantity is being asked for?' + _尾, f'Question: "{s}" The answer is a number of what, and for whom?' + _尾]
        else:
            q = [f'Sentence: "{s}" Who is it about, and what number goes with what thing?' + _尾, f'Sentence: "{s}" Does this sentence give or change any amount? Answer YES or NO, then copy the amount words.']
        out.append(_點(n, s, '讀法未讀：' + kind[:10], frag, '讀法', 問=q))
    return out
_缺口 = ('解題器', '資料不足', '找不到量', '概念未支援', '產出鏈不明', '缺值', '找不到目標', '所求不明', '營收缺', '所求加總找不到量', '預設值只收', '所求是每單位', '沒有問題句', '問題句不只一個', '列舉無出處', '未讀跟所求有關')
_略 = ('LLM 失敗', '無讀取成功')

def _從拒因(reasons, sents):
    out = []
    qn = next((i for i in range(len(sents), 0, -1) if sents[i - 1].strip().endswith('?')), len(sents))
    for r in reasons or []:
        r = str(r)
        if r.startswith(_略) or r.startswith('未讀跟所求有關'):
            continue
        kind, _, rest = r.partition('：')
        if kind == '有字面數沒用到':
            for num in [x.strip() for x in rest.split(',') if x.strip()]:
                ns = _找句(sents, num.lstrip('-'))
                if ns:
                    for n in ns[:2]:
                        out.append(_點(n, sents[n - 1], '數字沒用到', num, '程式腦', 問=_問數(sents[n - 1], num.lstrip('-'))))
                else:
                    out.append(_點(None, '', '數字沒用到', num, '程式腦'))
        elif kind == '比例份基準不明':
            m = re.search('[：:]\\s*([A-Z].*)$', rest)
            s = m.group(1).strip() if m else ''
            n = sents.index(s) + 1 if s in sents else None
            out.append(_點(n, s, '比例基準', rest[:40], '程式腦', 問=[f'Sentence: "{s}" Is the fraction or percent taken of the ORIGINAL amount or of what REMAINS at that point? Answer ORIGINAL, REMAINING or UNKNOWN.', f'Sentence: "{s}" The fraction or percent is a part of which amount?' + _尾] if s else None))
        elif kind == '週期事件只算一次':
            m = re.search('原文「(.+?)」：(.*)$', rest)
            w, s = (m.group(1), m.group(2).strip()) if m else ('', '')
            n = sents.index(s) + 1 if s in sents else None
            out.append(_點(n, s, '週期', w, '程式腦', 問=[f'Sentence: "{s}" Does "{w}" mean the amount happens again every period? Answer YES or NO.', f'Over the time the question asks about, how many times does the "{w}" amount in "{s}" occur? Answer with a number or UNKNOWN.'] if s else None))
        elif kind == '語意' and ('before' in rest or '之前' in rest):
            s = sents[qn - 1]
            out.append(_點(qn, s, '所求時點', rest[:40], '程式腦', 問=[f'Question: "{s}" Is it asking for the amount BEFORE the changes or AFTER them? Answer BEFORE or AFTER.', f'Question: "{s}" At what moment in the story is the asked amount measured?' + _尾]))
        elif kind in ('指代找不到', '指代不唯一', '指稱不明'):
            out.append(_點(None, '', '指代', rest[:60], '程式腦'))
        elif kind in ('答案為負', '非整數答案', '單位不符', '語意'):
            out.append(_點(None, '', '答案可疑：' + kind, rest[:60], '程式腦'))
        elif kind.startswith(_缺口):
            out.append(_點(None, '', '程式缺口：' + kind[:8], rest[:60], '程式腦'))
        else:
            out.append(_點(None, '', '其他：' + kind[:8], rest[:60], '程式腦'))
    return out

def _從摺(sents):
    out = []
    counted = {}
    for i, s in enumerate(sents, 1):
        for w in re.findall('\\d[\\d,./]*\\s+(?:[a-z-]+\\s+)?([a-z]{3,})', s.lower()):
            counted.setdefault(w.rstrip('s'), set()).add(i)
    for i, s in enumerate(sents, 1):
        if s.strip().endswith('?'):
            continue
        for 類, frag in Z.摺(s)[1]:
            head = frag.lower().split()[-1].rstrip('s')
            if counted.get(head, set()) - {i} or (類 == '去處' and re.search('\\d[\\d,./]*\\s+\\w+\\s+' + re.escape(frag), s)):
                out.append(_點(i, s, '摺疑', frag, '略過名詞化', 問=[f'Sentence: "{s}" Is "{frag}" only background (where/why), or is it part of a quantity or rate? Answer BACKGROUND or QUANTITY.', f'Sentence: "{s}" If the words "{frag}" were removed, would any number change its meaning? Answer YES or NO.']))
    return out

def _從漏數(lines, sents):
    if not lines:
        return []
    formal = ' '.join((l.split(' "')[0] for l in lines if not l.startswith('unread(')))
    if any((l.startswith('unread(') for l in lines)):
        return []
    fn = set(re.findall('\\d+(?:\\.\\d+)?', formal.replace(',', '')))
    out = []
    for i, s in enumerate(sents, 1):
        for n in re.findall('\\d[\\d,]*(?:\\.\\d+)?', s):
            v = n.replace(',', '').rstrip('.')
            alt = {v, v.rstrip('0').rstrip('.') if '.' in v else v}
            if not alt & fn and (not any((abs(float(x) - float(v)) < 1e-09 for x in fn))):
                out.append(_點(i, s, '數字沒進讀法', v, '讀法對原文', 問=_問數(s, n)))
    return out

def 收集(q, sents, 多路=None, 讀法=None, 程式腦拒因=None, 摺=True):
    pts = _從多路(多路) + _從讀法(讀法, sents) + _從拒因(程式腦拒因, sents) + _從漏數(讀法, sents) + (_從摺(sents) if 摺 else [])
    seen, out = (set(), [])
    for p in pts:
        k = (p['句號'], p['類'], p['片段'])
        if k not in seen:
            seen.add(k)
            out.append(p)
    return out
