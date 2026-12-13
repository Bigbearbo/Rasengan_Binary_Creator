# -*- coding: utf-8 -*-
import os
import runpy
import sys
from pathlib import Path
十四任開關 = ('思考迴圈_每比', '思考迴圈_費說法', '思考迴圈_鏈各含', '思考迴圈_鏈扣', '思考迴圈_周長扣口', '思考迴圈_移轉差', '思考迴圈_倒推起點', '思考迴圈_通報重想')
for k in 十四任開關:
    os.environ[k] = '0'
目標 = Path(__file__).resolve().parent / (sys.argv[1] if sys.argv[1:] and sys.argv[1].endswith('.py') else '思考迴圈_量.py')
if sys.argv[1:] and sys.argv[1].endswith('.py'):
    sys.argv = [str(目標)] + sys.argv[2:]
else:
    sys.argv = [str(目標)] + sys.argv[1:]
runpy.run_path(str(目標), run_name='__main__')
