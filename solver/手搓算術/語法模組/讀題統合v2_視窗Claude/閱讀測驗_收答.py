# -*- coding: utf-8 -*-
import sys, json, re, zipfile
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import 可疑清單 as K
_停 = set('the a an of to in on at for and or is are was were it its this that with by from as be his her their she he they number amount each per every total'.split())
_選 = ('YES', 'NO', 'BEFORE', 'AFTER', 'ORIGINAL', 'REMAINING', 'BACKGROUND', 'QUANTITY', 'NEEDED', 'NONE')

def 正規(a):
    a = re.sub('[\\"\'“”.,;:!()]', ' ', str(a or '')).strip()
    return re.sub('\\s+', ' ', a)

def 判一答(a, q):
    t = 正規(a)
    if not t or re.fullmatch('(?i)unknown|ambiguous|not specified|n/?a', t):
        return ('不知道', None)
    first = t.split()[0].upper()
    if first in _選:
        rest = ' '.join(t.split()[1:])
        return ('選項', (first, rest.lower()))
    if re.fullmatch('[A-Fa-f]', t):
        return ('選項', (t.upper(), ''))
    words = [w for w in re.findall('[A-Za-z$%\\d./-]+', t.lower()) if w not in _停]
    ql = q.lower()
    if not words or any((w not in ql and w.rstrip('s') not in ql for w in words)):
        return ('作廢', t)
    return ('片段', ' '.join(words))

def 互核(x, y):
    (kx, vx), (ky, vy) = (x, y)
    if '不知道' in (kx, ky):
        return '不知道'
    if '作廢' in (kx, ky):
        return '不一致'
    if kx == ky == '選項':
        return '一致' if vx[0] == vy[0] else '不一致'
    if kx == ky == '片段':
        a, b = (set(vx.split()), set(vy.split()))
        return '一致' if a <= b or b <= a or len(a & b) * 2 >= min(len(a), len(b)) * 2 else '不一致'
    return '一致'

def 提醒句(p, a0, a1):
    s, f = (p['原句'], p['片段'])
    內容 = next((v for k, v in (a0, a1) if k == '片段'), None)
    選 = next((v[0] for k, v in (a0, a1) if k == '選項'), None)
    c = p['類']
    if c in ('數字沒用到', '數字沒進讀法') or c.startswith('讀法未讀：數字與單位'):
        return f'The number {f.split()[0]} in "{s}" is the number of: {內容}. Your reading must use it.' if 內容 else None
    if c.startswith('讀法未讀：數字無出處'):
        return f'Your reading of "{s}" used the number {f}, but that sentence only contains: {內容 or 選}. Use only numbers written in the sentence.'
    if c.startswith('讀法未讀：角色無出處'):
        return f'In "{s}" the one doing the action is: {內容}.' if 內容 else None
    if c == '比例基準':
        return f'''In "{s}" the fraction or percent is taken of the {('original amount' if 選 == 'ORIGINAL' else 'amount that remains at that point')}.''' if 選 in ('ORIGINAL', 'REMAINING') else None
    if c == '週期':
        return f'''In "{s}", "{f}" {('repeats every period; count every occurrence over the asked time span' if 選 == 'YES' else 'does not repeat')}.''' if 選 in ('YES', 'NO') else f'In "{s}", the "{f}" amount occurs {內容} times.' if 內容 else None
    if c == '所求時點':
        return f"The question asks for the amount {('before the changes' if 選 == 'BEFORE' else 'after the changes')}." if 選 in ('BEFORE', 'AFTER') else None
    if c == '摺疑':
        return f'''In "{s}", "{f}" is {('only background; ignore it' if 選 in ('BACKGROUND', 'NO') else 'part of a quantity or rate; keep it in the reading')}.''' if 選 else None
    if c == '衝突' and 選 and p['候選'] and (ord(選) - 65 < len(p['候選'])):
        return f'''Read "{s}" as: {'; '.join(p['候選'][ord(選) - 65]['讀'])}.'''
    if 內容:
        return f'About "{s}": {內容}.'
    return None
第二輪 = 'You read this math word problem into information sentences, but a checker found problems. Re-read it using the reminders, and output the COMPLETE corrected reading in the same format: every fact line again (not only the changed ones) and exactly one ask(...) line for the question, one per line, each ending with the quoted source sentence and #n. Output only the lines.\n\nProblem: {q}\n\nYour previous reading:\n{prev}\n\nReminders:\n{rem}'

def 收答(probs, 題包, 回覆):
    ans = {r['key']: r.get('answer') for r in 回覆}
    by = {}
    for r in 題包:
        by.setdefault(r['id'], set()).add(r['點'])
    P = {d['id']: d for d in probs}
    out, 統計 = ([], {'題': 0, '全一致': 0, '有不一致': 0, '有不知道': 0, '沒回': 0, '寫不出提醒': 0})
    for pid, idx in by.items():
        d = P[pid]
        pts = K.收集(d['question'], d['sentences'], 讀法=d['reads']['A'].get('lines'), 程式腦拒因=d['程式腦拒因'])
        統計['題'] += 1
        rem, bad = ([], None)
        for i in sorted(idx):
            k0, k1 = (f'{pid}|{i}|0', f'{pid}|{i}|1')
            if k0 not in ans or k1 not in ans:
                bad = '沒回'
                break
            a0, a1 = (判一答(ans[k0], d['question']), 判一答(ans[k1], d['question']))
            v = 互核(a0, a1)
            if v != '一致':
                bad = '有' + v
                break
            t = 提醒句(pts[i], a0, a1)
            if not t:
                bad = '寫不出提醒'
                break
            rem.append(t)
        if bad:
            統計[bad] += 1
            continue
        統計['全一致'] += 1
        prev = '\n'.join(d['reads']['A'].get('lines', []))
        out.append({'id': pid, '提醒': rem, 'prompt': 第二輪.format(q=d['question'], prev=prev, rem='\n'.join(('- ' + x for x in rem)))})
    return (out, 統計)
if __name__ == '__main__':
    z = zipfile.ZipFile(sys.argv[1])
    probs = [json.loads(l) for l in z.open('problems.jsonl')]
    rd = lambda p: [json.loads(l) for l in Path(p).read_text(encoding='utf-8').splitlines() if l.strip()]
    out, st = 收答(probs, rd(sys.argv[2]), rd(sys.argv[3]))
    Path(sys.argv[4]).write_text(''.join((json.dumps(r, ensure_ascii=False) + '\n' for r in out)), encoding='utf-8')
    print(json.dumps(st, ensure_ascii=False))
