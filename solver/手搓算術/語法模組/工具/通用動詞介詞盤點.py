# -*- coding: utf-8 -*-
import json
import os
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
ROOT = MOD.parents[2]
os.chdir(MOD)
sys.path[:0] = [str(MOD), str(MOD / '工具')]
動詞們 = [('得到（自己的變多）', '+N', 'Tom had 14 marbles. He {v} 5 marbles. How many marbles does Tom have now?', 19, 'got:get,gets,getting received:receive,receives bought:buy,buys,buying found:find,finds collected:collect,collects earned:earn,earns won:win,wins gained:gain,gains made:make,makes picked:pick,picks gathered:gather,gathers added:add,adds acquired:acquire borrowed:borrow,borrows saved:save,saves caught:catch,catches purchased:purchase,purchases'), ('失去（自己的變少）', '−N', 'Tom had 14 marbles. He {v} 5 marbles. How many marbles does Tom have now?', 9, 'lost:lose,loses,losing sold:sell,sells,selling used:use,uses,using spent:spend,spends dropped:drop,drops broke:break,breaks donated:donate,donates removed:remove,removes discarded:discard returned:return,returns ate:eat,eats,eating destroyed:destroy wasted:waste misplaced:misplace'), ('拿掉（片語動詞）', '−N', 'Tom had 14 marbles. He {v} 5 marbles. How many marbles does Tom have now?', 9, 'gave away:give away,gives away; threw away:throw away,throws away; took out:take out,takes out; used up:use up,uses up; threw out:throw out; handed out:hand out,hands out; passed out:pass out'), ('給人（甲少乙多）', '甲→乙', 'Tom had 14 marbles. Ben had 3 marbles. Tom {v} 5 marbles to Ben. How many marbles does Ben have now?', 8, 'gave:give,gives,giving handed:hand,hands passed:pass,passes sent:send,sends lent:lend,lends sold:sell,sells donated:donate,donates transferred:transfer moved:move,moves returned:return brought:bring,brings'), ('拿走（乙少甲多）', '乙→甲', 'Tom had 14 marbles. Ben had 3 marbles. Ben {v} 5 marbles from Tom. How many marbles does Tom have now?', 9, 'took:take,takes,taking got:get,gets received:receive borrowed:borrow stole:steal bought:buy grabbed:grab won:win collected:collect'), ('擁有', '有 N', 'Tom {v} 5 marbles. Ben has 3 marbles. How many marbles do they have altogether?', 8, 'has:have,had owns:own,owned holds:hold,held keeps:keep,kept possesses:possess carries:carry,carried'), ('裝著', '容器有 N', 'A box {v} 12 pens. How many pens are in 3 boxes?', 36, 'holds:hold,held contains:contain,contained has:have,had carries:carry fits:fit stores:store packs:pack includes:include'), ('做出來', '產生 N', 'Tom {v} 5 toys each day. How many toys does he {b} in 4 days?', 20, 'makes:make,made builds:build,built paints:paint,painted produces:produce,produced creates:create,created writes:write,wrote reads:read bakes:bake,baked sells:sell,sold plants:plant,planted washes:wash,washed packs:pack,packed draws:draw,drew types:type,typed'), ('花錢／值錢', '單價', 'One pen {v} 3 dollars. How much do 4 pens cost?', 12, 'costs:cost; sells for:sell for,sold for; is worth:worth; goes for:go for; is priced at:priced at'), ('變多／變少', '量自己變', 'The price of a toy was 14 dollars. It {v} 5 dollars. What is the price now?', 19, 'increased by:increase,increases,increased; rose by:rise,rises,rose; went up by:go up,goes up,went up; climbed by:climb,climbed; grew by:grow,grows,grew; jumped by:jump,jumped'), ('變少（量自己變）', '量自己變', 'The price of a toy was 14 dollars. It {v} 5 dollars. What is the price now?', 9, 'decreased by:decrease,decreases,decreased; fell by:fall,falls,fell; dropped by:drop,drops,dropped; went down by:go down,goes down,went down; declined by:decline,declined; shrank by:shrink,shrank; was reduced by:reduce,reduced'), ('分', '÷', 'Tom {v} 20 marbles equally among 4 friends. How many marbles does each friend get?', 5, 'divided:divide,divides; split:splits; shared:share,shares; distributed:distribute; gave out:give out; separated:separate'), ('裝在一起／分裝', '÷每份', 'Tom {v} 20 marbles into bags of 4. How many bags does he need?', 5, 'put:puts packed:pack,packs sorted:sort placed:place,places divided:divide grouped:group packaged:package'), ('移動', '距離', 'A car {v} 60 miles in 2 hours. How many miles does it go in 1 hour?', 30, 'travels:travel,traveled drives:drive,drove goes:go,went moves:move,moved covers:cover,covered runs:run,ran')]
介們 = [('of', '整體的一部分', [('Tom has 20 marbles. 5 of the marbles are red. How many are not red?', 15), ('Tom has 20 marbles. One fourth of the marbles are red. How many are red?', 5)]), ('of', '裝著什麼', [('Tom has 3 bags of 5 marbles. How many marbles does he have?', 15), ('Tom has 3 boxes of pens. Each box has 5 pens. How many pens does he have?', 15)]), ('for', '價錢', [('Tom bought 4 pens for 3 dollars each. How much did he spend?', 12), ('Tom bought 4 pens for 12 dollars. How much did each pen cost?', 3)]), ('for', '持續多久', [('Tom walks 3 miles an hour for 4 hours. How far does he walk?', 12), ('Tom reads 5 pages every day for 4 days. How many pages does he read?', 20)]), ('for', '給誰', [('Tom bought 5 pens for Ben and 3 pens for Sam. How many pens did he buy?', 8), ('Tom bakes 2 cookies for each of his 6 friends. How many cookies does he bake?', 12)]), ('at', '單價', [('Tom bought 4 pens at 3 dollars each. How much did he spend?', 12), ('Tom sold 4 toys at 3 dollars per toy. How much money did he make?', 12)]), ('at', '速度', [('A car travels at 60 miles per hour for 2 hours. How far does it go?', 120), ('Tom types at 50 words per minute. How many words does he type in 3 minutes?', 150)]), ('in', '在裡面', [('There are 5 pens in a box. There are 3 boxes. How many pens are there?', 15), ('There are 5 pens in each of 3 boxes. How many pens are there?', 15)]), ('in', '花多久', [('Tom reads 20 pages in 4 hours. How many pages does he read per hour?', 5), ('Tom paints 3 rooms in 6 hours. How long does it take him to paint 1 room?', 2)]), ('by', '差多少', [('The price of a toy was 14 dollars. It went up by 5 dollars. What is the price now?', 19), ('Tom has 14 marbles. Ben beats him by 5. How many marbles does Ben have?', 19)]), ('by', '長乘寬', [('A garden is 6 meters by 4 meters. What is its area?', 24), ('A room measures 5 feet by 8 feet. What is the area of the room?', 40)]), ('from／to', '從甲到乙（移轉）', [('Tom had 14 marbles. Ben took 5 marbles from Tom. How many marbles does Tom have now?', 9), ('Tom had 14 marbles. He got 5 marbles from Ben. How many marbles does Tom have now?', 19)]), ('from／to', '從多少變到多少', [('The price rose from 14 dollars to 19 dollars. By how much did the price increase?', 5), ('Tom read from page 11 to page 20. How many pages did he read?', 10)]), ('from／to', '時間起訖', [('Tom works from 9:00 am to 5:00 pm. How many hours does he work?', 8), ('A movie runs from 2 pm to 5 pm. How many hours long is it?', 3)]), ('with', '帶著／裝著', [('Tom has 3 boxes with 5 pens in each box. How many pens does he have?', 15), ('There are 4 tables with 6 chairs each. How many chairs are there?', 24)]), ('with', '用掉後剩下', [('Tom had 14 marbles. He was left with 9 marbles after giving some to Ben. How many did he give to Ben?', 5), ('Tom ended up with 9 marbles after losing 5. How many marbles did he have at first?', 14)]), ('per／a', '每', [('Tom earns 8 dollars an hour. How much does he earn in 5 hours?', 40), ('Tom drinks 3 cups a day. How many cups does he drink in 7 days?', 21)]), ('between／among', '分給', [('20 marbles are shared equally between Tom and Ben. How many marbles does Tom get?', 10), ('20 marbles are divided equally among 5 children. How many marbles does each child get?', 4)]), ('between', '相差', [('Tom has 14 marbles and Ben has 5. What is the difference between their numbers of marbles?', 9), ('What is the distance between two towns if a car takes 2 hours at 60 miles per hour?', 120)]), ('out of', '幾個裡面有幾個', [('3 out of every 5 students are girls. There are 20 students. How many are girls?', 12), ('Tom answered 15 out of 20 questions correctly. How many did he get wrong?', 5)]), ('into', '分成', [('Tom cut a 20 meter rope into 4 equal pieces. How long is each piece?', 5), ('Tom divides 20 marbles into 4 equal groups. How many marbles are in each group?', 5)]), ('after／before', '先後', [('Tom has 9 marbles after giving away 5. How many did he have before?', 14), ('Tom had 14 marbles before he lost 5. How many does he have now?', 9)]), ('than', '比較', [('Tom has 5 more marbles than Ben. Ben has 9. How many marbles does Tom have?', 14), ('Tom is 5 years older than Ben. Ben is 9 years old. How old is Tom?', 14)])]

def 主():
    import 指揮前置 as Z
    挖 = json.load(open('__internal__/挖拒.json', encoding='utf-8'))
    挖 = 挖 if isinstance(挖, list) else next((v for v in 挖.values() if isinstance(v, list)))
    題們 = [(x.get('題') or '' if isinstance(x, dict) else str(x[0])).lower() for x in 挖]

    def 試(q, a):
        x = Z.事實表答(q)
        if x.get('判') != '答':
            return ('拒', None)
        try:
            對 = Fraction(str(x['答'])) == Fraction(str(a))
        except (ValueError, ZeroDivisionError):
            對 = False
        return ('對', None) if 對 else ('錯', x['答'])
    動行, 介行, 錯們 = ([], [], [])
    for 名, 意, 句, 答, 串 in 動詞們:
        項 = [x.strip().split(':') for x in (串.split(';') if ';' in 串 else 串.split())]
        列 = {'對': [], '錯': [], '拒': []}
        for 過, 其他 in 項:
            原 = 其他.split(',')[0]
            q = 句.replace('{v}', 過).replace('{b}', 原)
            k, 得 = 試(q, 答)
            次 = sum((bool(re.search('\\b(?:' + '|'.join(map(re.escape, [過] + 其他.split(','))) + ')\\b', t)) for t in 題們))
            列[k].append((過, 次))
            if k == '錯':
                錯們.append(f'{過}（{名}）：答 {得}，應 {答}：{q}')
        動行.append((名, 意, 列))
    for 介, 用, 測 in 介們:
        r = [(q, a, *試(q, a)) for q, a in 測]
        介行.append((介, 用, r))
        錯們 += [f'{介}（{用}）：答 {得}，應 {a}：{q}' for q, a, k, 得 in r if k == '錯']
    串 = lambda xs: '、'.join((f'{w}({n})' for w, n in sorted(xs, key=lambda x: -x[1]))) or '—'
    總 = {k: sum((len(列[k]) for _, _, 列 in 動行)) for k in '對錯拒'}
    介總 = {k: sum((x[2] == k for _, _, r in 介行 for x in r)) for k in '對錯拒'}
    出 = ['# 通用動詞、介係詞帳', '', f"{time.strftime('%m-%d %H:%M')} 由 `工具/通用動詞介詞盤點.py` 產生（重跑就更新，別手改）。。", '', f"動詞：同一句只換動詞，試 {sum(總.values())} 個（同一個動詞在不同概念各算一次）：對 {總['對']}／錯 {總['錯']}／拒 {總['拒']}。括號＝{len(題們)} 題 GSM8K 開發題裡有幾題用到（含各種變化，沒分意思）。", f"介係詞：{len(介行)} 種用法各 2 句：對 {介總['對']}／錯 {介總['錯']}／拒 {介總['拒']}。", '', '## 答錯的（先修）'] + [f'- {x}' for x in 錯們] + (['- 沒有'] if not 錯們 else [])
    出 += ['', '## 動詞', '| 概念 | 意思 | 會的 | 還不會的 |', '|---|---|---|---|']
    出 += [f"| {名} | {意} | {串(列['對'])} | {串(列['拒'] + 列['錯'])} |" for 名, 意, 列 in 動行]
    出 += ['', '## 介係詞', '| 介係詞 | 用法 | 對/錯/拒 | 還不會的句子 |', '|---|---|---|---|']
    出 += [f"| {介} | {用} | {sum((x[2] == '對' for x in r))}/{sum((x[2] == '錯' for x in r))}/{sum((x[2] == '拒' for x in r))} | {'；'.join((x[0] for x in r if x[2] != '對')) or '—'} |" for 介, 用, r in 介行]
    (ROOT / '白板' / '通用動詞介詞帳.md').write_text('\n'.join(出) + '\n', encoding='utf-8', newline='\n')
    print('\n'.join(出))
if __name__ == '__main__':
    主()
