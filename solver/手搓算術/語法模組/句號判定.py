# -*- coding: utf-8 -*-
import re
不結尾縮寫 = {'mr', 'mrs', 'ms', 'dr', 'st', 'prof', 'rs', 'no', 'jr', 'sr', 'vs', 'mt', 'ft.', 'approx', 'fig', 'inc', 'co', 'ltd'}
不結尾縮寫.discard('ft.')
可結尾縮寫 = {'km', 'cm', 'mm', 'kg', 'g', 'oz', 'lb', 'lbs', 'ft', 'hr', 'hrs', 'min', 'mins', 'sec', 'secs', 'etc', 'a.m', 'p.m', 'p.a', 'in', 'yd', 'yds', 'mi', 'qt', 'gal'}
_句首樣 = re.compile('[A-Z0-9$\\"“”\'(]')
句首詞 = {'what', 'how', 'find', 'calculate', 'determine', 'if', 'when', 'which', 'who', 'whom', 'whose', 'why', 'where', 'compute', 'express', 'give', 'estimate', 'is', 'are', 'does', 'do', 'can', 'will', 'then', 'after', 'so', 'therefore', 'he', 'she', 'they', 'it', 'i', 'we', 'you', 'there', 'the', 'his', 'her', 'their', 'its', 'this', 'these', 'each', 'every'}
_句首代詞 = {w.capitalize() for w in 句首詞} | {'An'}
_收尾符 = '”"\')]’'

def _前詞(q, i):
    j = i
    while j > 0 and (q[j - 1].isalnum() or q[j - 1] == '.'):
        j -= 1
    return (q[j:i].lower(), q[j:i])

def 是句號(q, i, 全小寫=None):
    if q[i] != '.':
        return False
    if 全小寫 is None:
        全小寫 = not re.search('(?:^|[.?!]\\s+)[A-Z]', q)
    後 = q[i + 1:]
    while 後[:1] and 後[:1] in _收尾符:
        後 = 後[1:]
    if not 後.strip():
        return True
    if not 後[:1].isspace():
        詞0, _ = _前詞(q, i)
        if re.match('[A-Z][a-z]', 後) and i > 0 and q[i - 1].isalnum() and (詞0.split('.')[-1] not in 不結尾縮寫) and (not re.search('\\.', 詞0)):
            return True
        return False
    if i > 0 and q[i - 1].isspace():
        return True
    下 = 後.lstrip()[:1]
    詞, 原詞 = _前詞(q, i)
    下詞 = re.match('[A-Za-z]*', 後.lstrip()).group(0)
    if 詞 in 不結尾縮寫:
        return False
    if len(原詞) == 1 and 原詞.isupper():
        return 下詞 in _句首代詞
    if 詞 == 'in' and (not re.search('\\d\\s*in$', q[:i])):
        詞 = 'in（介系詞）'
    if _句首樣.match(下):
        return True
    if 全小寫 and 下.islower() and (詞 not in 可結尾縮寫):
        return True
    m = re.match('([a-z]+)\\b', 後.lstrip())
    if m and m.group(1) in 句首詞:
        return True
    return False

def 切句(q):
    q = re.sub('\\s+', ' ', q).strip()
    全小寫 = not re.search('(?:^|[.?!]\\s+)[A-Z]', q)
    句們, 起 = ([], 0)
    for i, ch in enumerate(q):
        if ch in '?!' and (i + 1 == len(q) or q[i + 1].isspace()):
            斷 = True
        elif ch == '.':
            斷 = False if q[起:i].strip().isdigit() else 是句號(q, i, 全小寫)
        else:
            斷 = False
        if 斷:
            while i + 1 < len(q) and q[i + 1] in _收尾符:
                i += 1
            s = q[起:i + 1].strip()
            if s and s != '.':
                句們.append(s)
            起 = i + 1
    尾 = q[起:].strip()
    if 尾:
        句們.append(尾)
    return 句們
_自測 = [('The cost is Rs. 5324 after 3 years. What was the principal?', ['The cost is Rs. 5324 after 3 years.', 'What was the principal?']), ('a small company reduced its faculty by approximately 20 percent to 195 employees . what was the original number of faculty members ?', ['a small company reduced its faculty by approximately 20 percent to 195 employees .', 'what was the original number of faculty members ?']), ('She has 5 friends.If each gets 2 books, how many?', ['She has 5 friends.', 'If each gets 2 books, how many?']), ('He said "I have 5 apples." Then he left.', ['He said "I have 5 apples."', 'Then he left.']), ('John went to Walmart. he bought 5 apples. how many left?', ['John went to Walmart.', 'he bought 5 apples.', 'how many left?']), ('he put 5 apples in. then he ate 2.', ['he put 5 apples in.', 'then he ate 2.']), ('The rope is 12 in. long and 3 ft wide. What is the area?', ['The rope is 12 in. long and 3 ft wide.', 'What is the area?']), ('She lives in the U. S. A. He lives in Canada.', ['She lives in the U. S. A.', 'He lives in Canada.']), ('1. Buy 3 apples. 2. Buy 4 pears.', ['1. Buy 3 apples.', '2. Buy 4 pears.']), ('There are 12 apples. 5 are red. How many are green?', ['There are 12 apples.', '5 are red.', 'How many are green?']), ('The rate is 10% p.a. for 3 years and the amount is Rs. 5,324. what is the principal?', ['The rate is 10% p.a. for 3 years and the amount is Rs. 5,324.', 'what is the principal?']), ('Mr. Lee has 3.5 kg of rice. He eats 0.5 kg. How much is left?', ['Mr. Lee has 3.5 kg of rice.', 'He eats 0.5 kg.', 'How much is left?']), ('He ran 5 km. Then he rested.', ['He ran 5 km.', 'Then he rested.']), ('It earns 10% p.a. for 3 years. Find the interest.', ['It earns 10% p.a. for 3 years.', 'Find the interest.']), ('J. K. Rowling wrote 7 books. Each has 300 pages.', ['J. K. Rowling wrote 7 books.', 'Each has 300 pages.']), ('Dr. Smith sees 12 patients a day. How many in 5 days?', ['Dr. Smith sees 12 patients a day.', 'How many in 5 days?']), ('The store opens at 9 a.m. and closes at 5 p.m. How long is it open?', ['The store opens at 9 a.m. and closes at 5 p.m.', 'How long is it open?']), ('There are 12 apples. 5 are red. How many are green?', ['There are 12 apples.', '5 are red.', 'How many are green?'])]
if __name__ == '__main__':
    壞 = 0
    for q, 期 in _自測:
        得 = 切句(q)
        if 得 != 期:
            壞 += 1
            print('✗', q, '\n   得', 得, '\n   期', 期)
    print(f'自測 {len(_自測) - 壞}/{len(_自測)}')
