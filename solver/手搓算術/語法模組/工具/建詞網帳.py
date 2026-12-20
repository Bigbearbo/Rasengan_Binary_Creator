# -*- coding: utf-8 -*-
import json, re, sys
from pathlib import Path
from nltk.corpus import wordnet as wn
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 詞網帳 import Export
root = Path.cwd()
bank = root / '分層'
files = [*bank.glob('使用者GPT_1220_*.txt'), *bank.glob('使用者deepseek_*_*.txt'), *bank.glob('使用者GPT30*.jsonl'), *bank.glob('使用者GPT仿MGS*有標.txt'), *bank.glob('對抗尺_*.jsonl'), *(bank / '類別尺/86類').glob('*.jsonl'), *[bank / f'{n}.jsonl' for n in ['GPT外部回歸_1208', 'GPT新題_1207', 'GPT變形_1208', 'GPT進階題_1208c', 'GPT弱點變形_1208d', 'GPT換說法_NIM_1208']], *[root / '知識庫' / f'{n}.json' for n in ['基礎詞', '詞形庫', '構詞表', '數字動詞表']], *(root / '英文階梯/概念表_分').glob('*.jsonl')]
words = set()
for f in files:
    if f.name.startswith('詞網帳'):
        continue
    words.update(re.findall('[a-z]+(?:_[a-z]+)*', f.read_text('utf-8-sig').lower()))
for path in sys.argv[2:]:
    for line in Path(path).read_text('utf8').splitlines():
        k, w = json.loads(line)
        if k == 'w' and re.fullmatch("[a-zA-Z_@ '-]{1,80}", w):
            words.add(w)
if len(words) < 1000 or wn.get_version() != '3.0':
    raise ValueError('詞源太少或 WordNet 版本不符')
with Path(sys.argv[1]).open('x', encoding='utf8', newline='\n') as out:

    def emit(*data):
        out.write(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n')
    emit('version', 'wordnet', '3.0')
    emit('all', 'v', list(wn.all_lemma_names('v')))
    export = Export(wn, emit)
    for n in sorted(set(re.findall('"([a-z_]+\\.v\\.\\d+)"', (root / '造表線/動向字典.py').read_text('utf8')))):
        export.record(wn.synset(n))
    for w in sorted(words):
        export.word(w)
print(len(files), len(words), len(export.seen), len(export.basic))
