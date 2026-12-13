# -*- coding: utf-8 -*-
import json, re, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, '__internal__/nltk_data')
import nltk
nltk.data.path.insert(0, '__internal__/nltk_data')
from nltk.corpus import wordnet as wn
ANCHORS = [('貨幣單位', ['monetary_unit.n.01', 'coin.n.01']), ('時間單位', ['time_unit.n.01']), ('量測單位', ['unit_of_measurement.n.01']), ('交通工具', ['conveyance.n.03', 'vehicle.n.01']), ('容器', ['container.n.01']), ('衣物', ['clothing.n.01', 'footwear.n.02']), ('家具', ['furniture.n.01']), ('食物', ['food.n.01', 'food.n.02', 'beverage.n.01']), ('植物', ['plant.n.02']), ('動物', ['animal.n.01']), ('人', ['person.n.01', 'people.n.01']), ('建築地點', ['building.n.01', 'structure.n.01', 'location.n.01', 'facility.n.01']), ('書寫印刷品', ['publication.n.01', 'writing.n.02', 'card.n.01']), ('工具器具', ['implement.n.01', 'device.n.01', 'instrument.n.01']), ('玩具遊戲', ['toy.n.01', 'game_equipment.n.01', 'plaything.n.01']), ('材料物質', ['material.n.01', 'substance.n.01']), ('活動事件', ['activity.n.01', 'event.n.01'])]
ANCHOR_SET = {a: name for name, al in ANCHORS for a in al}
ORDER = {name: i for i, (name, _) in enumerate(ANCHORS)}

def classify_synset(s):
    best = None
    for path in s.hypernym_paths():
        for node in reversed(path):
            n = ANCHOR_SET.get(node.name())
            if n:
                if best is None or ORDER[n] < ORDER[best]:
                    best = n
                break
    return best

def freq(s, lemma):
    return sum((l.count() for l in s.lemmas() if l.name().lower() == lemma))

def classify(word):
    lemma = wn.morphy(word, wn.NOUN) or word
    syns = wn.synsets(lemma, wn.NOUN)
    if not syns:
        return None
    scored = sorted(((freq(s, lemma), i, s) for i, s in enumerate(syns)), key=lambda x: (-x[0], x[1]))
    cats = []
    vcount = sum((l.count() for s in wn.synsets(lemma, wn.VERB) for l in s.lemmas() if l.name().lower() == lemma))
    ncount = sum((x[0] for x in scored))
    if vcount > 2 * max(ncount, 1):
        return None
    for f, _, s in scored[:10]:
        c = classify_synset(s)
        if c:
            cats.append((c, f, s))
    if not cats:
        return None
    top = cats[0]
    UNITS = {'貨幣單位', '量測單位', '時間單位'}
    other = next((x for x in cats[1:] if x[0] != top[0] and (x[1] >= 1 and x[1] * 3 >= top[1] or (x[0] in UNITS and top[0] not in UNITS))), None)
    amb = bool(other)
    chain = [h.name().split('.')[0] for h in top[2].closure(lambda x: x.hypernyms())][:5]
    out = {'類': top[0], '原形': lemma, '義項': top[2].name(), '上位鏈': chain}
    if amb:
        out['歧義'] = sorted({top[0], other[0]})
        out['說明'] = f'常見義項分屬 {top[0]}（{top[2].name()}）與 {other[0]}（{other[2].name()}），要看語境'
    return out

def words():
    sys.path.insert(0, '__internal__/gsm8k-g1m3-wave68-20261125')
    sys.dont_write_bytecode = True
    import real_set_audit as R, evaluate as E
    bank = Path('__internal__/題集')
    src = {'GSM8K-train': E.TRAIN, 'SVAMP': bank / 'SVAMP/SVAMP.json', 'ASDiv': bank / 'ASDiv/ASDiv.xml', 'MAWPS': bank / 'MAWPS/calc-mawps_original-splits.jsonl'}
    c = Counter()
    for name, path in src.items():
        for _, q, _ in R.rows(name, path):
            c.update((w.lower() for w in re.findall('[A-Za-z]+(?:-[A-Za-z]+)?', q) if len(w) > 2))
    return c
OVERRIDE = {'quarter': {'類': '貨幣單位', '歧義': ['貨幣單位', '分數', '建築地點'], '硬幣': {'值': '1/4', '單位': 'dollar'}, '說明': '硬幣（25 美分）／四分之一（a quarter of）／街區（the French Quarter）；付錢語境＋數詞＋複數才當硬幣'}, 'dime': {'類': '貨幣單位', '硬幣': {'值': '1/10', '單位': 'dollar'}, '說明': '硬幣 10 美分'}, 'nickel': {'類': '貨幣單位', '歧義': ['貨幣單位', '材料物質'], '硬幣': {'值': '1/20', '單位': 'dollar'}, '說明': '硬幣 5 美分／金屬鎳；前面有數詞且有錢的語境才當硬幣'}, 'penny': {'類': '貨幣單位', '歧義': ['貨幣單位', '人'], '硬幣': {'值': '1/100', '單位': 'dollar'}, '說明': '硬幣 1 美分／人名 Penny；前面有數詞且有錢的語境才當硬幣'}, 'cent': {'類': '貨幣單位', '硬幣': {'值': '1/100', '單位': 'dollar'}, '說明': '1 美分'}, 'dollar': {'類': '貨幣單位', '硬幣': {'值': '1', '單位': 'dollar'}, '說明': '美元'}, 'pound': {'類': '量測單位', '歧義': ['量測單位', '貨幣單位'], '換算': {'值': '45359237/100000', '單位': 'gram'}, '說明': '重量磅（0.45359237 kg）／英鎊（£）；£、sterling、British 或付錢動詞直接接 pounds 才當英鎊，否則照舊當重量'}, 'dozen': {'類': '量測單位', '換算': {'值': '12', '單位': '個'}, '說明': '一打＝12 個（個數單位）'}}
FULL_ANCHORS = ['容器', '食物', '動物', '交通工具', '衣物', '家具', '植物', '貨幣單位']

def anchor_nouns():
    out = set()
    for name, al in ANCHORS:
        if name not in FULL_ANCHORS:
            continue
        for a in al:
            s0 = wn.synset(a)
            for s in [s0] + list(s0.closure(lambda x: x.hyponyms())):
                for l in s.lemmas():
                    n = l.name()
                    if n.lower() != n or re.search('[^a-z_\\-]', n):
                        continue
                    out.add(n)
    return out

def main():
    cnt = words()
    lib, stats = ({}, Counter())
    for w, n in cnt.most_common():
        r = classify(w)
        if not r:
            continue
        r['出現次數'] = n
        lib[w] = r
    extra = 0
    for n in sorted(anchor_nouns()):
        w = n.replace('_', ' ')
        if w in lib:
            continue
        r = classify(n)
        if not r:
            continue
        r['原形'] = r['原形'].replace('_', ' ')
        r['出現次數'] = 0
        r['來源'] = 'WordNet 錨點全收'
        lib[w] = r
        extra += 1
    for w, o in OVERRIDE.items():
        base = lib.get(w, {})
        lib[w] = {'類': o['類'], '原形': w, '義項': base.get('義項'), '上位鏈': base.get('上位鏈', []), **{k: v for k, v in o.items() if k != '類'}, '覆寫': True, '出現次數': cnt.get(w, 0) + cnt.get(w + 's', 0)}
        if w == 'penny':
            lib[w]['出現次數'] += cnt.get('pennies', 0)
    for r in lib.values():
        stats['歧義' if r.get('歧義') else r['類']] += 1
    print('錨點全收新增', extra)
    meta = {'說明': '詞分類庫（WordNet 3.0 上位詞→槽位）。讀題時：有「歧義」的詞要看語境；沒收的詞照讀題器原本的開放詞類。', '來源': 'Princeton WordNet 3.0（WordNet License，可使用、複製、修改、散布，需保留版權聲明）；nltk 3.10.4 讀取', '詞來源': 'GSM8K train（排除盲測 v2.1 等保留題，用電腦Codex W68 train_boundary）、SVAMP、ASDiv、MAWPS 題面', '建立': 'Claude 2026-11-25', '錨點': {n: a for n, a in ANCHORS}, '統計': dict(stats), '詞數': len(lib), '補庫': '#330（Claude子代理（詞分類接樹）11-25）：覆寫表 OVERRIDE（quarter／dime／nickel／penny／cent／dollar 硬幣面值，pound 重量或英鎊歧義，dozen＝12）；錨點 ' + '、'.join(FULL_ANCHORS) + ' 底下 WordNet 全部名詞也收（來源欄＝WordNet 錨點全收，出現次數 0）', '題庫詞數': sum((1 for r in lib.values() if r.get('出現次數')))}
    (HERE / '庫.json').write_text(json.dumps({'_meta': meta, '詞': lib}, ensure_ascii=False, indent=0), encoding='utf-8')
    print('詞數', len(lib), dict(stats.most_common()))
if __name__ == '__main__':
    main()
