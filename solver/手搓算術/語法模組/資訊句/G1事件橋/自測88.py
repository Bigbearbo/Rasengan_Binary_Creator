# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import G1事件橋88 as 橋
rt = 橋.載入(*sys.argv[1:4])
ok = True
友 = ('打招呼', '友善')
十天漏五 = [友] * 4 + [None] + [友] * 5
長老 = [('日常1 10天第5天沒去→果子', 十天漏五, '果子', '9'), ('日常2 同上問七日獎', 十天漏五, '獎勵', '0'), ('日常3 10天都去→10＋獎3', [友] * 10, '果子', '13'), ('日常3b 同上問獎', [友] * 10, '獎勵', '1'), ('日常4 第2天沒去→第3～9天連7', [友, None] + [友] * 8, '果子', '12'), ('日常反1 語氣不友善→0', [('打招呼', '不友善')] * 3, '果子', '0'), ('日常反2 揮手→長老缺動作', [友, ('揮手', '友善')], '果子', '(缺 動作 打招呼)')]
結果 = []
for 名, 天們, 問, exp in 長老:
    r = 橋.日常(天們, 問, rt)
    got = r['value'] if r['status'] == 'ok' else r['回話']
    good = got == exp
    ok &= good
    結果.append({'例': 名, '預期': exp, 'G1': got, '對': good, **{k: r[k] for k in r if k not in ('status', 'value')}})
    print('過' if good else '錯', 名, '→', got, r.get('回話'))

def 參考(天們, 問):
    連, 總 = (0, 0)
    for 天 in 天們:
        if 天 is None:
            連 = 0
            continue
        友 = rt['外呼'].呼('長老.友善', list(天), [])
        if '拒' in 友:
            return 友['拒']
        連 = (連 + 1) * int(友['值'])
        r = rt['外呼'].呼('長老' if 問 == '果子' else '長老.七日獎', list(天), [連])
        if '拒' in r:
            return r['拒']
        總 += r['值']
    return str(總)
import random
random.seed(88)
變形 = [([None] + [友] * 7, '果子'), ([友] * 15, '果子'), ([友] * 15, '獎勵'), ([友] * 6 + [None] + [友] * 7, '獎勵')]
for _ in range(30):
    n = random.randint(1, 14)
    變形.append(([random.choice([友, 友, 友, None, ('打招呼', '不友善')]) for _ in range(n)], random.choice(['果子', '獎勵'])))
對 = 0
for 天們, 問 in 變形:
    r = 橋.日常(天們, 問, rt)
    got = r['value'] if r['status'] == 'ok' else r['回話']
    exp = 參考(天們, 問)
    if got == exp:
        對 += 1
    elif not (got.startswith('(疑 範圍 拍') and r['status'] == '拒'):
        ok = False
        print('錯 變形', 天們, 問, got, exp)
print(f'變形 {對}/{len(變形)} 同參考（其餘＝超 32 照設計拒）')
凶 = ('打招呼', '不友善')
for 問, exp in [('獎勵', '0'), ('果子', '6')]:
    r = 橋.日常([友] * 6 + [凶], 問, rt)
    good = r['status'] == 'ok' and r['value'] == exp and (r['終態']['連續'] == '0')
    ok &= good
    print('過' if good else '錯', f"第7天不友善 問{問} → {r.get('value')}（預期 {exp}），連續＝{r.get('終態', {}).get('連續')}")
r = 橋.日常([友, 凶] + [友] * 6, '果子', rt)
ok &= r['status'] == 'ok' and r['value'] == '7'
print('過' if r.get('value') == '7' else '錯', '友＋凶＋6友 → 果子', r.get('value'))
超 = 橋.日常([友] * 17, '果子', rt)
ok &= 超['status'] == '拒' and 超['回話'] == '(疑 範圍 拍 原生事件超過32)'
print('過' if 超['status'] == '拒' else '錯', '17 天 → 34 原生事件', 超['回話'])
base = ['have(tom, cupcake, 25, start). "a" #1', 'have(zed, cupcake, 7, start). "b" #1', 'transfer(tom, mary, cupcake, 5, -). "c" #2', 'transfer(tom, ann, cupcake, mul(1/2, have(tom, cupcake, ?, now)), -). "d" #3', 'change(zed, cupcake, -3, -). "e" #4']
for q, exp in [('have(mary, cupcake, ?, now)', '5'), ('have(ann, cupcake, ?, now)', '10'), ('have(tom, cupcake, ?, now)', '10'), ('have(zed, cupcake, ?, now)', '4'), ('add(have(tom, cupcake, ?, now), have(zed, cupcake, ?, now))', '14'), ('have(tom, cupcake, ?, start)', '25')]:
    r = 橋.答(base + [f'ask({q}). "q" #5'], rt)
    good = r['status'] == 'ok' and r['value'] == exp
    ok &= good
    print('過' if good else '錯', '帳本', q, r)
over = 橋.答(['have(tom, cupcake, 2, start). "a" #1', 'transfer(tom, mary, cupcake, 5, -). "c" #2', 'ask(have(tom, cupcake, ?, now)). "q" #3'], rt)
ok &= over['status'] == '拒' and over['回話'] == '(矛盾 負餘額 G1透支)'
print('過' if over['status'] == '拒' else '錯', '透支', over['回話'])
ok &= 橋.回話('橋未涵蓋：購買') == '(疑 範圍 購買 候選 程式腦)' and 橋.回話('擁有 時點不是起：evening') == '(疑 歧義 時點 evening)'
import importlib
組譯 = importlib.import_module('組譯')
參考跑 = importlib.import_module('參考')
世 = ['belong(elder, friendly npc).', 'belong(merchant, friendly npc).', 'belong(bandit, hostile npc).', 'property(friendly npc, friendly talk, fruit, 1).', 'property(hostile npc, friendly talk, fruit, 0).']
問句 = {'果子': 'ask(have(player, fruit, ?, end)).', '關係': 'ask(have(player, relation, ?, end)).', '連續': 'ask(have(player, streak, ?, end)).', '情報': 'ask(count(player, secret, ?)).', '獎勵': 'ask(count(player, bonus, ?)).'}

def 卡(npc, 段們, 問, 世界=世):
    return list(世界) + [f'repeat(greet(player, {npc}, {g}), {s}, 1, {n}).' for g, s, n in 段們] + [問句[問]]

def 鼠(lines):
    try:
        e = 組譯.編任一(lines)
    except 組譯.拒 as ex:
        return getattr(ex, '回話', str(ex))
    r = 參考跑.跑(e)
    return r['值'] if r['判'] == 'ANS' else 組譯.回話(r['值'])
記例 = [('記1 merchant 屬於 友善NPC、5 天友善 → 果子 5', 卡('merchant', [('friendly', 1, 5)], '果子'), '5'), ('記2 bandit 屬於 敵對NPC → 果子 0', 卡('bandit', [('friendly', 1, 5)], '果子'), '0'), ('記3 farmer 沒分類 → 缺 屬性', 卡('farmer', [('friendly', 1, 3)], '果子'), None), ('記4 長老 關係：友 3＋凶 1＋漏 1＋友 2 → 5（只加不扣）', 卡('elder', [('friendly', 1, 3), ('rude', 4, 1), ('friendly', 6, 2)], '關係'), '5'), ('記5 長老 情報：關係剛到門檻那天 → 1', 卡('elder', [('friendly', 1, 3), ('rude', 4, 1), ('friendly', 6, 4)], '情報'), '1'), ('記6 長老 情報：4 天不到門檻 → 0', 卡('elder', [('friendly', 1, 4)], '情報'), '0'), ('記7 merchant 連續：友 3＋凶 1＋友 2 → 2', 卡('merchant', [('friendly', 1, 3), ('rude', 4, 1), ('friendly', 5, 2)], '連續'), '2'), ('記8 merchant 問情報 → 長老才有', 卡('merchant', [('friendly', 1, 5)], '情報'), None), ('記9 兩層類＋子類蓋過：trader→merchant 類 規則 3 → 3×4＝12', ['belong(trader, merchant class).', 'belong(merchant class, friendly npc).', 'property(friendly npc, friendly talk, fruit, 1).', 'property(merchant class, friendly talk, fruit, 3).', 'repeat(greet(player, trader, friendly), 1, 1, 4).', 問句['果子']], '12'), ('記10 長老果子走舊 日常（逐指令不變）', 卡('elder', [('friendly', 1, 10)], '果子'), '13')]
for 名, lines, exp in 記例:
    r = 橋.日常卡(lines, rt)
    got = r['value'] if r['status'] == 'ok' else r['回話']
    m = 鼠(lines)
    good = str(got) == str(m) and (exp is None or str(got) == exp) and (exp is not None or r['status'] == '拒')
    ok &= good
    print('過' if good else '錯', 名, '→ G1', got, '／倉鼠', m)
random.seed(20)
同, 總 = (0, 0)
for _ in range(40):
    npc = random.choice(['elder', 'merchant', 'bandit'])
    問 = random.choice(['關係', '連續', '情報', '果子'] if npc == 'elder' else ['關係', '連續', '果子'])
    段, d = ([], 1)
    for _ in range(random.randint(1, 4)):
        d += random.randint(0, 1)
        n = random.randint(1, 3)
        段.append((random.choice(['friendly', 'friendly', 'rude', 'polite']), d, n))
        d += n
    lines = 卡(npc, 段, 問)
    r = 橋.日常卡(lines, rt)
    got = r['value'] if r['status'] == 'ok' else r['回話']
    if got == '(疑 範圍 拍 原生事件超過32)':
        continue
    總 += 1
    m = 鼠(lines)
    if str(got) == str(m):
        同 += 1
    else:
        ok = False
        print('錯 記憶變形', npc, 問, 段, 'G1', got, '倉鼠', m)
print(f'記憶日常 變形 {同}/{總} 同倉鼠')
ok &= not 橋.開()
if len(sys.argv) > 4:
    Path(sys.argv[4]).write_text(json.dumps({'長老': 結果, '螺旋宣告': 橋.螺旋宣告, 'OK': bool(ok)}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
print('OK' if ok else 'FAIL')
