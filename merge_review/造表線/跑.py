# -*- coding: utf-8 -*-
import sys, os, runpy
SP = '__internal__/site-packages'
sys.path.append(SP)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stub'))
script = sys.argv[1]
sys.argv = sys.argv[1:]
runpy.run_path(script, run_name='__main__')
