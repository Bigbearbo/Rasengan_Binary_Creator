# -*- coding: utf-8 -*-
import re
import 題文正規
import json
import os
_表 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '明示二分.json'), encoding='utf-8'))
物類 = {w: k for k, words in _表['物類'].items() for w in words.split()}

def 是顏色(字: str) -> bool:
    return 字.lower() in _表['基本色'].split()

def 正規(q):
    if 'either' not in q.lower():
        return q
    body = [s.strip().lower().removesuffix('.') for s in 題文正規.切句(q)]
    if len(body) not in (4, 5):
        return q
    init, partition, stock, *events, ask = body
    m = re.fullmatch('there are (\\d+) ([a-z]+) (in|on) an? ([a-z]+)', init)
    if m:
        total, head, prep, owner = m.groups()
    else:
        m = re.fullmatch('an? ([a-z]+) (has|contains) (\\d+) ([a-z]+)', init)
        if not m:
            return q
        owner, verb, total, head = m.groups()
        prep = 'in'
    if len(head) < 2 or not head.endswith('s') or len(total) > 12:
        return q
    split = re.fullmatch(f'(?:all the {head} are|every {head[:-1]} is) either (?:an? )?([a-z]+) or (?:an? )?([a-z]+)', partition)
    count = re.fullmatch('there are (\\d+) ([a-z]+)(?: ([a-z]+))?', stock)
    if not split or not count or len(count[1]) > 12 or (int(count[1]) > int(total)):
        return q
    num, known, noun = count.groups()
    if noun and noun != head:
        return q
    question = re.fullmatch(f"how many ([a-z]+){(' ' + head if noun else '')} (?:are {prep} the {owner}|does the {owner} have)(?: left| now)?\\?", ask)
    if not question:
        return q
    target = question[1]

    def key(x):
        return x if noun else x.removesuffix('s')
    if key(known) == key(target) or {key(known), key(target)} != set(map(key, split.groups())):
        return q
    if not noun:
        if head != 'animals' or not {known, target} <= {w for w in 物類 if 物類[w] == '動物' and w != head}:
            return q
    else:
        colors = set(_表['基本色'].split())
        pair = {known, target}
        if pair != set(_表['新舊']) and (not pair <= colors or pair == {'gray', 'grey'}):
            return q
    kept = ''
    for e in events:
        extra = re.fullmatch('(?:the )?[a-z]+ also (?:owns|has|sells) \\d+ ([a-z]+)', e)
        if extra and extra[1] not in (known, target) and (head in 物類) and (extra[1] in 物類) and (物類[head] != 物類[extra[1]]) and (noun is not None):
            continue
        if extra and (not noun) and (物類.get(head) == 物類.get(known) == 物類.get(target) == '動物') and (物類.get(extra[1]) not in (None, '動物')):
            continue
        sale = re.fullmatch(f'the {owner} (?:also )?sells (\\d+) ({known}|{target}) {head}', e)
        if not noun or not sale or len(sale[1]) > 12:
            return q
        available = int(num) if sale[2] == known else int(total) - int(num)
        if int(sale[1]) > available:
            return q
        kept = f'The {owner} sells {sale[1]} {sale[2]} {head}. '
    item = target + ' ' + head if noun else target
    return f"A {owner} has {total} {head}. {num} of the {head} are {known} and the rest are {target}. {kept}How many {item} does the {owner} have{(' left' if kept else '')}?"
