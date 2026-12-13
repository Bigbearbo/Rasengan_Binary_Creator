# -*- coding: utf-8 -*-
import json
import re
import sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
CLOSED = {'代名詞': 'i you he she it we they me him her us them my your his its our their mine yours hers ours theirs myself yourself himself herself itself ourselves themselves someone somebody something anyone anybody anything everyone everybody everything nobody nothing one ones', '冠詞限定詞': 'a an the this that these those each every all some any no another other both either neither many much more most few fewer less least several such what which whose half enough own', '連接詞副詞': 'and but or so yet nor if when whenever while although though because since unless until after before once then now later first second third next last finally also still just only even however therefore thus meanwhile instead otherwise besides moreover furthermore today yesterday tomorrow tonight currently originally initially usually normally typically altogether together already again additionally overall in-total there here not never always often sometimes recently earlier eventually unfortunately fortunately luckily suddenly afterwards afterward meanwhile hence consequently similarly likewise alternatively lastly firstly secondly as how why where who whom', '情態助動詞': 'can could may might must shall should will would do does did is are was were be been being has have had let lets suppose assume given', '介系詞': 'in on at for from to of with by during over under about around between among into onto through across without within against toward towards upon off out up down past per than like near behind beside beyond after before since until along', '數詞': 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion dozen dozens half twice triple double'}

def rows():
    sys.path.insert(0, '__internal__/gsm8k-g1m3-wave68-20261125')
    sys.dont_write_bytecode = True
    import real_set_audit as R
    import evaluate as EV
    bank = HERE.parent.parent / '題集'
    src = {'GSM8K-train': EV.TRAIN, 'SVAMP': bank / 'SVAMP/SVAMP.json', 'ASDiv': bank / 'ASDiv/ASDiv.xml', 'MAWPS': bank / 'MAWPS/calc-mawps_original-splits.jsonl'}
    for name, path in src.items():
        for _, q, _ in R.rows(name, path):
            yield (name, q)

def main():
    word2cls = {}
    for cls, ws in CLOSED.items():
        for w in ws.split():
            word2cls.setdefault(w, cls)
    first, name_first, mid_cap, low = (Counter(), Counter(), Counter(), Counter())
    per_bank = Counter()
    stat = Counter()
    for bank, q in rows():
        sents = [s for s in re.split('(?<=[.?!])\\s+', ' '.join(q.split())) if s]
        mids = set()
        for s in sents:
            toks = re.findall("[A-Za-z][A-Za-z'-]*", s)
            for t in toks[1:]:
                t = re.sub("'s$", '', t)
                if t[0].isupper():
                    mids.add(t.lower())
                    mid_cap[t.lower()] += 1
                else:
                    low[t.lower()] += 1
        for s in sents:
            m = re.match("[^A-Za-z]*([A-Za-z][A-Za-z'-]*)", s)
            if not m:
                continue
            w = re.sub("'s$", '', m[1]).lower()
            first[w] += 1
            per_bank[bank] += 1
            if w in word2cls:
                stat['表'] += 1
                stat[bank + '|表'] += 1
            elif w in mids:
                stat['人名規則'] += 1
                stat[bank + '|人名規則'] += 1
                name_first[w] += 1
            else:
                stat['其他'] += 1
                stat[bank + '|其他'] += 1
    ctx = {w: {'句中大寫': mid_cap[w], '句中小寫': low[w], '類': word2cls[w]} for w in word2cls if w != 'i' and mid_cap[w] >= 2 and (mid_cap[w] >= 0.02 * (low[w] + 1))}
    for w in ('bill', 'may', 'will', 'june', 'april', 'august', 'rose', 'mark', 'penny', 'grace', 'hope', 'joy', 'summer', 'faith', 'amber', 'ruby', 'pearl', 'sky', 'dawn', 'iris', 'jack', 'pat', 'sue', 'rob', 'bob'):
        if mid_cap[w] >= 1 and w not in ctx:
            ctx[w] = {'句中大寫': mid_cap[w], '句中小寫': low[w], '類': word2cls.get(w, '一般詞／人名')}
    others = [(w, n) for w, n in first.most_common() if w not in word2cls and w not in name_first]
    total = sum(per_bank.values())
    cover = {b: {'句數': n, '表': stat[b + '|表'], '人名規則': stat[b + '|人名規則'], '其他': stat[b + '|其他'], '覆蓋率': round((stat[b + '|表'] + stat[b + '|人名規則']) / n, 4)} for b, n in per_bank.items()}
    out = {'_meta': {'說明': '句首非名字詞表（封閉詞類）。人名編號規則先查這張表：在表裡、且不在「要看語境」→ 句首大寫也不當人名；「要看語境」的詞（May、Will、Bill…）只在規則樹把它放進人物槽、且後文也大寫出現時才當人名。', '依據': '', '建立': 'Claude子代理（詞分類接樹）2026-11-25', '詞數': len(word2cls), '四庫句首詞': total, '覆蓋': {'表': stat['表'], '人名規則': stat['人名規則'], '其他': stat['其他'], '覆蓋率': round((stat['表'] + stat['人名規則']) / total, 4)}, '各庫': cover, '其他（沒被認出的句首詞）前 40': others[:40]}, '詞': {w: c for w, c in sorted(word2cls.items())}, '要看語境': dict(sorted(ctx.items()))}
    (HERE / '句首功能詞.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(out['_meta'], ensure_ascii=False)[:1500])
    print('要看語境', list(ctx))
if __name__ == '__main__':
    main()
