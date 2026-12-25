# -*- coding: utf-8 -*-
import datetime, json, os, sys
模 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
名單 = os.path.join(模, '分層', '雲端環境差.jsonl')

def 讀(p):
    if not os.path.exists(p):
        return []
    with open(p, encoding='utf-8') as f:
        return [json.loads(l) for l in f if l.strip()]

def 分(舊, 新, 題, 解, 已記=()):
    退, 差, 發 = ([], [], [])
    for 號, v in 新.items():
        if 舊.get(號) != '對' or v == '對' or 號 not in 題:
            continue
        q, a = 題[號]
        if not 解(q, a):
            退.append(號)
            continue
        差.append(號)
        if q not in 已記:
            發.append(號)
    return (退, 差, 發)

def main(a):
    a[:3] = [os.path.abspath(p) for p in a[:3]]
    版 = a[a.index('--記') + 1] if '--記' in a else None
    舊, 新 = ({str(d['題號']): d.get('verdict') for d in 讀(p)} for p in a[:2])
    題 = {str(d['題號']): (d.get('題目') or d.get('題'), str(d.get('標答') or d.get('標'))) for d in 讀(a[2])}
    樹 = a[a.index('--樹') + 1] + '/專案/手搓算術/語法模組' if '--樹' in a else 模
    sys.path[:0] = [樹, 樹 + '/工具']
    os.chdir(樹)
    import 指揮, 對答案

    def 解(q, 標):
        r = 指揮.解一題(q)
        return r.get('答') is not None and 對答案.同(r['答'], 標)
    退, 差, 發 = 分(舊, 新, 題, 解, {d['題目'] for d in 讀(名單)})
    for 名, 串 in (('退步', 退), ('雲端差（電腦對）', 差), ('其中第一次看到的', 發)):
        print(名, len(串))
        for 號 in 串:
            print('   ', 號, '｜', 題[號][0][:150])
    if 版 and 發:
        with open(名單, 'a', encoding='utf-8', newline='\n') as f:
            for 號 in 發:
                f.write(json.dumps({'題號': 號, '題目': 題[號][0], '標答': 題[號][1], '版本': 版, '日期': f'{datetime.date.today()}'}, ensure_ascii=False) + '\n')
        print('記進名單', len(發))

def 自測():
    題 = {'a': ('甲', '1'), 'b': ('乙', '2'), 'c': ('丙', '3'), 'd': ('丁', '4')}
    舊 = {'a': '對', 'b': '對', 'c': '拒', 'd': '對'}
    新 = {'a': '拒', 'b': '拒', 'c': '拒', 'd': '對'}
    assert 分(舊, 新, 題, lambda q, a: q == '甲') == (['b'], ['a'], ['a'])
    assert 分(舊, 新, 題, lambda q, a: q == '甲', {'甲'}) == (['b'], ['a'], [])
    assert 分(舊, 新, 題, lambda q, a: False, {'甲'}) == (['a', 'b'], [], [])
    print('雲端差 自測：全過')
if __name__ == '__main__':
    自測() if '--自測' in sys.argv else main(sys.argv[1:])
