# -*- coding: utf-8 -*-
import json
import sys
from collections import defaultdict
from pathlib import Path
根 = Path(__file__).resolve().parents[1]
帳檔 = 根.parents[1] / '白板' / '規則變更帳.json'
略 = {'引擎採用'}

def 載(路徑, 尺們=None):
    p = Path(路徑)
    out = {}
    if p.suffix == '.jsonl':
        d = {}
        for 行 in p.read_text(encoding='utf-8').splitlines():
            if not 行.strip():
                continue
            r = json.loads(行)
            判 = r.get('判') or ('O' if r.get('主對') else 'X' if r.get('主值') is not None else '-')
            d[r['題號']] = (判, {n: set() for n in r.get('觸發', ())})
        return {'jsonl': d}
    j = json.loads(p.read_text(encoding='utf-8'))
    for 尺, v in j.items():
        if not isinstance(v, dict) or '原始作答' not in v or (尺們 and 尺 not in 尺們):
            continue
        d = {}
        for 號, 判, 作 in zip(v['ids'], v['判'], v['原始作答']):
            事 = defaultdict(set)
            for e in 作.get('事件', ()) if isinstance(作, dict) else ():
                if e['規則'] not in 略:
                    事[e['規則']].add(e['版本'])
            d[號] = (判, 事)
        out[尺] = d
    return out

def 彙總(資料):
    表 = defaultdict(lambda: {'觸發': 0, '對': 0, '錯': 0, '其他': 0, '錯題': []})
    for 號, (判, 事) in 資料.items():
        for 名 in 事:
            r = 表[名]
            r['觸發'] += 1
            if 判 == 'O':
                r['對'] += 1
            elif 判 == 'X':
                r['錯'] += 1
                r['錯題'].append(號)
            else:
                r['其他'] += 1
    return 表

def 對帳():
    if not 帳檔.exists():
        return {}
    m = defaultdict(list)
    for r in json.loads(帳檔.read_text(encoding='utf-8'))['規則']:
        for f in r.get('函式', ()):
            m[f].append(r['ID'])
    return m

def 新錯嫌疑(舊, 新):
    out = []
    for 號, (判新, 事新) in 新.items():
        if 判新 != 'X' or 號 not in 舊 or 舊[號][0] == 'X':
            continue
        事舊 = 舊[號][1]
        疑 = sorted((n for n, vs in 事新.items() if n not in 事舊 or (vs and 事舊[n] and (vs != 事舊[n]))))
        out.append({'題號': 號, '舊判': 舊[號][0], '嫌疑': 疑 or sorted(事新), '嫌疑來源': '新出現／版本變' if 疑 else '全部觸發（舊新事件相同）'})
    return out

def 印表(表, 對, 只=None):
    列 = sorted(表.items(), key=lambda kv: (-kv[1]['錯'], -kv[1]['觸發']))
    print(f"{'規則名':<40}{'觸發':>6}{'對':>6}{'錯':>6}{'其他':>6}  規則ID")
    for 名, r in 列:
        if 只 and 名 not in 只:
            continue
        print(f"{名[:38]:<40}{r['觸發']:>6}{r['對']:>6}{r['錯']:>6}{r['其他']:>6}  {','.join(對.get(名, []))}")

def main():
    a = sys.argv[1:]

    def 取(旗):
        if 旗 in a:
            i = a.index(旗)
            v = a[i + 1]
            del a[i:i + 2]
            return v
    舊, 新, 尺, 出, 只 = (取('--舊'), 取('--新'), 取('--尺'), 取('--出'), 取('--規則'))
    尺們 = {尺} if 尺 else None
    對 = 對帳()
    只集 = None
    if 只:
        只集 = {只} | {f for f, ids in 對.items() if 只 in ids}
    if 舊 and 新:
        甲, 乙 = (載(舊, 尺們), 載(新, 尺們))
        結果 = {}
        for 名 in 乙:
            if 名 not in 甲:
                continue
            表 = 彙總(乙[名])
            新錯 = 新錯嫌疑(甲[名], 乙[名])
            救 = sum((1 for 號, (判, _) in 乙[名].items() if 判 == 'O' and 號 in 甲[名] and (甲[名][號][0] != 'O')))
            print(f'== {名}：新錯 {len(新錯)}、救 {救}')
            印表(表, 對, 只集)
            for x in 新錯:
                print(f"  新錯 {x['題號']}（舊 {x['舊判']}）嫌疑：{'、'.join(x['嫌疑'])}  〔{x['嫌疑來源']}〕  ID：{','.join(sorted({i for n in x['嫌疑'] for i in 對.get(n, [])}))}")
            結果[名] = {'新錯': 新錯, '救': 救, '規則': {k: {**v, 'ID': 對.get(k, [])} for k, v in 表.items()}}
        if 出:
            Path(出).write_text(json.dumps(結果, ensure_ascii=False, indent=1), encoding='utf-8')
        return
    if not a:
        raise SystemExit(__doc__)
    for 名, 資料 in 載(a[0], 尺們).items():
        print(f'== {名}（{len(資料)} 題）')
        印表(彙總(資料), 對, 只集)
if __name__ == '__main__':
    main()
