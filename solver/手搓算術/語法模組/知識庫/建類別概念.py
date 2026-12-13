# -*- coding: utf-8 -*-
import json, collections
from pathlib import Path
from nltk.corpus import wordnet as wn
這 = Path(__file__).resolve().parent
類別表 = {'人': {'en': ['person', 'people', 'human', 'individual'], '上': None, '錨': ['person.n.01']}, '職業': {'en': ['worker', 'employee', 'staff', 'professional', 'job', 'occupation'], '上': '人', '錨': ['worker.n.01', 'professional.n.01', 'employee.n.01', 'skilled_worker.n.01']}, '樂手': {'en': ['musician', 'player', 'performer'], '上': '職業', '錨': ['musician.n.01', 'musician.n.02']}, '親屬': {'en': ['relative', 'family member', 'family'], '上': '人', '錨': ['relative.n.01']}, '小孩': {'en': ['child', 'kid', 'children'], '上': '人', '錨': ['child.n.01', 'child.n.02', 'juvenile.n.01']}, '動物': {'en': ['animal', 'creature', 'pet'], '上': None, '錨': ['animal.n.01']}, '鳥': {'en': ['bird'], '上': '動物', '錨': ['bird.n.01']}, '魚': {'en': ['fish'], '上': '動物', '錨': ['fish.n.01']}, '昆蟲': {'en': ['insect', 'bug'], '上': '動物', '錨': ['insect.n.01']}, '食物': {'en': ['food'], '上': None, '錨': ['food.n.01', 'food.n.02']}, '水果': {'en': ['fruit'], '上': '食物', '錨': ['edible_fruit.n.01']}, '蔬菜': {'en': ['vegetable', 'veggie'], '上': '食物', '錨': ['vegetable.n.01']}, '飲料': {'en': ['drink', 'beverage'], '上': '食物', '錨': ['beverage.n.01']}, '植物': {'en': ['plant'], '上': None, '錨': ['plant.n.02']}, '花': {'en': ['flower'], '上': '植物', '錨': ['flower.n.01', 'flower.n.02', 'angiosperm.n.01']}, '樹': {'en': ['tree'], '上': '植物', '錨': ['tree.n.01']}, '樂器': {'en': ['instrument', 'musical instrument'], '上': None, '錨': ['musical_instrument.n.01']}, '交通工具': {'en': ['vehicle'], '上': None, '錨': ['vehicle.n.01']}, '船': {'en': ['vessel', 'boat', 'ship'], '上': '交通工具', '錨': ['vessel.n.02']}, '衣物': {'en': ['clothing', 'clothes', 'garment'], '上': None, '錨': ['clothing.n.01']}, '玩具': {'en': ['toy'], '上': None, '錨': ['plaything.n.01']}, '家具': {'en': ['furniture'], '上': None, '錨': ['furniture.n.01']}, '建築': {'en': ['building'], '上': None, '錨': ['building.n.01']}}
關係表 = [{'甲': '樂器', '邊': '代稱', '乙': '樂手', '說明': '樂團、樂隊的題目裡，樂器的數量常常就是樂手的人數'}]
源 = json.loads((這 / '名詞類別_WordNet.json').read_text(encoding='utf-8'))['詞']
錨義 = {k: {wn.synset(a) for a in v['錨']} for k, v in 類別表.items()}
成員 = collections.defaultdict(dict)
for 詞, v in 源.items():
    lemma = (v.get('lemma') or 詞).lower()
    if v.get('查法') != '全詞' or lemma in 成員.get('_', {}):
        continue
    義們 = wn.synsets(lemma.replace(' ', '_'), pos='n')
    if not 義們:
        continue
    for 第, 義 in enumerate(義們[:1]):
        if 義.instance_hypernyms():
            continue
        上 = set(義.closure(lambda x: x.hypernyms())) | {義}
        for 類, 錨 in 錨義.items():
            if 錨 & 上 and lemma not in 類別表[類]['en'] and (lemma not in 成員[類]):
                成員[類][lemma] = {'義': 義.name(), '題數': int(v.get('題數') or 0), **({'第二義': True} if 第 else {})}
出 = {'_meta': {'說明': '類別概念：程式自己懂的基本類別和學到的成員。類別表、關係表是手定的概念；成員由 WordNet 第一義教一次存下來（建類別概念.py）。分層\\圈.py 先查這裡，沒學到的詞才現查 WordNet。', '': '11-30 04:01「有些概念可以裝到螺旋語層，例如人，工作，職業，動物，這些，不用完全用查的，該學的本來就該學」', '建的人': '視窗Claude', '日期': '2026-11-30', '成員來源': '知識庫\\名詞類別_WordNet.json 裡 GSM 開發題出現過的名詞（查法＝全詞），WordNet 3.0 第一義、不含專有名詞'}, '類別': {k: {'en': v['en'], '上': v['上'], '成員數': len(成員[k]), '成員': dict(sorted(成員[k].items(), key=lambda t: -t[1]['題數']))} for k, v in 類別表.items()}, '關係': 關係表}
(這 / '類別概念.json').write_text(json.dumps(出, ensure_ascii=False, indent=1), encoding='utf-8')
for k, v in 出['類別'].items():
    print(f"{k}（上一層：{v['上'] or '—'}）：學到 {v['成員數']} 個｜", '、'.join(list(v['成員'])[:10]))
