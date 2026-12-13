# -*- coding: utf-8 -*-
import json
import os
import re
_區 = os.path.dirname(os.path.abspath(__file__))
_檔 = os.path.join(_區, '字卡.jsonl')
_快 = {}
級序 = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
_片語檔 = os.path.join(_區, '片語卡.jsonl')

def _mt():
    return (os.path.getmtime(_檔), os.path.getmtime(_片語檔) if os.path.exists(_片語檔) else 0)

def _卡們():
    if _快.get('mtime') != _mt():
        卡 = [json.loads(l) for l in open(_檔, encoding='utf-8') if l.strip()]
        if os.path.exists(_片語檔) and os.environ.get('片語卡', '1') != '0':
            卡 += [json.loads(l) for l in open(_片語檔, encoding='utf-8') if l.strip()]
        索 = {}
        for k in 卡:
            for w in [k['字']] + k.get('詞形', []):
                索.setdefault(w.lower(), k)
        _快.update({'卡': 卡, '索': 索, 'mtime': _mt()})
    return (_快['卡'], _快['索'])

def _找(字):
    _, 索 = _卡們()
    w = ' '.join(str(字).strip().lower().split())
    return 索.get(w)

def _挑義(卡, 句):
    義們 = 卡.get('多義') or []
    if not 義們:
        return None
    最, 最分, 因 = (None, -1, [])
    for m in 義們:
        中 = [p for p in m['適用']['線索'] if re.search(p, 句, re.I)]
        if len(中) > 最分:
            最, 最分, 因 = (m, len(中), 中)
    return {'義': 最['義'], '分': 最分, '依據': 因 if 最分 > 0 else '沒有線索命中，取第一義（預設）', '說明': 最['適用']['說明']}

def 字卡(輸入):
    if isinstance(輸入, dict):
        字, 句 = (輸入.get('字', ''), 輸入.get('句'))
    else:
        字, 句 = (輸入, None)
    卡 = _找(字)
    if not 卡:
        return None
    卡 = dict(卡)
    if 句:
        卡['挑義'] = _挑義(卡, str(句))
        卡['挑義名'] = 卡['挑義']['義'] if 卡['挑義'] else None
    return 卡

def _符(原, 新):
    return 新[:1].upper() + 新[1:] if 原[:1].isupper() else 新

def _條件過(條件, 前, 後):
    if not 條件 or not isinstance(條件, dict):
        return True
    後接 = 條件.get('後接')
    if 後接:
        ok = 後 is not None and (後.lower() in 後接 or ('數字' in 後接 and re.match('\\$?\\d', 後)) or ('$' in 後接 and 後.startswith('$')))
        if not ok:
            return False
    if 前 is not None and 前.lower() in (條件.get('前字不是') or []):
        return False
    return True

def 槽換(句, 替, 記=None):

    def h(m):
        g = {a: b or '' for a, b in m.groupdict().items()}
        if g.get('n') and g.get('m'):
            p = float(g['n']) * float(g['m'])
            g['積'] = str(int(p) if p == int(p) else p)
        前文 = m.string[:m.start()].rstrip()
        g['The'] = 'The' if m.group(0)[:1].isupper() or not 前文 or 前文[-1] in '.!?' else 'the'
        if g.get('們'):
            g['名們句'] = '. '.join((f"{x} {g.get('述', '')}".rstrip() for x in re.findall('[A-Z][a-z]+', g['們'])))
        新詞 = 替['換'].format(**g)
        if 記:
            記(m.group(0), 新詞)
        return 新詞
    return re.sub(替['式'], h, 句)

def 降解(輸入):
    if isinstance(輸入, dict):
        句, 目標 = (輸入.get('句', ''), 輸入.get('目標程度', 'A1'))
    else:
        句, 目標 = (輸入[0], 輸入[1])
    if 目標 not in 級序:
        return {'句': 句, '換': [], '不換': [], '因': f'目標程度要是 {級序}'}
    限 = 級序.index(目標)
    卡們, _ = _卡們()
    換, 新 = ([], 句)
    已驗 = [(k, d) for k in 卡們 for d in k.get('降解', []) if d['驗算'] == '降解已驗' and (d.get('結構') or (d['原級'] and 級序.index(d['原級']) > 限 and (級序.index(d['換級']) <= 限)))]
    for k, d in 已驗:
        替 = d['替']
        if 替['型'] == '倍':

            def f(m):
                n = m.group(1).lower()
                v = 1 if n in ('a', 'an', 'one') else float(n)
                值 = v * 替['倍']
                換.append({'原': m.group(0), '換': str(int(值) if 值 == int(值) else 值), '字卡': k['字'], '原級': d['原級'], '換級': d['換級']})
                return 換[-1]['換']
            新 = re.sub('\\b(an?|one|\\d+(?:\\.\\d+)?)\\s+' + 替['詞'] + '\\b', f, 新, flags=re.I)
        elif 替['型'] == '槽':
            新 = 槽換(新, 替, lambda 原, 新詞, k=k, d=d: 換.append({'原': 原, '換': 新詞, '字卡': k['字'], '原級': d['原級'], '換級': d['換級']}))
        elif 替['型'] == '片語':
            for 原, 目 in 替['替'].items():

                def g(m, 目=目, k=k, d=d):
                    換.append({'原': m.group(0), '換': _符(m.group(0), 目), '字卡': k['字'], '原級': d['原級'], '換級': d['換級']})
                    return 換[-1]['換']
                新 = re.sub('\\b' + re.escape(原) + '\\b', g, 新, flags=re.I)
        else:
            toks = [(m.group(0), m.start(), m.end()) for m in re.finditer("\\$?\\d[\\d,.]*|[A-Za-z']+|\\S", 新)]
            out, 末 = ([], 0)
            for i, (t, a, b) in enumerate(toks):
                if t.lower() in 替['替']:
                    前 = toks[i - 1][0] if i else None
                    後 = toks[i + 1][0] if i + 1 < len(toks) else None
                    if _條件過(d.get('條件'), 前, 後):
                        out.append(新[末:a])
                        新詞 = _符(t, 替['替'][t.lower()])
                        out.append(新詞)
                        末 = b
                        換.append({'原': t, '換': 新詞, '字卡': k['字'], '原級': d['原級'], '換級': d['換級']})
            out.append(新[末:])
            新 = ''.join(out)
    不換 = []
    for m in re.finditer("[A-Za-z']+", 句):
        k = _找(m.group(0))
        if not k or any((m.group(0).lower() in x['原'].lower().split() for x in 換)):
            continue
        主 = (k.get('程度') or {}).get('主')
        if 主 and 級序.index(主) > 限:
            因 = '字卡沒有降解已驗的說法' if not any((d['驗算'] == '降解已驗' for d in k.get('降解', []))) else '條件不符（詞性／前後字）'
            不換.append({'字': m.group(0), '級': 主, '原因': 因})
    return {'句': 新, '換': 換, '不換': 不換}
