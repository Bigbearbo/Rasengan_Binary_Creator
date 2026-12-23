# -*- coding: utf-8 -*-
import re
_代 = {'he', 'she', 'they'}

def _幹(w):
    import 詞形
    return 詞形.幹(w.lower()) or w.lower()

def 照題(題: str) -> str:
    import 題文正規
    if not re.search('(?i)\\breturn(?:s|ed)?\\b', 題):
        return 題
    句們 = 題文正規.切句(題)
    持有們 = {}
    近 = None
    出 = []
    for s in 句們:
        if s.endswith('?'):
            出.append(s)
            continue
        m = re.match('^(?P<主>(?:The |A |An )?[A-Z]?[a-z]+(?: [a-z]+)?) (?:has|had|have|owns|owned|starts with|started with|checked out|checks out|borrowed|borrows|bought|buys) \\$?\\d[\\d,]* (?P<物>(?:[a-z]+ ){0,3}?[a-z]+)(?P<尾>(?: (?:in|on|at|from|inside) .*)?)[.!]', s)
        if m:
            名 = re.sub('^(?:The|A|An) ', '', m['主'])
            物 = _幹(m['物'].split()[-1])
            處 = {_幹(w) for w in re.findall('[a-z]+', re.sub('^ from .*', '', m['尾']))} - {'in', 'on', 'at', 'the', 'his', 'her', 'their', 'a'}
            持有們[名] = (物, 處)
            近 = 名
            出.append(s)
            continue
        if 持有們:
            頭 = re.match('^(?:Then,? |Later,? |After that,? |Next,? |On [A-Z][a-z]+,? )?(?P<誰>(?:The |the )?[A-Za-z]+(?: [a-z]+)??) (?:then |later |also )?[a-z]+', s)
            誰 = re.sub('^(?:The|the) ', '', 頭['誰']) if 頭 else ''
            代 = 誰.lower() in _代 | {'it'}
            if 誰 and (not 代):
                近 = 誰
            目標 = 近 if 代 else 誰
            if 目標 in 持有們 and (not re.search("\\b(?:not|never|will|would|plans?|wants?|if)\\b|n't\\b", s)):
                物, 處 = 持有們[目標]

                def 換(k):
                    if k['o'] and _幹(k['o'].split()[-1]) != 物:
                        return k[0]
                    到 = re.match(' to (?:the |his |her |their )?([a-z]+)', s[k.end():])
                    if 到 and _幹(到[1]) in 處:
                        return k[0]
                    動 = {'returns': 'gives back', 'returned': 'gave back', 'return': 'give back'}[k['v']]
                    return f"{動} {k['n']}{(' ' + k['o'] if k['o'] else '')}"
                前主 = re.search('\\b(?:and|but|then|while) (?!then\\b|later\\b)(?:[A-Z][a-z]+|(?:the|his|her|a|an) [a-z]+) returns?(?:ed)?\\b', s)
                if not 前主:
                    s = re.sub('\\b(?P<v>returns|returned|return) (?P<n>\\d[\\d,]*)(?: (?:of (?:the |his |her |their )?)?(?P<o>(?:(?!to\\b|and\\b|but\\b|then\\b|on\\b|in\\b|at\\b|the\\b)[a-z]+ ){0,2}(?!to\\b|and\\b|but\\b|then\\b|on\\b|in\\b|at\\b)[a-z]+))?', lambda k: 換(_殼(k)), s)
                    if 誰.lower() == 'it' and re.search('\\bg[ia]ves? back \\d', s):
                        s = re.sub('^It\\b', 'The ' + 目標, s)
        出.append(s)
    return ' '.join(出)

class _殼:

    def __init__(self, m):
        self.m = m

    def __getitem__(self, k):
        return self.m[k] or ''

    def end(self):
        return self.m.end()
自測例 = [('Mia has 48 library books. She returns 8 books and receives 3 books. How many library books does Mia have now?', 'She gives back 8 books and receives 3 books.'), ('Mia has 30 library books. She returned 6 books to the library and then received 6 books. How many books does she have now?', 'She gave back 6 books to the library and then received 6 books.'), ('The store had 40 shirts. The store returned 8 shirts to the factory. How many shirts does the store have now?', 'The store gave back 8 shirts to the factory.'), ('A library had 48 books on a cart. It returned 8 to the shelves and received 3 more. How many books are on the cart now?', 'The library gave back 8 to the shelves and received 3 more.'), ('Mia had 48 books. She returned 8 and received 3. How many books does Mia have now?', 'She gave back 8 and received 3.'), ('Tom bought 20 apples. He returned 5 of the apples. How many apples does he have now?', 'He gave back 5 apples.'), ('The library had 48 books. A reader returned 8 books. How many books does the library have now?', None), ('Tom had 48 books. He lent 5 books to Ann. Ann returned 3 books. How many books does Tom have now?', None), ('A shop has 120 shirts. Customers buy 45 shirts. Then they return 10 shirts. How many shirts does the shop have now?', None), ('Tom has 48 books. Ann visits him. She returned 5 books. How many books does Tom have now?', None), ('The library had 48 books. 8 books were returned. How many books does the library have now?', None), ('Tom has 20 marbles in a jar. He took out 5 marbles. He returned 2 marbles to the jar. How many marbles are in the jar now?', None), ('Tom has 20 books. He returned 5 pens to Ann. How many books does Tom have now?', None), ('Tom has 20 books. He will return 5 books tomorrow. How many books does Tom have now?', None)]
if __name__ == '__main__':
    壞 = [(q, 照題(q)) for q, 期 in 自測例 if (照題(q) != q if 期 is None else 期 not in 照題(q))]
    print(f'還回去 {len(自測例) - len(壞)}/{len(自測例)}', *壞, sep='\n  ')
    raise SystemExit(1 if 壞 else 0)
