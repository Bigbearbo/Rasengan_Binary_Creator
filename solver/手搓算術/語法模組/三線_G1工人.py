# -*- coding: utf-8 -*-
import contextlib
import json
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
INFO = HERE / '資訊句'

def _答一(objs, g1dir):
    with contextlib.redirect_stdout(sys.stderr):
        try:
            if str(INFO / 'G1事件橋') not in sys.path:
                sys.path.insert(0, str(INFO / 'G1事件橋'))
            import G1事件橋88 as B
            rt = B.載入(g1dir, INFO)
            lines = rt['J'].render(objs, '英')
            r = B.答(lines, rt)
            r['lines'] = lines
        except Exception as e:
            r = {'status': '拒', 'value': None, 'reason': f'工人例外 {type(e).__name__}: {str(e)[:120]}', 'events': 0}
    return r
if __name__ == '__main__' and len(sys.argv) >= 2:
    g1dir = sys.argv[1]
    if '--常駐' in sys.argv[2:]:
        out = sys.stdout
        for raw in sys.stdin:
            raw = raw.strip()
            if not raw:
                continue
            try:
                case = json.loads(raw)
            except Exception as e:
                out.write(json.dumps({'id': None, 'status': '拒', 'value': None, 'reason': f'工人收到壞 JSON {e}'}, ensure_ascii=False) + '\n')
                out.flush()
                continue
            if case.get('收工'):
                break
            r = _答一(case.get('objs') or [], g1dir)
            r['id'] = case.get('id')
            out.write(json.dumps(r, ensure_ascii=False, default=str) + '\n')
            out.flush()
    else:
        case = json.load(sys.stdin)
        print(json.dumps(_答一(case['objs'], g1dir), ensure_ascii=False, default=str))
