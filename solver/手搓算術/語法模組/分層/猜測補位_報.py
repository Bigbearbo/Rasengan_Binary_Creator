# -*- coding: utf-8 -*-
import json
import re
import sys
from pathlib import Path
螺旋宣告 = {'名': '猜測補位_報', '檔': '分層\\猜測補位_報.py', '階': 1, '吃': [], '禁': [], '寫': [], '來源洞': ['train-46'], '前綴': '猜測·報', '開關': '--不要推測轉正', '算': [], '守': ['保留題、新題只量不批', '≥3 題開發答對、0 錯、變形全對才升格'], '入口': '命令列', '註': '推測答成績欄＋推測轉正帳'}
候檔 = Path(__file__).resolve().parent / '推測候選.jsonl'
錯率上限 = 0.02
升格門檻 = 3

def 可升格(對題們, 錯題們, 變形全對):
    if 錯題們:
        return '作廢'
    if len(set(對題們)) >= 升格門檻 and 變形全對:
        return '已批'
    return '候選'

def _假設型(記):
    m = re.search('子物 (.+?) 相加', 記 or '')
    子 = m.group(1).split('＋') if m else []
    依 = '動詞加總' if '動詞加總' in (記 or '') else 'WordNet' if 'WordNet' in (記 or '') else '結構'
    單 = re.search('同單位[（(]([a-z ]+)[）)]', 記 or '')
    頻 = re.search('同頻率[（)]?([a-z\\-—]*)', 記 or '')
    return ('所求物沒有帳', 'H0 動詞加總' if 依 == '動詞加總' else 'H1 上位詞合計', {'子物數': len(子), '依據': 依, '單位字尾': 單.group(1) if 單 else None, '讀成率': '讀成率' in (記 or '')})

def 主(路徑, 變形路徑=None, 寫=False):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    try:
        from 取題 import 是保留
        from 抽題 import 載帳本
    finally:
        sys.path.pop(0)
    批對照 = {k: 名 for 名, 塊 in 載帳本()['塊'].items() for k in 塊['題號']}
    d = json.loads(Path(路徑).read_text(encoding='utf-8'))
    推 = d.get('推測答（猜測補位；保留題只報總數）', {})
    逐 = {}
    for 臂, r in d['結果'].items():
        for k, v in r.get('逐題（不含批次2）', {}).items():
            if v.get('推測') and (not 是保留(k)):
                逐[k] = v
    總 = 推.get('題數', 0)
    對 = sum((1 for v in 逐.values() if v['判'] == '對'))
    錯 = sum((1 for v in 逐.values() if v['判'] == '錯'))
    print(f'推測答：總 {總}（含保留，保留只報總數）；列出 {len(逐)} 題：對 {對}／錯 {錯}' + (f'；錯率 {錯 / len(逐):.1%}' if 逐 else ''))
    if 逐 and 錯 / len(逐) > 錯率上限:
        print(f'警告：推測答錯率超過 {錯率上限:.0%} → 收緊（猜測補位的 否決條件）')
    for k, v in sorted(逐.items()):
        print(f"  {k} {v['判']} 值={v['值']} 標={v['標']} {v['推測'][:150]}")
    候 = []
    if 候檔.exists():
        候 = [json.loads(l) for l in 候檔.read_text(encoding='utf-8').splitlines() if l.strip()]
    舊證據 = [c for c in 候 if c.get('類') in {'候選', '作廢'} and (not 是保留(c['題號'])) and (c['類'] == '作廢' or _舊批(批對照.get(c['題號'])))]
    新 = []
    for k, v in 逐.items():
        批名 = 批對照.get(k)
        批 = f'{批名}_寫手A' if 批名 and 批名.startswith('批次') else None
        缺, 假, 條 = _假設型(v['推測'])
        if v['判'] == '對' and _舊批(批名):
            新.append({'類': '候選', '題號': k, '缺口': 缺, '假設': 假, '條件': 條, '結果': '對', '批': 批})
        elif v['判'] == '錯':
            新.append({'類': '作廢', '題號': k, '缺口': 缺, '假設': 假, '原因': f"{k} 推測答錯（值 {v['值']}、標 {v['標']}）"})
        else:
            新.append({'類': '只量', '題號': k, '缺口': 缺, '假設': 假, '批': 批, '結果': v['判']})
    變形全對 = None
    if 變形路徑:
        dv = json.loads(Path(變形路徑).read_text(encoding='utf-8'))
        對題 = set()
        全題 = set()
        for r in dv['結果'].values():
            for k, v in r.get('逐題（不含批次2）', {}).items():
                全題.add(k)
                if v['判'] == '對':
                    對題.add(k)
        變形全對 = bool(全題) and 全題 <= 對題
        print(f'變形卡：{len(對題)}／{len(全題)} 對' + ('（全對）' if 變形全對 else ''))
    已 = {(c['缺口'], c['假設']) for c in 候 if c.get('類') == '已批'}
    作 = {(c['缺口'], c['假設']) for c in 舊證據 if c['類'] == '作廢'} | {(c['缺口'], c['假設']) for c in 新 if c['類'] == '作廢'}
    題集 = {}
    for c in 舊證據 + 新:
        if c.get('類') == '候選':
            題集.setdefault((c['缺口'], c['假設']), set()).add(c['題號'])
    升 = []
    for key, 題們 in 題集.items():
        if key in 已 or key in 作:
            continue
        if 可升格(題們, (), 變形全對) == '已批':
            升.append({'類': '已批', '缺口': key[0], '假設': key[1], '依據題': sorted(題們), '變形': '全對', '螺旋宣告': {'開關': '--不要推測轉正', '階': 2, '來源': '猜測補位'}, '時間': '12-03'})
    print('候選（開發答對、不同題數）：', {f'{a}/{b}': len(s) for (a, b), s in 題集.items()}, '；升格：', [x['假設'] for x in 升], '；作廢：', sorted(作))
    if 寫:
        舊題 = {(c.get('題號'), c.get('類')) for c in 候}
        with 候檔.open('a', encoding='utf-8') as f:
            for c in 新 + 升:
                if c.get('題號') is not None and (c['題號'], c['類']) in 舊題:
                    continue
                f.write(json.dumps(c, ensure_ascii=False) + '\n')

def _舊批(批名):
    m = re.fullmatch('批次([0-9]+)', 批名 or '')
    return bool(m and int(m[1]) < 33)
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    變 = a[a.index('--變形') + 1] if '--變形' in a else None
    主(a[0], 變, '--寫' in a)
