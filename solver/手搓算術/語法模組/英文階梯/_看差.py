# -*- coding: utf-8 -*-
import json, sys
sc = sys.argv[1]
r = json.load(open(sc + '\\out\\t15_res.json', encoding='utf-8'))
k = 'asdiv-nluds-2150'
for arm in ('off', 'on'):
    print(arm, r[arm][k]['題'], r[arm][k]['答'], r[arm][k]['判'], r[arm][k]['路由'])
    print(r[arm][k]['行'])
d = json.load(open(sc + '\\out\\t15_dev.json', encoding='utf-8'))
for k in d['diff']:
    print(k, 'OFF', str(d['off'][k])[:230])
    print('   ON ', str(d['on'][k])[:230])
