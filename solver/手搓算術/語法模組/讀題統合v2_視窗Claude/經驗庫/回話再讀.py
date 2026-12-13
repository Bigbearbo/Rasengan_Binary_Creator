# -*- coding: utf-8 -*-
import sys, json, re, zipfile, time, random, collections
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
V2 = HERE.parent
GM = V2.parent
sys.path[:0] = [str(HERE), str(V2), str(GM), str(GM / '資訊句'), '__internal__/三方討論']
import 判讀題 as P
import 回饋修正 as FB
import 閱讀測驗_叫模型_Claude代跑 as AD
import 隱私篩
模型 = 'qwen/qwen3.8-27b'
ZIP = '__internal__/視窗AI(APP)用\\20261127_給視窗GPT_世界引擎輸入包_資訊句.zip'
R1 = HERE / '回覆_qwen3.8-27b.jsonl'
PACK = HERE / '讀題包_盲寫25.jsonl'
OUT = HERE / '回覆_回話_qwen3.8-27b.jsonl'
RES = HERE / '結果_回話_qwen3.8-27b.json'
回合上限 = 2

def 讀jsonl(p):
    return [json.loads(l) for l in Path(p).read_text(encoding='utf-8-sig').splitlines() if l.strip()] if Path(p).exists() else []

def 卡行(txt):
    out = []
    for x in str(txt or '').splitlines():
        if not re.match('\\s*[a-z_]+\\(', x):
            continue
        m = re.match('\\s*(.*?\\)\\.?)\\s*(?:".*")?\\s*(?:#(\\d+))?\\s*$', x.strip())
        if m and m.group(2):
            b = m.group(1)
            out.append((int(m.group(2)), b if b.endswith('.') else b + '.'))
    return out

def 判(txt):
    ls = [l.strip() for l in str(txt or '').splitlines() if re.match('\\s*[a-z_]+\\(', l)]
    ps = P.J.parse(ls) if ls else []
    return P.C.答(ps, 開=P.C.寬) if ps else {'status': '拒', 'reason': '沒有可解析的行', 'value': None}

def 回話(sents, txt, a):
    lines = 卡行(txt)
    parts = []
    try:
        e, rows, fix = FB._評全(sents, lines)
        items = FB.指正(sents, lines, e, rows) if e['status'] != 'ok' else []
    except Exception as ex:
        items = []
    for d in items:
        parts.append(f'''Sentence #{d['n']}: "{d['原文']}"\n  your line(s): ''' + ' | '.join(d['行']) + '\n  problem: ' + ' ; '.join(d['問題']))
    parts.append('Program check: ' + P.回饋(a.get('reason') or ''))
    plain = []
    for n, b in lines:
        try:
            plain.append(f'  #{n}: ' + FB.白話(b))
        except Exception:
            plain.append(f'  #{n}: {b}')
    parts.append('What the program understood from your lines:\n' + '\n'.join(plain))
    return '\n'.join(parts)

def 提示(原prompt, txt, 話):
    return 原prompt + '\n\n---\nYour previous answer for the problem above:\n' + txt.strip() + '\n\nA program read your lines and reports:\n' + 話 + '\n\nRewrite the WHOLE answer for this problem: same line format (one fact per line, ending with the quoted source sentence and #n), same concepts, exactly one ask(...). Fix the problems pointed out; keep lines that were fine. Use only numbers written in the text. Output only the lines.'

def 叫(prompt):
    ok, _, why = 隱私篩.check(prompt, max_len=14000)
    if not ok:
        print('隱私篩不送', why)
        return None
    for k in range(30):
        try:
            time.sleep(random.uniform(2.5, 5))
            c, fin, u = AD.groq(prompt, 模型, 700)
            return c
        except Exception as e:
            print('失敗', repr(e)[:100], flush=True)
            time.sleep(150)
    return None

def 跑():
    probs = {d['id']: d['sentences'] for d in (json.loads(l) for l in zipfile.ZipFile(ZIP).open('problems.jsonl'))}
    pack = {r['key']: r['prompt'] for r in 讀jsonl(PACK)}
    第一 = {r['key']: r['answer'] for r in 讀jsonl(R1)}
    done = {(r['key'], r['回合']): r for r in 讀jsonl(OUT)}
    for key, txt in 第一.items():
        pid = key.split('|')[0]
        assert pid.startswith('train-')
        cur = txt
        for k in (1, 2):
            a = 判(cur)
            if a['status'] == 'ok':
                break
            if (key, k) in done:
                cur = done[key, k]['answer']
                continue
            話 = 回話(probs[pid], cur, a)
            new = 叫(提示(pack[key], cur, 話))
            if new is None:
                break
            row = {'key': key, '回合': k, 'answer': new, '回話': 話}
            with open(OUT, 'a', encoding='utf-8') as f:
                f.write(json.dumps(row, ensure_ascii=False) + '\n')
            print(key, k, 判(new)['status'], flush=True)
            cur = new

def 評():
    gold = json.load(zipfile.ZipFile(ZIP).open('gold.json'))
    第一 = {r['key']: r['answer'] for r in 讀jsonl(R1)}
    回 = collections.defaultdict(dict)
    for r in 讀jsonl(OUT):
        回[r['key']][r['回合']] = r['answer']

    def 分(key, txt):
        a = 判(txt)
        g = gold[key.split('|')[0]]
        return '拒' if a['status'] != 'ok' else '對' if F(a['value']) == F(str(g).replace(',', '')) else '錯'
    逐 = {}
    for key, txt in 第一.items():
        d = {'第一輪': 分(key, txt)}
        cur, 終 = (d['第一輪'], d['第一輪'])
        for k in (1, 2):
            if cur == '對':
                break
            if k in 回[key]:
                cur = 分(key, 回[key][k])
                d[f'回合{k}'] = cur
        d['最終'] = cur
        逐[key] = d
    統 = {}
    for 臂 in ('無經驗', '有經驗'):
        ks = [k for k in 逐 if k.endswith('|' + 臂)]
        統[臂] = {'第一輪': dict(collections.Counter((逐[k]['第一輪'] for k in ks))), '加回話': dict(collections.Counter((逐[k]['最終'] for k in ks))), '救回': [k.split('|')[0] for k in ks if 逐[k]['第一輪'] != '對' and 逐[k]['最終'] == '對'], '掉對': [k.split('|')[0] for k in ks if 逐[k]['第一輪'] == '對' and 逐[k]['最終'] != '對'], '新錯': [k.split('|')[0] for k in ks if 逐[k]['第一輪'] != '錯' and 逐[k]['最終'] == '錯']}
    RES.write_text(json.dumps({'統計': 統, '逐題': 逐}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(統, ensure_ascii=False))
if __name__ == '__main__':
    FB.setup()
    if '--跑' in sys.argv:
        跑()
    if '--判' in sys.argv:
        評()
