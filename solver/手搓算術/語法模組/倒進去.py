# -*- coding: utf-8 -*-
import re
import 單位換算
_裝 = re.compile('(?i)^(?:(?P<誰>[A-Z][a-z]+|he|she|they|someone|a [a-z]+) )?(?:fills?|filled) (?P<n>\\d+) (?P<杯>(?:[a-z]+ )?[a-z]+s) with (?P<v>\\d[\\d.,]*) (?P<u>[a-z]+)(?P<of> of [a-z]+)? each(?: from (?:the|this|that|it)(?: [a-z]+)?)?\\.$')
_被裝 = re.compile('(?i)^(?P<n>\\d+) (?P<杯>(?:[a-z]+ )?[a-z]+s) (?:are|were) (?:each )?filled(?: from (?:the|this|that|it)(?: [a-z]+)?)? with (?P<v>\\d[\\d.,]*) (?P<u>[a-z]+)(?P<of> of [a-z]+)?(?: each)?(?: from (?:the|this|that|it)(?: [a-z]+)?)?\\.$')
_容器 = re.compile('(?i)\\b(?:an?|the) (?P<器>(?:[a-z]+ )?[a-z]+) (?:holds?|contains?|has|held|contained|had) (?P<v>\\d[\\d.,]*) (?P<u>[a-z]+)\\b')
_剩 = re.compile("(?i)^(?:find|calculate|determine|what is|what's) (?:the )?(?:remaining|leftover|final) (?:volume|amount|quantity)(?: of (?P<物>[a-z]+))? in (?P<u>[a-z]+)[.?]$")

def _容(u):
    x = 單位換算.單位(u)
    return bool(x) and '容量' in x.dim

def _換(題):
    if not re.search('(?i)\\bfill(?:s|ed)?\\b', 題):
        return 題
    import 題文正規
    句們 = 題文正規.切句(題)
    器, 換 = ([], False)
    for i, s in enumerate(句們):
        s = s.strip()
        if (m := (_裝.match(s) or _被裝.match(s))):
            if len(器) != 1 or not _容(m['u']):
                return 題
            誰 = m.groupdict().get('誰') or 'Someone'
            句們[i] = f"{誰[0].upper()}{誰[1:]} pours {m['v']} {m['u']}{m['of'] or ''} into each of {m['n']} {m['杯']}."
            換 = True
        else:
            器 += [m['器'] for m in _容器.finditer(s) if _容(m['u'])]
    if not 換:
        return 題
    if (m := _剩.match(句們[-1].strip())) and _容(m['u']):
        句們[-1] = f"How many {m['u']}{(' of ' + m['物'] if m['物'] else '')} are left in the {器[0].split()[-1]}?"
    return ' '.join(句們)

def 照題(題):
    import 描述搬到前面
    新 = _換(題)
    if 新 == 題 and (搬 := 描述搬到前面.照題(題)) != 題 and ((再 := _換(搬)) != 搬):
        return 再
    return 新

def _自測():
    頭, 壞 = ('A jug holds 15 liters. ', 0)
    倒 = 頭 + 'Someone pours 250 milliliters into each of 3 cups. '
    for 題, 期 in ((頭 + 'Fill 3 cups with 250 milliliters each. Find the remaining volume in milliliters.', 倒 + 'How many milliliters are left in the jug?'), (頭 + '3 cups are filled from it with 250 milliliters each. How many liters are left in the jug?', 倒 + 'How many liters are left in the jug?'), (頭 + 'Tom fills 3 cups with 250 milliliters each from the jug. How many liters are left in the jug?', 倒.replace('Someone', 'Tom') + 'How many liters are left in the jug?'), ('Tom has 50 pens. He fills 5 boxes with 7 pens each. How many pens are left?', None), (頭 + 'Tom fills the jug with 3 liters each day. How many liters are left?', None), ('Tom fills 3 cups with 250 milliliters each. How many milliliters does he use?', None)):
        if 照題(題) != (期 or 題):
            壞 += 1
            print('壞', 題, '→', 照題(題))
    print('倒進去 自測 6 題，壞', 壞)
    return 壞
if __name__ == '__main__':
    raise SystemExit(bool(_自測()))
