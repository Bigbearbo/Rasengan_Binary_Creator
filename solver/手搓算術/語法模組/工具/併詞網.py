# -*- coding: utf-8 -*-
import json
import os
import sys
模 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, 模)

def 要併的(基: dict, 全: dict) -> dict:
    字 = {n: v for n, v in 全['w'].items() if n not in 基['w'] and v['*'][1]}
    義 = {n: v for n, v in 全['s'].items() if n not in 基['s'] or len(v) > len(基['s'][n]) or (len(v) == 7 and v[5] is not None and (基['s'][n][5] is None))}
    return {('w', n): v for n, v in 字.items()} | {('s', n): v for n, v in 義.items()}

def 主(寫: bool):
    import 詞網帳
    詞網帳.wn.ensure_loaded()
    行們 = 詞網帳.FILE.read_text(encoding='utf-8').splitlines()
    基, 在 = ({'s': {}, 'w': {}, 'all': {}, 'version': {}}, {})
    for i, l in enumerate(行們):
        k, n, v = json.loads(l)
        基[k][n], 在[k, n] = (v, i)
    新 = 要併的(基, 詞網帳.wn.data)
    print(f"字 {sum((k == 'w' for k, _ in 新))}、詞義 {sum((k == 's' for k, _ in 新))}（補完整 {sum((x in 在 for x in 新))}）")
    if not 寫:
        return
    for (k, n), v in sorted(新.items()):
        句 = json.dumps([k, n, v], ensure_ascii=False, separators=(',', ':'))
        if (k, n) in 在:
            行們[在[k, n]] = 句
        else:
            行們.append(句)
    暫 = 詞網帳.FILE.with_suffix('.tmp')
    暫.write_text('\n'.join(行們) + '\n', encoding='utf-8', newline='\n')
    os.replace(暫, 詞網帳.FILE)
    print('併好', len(行們), '行')
if __name__ == '__main__':
    主('寫' in sys.argv[1:])
