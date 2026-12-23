# -*- coding: utf-8 -*-
import re
_分 = '(?:\\d+(?:\\.\\d+)?(?:%| percent)|\\d+/\\d+|[Hh]alf|(?:[Oo]ne|[Tt]wo|[Tt]hree|[Ff]our) (?:half|thirds?|fourths?|quarters?|fifths?|sixths?|eighths?|tenths?)|(?:[Aa] )(?:third|quarter|fourth|fifth))'
_成員 = {'member', 'one', 'player', 'participant', 'person', 'winner', 'volunteer'}
_虛 = {'the', 'a', 'an', 'of', 'in', 'on', 'at', 'to', 'is', 'are', 'was', 'were', 'and', 'for', 'from', 'those', 'these', 'them', 'that', 'with', 'by'}

def _幹(w):
    import 詞形
    return 'person' if w.lower() == 'people' else 詞形.幹(w.lower()) or w.lower()

def _實(s):
    return {_幹(w) for w in re.findall('[A-Za-z]+', s) if w.lower() not in _虛}

def 照題(題: str):
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 3 or not 句們[-1].endswith('?') or (not re.search(_分, ' '.join(句們[1:-1]))):
        return (題, False)
    m = re.match("^(?:There (?:are|were) |[A-Z][A-Za-z' ]*? (?:has|had|have) )(\\d[\\d,]*) ([a-z]+s|people|children|men|women)\\b[^\\d]*$", 句們[0])
    if not m:
        return (題, False)
    群, 群幹 = (m[2], _幹(m[2]))
    件們 = [x for s in 句們[1:-1] for x in re.split(f',? (?:and|but) (?={_分} (?:of|[a-z]+))|; (?={_分})', s.rstrip('.! '))]
    出, 上謂, 動 = ([], None, False)
    for x in 件們:
        m = re.match(f'^(?:Then,? |Of (?:them|these|those|the [a-z ]+), )?(?P<f>{_分}) (?P<餘>.+)$', x)
        if not m:
            return (題, False)
        f, 餘 = (m['f'], m['餘'])
        k = re.match(f'^of (?P<np>(?P<冠>the|those|these|its|his|her|their) (?P<修>(?:[a-z-]+ ){{0,4}}?)(?P<頭>[a-z]+)(?P<後> (?:in|on|from|at|of) (?:the|that|this) (?:[a-z]+ ){{0,2}}?[a-z]+)?) (?P<謂>(?:(?:also|are|were|is|was|do|have|can) )?[a-z]+\\b.*)$', 餘)
        候 = None
        if k:
            for 頭 in re.finditer('[a-z]+', 餘):
                if 頭.start() and _幹(頭[0]) in _成員 | {群幹}:
                    np, 謂 = (餘[3:頭.end()], 餘[頭.end():].strip())
                    if 上謂 and (後 := re.match('((?:in|on|from|at|of) (?:the|that|this) (?:[a-z]+ ){0,2}?([a-z]+)) (?=[a-z]+)', 謂)) and (_幹(後[2]) in _實(上謂)):
                        np, 謂 = (np + ' ' + 後[1], 謂[後.end():])
                    候 = (np, 謂)
                    break
            if not 候 or not 候[1]:
                return (題, False)
        if 餘.startswith(('of them ', 'of these ', 'of those ')) and (not 候):
            f餘 = re.sub('^of (?:them|these|those) ', '', 餘)
            出.append(f'{f} of them {f餘}')
            上謂 = f餘
            continue
        if not k:
            if re.match('of\\b', 餘) or 上謂 is not None:
                return (題, False)
            出.append(f'{f} of the {群} {餘}')
            上謂 = 餘
            continue
        np, 謂 = 候
        多 = _實(np) - {群幹} - _成員
        if 上謂 is None:
            if 多 or _幹(np.split()[-1]) != 群幹:
                return (題, False)
            出.append(f'{f} of {np} {謂}')
        elif 多 and 多 <= _實(上謂) or (not 多 and np.split()[0] in ('those', 'these')) or (not 多 and _幹(np.split()[-1]) in _成員):
            出.append(f'{f} of them {謂}')
            動 = True
        else:
            return (題, False)
        上謂 = 謂
    問 = 句們[-1]
    if len(出) < 2:
        return (題, False)
    m = re.match('^(?P<頭>How many )(?:of (?:the|those|these) )?(?P<np>(?:[a-z-]+ ){0,3}?[a-z]+) (?P<謂>(?:(?:are|were|do|can) )?[a-z]+\\b.*)\\?$', 問)
    if not m:
        return (題, False)
    全實 = set().union(*[_實(x) for x in 出[:-1]])
    for h in re.finditer('[a-z]+', 問[9:]):
        if _幹(h[0]) in _成員 | {群幹}:
            np, 謂 = (問[9:9 + h.end()], 問[9 + h.end():-1].strip())
            break
    else:
        return (題, False)
    if _實(np) - 全實 - _成員 - {群幹}:
        return (題, False)
    謂新 = re.sub(' (?:in|of|from|at) (?:the|that|this) (?:[a-z]+ ){0,2}?([a-z]+)$', lambda k: '' if _幹(k[1]) in 全實 and _幹(k[1]) not in _實(出[-1]) else k[0], 謂)
    if 謂新 != 謂 or np != 群:
        動 = True
    if not 動 or not _實(謂新) & _實(出[-1].split(' of them ')[-1]):
        return (題, False)
    return (' '.join([句們[0], *[x.rstrip('.') + '.' for x in 出], f'How many {群} {謂新}?']), True)
自測例 = [('A school has 17000 students. 10% join the music club, and 50% of those music club members play the piano. How many students play the piano in the club?', 'A school has 17000 students. 10% of the students join the music club. 50% of them play the piano. How many students play the piano?'), ('A school has 200 students. 10% of the students join the club. Half of the club members play chess. How many club members play chess?', 'A school has 200 students. 10% of the students join the club. Half of them play chess. How many students play chess?'), ('There are 200 workers. 1/4 of the workers ride bikes. 20% of the workers on the bikes wear helmets. How many workers wear helmets?', 'There are 200 workers. 1/4 of the workers ride bikes. 20% of them wear helmets. How many workers wear helmets?'), ('A library has 216 books. One third are science books and one fourth are history books. How many books are science books?', None), ('A school has 200 students. 10% of the students join the club. 50% of the students walk home. How many students walk home?', None), ('A school has 200 students. 10% of the students join the club. 50% of the club members play chess. How many students join the club?', None)]
if __name__ == '__main__':
    壞 = [(q, 照題(q)[0]) for q, 期 in 自測例 if 照題(q)[0] != (期 or q)]
    print(f'指回那群 {len(自測例) - len(壞)}/{len(自測例)}', *壞, sep='\n  ')
    raise SystemExit(1 if 壞 else 0)
