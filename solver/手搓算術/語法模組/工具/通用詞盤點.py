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
sys.path[:0] = [str(MOD), str(MOD / '工具'), str(ROOT / '專案' / '團隊系統')]
共用層 = ('數量正規.py', '吸附_發生.py', '吸附_發生.json', '標準說法.py', '標準說法.json')
詞們 = [('份量', 'some（未知的一份）', '有一份，數量還不知道', 'some', [('Tom had 20 marbles. He gave some to Ben and kept 8. How many marbles did he give to Ben?', 12), ('There are 30 students. Some are boys and 12 are girls. How many are boys?', 18), ('Tom has some marbles. He gives 5 to Ben and has 9 left. How many marbles did Tom have at first?', 14)]), ('份量', 'the rest／remaining／the others', '整體扣掉講過的份', 'rest|remaining|remainder|others?', [('There are 20 marbles. 12 of them are red. The rest are blue. How many are blue?', 8), ('Sara baked 24 cookies. She ate 4 and gave the rest to Ben. How many cookies did Ben get?', 20), ('Sara has 24 cookies. She gives the remaining cookies to Ben after eating 4. How many cookies does Ben get?', 20)]), ('份量', 'both／each of them／all three', '點名的那幾個全部', 'both|all (?:two|three|four|five)', [('Tom has 5 marbles. Ben has 7 marbles. How many marbles do both boys have?', 12), ('Tom and Ben both have 6 marbles. How many marbles do they have altogether?', 12), ('Tom, Ben, and Sam each have 4 marbles. How many marbles do all three have?', 12)]), ('份量', 'none／no／neither', '這一份是 0', 'none|neither|nobody', [('Tom has 5 marbles. Ben has none. How many marbles do they have altogether?', 5), ('Tom has 5 marbles. Ben has no marbles. How many marbles do they have altogether?', 5)]), ('份量', 'except／all but', '整體扣掉例外', 'except|all but', [('There are 20 students. All but 3 passed the test. How many students passed the test?', 17), ('There are 20 students. All of them except 3 passed the test. How many students passed the test?', 17)]), ('份量', 'every other／every third', '每隔幾個取一個', 'every (?:other|second|third|fourth|fifth)', [('There are 20 chairs in a row. Every other chair is red. How many chairs are red?', 10), ('Tom runs every other day. How many days does he run in 14 days?', 7)]), ('合併', 'altogether／in total／combined／in all', '把提到的加起來', 'altogether|in total|combined|in all', [('Tom has 5 marbles and Ben has 7. How many marbles do they have combined?', 12), ('Tom has 5 marbles and Ben has 7. How many marbles do they have in all?', 12), ('Tom has 5 marbles and Ben has 7. What is the total number of marbles?', 12)]), ('合併', 'including／not including', '已經算在裡面／沒算', 'including|includes|excluding|counting', [('There are 20 people in a room, including 8 children. How many adults are there?', 12), ('There are 20 people in a room, not including 8 children. How many people are there in total?', 28)]), ('合併', 'along with／as well as／plus', '再加上這個', 'along with|as well as|in addition to|plus', [('Tom bought 5 pens as well as 7 pencils. How many items did Tom buy?', 12), ('Tom has 5 red marbles along with 7 blue marbles. How many marbles does Tom have?', 12)]), ('比較', 'more／fewer than', '比另一個多或少', 'more|fewer|less', [('Tom has 5 marbles. Ben has 3 more. How many marbles does Ben have?', 8), ('Tom has 5 marbles, which is 3 fewer than Ben. How many marbles does Ben have?', 8), ('Tom has 5 marbles. Ben has 2 less. How many marbles does Ben have?', 3)]), ('比較', 'as many as／twice／half as many', '倍數', 'as many|as much|twice|double|triple|times', [('Tom has 5 marbles. Ben has double that. How many marbles does Ben have?', 10), ('Tom has 12 marbles. Ben has half that amount. How many marbles does Ben have?', 6), ('Tom has 5 marbles. Ben has 3 times that number. How many marbles does Ben have?', 15)]), ('比較', 'the same number／equal', '一樣多', 'same|equal|equally', [('Tom has 5 marbles. Ben has the same number of marbles. How many marbles do they have altogether?', 10), ('Tom has 5 marbles. Ben has as many marbles as Tom. How many marbles do they have altogether?', 10)]), ('比較', 'at least／at most／up to', '界線', 'at least|at most|up to|no more than|minimum|maximum', [('A box holds at most 8 books. What is the least number of boxes needed for 20 books?', 3), ('A van can carry up to 6 people. How many vans are needed for 20 people?', 4)]), ('每', 'each／per／every／apiece', '每一份多少', 'each|per|every|apiece', [('Tom buys 4 pens at 3 dollars apiece. How much does he spend?', 12), ('Tom buys 4 pens for 3 dollars each. How much does he spend?', 12), ('There are 4 boxes with 3 pens per box. How many pens are there?', 12)]), ('每', 'a dozen／a pair／a couple', '名字就是數', 'dozen|pairs?|couple|score', [('Tom buys 3 dozen eggs. How many eggs does he buy?', 36), ('Tom has 4 pairs of socks. How many socks does he have?', 8), ('Tom has 5 marbles. He finds a couple more. How many marbles does he have?', 7)]), ('先後', 'then／after／before／first', '誰先發生', 'then|after|before|first|later', [('After giving 5 marbles to Ben, Tom has 9 marbles. How many marbles did Tom have before?', 14), ('Before giving 5 marbles to Ben, Tom had 14 marbles. How many marbles does Tom have now?', 9)]), ('先後', 'originally／at first／to begin with', '最開始那一刻', 'originally|at first|initially|to begin with|to start with|at the start', [('Tom gave 5 marbles to Ben. He now has 9 marbles. How many marbles did he have originally?', 14), ('Tom gave 5 marbles to Ben. He now has 9 marbles. How many marbles did he have to begin with?', 14)]), ('先後', 'left／still／now', '現在這一刻', 'left|still|now', [('Tom had 14 marbles. He lost 5. How many marbles does he still have?', 9), ('Tom had 14 marbles. He lost 5. How many are left?', 9)]), ('先後', 'for N days／a week／over', '持續多久', 'for \\d+ (?:days|weeks|hours|months|years)|a week|a day|over the', [('Tom reads 5 pages a day for a week. How many pages does he read?', 35), ('Tom reads 5 pages a day. How many pages does he read in 2 weeks?', 70)]), ('指代', 'it／they／them', '指前面的東西', 'it|they|them', [('Tom bought 5 pens. They cost 3 dollars each. How much did he pay?', 15), ('Tom has 5 marbles. Ben has 7. They put them together. How many marbles are there?', 12)]), ('指代', 'one／ones／the former', '指同一類的東西', 'ones?|the former|the latter', [('Tom has 12 marbles. The red ones number 5 and the others are blue. How many blue ones are there?', 7), ('Tom has 5 red marbles and 7 blue ones. How many marbles does he have?', 12)]), ('指代', 'this／that many', '指前面那個數', 'this|that many|that much|that amount|those|these', [('Tom has 5 marbles. Ben has 3 more than that. How many marbles does Ben have?', 8), ('Tom had 20 marbles. He gave 5 to Ben and twice that many to Sam. How many marbles does Tom have left?', 5)]), ('條件', 'if／suppose／when', '假設的情況', 'if|suppose|when', [('Tom has 5 marbles. If he buys 3 more, how many marbles will he have?', 8), ('If Tom buys 4 pens at 3 dollars each, how much will he pay?', 12)]), ('條件', 'only／just／exactly', '只有這些', 'only|just|exactly', [('Tom has only 5 marbles. Ben has 7 marbles. How many marbles do they have altogether?', 12), ('Tom has 12 marbles. Just 5 of them are red. How many are not red?', 7)]), ('條件', 'enough／short／need more', '夠不夠、還差多少', 'enough|short|needs?', [('A toy costs 20 dollars. Tom has 12 dollars. How much more money does he need?', 8), ('A toy costs 20 dollars. Tom is 8 dollars short. How much money does Tom have?', 12)])]

def 去正則(文: str) -> str:
    return 文.replace('\\b', ' ').replace('\\s+', ' ').replace('\\s*', ' ').replace('(?:', ' ').replace('|', ' ')

def 主():
    import 版本指紋 as V
    表 = [x for x in V.檔表_樹(str(ROOT)) if x.startswith('手搓算術/語法模組/') and (x.endswith('.py') or x.endswith('.json')) and ('/知識庫/' not in x) and ('/單位/' not in x)]
    文們 = {x: 去正則((ROOT / '專案' / x).read_text(encoding='utf-8', errors='replace')) for x in 表}
    挖 = json.load(open('__internal__/挖拒.json', encoding='utf-8'))
    挖 = 挖 if isinstance(挖, list) else next((v for v in 挖.values() if isinstance(v, list)))
    題們 = [x.get('題') or x.get('q') or '' if isinstance(x, dict) else str(x[0]) for x in 挖]
    試 = '--不試題' not in sys.argv
    if 試:
        import 指揮前置 as Z
    行們 = []
    for 類, 名, 意, 式, 測 in 詞們:
        r = re.compile(f"(?i)(?<![A-Za-z]){'(?:' + 式 + ')'}(?![A-Za-z])")
        字面 = re.compile('([\'\\"])(?:(?!\\1).)*?(?<![A-Za-z])(?:' + 式 + ')(?![A-Za-z])(?:(?!\\1).)*\\1', re.I)
        檔 = [x for x, s in 文們.items() if any((字面.search(l) for l in s.split('\n') if not l.lstrip().startswith('#')))]
        共 = [os.path.basename(x) for x in 檔 if os.path.basename(x) in 共用層]
        題數 = sum((bool(r.search(t)) for t in 題們))
        判 = {'對': 0, '錯': 0, '拒': 0}
        不會 = []
        for q, a in 測 if 試 else []:
            x = Z.事實表答(q)
            k = '拒' if x.get('判') != '答' else '對' if a is not None and Fraction(str(x['答'])) == Fraction(str(a)) else '錯'
            判[k] += 1
            if k != '對':
                不會.append(f"{('**答錯 ' + str(x.get('答')) + '**：' if k == '錯' else '')}{q}")
        行們.append({'類': 類, '名': 名, '意': 意, '檔數': len(檔), '共': 共, '題數': 題數, '判': 判, '不會': 不會})
    序 = sorted(行們, key=lambda x: (-x['判']['錯'], -(x['判']['拒'] > 0) * x['題數'], -x['題數']))
    出 = ['# 通用詞帳', '', f"{time.strftime('%m-%d %H:%M')} 由 `工具/通用詞盤點.py` 產生（重跑就更新，別手改）。。", '', f'- 各自寫＝{len(表)} 個解題檔裡，有幾個檔的字串裡出現這個詞（同一個檔只算一次；字面數，沒分用途）。', f'- 真題＝{len(題們)} 題 GSM8K 開發題裡有幾題出現。', '- 共用層＝數量正規／吸附_發生／標準說法 有提到這個詞；有提到不等於整個概念都收了。', '- 試＝簡單說法各試一次的 對/錯/拒。', '', '| 類 | 通用詞 | 意思 | 真題 | 各自寫 | 共用層 | 試 |', '|---|---|---|---|---|---|---|']
    出 += [f"| {x['類']} | {x['名']} | {x['意']} | {x['題數']} | {x['檔數']} | {'、'.join(x['共']) or '沒有'} | {x['判']['對']}/{x['判']['錯']}/{x['判']['拒']} |" for x in 序]
    出 += ['', '## 還不會的說法'] + [f"- {x['名']}：{q}" for x in 序 for q in x['不會']]
    (ROOT / '白板' / '通用詞帳.md').write_text('\n'.join(出) + '\n', encoding='utf-8', newline='\n')
    print('\n'.join(出))
if __name__ == '__main__':
    主()
