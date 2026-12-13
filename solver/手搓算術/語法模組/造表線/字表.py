# -*- coding: utf-8 -*-
import re
進 = 'added add adds received receives receive got gets delivered arrived arrive arrives rose gained bought buys found finds collected collects\nbrought brings restocked gathered made makes baked bakes earned earns won wins printed picked harvested'.split()
出 = 'served serves serve removed removes remove lent lends used uses use sold sells lost loses mailed mails donated donates ate eats spent spends broke\ndiscarded recycled returned'.split()
出.remove('returned')
起 = 'had has have held holds hold contained contains contain were was are is showed shows reads read counted there began started starts begins'.split()
終 = 'remained remain remains left stayed stay final now still end ended finally'.split()
虛 = 'the a an and then of in on at by to from into out with for that this those these them it its his her their he she they\nanother more later first next also so after before when while during all just total him number count inventory record log tally\nmorning afternoon evening night noon day week monday tuesday wednesday thursday friday saturday sunday today yesterday\nopening closing start beginning how many what was is are were did does do will be been there some up down back away\none two both other others once again'.split()
片語 = {('put', 'in'): '進', ('puts', 'in'): '進', ('came', 'in'): '進', ('went', 'up'): '進', ('were', 'added'): '進', ('was', 'added'): '進', ('took', 'out'): '出', ('taken', 'out'): '出', ('takes', 'out'): '出', ('went', 'down'): '出', ('handed', 'out'): '出', ('hands', 'out'): '出', ('gave', 'away'): '出', ('gives', 'away'): '出', ('given', 'away'): '出', ('taken', 'away'): '出', ('took', 'away'): '出', ('threw', 'away'): '出', ('checked', 'out'): '出', ('sent', 'out'): '出', ('lent', 'out'): '出', ('used', 'up'): '出', ('set', 'aside'): None}
擋 = set('than as if unless except without not no never neither nor either or only twice thrice double triple half third quarter times each every per equally average rest remaining remainder altogether together combined total'.split())
擋 -= {'total'}
分離 = {'took': {'out': '出', 'away': '出'}, 'takes': {'out': '出', 'away': '出'}, 'taken': {'out': '出', 'away': '出'}, 'put': {'in': '進', 'into': '進', 'back': '進'}, 'puts': {'in': '進', 'into': '進', 'back': '進'}, 'brought': {'in': '進'}, 'brings': {'in': '進'}, 'handed': {'out': '出'}, 'hands': {'out': '出'}, 'sent': {'out': '出', 'away': '出'}}
兩頭 = set('moved moves move pours poured pour transferred transfers carried carries shifted shifts took takes put puts brought brings returned returns'.split())
給 = set('gave gives give handed hands sent sends lent lends'.split())
_名詞前 = set('the a an of in on at by to from into with for his her their its this that those these another some all each every near under beside inside'.split())
得 = set('received receives receive got gets bought buys found finds collected collects gathered made makes baked bakes earned earns won wins picked harvested'.split())
活動 = {'see', 'count', 'spot', 'notice', 'visit', 'meet', 'send', 'eat', 'drink', 'read', 'walk', 'run', 'drive', 'swim', 'jog', 'hike', 'bike', 'ride', 'type', 'write', 'print', 'watch', 'study', 'sleep', 'practice', 'use', 'chew', 'score', 'travel', 'climb', 'play', 'cycle', 'fly', 'sail', 'row', 'paint', 'knit', 'sew', 'consume', 'burn', 'listen', 'skate', 'dance', 'lift', 'throw', 'kick', 'shoot', 'solve', 'answer', 'complete', 'finish', 'cover'}
買 = {'buy', 'purchase', 'order', 'pay', 'spend', 'rent'}
做久 = {'spend', 'work', 'sleep', 'jog', 'run', 'walk', 'study', 'practice', 'play', 'read', 'drive', 'wait', 'swim', 'ride', 'hike', 'cook', 'exercise', 'train', 'watch', 'nap', 'rest', 'dance', 'bike', 'travel', 'paint', 'clean', 'talk', 'sing', 'write', 'draw', 'skate', 'ski', 'row', 'climb', 'fly', 'sail', 'stay', 'last', 'volunteer', 'babysit', 'garden', 'meditate', 'stretch', 'rehearse', 'cycle'}

def _原形(w):
    try:
        import 英文讀解 as ER
        return ER._lem(w)
    except Exception:
        return w
_進原, _出原 = (None, None)

def 向(v):
    global _進原, _出原
    if _進原 is None:
        _進原 = set(進) | {_原形(w) for w in 進}
        _出原 = set(出) | {_原形(w) for w in 出}
    L = _原形(v)
    if (v in _進原 or L in _進原) and (not (v in _出原 or L in _出原)):
        return '+'
    if (v in _出原 or L in _出原) and (not (v in _進原 or L in _進原)):
        return '-'
    return None

def 節(名):
    try:
        import 概念詞 as _G
        return [d['詞'] for d in _G._表() if d.get('細類') == 名]
    except Exception:
        return []

def _形(原形們):
    out = set()
    try:
        import 概念詞 as _G
        for w in 原形們:
            out |= set(_G.詞形(w))
    except Exception:
        pass
    return out | set(原形們)
活動 = set(節('識字·活動')) or 活動
買 = set(節('識字·買')) or 買
做久 = set(節('識字·做久')) or 做久
兩頭 = set(兩頭) | _形(節('識字·兩頭'))
給 = set(給) | _形(節('識字·給'))
擋 = set(擋) | set(節('識字·擋'))
未來助動 = 節('識字·未來') or ['will']
歸還詞 = 節('識字·歸還詞') or ['back', 'returned', 'return', 'returns']
受詞代名詞 = 節('識字·受詞代名詞') or ['him', 'them', 'her']

def 平分副詞rx():
    try:
        import 概念詞 as _G
        L = sorted(set(_G.說法('識字·平分副詞')), key=len, reverse=True)
        return '(?:' + '|'.join((re.escape(w) for w in L)) + ')' if L else None
    except Exception:
        return None

def 平分動詞rx():
    try:
        import 概念詞 as _G
        原 = set(_G.說法('識字·平分動詞'))
        形 = set()
        for w in 原:
            頭, _, 尾 = w.partition(' ')
            for f in _形([頭]):
                if not f.endswith('ing'):
                    形.add(f + (' ' + 尾 if 尾 else ''))
        return '(?:' + '|'.join((re.escape(w) for w in sorted(形, key=len, reverse=True))) + ')' if 形 else None
    except Exception:
        return None

def 節rx(名):
    L = sorted(set(節(名)), key=len, reverse=True)
    return '(?:' + '|'.join((re.escape(w) for w in L)) + ')' if L else None

def 動詞rx(名):
    try:
        形 = set()
        for w in set(節(名)):
            頭, _, 尾 = w.partition(' ')
            for f in _形([頭]):
                if not f.endswith('ing'):
                    形.add(f + (' ' + 尾 if 尾 else ''))
        return '(?:' + '|'.join((re.escape(w).replace('\\ ', ' ') for w in sorted(形, key=len, reverse=True))) + ')' if 形 else None
    except Exception:
        return None
