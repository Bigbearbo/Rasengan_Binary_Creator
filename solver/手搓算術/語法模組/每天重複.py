# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
_期 = {'day': 'day', 'week': 'week', 'month': 'month', 'daily': 'day', 'weekly': 'week'}
_頻 = re.compile('(?i)\\b(?:every|each) (?P<期>day|week|month)\\b|\\b(?P<副>daily|weekly)\\b')
_買賣 = re.compile('(?i)\\b(?P<動>buys?|bought|sells?|sold|orders?|ordered|purchases?|purchased|eats?|drinks?|uses?)\\b')
_多久 = re.compile('(?i),? (?:in|for|over|during|within) (?:the |a period of )?(?:(?:next|first|whole|full|entire) )?(?P<n>\\d+|a|an|one)?[ ]?(?:full |whole |straight )?(?P<期>days?|weeks?|months?)\\b')
_件 = re.compile('(?<![\\w$.])(\\d+)(?= [a-z])')

def _拆(題):
    import 題文正規
    if not _頻.search(題) or not re.search('(?i)\\$\\d|\\bdollars?\\b|\\bcents?\\b', 題):
        return None
    句們 = 題文正規.切句(題)
    問 = 句們[-1] if 句們 else ''
    中 = [i for i, s in enumerate(句們[:-1]) if _頻.search(s)]
    久 = list(_多久.finditer(問))
    if '?' not in 問 or len(中) != 1 or len(久) != 1 or _頻.search(問) or (not re.search('(?i)\\bhow much\\b|\\btotal\\b|\\bcost\\b', 問)):
        return None
    i, 句 = (中[0], 句們[中[0]])
    頻 = _頻.search(句)
    每 = _期[(頻['期'] or 頻['副']).lower()]
    期 = 久[0]['期'].lower().rstrip('s')
    n = F(1 if (久[0]['n'] or 'a').lower() in ('a', 'an', 'one') else 久[0]['n'])
    if 期 != 每:
        import 單位換算
        k = 單位換算.倍(期, 每) if 'month' not in (期, 每) else None
        if k is None:
            return None
        n *= F(k)
    餘 = re.sub('\\s+', ' ', 句[:頻.start()].rstrip(' ,') + ' ' + 句[頻.end():].lstrip(' ,')).strip().replace(' .', '.')
    買 = _買賣.search(餘)
    其他 = ' '.join(句們[:i] + 句們[i + 1:-1])
    if n.denominator != 1 or not 買 or re.search('(?i)\\$|\\b(?:dollars?|cents?|each|per|times?|half|percent|days?|weeks?|months?|hours?|except|only|more|fewer|less)\\b|%|/|\\d\\.\\d', 餘) or re.search('(?i)\\b(?:days?|weeks?|months?|mondays?|sundays?|discount|free|off)\\b|%', 其他):
        return None
    尾 = re.sub('(?i)(^ |\\band )an? (?=[a-z])', lambda m: m[1] + '1 ', 餘[買.end():])
    if not _件.search(尾) or len(re.findall('\\d+', 尾)) != len(_件.findall(尾)) or re.search('\\d', 餘[:買.start()]):
        return None
    新 = 餘[:買.end()] + 尾
    新 = 新[0].upper() + 新[1:]
    新問 = 問[:久[0].start()] + 問[久[0].end():]
    return (' '.join(句們[:i] + [新 if 新.endswith('.') else 新 + '.'] + 句們[i + 1:-1] + [新問]), n, 每)

def 拆(題):
    import 描述搬到前面
    return _拆(題) or _拆(描述搬到前面.照題(題))

def _期間字(題):
    import 題文正規
    m = _多久.search((題文正規.切句(題) or [''])[-1]) or _多久.search(題)
    return f"{m['n'] or 'a'} {m['期']}" if m else ''

def 接(題, 解):
    if not (件 := 拆(題)):
        return None
    一次題, n, 每 = 件
    r = 解(一次題)
    if r.get('判') != '答':
        return None
    import 共用線
    值 = F(str(r['答']))
    return 共用線._成(r, 值 * n, '每天重複', f"一{('天' if 每 == 'day' else '週' if 每 == 'week' else '個月')} {值}，問 {_期間字(題)}＝{n} 次，× {n}")

def _自測():
    價, 壞 = ('A milk costs 2 dollars and a bread costs 3 dollars. ', 0)
    for 題, 期 in ((價 + 'Every day Ann buys 1 milk and 1 bread. How much does she spend in a week?', (價 + 'Ann buys 1 milk and 1 bread. How much does she spend?', 7, 'day')), (價 + 'Ann buys 1 milk and 2 breads each day. How much does she spend in 5 days?', (價 + 'Ann buys 1 milk and 2 breads. How much does she spend?', 5, 'day')), ('A pen costs 2 dollars. Every week Ann buys 3 pens. How much does she spend in 4 weeks?', ('A pen costs 2 dollars. Ann buys 3 pens. How much does she spend?', 4, 'week')), ('A pen costs 2 dollars. How much does Ann spend in a week if she buys 3 pens every day?', ('A pen costs 2 dollars. Ann buys 3 pens. How much does Ann spend?', 7, 'day')), (價 + 'Every day Ann buys 1 milk. How much does she spend?', None), (價 + 'Every day Ann buys 1 milk. She does not buy milk on Sundays. How much does she spend in a week?', None), ('Every day Ann spends 5 dollars. How much does she spend in a week?', None), (價 + 'Every week Ann buys 1 milk. How much does she spend in 3 days?', None), (價 + 'Ann buys 1 milk. How much does she spend in a week?', None)):
        if 拆(題) != 期:
            壞 += 1
            print('壞', 題, '→', 拆(題))
    print('每天重複 自測 9 題，壞', 壞)
    return 壞
if __name__ == '__main__':
    raise SystemExit(bool(_自測()))
