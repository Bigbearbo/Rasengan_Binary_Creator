# -*- coding: utf-8 -*-
import subprocess
import sys
from pathlib import Path
msg = Path(sys.argv[1]).read_text(encoding='utf-8').rstrip() + '\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n'
cmd = [sys.executable, '__internal__/提交前檢查.py', '__internal__/Agent共用', '-m', msg, '--name', 'Claude', *sys.argv[2:]]
sys.exit(subprocess.run(cmd).returncode)
