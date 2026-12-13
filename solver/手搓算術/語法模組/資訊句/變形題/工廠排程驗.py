# -*- coding: utf-8 -*-
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from GSM式工廠 import BAT, GRAMMAR, SHARE

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--批', required=True)
    parser.add_argument('--工作夾', required=True, type=Path)
    parser.add_argument('--紀錄夾', type=Path, default=SHARE / '解題入口/紀錄')
    parser.add_argument('--版', help='完整提交 SHA，省略取啟動時的 HEAD')
    parser.add_argument('--不等', action='store_true')
    args = parser.parse_args()
    team = SHARE / '專案/團隊系統'
    script = Path(__file__).with_name('GSM式工廠.py').resolve()
    env = dict(os.environ, GIT_CONFIG_COUNT='1', GIT_CONFIG_KEY_0='safe.directory', GIT_CONFIG_VALUE_0=SHARE.as_posix(), PYTHONIOENCODING='utf-8', 鎖版磁碟=str(script))
    version = args.版 or subprocess.check_output(['git', '-C', str(SHARE), 'rev-parse', 'HEAD'], env=env, encoding='utf-8').strip()
    if not re.fullmatch('[0-9a-f]{40}', version):
        parser.error('版必須是完整提交 SHA')
    if not BAT.fullmatch(args.批):
        parser.error('批號格式錯')
    out = args.工作夾.resolve() / args.批
    receipt = json.loads((out / '出題收據.json').read_bytes())
    n = receipt['實收']
    if not 1 <= n <= 50:
        parser.error('候選應為 1–50 題')
    log = out / f'引擎_{version[:8]}.log'
    if log.exists() or (out / '引擎收據.json').exists():
        parser.error('本版已嘗試過，先讀舊收據')
    sys.path.insert(0, str(team))
    from 排程守門 import 守門
    from 安全啟動 import 跑, 逾時
    reservation = 守門('電腦Codex', f'GSM式工廠 {args.批} {n} 題鎖 {version[:8]}', mb=1000, 分=4 + (n + 4) // 5, 最多等分=90, argv=[__file__, *sys.argv[1:]])
    env['MEMSCHED_HELD'] = reservation
    cmd = [sys.executable, '-B', '-u', '-X', 'utf8', str(team / '鎖版跑.py'), '--版=' + version, str(script), '驗', '--批', args.批, '--工作夾', str(args.工作夾.resolve()), '--紀錄夾', str(args.紀錄夾.resolve())]
    try:
        code, output = 跑(cmd, log, 240 + n * 25, cwd=GRAMMAR, env=env, 排程=False)
    except 逾時 as exc:
        print(exc, file=sys.stderr)
        return 1
    print(output, end='')
    return code
if __name__ == '__main__':
    sys.exit(main())
