# -*- coding: utf-8 -*-
import json, os, sys, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
語法 = '__internal__/語法模組'
鼠 = '__internal__/詞層'
for p in (鼠, 語法, os.path.join(語法, '資訊句'), os.path.join(語法, '正版卡')):
    sys.path.insert(0, p)
import 取題
卡們 = [json.loads(l) for l in open(os.path.join(HERE, sys.argv[1]), encoding='utf-8') if l.strip()]

def 開發題(標答=True, **kw):
    for x in 卡們:
        yield {'題號': x['題號'], '卡': list(x['卡']), '批次': '獵人五', '標答': None if x['期望'] == '拒' else x['期望']}
取題.開發題 = 開發題
出 = os.path.join(HERE, sys.argv[2])
sys.argv = [os.path.join(鼠, '只問未知.py'), '--不鎖版', '--who=獵人五', '--出=' + 出, '--只題=' + ','.join((x['題號'] for x in 卡們))] + sys.argv[3:]
runpy.run_path(sys.argv[0], run_name='__main__')
