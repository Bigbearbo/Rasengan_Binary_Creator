# -*- coding: utf-8 -*-
import os
import re
_冠 = '(?:a|an|the|A|An|The)'
_不是修飾 = {'lot', 'lots', 'few', 'little', 'couple', 'pair', 'number', 'total', 'bit', 'piece', 'dozen', 'big', 'small', 'large', 'new', 'old', 'same', 'other', 'another', 'first', 'second', 'third', 'last', 'next', 'whole', 'local', 'nearby', 'only', 'entire', 'each', 'every'}

def 開():
    return os.environ.get('指稱連回', '1') != '0'

def 縮寫連回(q):
    if not 開() or not q:
        return q
    句們 = re.split('(?<=[.?!])\\s+', q.strip())
    改 = False
    for 中 in sorted({m.group(2).lower() for m in re.finditer(f'\\b{_冠} ([a-z]+) ([a-z]+)\\b', q)}):
        if re.search(f'\\b(?:a|an|A|An) {中}\\b', q) or not re.search(f'\\b(?:the|The) {中}\\b', q):
            continue
        出現 = []
        for i, s in enumerate(句們):
            for m in re.finditer(f'\\b{_冠} ([a-z]+) {中}\\b', s):
                修 = m.group(1).lower()
                if 修 in _不是修飾 or re.fullmatch('[a-z]+ly|[a-z]+est', 修):
                    continue
                出現.append((i, 修, m.start() == 0))
        for i, s in enumerate(句們):
            前 = [o for o in 出現 if o[0] < i and o[2]]
            修們 = list(dict.fromkeys((o[1] for o in 前)))
            if len(修們) != 1:
                continue
            新 = re.sub(f'\\b(the|The) {中}\\b', lambda m: f'{m.group(1)} {修們[0]} {中}', s)
            if 新 != s:
                句們[i], 改 = (新, True)
    return ' '.join(句們) if 改 else q
