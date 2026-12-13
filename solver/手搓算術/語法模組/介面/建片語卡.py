# -*- coding: utf-8 -*-
import json
import os
import re
import sys
_區 = os.path.dirname(os.path.abspath(__file__))
_語 = os.path.dirname(_區)
sys.path.insert(0, _語)
sys.path.insert(0, _區)
os.chdir(_語)
for k, v in {'四七零': '1', '拆解層': '1', '降解重跑': '0', '降解重跑_記帳': '0', '結果沿用': '0', '讀不懂自動報': '0'}.items():
    os.environ[k] = v
import 提供_字卡 as K
_給條件 = {'後接': ['數字', '$', 'a', 'an', 'the', 'another', 'some', 'all', 'half', 'one', 'two', 'three', 'more', 'them', 'it', 'his', 'her', 'their'], '前字不是': ['the', 'a', 'an', 'his', 'her', 'their', 'our', 'my', 'its', 'some', 'these', 'those', 'many', 'more', 'all', 'of', 'to']}
條目 = [('each of', '句式', 'Each of N Ps V (X) M … → The Ps V (X) N×M …（每人一份合成總數）', {'型': '槽', '式': '\\b[Ee]ach of (?P<n>\\d+) (?P<誰>[a-z]+) (?P<v>[a-z]+) (?P<受>(?:[A-Z][a-z]+|her|him|them|us|me) )?(?P<m>\\d+) ', '換': '{The} {誰} {v} {受}{積} '}, True, {'同概念組': ['集合主詞', '給動詞'], '同義': ['every one of']}, [('Ada had 5 coins. Each of 3 children gave Ada 4 coins. How many coins does Ada have now?', 17), ('Mina had 2 books. At a party, each of 5 friends gave Mina 4 books to keep. How many books does Mina have now?', 22), ('Each of 5 friends bought 6 stickers at the fair. How many stickers did they buy in all?', 30)]), ('each of', '句式', 'V M X from each of N Ps → V N×M X from the Ps', {'型': '槽', '式': '(?P<m>\\d+) (?P<物>[a-z]+) from each of (?P<n>\\d+) (?P<誰>[a-z]+)', '換': '{積} {物} from the {誰}'}, True, {'同概念組': ['給動詞']}, [('Ari had 18 apples and got 4 apples from each of 3 neighbors. How many apples does Ari have now?', 30), ('Lena had 7 stamps. She got 2 stamps from each of 6 pen pals. How many stamps does Lena have now?', 19)]), ('each of', '句式', 'V each of N Ps a X → V N Xs to the Ps', {'型': '槽', '式': '\\b(?P<v>[a-z]+) each of (?P<n>\\d+) (?P<誰>[a-z]+(?: [a-z]+)?) (?:an?|one) (?P<物>[a-z]+)(?=[.,!?]| for\\b| to\\b)', '換': '{v} {n} {物}s to the {誰}'}, True, {'同概念組': ['給動詞']}, [('The coach had 10 maps. The coach gave each of 4 cyclists a map. How many maps does the coach have left?', 6), ('Ms. Lee had 30 pencils. She gave each of 12 students a pencil. How many pencils does Ms. Lee have left?', 18)]), ('each', '句式', 'N Ps each V M … → the Ps V N×M …', {'型': '槽', '式': '(?<!and )(?<!and the )\\b(?:[Tt]he )?(?P<n>\\d+) (?P<誰>[a-z]+) each (?!(?:of|and|or|but|with|for|in|at|to)\\b)(?P<v>[a-z]+) (?P<m>\\d+) ', '換': '{The} {誰} {v} {積} '}, True, {'同概念組': ['集合主詞']}, [('At the fair, 3 friends each bought 8 pretzels. How many pretzels did the friends buy in all?', 24), ('4 cousins each bought 2 muffins at the bakery. How many muffins did the cousins buy in all?', 8)]), ('each of', '句式', 'V M to each of N Ps → V N×M to the Ps', {'型': '槽', '式': '(?P<m>\\d+) (?P<物>(?:[a-z]+ )?)to each of (?P<n>\\d+) (?P<誰>[a-z]+)', '換': '{積} {物}to the {誰}'}, True, {'同概念組': ['給動詞']}, [('Inez owns 30 puppets and gives 4 to each of 5 classmates. How many puppets does Inez have left?', 10), ('Omar had 50 stickers. He gave 3 stickers to each of 6 friends. How many stickers does Omar have left?', 32)]), ('each', '句式', 'A, B, and C each V … → A V …. B V …. C V ….（each 分給每個主詞）', {'型': '槽', '式': '(?P<們>(?:[A-Z][a-z]+, )+and [A-Z][a-z]+|[A-Z][a-z]+ and [A-Z][a-z]+) each (?P<述>[^.?!]*)', '換': '{名們句}'}, True, {'同概念組': ['集合主詞']}, [('Ann, Ben, and Cal each brought 6 marbles to a game. How many marbles did they bring in all?', 18), ('At noon, Tom and Mary each had 90 dollars. How many dollars did they have in all?', 180)]), ('no less than', '片語', 'no less than → at least；no more than → at most（否定比較）', {'型': '片語', '替': {'no less than': 'at least', 'no more than': 'at most', 'not less than': 'at least', 'not more than': 'at most'}}, False, {'同義': ['at least', 'at most'], '來源': '科目區\\程式語言\\交件\\給主線.jsonl'}, [('A jar holds no more than 12 cookies. How many cookies can 3 jars hold at most?', 36), ('Each box holds no less than 6 eggs. What is the fewest eggs 4 boxes can hold?', 24)]), ('pricey', 'adj', 'costly／pricey／pricier → expensive／more expensive', {'型': '字', '替': {'costly': 'expensive', 'pricey': 'expensive', 'pricy': 'expensive', 'pricier': 'more expensive', 'costlier': 'more expensive'}}, False, {'同義': ['costly', 'pricy'], '被降成': ['expensive'], '來源': '科目區\\程式語言\\交件\\給主線.jsonl 換字-01'}, [('A pen costs $3. A pricier pen costs $2 more. How much does the pricier pen cost?', 5)]), ('pass', 'verb', 'pass → give（給動詞）', {'型': '字', '替': {'pass': 'give', 'passes': 'gives', 'passed': 'gave', 'passing': 'giving'}}, False, {'同概念組': ['給動詞'], '被降成': ['give']}, [('Tom had 12 marbles. He passed 5 marbles to Ann. How many marbles does Tom have now?', 7), ('Zoe had 20 cards. She passed 6 cards to Max. How many cards does Zoe have left?', 14)]), ('send', 'verb', 'send → give（給動詞）', {'型': '字', '替': {'send': 'give', 'sends': 'gives', 'sent': 'gave', 'sending': 'giving'}}, False, {'同概念組': ['給動詞'], '被降成': ['give']}, [('Tom had 12 marbles. He sent 5 marbles to Ann. How many marbles does Tom have now?', 7), ('Zoe had 20 cards. She sent 6 cards to Max. How many cards does Zoe have left?', 14)])]
不該換 = ['At the market, Eva and 3 friends each bought 6 peaches.', 'Nia and 2 friends each bought 4 shells.', 'Each box holds 6 eggs.', 'She put 4 eggs in each box.', 'A barn has 5 stools with 3 legs each and 2 benches with 6 legs each.', 'Kai has 3 boxes with 10 pencils each and 2 cups holding 6 pencils apiece.']

def 換(句, 替):
    if 替['型'] == '槽':
        return K.槽換(句, 替)
    if 替['型'] == '片語':
        for a, b in 替['替'].items():
            句 = re.sub('\\b' + re.escape(a) + '\\b', lambda m, b=b: K._符(m.group(0), b), 句, flags=re.I)
        return 句
    return re.sub('[A-Za-z]+', lambda m: K._符(m.group(0), 替['替'].get(m.group(0).lower(), m.group(0))), 句)

def _值(a):
    try:
        return float(str(a).replace(',', '').replace('$', ''))
    except (TypeError, ValueError):
        return None

def 讀(引擎, q, 標):
    try:
        r = 引擎.解(q)
    except Exception as e:
        return {'答': None, '欄': '例外', '對': False, '拒因': type(e).__name__}
    v = _值(r.get('答')) if r.get('欄') == '主' else None
    return {'答': None if r.get('答') is None else str(r.get('答')), '欄': r.get('欄'), '對': v is not None and abs(v - 標) < 1e-09, '拒因': (r.get('拒因') or '')[:160]}

def 程度(字):
    import 提供_程度 as D
    級 = [D.程度(w).get('CEFR') for w in re.findall('[a-z]+', 字.lower())]
    級 = [x for x in 級 if x]
    return {'主': max(級, key=K.級序.index) if 級 else None, '來源': '詞.程度（常用字典）'}

def main():
    import 引擎
    卡們 = {}
    for 字, 性, 說, 替, 結構, 關係, 題們 in 條目:
        例 = []
        for 原, 標 in 題們:
            降 = 換(原, 替)
            例.append({'題原': 原, '題降': 降, '標答': 標, '原讀': 讀(引擎, 原, 標), '降讀': 讀(引擎, 降, 標) if 降 != 原 else None})
        換到 = all((x['題降'] != x['題原'] for x in 例))
        降對 = all((x['降讀'] and x['降讀']['對'] for x in 例))
        原沒錯 = all((x['原讀']['對'] or x['原讀']['欄'] != '主' for x in 例))
        誤換 = [s for s in 不該換 if 換(s, 替) != s]
        驗 = '降解已驗' if 換到 and 降對 and 原沒錯 and (not 誤換) else '待驗'
        因 = '' if 驗 == '降解已驗' else '正則沒換到' if not 換到 else '題降沒答對' if not 降對 else '題原答錯（換了會蓋掉錯讀？先查）' if not 原沒錯 else f'反例被換到：{誤換[0]}'
        程 = 程度(字)
        d = {'說法': 說, '替': 替, '結構': 結構, '原級': 程['主'] or 'A1', '換級': 'A1', '條件': _給條件 if 替['型'] == '字' and '給動詞' in (關係.get('同概念組') or []) else None, '例': 例, '驗算': 驗, '驗算原因': 因, '會': sum((1 for x in 例 if x['原讀']['對'] and x['降讀'] and x['降讀']['對'])), '例數': len(例)}
        卡 = 卡們.setdefault(字, {'字': 字, '詞性': 性, '詞形': list(替['替']) if 替['型'] in ('字', '片語') else [], '降解': [], '關係': {}, '程度': 程, '範例': {}, '來源': '建片語卡.py（大修 ⑨ 12-12）'})
        if 替['型'] in ('字', '片語'):
            卡['詞形'] = sorted(set(卡['詞形']) | set(替['替']))
        卡['降解'].append(d)
        for k2, v2 in 關係.items():
            卡['關係'].setdefault(k2, [])
            for x in v2 if isinstance(v2, list) else [v2]:
                if x not in 卡['關係'][k2]:
                    卡['關係'][k2].append(x)
        if not 卡['範例']:
            卡['範例'] = {'題': 例[0]['題原'], '標答': 例[0]['標答'], '讀出': 例[0]['原讀']}
        print(f"{驗:5} 會{d['會']}/{len(例)} {字} ｜ {說[:50]} {因}", flush=True)
        for x in 例:
            print(f"     原{('對' if x['原讀']['對'] else x['原讀']['欄'])} 降{('對' if x['降讀'] and x['降讀']['對'] else (x['降讀'] or {}).get('欄'))} ｜ {x['題降'][:110]}", flush=True)
    with open(os.path.join(_區, '片語卡.jsonl'), 'w', encoding='utf-8', newline='\n') as f:
        for 卡 in 卡們.values():
            f.write(json.dumps(卡, ensure_ascii=False) + '\n')
    print('寫入', len(卡們), '張')
if __name__ == '__main__':
    main()
