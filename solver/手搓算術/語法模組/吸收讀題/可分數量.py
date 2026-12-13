# -*- coding: utf-8 -*-
import re
_食物 = set('apple orange banana pear peach plum cherry grape lemon lime mango papaya kiwi fig apricot quince lychee melon watermelon\npineapple coconut pomegranate nectarine tangerine grapefruit guava date raisin berry strawberry blueberry raspberry blackberry\ncranberry blackcurrant currant tomato potato carrot onion lettuce cabbage pepper cucumber pumpkin corn bean pea broccoli spinach\npizza pie cake cookie biscuit brownie cupcake muffin donut doughnut bread loaf sandwich burger cracker candy chocolate cheese\npancake waffle bagel roll tart pastry cereal rice flour sugar juice milk water soup coffee tea butter honey jam slice piece\nsausage meat fish steak noodle pasta'.split())
_量 = set('dollar cent usd euro pound meter metre kilometer centimeter millimeter foot inch yard mile gram kilogram kg ounce oz\nliter litre milliliter gallon quart pint cup tablespoon teaspoon ton'.split())
可分名單 = _食物 | _量
_助 = {'would', 'does', 'did', 'do', 'will', 'can', 'could', 'should', 'is', 'are', 'was', 'were', 'has', 'have', 'had', 'many', 'much', 'more'}

def _單數(w):
    w = w.lower()
    for a, b in (('ies', 'y'), ('ches', 'ch'), ('shes', 'sh'), ('sses', 'ss'), ('xes', 'x'), ('oes', 'o'), ('ves', 'f'), ('s', '')):
        if w.endswith(a) and len(w) > len(a) + 2 and (not w.endswith('ss')):
            return w[:-len(a)] + b
    return w

def _可分詞(w):
    w = re.sub('[^a-z]', '', w.lower())
    if not w:
        return False
    s = _單數(w)
    return s in 可分名單 or w in 可分名單 or s.endswith(('berry', 'currant')) or w.endswith(('berries', 'currants'))

def 可分數量(lines):
    ask = next((l for l in lines if re.match('\\s*(?:\\d+\\.\\s*)?ask\\(', str(l))), None)
    if ask is None:
        return False
    ask = str(ask)
    問 = ask.split('"', 1)[1].rsplit('"', 1)[0] if '"' in ask else ''
    if re.search('\\b(?:whole|full|complete|entire|exact|exactly)\\b', 問, re.I):
        return False
    m = re.search('\\bhow\\s+(?:many|much)\\s+((?:[A-Za-z]+\\s*){1,3})', 問, re.I)
    if m:
        詞 = m.group(1).split()
        if 詞 and 詞[0].lower() not in _助:
            名 = [w for w in 詞 if w.lower() not in _助 and w.lower() not in ('in', 'of', 'each', 'per', 'every', 'are', 'were')]
            return bool(名) and _可分詞(名[0])
    g = re.search('have\\(\\s*[^,()]+,\\s*([^,()]+),', ask)
    return bool(g) and _可分詞(g.group(1).strip().split()[-1])
