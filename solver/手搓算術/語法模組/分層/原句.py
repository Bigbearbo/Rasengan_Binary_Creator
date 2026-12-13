# -*- coding: utf-8 -*-
import re
小數詞 = {'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'thousand': 1000}
數式 = re.compile('(?<![\\w.,])(\\d{1,3}(?:,\\d{3})+|\\d+)(\\.\\d+)?(?![\\d]|[.,]\\d)')

def 是數(v):
    return isinstance(v, str) and re.fullmatch('[+-]?\\d[\\d,]*(?:\\.\\d+)?', v.strip()) is not None

def 找數(句, v):
    目 = float(v.replace(',', '').lstrip('+-'))
    out = [(m.start(), m.end()) for m in 數式.finditer(句) if float(m.group(0).replace(',', '')) == 目]
    for w, n in 小數詞.items():
        if n == 目:
            out += [(m.start(), m.end()) for m in re.finditer('(?<![\\w-])' + w + '(?![\\w-])', 句, re.I)]
    return sorted(out)

def 找詞(句, 詞):
    詞 = str(詞).strip()
    if not 詞 or not re.fullmatch("[A-Za-z][A-Za-z' -]*", 詞):
        return []
    e = re.escape(詞)
    複 = e[:-1] + 'ies' if 詞.endswith('y') and len(詞) > 2 else None
    pat = '(?<![\\w-])(?:(%s)|(%s(?:es|s)%s))(?![\\w-])' % (e, e, '|' + 複 if 複 else '')
    return [(m.start(), m.end(), m.group(2) is not None) for m in re.finditer(pat, 句, re.I)]
