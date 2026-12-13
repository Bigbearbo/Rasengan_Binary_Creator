# -*- coding: utf-8 -*-
import json
from pathlib import Path
import subprocess
import sys

def 執行(能力, 輸入, 程式腦):
    if not isinstance(輸入, dict):
        raise TypeError('視窗 GPT 的結構化輸入必須是物件')
    if 能力 == '共同目標':
        import 相依證書
        from .logic.joint_goals import joint
        gm = 程式腦.gm

        def execute(prefix):
            return gm.comparison._calc(gm.comparison._read_prefix(prefix.replace('負號 ', '減 0 ')))
        return joint(相依證書, 程式腦, gm, execute, **輸入)
    worker = Path(__file__).resolve().parent / 'rpg' / '執行.py'
    result = subprocess.run([sys.executable, '-I', '-B', '-X', 'utf8', str(worker)], input=json.dumps(輸入, ensure_ascii=False), encoding='utf-8', capture_output=True, timeout=60, check=True)
    return json.loads(result.stdout)
