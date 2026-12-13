# -*- coding: utf-8 -*-
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from curriculum62 import CAPS, F, MODES, Engine, Memory, dump, play, schedule
from support42 import runtime_path

def 執行(關卡, 模式='shared', 記憶=None, 學習=False, 梯子距離=False):
    maps = {world['id']: (i, world) for i, world in enumerate(schedule())}
    if 關卡 not in maps or 模式 not in MODES:
        raise ValueError('未知的 R62 關卡或模式')
    i, world = maps[關卡]
    if 學習 and (world['split'] != 'train' or 模式 == 'primitive'):
        raise ValueError('只有 local／shared 的練習關卡可以寫入記憶')
    if 梯子距離 and world['kind'] == 'platform':
        world['metric'] = 'ladder'
    memory = Memory(dump(記憶) if 記憶 is not None else None)
    if 記憶 is None and 模式 == 'shared':
        memory.prior()
    core = runtime_path()
    outcome = play(world, memory, 模式, Engine(core, F, CAPS), Engine(core, F, CAPS))
    if 學習 and outcome['success']:
        outcome['learning'] = memory.learn(world, outcome['trace'], i)
    return {'版本': 'R62/A88', '關卡': 關卡, '結果': outcome, '記憶': json.loads(memory.b)}
if __name__ == '__main__':
    result = 執行(**json.load(sys.stdin))
    print(json.dumps(result, ensure_ascii=False))
