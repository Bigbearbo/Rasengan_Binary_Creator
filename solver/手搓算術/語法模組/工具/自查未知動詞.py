# -*- coding: utf-8 -*-
import json, os, sys, collections
根 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
吸附檔 = os.path.join(根, '英文階梯', '概念表_分', '吸附.jsonl')
輸出 = os.path.join(根, '英文階梯', '概念表_分', '吸附_自查候選_1213.jsonl')
來源們 = [('分層/能力對照/對照池_558.jsonl', ('題',)), ('分層/換說法/Gemini換說法開發_1213.jsonl', ('文',)), ('分層/GPT事件題_1208b.jsonl', ('question',)), ('分層/GPT外部回歸_1208.jsonl', ('題目',)), ('分層/GPT弱點變形_1208d.jsonl', ('question',)), ('分層/GPT換說法_NIM_1208.jsonl', ('題目',)), ('分層/GPT新題_1207.jsonl', ('題目',)), ('分層/GPT變形_1208.jsonl', ('question',)), ('分層/GPT進階題_1208c.jsonl', ('question',))]
泛錨 = {'get', 'take', 'make', 'add', 'pick', 'set', 'pass', 'keep', 'use', 'break', 'draw', 'cut', 'hold', 'have', 'carry', 'bring', 'fill', 'drop', 'find', 'raise', 'lower', 'stay', 'rest', 'lie', 'sit', 'include'}
略過 = {'be', 'have', 'do', 'will', 'would', 'can', 'could', 'may', 'might', 'shall', 'should', 'must', 'let'}

def 讀吸附():
    動 = collections.defaultdict(set)
    for l in open(吸附檔, encoding='utf8'):
        r = json.loads(l)
        if r.get('詞類') == '動詞':
            動[r['詞'].lower()].add(r['細類'])
    全 = set()
    for l in open(吸附檔, encoding='utf8'):
        r = json.loads(l)
        全.add(r['詞'].lower())
    return (動, 全)

def 抽動詞():
    import spacy
    nlp = spacy.load('en_core_web_sm', disable=['parser', 'ner'])
    計 = collections.Counter()
    檔計 = collections.defaultdict(collections.Counter)
    for 相對, 欄們 in 來源們:
        p = os.path.join(根, *相對.split('/'))
        if not os.path.exists(p):
            continue
        句們 = []
        for l in open(p, encoding='utf8'):
            try:
                r = json.loads(l)
            except Exception:
                continue
            for k in 欄們:
                if isinstance(r.get(k), str):
                    句們.append(r[k])
        for d in nlp.pipe(句們, batch_size=64):
            for t in d:
                if t.pos_ == 'VERB' and t.is_alpha:
                    lm = t.lemma_.lower()
                    if lm in 略過 or len(lm) < 2:
                        continue
                    計[lm] += 1
                    檔計[lm][os.path.basename(p)] += 1
    return (計, 檔計)

def 對(詞, 動):
    from nltk.corpus import wordnet as wn
    最佳 = None
    syns = wn.synsets(詞, 'v')[:2]
    for si, s in enumerate(syns):
        前 = [s]
        for 層 in range(0, 5):
            for x in 前:
                for ln in x.lemma_names():
                    ln = ln.lower().replace('_', ' ')
                    if ln == 詞 or ln not in 動:
                        continue
                    cats = 動[ln]
                    證 = f'義項{si + 1}:{s.name()}' + ('' if 層 == 0 else f' 上位{層}層 {x.name()}') + f' 命中錨詞「{ln}」'
                    分 = 層 * 10 + si * 3 + (5 if ln in 泛錨 else 0)
                    if 最佳 is None or 分 < 最佳[0]:
                        最佳 = (分, sorted(cats), 證, 層, si, ln in 泛錨)
            if 最佳 is not None and 最佳[3] <= 層:
                break
            nxt = []
            for x in 前:
                nxt += x.hypernyms()
            前 = nxt
            if not 前:
                break
    if 最佳 is None:
        return None
    分, cats, 證, 層, si, 泛 = 最佳
    if 泛:
        信 = '中' if 層 == 0 and si == 0 else '低'
    elif 層 == 0 and si == 0:
        信 = '高'
    elif 層 <= 2:
        信 = '中'
    else:
        信 = '低'
    return ('／'.join(cats), 證, 信)

def main():
    最少 = 1
    if '--最少次數' in sys.argv:
        最少 = int(sys.argv[sys.argv.index('--最少次數') + 1])
    動, 全 = 讀吸附()
    計, 檔計 = 抽動詞()
    out = []
    for 詞, n in 計.most_common():
        if n < 最少 or 詞 in 全:
            continue
        r = 對(詞, 動)
        來源 = 檔計[詞].most_common(1)[0][0]
        if r:
            out.append({'詞': 詞, '次數': n, '對到細類': r[0], '證據': r[1], '信心': r[2], '例句來源檔': 來源})
        else:
            out.append({'詞': 詞, '次數': n, '對到細類': '無', '證據': 'WordNet 前2義項上位4層沒碰到吸附動詞（FrameNet 未裝，略過）', '信心': '低', '例句來源檔': 來源})
    with open(輸出, 'w', encoding='utf8', newline='\n') as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + '\n')
    c = collections.Counter(((o['信心'], o['對到細類'] == '無') for o in out))
    print('未知動詞', len(out), '；已有扣掉後 信心分布', dict(c))
if __name__ == '__main__':
    main()
