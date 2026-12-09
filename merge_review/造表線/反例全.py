# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 造表2 as Z2
Z2.點名通報 = '全部'
exec(open('反例試.py', encoding='utf-8').read())
