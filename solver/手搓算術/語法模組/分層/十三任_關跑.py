# -*- coding: utf-8 -*-
import os
import runpy
import sys
from pathlib import Path
十三任開關 = ('思考迴圈_比例分配', '思考迴圈_相對速率', '思考迴圈_年齡倍數', '思考迴圈_二元一次', '思考迴圈_平均反推文', '思考迴圈_周長求邊', '思考迴圈_進出水', '思考迴圈_百分鏈', '思考迴圈_工作率', '思考迴圈_每件期率', '思考迴圈_面積扣除', '思考迴圈_面積單價', '思考迴圈_乘法鏈', '思考迴圈_守後重想')
for k in 十三任開關:
    os.environ[k] = '0'
目標 = Path(__file__).resolve().parent / (sys.argv[1] if sys.argv[1:] and sys.argv[1].endswith('.py') else '思考迴圈_量.py')
if sys.argv[1:] and sys.argv[1].endswith('.py'):
    sys.argv = [str(目標)] + sys.argv[2:]
else:
    sys.argv = [str(目標)] + sys.argv[1:]
runpy.run_path(str(目標), run_name='__main__')
