# -*- coding: utf-8 -*-
import re
_前 = '(?P<前>[A-Z][^,.?!]*? (?P<動>[a-z]+)(?P<受> (?:her|him|them|it|[A-Z][a-z]+))? (?P<件>\\d[\\d,.]*(?: more)?(?: [a-z]+){0,1} [a-z]+))'
_式 = re.compile(_前 + ", which (?P<誰>he|she|they|it|[A-Z][a-z]+)(?: (?:then|immediately|later|promptly|soon|quickly|at once))? (?P<動2>[a-z]+)(?P<尾>(?: [A-Za-z' ]+)?)\\.(?= |$)")
_不拆尾 = re.compile('\\b(?:each|every|half|some|equally|yesterday|earlier|before|already|last|ago|would|will|all|both)\\b')

def 照題(題):
    if ', which ' not in 題:
        return 題
    from 每句出事實 import _方向

    def 換(m):
        向 = _方向()
        if 向.get(m['動']) not in ('得', '失') or 向.get(m['動2']) != '失' or _不拆尾.search(m['尾']) or (向.get(m['動2']) is None):
            return m[0]
        if 向[m['動']] == '失' and (not m['受'] or re.match(f"{re.escape(m['誰'])}\\b", m['前'], re.I)):
            return m[0]
        件 = m['件'].replace(' more ', ' ')
        return f"{m['前']}. {m['誰'][0].upper()}{m['誰'][1:]} {m['動2']} {件}{m['尾']}."
    return _式.sub(換, 題)

def _自測():
    壞 = 0
    for 題, 期 in (('Ada has 24 coins. Ben gives her 7 coins, which she immediately gives to Cara.', 'Ada has 24 coins. Ben gives her 7 coins. She gives 7 coins to Cara.'), ('Tom buys 7 apples, which he eats.', 'Tom buys 7 apples. He eats 7 apples.'), ('Mia finds 5 red pens, which she then loses.', 'Mia finds 5 red pens. She loses 5 red pens.'), ('Tom has 7 coins, which he sold last year.', None), ('Tom sells 7 coins, which he bought last year.', None), ('Mia drops 5 coins, which she loses.', None), ('Leo breaks 3 cups, which he throws away.', None), ('Ada has 30 pens, which is 6 more than Ben.', None), ('Tom buys 3 boxes, which he fills with 5 pens each.', None)):
        if 照題(題) != (期 or 題):
            壞 += 1
            print('壞', 題, '→', 照題(題))
    print('那些東西 自測 9 題，壞', 壞)
    return 壞
if __name__ == '__main__':
    raise SystemExit(bool(_自測()))
