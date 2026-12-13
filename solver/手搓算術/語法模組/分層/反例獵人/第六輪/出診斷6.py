# -*- coding: utf-8 -*-
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '__internal__/語法模組')
import 取題
老 = 取題.取('train-600', 版='老實')['卡']
題 = 取題.取('train-600')['題目']

def 換(卡, 舊, 新):
    return [l.replace(舊, 新) for l in 卡]
診 = [('d1 只改速率 65→50（答 27）', 換(老, '65', '50'), '27'), ('d2 只改字數 810→900（答 20）', 換(老, '810', '900'), '20'), ('d3 只換人名 Mike→Tom（答 18）', 換(換(老, 'Mike', 'Tom'), 'mike', 'tom'), '18'), ('d4 只換人名 Mike→Ludo（答 18）', 換(換(老, 'Mike', 'Ludo'), 'mike', 'ludo'), '18'), ('d5 只改 20→15（答 16.2→不整除）改 810→750 且 20→15 即 750/50=15', 換(換(老, '810', '750'), '20', '15'), '15')]
with open(os.path.join(HERE, '診斷卡_6.jsonl'), 'w', encoding='utf-8') as f:
    for i, (名, 卡, 期) in enumerate(診, 1):
        f.write(json.dumps({'題號': f'變形-獵1203d-{i:03d}', '期望': 期, '原題': 'train-600', '種': 名, '型': '均分', '題': 題, '卡': 卡}, ensure_ascii=False) + '\n')
print('ok')
