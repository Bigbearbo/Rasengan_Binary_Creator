# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import 英文讀解_降解 as JJ
領域 = '數學應用題'
卡類 = {'得': ('Tom has {a} marbles. Tom {V} {b} marbles. How many marbles does Tom have now?', 'a+b', [(12, 5), (30, 7)]), '買': ('Tom has {a} marbles. Tom {V} {b} marbles. How many marbles does Tom have now?', 'a+b', [(12, 5), (30, 7)]), '失': ('Tom has {a} marbles. Tom {V} {b} marbles. How many marbles does Tom have left?', 'a-b', [(12, 5), (30, 7)]), '用': ('Tom has {a} apples. Tom {V} {b} apples. How many apples does Tom have left?', 'a-b', [(12, 5), (30, 7)]), '給': ('Tom has {a} marbles. Tom {V} {b} marbles to Ann. How many marbles does Tom have now?', 'a-b', [(12, 5), (30, 7)]), '做': ('Tom {V} {a} cakes on Monday and {b} cakes on Tuesday. How many cakes did Tom make in total?', 'a+b', [(12, 5), (30, 7)]), '花': ('Tom has ${a}. Tom {V} ${b}. How much money does Tom have left?', 'a-b', [(20, 5), (50, 8)]), '賣': ('Tom has {a} marbles. Tom {V} {b} marbles. How many marbles does Tom have left?', 'a-b', [(12, 5), (30, 7)]), '有': ('Ann has {a} marbles. Tom {V} {b} marbles. How many marbles do Ann and Tom have in total?', 'a+b', [(12, 5), (30, 7)])}
現在式類 = {'有'}
動詞們 = []
for s in 'receive obtain acquire gain collect gather harvest earn win find catch pick hire download discover employ inherit borrow secure fetch grab score raise accumulate'.split():
    動詞們.append((s, 'get', '得'))
for s in ('purchase', 'order'):
    動詞們.append((s, 'buy', '買'))
動詞們.append(('auction', 'sell', '賣'))
for s in 'kill tear leak misplace drop waste break squander'.split():
    動詞們.append((s, 'lose', '失'))
for s in 'discard toss throw'.split():
    動詞們.append((s, 'give away', '給'))
for s in 'contribute provide award supply donate hand lend send mail ship deliver pass offer grant'.split():
    動詞們.append((s, 'give', '給'))
for s in 'produce bake cook prepare build construct assemble create craft sew knit paint print draw write fry brew grow generate manufacture yield type design compose'.split():
    動詞們.append((s, 'make', '做'))
for s in 'consume drink devour munch'.split():
    動詞們.append((s, 'eat', '用'))
for s in ('utilize', 'consume'):
    動詞們.append((s, 'use', '用'))
for s in 'invest expend devote allocate'.split():
    動詞們.append((s, 'spend', '花'))
for s in 'own possess contain carry'.split():
    動詞們.append((s, 'have', '有'))
動詞們.append(('require', 'need', '用'))
JJ.目標形.setdefault('need', ('needs', 'needed', 'needed', 'needing'))

def 展開動詞(src, tgt, 類):
    ps = JJ.規則形(src)
    卡 = 卡類[類]
    return {'id': f"動-{src}→{tgt.replace(' ', '_')}", '型': '動詞', '原': src, '降': tgt, '領域': 領域, '條件': '動詞用法：後面接 數字／$／a／an／the／代名詞；前一個字不是 the／a／his／their 等限定詞（排除名詞 purchase 之類）', '後接': '物', '來源': '數字動詞表' if src in _數字動詞表() else '手擬同義', '類別': 類, '卡': {'模板': 卡[0], '答式': 卡[1], '數字組': 卡[2], '用現在式': 類 in 現在式類, '形': list(ps)}, '反例': [f'The {src} of 5 items was fine.', f'All the {ps[0]} the store sold were nice.']}
_dv = None

def _數字動詞表():
    global _dv
    if _dv is None:
        d = json.load(open(HERE / '數字動詞表.json', encoding='utf-8'))
        _dv = {k for k in d if k != '_meta'}
    return _dv
片語們 = []

def P(id, 原, 模式, 降, **kw):
    片語們.append(dict(id='片-' + id, 型='片語', 原=原, 模式=模式, 降=降, 領域=領域, **kw))
_NW = 'an?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve'
P('half-dozen', 'half a dozen', '\\bhalf (?:a )?dozen\\b', '6', 函式='half_dozen', 條件='half a dozen／half dozen → 6', 卡={'模板': 'Tom has {a} eggs. Tom buys half a dozen eggs. How many eggs does Tom have now?', '答式': 'a+6', '數字組': [(12, 0), (30, 0)]}, 反例=['Tom has half of a dozen-egg carton.'])
P('dozen', 'a dozen／N dozen', f'\\b({_NW}|\\d+(?:\\.\\d+)?)\\s+dozen\\b', '', 函式='dozen', 條件='dozen 前面是數詞／數字 → ×12', 卡={'模板': 'Tom buys {a} dozen eggs. Tom eats {b} eggs. How many eggs does Tom have left?', '答式': 'a*12-b', '數字組': [(3, 5), (5, 7)]}, 反例=['The dozens of people came.'])
P('twice', 'twice', '\\btwice\\b', '2 times', 條件='twice → 2 times（twice as many as／twice a day／twice the）', 卡={'模板': 'Ann has {a} apples. Tom has twice as many apples as Ann. How many apples does Tom have?', '答式': 'a*2', '數字組': [(12, 0), (30, 0)]}, 反例=['Ann has 2 times 5 apples.'])
P('thrice', 'thrice', '\\bthrice\\b', '3 times', 條件='thrice → 3 times', 卡={'模板': 'Ann has {a} apples. Tom has thrice as many apples as Ann. How many apples does Tom have?', '答式': 'a*3', '數字組': [(12, 0), (30, 0)]}, 反例=['Ann has 3 times 5 apples.'])
P('double-the', 'double the number of', '\\bdouble the (number|amount) of\\b', '2 times the \\1 of', 條件='double the number/amount of → 2 times the …', 卡={'模板': 'Ann has {a} apples. Tom has double the number of apples Ann has. How many apples does Tom have?', '答式': 'a*2', '數字組': [(12, 0), (30, 0)]}, 反例=['Ann had to double check the number of apples.'])
P('triple-the', 'triple the number of', '\\btriple the (number|amount) of\\b', '3 times the \\1 of', 條件='triple the number/amount of → 3 times the …', 卡={'模板': 'Ann has {a} apples. Tom has triple the number of apples Ann has. How many apples does Tom have?', '答式': 'a*3', '數字組': [(12, 0), (30, 0)]}, 反例=['Ann had to triple check the number of apples.'])
P('couple-of', 'a couple of', '\\ba couple of\\b', '2', 條件='a couple of → 2（後面是複數名詞）', 卡={'模板': 'Tom has {a} marbles. Tom buys a couple of marbles. How many marbles does Tom have now?', '答式': 'a+2', '數字組': [(12, 0), (30, 0)]}, 反例=['The couple of them got married.'])
P('pair-of', 'a pair of', '\\ba pair of\\b', '2', 條件='a pair of → 2（風險：a pair of shoes 常是 1 雙；靠驗證決定）', 卡={'模板': 'Tom has {a} socks. Tom buys a pair of socks. How many socks does Tom have now?', '答式': 'a+2', '數字組': [(12, 0), (30, 0)]}, 反例=['Tom bought a pair of shoes for $30.'])
P('frac-of', 'a third of／a quarter of／three quarters of …', '\\b(an?|one|two|three|four|five)[- ](half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?)(?= of\\b)', '', 函式='frac', 條件='a third of／three quarters of／one-fourth of → 1/3 of／3/4 of／1/4 of（後面一定接 of，避開硬幣 a quarter）', 卡={'模板': 'Tom has {a} apples. Tom gives away a third of his apples. How many apples does Tom have left?', '答式': 'a*2/3', '數字組': [(12, 0), (30, 0)]}, 反例=['Tom has a quarter in his pocket.'])
P('dollar-per', '$N per X', '(\\$\\d+(?:\\.\\d+)?)\\s+per\\s+(\\w+)', '\\1 for each \\2', 條件='只限 $金額 per 單位（miles per hour 這類速率單位不動）', 卡={'模板': 'Tom buys {a} pounds of apples at $2 per pound. How much does Tom pay?', '答式': 'a*2', '數字組': [(12, 0), (30, 0)]}, 反例=['Tom drives 60 miles per hour for 2 hours.'])
P('for-every', 'for every', '\\bfor every\\b(?! (?:\\d|other|few|one|two|three|four|five|six|seven|eight|nine|ten)\\b)', 'for each', 條件='for every X → for each X（後面不是數字）', 卡={'模板': 'Tom earns $5 for every hour. Tom works {a} hours. How much does Tom earn?', '答式': 'a*5', '數字組': [(12, 0), (30, 0)]}, 反例=['Tom earns $5 for every 2 hours.'])
P('every', 'every X', '\\bevery\\b(?! (?:\\d|other|few|one|two|three|four|five|six|seven|eight|nine|ten)\\b)', 'each', 條件='every X → each X（後面不是數字／other）', 卡={'模板': 'Tom earns $5 every hour. Tom works {a} hours. How much does Tom earn?', '答式': 'a*5', '數字組': [(12, 0), (30, 0)]}, 反例=['Tom earns $5 every 2 hours.'])
P('altogether', 'altogether／in all／all together', '\\b(?:altogether|all together|in all)\\b', 'in total', 條件='altogether／in all／all together → in total', 卡={'模板': 'Tom has {a} apples. Ann has {b} apples. How many apples do they have altogether?', '答式': 'a+b', '數字組': [(12, 5), (30, 7)]}, 反例=['Tom put the toys all in one box.'])
P('combined', 'combined（句尾）', '\\bcombined(?=\\s*[?.,])', 'in total', 條件='句尾／逗號前的 combined → in total', 卡={'模板': 'Tom has {a} apples. Ann has {b} apples. How many apples do they have combined?', '答式': 'a+b', '數字組': [(12, 5), (30, 7)]}, 反例=['Tom combined the flour and the eggs.'])
P('have-remaining', 'have remaining', '\\b(have|has|had) remaining\\b', '\\1 left', 條件='have remaining → have left', 卡={'模板': 'Tom has {a} apples. Tom eats {b} apples. How many apples does Tom have remaining?', '答式': 'a-b', '數字組': [(12, 5), (30, 7)]}, 反例=['The remaining apples were red.'])
P('are-remaining', 'is/are remaining', '\\b(is|are|was|were) remaining\\b', '\\1 left', 條件='be remaining → be left', 卡={'模板': 'Tom has {a} apples. Tom eats {b} apples. How many apples are remaining?', '答式': 'a-b', '數字組': [(12, 5), (30, 7)]}, 反例=['The remaining apples were red.'])
P('left-over', 'left over', '\\bleft over\\b', 'left', 條件='left over → left', 卡={'模板': 'Tom has {a} apples. Tom eats {b} apples. How many apples are left over?', '答式': 'a-b', '數字組': [(12, 5), (30, 7)]}, 反例=['Tom walked over to the left.'])
P('end-up-with', 'ends up with', '\\b(ends?|ended) up with\\b', '{1}', 映射組={'1': {'ends': 'has', 'end': 'have', 'ended': 'had'}}, 條件='ends up with → has', 卡={'模板': 'Tom has {a} apples. Tom buys {b} more apples. How many apples does Tom end up with?', '答式': 'a+b', '數字組': [(12, 5), (30, 7)]}, 反例=['The road ends up on the hill.'])
P('currently', 'currently／presently／at present', '\\b(?:currently|presently|at present|at the moment)\\b', 'now', 條件='currently → now', 卡={'模板': 'Tom had {a} apples. Tom bought {b} more apples. How many apples does Tom currently have?', '答式': 'a+b', '數字組': [(12, 5), (30, 7)]}, 反例=['The water current is strong.'])
P('initially', 'initially／originally', '\\b(?:initially|originally)\\b', 'at first', 條件='initially／originally → at first', 卡={'模板': 'Tom initially had {a} apples. Tom bought {b} more apples. How many apples does Tom have now?', '答式': 'a+b', '數字組': [(12, 5), (30, 7)]}, 反例=['The original plan was good.'])
P('a-total-of', 'a total of', '\\ba total of\\s+', '', 條件='a total of N → N', 卡={'模板': 'Tom has a total of {a} apples. Tom buys {b} more apples. How many apples does Tom have now?', '答式': 'a+b', '數字組': [(12, 5), (30, 7)]}, 反例=['The total of the bill was fine.'])
P('out-of', 'N out of M', '\\b(\\d+) out of (\\d+)\\b', '\\1 of the \\2', 條件='只限 數字 out of 數字（ran out of paint 不動）', 卡={'模板': 'There are {b} marbles. {a} out of {b} marbles are red. How many marbles are not red?', '答式': 'b-a', '數字組': [(12, 20), (15, 40)]}, 反例=['Tom ran out of paint.'])
P('have-to', 'has to／have to', '\\b(has|have|had) to\\b', '{1} to', 映射組={'1': {'has': 'needs', 'have': 'need', 'had': 'needed'}}, 條件='has to → needs to', 卡={'模板': 'Tom has to read {a} pages. Tom has read {b} pages. How many pages does Tom still need to read?', '答式': 'a-b', '數字組': [(50, 20), (80, 30)]}, 反例=['Tom has two apples to share.'])
P('spends-half-of-that', 'spends half of that on X', '\\b(spends?|spent) (half|a third|a quarter|\\d+/\\d+|one[- ]half|one[- ]third|one[- ]fourth|one[- ]quarter) of (?:that|it|this|his money|her money|the rest|the remainder) on\\b', '{1} {2} of the money for', 映射組={'1': {'spends': 'uses', 'spend': 'use', 'spent': 'used'}}, 條件='spends half of that on X → uses half of the money for X（ 例）', 卡={'模板': 'Tom has ${a}. Tom spends half of that on food. How much money does Tom have left?', '答式': 'a/2', '數字組': [(20, 0), (50, 0)]}, 反例=['Tom spends half of the day on homework.'])
P('charge-cost', 'A shop charges $N for each X', '\\b(?:the|a|an) \\w+ (charges|charged|charge) (\\$[\\d.]+) (?:for|per) (?:a|an|each|one|every) (\\w+)', 'each {3} {1} {2}', 映射組={'1': {'charges': 'costs', 'charge': 'cost', 'charged': 'cost'}}, 條件='charge＋$N → cost（charge the battery 不動）', 卡={'模板': 'A shop charges $3 for each pen. Tom buys {a} pens. How much does Tom pay?', '答式': 'a*3', '數字組': [(12, 0), (30, 0)]}, 反例=['Tom charged the battery for 2 hours.', 'Tom charged the phone.'])
P('priced-at', 'is priced at／is worth／is sold for', '\\b(is|are|was|were) (?:priced at|sold for|worth)(?= \\$)', '{1}', 映射組={'1': {'is': 'costs', 'are': 'cost', 'was': 'cost', 'were': 'cost'}}, 條件='is priced at $N → costs $N', 卡={'模板': 'Each pen is priced at $3. Tom buys {a} pens. How much does Tom pay?', '答式': 'a*3', '數字組': [(12, 0), (30, 0)]}, 反例=['The pen is worth keeping.'])
P('sells-for', 'sells for $N', '\\b(sells|sell|sold) for (?=\\$)', '{1} ', 映射組={'1': {'sells': 'costs', 'sell': 'cost', 'sold': 'cost'}}, 條件='X sells for $N → X costs $N（He sells it for $5 不動）', 卡={'模板': 'Each pen sells for $3. Tom buys {a} pens. How much does Tom pay?', '答式': 'a*3', '數字組': [(12, 0), (30, 0)]}, 反例=['Tom sells it for $5.'])
P('bucks', 'bucks', '\\bbucks\\b', 'dollars', 條件='N bucks → N dollars', 卡={'模板': 'Tom has {a} bucks. Tom spends {b} dollars. How many dollars does Tom have left?', '答式': 'a-b', '數字組': [(20, 5), (50, 8)]}, 反例=['The bucks ran into the forest.'])
P('scale-words', 'N hundred／thousand／million', f'\\b({_NW}|\\d+(?:\\.\\d+)?)\\s+(hundred|thousand|million)\\b', '', 函式='scale', 條件='N hundred／thousand／million → 數字', 卡={'模板': 'Tom has {a} hundred marbles. Tom loses {b} marbles. How many marbles does Tom have left?', '答式': 'a*100-b', '數字組': [(3, 5), (5, 7)]}, 反例=['Tom has a hundredth place.'])
P('half-an-hour', 'half an hour', '\\bhalf an hour\\b', '30 minutes', 條件='half an hour → 30 minutes', 卡={'模板': 'Tom reads for half an hour each day for {a} days. How many minutes does Tom read?', '答式': 'a*30', '數字組': [(4, 0), (6, 0)]}, 反例=['Tom waited an hour.'])
P('hour-and-half', 'an hour and a half', '\\b(?:an|1) hour and a half\\b', '90 minutes', 條件='an hour and a half → 90 minutes', 卡={'模板': 'Tom reads for an hour and a half each day for {a} days. How many minutes does Tom read?', '答式': 'a*90', '數字組': [(2, 0), (4, 0)]}, 反例=['Tom waited an hour and then left.'])
P('once-a', 'once a week', '\\bonce (a|per|each|every) ', '1 time \\1 ', 條件='once a week → 1 time a week', 卡={'模板': 'Tom runs once a week. How many times does Tom run in {a} weeks?', '答式': 'a', '數字組': [(4, 0), (6, 0)]}, 反例=['Tom was once a student.'])
P('numwords', 'two／three…twelve／tens', '(?<!-)\\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)\\b(?!-)(?!\\s+of\\b)', '', 函式='numword', 條件='數詞 → 阿拉伯數字（two of 不動；twenty-five 不動）', 卡={'模板': 'Tom has {a} marbles. Tom buys three more marbles. How many marbles does Tom have now?', '答式': 'a+3', '數字組': [(12, 0), (30, 0)]}, 反例=['Tom is twenty-five years old.'])
P('pupils', 'pupil(s)', '\\bpupils?\\b', 'student', 函式=None, 條件='pupil → student（複數保留 s）', 卡={'模板': 'There are {a} pupils in a class. {b} pupils leave. How many pupils are left?', '答式': 'a-b', '數字組': [(30, 5), (24, 6)]}, 反例=['The pupil of the eye is dark.'], 保留複數=True)
P('individuals', 'individuals', '\\bindividuals\\b', 'people', 條件='individuals → people', 卡={'模板': 'There are {a} individuals in a room. {b} individuals leave. How many individuals are left?', '答式': 'a-b', '數字組': [(30, 5), (24, 6)]}, 反例=['Each individual task is easy.'])
P('automobiles', 'automobiles／vehicles', '\\b(?:automobiles|vehicles)\\b', 'cars', 條件='automobiles／vehicles → cars', 卡={'模板': 'There are {a} automobiles in a lot. {b} automobiles leave. How many automobiles are left?', '答式': 'a-b', '數字組': [(30, 5), (24, 6)]}, 反例=['The automobile industry is large.'])
P('kids', 'kids', '\\bkids\\b', 'children', 條件='kids → children', 卡={'模板': 'There are {a} kids in a room. {b} kids leave. How many kids are left?', '答式': 'a-b', '數字組': [(30, 5), (24, 6)]}, 反例=['Tom kidded around.'])

def 建():
    規則們 = [展開動詞(*x) for x in 動詞們]
    規則們 += 片語們
    seen, out = (set(), [])
    for r in 規則們:
        if r['id'] in seen:
            continue
        seen.add(r['id'])
        out.append(r)
    return out
if __name__ == '__main__':
    out = 建()
    (HERE / '降解字典_草稿.json').write_text(json.dumps({'規則': out}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"起草 {len(out)} 筆（動詞 {sum((1 for r in out if r['型'] == '動詞'))}／片語 {sum((1 for r in out if r['型'] == '片語'))}）")
