# -*- coding: utf-8 -*-
import json, os, re, sys, time, collections
帳檔 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '讀不懂帳.jsonl')
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import 載入
if (載入.團隊系統 / '同步降頻.py').exists():
    帳檔 = str(載入.模組('同步降頻').常寫(帳檔))

def 報(輸入):
    if isinstance(輸入, str):
        輸入 = {'句': 輸入}
    句 = str(輸入.get('句', '')).strip()
    if not 句:
        return {'收': False, '因': '沒有句子'}
    r = {'t': time.strftime('%Y-%m-%d %H:%M'), '句': 句, '線': str(輸入.get('線', '?')), '卡點': str(輸入.get('卡點', '')).strip().lower(), '原因': str(輸入.get('原因', '')), '題號': 輸入.get('題號'), '標答': 輸入.get('標答'), '權': int(輸入.get('權') or 1)}
    _追加(帳檔, json.dumps(r, ensure_ascii=False))
    return {'收': True, '卡點': r['卡點'] or '（未標）'}

def _追加(路, 行):
    try:
        __import__('鎖追加_入口').追加(路, 行)
    except ImportError:
        with open(路, 'a', encoding='utf-8', newline='\n') as f:
            f.write(行 + '\n')

def 佇列(n=20):
    if not os.path.exists(帳檔):
        return []
    組 = collections.defaultdict(list)
    for l in open(帳檔, encoding='utf-8'):
        try:
            r = json.loads(l)
        except ValueError:
            continue
        組[r.get('卡點') or '（未標）'].append(r)
    out = []
    for 卡, rs in 組.items():
        線們 = sorted({r['線'] for r in rs})
        字數 = sum((len(re.findall("[A-Za-z']+", r['句'])) for r in rs)) / len(rs)
        out.append({'卡點': 卡, '線數': len(線們), '線': 線們, '句數': sum((r.get('權', 1) for r in rs)), '平均字數': round(字數, 1), '例': rs[0]['句'][:120]})
    out.sort(key=lambda x: (x['卡點'] == '（未標）', -x['線數'], -x['句數'], x['平均字數']))
    for i, x in enumerate(out, 1):
        x['學習順序'] = i
    for x in out[:n]:
        x.update(_卡點程度(x['卡點']))
    return out[:n]

def _卡點程度(卡點):
    try:
        if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import 介面 as 字典
        字們 = re.findall("[A-Za-z']+", 卡點)
        列 = [字典.叫('詞.程度', w, 誰='讀不懂佇列', 記帳=False)['值'] or {} for w in 字們]
    except Exception:
        return {'程度': None, '小學字': '?'}
    if not 列:
        return {'程度': None, '小學字': '?'}
    lv = [r.get('程度') for r in 列]
    小 = [r.get('小學字') for r in 列]
    return {'程度': None if None in lv else max(lv), '小學字': '?' if None in 小 else '✔' if all(小) else '✘'}
回覆檔 = os.environ.get('讀不懂回覆檔') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '讀不懂回覆.jsonl')

def 回覆(輸入):
    句 = str(輸入.get('句', '')).strip()
    列 = [str(x).strip() for x in 輸入.get('表列') or [] if str(x).strip()]
    if not 句 or not 列:
        return {'收': False, '因': '要有 句 和 表列'}
    r = {'t': time.strftime('%Y-%m-%d %H:%M'), '句': 句, '表列': 列, '線': str(輸入.get('線', '?')), '題號': 輸入.get('題號')}
    _追加(回覆檔, json.dumps(r, ensure_ascii=False))
    return {'收': True}

def 表列們(題文):
    if not os.path.exists(回覆檔):
        return []
    最新 = {}
    for l in open(回覆檔, encoding='utf-8'):
        try:
            r = json.loads(l)
        except ValueError:
            continue
        if r.get('句') and r['句'] in 題文:
            最新[r['句']] = r
    return list(最新.values())
if __name__ == '__main__':
    if sys.argv[1:2] == ['佇列']:
        for x in 佇列(int(sys.argv[2]) if len(sys.argv) > 2 else 20):
            print(f"{x['學習順序']:>3}. {x['卡點']}｜小學字？{x['小學字']}（程度 {(x['程度'] if x['程度'] is not None else '?')}）｜{x['線數']} 線 {x['句數']} 句｜{'、'.join(x['線'])}｜例：{x['例']}")
