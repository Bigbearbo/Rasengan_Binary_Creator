# -*- coding: utf-8 -*-
import sys, json, re, collections
from pathlib import Path
sys.dont_write_bytecode = True
夾 = Path(__file__).resolve().parent
G = 夾.parent.parent
for _p in (G, G / '資訊句', G / '分層', G / '讀題整合研究' / 'A方向'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
from 分層 import 正版卡翻譯 as T
from 分層.詞形 import 詞組單數 as _單
import 解析 as J
import 對照正版卡 as C
import 取題
_停 = {'of', 'the', 'a', 'an', 'and', 'or', 'to', 'in', 'on', 'for', 'per', 'each', 'with', 'at', 'by', 'from', 'his', 'her', 'their', 'its'}

def _詞(s):
    return [_單(w) for w in re.findall('[a-z]+(?:-[a-z]+)*', s.lower())]

def _句們(q):
    return [s for s in re.split('(?<=[.?!])\\s+', q.strip()) if s.strip()]

def _格們(x, out):
    if isinstance(x, list):
        if isinstance(x, T.呼):
            for a in x:
                _格們(a, out)
        else:
            for a in x:
                _格們(a, out)
        return
    s = str(x).strip()
    if s.startswith('[') and s.endswith(']'):
        for y in s[1:-1].split(','):
            _格們(y, out)
        return
    if not s or s in ('-', '?', '？', '—', '名值') or T._值字.match(s):
        return
    out.append(s)

def 主():
    import 產老實卡 as H
    卡們 = H.載入()
    Q, _ = C.官方()
    格 = []
    for k, r in 卡們.items():
        if not r.get('卡') or k not in Q:
            continue
        保 = 取題.是保留(k)
        q = Q[k]
        句們 = _句們(q)
        句詞 = [set(_詞(s)) for s in 句們]
        大寫 = {w.lower() for w in re.findall('\\b[A-Z][a-z]+', q)} - set(re.findall('\\b[a-z]+', q)) - _停
        行們 = [l for l in r['卡'] if not l.lstrip().startswith(('ask(', '參考算法(')) and (not re.search('#\\s*常識\\s*$', l))]
        try:
            翻 = T.翻(list(行們))
        except Exception:
            continue
        for l in 翻:
            引 = C.引句(l)
            n = None
            if 引:
                kk = C._句鍵(引)
                n = next((i for i, s in enumerate(句們) if C._句鍵(s) == kk), None)
            if n is None:
                m = re.search('#\\s*(\\d+)\\s*$', l.strip())
                n = int(m.group(1)) - 1 if m and int(m.group(1)) - 1 < len(句們) else None
            if n is None:
                continue
            body = l.strip()[:J._body_end(l.strip())]
            樹 = T._切(body)
            if not isinstance(樹, T.呼):
                continue
            cs = []
            for a in 樹:
                _格們(a, cs)
            前 = set().union(*句詞[:n]) if n else set()
            後 = set().union(*句詞[n + 1:]) if n + 1 < len(句詞) else set()
            for a in cs:
                if '·' in a:
                    段 = a.split('·')[1:]
                    段找 = []
                    for p in 段:
                        ws = [w for w in _詞(p) if w not in _停]
                        if not ws:
                            continue
                        全 = set().union(*句詞)
                        段找.append((p, '這句' if all((w in 句詞[n] for w in ws)) else '題裡' if all((w in 全 for w in ws)) else '部分' if any((w in 全 for w in ws)) else '沒有'))
                    格.append((k, 保, a, '名值鍵', '名值鍵', 段找, l))
                    continue
                ws = [w for w in _詞(a) if w not in _停]
                if not ws or all((w in 句詞[n] for w in ws)):
                    continue
                形 = '人名' if len(ws) == 1 and ws[0] in 大寫 else '單字' if len(a.split()) == 1 else '多字'
                if all((w in 前 | 句詞[n] for w in ws)):
                    找 = '前文全有'
                elif all((w in 前 | 後 | 句詞[n] for w in ws)):
                    找 = '只在後文'
                elif any((w in 前 | 後 | 句詞[n] for w in ws)):
                    找 = '部分字有'
                else:
                    找 = '全題沒有'
                格.append((k, 保, a.lower(), 形, 找, None, l))
    沒寫題 = collections.defaultdict(set)
    for k, 保, a, 形, 找, _, _ in 格:
        if 找 == '全題沒有':
            沒寫題[a].add(k)
    常用 = {a for a, s in 沒寫題.items() if len(s) >= 20}
    格 = [(k, 保, a, 形, '卡上常用字' if 找 == '全題沒有' and a in 常用 else 找, 段, l) for k, 保, a, 形, 找, 段, l in 格]
    表 = collections.Counter()
    例 = collections.defaultdict(list)
    保留數 = 0
    段計 = collections.Counter()
    段例 = collections.defaultdict(list)
    字計 = collections.Counter()
    for k, 保, a, 形, 找, 段, l in 格:
        if 保:
            保留數 += 1
            continue
        表[形, 找] += 1
        if 找 in ('全題沒有', '卡上常用字', '部分字有'):
            字計[a] += 1
        if len(例[形, 找]) < 2 and all((e['題'] != k for e in 例[形, 找])):
            例[形, 找].append({'題': k, '格': a, '行': l.strip()[:150]})
        for p, f in 段 or []:
            段計[f] += 1
            if len(段例[f]) < 2:
                段例[f].append({'題': k, '段': p, '鍵': a[:80]})
    形們 = ['名值鍵', '人名', '單字', '多字']
    找們 = ['名值鍵', '前文全有', '只在後文', '部分字有', '卡上常用字', '全題沒有']
    報 = {'卡版': H.卡版(), '開發格數（這句沒寫的字格）': sum(表.values()), '保留格數（只報總數）': 保留數, '形×找得到': {f'{形}／{找}': 表[形, 找] for 形 in 形們 for 找 in 找們 if 表[形, 找]}, '例': {f'{形}／{找}': 例[形, 找] for 形 in 形們 for 找 in 找們 if 例[形, 找]}, '名值鍵逐段': {'計': dict(段計), '例': dict(段例)}, '卡上常用字': sorted(常用), '找不到的字 前 40': 字計.most_common(40)}
    (夾 / 'result_自編標籤盤點.json').write_text(json.dumps(報, ensure_ascii=False, indent=1), encoding='utf-8')
    print('開發格', 報['開發格數（這句沒寫的字格）'], '保留格', 保留數)
    for 形 in 形們:
        print(f'  {形:4s}', {找: 表[形, 找] for 找 in 找們 if 表[形, 找]})
    print('  名值鍵逐段', dict(段計))
    print('  卡上常用字', sorted(常用)[:30])
if __name__ == '__main__':
    主()
