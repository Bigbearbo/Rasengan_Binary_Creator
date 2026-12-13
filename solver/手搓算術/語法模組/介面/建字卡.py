# -*- coding: utf-8 -*-
import csv
import glob
import json
import os
import re
import sys
區 = os.path.dirname(os.path.abspath(__file__))
語 = os.path.dirname(區)
CEFR檔 = '__internal__/cefrj-vocabulary-profile-1.5.csv'
級序 = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
目標形 = {'get': ['get', 'gets', 'got', 'getting'], 'give': ['give', 'gives', 'gave', 'giving'], 'buy': ['buy', 'buys', 'bought', 'buying']}
H = {}

def _d(字, 詞性, 形, 題, 答, 表, 句, 降=None, 多義=None):
    H[字] = {'詞性': 詞性, '形': 形, '題': 題, '答': 答, '表': 表, '句': 句, '降': 降 or [], '多義': 多義 or []}
T = 'Tom had 12 marbles. '
Q = ' How many marbles does Tom have now?'
_d('buy', 'verb', ['buy', 'buys', 'bought', 'buying'], T + 'He bought 5 marbles.' + Q, 17, [['Tom', 'marble', 12, 17]], 'He bought 5 marbles.', 多義=[{'義': '買（付錢取得，主詞帳＋）', '線索': ['\\$', 'dollar', '\\bfor\\b', 'store|shop|price'], '說明': '付錢換到東西；常伴金額、店', '題': 'Tom bought 3 pens for $2 each. How much did Tom pay?', '答': 6}])
_d('sell', 'verb', ['sell', 'sells', 'sold', 'selling'], T + 'He sold 5 marbles.' + Q, 7, [['Tom', 'marble', 12, 7]], 'He sold 5 marbles.', 多義=[{'義': '賣（東西離手換錢，主詞物品帳－）', '線索': ['\\$', 'dollar', '\\bfor\\b', 'price'], '說明': '東西離開、換進錢；常伴單價', '題': 'Tom sold 4 pens for $3 each. How much money did Tom get?', '答': 12}])
_d('give', 'verb', ['give', 'gives', 'gave', 'giving'], T + 'He gave 5 marbles to Ann.' + Q, 7, [['Tom', 'marble', 12, 7], ['Ann', 'marble', '?', '+5']], 'He gave 5 marbles to Ann.', 多義=[{'義': '給（轉移，主詞－、收方＋）', '線索': ['\\bto\\b', '\\bgave\\b|\\bgives?\\b'], '說明': '有收方（to X）；給方減、收方加', '題': 'Tom had 12 marbles. He gave 5 marbles to Ann.' + Q, '答': 7}, {'義': 'give away（送掉，只減不問收方）', '線索': ['give(s|n)? away|gave away'], '說明': '片語 give away：沒說收方時用', '題': 'Tom had 12 marbles. He gave away 5 marbles.' + Q, '答': 7}])
_d('spend', 'verb', ['spend', 'spends', 'spent', 'spending'], 'Tom had 20 dollars. He spent 5 dollars on a book. How many dollars does Tom have now?', 15, [['Tom', 'dollar', 20, 15]], 'He spent 5 dollars on a book.', 多義=[{'義': '花錢（買，主詞錢帳－）', '線索': ['\\$', 'dollar|cent|money', '\\bon\\b'], '說明': '後接金額／on 東西', '題': 'Tom had 20 dollars. He spent 5 dollars on a book. How many dollars does Tom have now?', '答': 15}, {'義': '花時間（做久，量加進時長）', '線索': ['hours?|minutes?|days?|weeks?', '\\bon\\b.*\\b(ing)\\b|reading|playing|working'], '說明': '後接時間量（hours／minutes…）；時長相加不是減帳', '題': 'Tom spent 3 hours on math and 2 hours on art. How many hours did Tom spend in all?', '答': 5}])
_d('earn', 'verb', ['earn', 'earns', 'earned', 'earning'], 'Tom had 12 dollars. He earned 5 dollars. How many dollars does Tom have now?', 17, [['Tom', 'dollar', 12, 17]], 'He earned 5 dollars.', 降=[{'規則': '動-earn→get', '原': 'earned', '換': 'got'}])
_d('lose', 'verb', ['lose', 'loses', 'lost', 'losing'], T + 'He lost 5 marbles.' + Q, 7, [['Tom', 'marble', 12, 7]], 'He lost 5 marbles.')
_d('divide', 'verb', ['divide', 'divides', 'divided', 'dividing'], 'Tom divided 12 marbles equally among 3 friends. How many marbles does each friend get?', 4, [['each friend', 'marble', 0, 4]], 'Tom divided 12 marbles equally among 3 friends.', 多義=[{'義': '平分給人（總數÷人數＝每人）', '線索': ['among|between', 'equally|each'], '說明': 'divide X among N people → 每人 X/N', '題': 'Tom divided 12 marbles equally among 3 friends. How many marbles does each friend get?', '答': 4}, {'義': '除（數學運算 divide by）', '線索': ['divided by', 'divide .* by'], '說明': 'X divided by N → X/N（沒有人要分）', '題': 'A number is 12. It is divided by 3. What is the result?', '答': 4}])
_d('pack', 'verb', ['pack', 'packs', 'packed', 'packing'], 'Tom packed 12 marbles equally into 3 bags. How many marbles are in each bag?', 4, [['each bag', 'marble', 0, 4]], 'Tom packed 12 marbles equally into 3 bags.', 多義=[{'義': '裝進（動詞，放入容器）', '線索': ['packed|packs? (them|the)', '\\binto\\b|\\bin\\b'], '說明': '動詞：把東西放進容器，總數分進幾個容器', '題': 'Tom packed 12 marbles equally into 3 bags. How many marbles are in each bag?', '答': 4}, {'義': '包／組（名詞 a pack of，一個單位）', '線索': ['packs? of|pack has|each pack'], '說明': '名詞：a pack of N；一包裝 N 個', '題': 'Each pack has 6 cards. Tom has 4 packs. How many cards does Tom have?', '答': 24}])
_d('fill', 'verb', ['fill', 'fills', 'filled', 'filling'], 'Tom filled 3 boxes with 4 marbles each. How many marbles did Tom use?', 12, [['Tom', 'marble', 0, 12]], 'Tom filled 3 boxes with 4 marbles each.')
_d('share', 'verb', ['share', 'shares', 'shared', 'sharing'], 'Tom shared 12 marbles equally among 3 friends. How many marbles does each friend get?', 4, [['each friend', 'marble', 0, 4]], 'Tom shared 12 marbles equally among 3 friends.', 多義=[{'義': '平分（share equally）', '線索': ['equally|among|between|each'], '說明': '有「平均」「分給幾人」→ 平分', '題': 'Tom shared 12 marbles equally among 3 friends. How many marbles does each friend get?', '答': 4}, {'義': '分給（轉移一部分給收方）', '線索': ['\\bwith\\b', '\\bto\\b'], '說明': 'share N with X：給 X N 個，主詞減 N', '題': T + 'He shared 5 marbles with Ann.' + Q, '答': 7}])
_d('pay', 'verb', ['pay', 'pays', 'paid', 'paying'], 'Tom had 20 dollars. He paid 5 dollars for a book. How many dollars does Tom have now?', 15, [['Tom', 'dollar', 20, 15]], 'He paid 5 dollars for a book.')
_d('collect', 'verb', ['collect', 'collects', 'collected', 'collecting'], 'Tom had 12 shells. He collected 5 shells. How many shells does Tom have now?', 17, [['Tom', 'shell', 12, 17]], 'He collected 5 shells.')
_d('receive', 'verb', ['receive', 'receives', 'received', 'receiving'], T + 'He received 5 marbles.' + Q, 17, [['Tom', 'marble', 12, 17]], 'He received 5 marbles.', 降=[{'規則': '動-receive→get', '原': 'received', '換': 'got'}])
_d('donate', 'verb', ['donate', 'donates', 'donated', 'donating'], T + 'He donated 5 marbles to Ann.' + Q, 7, [['Tom', 'marble', 12, 7], ['Ann', 'marble', '?', '+5']], 'He donated 5 marbles to Ann.', 降=[{'規則': '動-donate→give', '原': 'donated', '換': 'gave'}])
_d('hand', 'verb', ['hand', 'hands', 'handed', 'handing'], T + 'He handed 5 marbles to Ann.' + Q, 7, [['Tom', 'marble', 12, 7], ['Ann', 'marble', '?', '+5']], 'He handed 5 marbles to Ann.', 降=[{'規則': '動-hand→give', '原': 'handed', '換': 'gave'}])
_d('order', 'verb', ['order', 'orders', 'ordered', 'ordering'], T + 'He ordered 5 marbles.' + Q, 17, [['Tom', 'marble', 12, 17]], 'He ordered 5 marbles.', 降=[{'規則': '動-order→buy', '原': 'ordered', '換': 'bought'}])
_d('take', 'verb', ['take', 'takes', 'took', 'taking'], T + 'He took 5 more marbles.' + Q, 17, [['Tom', 'marble', 12, 17]], 'He took 5 more marbles.', 多義=[{'義': '拿（得，主詞物品帳＋）', '線索': ['took|takes?|taken', 'more|another'], '說明': '主詞拿到東西（常見 took 5 more）', '題': T + 'He took 5 more marbles.' + Q, '答': 17}, {'義': '花（時間，時長）', '線索': ['hours?|minutes?|days?|weeks?', '\\bit takes\\b|\\bit took\\b|trip'], '說明': '主詞是 it／事情、後接時間量：花了多久', '題': 'The trip took 3 hours. Then it took 2 more hours. How many hours did the trip take in all?', '答': 5}])
_d('bring', 'verb', ['bring', 'brings', 'brought', 'bringing'], T + 'He brought 5 more marbles.' + Q, 17, [['Tom', 'marble', 12, 17]], 'He brought 5 more marbles.')
_d('use', 'verb', ['use', 'uses', 'used', 'using'], T + 'He used 5 marbles.' + Q, 7, [['Tom', 'marble', 12, 7]], 'He used 5 marbles.')
_d('eat', 'verb', ['eat', 'eats', 'ate', 'eating'], 'Tom had 12 apples. He ate 5 apples. How many apples does Tom have now?', 7, [['Tom', 'apple', 12, 7]], 'He ate 5 apples.')

def _容(字, 內, 單):
    _d(字, 'noun', [字, 字 + 's'], f'Tom has 3 {字}s of {內}. Each {字} has 12 {單}. How many {單} does Tom have?', 36, [['Tom', 單, 0, 36]], f'Tom has 3 {字}s of {內}.')
_容('carton', 'eggs', 'eggs')
_容('box', 'crayons', 'crayons')
_容('bag', 'chips', 'chips')
_容('tray', 'bananas', 'bananas')
_容('jar', 'plums', 'plums')
_容('packet', 'seeds', 'seeds')
_容('bottle', 'juice', 'ounces')
sys.path.insert(0, 語)
import 數詞 as _數詞
_打, _雙 = (_數詞.倍['dozen'], _數詞.成組詞['pair'])
_d('dozen', 'noun', ['dozen', 'dozens'], 'Tom bought 3 dozen eggs. He ate 5 eggs. How many eggs does Tom have left?', 3 * _打 - 5, [['Tom', 'egg', 0, 3 * _打], ['Tom', 'egg', 3 * _打, 3 * _打 - 5]], 'Tom bought 3 dozen eggs.', 降=[{'規則': '片-dozen', '原': '3 dozen', '換': str(3 * _打), '型': '倍', '詞': 'dozen', '倍': _打}])
_d('pair', 'noun', ['pair', 'pairs'], 'Tom had 3 socks. He bought a pair of socks. How many socks does Tom have now?', 3 + _雙, [['Tom', 'sock', 3, 3 + _雙]], 'He bought a pair of socks.', 降=[{'規則': '片-pair-of', '原': 'a pair of', '換': str(_雙), '型': '片語'}], 多義=[{'義': '一雙／一對（量詞，2 個）', '線索': ['pairs? of'], '說明': 'a pair of ＝ 2 個', '題': 'Tom bought 3 pairs of socks. How many socks did Tom buy?', '答': 6}])
_d('half', 'noun', ['half', 'halves'], T + 'He gave half of them to Ann.' + Q, 6, [['Tom', 'marble', 12, 6]], 'He gave half of them to Ann.', 降=[{'規則': '片-half-an-hour', '原': 'half an hour', '換': '30 minutes', '型': '片語', '題': 'Tom walked for half an hour. Then he walked for 20 minutes. How many minutes did Tom walk in all?', '答': 50}], 多義=[{'義': '一半（分數 1/2）', '線索': ['half of|half the|half as'], '說明': 'half of N ＝ N×1/2', '題': T + 'He gave half of them to Ann.' + Q, '答': 6}, {'義': '半小時（時間量 30 分鐘）', '線索': ['half an hour|half hour'], '說明': 'half an hour ＝ 30 minutes', '題': 'Tom walks half an hour each day. How many minutes does Tom walk in 4 days?', '答': 120}])
字們 = list(H)

def 讀CEFR():
    out = {}
    for r in csv.DictReader(open(CEFR檔, encoding='utf-8')):
        out.setdefault(r['headword'], {})[r['pos']] = r['CEFR']
    return out

def 級(c, 字, 詞性=None):
    d = c.get(字, {})
    if 詞性 and 詞性 in d:
        return d[詞性]
    if not d:
        return None
    return max(d.values(), key=lambda x: 級序.index(x))

def 讀(引擎, q):
    r = 引擎.解(q)
    a = r['答']
    try:
        a = float(a)
        a = int(a) if a == int(a) else a
    except Exception:
        a = None
    return {'答': a, '欄': r['欄'], '路': r['路'], '拒因': (r.get('拒因') or '')[:60]}

def 套降(題, d):
    return 題.replace(d['原'], d['換'], 1)

def main():
    sys.path.insert(0, 語)
    import 引擎
    c = 讀CEFR()
    數 = json.load(open(os.path.join(區, '數字詞表.json'), encoding='utf-8'))
    降規則 = {r['id']: r for r in json.load(open(os.path.join(語, '知識庫', '降解字典.json'), encoding='utf-8'))['規則']}
    句型 = {}
    for e in json.load(open(os.path.join(語, '知識庫', '降解字典_句型.json'), encoding='utf-8'))['條目']:
        句型.setdefault(e['id'].split('|')[0], []).append(e)
    概念行 = []
    for f in glob.glob(os.path.join(語, '英文階梯', '概念表_分', '*.jsonl')):
        for l in open(f, encoding='utf-8'):
            try:
                r = json.loads(l)
            except Exception:
                continue
            概念行.append((os.path.basename(f), r))
    被降 = {}
    for r in 降規則.values():
        if r['型'] == '動詞' and r['降']:
            被降.setdefault(r['降'].replace(' ', '_'), []).append({'原': r['原'], '規則': r['id'], '字典狀態': r['狀態']})
    卡們 = []
    for 字 in 字們:
        h = H[字]
        名 = h['詞性'] == 'noun'
        來 = {}
        待補 = []
        卡 = {'字': 字, '詞性': h['詞性'], '詞形': h['形']}
        e = (數['名詞'] if 名 else 數['動詞']).get(字)
        細 = sorted({f"{f[:-6]}·{r.get('細類')}" for f, r in 概念行 if r.get('詞') == 字 and r.get('細類')})
        族 = sorted({r.get('概念') for f, r in 概念行 if r.get('詞') == 字 and r.get('概念')})
        if e:
            if 名:
                卡['概念'] = {'族': 族 or ['量詞' if e['種類'] == '量詞' else '容器'], '種類': e['種類'], '容器': e['容器'], '內容物': e['內容物'], '值': e.get('值'), '細類': 細, '單位關係': e.get('單位關係')}
            else:
                卡['概念'] = {'族': 族, '細類': 細, '方向': e['方向'], '轉移': e['轉移'], '需對象': e['需對象'], '類': e['類']}
            來['概念'] = ['介面\\數字詞表.json:' + 字] + (['英文階梯\\概念表_分' if 細 else ''] if 細 else []) + [x for x in e['來源'][:4]]
            卡['次'] = e['次']
        else:
            待補.append('概念')
        降們 = []
        for d in h['降']:
            r = 降規則.get(d['規則'])
            題降 = 套降(h['題'] if '題' not in d else d['題'], d)
            題原 = h['題'] if '題' not in d else d['題']
            答 = h['答'] if '答' not in d else d['答']
            原讀, 降讀 = (讀(引擎, 題原), 讀(引擎, 題降))
            if 原讀['欄'] != '主' or 降讀['欄'] != '主':
                ok, 因 = (False, '原字讀不懂：' + 原讀['拒因'] if 原讀['欄'] != '主' else '降解後讀不懂：' + 降讀['拒因'])
            elif 原讀['答'] != 降讀['答']:
                ok, 因 = (False, f"兩次答案不同（原 {原讀['答']}／降 {降讀['答']}）")
            elif 原讀['答'] != 答:
                ok, 因 = (False, f"兩次一致但不合標（讀 {原讀['答']}，應 {答}）")
            else:
                ok, 因 = (True, '')
            if d.get('型') == '倍':
                替 = {'型': '倍', '詞': d['詞'], '倍': d['倍']}
            elif d.get('型') == '片語':
                替 = {'型': '片語', '替': {d['原']: d['換']}}
            else:
                orig = h['形']
                tgt = 目標形[d['換'] if d['換'] in 目標形 else {'got': 'get', 'gave': 'give', 'bought': 'buy'}[d['換']]]
                替 = {'型': '字', '替': dict(zip(orig, tgt))}
            條件 = (句型.get(d['規則']) or [{}])[0].get('條件') or {}
            換字 = d['換']
            目標詞 = {'got': 'get', 'gave': 'give', 'bought': 'buy'}.get(換字, 換字)
            降們.append({'說法': f"{d['原']} → {d['換']}" if d.get('型') else f'{字} → {目標詞}', '換成': 目標詞, '規則': d['規則'], '替': 替, '槽位': r.get('槽位', []) if r else [], '條件': 條件 or (r or {}).get('條件', ''), '原級': 級(c, 字, 'noun' if 名 else 'verb') if not d.get('型') else 級(c, 字), '換級': c.get(目標詞, {}) and 級(c, 目標詞) or 'A1', '字典狀態': r['狀態'] if r else None, '題原': 題原, '題降': 題降, '原讀': 原讀, '降讀': 降讀, '驗算': '降解已驗' if ok else '待驗', '驗算原因': 因, '降後合標': 降讀['答'] == 答 and 降讀['欄'] == '主', '來源': ['知識庫\\降解字典.json:' + d['規則']]})
        卡['降解'] = 降們
        if 降們:
            來['降解'] = ['知識庫\\降解字典.json', '知識庫\\降解字典_句型.json（條件）', '引擎.解 兩次讀（驗算）']
        else:
            待補.append('降解')
        卡['被降成此字'] = 被降.get(字, [])
        讀出 = 讀(引擎, h['題'])
        卡['範例'] = {'句': h['句'], '題': h['題'], '標答': h['答'], '讀出': 讀出, '讀出一致': 讀出['答'] == h['答'] and 讀出['欄'] == '主', '表': [dict(zip(['誰', '物', '前', '後'], x)) for x in h['表']]}
        來['範例'] = ['線索長補的完整小題（句＋問句）', '表＝照題算的 前→後，核對 引擎.解 讀出答案']
        義們 = []
        for m in h['多義']:
            r = 讀(引擎, m['題'])
            義們.append({'義': m['義'], '適用': {'線索': m['線索'], '說明': m['說明']}, '例': {'題': m['題'], '標答': m['答'], '讀出': r, '讀出一致': r['答'] == m['答'] and r['欄'] == '主'}, '來源': '義名依 數字詞表.類／概念表_分 細類；線索與小例＝線長補（未審）'})
        卡['多義'] = 義們
        if not 義們:
            待補.append('多義')
        elif len(義們) < 2:
            待補.append('多義(僅1義)')
        來['多義'] = ['數字詞表.類／概念表_分（義名）', '線長補（線索、小例，未審）']
        pos = 'noun' if 名 else 'verb'
        程 = {'CEFR': c.get(字, {}), '主': 級(c, 字, pos)}
        程['降級'] = [{'可換成': d['換成'], '級': d['換級'], '條件': d['條件'], '驗算': d['驗算']} for d in 降們]
        卡['程度'] = 程
        來['程度'] = ['CEFR-J 1.5（Codex #396 收據）']
        if not 程['主']:
            待補.append('程度')
        if not 程['降級']:
            待補.append('程度.降級說法')
        卡['來源'] = 來
        卡['待補'] = 待補
        卡們.append(卡)
    擴 = os.path.join(區, '字卡_擴充.jsonl')
    if os.path.exists(擴):
        有 = {k['字'] for k in 卡們}
        卡們 += [k for k in (json.loads(l) for l in open(擴, encoding='utf-8') if l.strip()) if k['字'] not in 有]
    槽檔 = os.path.join(區, '鬆讀槽.json')
    if os.path.exists(槽檔):
        槽表 = {k: v for k, v in json.load(open(槽檔, encoding='utf-8')).items() if not k.startswith('_')}
        for k in 卡們:
            if k['字'] in 槽表:
                k.setdefault('概念', {})['鬆讀槽'] = 槽表[k['字']]
    with open(os.path.join(區, '字卡.jsonl'), 'w', encoding='utf-8', newline='\n') as f:
        for k in 卡們:
            f.write(json.dumps(k, ensure_ascii=False) + '\n')
    print('張數', len(卡們))
    for k in 卡們:
        print(k['字'], '降解:', [(d['驗算'], d['驗算原因']) for d in k['降解']], '範例一致', k['範例']['讀出一致'], '多義', [(m['義'][:6], m['例']['讀出一致']) for m in k['多義']])
if __name__ == '__main__':
    main()
