# -*- coding: utf-8 -*-
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
V4 = MOD / '網路讀題' / 'Kaggle' / 'v4句到卡'
快取檔 = HERE / 'v4預測快取.jsonl'

def 正句(s):
    return ' '.join(str(s).split()).lower()
_訓練題 = None
_預測 = None

def 訓練題號():
    global _訓練題
    if _訓練題 is None:
        _訓練題 = {json.loads(l)['pid'] for l in (V4 / '資料' / 'train.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}
    return _訓練題

def _句(prompt):
    return prompt.split('\nSentence: ', 1)[1].split('\nCards:')[0]

def 預測表():
    global _預測
    if _預測 is None:
        _預測 = {}
        提示 = {}
        for f in ('dev.jsonl', 'v2.jsonl'):
            for l in (V4 / '資料' / f).read_text(encoding='utf-8').splitlines():
                if l.strip():
                    r = json.loads(l)
                    提示[f[:-6], r['pid'], r['n']] = _句(r['prompt'])
        for l in (V4 / '輸出' / 'pred_15B.jsonl').read_text(encoding='utf-8').splitlines():
            if not l.strip():
                continue
            p = json.loads(l)
            if p['set'] not in ('dev', 'v2'):
                continue
            s = 提示.get((p['set'], p['pid'], p['n']))
            if s is not None:
                _預測[p['pid'], 正句(s)] = [x for x in p['pred'].split('\n') if x.strip()]
        if 快取檔.exists():
            for l in 快取檔.read_text(encoding='utf-8').splitlines():
                if l.strip():
                    r = json.loads(l)
                    _預測.setdefault((r['題'], 正句(r['句'])), [x for x in r['pred'].split('\n') if x.strip()])
    return _預測
_字數 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_字數.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'thousand': 1000, 'dozen': 12, 'half': 2, 'twice': 2, 'thrice': 3, 'double': 2, 'triple': 3, 'once': 1, 'quarter': 4, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6})

def 句中數(句):
    s = 句.lower().replace(',', '')
    out = {int(float(x)) for x in re.findall('\\d+(?:\\.\\d+)?', s) if float(x) == int(float(x))}
    out |= {v for w, v in _字數.items() if re.search(f'\\b{w}\\b', s)}
    for a, b in re.findall('(\\d+)\\s*/\\s*(\\d+)', s):
        out |= {int(a), int(b)}
    return out

def 卡中整數(lines):
    out = set()
    for l in lines:
        for x in re.findall('(?<![\\w.])\\d+(?![\\w.]|/\\d)', l):
            out.add(int(x))
    return out

def 外來數(句, lines):
    return sorted((n for n in 卡中整數(lines) - 句中數(句) if n not in (0, 1)))

def 讀_v4(句, q, n, 全句, 題號=None, 守門=True):
    if 題號 is None:
        return []
    if 題號 in 訓練題號():
        return []
    out = 預測表().get((題號, 正句(句)))
    if not out:
        return []
    if 守門 and 外來數(句, out):
        return []
    return list(out)

def 補跑(句們, bs=8):
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer
    base = 'Qwen/Qwen2.5-1.5B-Instruct'
    tok = AutoTokenizer.from_pretrained(base, padding_side='left')
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    m = AutoModelForCausalLM.from_pretrained(base, torch_dtype=torch.float16).to('cuda')
    m = PeftModel.from_pretrained(m, '__internal__/reader354_card4_15B').eval()
    done = set(預測表())
    todo = [x for x in 句們 if (x[0], 正句(x[2])) not in done and x[0] not in 訓練題號()]
    todo.sort(key=lambda x: len(x[1]))
    print('補跑', len(todo), '句', flush=True)
    with open(快取檔, 'a', encoding='utf-8') as f, torch.no_grad():
        for k in range(0, len(todo), bs):
            part = todo[k:k + bs]
            ps = [f"Problem: {' '.join(q.split())}\nSentence: {' '.join(s.split())}\nCards:\n" for _, q, s in part]
            e = tok(ps, return_tensors='pt', padding=True, add_special_tokens=False, truncation=True, max_length=448).to('cuda')
            o = m.generate(**e, max_new_tokens=200, do_sample=False, pad_token_id=tok.pad_token_id)
            seq = o[:, e['input_ids'].shape[1]:]
            for j, (pid, q, s) in enumerate(part):
                t = seq[j].tolist()
                cut = next((i for i, x in enumerate(t) if x in (tok.eos_token_id, tok.pad_token_id)), len(t))
                f.write(json.dumps({'題': pid, '句': s, 'pred': tok.decode(t[:cut], skip_special_tokens=True).strip()}, ensure_ascii=False) + '\n')
            f.flush()
            if k % (bs * 10) == 0:
                print(f'  {k + len(part)}/{len(todo)}', flush=True)
if __name__ == '__main__' and sys.argv[1:2] == ['補跑']:
    src = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))
    補跑([tuple(x) for x in src], bs=int(sys.argv[3]) if len(sys.argv) > 3 else 8)
