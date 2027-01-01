# -*- coding: utf-8 -*-
from fractions import Fraction as F

def _長(x) -> F:
    from 事實_做量 import 單位長時
    類, 倍 = 單位長時(x[0])
    return F(str(x[1])) * 倍 if 類 == '長' else None

def _寫(基本) -> str:
    from 事實_做量 import 單位長時
    return str(基本 / 單位長時('meters')[1])

def _沒長度(字: str) -> bool:
    import 文法部件
    from 基本.查 import 字的用處
    return '沒有長度' in 字的用處(字) or '人' in 文法部件.型別(字)

def 照題(題: str) -> str:
    import re
    from 基本.查 import 字式
    if not re.search('\\btrain\\b', 題):
        return 題
    全 = '(?:completely|entirely|fully)'
    題 = re.sub(f"\\b{全} (?={字式('通過')}\\b)", '', 題)
    題 = re.sub(f'\\b(go|goes|went) {全} past\\b', '\\1 past', 題)
    題 = re.sub('\\b(run|runs|ran|go|goes|went|move|moves|moved|rush|rushes|rushed|speed|speeds|sped|travel|travels|traveled) past (?=(?:an?|the) )', lambda m: ('passed' if m[1].endswith(('ed', 'ent', 'ran')) or m[1] == 'sped' else 'passes' if m[1].endswith('s') else 'pass') + ' ', 題)
    題 = re.sub('\\b(An?|The) ((?:[a-z]+ )?train) (?:that is |which is )?(?:moving|traveling|travelling|running|going) at (\\d[\\d.]* [a-z]+ per [a-z]+),? (?=[a-z]+(?:es|ed)\\b)', '\\1 \\2 travels at \\3. It ', 題)
    題 = re.sub("\\b(?:How long is the train in ([a-z]+)|What is the length of the train in ([a-z]+)|What is the train's length in ([a-z]+))\\?", lambda m: f'How many {m[1] or m[2] or m[3]} long is the train?', 題)
    題 = re.sub(',? (?:standing |that is |which is )?(?:beside|by|near|next to|along|alongside) the (?:railroad |railway |train )?(?:tracks?|rails|railway|railroad|line)(?=[ .,?])', '', 題)
    題 = re.sub('\\b(how many [a-z]+ (?:does|did|will|would) it take|how long (?:does|did|will|would) it take) (?:for )?the (?:entire |whole )?(?:[a-z]+ )?train to ', '\\1 to ', 題, flags=re.I)
    題 = re.sub(f'\\bto pass (?:{全} )?through ', 'to cross ', 題)
    if (橋 := re.search(' (?:(?:It|The train) (?:crosses|must cross|needs to cross|will cross|enters|approaches) an? (?P<甲>\\d[\\d.]*)[- ](?P<單>[a-z]+?)(?:-long)? (?P<物>[a-z ]*(?:bridge|tunnel|platform))|(?:An?|The) (?P<物二>[a-z ]*(?:bridge|tunnel|platform)) is (?P<乙>\\d[\\d.]*) (?P<單二>[a-z]+) long)\\.(?= )', 題)):
        物, 數, 單 = (橋['物'] or 橋['物二'], 橋['甲'] or 橋['乙'], 橋['單'] or {'feet': 'foot'}.get(橋['單二'], (橋['單二'] or '').rstrip('s')))
        後 = re.sub(f'\\bto cross (?:the|this|that) (?:{物}|{物.split()[-1]})(?=\\?| )', f'to cross a {數}-{單} {物}', 題[橋.end():])
        題 = 題[:橋.start()] + 後 if 後 != 題[橋.end():] else 題
    題 = re.sub('\\btakes (\\d[\\d.]* [a-z]+) to (?:pass|go past) ((?:an?|the) [a-z ]+?)(?=[.,])', 'passes \\2 in \\1', 題)
    if 車長不是路(題) and re.search('(?i)\\b(?:how many (?:seconds|minutes)|how long (?:does|will|would|did) it take)\\b[^?]*\\?\\s*$', 題) and re.search('\\bcross(?:es|ed)? (?:an?|the) (?:[a-z]+ ){0,2}(?:bridge|tunnel|platform|viaduct)\\b', 題) and (len(re.findall('\\b\\d[\\d.,]*[- ](?:meters?|feet|foot|yards?|kilometers?|miles?|m|km|ft)\\b(?! (?:per|an?) |/)', 題)) == 1):
        from 事實種類 import 分不清, 題目沒說
        raise 分不清(題目沒說('整列過橋要走車長加橋長，橋多長沒說'))
    return 題

def 車多長(要, 事們: list, 看):
    from 基本.查 import 字的用處
    from 事實_做量 import 單位長時
    if 要[0] != '尺寸' or 要[4] != '長' or 要[3] not in 看.提過 or (看.叫(要[3]).lower().split()[-1] != 'train'):
        return None
    快 = [f for f in 事們 if f[0] == '做率' and f[3] == 要[3] and (單位長時(f[5])[0] == '長') and (單位長時(f[6])[0] == '時')]
    過 = [f for f in 事們 if f[0] == '做量' and f[3] == 要[3] and ('通過' in 字的用處(看.原形(str(f[4]))))]
    久 = [f for f in 過 if 單位長時(f[5])[0] == '時']
    if len(快) != 1 or len(久) != 1 or (not any((_沒長度(w.lower().split()[-1]) for f in 過 for w in [*(x[1:] for x in 看.角色(f).split('·') if x[:1] == '事' and x[1:]), *(w for 格, _, w in 看.文們(f) if 格 == '依')]))):
        return None
    單 = 要[5] if 要[5] != '沒寫' else 快[0][5]
    return F(str(快[0][7])) * 單位長時(快[0][5])[1] / 單位長時(快[0][6])[1] * F(str(久[0][6])) * 單位長時(久[0][5])[1] / 單位長時(單)[1]

def 車長不是路(題: str) -> bool:
    import re
    from 基本.查 import 字式, 字的用處
    if any(('沒有長度' in 字的用處(w) for w in re.findall('[a-z]+', 題))):
        return False
    return bool(re.search('\\b\\d[\\d.]*[- ][a-z]+(?:-long)? (?:[a-z]+ )?train\\b|\\btrain (?:that |which )?(?:is |measures )?\\d[\\d.]* [a-z]+ long\\b', 題) and re.search(f"\\b{字式('通過')}\\b", 題))

def _缺長度(長們, 事們, 要, 看):
    import 螺旋語 as 語
    from 基本.查 import 字的用處
    from 事實_做量 import 單位長時
    from 事實種類 import 分不清, 題目沒說
    if len(長們) != 1 or 要[0] != '做量' or 單位長時(要[5])[0] != '時':
        return
    車 = 要[3]
    if 看.叫(車).lower().split()[-1:] != ['train']:
        return
    路 = [f for f in 事們 if f[0] in ('做率', '做量') and f[3] == 車 and (單位長時(f[5])[0] == '長')]
    if not 路 or any((f[0] == '做量' for f in 路)):
        return
    物 = next(iter(長們))
    句號 = {f[1].split('.')[0][1:] for f in 事們 if f in 路 or (f[0] == '尺寸' and f[3] == 物)}
    字們 = [看.原形(w.strip('.,?')) for 拆 in 語.取欄(看.帳.行們, '拆') if 拆['號'] in 句號 for w in 拆['原句'].lower().split()]
    if any(('沒有長度' in 字的用處(w) for w in 字們)):
        return
    if any(('通過' in 字的用處(w) for w in [*字們, 看.原形(str(要[4]))])):
        raise 分不清(題目沒說('整列通過，缺了車長' if 物 != 車 else '整列通過，缺了要過的那段長度'))

def 補路(事們: list, 要, 看) -> list:
    import 詞形
    from 基本.查 import 字的用處
    from 事實_做量 import 單位長時
    長們 = {f[3]: (f[5], f[6]) for f in 事們 if f[0] == '尺寸' and f[4] == '長' and str(f[6]).replace('.', '', 1).isdigit()}
    _缺長度(長們, 事們, 要, 看)
    車們 = {f[3] for f in 事們 if f[0] in ('做量', '做率') and f[3] in 長們}
    if len(車們) != 1:
        return 事們
    車 = next(iter(車們))
    自己 = _長(長們[車])

    def 過什麼(f) -> tuple:
        if '通過' not in 字的用處(看.原形(str(f[4]))):
            return ('', None)
        名 = next((x[1:].lower() for x in 看.角色(f).split('·') if x[:1] == '事'), '') or next((w.lower() for 格, _, w in reversed(看.文們(f)) if 格 == '依' and 單位長時(w)[0] not in ('長', '時') and (看.原形(w) != 看.原形(str(f[4]))) and w.replace(' ', '').isalpha() and (len(w) > 1)), '')
        中 = [k for k in 長們 if k != 車 and 詞形.幹(看.叫(k).lower().split()[-1]) == 詞形.幹(名.split()[-1])] if 名 else []
        return (名, _長(長們[中[0]]) if len(中) == 1 else F(0) if 名 and _沒長度(名.split()[-1]) else None)
    沒長 = lambda f: f[0] == '做量' and f[3] == 車 and (str(f[6]) == '1') and ('通過' in 字的用處(看.原形(str(f[4])))) and _沒長度(str(f[5]).split('·')[-1])
    出, 用了 = ([], False)
    for f in 事們:
        if 沒長(f):
            continue
        出.append(f)
        if f[0] == '做量' and f[3] == 車 and (單位長時(f[5])[0] == '時') and (not any((g[0] == '做量' and g[3] == 車 and (g[1].split('.')[0] == f[1].split('.')[0]) and (單位長時(g[5])[0] == '長') for g in 事們))):
            名, 多長 = 過什麼(f)
            if 多長 is not None:
                新 = ['做量', f[1] + '路', f[2], 車, f[4], 'meters', _寫(自己 + 多長)]
                看.抄來源(f, 新, 看.角色(f).split('·')[0])
                出.append(新)
                用了 = True
    if 單位長時(str(要[5]))[0] == '時' and (not 過什麼(要)[0]) and any((f[0] == '做量' and 單位長時(f[5])[0] == '長' for f in 看.同問)):
        用了 = True
    if getattr(看, '整列加過', False):
        用了, 同問 = (True, [])
    else:
        同問 = 看.同問
    for f in 同問:
        if f[0] == '做量' and 單位長時(f[5])[0] == '長' and str(f[6]).replace('.', '', 1).isdigit() and 過什麼(f)[0]:
            f[5:7] = ['meters', _寫(自己 + _長((f[5], f[6])))]
            看.整列加過 = 用了 = True
        elif f[0] == '做量' and 過什麼(要)[1] is not None and _沒長度(str(f[5]).split('·')[-1]):
            f[5:7] = ['meters', _寫(自己)]
            看.整列加過 = 用了 = True
    return [f for f in 出 if not (f[0] == '尺寸' and f[4] == '長')] if 用了 else 事們
