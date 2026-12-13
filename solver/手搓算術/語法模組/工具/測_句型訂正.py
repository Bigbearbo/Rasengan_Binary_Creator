# -*- coding: utf-8 -*-
import os
import sys
import tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
os.environ['訂正候選檔'] = os.path.join(tempfile.mkdtemp(), 'cand.jsonl')
import 句型改寫 as JX
import 訂正吸收 as 訂
壞 = []

def 驗(名, 條件):
    print(('✓ ' if 條件 else '✗ ') + 名)
    if not 條件:
        壞.append(名)

def R(左, 右, **k):
    return [dict({'id': 't', '左句型': 左, '右句型': 右}, **k)]
驗('解析 => 是句型層', 訂.解析('訂正: A lends B to C => C borrows B from A') == {'層': '句型', '左': 'A lends B to C', '右': 'C borrows B from A', '範圍': None})
驗('解析 = 仍是詞層', 訂.解析('訂正: booked = occupied')['層'] == '詞')
驗('解析 第N句 = 仍是句層', 訂.解析('訂正: 第3句 = How many')['層'] == '句')
驗('換位 lends→borrows', JX.改寫迴圈('Tom lends 6 marbles to Mia.', R('A lends B to C', 'C borrows B from A'), 解壓=False)[0] == 'Mia borrows 6 marbles from Tom.')
驗('過去式自動變體', JX.改寫迴圈('Tom lent 6 marbles to Mia.', R('A lends B to C', 'C borrows B from A'), 解壓=False)[0] == 'Mia borrowed 6 marbles from Tom.')
驗('槽位帶數量／所有格／The 小寫', JX.套("The farmer sells $12 worth of eggs to Tom's sister.", R('A sells B to C', 'C buys B from A'))[0] == "Tom's sister buys $12 worth of eggs from the farmer.")
驗('被動 are 變體', JX.套('5 apples are eaten by Tom.', R('B is eaten by A', 'A eats B'))[0] == 'Tom eats 5 apples.')
驗('被動 was 變體（右邊動詞改過去式）', JX.套('5 apples were eaten by Tom.', R('B is eaten by A', 'A eats B'))[0] == 'Tom ate 5 apples.')
驗('句首倒裝 X 動詞變數', JX.套('To Mia, Tom gives 6 marbles.', R('To C, A X B', 'A X B to C'))[0] == 'Tom gives 6 marbles to Mia.')
驗('多一段（in the park）不改', JX.套('Tom lends 6 marbles to Mia in the park.', R('A lends B to C', 'C borrows B from A'))[0] == 'Tom lends 6 marbles to Mia in the park.')
驗('尾巴時間副詞不改', JX.套('Tom lends 6 marbles to Mia yesterday.', R('A lends B to C', 'C borrows B from A'))[0] == 'Tom lends 6 marbles to Mia yesterday.')
驗('換了介系詞對不上不改', JX.套('Tom lends 6 marbles beside Mia.', R('A lends B to C', 'C borrows B from A'))[0] == 'Tom lends 6 marbles beside Mia.')
驗('右式再套不變（穩定）', JX.套('Mia borrows 6 marbles from Tom.', R('A lends B to C', 'C borrows B from A'))[0] == 'Mia borrows 6 marbles from Tom.')
驗('問句不動', JX.套('Does Tom lend 6 marbles to Mia?', R('A lends B to C', 'C borrows B from A'))[0] == 'Does Tom lend 6 marbles to Mia?')
驗('人稱代名詞槽位預設不改', JX.套('He sells 3 coins to Dorothy.', R('A sells B to C', 'C buys B from A'))[0] == 'He sells 3 coins to Dorothy.')
驗('條件 代名詞=True 才改且換格', JX.套('She lends 6 marbles to him.', R('A lends B to C', 'C borrows B from A', 條件={'代名詞': True}))[0] == 'He borrows 6 marbles from her.')
驗('歧義（兩種切法不同）不改', JX.套('Tom and Mia lends 6 marbles to Ann.', R('A lends B to C', 'C borrows B from A'))[0] == 'Tom and Mia lends 6 marbles to Ann.')
驗('單字降解（沒有槽位）', JX.套('Tom will receive 5 apples.', R('receive', 'get'))[0] == 'Tom will get 5 apples.')
驗('單字降解 條件 後接數字', JX.套('The receive of apples.', R('receive', 'get', 條件={'後接': ['數字']}))[0] == 'The receive of apples.')
驗('編譯：Y 未綁定拒', bool(JX.編譯('A X B to C', 'C Y B from A')[1]))
驗('編譯：右槽位左邊沒有拒', bool(JX.編譯('A lends B', 'C borrows B')[1]))
驗('編譯：丟槽位拒', bool(JX.編譯('A lends B to C', 'C borrows B')[1]))
驗('編譯：合法', JX.編譯('A lends B to C', 'C borrows B from A') == (['A', 'B', 'C'], []))
驗('新字：borrows 是新說法、介系詞不算', JX.新字們('A lends B to C', 'C borrows B from A') == ['borrows'])
驗('已會詞 borrows（含 borrowed）', 訂._已會詞('borrows') and 訂._已會詞('borrowed'))
驗('未學詞 zorbs 拒收', not 訂._已會詞('zorbs'))
行 = 訂._學句型('Tom smashes 3 marbles to Mia.', '6', 訂.解析('訂正: A smashes B to C => C zorbs B from A'), '教師訂正收件員')
驗('學句型：Y 未學拒收且不寫候選', 行[0].startswith('❓') and 'Y 未學' in 行[0] and (not 訂.讀候選()))
放 = {'多句': True, '問句': True}
驗('多句：預設編譯仍拒', bool(JX.編譯('A drank B and C', 'A drank B. A drank C.')[1]))
驗('多句：放寬可收（槽位重複）', JX.編譯('A drank B and C', 'A drank B. A drank C.', 放)[1] == [])
驗('多句：放寬仍不准丟槽', bool(JX.編譯('A drank B and C', 'A drank B.', 放)[1]))
驗('多句：套用拆兩句', JX.套('Tom drank 5 cups and 2 cups. How many?', R('A drank B and C', 'A drank B. A drank C.'))[0] == 'Tom drank 5 cups. Tom drank 2 cups. How many?')
驗('問句：只換問句', JX.套('Ann paid $6. How many dollars did one pen cost?', R('How many dollars did one A cost?', 'What was the price of one A?'))[0] == 'Ann paid $6. What was the price of one pen?')
驗('問句：陳述句不動', JX.套('One pen cost 5 dollars.', R('How many dollars did one A cost?', 'What was the price of one A?'))[0] == 'One pen cost 5 dollars.')
驗('問量不變：錢＝錢', 訂.問量不變('How many dollars did one A cost?', 'What was the price of one A?') is None)
驗('問量變了：加 left 拒', bool(訂.問量不變('How many apples does A have?', 'How many apples does A have left?')))
驗('鏈式：多行解析', (訂.解析('訂正: moves = puts\n訂正: A slides B into C => A moves B into C') or {}).get('鏈', [{}])[0].get('右') == 'puts')
驗('子句解釋：抽槽', JX.抽槽('Tom originally had 48 candies.', 'Tom had 48 candies at the start.')[:2] == ('A originally had B.', 'A had B at the start.'))
驗('子句解釋：$ 數字＋人名', JX.抽槽('Mia sells 3 cakes for $5 each.', 'Mia has 3 cakes. Each cake costs $5.')[1] == 'A has B. Each cake costs C.')
驗('子句解釋：丟數字拒', bool(JX.抽槽('Tom gave 5 pens to Ann.', 'Ann got pens.')[2]))
驗('子句解釋：右邊加數字拒', bool(JX.抽槽('Tom has 5 pens.', 'Tom has 5 pens and 10 pencils.')[2]))
d = 訂.解析('解釋: Tom originally had 48 candies. => Tom had 48 candies at the start.')
驗('子句解釋：解析成句型訂正', d and d['層'] == '句型' and (d['左'] == 'A originally had B.') and (not d.get('抽槽錯')))
if 訂._詞網() is not None:
    驗('詞網：toss = throw 同類', 訂.詞網同類('toss', 'throw')[0] == '同類')
    驗('詞網：toss = give 同類（粗類移轉移動）', 訂.詞網同類('toss', 'give')[0] == '同類')
    驗('詞網：eat = give 不同類', 訂.詞網同類('eat', 'give')[0] == '不同類')
    驗('詞形：toss = give 三種形一起', ('tossed', 'gave') in 訂.詞形對({'左': 'toss', '右英': 'give', '詞形': True}))
print('\n全過' if not 壞 else f'\n有 {len(壞)} 項沒過：{壞}')
sys.exit(1 if 壞 else 0)
