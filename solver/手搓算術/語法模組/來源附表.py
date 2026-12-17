# -*- coding: utf-8 -*-
import os
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
_代名 = {'he', 'she', 'they', 'it', 'him', 'her', 'them', 'his', 'their'}
_開關 = {'起始·預設0': '指揮前置_預設0', '分類比例': '_', '對錯加總': '_'}

def _引(s) -> str:
    return '"' + str(s).replace('"', "'").strip()[:40] + '"'

def _句號(ID: str):
    m = re.match('^[SE](\\d+)\\.', str(ID))
    return int(m.group(1)) if m else None

def _參們(f) -> list:
    return [str(x) for x in f[3:] if not isinstance(x, (list, tuple))] + [str(y) for x in f[3:] if isinstance(x, (list, tuple)) for y in x]

def _骨段(句: str) -> list[str]:
    try:
        import 骨架
        骨 = 骨架.骨架(句)
    except Exception:
        return []
    if not 骨:
        return []
    段 = []
    主 = 骨.get('主體') or {}
    if 主.get('名'):
        段 += [f"(文 主 {_引(主['名'])})", f"(補 主類={主.get('類')}:{主.get('層')})"]
    for 受 in 骨.get('受體') or []:
        段 += [f"(文 物 {_引(受.get('名'))})", f"(補 物類={受.get('類')}:{受.get('層')})"]
    法 = 骨.get('方法') or {}
    if 法.get('動號'):
        段 += [f"(文 動 {_引(骨.get('動原') or 法['動號'])})", f"(補 動={法['動號']}·{法.get('動義')}:{法.get('層')})"]
    return 段

def 附表(簿, 句們: list, 線: str='每句出事實') -> list[str]:
    人名 = {v: k for k, v in (getattr(簿, '人', {}) or {}).items()}
    數格 = getattr(簿, '數格', {}) or {}
    量角色 = getattr(簿, '量角色', {}) or {}
    行角色 = getattr(簿, '行角色', {}) or {}
    推測 = list(getattr(簿, '推測', []) or [])
    骨快取 = {}
    出 = []
    for f in getattr(簿, '事實', []) or []:
        ID = f[1]
        n = _句號(ID)
        句 = 句們[n] if n is not None and 0 <= n < len(句們) else ''
        角 = re.sub('^角色=', '', 行角色.get(ID, '')).split(' 句')[0] or f[0]
        段 = [f"(源 {ID} {線} 句{(n if n is not None else '_')} {角.replace(' ', '·')} {_開關.get(角, '_')}"]
        參 = _參們(f)
        for (句號, _位), d in sorted(數格.items()):
            if 句號 == n and (str(d.get('格', '')).split('@')[0] in ' '.join(參) or str(d.get('格', '')).startswith(f'{f[0]}@') or any((re.fullmatch('-?\\d+(?:/\\d+)?', p) and str(d.get('值')) == p for p in 參))):
                段.append(f"(文 值 {_引(d.get('文'))})")
        for p in 參:
            角2 = 量角色.get(p)
            if not 角2:
                continue
            r = 角2.get('角色', '')
            層 = '預設' if '起始' in r or 角2.get('預設候選') else '概念推理'
            v = getattr(簿, '量名', {}).get(p)
            段.append(f"(補 {p}={層}:{r}{('' if v is None else '＝' + str(v))})")
        代 = [w for w in re.findall('[A-Za-z]+', 句) if w.lower() in _代名]
        實們 = [p.split('.')[0] for p in 參 if p.split('.')[0] in 人名]
        if 代 and 實們 and (not any((人名[實們[0]] == w for w in re.findall('[A-Z][a-z]+', 句)))):
            段.append(f'(指 主 {代[0]} → {實們[0]} (近 上一個專有名詞／唯一帳主:{人名[實們[0]]}) 綁定)')
        if n is not None:
            if n not in 骨快取:
                骨快取[n] = _骨段(句)
            段 += 骨快取[n]
        出.append(' '.join(段) + ')')
    for x in 推測:
        出.append(f'(源 問 {線} 問句 補集推測 _ (補 問=概念推理:{_引(x)}))')
    return 出

def 題附表(q: str):
    import 指揮前置 as 指
    import 每句出事實 as M
    q2 = 指.題面正規化(q) if hasattr(指, '題面正規化') else q
    簿, 因 = M.讀(q2)
    if 簿 is None:
        return (None, 因)
    return (簿.輸出(None)[0], 附表(簿, M._句們(q2)))
if __name__ == '__main__':
    行, 附 = 題附表(' '.join(sys.argv[1:]))
    if 行 is None:
        print(附)
    else:
        print('\n'.join(行))
        print('── 來源附表 ──')
        print('\n'.join(附))
