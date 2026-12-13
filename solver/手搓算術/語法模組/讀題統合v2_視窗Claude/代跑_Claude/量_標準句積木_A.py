# -*- coding: utf-8 -*-
import json, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
sys.path.insert(0, str(MOD / '讀題整合研究'))
sys.path.insert(0, str(MOD))
import 標準說法改寫 as S
X = S.X
from 積木架構 import 主線 as 積木主線, 合併層
from 積木架構.介面 import 題 as 題類, 候選
from 積木架構.插件 import 分層核心 as 插件
臂 = sys.argv[1]
X.M.說法正規化強制 = True
看到 = []
_原解 = 插件.分層核心_標準句.解

def _包(self, 題, 環境):
    r = _原解(self, 題, 環境)
    看到.append({'題.句': list(題.句), '回': f'候選 {r.值}' if isinstance(r, 候選) else f"不知道：{getattr(r, '原因', r)}"})
    return r
插件.分層核心_標準句.解 = _包
提案塊 = 插件.分層核心_標準句()

def 提案(rw):
    from 分層 import 正規句
    句 = S.B.句(rw)
    卡 = 正規句.讀(句)
    t = 題類(資訊句=卡, 句=句)
    c = _原解(提案塊, t, None)
    if not isinstance(c, 候選):
        return {'status': 'refused', '因': str(getattr(c, '原因', c))[:80]}
    why = 合併層.證書覆核(t, c, {'status': 'refused'})
    if why:
        return {'status': 'refused', '因': '覆核：' + why}
    return {'status': 'ok', 'value': str(c.值), '式': c.證書.式}

def main():
    rows = S.組題('A')
    cache = S.快取()
    per = {}
    for rid, typ, q, g, mo in rows:
        n0 = len(看到)
        a = X.主線(q)
        r = {'型': typ, '母': mo, '標答': g, '主線': {'判': X.judge(a['status'], a['value'], g), 'value': a['value'], '路由': a['路由']}}
        r['主線_積木看到'] = 看到[n0:]
        if a['status'] == 'ok':
            r['接後'] = dict(r['主線'])
        else:
            試, 答 = ([], None)
            for slot in S.ORDER:
                rec = cache.get(S._key(q, slot))
                if not rec or rec.get('錯誤') or (not rec.get('改寫')):
                    continue
                rw = rec['改寫']
                x = {'家': slot, '改寫': rw}
                bad = S.驗收(q, rw)
                if bad:
                    試.append({**x, '拒因': bad})
                    continue
                n1 = len(看到)
                b = X.主線(rw)
                x['積木看到'] = 看到[n1:]
                if b['status'] != 'ok':
                    x['拒因'] = '程式讀不出：' + str(b.get('逐句多路拒因') or b['路由'])[:80]
                    x['提案臂'] = 提案(rw)
                    試.append(x)
                    continue
                bad = S.讀全(rw, b)
                if bad:
                    試.append({**x, '拒因': '讀全守門：' + bad, 'lines': b.get('lines')})
                    continue
                答 = {'status': 'ok', 'value': b['value'], '路由': '改寫→' + b['路由'], 'lines': b.get('lines'), **x}
                break
            答 = 答 or {'status': 'refused', 'value': None, '路由': '改寫拒'}
            r['接後'] = {'判': X.judge(答['status'], 答['value'], g), 'value': 答['value'], '路由': 答['路由']}
            r['改寫'] = {'答': 答, '試': 試}
            p = next((t['提案臂'] for t in 試 if '提案臂' in t), None)
            if 答['status'] != 'ok' and p:
                r['提案臂'] = {**p, '判': X.judge(p['status'], p.get('value'), g)}
        per[rid] = r
    合 = 積木主線.合併器()
    out = {'作者': 'Claude子代理-標準句與換說v2', '時間': time.strftime('%Y-%m-%d %H:%M'), '臂': 臂, '題數': len(per), '合併層已裝': 合 is not None, '合併層統計': dict(合.統計) if 合 else {}, '積木被叫次數': len(看到), '積木出候選': sum((x['回'].startswith('候選') for x in 看到))}
    for typ in ('原', '改'):
        for k in ('主線', '接後'):
            c = {}
            for r in per.values():
                if r['型'] == typ:
                    c[r[k]['判']] = c.get(r[k]['判'], 0) + 1
            out[f'{typ}_{k}'] = c
    out['提案臂'] = {j: sorted((k for k, r in per.items() if r.get('提案臂', {}).get('判') == j)) for j in ('對', '錯')}
    out['逐題'] = per
    (HERE / f'result_標準句積木_A_{臂}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k != '逐題'}, ensure_ascii=False, default=str))
main()
