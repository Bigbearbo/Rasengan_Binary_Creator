# -*- coding: utf-8 -*-
import json
import os
import random
import re
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for p in (str(MOD), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
義數 = 2

def 開():
    return os.environ.get('自查同義', '0') == '1'

def _wn():
    try:
        from nltk.corpus import wordnet as wn
        wn.synsets('lose', pos='v')
        return wn
    except Exception:
        return None

def _同義原始(lem):
    wn = _wn()
    if wn is None:
        return []
    out = []
    for s in wn.synsets(lem, pos='v')[:義數]:
        同 = [l.name() for l in s.lemmas() if '_' not in l.name() and l.name() != lem]
        上 = [l.name() for h in s.hypernyms() for l in h.lemmas() if '_' not in l.name() and l.name() != lem]
        out.append((s.name(), '同義', 同))
        out.append((s.name(), '上位', 上))
    return out

def 同義原始(lem):
    try:
        from 分層 import 詞網快照 as S
        return S.查('自查同義', S.鍵(lem), lambda: _同義原始(lem))
    except Exception:
        return _同義原始(lem)

def 同義補詞(lem, tag):
    import 訂正吸收 as D
    已會 = D._已會動詞()
    out = []
    原 = 同義原始(lem)
    for k in range(0, len(原), 2):
        for 義, 關係, 詞們 in 原[k:k + 2]:
            會 = [w for w in 詞們 if w in 已會]
            if not 會:
                continue
            向 = {D._動向(w) for w in 會}
            if len(向) != 1 or None in 向:
                break
            目 = sorted(會, key=已會.index)[0]
            形 = D._變形(目, tag)
            if all((形 != x[0] for x in out)):
                類 = {'+': '增', '-': '減'}.get(next(iter(向)), str(next(iter(向))))
                out.append((形, f'WordNet {義} {關係}（{lem} → {目}，{類}）'))
            break
    return out

def _基線():
    夾 = MOD / '分層' / '候選規則' / '_工作'
    fs = sorted(夾.glob('基線_*.json'), key=lambda p: p.stat().st_mtime)
    for f in reversed(fs):
        d = json.loads(f.read_text(encoding='utf-8'))
        if len(d.get('題', {})) == 600:
            return (f, d)
    raise SystemExit('找不到 隨機開發 600 的基線快照（先跑 候選規則產生器.py 跑 --不全驗）')

def 抽拒答(n=50, 種=20261205):
    f, d = _基線()
    隨 = json.loads((MOD / '英文階梯' / '隨機池.json').read_text(encoding='utf-8'))
    開發 = set(隨['開發'])
    拒 = sorted((號 for 號, v in d['題'].items() if v.get('欄') == '拒' and 號 in 開發))
    return (f.name, random.Random(種).sample(拒, min(n, len(拒))))

def 門統計(ids):
    import 訂正吸收 as D
    列 = {x['id']: x for x in D.讀候選()}
    計 = {'候選': len(ids), '小測過': 0, '換數字過': 0, '範圍外0壞': 0, '淨效益過': 0, '生效': 0}
    明細 = []
    for i in ids:
        x = 列.get(i, {})
        x = dict(x, **x.get('候選版') or {}) if x.get('候選版') else x
        驗 = x.get('自查驗') or []
        小 = not any(('小測試沒過' in s for s in 驗)) and bool(驗)
        換 = any((s.startswith('② 換數字 ✓') for s in 驗)) and (not any((s.startswith('② 反例 ✗') for s in 驗)))
        m = next((re.search('壞 (\\d+)、救 (\\d+)', s) for s in 驗 if s.startswith('③')), None)
        壞, 救 = (int(m.group(1)), int(m.group(2))) if m else (None, None)
        計['小測過'] += 小
        計['換數字過'] += 換
        計['範圍外0壞'] += 換 and 壞 == 0
        計['淨效益過'] += 換 and 壞 is not None and (壞 * 10 <= 救)
        計['生效'] += 列.get(i, {}).get('狀態') == '自學'
        明細.append({'id': i, '左': x.get('左'), '右英': x.get('右英'), '依據': x.get('依據'), '狀態': 列.get(i, {}).get('狀態'), '來源題': (x.get('來源題') or '')[:200], '驗': 驗})
    return (計, 明細)

def 驗收(n=50, 種=20261205, 正式=False, 出=None):
    if not 正式 and (not os.environ.get('訂正候選檔')):
        sys.exit('驗收預設用複本：先設環境變數 訂正候選檔=<複本路徑>（或加 --正式）')
    os.environ['自查同義'] = '1'
    import 訂正吸收 as D
    基名, 號們 = 抽拒答(n, 種)
    清單 = Path(出 or str(D.CAND) + '.抽題.txt')
    清單.write_text('\n'.join(號們) + '\n', encoding='utf-8')
    print(f'基線 {基名}｜抽 {len(號們)} 題拒答（種 {種}）→ {清單}｜候選檔 {D.CAND}', flush=True)
    前 = {x['id'] for x in D.讀候選()}
    印 = []
    原印 = print

    def 收(*a, **k):
        印.append(' '.join((str(x) for x in a)))
        原印(*a, **k)
    import 引擎
    文 = {號: (號, q, str(g)) for 號, q, g, _s in 引擎.題集('隨機開發')}
    題們 = [文[號] for 號 in 號們 if 號 in 文]
    原題們 = D._自查題們
    D._自查題們 = lambda *_a, **_k: 題們
    D.print = 收
    try:
        D.自查(str(清單))
    finally:
        del D.print
        D._自查題們 = 原題們
    ids = [x['id'] for x in D.讀候選() if x.get('來源') == '自查' and (x['id'] not in 前 or any((x['id'] in s for s in 印)))]
    計, 明細 = 門統計(ids)
    來 = {'WordNet': 0, 'FrameNet': 0, '類比': 0}
    for s in 印:
        m = re.search('候選 (\\d+) 個（FrameNet (\\d+)、類比 (\\d+)）', s)
        if m:
            來['FrameNet'] += int(m.group(2))
            來['類比'] += int(m.group(3))
            來['WordNet'] += int(m.group(1)) - int(m.group(2)) - int(m.group(3))
    結 = {'基線': 基名, '抽題': 號們, '卡點候選（粗試前）': 來, '門': 計, '明細': 明細}
    p = Path(str(清單).replace('.抽題.txt', '.驗收.json'))
    p.write_text(json.dumps(結, ensure_ascii=False, indent=1), encoding='utf-8')
    原印(f'── 自查同義 驗收 ──\n粗試前候選：{來}\n送學規則與各道門：{計}\n明細 → {p}')
    return 結

def main():
    a = sys.argv[1:]

    def 參(名, 預=None):
        return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預
    if 參('--候選檔'):
        os.environ['訂正候選檔'] = 參('--候選檔')
    if a[:1] == ['查'] and len(a) >= 2:
        print(同義原始(a[1]))
        print(同義補詞(a[1], a[2] if len(a) > 2 else 'VB'))
    elif a[:1] == ['驗收']:
        sys.path.insert(0, '__internal__/團隊系統')
        from 排程守門 import 守門
        守門('訂正自查', f"自查同義 驗收 抽 {參('--抽', 50)} 題（英文讀解＋外池兩臂含該說法的題）", 分=30, 優先='中')
        驗收(int(參('--抽', 50)), int(參('--種', 20261205)), '--正式' in a)
    else:
        print(__doc__)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
