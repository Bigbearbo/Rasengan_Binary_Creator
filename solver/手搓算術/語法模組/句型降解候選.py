# -*- coding: utf-8 -*-
import re
import sys
_原形 = {'setting': 'set', 'putting': 'put', 'getting': 'get', 'cutting': 'cut', 'giving': 'give', 'taking': 'take', 'making': 'make', 'using': 'use', 'having': 'have', 'placing': 'place', 'saving': 'save', 'sharing': 'share', 'trading': 'trade', 'storing': 'store', 'baking': 'bake', 'removing': 'remove', 'leaving': 'leave', 'losing': 'lose', 'receiving': 'receive', 'spending': 'spend', 'selling': 'sell', 'buying': 'buy', 'running': 'run', 'shipping': 'ship', 'dropping': 'drop', 'stopping': 'stop', 'shopping': 'shop', 'packing': 'pack', 'keeping': 'keep', 'eating': 'eat', 'throwing': 'throw', 'planting': 'plant', 'donating': 'donate', 'returning': 'return', 'picking': 'pick', 'collecting': 'collect'}
_過去 = {'set': 'set', 'put': 'put', 'get': 'got', 'cut': 'cut', 'give': 'gave', 'take': 'took', 'make': 'made', 'have': 'had', 'spend': 'spent', 'sell': 'sold', 'buy': 'bought', 'run': 'ran', 'lose': 'lost', 'leave': 'left', 'keep': 'kept', 'eat': 'ate', 'throw': 'threw', 'find': 'found', 'pay': 'paid', 'send': 'sent', 'bring': 'brought'}
_代 = {'she', 'he', 'they', 'i', 'we', 'you', 'it'}

def 原形(ing):
    w = ing.lower()
    if w in _原形:
        return _原形[w]
    s = w[:-3]
    if len(s) >= 3 and s[-1] == s[-2] and (s[-1] in 'tpngmbr'):
        return s[:-1]
    return s

def 變形(lemma, 時):
    if 時 == '過去':
        if lemma in _過去:
            return _過去[lemma]
        if lemma.endswith('e'):
            return lemma + 'd'
        if lemma.endswith('y') and lemma[-2:-1] not in 'aeiou':
            return lemma[:-1] + 'ied'
        return lemma + 'ed'
    if 時 == '三單':
        if lemma == 'have':
            return 'has'
        if re.search('(s|sh|ch|x|z|o)$', lemma):
            return lemma + 'es'
        if lemma.endswith('y') and lemma[-2:-1] not in 'aeiou':
            return lemma[:-1] + 'ies'
        return lemma + 's'
    return lemma

def _主詞動詞(子句):
    字 = 子句.split()
    if len(字) < 3:
        return None
    起 = 2 if 字[0].lower() in ('the', 'his', 'her', 'their', 'a', 'an', 'each', 'every') else 1
    if 字[0].lower() not in _代 and (not 字[0][0].isupper()) and (起 == 1):
        return None
    for i in range(起, min(起 + 3, len(字))):
        w = 字[i].lower()
        if w.endswith(('s', 'ed')) or w in _過去.values():
            break
    else:
        return None
    主, 動 = (' '.join(字[:i]), w)
    if 動.endswith('ed') or 動 in _過去.values():
        時 = '過去'
    elif 主.lower() in ('they', 'we', 'i', 'you'):
        時 = '原'
    elif 動.endswith('s'):
        時 = '三單'
    else:
        return None
    return (主, 動, 時)

def 改寫_After(句):
    m = re.match('^\\s*After (\\w+ing)\\b(.*?), (.+)$', 句.strip().rstrip('.'))
    if not m:
        return None
    ing, 補, 主句 = (m.group(1), m.group(2), m.group(3))
    if ',' in 補:
        return None
    sv = _主詞動詞(主句)
    if not sv:
        return None
    主, _, 時 = sv
    動 = 變形(原形(ing), 時)
    頭 = 主[0].upper() + 主[1:]
    return f'{頭} {動}{補}. {頭} {主句[len(主):].strip()}' if 主句.startswith(主) else None
規則 = {'先做後分_After': 改寫_After}

def 候選_句型(句):
    out = []
    for 名, f in 規則.items():
        try:
            新 = f(句)
        except Exception:
            新 = None
        if 新 and 新 != 句:
            out.append(('句型', 新, 名, '句型降解候選.jsonl ' + 名))
    return out
if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '試':
        for x in 候選_句型(sys.argv[2]):
            print(x)
    else:
        print(__doc__)
