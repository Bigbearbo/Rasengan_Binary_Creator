# -*- coding: utf-8 -*-
import argparse
import importlib.util
import json
import sys
from hashlib import sha256
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROUND = HERE.parent / '398-impact-index-20261205'
LAYER = Path('__internal__/分層')
SOURCE = ROUND / '影子選題.json'
SOURCE_SHA256 = 'bb164e00186f1cd13d85aa8e50df579b456bf57ddfba5250075bf2b7d20cc458'
sys.path.append(str(LAYER))
from 規則驗收 import 影響題面指紋
import 等價檢查 as 對拍

def 凍結(組, 舊版, 新版, 口徑):
    對拍.name(舊版, '舊版')
    對拍.name(新版, '新版')
    對拍.digest(口徑, '口徑')
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError('選題原始收據的指紋不同')
    record = json.loads(raw)
    sys.path.insert(0, str(ROUND))
    spec = importlib.util.spec_from_file_location('已驗影響索引', ROUND / 'verify.py')
    index = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(index)
    題文, _, _ = index.development()
    source = record['來源']
    if source['題文指紋'] != index.指紋(題文) or source['題號'] != sorted(題文):
        raise ValueError('現行開發尺與選題原始收據不同')
    題面 = {號: 對拍.sha256(text) for 號, text in 題文.items()}
    return {'格式': '詞法影響對拍-v1', '可縮正式範圍': False, '選題組': 組, '舊版': 舊版, '新版': 新版, '口徑': 口徑, '全題SHA256': 影響題面指紋(題面), '選題來源SHA256': SOURCE_SHA256, '候選題號': record['逐組'][組]['題號']}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for label in ('組', '舊版', '新版', '口徑'):
        p.add_argument(label)
    p.add_argument('輸出', type=Path)
    a = p.parse_args()
    try:
        plan = 凍結(a.組, a.舊版, a.新版, a.口徑)
        with a.輸出.open('x', encoding='utf-8') as stream:
            json.dump(plan, stream, ensure_ascii=False, indent=2)
            stream.write('\n')
    except (ValueError, KeyError, OSError) as e:
        p.exit(2, f'{e}\n')
if __name__ == '__main__':
    main()
