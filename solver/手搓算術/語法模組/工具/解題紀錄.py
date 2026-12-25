# -*- coding: utf-8 -*-
import functools, json, os, re, sys
模 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def 照順序(話: list) -> list:
    return [re.sub(' at 0x[0-9A-Fa-f]+', '', str(x))[:400] for x in 話]

def 接上(記: list):
    import 載入, 指揮, 描述入口, 三線_造表線

    def 包(模組, 名, 誰, 說):
        原 = getattr(模組, 名)

        @functools.wraps(原)
        def 新(*a, **k):
            r = 原(*a, **k)
            try:
                記.extend((f'{誰}｜{x}' for x in 說(a, r)))
            except Exception as e:
                記.append(f'{誰}｜記不到 {type(e).__name__}: {e}')
            記.extend((f'{誰}｜{x}' for x in 載入.沒拿到()))
            return r
        setattr(模組, 名, 新)
    包(描述入口, '解', '新入口', lambda a, r: [f'題 {a[0]}', *r.get('行們', []), f"判 {r.get('判')} 答 {r.get('答')} 因 {r.get('因')}"])
    包(三線_造表線, '造表', '舊版小程式', lambda a, z: [f'題 {a[0]}', *(z.get('載入') or []), *(f'還原 {x}' for x in z.get('還原') or []), *(f"走過 {'/'.join(map(str, x))}" for x in z.get('走過') or []), f"值 {z.get('值')} 說 {z.get('說')}"])
    包(指揮, '解一題', '指揮', lambda a, r: [f'題 {a[0]}', *(f"{源} 說 {x.get('判')} {x.get('值')}" for 源, x in 指揮.末各源 if isinstance(x, dict)), f"走 {'、'.join(指揮.末路)}", f"答 {r.get('答')} 因 {r.get('因')}"])
    return 指揮

def 第一個不一樣(甲: list, 乙: list):
    for i in range(max(len(甲), len(乙))):
        a, b = (x[i] if i < len(x) else '（到這裡就停了）' for x in (甲, 乙))
        if a != b:
            return (i, a, b)
    return None

def 記(題檔, 出, 看沒跑到=False):
    題檔, 出 = (os.path.abspath(題檔), os.path.abspath(出))
    sys.path[:0] = [模]
    os.chdir(模)
    話, 跑到 = ([], set())
    指揮 = 接上(話)
    if 看沒跑到:
        sys.setprofile(lambda f, 事, _: 跑到.add(f.f_code.co_filename) if 事 == 'call' and f.f_code.co_name != '<module>' else None)
    with open(題檔, encoding='utf-8') as f, open(出, 'w', encoding='utf-8', newline='\n') as g:
        for l in f:
            if l.strip():
                d = json.loads(l)
                話.clear()
                r = 指揮.解一題(d.get('題目') or d.get('題'))
                g.write(json.dumps({'題號': str(d['題號']), '答': str(r.get('答')), '話': 照順序(話)}, ensure_ascii=False) + '\n')
    if 看沒跑到:
        sys.setprofile(None)
        跑 = {os.path.basename(p)[:-3] for p in 跑到 if os.path.abspath(p).startswith(模)}
        載 = {os.path.basename(m.__file__)[:-3] for m in list(sys.modules.values()) if (getattr(m, '__file__', None) or '').startswith(模) and m.__file__.endswith('.py')}
        print('載進來、整批題卻一次都沒跑到', len(載 - 跑), '：', '、'.join(sorted(載 - 跑)))

def 比(甲, 乙) -> int:
    A, B = ({d['題號']: d for d in map(json.loads, open(p, encoding='utf-8'))} for p in (甲, 乙))
    n = 0
    for 號 in A:
        if 號 in B and (差 := 第一個不一樣(A[號]['話'], B[號]['話'])):
            n += 1
            print(f"{號}\u3000答 {A[號]['答']} ↔ {B[號]['答']}\u3000第 {差[0] + 1} 句開始不一樣\n   甲 {差[1]}\n   乙 {差[2]}")
    print(f'比了 {len(A.keys() & B.keys())} 題，說得不一樣 {n}')
    return n

def 自測():
    assert 第一個不一樣(['甲｜1', '乙｜2'], ['甲｜1', '乙｜2']) is None
    assert 第一個不一樣(['甲｜1', '乙｜2'], ['甲｜1', '乙｜沒載到 團隊參數', '乙｜2']) == (1, '乙｜2', '乙｜沒載到 團隊參數')
    assert 第一個不一樣(['甲｜1'], []) == (0, '甲｜1', '（到這裡就停了）')
    assert 照順序(['<f at 0x00FF>']) == ['<f>']
    print('解題紀錄 自測：全過')
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['記']:
        記(a[1], a[2], '--沒跑到' in a)
    elif a[:1] == ['比']:
        比(a[1], a[2])
    else:
        自測()
