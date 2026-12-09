# -*- coding: utf-8 -*-
import re
限定詞 = {'such', 'other', 'different', 'more', 'additional', 'extra', 'new', 'another', 'same', 'total', 'whole', 'entire', 'full', 'separate', 'individual', 'various', 'certain'}
功能詞 = {'to', 'for', 'in', 'on', 'at', 'from', 'with', 'by', 'and', 'or', 'but', 'than', 'as', 'of', 'into', 'onto', 'off', 'out', 'away', 'back', 'up', 'down', 'over', 'each', 'per', 'every', 'a', 'an', 'the', 'is', 'are', 'was', 'were', 'that', 'which', 'who', 'when', 'while', 'after', 'before', 'so', 'because', 'if', 'then', 'now', 'today', 'yesterday', 'tomorrow', 'there', 'here', 'also', 'too', 'only', 'left', 'altogether', 'together', 'apiece', 'already', 'still', 'again', 'later', 'ago', 'last', 'next', 'this', 'these', 'those', 'his', 'her', 'their', 'its', 'he', 'she', 'they', 'it', 'him', 'them', 'times', 'percent', 'am', 'pm', 'not', 'just', 'both', 'all', 'some', 'any', 'no', 'without', 'during', 'until', 'since', 'about', 'around', 'through', 'across', 'within', 'between', 'among', 'against', 'toward', 'towards', 'under', 'above', 'below', 'near', 'behind', 'beside', 'along', 'will', 'can', 'could', 'would', 'should', 'may', 'might', 'must', 'do', 'does', 'did', 'has', 'have', 'had', 'be', 'been', 'being', 'less', 'fewer', 'respectively', 'combined', 'one', 'ones', 'throughout', 'beside', 'besides', 'alongside', 'inside', 'outside', 'underneath', 'afterward', 'afterwards', 'apiece', 'respectively', 'altogether', 'later', 'earlier'}
時間詞 = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year', 'night', 'morning', 'seconds', 'minutes', 'hours', 'days', 'weeks', 'months', 'years', 'nights', 'mornings', 'weekday', 'weekdays', 'decade', 'decades'}
單位詞 = {'pound', 'pounds', 'ounce', 'ounces', 'oz', 'lb', 'lbs', 'kg', 'kilogram', 'kilograms', 'gram', 'grams', 'liter', 'liters', 'litre', 'litres', 'gallon', 'gallons', 'quart', 'quarts', 'pint', 'pints', 'cup', 'cups', 'ml', 'milliliter', 'milliliters', 'foot', 'feet', 'inch', 'inches', 'yard', 'yards', 'meter', 'meters', 'mile', 'miles', 'km', 'kilometer', 'kilometers', 'cm', 'centimeter', 'centimeters', 'mm', 'ton', 'tons', 'acre', 'acres', 'teaspoon', 'teaspoons', 'tablespoon', 'tablespoons', 'bushel', 'bushels', 'degree', 'degrees'}
容器詞 = {'pack', 'packs', 'packet', 'packets', 'package', 'packages', 'box', 'boxes', 'bag', 'bags', 'crate', 'crates', 'case', 'cases', 'carton', 'cartons', 'basket', 'baskets', 'jar', 'jars', 'bottle', 'bottles', 'can', 'cans', 'tray', 'trays', 'set', 'sets', 'bundle', 'bundles', 'bunch', 'bunches', 'row', 'rows', 'stack', 'stacks', 'pile', 'piles', 'batch', 'batches', 'group', 'groups', 'team', 'teams', 'shelf', 'shelves', 'cage', 'cages', 'tank', 'tanks', 'bucket', 'buckets', 'barrel', 'barrels', 'sack', 'sacks', 'container', 'containers', 'tub', 'tubs', 'rack', 'racks', 'deck', 'decks', 'roll', 'rolls', 'ream', 'reams', 'load', 'loads', 'bowl', 'bowls', 'plate', 'plates', 'glass', 'glasses', 'pot', 'pots', 'pan', 'pans', 'dozen', 'pair', 'pairs', 'flock', 'flocks', 'herd', 'herds', 'litter', 'litters', 'tin', 'tins', 'loaf', 'loaves'}
量詞 = {'piece', 'pieces', 'slice', 'slices', 'sheet', 'sheets', 'stick', 'sticks', 'bar', 'bars', 'head', 'heads', 'ear', 'ears', 'kind', 'kinds', 'type', 'types', 'sort', 'sorts', 'copy', 'copies', 'item', 'items', 'unit', 'units'}
形容詞 = {'red', 'blue', 'green', 'yellow', 'pink', 'black', 'white', 'purple', 'orange', 'brown', 'gray', 'grey', 'large', 'small', 'big', 'little', 'medium', 'tiny', 'huge', 'new', 'old', 'young', 'tall', 'short', 'long', 'wide', 'heavy', 'light', 'male', 'female', 'ripe', 'rotten', 'broken', 'good', 'bad', 'full', 'empty', 'whole', 'wooden', 'plastic', 'golden', 'silver', 'striped', 'plain', 'fresh', 'regular', 'special', 'hot', 'cold', 'soft', 'hard', 'sweet', 'sour', 'identical', 'personalized', 'stuffed'}

def _是數(r):
    if r.get('名數'):
        return False
    return bool(re.fullmatch('\\$?\\d[\\d,]*(?:\\.\\d+)?', r['原字']))

def _詞(R, k, n):
    w = R[k]['原字']
    j = k + 1
    while j + 1 < n and R[j]['原字'] in ('-', '&') and re.fullmatch('[A-Za-z]+', R[j + 1]['原字']) and re.fullmatch('[A-Za-z]+', R[j - 1]['原字']):
        w += R[j]['原字'] + R[j + 1]['原字']
        j += 2
    return (w, j)

def _像名(R, k, n, 字):
    低 = 字.lower()
    if not re.fullmatch("[A-Za-z][A-Za-z\\-&'’]*", 字) or 低 in 功能詞:
        return False
    if '-' in 字 or '&' in 字:
        return True
    r = R[k]
    if r['詞性'] in ('n', '形'):
        return True
    if r['詞性'] == '其他':
        return True
    if r['詞性'] == 'v' and (re.search('(?:ed|ing)$', 低) or 低.endswith('s')):
        return True
    return False

def 取(R, j, 專名後接動詞=True):
    n = len(R)
    out = {'終': j, '字': '', '頭': None, '修': [], '型': '一般', '內': '', '限': [], '不明': None}
    k = j
    while k < n and R[k]['原字'].lower() in 限定詞:
        out['限'].append(R[k]['原字'].lower())
        k += 1
    字們 = []
    while k < n:
        字, k2 = _詞(R, k, n)
        低 = 字.lower()
        if _是數(R[k]) or not _像名(R, k, n, 字):
            break
        if re.search("['’]s?$", 字):
            out.update(終=k, 不明=字)
            return out
        if 低 in 時間詞 and 字們:
            break
        if 字[:1].isupper() and '-' not in 字 and (not 字.isupper()) and (not re.fullmatch('[A-Z]{2,}s?|[a-z]*[A-Z][a-zA-Z]*', 字[1:] and 字)) and (k2 < n) and (R[k2]['詞性'] in ('v', '助')):
            break
        if R[k]['詞性'] == 'v' and '-' not in 字:
            後是名 = k2 < n and R[k2]['詞性'] == 'n'
            if not 後是名 and (not (字們 and 低.endswith('s') and (not 低.endswith('ss')) and (k2 >= n or R[k2]['原字'].lower() in 功能詞 or R[k2]['原字'] in ('.', ',', ';', '?', '!')))):
                break
        字們.append(字)
        k = k2
        if 低 in 單位詞 | 時間詞 and (not (k < n and R[k]['詞性'] == 'n' and (R[k]['原字'].lower() not in 時間詞 | 單位詞 | 功能詞 | 形容詞))):
            break
    if not 字們:
        if k < n and re.fullmatch('[A-Za-z][A-Za-z\\-]*', R[k]['原字']) and (R[k]['原字'].lower() not in 功能詞) and (R[k]['詞性'] not in ('v', '助')):
            out['不明'] = R[k]['原字']
        out['終'] = k
        return out
    低們 = [w.lower() for w in 字們]
    if k < n and R[k]['原字'] in ("'", '’') or (k < n and R[k]['原字'].lower() in ("'s", '’s')):
        out.update(終=k, 不明=' '.join(字們) + "'s")
        return out
    if all((w in 形容詞 for w in 低們)):
        out.update(終=k, 修=字們, 字=' '.join(字們))
        return out
    out['頭'], out['修'] = (字們[-1], 字們[:-1])
    頭低 = 低們[-1]
    out['維'] = ''
    if 頭低 in 單位詞 and k < n and (R[k]['原字'].lower() in ('wide', 'tall', 'long', 'high', 'deep', 'thick')):
        out['維'] = R[k]['原字'].lower()
        k += 1
    if 頭低 in 時間詞:
        out['型'] = '時間'
    if k + 1 < n and R[k]['原字'].lower() == 'by' and _是數(R[k + 1]) and (頭低 in 單位詞):
        out['型'] = '尺寸'
    if k + 1 < n and R[k]['原字'].lower() == 'of' and (R[k + 1]['原字'].lower() not in ('the', 'them', 'his', 'her', 'their', 'those', 'these', 'it', 'which', 'a', 'an')) and (not _是數(R[k + 1])):
        內 = []
        m = k + 1
        while m < n and len(內) < 3:
            字, m2 = _詞(R, m, n)
            if _是數(R[m]) or not _像名(R, m, n, 字) or (R[m]['詞性'] == 'v' and (not (m2 < n and R[m2]['詞性'] == 'n'))):
                break
            內.append(字)
            m = m2
        if 內:
            out['內'] = ' '.join(內)
            out['型'] = '單位' if 頭低 in 單位詞 else '容器' if 頭低 in 容器詞 else '量詞' if 頭低 in 量詞 else '一般'
            k = m
    elif k + 1 < n and R[k]['原字'].lower() == 'and' and (R[k + 1]['詞性'] == 'n') and (not _是數(R[k + 1])) and (k + 2 >= n or R[k + 2]['詞性'] == '符號' or R[k + 2]['原字'].lower() in ('in', 'on', 'at', 'for', 'to', 'from')) and (R[k + 1]['原字'].lower() not in 時間詞 | 單位詞):
        out['型'] = '並列'
        out['內'] = R[k + 1]['原字']
        k += 2
    out['終'] = k
    out['字'] = ' '.join(字們) + (' ' + out['維'] if out['維'] else '') + (f" of {out['內']}" if out['型'] in ('容器', '單位', '量詞', '一般') and out['內'] else f" and {out['內']}" if out['型'] == '並列' else '')
    return out
if __name__ == '__main__':
    import sys, os
    sys.path.insert(0, os.environ['語法模組'])
    import 補丁, 詞形通用 as G
    測 = [('12 pink pens', 'pens', ['pink'], '一般'), ('45 boxes of cookies', 'boxes', [], '容器'), ('2 T-shirts', 'T-shirts', [], '一般'), ('23 country CDs', 'CDs', ['country'], '一般'), ('12 cats and dogs', 'cats', [], '並列'), ('30 such postcards', 'postcards', [], '一般'), ('48 inches by 72 inches', 'inches', [], '尺寸'), ('2 pounds of fudge', 'pounds', [], '單位'), ('100 pieces of gum', 'pieces', [], '量詞'), ('9 green', None, ['green'], '一般'), ('84 jellybeans', 'jellybeans', [], '一般'), ('2 wooden toys', 'toys', ['wooden'], '一般'), ('3 stuffed animals', 'animals', ['stuffed'], '一般'), ('21 polar bears', 'bears', ['polar'], '一般'), ('5 one-dollar bills', 'bills', ['one-dollar'], '一般'), ('3 M&Ms', 'M&Ms', [], '一般'), ('7 to his cousin', None, [], '一般'), ('12 to', None, [], '一般'), ('5 feet tall', 'feet', [], '一般'), ('3 miles on Monday', 'miles', [], '一般'), ('6 crates of eggs', 'crates', [], '容器'), ('2 bushels of corn', 'bushels', [], '單位'), ('4 movies on Blu-ray', 'movies', [], '一般'), ('20 red pencils', 'pencils', ['red'], '一般'), ('8 large boxes', 'boxes', ['large'], '一般'), ('3 days', 'days', [], '時間'), ('10 cups of dog food', 'cups', [], '單位'), ('16 pandas', 'pandas', [], '一般'), ('400 new emails in his inbox', 'emails', [], '一般'), ('5 different colors of pens', 'colors', [], '一般'), ('6 more cookies than Tom', 'cookies', [], '一般'), ('15 single layer cake slices', 'slices', ['single', 'layer', 'cake'], '一般'), ('10 pears', 'pears', [], '一般'), ('2 dozen water bottles', 'bottles', ['dozen', 'water'], '一般'), ('3 baskets of ripe apples', 'baskets', [], '容器'), ('7 iPhones', 'iPhones', [], '一般'), ('50 kg bags', 'bags', ['kg'], '一般'), ("1 week's worth of production", None, [], '一般'), ('4 inches wide', 'inches', [], '一般'), ('9 are red', None, [], '一般'), ('4 hats and 3 scarves', 'hats', [], '一般'), ('25 mallard ducks and 10 geese', 'ducks', ['mallard'], '一般')]
    對 = 0
    for 片, 頭, 修, 型 in 測:
        R = G.讀句('He has ' + 片 + '.')
        k = 3
        while k < len(R) and R[k]['原字'].lower() in ('more', 'fewer', 'less'):
            k += 1
        r = 取(R, k)
        ok = r['頭'] == 頭 and r['修'] == 修 and (r['型'] == 型)
        對 += ok
        if not ok:
            print('✗', 片, '→', r['頭'], r['修'], r['型'], r['內'], '｜預期', 頭, 修, 型)
    print(對, '/', len(測))
