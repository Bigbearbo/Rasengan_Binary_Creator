# -*- coding: utf-8 -*-
import json
import os
from nltk.corpus import wordnet as wn
出 = '__internal__/概念表_分'
上限 = 400

def 單字(l):
    return l.isalpha() and l.islower() or (l.replace('_', '').isalpha() and l.islower() and (l.count('_') <= 1))

def 下位(syn_name):
    root = wn.synset(syn_name)
    頻 = {}
    for s in root.closure(lambda x: x.hyponyms()):
        for l in s.lemmas():
            n = l.name()
            if not 單字(n):
                continue
            c = sum((x.count() for x in wn.lemmas(n.lower(), pos='n')))
            主 = wn.synsets(n.lower(), pos='n')
            if wn.morphy(n.lower(), 'n') != n.lower():
                continue
            if c >= 1 and 主 and (主[0] == root or root in 主[0].closure(lambda x: x.hypernyms())):
                頻[n.replace('_', ' ')] = max(頻.get(n, 0), c)
    return sorted(頻.items(), key=lambda kv: -kv[1])
手列人 = 'boy girl kid child student teacher friend mom dad mother father sister brother grandma grandpa grandmother grandfather aunt uncle cousin baby man woman lady gentleman neighbor classmate farmer baker chef doctor nurse player coach captain driver worker son daughter parent person people'.split()
手列動物 = 'dog cat bird fish horse cow pig sheep chicken duck rabbit hamster turtle frog monkey lion tiger elephant bear squirrel mouse parrot spider insect animal pet puppy kitten'.split()
手列組織 = 'store shop bakery school library class team club company restaurant market supermarket farm zoo museum bank hospital classroom'.split()
手列機器人 = ['robot', 'robot dog', 'robot cat', 'android', 'droid']
類設定 = [('人', 'person.n.01', 手列人), ('動物', 'animal.n.01', 手列動物), ('組織店', 'organization.n.01', 手列組織), ('組織店', 'store.n.01', [])]
結果 = []
見 = set()

def 加(詞, 類, 來源):
    if (詞, 類) in 見:
        return
    見.add((詞, 類))
    結果.append({'詞': 詞, '類': 類, '來源': 來源})
for 類, syn, 手 in 類設定:
    for w in 手:
        加(w, 類, '手列')
    n = 0
    for w, c in 下位(syn):
        if sum((1 for r in 結果 if r['類'] == 類)) >= 上限:
            break
        加(w, 類, 'WordNet 上位詞 ' + syn)
for w in 手列機器人:
    加(w, '機器人', '手列')
with open(os.path.join(出, '可所屬_WordNet帳.jsonl'), 'w', encoding='utf-8', newline='\n') as f:
    for r in 結果:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
整體們 = 'robot car bike bicycle table chair house tree flower bird dog cat spider insect hand book box truck tricycle boat clock star\ntriangle square rectangle circle pentagon hexagon cube animal horse cow pig sheep chicken duck rabbit fish plane airplane bus train\ndesk bed sofa door window cup bottle pencil pen fork knife foot person man woman body face plant leaf butterfly bee ant octopus\nstarfish cabinet shirt coat umbrella wagon cart scooter motorcycle ship lamp ladder shelf farm school building room'.split()
部件們 = 'wheel leg arm hand finger wing petal page side corner door window tire handle seat head tail eye ear nose mouth toe foot leaf stem root branch trunk petal wall roof floor'.split()

def 好詞(n):
    return n.replace('_', '').isalpha() and n.count('_') <= 1 and n.islower()
表 = {}
for w in 整體們:
    for s in wn.synsets(w, pos='n')[:2]:
        for m in s.part_meronyms():
            n = m.lemmas()[0].name()
            if 好詞(n) and n != w and (sum((x.count() for x in wn.lemmas(n, pos='n'))) >= 1):
                表.setdefault(n.replace('_', ' '), set()).add(w)
for p in 部件們:
    for s in wn.synsets(p, pos='n')[:3]:
        for h in s.part_holonyms():
            for l in h.lemmas()[:1]:
                n = l.name()
                if 好詞(n) and n.replace('_', ' ') in 整體們:
                    表.setdefault(p, set()).add(n.replace('_', ' '))
手補 = {'wheel': ['car', 'bike', 'bicycle', 'tricycle', 'truck', 'wagon', 'cart'], 'leg': ['table', 'chair', 'spider', 'dog', 'cat', 'bird', 'insect', 'person', 'desk', 'bed'], 'arm': ['robot', 'person', 'chair', 'octopus', 'starfish'], 'hand': ['robot', 'person', 'clock'], 'finger': ['hand', 'robot'], 'wing': ['bird', 'plane', 'airplane', 'insect', 'butterfly', 'bee'], 'petal': ['flower'], 'page': ['book'], 'side': ['triangle', 'square', 'rectangle', 'box', 'cube', 'pentagon', 'hexagon'], 'corner': ['triangle', 'square', 'rectangle', 'box', 'cube', 'table', 'room'], 'door': ['car', 'house', 'room', 'truck'], 'window': ['house', 'car', 'room', 'bus'], 'tail': ['dog', 'cat', 'bird', 'fish', 'plane'], 'ear': ['dog', 'cat', 'rabbit', 'person'], 'eye': ['person', 'dog', 'cat', 'spider', 'robot'], 'point': ['star', 'triangle'], 'seat': ['car', 'bike', 'bicycle', 'chair', 'bus'], 'tire': ['car', 'bike', 'bicycle', 'truck'], 'leaf': ['tree', 'plant', 'flower'], 'branch': ['tree'], 'flower': ['plant'], 'stem': ['flower', 'plant'], 'hour hand': ['clock'], 'minute hand': ['clock'], 'face': ['clock', 'person'], 'toe': ['foot', 'person'], 'vertex': ['triangle', 'square', 'cube'], 'edge': ['cube', 'box', 'triangle'], 'face ': []}
手補 = {k: v for k, v in 手補.items() if v}
for k, v in 手補.items():
    表.setdefault(k, set()).update(v)
with open(os.path.join(出, '部件_WordNet帳.jsonl'), 'w', encoding='utf-8', newline='\n') as f:
    for k in sorted(表):
        f.write(json.dumps({'詞': k, '整體': sorted(表[k]), '來源': 'WordNet part_holonyms/part_meronyms' + ('＋手補' if k in 手補 else '')}, ensure_ascii=False) + '\n')
print(len(結果), len(表))
