# -*- coding: utf-8 -*-
import json
import os
import importlib.util
M = '__internal__/語法模組'
出 = os.path.join(M, '分層', '變形卡', '變形錯題回歸_1209.jsonl')
類表 = {'train-7273': ('種子·已拒', '拒'), 'train-1638': ('時間單位換算（問每月、給年）', '拒'), 'train-223': ('爭議：換說法改壞題意（two sandwiches for $3 → $3 each，Bob 飲料＝−1）', None), 'train-5287': ("答抄題數（關係鏈 1/4 of Frank's 沒讀）", '拒'), 'train-974': ('平分含己（all the people present 要算 Jessie）', '拒'), 'train-6136': ('已拒（現況）', '拒'), 'train-866': ('已拒（現況）', '拒'), 'train-6689': ('換數字·已修對（現況）', '標'), 'train-3545': ('已修對（現況）', '標'), '讀36-341換說2=13': ('已修對（現況）', '標'), '讀36-343換數1=27': ('已修對（現況）', '標'), 'train-5546': ('問句丟量（ten ten-dollar bills 整題一句）', '拒'), 'train-5423': ('回程事件沒進帳（skated back home 沒寫數＝去程合）', '標'), 'train-4431': ('標答錯：換數字式 2 同時是 cucumbers 和 twice/half，代入撞角色；主線答對', '主線'), 'train-6152': ('已拒（現況）', '拒'), 'train-6856': ('交集所求（both hockey and tennis 讀成兩層合計）', '拒'), 'train-3563': ('關係綁錯（half the number of fruits 綁到 4 apples）', '拒'), 'train-6445': ('差額關係（blue exceed green by 3 讀成 3）', '拒'), 'train-5856': ('鏈層吞句（half as long 子句吞了 mean 子句；問總時數）', '拒'), 'train-5719': ('鏈層吞句（two-thirds 子句吞了 one-quarter 子句）', '拒'), 'train-1320': ('率乘件數（$12 for each haircut × 8 haircuts 沒乘）', '拒'), 'train-434': ('目標進度（8 已有＋2 還要＝目標 10）', '標'), 'train-2229': ('列舉天數（Monday, Wednesday, and Saturday＝每週 3 次）', '拒'), 'train-2948': ('迴圈關係數（one less lego per side than 當成多 1 個）', '拒'), 'train-6535': ('時間單位換算（問每天、給兩週）', '拒')}
自造 = [('回程事件', 'Mia biked 6 miles and then jogged 3 miles to the lake. She biked all the way back home. How many miles did Mia bike in total?', '15', None), ('回程事件', 'Leo walked 5 kilometers, then ran 2 kilometers to school. Afterwards he walked the entire distance back home. How many kilometers did Leo walk?', '12', None), ('回程事件', 'Nora jogged 7 miles and swam 1 mile to reach the island, then returned home by jogging the whole way. Find the total miles Nora jogged.', '15', None), ('目標進度', 'Ava has read 6 books so far and needs 4 more books to reach her goal. What percent of her goal has she reached?', '60', None), ('目標進度', 'Sam has saved 15 stickers, and 5 additional stickers will get him to his goal. What percentage towards his goal is he?', '75', None), ('列舉天數', 'Kim tutors on Tuesday, Thursday, and Friday each week for 2 hours each time. She is paid $10 per hour. How much does she earn in 3 weeks?', '拒', ['180']), ('時間單位換算', 'A trip costs $84, and Ben will save for it over the next three weeks. On average, how many dollars does he need to save each day?', '拒', ['4']), ('率乘件數', 'Lily works as a tutor. She earns $15 for each lesson and $8 for each essay review. If Lily gives 4 lessons and 3 essay reviews, how much money will she earn?', '拒', ['84']), ('差額關係', 'Omar has 10 red marbles. The number of green marbles he owns is 4 less than the red ones. His blue marbles exceed his green marbles by 5. How many marbles does Omar have in total?', '拒', ['27']), ('交集所求', 'Out of the 400 members of a club, 1/2 play chess, and 25% of those chess players also play go. How many members play both chess and go?', '拒', ['50'])]
主線答 = {'train-4431-nvN': '14', 'train-4431-zgN': '12'}

def 建():
    spec = importlib.util.spec_from_file_location('zg', '__internal__/ZeroGPU變形.py')
    zg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(zg)
    種 = {s['種子']: s for s in zg.載種子池()}
    變 = {}
    for l in open(os.path.join(M, '英文階梯', 'GPT換說法_ZeroGPU_1209.jsonl'), encoding='utf-8'):
        d = json.loads(l)
        變[d['題號']] = d
    n = 0
    with open(出, 'w', encoding='utf-8') as f:
        for l in open(os.path.join(M, '英文階梯', 'ZeroGPU變形_判分.jsonl'), encoding='utf-8'):
            j = json.loads(l)
            if j.get('判') != '錯':
                continue
            v = 變.get(j['題號'], {})
            sid = v.get('種子', j['題號'])
            s = 種.get(sid, {})
            類, 期 = 類表[sid]
            標答 = j.get('標答') or s.get('答')
            卡 = {'題號': '變形1209-' + j['題號'], '族': '變形錯題1209', '類': j['類'], '題': v.get('題目') or s.get('題'), '原題': s.get('題') or '', '標答': 標答, '舊答': j['答'], '錯因類': 類}
            if 期 == '標':
                卡['期望'] = 標答
            elif 期 == '主線':
                卡['期望'] = 主線答[j['題號']]
                卡['說明'] = f"工廠標答 {標答} 錯（{v.get('新答算法')} 代入撞角色），照題意算＝{主線答[j['題號']]}"
            elif 期 == '拒':
                卡['期望'] = '拒'
                卡['可接受'] = [標答]
            else:
                卡['爭議'] = True
            f.write(json.dumps(卡, ensure_ascii=False) + '\n')
            n += 1
        for i, (類, 題, 期, 可) in enumerate(自造, 1):
            卡 = {'題號': f'變形1209-自造{i}', '族': '變形錯題1209', '類': '自造（換說法＋換數字）', '題': 題, '錯因類': 類, '期望': 期}
            if 可:
                卡['可接受'] = 可
            f.write(json.dumps(卡, ensure_ascii=False) + '\n')
            n += 1
        for d in json.load(open(os.path.join(M, '分層', '變形卡', '變形錯題回歸_1209_v31源.json'), encoding='utf-8')):
            卡 = {'題號': '變形1209-v31-' + d['號'], '族': '變形錯題1209·干擾量', '類': '視窗Claude造表v31反例', '題': d['題']}
            if d['號'] in v31爭議:
                卡.update(爭議=True, 說明=v31爭議[d['號']])
            elif d['正解'] == '拒':
                卡['期望'] = '拒'
            elif d['現判'] == '對':
                卡['期望'] = d['正解']
            else:
                卡.update(期望='拒', 可接受=[d['正解']])
            if d['號'] in v31舊錯:
                卡['舊答'], 卡['錯因類'] = v31舊錯[d['號']]
            f.write(json.dumps(卡, ensure_ascii=False) + '\n')
            n += 1
    print('寫', n, '張 →', 出)
v31爭議 = {'反例14·放進': 'Kim put 5 toys in a box → 問 Kim 有幾個：出題者算 10（放走）；主線讀成位置轉移、擁有不變＝15，兩讀都合理，登記爭議'}
v31舊錯 = {'反例6·唯一持有者': ('60', '別人產量（Cal made 10 shirts 加進 the store）'), '反例7·拿走': ('25', '別處來源（took 5 coins from the bank 卻從 Dee 扣）'), '反例9·拿走': ('34', '別處來源（to school from home 卻從 shelf 扣）'), '反例11·拿走': ('15', '無源拿取（Ivy took 3 pens 沒寫 from，當外來 +3）'), '反例17·問剩下': ('15→35', '群體所求／內部移轉（問 Mia and Ned 合計，只算 Mia；句面正規後迴圈又把 10 另加）'), '盲1310·盲試': ('40', '別處來源（from the storage room 卻從 hall 扣）'), '盲1313·盲試': ('15', '流出當持有（Xia sold 4 hats 當成 Xia 有 4）')}
if __name__ == '__main__':
    建()
