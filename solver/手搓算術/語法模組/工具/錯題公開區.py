# -*- coding: utf-8 -*-
import json, random, re, sys, time
from fractions import Fraction
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MOD))
BOARD = Path('__internal__/錯題公開區')
錯題 = BOARD / '錯題.md'
認領 = BOARD / '認領.md'
已解 = BOARD / '已解.md'
STATE = BOARD / '板上.json'
認領頭 = '# 錯題認領（：認領的就在另一個檔寫紀錄，這樣不怕重複）\n\n要解哪題，先在下表加一列再開始；解完把狀態改成「已交」，並寫交到哪裡（主討論、規則檔、commit）。\n「清」跑完後，已經解掉的題，認領列會自動刪掉。\n\n| 題號 | 誰 | 認領時間 | 狀態 | 交到哪 |\n|---|---|---|---|---|\n'

def _同(a, g):
    try:
        return Fraction(str(a)) == Fraction(str(g).replace(',', ''))
    except Exception:
        return False

def _題庫():
    import 取題
    return {x['題號']: x for x in 取題.開發題(標答=True)}

def _跑(q):
    import 引擎
    import 英文讀解 as E
    try:
        r = 引擎.解(q)
    except Exception as e:
        r = {'答': None, '欄': '拒', '拒因': f'例外 {type(e).__name__}'}
    try:
        e = E.解(q)
    except Exception as ex:
        e = {'過程': [f'例外 {type(ex).__name__}'], '拒因': None}
    return (r, e)

def _讀板():
    return json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else []

def _寫板(板, 細):
    STATE.write_text(json.dumps(板, ensure_ascii=False, indent=0), encoding='utf-8')
    行 = [f"# 錯題公開區（{time.strftime('%m-%d %H:%M')} 更新；{len(板)} 題）\n", 'GSM8K 開發集裡引擎目前答不出（拒答）或答錯的題，已過保留題守門，全程不呼叫模型。', '每題列出英文讀解逐句讀到什麼：✅ 讀懂、❌ 卡住、🔎 部分讀到。要解的話先在 `認領.md` 登記，再把規則寫在主討論或交給線長。', '解掉的題由 `錯題公開區.py 清` 定期移到 `已解.md`。\n']
    for k in 板:
        d = 細.get(k)
        if not d:
            continue
        行.append(f"## {k}｜標答 {d['標']}｜{d['狀']}")
        行.append(f"> {d['題']}\n")
        for s in d['過程'][:25]:
            s = str(s)
            mark = '❌' if '【丟失】' in s or '沒答' in s or '讀不出' in s else '⚠️' if '【推測】' in s or '【缺常識】' in s or '【預設】' in s else '✅'
            行.append(f'- {mark} {s[:300]}')
        for s in d.get('部分通報', ()):
            行.append(f'- 🔎 {s}')
        行.append(f"\n**卡點（拒因）**：{d['因']}\n")
    錯題.write_text('\n'.join(行), encoding='utf-8')

def _細(題庫, k):
    x = 題庫[k]
    r, e = _跑(x['題目'])
    if r.get('欄') == '主' and r.get('答') is not None and _同(r['答'], x['標答']):
        return None
    狀 = '答錯 ' + str(r.get('答')) if r.get('欄') == '主' and r.get('答') is not None else '拒答'
    return {'題': x['題目'], '標': x['標答'], '狀': 狀, '過程': list(e.get('過程') or []), '部分通報': [s for s in e.get('通報') or [] if s.startswith('【可讀】')], '因': str(e.get('拒因') or r.get('拒因') or '')[:300]}

def 建(數, 板=None, 細=None):
    import 取題
    BOARD.mkdir(parents=True, exist_ok=True)
    if not 認領.exists():
        認領.write_text(認領頭, encoding='utf-8')
    題庫 = _題庫()
    板 = 板 if 板 is not None else _讀板()
    細 = 細 if 細 is not None else {}
    for k in 板:
        if k not in 細 and k in 題庫:
            d = _細(題庫, k)
            if d:
                細[k] = d
    板 = [k for k in 板 if k in 細]
    已解號 = set(re.findall('train-\\d+', 已解.read_text(encoding='utf-8'))) if 已解.exists() else set()
    名 = json.load(open(MOD / '英文階梯' / '起草' / '拒答名單_GSM8K.json', encoding='utf-8'))
    候 = [x[1] for x in 名 if x[1] in 題庫 and (not 取題.是保留(x[1])) and (x[1] not in 板) and (x[1] not in 已解號)]
    random.Random(int(time.strftime('%Y%m%d'))).shuffle(候)
    for k in 候:
        if len(板) >= 數:
            break
        d = _細(題庫, k)
        if d:
            板.append(k)
            細[k] = d
    _寫板(板, 細)
    print(f'板上 {len(板)} 題 → {錯題}')

def 清(數):
    板 = _讀板()
    題庫 = _題庫()
    留, 細, 解 = ([], {}, [])
    for k in 板:
        if k not in 題庫:
            continue
        d = _細(題庫, k)
        if d:
            留.append(k)
            細[k] = d
        else:
            解.append(k)
    if 解:
        with open(已解, 'a', encoding='utf-8') as f:
            if f.tell() == 0:
                f.write('# 已解掉的錯題（錯題公開區.py 清 自動移入）\n\n')
            for k in 解:
                f.write(f"- {time.strftime('%m-%d %H:%M')} {k}（標答 {題庫[k]['標答']}）引擎現在答對\n")
        if 認領.exists():
            L = 認領.read_text(encoding='utf-8').splitlines()
            L = [l for l in L if not any((l.startswith(f'| {k} ') or l.startswith(f'|{k}|') for k in 解))]
            認領.write_text('\n'.join(L) + '\n', encoding='utf-8')
    print(f'清：解掉 {len(解)} 題 {解[:10]}')
    建(數, 留, 細)
if __name__ == '__main__':
    a = sys.argv[1:]
    數 = int(a[a.index('--數') + 1]) if '--數' in a else 100
    if '--不排程' not in a:
        sys.path.insert(0, '__internal__/團隊系統')
        from 排程守門 import 守門
        守門('錯題公開區', '錯題公開區 建／清（引擎跑板上題）', mb=900, 分=20, 優先='高', 最多等分=240)
    if a and a[0] == '清':
        清(數)
    else:
        建(數)
