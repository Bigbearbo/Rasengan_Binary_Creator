# -*- coding: utf-8 -*-
import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path
G = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(G), str(G / '資訊句'), str(G / '常識')]
from 取題 import 取
import 集合 as S
from 分層 import 圈
題們 = ['train-312', 'train-328', 'train-1095', 'train-1214', 'train-1816', 'train-3446', 'train-1388', 'train-2710', 'train-76', 'train-1066']
加總類 = {'train-2710': 'animal', 'train-76': 'vegetable', 'train-1066': 'fruit', 'train-1388': 'insect'}
行式 = re.compile('^\\s*(rate|have)\\(\\s*([^,()]+?)\\s*,\\s*([^,()]+?)\\s*,\\s*(-?[\\d./]+)\\s*(?:,[^()]*)?\\)')
否式 = re.compile('^\\s*not\\(\\s*([^,()]+?)\\s*,\\s*([^,()]+?)\\s*\\)')
_單位 = {'leg': '腳數', 'tire': '輪數', 'wheel': '輪數'}

def 常識行(l):
    return '#常識' in l

def 工具補(l):
    m = 行式.match(l)
    if m and S.正(m.group(3)) in _單位:
        r = S.屬性(m.group(2), _單位[S.正(m.group(3))], 用候選=False)
        if r['種'] != '答':
            return (None, r['句'])
        v = S._值字(r['值'])
        return (l[:m.start(4)] + v + l[m.end(4):], r['句'])
    m = 否式.match(l)
    if m:
        r = S.屬於(m.group(1), m.group(2), 用候選=False)
        return (l if r['種'] == '答' and r['值'] == 0 else None, r['句'])
    return (None, '(疑 範圍 非集合常識)')

def 解(卡):
    import 解析 as J
    from 分層 import 轉換層 as C
    try:
        r = C.答(J.parse(list(卡)), 開=C.全功能)
    except Exception as e:
        return {'status': 'crash', 'reason': f'{type(e).__name__}: {str(e)[:80]}'}
    return {'status': r.get('status'), 'value': str(r.get('value')) if r.get('status') == 'ok' else None, 'reason': str(r.get('reason', ''))[:100]}

def 對(r, 標):
    try:
        return r['status'] == 'ok' and F(r['value']) == F(標)
    except Exception:
        return False

def 量甲乙():
    甲, 乙 = ([], [])
    for k in 題們:
        x = 取(k, 標答=True) if '標答' in 取.__code__.co_varnames else 取(k)
        卡, 標 = (list(x['卡']), x.get('標答'))
        if 標 is None:
            from 取題 import 開發題
            標 = next((t['標答'] for t in 開發題(標答=True) if t['題號'] == k))
        補卡, 去卡, 查們 = ([], [], [])
        for l in 卡:
            m0 = 行式.match(l)
            if 常識行(l) and (not (m0 and S.正(m0.group(3)) in _單位 or 否式.match(l))):
                補卡.append(l)
                去卡.append(l)
                continue
            if 常識行(l):
                新, 句 = 工具補(l)
                m = 行式.match(l)
                n = 否式.match(l)
                期 = (m.group(4) if m else '否') if m or n else None
                實 = 句
                查們.append({'行': l[:70], '工具': 句, '期望': 期, '對': 新 is not None and (n is not None or 新.strip() == l.strip())})
                if 新 is not None:
                    補卡.append(新)
            else:
                補卡.append(l)
                去卡.append(l)
        for q in 查們:
            甲.append({'題': k, **q})
        if k in 加總類:
            問行 = ' '.join((l for l in 卡 if l.lstrip().startswith(('ask(', '參考算法('))))
            物們 = []
            for l in 卡:
                m = re.match('^\\s*(have|change)\\(\\s*[^,()]+,\\s*([^,()]+?)\\s*,', l)
                if m and (not 常識行(l)) and (S.正(m.group(2)) not in 物們):
                    物們.append(S.正(m.group(2)))
            for 自學 in (True, False):
                原 = 圈.自學過
                if not 自學:
                    圈.自學過 = lambda a, b: 0
                try:
                    for 物 in 物們:
                        r = S.屬於(物, 加總類[k], 用候選=False)
                        期 = '是' if re.search('\\b' + re.escape(物) + 's?\\b', 問行.lower()) else '否'
                        得 = {1: '是', 0: '否'}.get(r['值'], r['種'])
                        甲.append({'題': k, '行': f'屬於({物}, {加總類[k]})', '自學': 自學, '工具': r['句'], '期望': 期, '對': 得 == 期})
                finally:
                    圈.自學過 = 原
        if any((常識行(l) for l in 卡)):
            乙.append({'題': k, '標答': 標, '原卡': 解(卡), '去常識行': 解(去卡), '工具補': 解(補卡)})
            for 欄 in ('原卡', '去常識行', '工具補'):
                乙[-1][欄]['對'] = 對(乙[-1][欄], 標)
    return (甲, 乙)
實測 = [('屬性', ('spider', '腳數')), ('屬性', ('insect', '腳數')), ('屬性', ('penguin', '會飛')), ('屬性', ('tricycle', '輪數')), ('屬性', ('octopus', '腕數')), ('屬性', ('crab', '腳數')), ('屬性', ('starfish', '腕數')), ('屬性', ('centipede', '腳數')), ('屬於', ('spider', 'insect')), ('屬於', ('wheel', 'bicycle')), ('屬於', ('block', 'town')), ('屬於', ('book', 'car')), ('屬於', ('pepper', 'vegetable'))]

def 量丙():
    S.允許連網 = True
    出 = []
    for 關, 參 in 實測:
        原 = (S.屬性(*參, 用候選=False) if 關 == '屬性' else S.屬於(*參, 用候選=False))['句']
        r = S.問模型(關, 參)
        出.append({'關係': 關, '參': list(參), '庫': 原, '問句': [S.問句(關, 參, f) for f in S.問法們['屬於' if 關 == '屬於' else '屬性是否' if 參[1] in S.是否屬性 else '屬性數']], '模型': r.get('紀錄'), '回話': r['句']})
        print(f"{關}{參}：庫 {原} ｜ 模型 → {r['句']}")
        for j in r.get('紀錄') or []:
            print('    ', j)
    return 出
反例 = [('fern', 'flower', 0), ('carrot', 'flower', 0), ('grass', 'flower', 0), ('leaf', 'flower', 0), ('spider', 'insect', 0), ('rose', 'flower', 1), ('daisy', 'flower', 1), ('tulip', 'flower', 1), ('cow', 'pet', None), ('dog', 'pet', 1), ('table', 'pet', 0), ('white horse', 'horse', 1), ('horse', 'white horse', 0), ('box of donuts', 'donut', 0), ('box of donuts', 'box', 1)]

def 量反例():
    出 = []
    for a, b, 期 in 反例:
        r = S.屬於(a, b, 用候選=False)
        對 = r['種'] == '疑' if 期 is None else r['種'] == '答' and r['值'] == 期
        if 期 == 1 and b in ('pet', 'livestock'):
            對 = 對 and ' 通常 ' in r['句'] and (r.get('方式') == '未定')
        出.append({'A': a, 'B': b, '期望': 期, '工具': r['句'], '對': 對})
    return 出

def 量繼承():
    w = S.世界().屬於('merchant', '友善NPC').設('友善NPC', '好處', 1).屬於('長老', '友善NPC').設('長老', '好處', 3).屬於('bandit', '敵對NPC').屬於('友善NPC', 'NPC').設('NPC', '會說話', '是').屬於('Tom', 'team').設('team', '好處', 5)
    例 = [('merchant', '好處', '1', '題內一層'), ('長老', '好處', '3', '子類自己寫的蓋過 友善NPC'), ('bandit', '好處', None, '敵對NPC 沒有好處'), ('merchant', '會說話', '是', '三層：merchant → 友善NPC → NPC'), ('Tom', '好處', None, '成員不繼承群體的屬性'), ('penguin', '會飛', '否', '例外蓋過 bird'), ('butterfly', '腳數', '6', '資料庫鏈：butterfly → insect')]
    出 = []
    for x, n, 期, 註 in 例:
        r = S.屬性(x, n, w, 用候選=False)
        得 = S._值字(r['值']) if r['種'] == '答' else None
        出.append({'物': x, '屬性': n, '期望': 期, '工具': r['句'], '註': 註, '對': 得 == 期 and (期 is not None or r['種'] == '缺')})
    return 出
if __name__ == '__main__':
    繼 = 量繼承()
    print('繼承：', sum((x['對'] for x in 繼)), '/', len(繼))
    for x in 繼:
        print(('  ✓ ' if x['對'] else '  ✗ ') + f"屬性({x['物']}, {x['屬性']}) 期望 {x['期望']}（{x['註']}）→ {x['工具']}")
    反 = 量反例()
    print('反例：', sum((x['對'] for x in 反)), '/', len(反))
    for x in 反:
        print(('  ✓ ' if x['對'] else '  ✗ ') + f"屬於({x['A']}, {x['B']}) 期望 {('疑' if x['期望'] is None else '是' if x['期望'] else '否')} → {x['工具']}")
    甲, 乙 = 量甲乙()
    print('甲、工具查得對不對：', sum((q['對'] for q in 甲)), '/', len(甲))
    for q in 甲:
        print(('  ✓ ' if q['對'] else '  ✗ ') + q['題'], q['行'], '→', q['工具'], '｜期望', q['期望'], '' if '自學' not in q else f"（自學{('開' if q['自學'] else '關')}）")
    print('乙、去常識行／工具補 能不能解：')
    for r in 乙:
        print(f"  {r['題']} 標答 {r['標答']}：原卡 {r['原卡']['value'] or r['原卡']['status']}{('✓' if r['原卡']['對'] else '✗')}｜去常識行 {r['去常識行']['value'] or r['去常識行']['status']}{('✓' if r['去常識行']['對'] else '✗')}｜工具補 {r['工具補']['value'] or r['工具補']['status']}{('✓' if r['工具補']['對'] else '✗')}")
    出 = {'繼承': 繼, '反例': 反, '甲': 甲, '乙': 乙, '摘要': {'繼承對': sum((x['對'] for x in 繼)), '繼承數': len(繼), '反例對': sum((x['對'] for x in 反)), '反例數': len(反), '甲對': sum((q['對'] for q in 甲)), '甲數': len(甲), '乙': {欄: sum((r[欄]['對'] for r in 乙)) for 欄 in ('原卡', '去常識行', '工具補')}, '乙數': len(乙)}}
    if '--問模型' in sys.argv:
        出['丙'] = 量丙()
    (Path(__file__).parent / 'result_集合.json').write_text(json.dumps(出, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(出['摘要'], ensure_ascii=False))
