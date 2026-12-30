# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 買賣對得上
from 基本.查 import 用處的字
_時段 = 用處的字('一天裡的時段') - {'noon'}
_不記 = re.compile("(?i)%|\\b(?:unit cost|cost price|selling price|at a (?:loss|profit|gain)|percent|half|halved|all but|twice|doubl\\w*|tripl\\w*|times as|discount\\w*|mix(?:ed|ture)|measures?|length|width|perimeter|area|long|wide|under|over \\d+ dollars|coupon|(?<!paying )off|free|unpaid|sale|more|less|fewer|cheaper|average|split|share[sd]?|instead|except|unless|not|n't|never|another|other|second|return(?:s|ed)?|lost|increased?|decreased?|rose|risen|reduced|raised?|tip|interest|first|additional|borrow\\w*|owes?|if (?:he|she|they|it) had|would have)\\b")
_每後 = re.compile('(?i)^\\s*(?:dollars?|cents?)?,?\\s*(?:(?:per|an?|for (?:each|every|an?|one|1)|each|every|1) (?!and\\b|or\\b|for\\b|to\\b|at\\b|in\\b|on\\b|from\\b)(?P<單>[a-z]+)|each|apiece)\\b')
_找回 = re.compile('(?i)^\\$? ?[\\d.]*\\s*(?:dollars?)?\\s*(?:in|of|worth of|as)? ?change\\b|^\\$? ?[\\d.]*\\s*(?:dollars?)? back\\b')
_進場 = re.compile('(?i)^\\s*(?:dollars?)?\\s*(?:just )?to (?:even )?(?:enter|get in|join|start|set up|get into|rent)\\b')
_手上的 = re.compile('(?i)\\b(?:pa(?:ys?|id) (?:[a-z]+ ){0,3}with|gives? the|gave the|gives? (?:him|her|them)|hands?|handed|has|had|have|starts? with|started with|from|using)\\b[^$\\d]*$')
_全付 = re.compile('(?i)\\b(?:in total|in all|altogether|a total of|total (?:bill|cost|price))\\b')
_現在的 = re.compile('(?i)^[^$\\d]*\\b(?:has|have|there (?:is|are))\\b.*\\d.*\\bnow\\b|\\bnow (?:has|have)\\b')
_值多少 = re.compile('(?i)\\bworth (?!of\\b)')
_問哪幾樣 = re.compile('(?i)\\b(?:on|for|from) ((?:(?:the|his|her|their|its) )*[a-z]+(?: (?!and\\b)[a-z]+)?(?:(?:,? and |, )(?:(?:the|his|her|their|its) )*[a-z]+(?: (?!and\\b)[a-z]+)?)*)\\?$')
_沒找 = re.compile('(?i)\\b(?:no change|exact(?:ly)? (?:change|amount))\\b')
_接著說 = re.compile('(?i)^\\$? ?[\\d.]*\\s*(?:dollars?|cents?)?\\s*(?:for|on|from|buying)\\b')
_分開說 = re.compile('(?i)(?:, and |, | and )(?=(?:the |an? |each |one |1 )?(?:[a-z-]+ ){1,4}(?:costs?|is|are|was|were) \\$? ?\\d)')
_一定有的 = re.compile('\\b(?:tax|fee|tip|shipping|delivery|deposit)$')
_沒說幾個 = re.compile('(?i)\\b(?:some|several|a few|a number of) (?:[a-z]+ ){0,2}$')
_可是 = re.compile('(?i)\\bbut\\b')
_每一 = re.compile('(?i)\\beach\\b')
_那個 = re.compile('(?i)\\bthe (?:[a-z]+ )?$')
_那裡有 = re.compile('(?i)^there (?:are|were|will be) ')
_全都 = re.compile('(?i)\\b(?:all|rest|both|them|same)\\b')
_標價句 = re.compile('(?i)^(?:the |an? |each )?(?:[a-z-]+ ){1,4}(?:is|are|costs?) \\$? ?\\d')
_做一次 = re.compile('(?i)^\\$? ?[\\d.]*(?:dollars?)? for (?:[a-z]+ing )?an? |^\\$? ?[\\d.]*(?:dollars?)? from [a-z]+ing an? ')
_錢字 = re.compile('^\\$ ?[\\d.]+')
_那些 = re.compile('(?i)\\b(?:the|those|these) \\d ')
_問利 = re.compile('(?i)\\bprofit\\b|\\bafter (?:paying|covering|subtracting|taking out)\\b')
_問剩 = re.compile('(?i)\\b(?:change|left|remain\\w*)\\b|\\bhave (?:now|still)\\b|\\bstill have\\b|\\bhave after\\b')
_問總 = re.compile('(?i)\\b(?:spen[dt]|pa(?:y|id)|costs?|bill|total|earn(?:ed)?|ma[dk]e|owe|charged?|collect(?:ed)?|raised?|amount|fare|take in)\\b')
_價句 = {'cost', 'be', 'charge', 'sell', 'price', 'rent', 'earn', 'make', 'get'}
_論人 = re.compile('(?i)(?:\\$ ?[\\d.]+|\\b[\\d.]+ dollars?) (?:for|per) (?:each |an? |one )?([a-z-]+)\\b')
_裡面有錢 = re.compile('(?i)\\b[a-z]+ with \\$? ?[\\d.]+(?: dollars?)?(?: (?:in|inside)(?: it)?)? (?:costs?|is|are|was|were)\\b')
_合起來 = re.compile('(?i)^(?:the |an? |his |her |their |some )?(?:[a-z-]+ ){1,3}and (?:the |an? |his |her |their |some )?(?:[a-z-]+ ){1,3}(?:together )?cost (?:\\$ ?[\\d.]+|[\\d.]+ dollars?)(?: in (?:all|total)| altogether| together)?\\.$')

def _型(v: str) -> str:
    import 文法部件
    return 文法部件.動型(v)[0]

def _要付錢(v: str) -> bool:
    return _型(v).startswith('用錢換') or v in ('order', 'need', 'want', 'charge')

def _進錢(v: str) -> bool:
    import 文法部件
    return 文法部件.動向(v) == '得' and (not _型(v).startswith('用錢換')) or v == 'save'
_錢數 = '(?:\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? (?:dollars?|cents?))'
_成本 = re.compile(f'(?i)^(?:each |an? |one |1 |the )?(?P<物>[a-z]+(?: [a-z]+)?) costs? (?:(?:him|her|them|it|[A-Z][a-z]+) )?(?P<錢>{_錢數})(?: each| apiece)? to (?:make|produce|bake|build)\\.$')
_每組 = re.compile('(?i)^each (?:(?:of (?:the )?)?(?P<幾>\\d+) )?(?P<組>[a-z]+) (?:needs?|gets?|has|have|requires?|will (?:need|get|have))\\b')

def _付錢(讀: dict) -> bool:
    return bool(讀['動'] & {'pay', 'spend'})

def _記(句: str, 帳: dict) -> bool:
    import 文法部件
    from 概念 import 價目次數 as 目
    import 先算再問 as 先
    import 詞形
    if _裡面有錢.search(句):
        return False
    if (m := _成本.match(句)):
        if 帳['本']:
            return False
        帳['本'] = (詞形.幹(m['物'].split()[-1].lower()) or m['物'].split()[-1].lower(), F(先.元(m['錢'])) / (100 if 'cent' in m['錢'].lower() else 1))
        return True
    if (m := _每組.match(句)) and (not 目.讀(句)['錢']):
        組 = 詞形.幹(m['組'].lower()) or m['組'].lower()
        小 = {**帳, '次': {}, '筆': 0, '買賣': False, '別的': False}
        if m['幾']:
            帳['次'][組] = F(m['幾'])
        if 帳['組'] not in ('', 組) or not _記(f'Tom needs{句[m.end():]}', 小) or (not 小['次']) or (組 in 小['次']):
            return False
        帳['組'] = 組
        for k, v in 小['次'].items():
            帳['組裡'][k] = 帳['組裡'].get(k, 0) + v
        return True
    讀 = 目.讀(句)
    錢, 物 = (sorted(讀['錢']), sorted((x for x in 讀['物'] if x[1].split()[-1] not in ('change', 'bill', 'money')), key=lambda x: x[0]))
    if not 錢 and 讀['人'] and 讀['數有幾個'] and (not any((x[2] is not None and (not x[3]) and (not x[4]) for x in 物))) and (not any((x[3] and x[3] not in 目.一個的寫法 for x in 讀['時']))) and (not _每一.search(句)):
        return True
    if _現在的.search(句) or (錢 and _值多少.search(句)):
        return False
    買 = 讀['動'] - {'be', 'cost', 'charge'}
    單 = {}
    for i, (位, _, _) in enumerate(錢):
        後 = _錢字.sub('', 句[位:]) if 句[位:位 + 1] == '$' else 句[位:]
        if (m := _每後.match(後)):
            單[i] = (m['單'] or '').lower()
        elif _進場.match(後):
            單[i] = '進場'
    if len(錢) == 1 and 0 not in 單 and (not 物) and (len(讀['每']) == 1):
        單[0] = next(iter(讀['每']))
    if len(錢) == 1 and (not 物) and (讀['動'] <= {'cost', 'be'}) and (len(讀['主人']) == 1):
        物 = [(0, next(iter(讀['主人'])) + (f'@{單[0]}' if 單.get(0) else ''), None, False, True)]
    if 讀['動'] & {'cost', 'charge', 'be'} and (not 物) and (len(錢) == len((們 := [w for w in _論人.findall(句) if (詞形.幹(w.lower()) or w.lower()) in 讀['人']]))):
        for (_, 元, _), 人 in zip(錢, 們):
            名 = 詞形.幹(人.lower()) or 人.lower()
            if 名 in 帳['價']:
                return False
            帳['價'][名] = 元
        return 讀['數有幾個'] == len(錢)
    if len(目.每樣.findall(句)) > sum((bool(x) for x in 單.values())) + any((x[3] for x in 物)) + len(讀['每'] - set(單.values())):
        return False
    做的 = {v for v in 買 if not _要付錢(v)} - {'enter', 'price'}
    if not 錢 and 做的 and any((x[2] is not None and (not x[4]) for x in 物)):
        帳['別的'] = True
    if 買 & {'buy', 'order', 'purchase'}:
        帳['買賣'] = True
    if 帳['別的'] and 帳['買賣']:
        return False
    if 錢 and 物 and (not _付錢(讀)) and (not any(map(_進錢, 買 - {'find'}))) and (0 not in 單) and any((_型(v) == '交出去' or v == 'find' for v in 讀['動'])):
        return False
    if len(錢) == 1 and 0 not in 單 and (讀['動'] == {'have'}) and 物 and all((x[1] in 讀['日'] for x in 物)):
        if 帳['手上'] is not None:
            return False
        帳['手上'] = 錢[0][1]
        return 讀['數有幾個'] == 1
    if {'want', 'buy'} <= 買 and _可是.search(句):
        return False
    用 = len(錢)
    if len(錢) > 1 and _付錢(讀) and (0 not in 單) and 單 and _接著說.match(句[錢[0][0]:]):
        if 帳['付了'] is not None:
            return False
        帳['付了'], 錢, 單 = (錢[0][1], 錢[1:], {i - 1: x for i, x in 單.items()})
    if any((文法部件.動向(v) == '失' and _型(v) == '用掉' for v in 買 if not (v in ('eat', 'use', 'drink', 'feed') and 讀['每']))):
        return False
    if (週 := (讀['每'] - {單.get(i) for i in 單})):
        if len(週) > 1 or 帳['每'] not in (None, *週) or (帳['價'] and 錢):
            return False
        帳['每'] = 週.pop()
    elif not 錢 and 物 and 帳['每']:
        return False
    if _沒找.search(句):
        帳['沒找'] = True
    賣 = 'sell' in 買
    if len(錢) == 1 and _找回.match(句[錢[0][0]:]) and (not 物):
        帳['找回'], 用 = (錢[0][1], 1)
        return 讀['數有幾個'] == 1
    if len(錢) == 1 and 0 not in 單:
        前 = 句[:錢[0][0]].rstrip('0123456789. ') + ' '
        if (_手上的.search(前) or (any(map(_進錢, 買)) and (not 讀['動'] & {'cost', 'be'}))) and (not 物):
            if 帳['手上'] is not None:
                return False
            帳['手上'] = 錢[0][1]
            return 讀['數有幾個'] == 1
        if _全付.search(句) and (not any((x[2] and x[2] != 1 for x in 物))) or (買 & {'spend', 'pay'} and len(物) != 1):
            if 帳['付了'] is not None:
                return False
            帳['付了'] = 錢[0][1]
            return 讀['數有幾個'] == 1
    if len(錢) == 1 and 0 not in 單 and (讀['動'] == {'cost'}) and (sum((x[4] for x in 物)) > 1) and (not any((x[2] for x in 物)) or _合起來.match(句)):
        if 帳['賣']:
            帳['一筆'].append((錢[0][1], '花'))
        elif 帳['付了'] is None:
            帳['付了'] = 錢[0][1]
        else:
            return False
        return 讀['數有幾個'] == 1
    物 = [(a, b.partition('@')[0] if b.partition('@')[2] == b.partition('@')[0].split()[-1] else b, c, d, e) for a, b, c, d, e in 物]
    物 = [x for x in 物 if x[1].partition('@')[0] != 'cost']
    自賣 = bool(物) and all((x[4] for x in 物)) and (買 <= {'sell', 'rent', 'go'}) and (len(錢) == 1)
    if 買 - {'price', 'enter'} and (not 讀['動'] & {'cost', 'be'}) and (not 自賣):
        物 = [x for x in 物 if not x[4]]
    配, 剩 = ({}, list(物))
    做工 = {i for i, (位, _, _) in enumerate(錢) if _做一次.match(句[位:])} if any(map(_進錢, 買)) else set()
    接 = [bool(_接著說.match(句[x[0]:])) for x in 錢]
    前面 = not (錢 and all(接) and (not (物 and 物[0][0] < 錢[0][0] and (not (物[0][4] and 買)))))
    for i, (位, _, _) in enumerate(錢):
        if 單.get(i) == '進場':
            continue
        下 = 錢[i - 1][0] if i else -1
        上 = 錢[i + 1][0] if i + 1 < len(錢) else 10 ** 6
        先錢 = i in 做工 or not 前面
        們 = [x for x in 剩 if (位 < x[0] < 上 if 先錢 else 下 < x[0] < 位)]
        if 們:
            配[i] = 們[0] if 先錢 else 們[-1]
            剩.remove(配[i])
    if 錢 and 做的 and 買 & {'buy', 'order', 'purchase'} and any((x[2] is not None for x in 剩)):
        return False
    for i, (位, 元, _) in enumerate(錢):
        x = 配.get(i)
        if 單.get(i) == '進場':
            帳['一筆'].append((元, '買'))
            剩 = [y for y in 剩 if not y[4]]
            continue
        論 = 單.get(i)
        if not x:
            if not 論 and 讀['動'] & {'cost', 'be', 'charge', 'rent'} and (len(錢) > 1):
                帳['一筆'].append((元, '買'))
                continue
            if not 論 and len(錢) == 1 and any(map(_進錢, 買)) and 讀['主人']:
                if 帳['手上'] is not None:
                    return False
                帳['手上'] = 元
                continue
            if not 論 and len(錢) == 1 and 買 & {'spend'}:
                帳['一筆'].append((元, '花'))
                continue
            if not 論:
                return False
            名 = 論
            if 名 in 帳['價']:
                return False
            帳['價'][名] = 元
            剩 = [y for y in 剩 if y[1] != 論]
            continue
        名, n, 單一 = (x[1].removeprefix('dollar@'), x[2], x[3])
        定價 = bool(讀['動'] & {'cost', 'be', 'charge', 'price'}) or not 買 or i in 做工 or 自賣 or (賣 and n is None)
        if 論 and 論 != 名.split()[-1].partition('@')[0] and ('@' not in 名) and 讀['動'] & {'cost', 'be', 'charge'}:
            帳['論'][名] = 論
        if 定價 or 論 is not None:
            if 名 in 帳['價'] or (定價 and n not in (None, 1)):
                return False
            帳['價'][名] = 元
            if not 定價 and n is not None and (not 單一):
                帳['次'][名] = 帳['次'].get(名, 0) + n
                帳['筆'] += 1
                用 += 1
            elif not 定價 and _沒說幾個.search(句[:x[0]]):
                帳['缺數'].append(名)
            elif 定價 and i not in 做工 and 單一 and 買 & {'buy', 'order', 'get'}:
                帳['次'][名] = 帳['次'].get(名, 0) + 1
                帳['筆'] += 1
            elif n == 1 and (not 單一):
                用 += 1
        elif any(map(_進錢, 買)):
            return False
        else:
            帳['一筆'].append((元, '花' if 買 & {'spend', 'pay'} else '賣' if 賣 else '買'))
            帳['叫'][len(帳['一筆']) - 1] = 名
            帳['一筆的'].append(名)
            用 += n is not None and (not 單一)
    if 買 and (not 讀['動'] & {'cost', 'charge'}):
        for x in 剩:
            _, 名, n, 單一, 主 = x
            if 主 or 名 in ('money', 'change', 'bill'):
                continue
            if n is None and _沒說幾個.search(句[:x[0]]):
                帳['缺數'].append(名)
                continue
            if n is None and (not _那個.search(句[:x[0]])):
                if 錢:
                    return False
                continue
            if n is None and (not 目.找(名, 帳['價'])):
                continue
            帳['次'][名] = 帳['次'].get(名, 0) + (n if n is not None else 1)
            if 買 & {'buy', 'order', 'purchase'}:
                帳['買的'].add(名)
            帳['筆'] += 1
            用 += n is not None and (not 單一)
        for _, 原, n, 寫 in 讀['時']:
            if n is not None and 寫 not in 目.一個的寫法:
                帳['次'][原] = 帳['次'].get(原, 0) + n
                帳['筆'] += 1
                用 += 1
    elif 剩 and any((x[2] not in (None, 1) for x in 剩)):
        if 錢 or not _那裡有.match(句) or len(剩) > 1:
            return False
        帳['次'][剩[0][1]] = 帳['次'].get(剩[0][1], 0) + 剩[0][2]
        帳['筆'] += 1
        用 += 1
    if 賣:
        帳['賣'] = True
    return 用 + 讀['旁'] == 讀['數有幾個']
_平分 = re.compile('(?i)(?:^|(?<=[.?!] ))[^.?!]*?\\b(?:splits?|shares?|divides?|is split|is shared|is divided)(?: up)?(?: (?:the|his|her|their|all the|this))?(?: (?P<甚>profits?|money|earnings))?(?: (?:evenly|equally))? (?:among|between|with) (?P<幾>\\d+|two|three|four|five|six|seven|eight|nine|ten) [a-z]+(?: (?:evenly|equally))?\\.')
_問每人 = re.compile('(?i)how much (?:money |profit )?(?:does|did|will|would) each (?:[a-z]+ )?(?:get|receive|make|earn)\\?$')
_兩家 = re.compile('\\b(Shop|Store|Company|Team|Stand|Farm|Bakery) ([A-Z])\\b')

def _分給大家(題: str, 問一題) -> str:
    import 先算再問 as 先
    import 數詞
    if not (m := _平分.search(題)) or not (q := _問每人.search(題)) or re.search('(?i)\\b(?:himself|herself|themselves|and (?:he|she|keeps?))\\b', m[0]):
        return ''
    餘 = (題[:m.start()] + 題[m.end():q.start()]).strip()
    賺 = 'profit' if (m['甚'] or '').lower().startswith('profit') or re.search('(?i)\\bto make\\b|\\bspent\\b', 餘) else 'money'
    得 = 先.答(問一題, 換) if (換 := _一張(f'{餘} How much {賺} does he make?', 問一題)) else None
    幾 = m['幾'] if m['幾'].isdigit() else 數詞.字值(m['幾']) if hasattr(數詞, '字值') else {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten'.split())}[m['幾'].lower()]
    return f'Tom has {先.寫(得)} dollars. He splits the money equally among {幾} friends. How much does each friend get?' if 得 else ''
_剩的 = '(?:the |its |his |her |their )?(?:remainder|rest(?: of (?:the|its|his|her|their) money)?|(?:remaining|leftover) (?:money|amount|funds|dollars|cash)|money (?:that (?:is|was) )?left(?: over)?|what (?:is|was) left)'
_分剩 = [re.compile(f'(?i)(?P<接>,? and (?:then )?|[.,] (?:then )?(?:it|he|she|they|the [a-z]+|[A-Z][a-z]+) (?:then )?)(?:splits?|divides?|divided|shares?|shared) {_剩的}(?: (?:evenly|equally))?(?: (?:among|between|into) (?:the |its |his |her |their )?(?P<幾>\\d+) [a-z]+)?(?: (?:evenly|equally))?\\.'), re.compile(f'(?i)(?P<接>,? and (?:then )?|\\. ){_剩的} (?:is|was|are) (?:then )?(?:split|shared|divided)(?: (?:evenly|equally))? (?:among|between|by|into) (?:the |its |his |her |their )?(?P<幾>\\d+) [a-z]+(?: (?:evenly|equally))?\\.')]
_問每份 = re.compile('(?i)^how (?:much(?: money)?|many dollars) (?:(?:does|did|will|would) each [a-z]+(?: [a-z]+)? (?:get|receive|have|take home)|(?:goes|went|go) (?:to|into) each [a-z]+)\\?$')

def _分剩下的(題: str, 問一題) -> str:
    import 先算再問 as 先
    *前們, 問 = 先.句們(題) or ['']
    文 = ' '.join(前們)
    if not 前們 or not _問每份.match(問) or (not (m := next((m for 樣 in _分剩 if (m := 樣.search(文))), None))) or 文[m.end():].strip() or (not re.search('\\$ ?\\d|\\d dollars?', 文)):
        return ''
    頭 = re.sub('(?i)(^|(?<=[.] ))after (?:paying|spending) (.+)$', '\\1They spend \\2', 文[:m.start()]).rstrip(' ,.') + '.'
    群 = re.match('(\\d+) [a-z]+ (?:earn|collect|raise|make|win|get|have|had)', 頭)
    幾 = m['幾'] or (群[1] if 群 and re.search('(?i)\\bthey\\b', m['接']) else '')
    if not 幾 or int(幾) < 2:
        return ''
    誰 = re.match('(?i)(?:the |an? )?([A-Z]?[a-z]+)', 頭[len(群[1]) + 1:] if 群 else 頭)
    名 = 誰[1] if 誰 and 誰[1][0].isupper() and (not re.match('(?i)(?:the|an?) ', 頭)) else ''
    頭 = re.sub('(?i)\\braise[sd]? (?=\\$ ?\\d|\\d+ dollars?)', 'collects ', 頭)
    頭 = re.sub('(?i)\\b(?:keeps?|kept|puts? aside|sets? aside) (\\$ ?\\d[\\d.]*|\\d+ dollars?)', 'spends \\1', 頭)
    主 = 'they' if 群 else 名 or f"the {(誰[1] if 誰 else 'club')}"
    做 = 'do' if 群 else 'does'
    for 問法 in (f"How many dollars does {名 or 'it'} have left?", f'How much money {做} {主} have left?', f'How much profit {做} {主} make?'):
        if (剩 := 先.答(問一題, f'{頭} {問法}')) and all((先.答(問一題, f'{頭[:x.start()]}{F(x[0]) + 1}{頭[x.end():]} {問法}') not in (剩, None) for x in re.finditer('(?<![\\d.])\\d+(?:\\.\\d+)?(?= dollars?\\b)|(?<=\\$)\\d+(?:\\.\\d+)?', 頭))):
            break
    else:
        return ''
    return f'Tom has {先.寫(剩)} dollars. He splits the money equally among {幾} friends. How much does each friend get?'
_多付 = re.compile('(?i)^(?:one [a-z]+|[A-Z][a-z]+|(?:he|she)) also (?:pays?|paid|gives?|leaves?|left) (?:a |the )?\\$ ?(\\d+(?:\\.\\d+)?) [a-z]+(?: [a-z ]+)?\\.$')
_問那個人 = re.compile('(?i)how much (?:does|did|will) (?:that [a-z]+|[A-Z][a-z]+|he|she) pay(?: in all| in total| altogether)?\\?$')

def _平分再多付(題: str, 問一題) -> str:
    import 先算再問 as 先
    句們 = 先.句們(re.sub('(?i)\\bone (?=[a-z]+ also\\b)', "Tom's ", 題))
    句們 = [x.replace("Tom's ", 'One ') for x in 句們]
    if len(句們) != 3 or not _問那個人.match(句們[2]) or (not (m := _多付.match(句們[1]))) or (len(先.數們(句們[0])) != 2):
        return ''
    甲 = re.search('(?i)\\$ ?(\\d+(?:\\.\\d+)?)[^.]*\\b(?:split|shared|divided)\\b[^.]*\\b(?:evenly|equally)\\b[^.]*?\\b(?:among|between|by) (\\d+) [a-z]+\\.$', 句們[0])
    乙 = re.search('(?i)^(\\d+) [a-z]+ (?:split|share|divide) (?:a |the )?\\$ ?(\\d+(?:\\.\\d+)?) [a-z]+(?: [a-z]+)? (?:evenly|equally)\\.$', 句們[0])
    if not (甲 or 乙):
        return ''
    共, 幾 = (甲[1], 甲[2]) if 甲 else (乙[2], 乙[1])
    每 = 先.答(問一題, f'Tom has {共} dollars. He splits the money equally among {幾} friends. How much does each friend get?')
    return 先.買((('1', 先.寫(每)), ('1', m[1]))) if 每 else ''

def _比兩家(題: str, 問一題) -> str:
    import 先算再問 as 先
    from 概念 import 價目次數 as 目
    家 = sorted(set(_兩家.findall(題)))
    if len(家) != 2:
        return ''
    前們, 問 = 目.拆(re.sub('\\b(was|were) able to ', '', 題))
    if not (q := re.match('(?i)^how much (more|less)(?: money)? (?:does|did|will|would) (.+?) (?:make|earn|get|collect|take in)\\b(.*)\\?$', 問)):
        return ''
    段們 = [x.strip(' .') for y in 前們 for x in re.split(',? and (?=(?:Shop|Store|Company|Team|Stand|Farm|Bakery) [A-Z]\\b|(?:shop|store|company|team|stand|farm|bakery) [A-Z]\\b)', y)]
    物 = ''
    帳們 = []
    for 種, 名 in 家:
        叫 = f'{種} {名}'
        我的 = [re.sub(f'(?i)\\b{叫}\\b', 'Tom', x) + '.' for x in 段們 if re.search(f'(?i:\\b{種} ){名}\\b', x) and (not re.search(f'(?i:\\b{種}(?:s|es|ies)? ){家[0][1]} and {家[1][1]}\\b', x))]
        帳們.append(我的)
    if not all((len(x) == 2 for x in 帳們)) or len(先.數們(題)) != sum((len(先.數們(x)) for y in 帳們 for x in y)):
        return ''
    for 我的 in 帳們:
        我的[:] = [re.sub('^Tom(?: (?:sold|sells?))? (\\d+)\\b', 'Tom sold \\1', x) for x in 我的]
        if (m := re.search('\\b\\d+ ([a-z][a-z ]*?)(?: of [a-z ]+)?\\.$', 我的[1])):
            物 = m[1]
    數 = []
    for 我的 in 帳們:
        我的[0] = re.sub('^Tom sells? (?:an?|each|one|1) (.+?) (for|at) ', 'Each \\1 sells for ', 我的[0])
        if re.search('\\d+\\.$', 我的[1]) and 物:
            我的[1] = 我的[1][:-1] + f' {物}.'
        數.append(先.答(問一題, 換) if (換 := _一張(' '.join(我的) + ' How much money does Tom make?', 問一題)) else None)
    if None in 數 or 數[0] == 數[1]:
        return ''
    大 = 家[0] if 數[0] > 數[1] else 家[1]
    if not re.match('(?i)one (?:shop|store|company|team|stand|farm|bakery)', q[2]) and (f'{大[0]} {大[1]}' in q[2]) != (q[1].lower() == 'more'):
        return ''
    小 = 家[1] if 大 == 家[0] else 家[0]
    if 'than' in q[3] and (f'{小[0]} {小[1]}' in q[3]) != (q[1].lower() == 'more'):
        return ''
    return f'Tom has {先.寫(max(數))} dollars. Tom spends {先.寫(min(數))} dollars. How many dollars does Tom have left?'

def _一打(題: str) -> str:
    if not re.search('(?i)\\bdozens?\\b', 題):
        return 題
    from 比例的說法 import _寫成數字
    if re.search('(?i)\\b(?:an?|per|each|every) dozen\\b', 題) and re.search('\\$|dollar', 題):
        if re.search('(?i)\\bbox|\\b\\d+ (?!dozen)(?:eggs|roses|donuts)', 題):
            return ''
        return re.sub('(?i)\\bdozen (?=[a-z]+s\\b)(?!for\\b)', 'boxes of ', re.sub('(?i)\\b(an?|per|each|every) dozen\\b', '\\1 box', 題))
    題 = re.sub('(?i)\\bhalf a dozen\\b', '6', 題)
    題 = re.sub('(?i)\\ba dozen (?=[a-z])', '12 ', 題)
    return re.sub('(?i)\\b(\\d+|two|three|four|five|six|seven|eight|nine|ten) dozen (?:of )?', lambda m: f'{12 * int(m[1] if m[1].isdigit() else _寫成數字(m[1].lower()))} ', 題)
_沒說幾件 = re.compile('(?i)\\b(?P<物>[a-z]+s) (?:cost|are|sell for) [^.]*?\\beach\\.[^?]*\\b(?:buys?|bought|gets?|takes?) (?:the|some|these|those|all the) (?P=物)\\b')

def 先算(題: str, 問一題) -> str:
    if not re.search('\\$|\\bdollars?\\b|\\bcents?\\b', 題) or not (題 := _一打(題)):
        return ''
    if (m := _沒說幾件.search(題)) and (not re.search(f"(?i)\\b\\d+ (?:[a-z]+ )?{m['物']}\\b", 題)):
        return ''
    if re.search('\\b(?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey) (?:sells?|sold) \\d', 題) and re.search('(?i)\\b(?:has|had|have)\\b(?: only| already)? (?:\\$ ?\\d|\\d+ dollars?)', 題):
        return ''
    return _分剩下的(題, 問一題) or _分給大家(題, 問一題) or _平分再多付(題, 問一題) or _比兩家(題, 問一題) or _一張(題, 問一題)
_哪天 = re.compile('(?i)\\b(?:mon|tues|wednes|thurs|fri|satur|sun)day\\b')
_一根的價 = re.compile('(?i)\\b\\d+ [a-z]+ of ([a-z]+?)s\\b[^.]*(?:\\$ ?\\d[\\d.]*|\\d dollars?) (?:an?|per|each) \\1\\b')

def _別的算法(前們: list, 問: str) -> bool:
    文 = ' '.join(前們)
    日們 = {m[0].lower() for m in _哪天.finditer(文)}
    if (問日 := {m[0].lower() for m in _哪天.finditer(問)}) and 日們 - 問日:
        return not re.search('(?i)\\bspen[dt]\\b[^.]*\\bon [A-Z]', 文)
    if re.search('(?i)\\bhow many cents\\b', 問):
        return True
    if re.search('(?i)\\bwant(?:s|ed) to (?:buy|get)\\b[^.]*\\.', 文) and re.search('(?i)\\b(?:spen[dt]s?|pa(?:ys?|id)|buys|bought)\\b', re.sub('(?i)\\bwant(?:s|ed) to (?:buy|get)\\b[^.]*\\.', '', 文)):
        return True
    if re.search('(?i)\\bwith an? (?:\\$ ?\\d|\\d+[- ]dollar)[^.]*\\bbill\\b', 文) and re.search('(?i)\\bspen[dt]\\b|\\bcosts?\\b', 問):
        return True
    if __import__('每項乘幾次').好幾種日租(文):
        return True
    if _一根的價.search(文):
        return True
    if (m := re.search('(?i)\\bhave after (?:the )?([a-z]+)\\?$', 問)) and re.search(f'(?i)\\b{m[1]}\\b', 文) and (len(re.findall('\\$ ?\\d|\\d dollars?', 文)) > 2):
        return True
    if re.search('(?i)\\bprofit\\b', 問) and re.search('(?i)\\bbuys?\\b[^.]*\\d [^.]*\\band (?:re)?sells? (?:them|all|each)\\b', 文):
        return True
    return bool(re.search('(?i)\\b(?:saves?|earns?|makes?) (?:\\$ ?\\d[\\d.]*|\\d+ dollars?) (?:an?|each|every|per) [a-z]+', 文) and re.search('(?i)\\bha(?:s|d) (?:\\$ ?\\d|\\d+ dollars?)', 文))

def _一張(題: str, 問一題) -> str:
    import 先算再問 as 先
    import 詞形
    from 概念 import 價目次數 as 目
    if not 目.粗.search(題) or not (目.問錢.search(題) or re.search('(?i)\\bhow many\\b|\\bprofit\\b|\\bwhat [^?]*\\bamount\\b|\\bhow much was\\b|\\bwhat (?:will|does|did|must|should) [^?]*\\bpay\\b', 題)) or _不記.search(re.sub("(?i)\\bn[o']t? change\\b", '', 題)):
        return ''
    題 = re.sub('(?i)\\b(?:knowing|given|assuming) that (?=.*, (?:how|what)\\b)', 'If ', 題)
    題 = re.sub('(?<![a-z] )\\b([A-Z][a-z]+) is an? [a-z]+(?:, (?:and )?| and )(?:he|she) ', '\\1 ', 題)
    題 = re.sub('\\b(and|If) that (?=(?:an?|the|each) )', '\\1 ', 題)
    題 = re.sub('(?i),? then (?=(?:how|what)\\b)', ', ', 題)
    題 = re.sub('(?i)((?:for )?\\bhow (?:much|many)\\b[^.?!,]*?),? if ([^?]*\\d[^?]*)\\?$', lambda m: f'{m[2][:1].upper()}{m[2][1:]}. {m[1][:1].upper()}{m[1][1:]}?', 題.strip())
    題 = re.sub('(?<=[.?!] )(?:He|She|They|[A-Z][a-z]+) (?:saw|knew|noticed|found out|learned) (?:that )?(?=[a-z])', '', 題)
    題 = re.sub('(?i)\\bpair(s?)\\b', lambda m: 'boxes' if m[1] else 'box', 題) if not re.search('(?i)\\bbox', 題) else 題
    if re.search('(?i)\\bpairs?\\b', 題):
        return ''
    題 = re.sub(f'(?i)\\b((?:each|a|one) [a-z]+(?: [a-z]+)?) (costs? (?:(?:him|her|them|it) )?{_錢數} to (?:make|buy|produce)) and (?:is sold|sells) for\\b', '\\1 \\2. \\1 sells for', 題)
    前們, 問 = 目.拆(題)
    前們 = [y + ('' if y.endswith(('.', '?')) else '.') for x in 前們 for y in ([x] if _合起來.match(x) else _分開說.split(re.sub('^[^:\\d]*: (?=[a-z])', '', x)))]
    if not 1 <= len(前們) <= 12 or not 問.endswith('?'):
        return ''
    if 買賣對得上.對不上(前們, 問) or _別的算法(前們, 問):
        return ''
    帳 = {'價': {}, '次': {}, '一筆': [], '一筆的': [], '叫': {}, '付了': None, '手上': None, '缺數': [], '沒找': False, '賣': False, '論': {}, '筆': 0, '每': None, '找回': None, '買賣': False, '買的': set(), '別的': False, '本': None, '組': '', '組裡': {}}
    人 = set()
    for 句 in 前們:
        if 先.數們(句) or _沒找.search(句):
            if not _記(句, 帳):
                return ''
            if not _標價句.match(句):
                人 |= 目.讀(句)['主人']
        elif 目.讀(句)['動'] & {'buy', 'sell', 'order'}:
            if not _記(句, 帳):
                return ''
            人 |= 目.讀(句)['主人']
        elif _全都.search(句) or (目.讀(句)['物'] and 目.讀(句)['動'] & {'buy', 'sell', 'order', 'need'} and any((目.找(x[1], 帳['價']) for x in 目.讀(句)['物'] if not x[4])) and (not _記(句, 帳))):
            return ''
    問讀 = 目.讀(問)
    問數 = 0
    if (m := re.match('(?i)^how many (\\d+(?:\\.\\d+)?)[- ]dollar ([a-z]+?)s?\\b', 問)):
        問 = 問.replace(f'{m[1]}{問[m.end(1)]}dollar ', '', 1)
        問讀 = 目.讀(問)
        帳['價'][詞形.幹(m[2]) or m[2]] = F(m[1])
    for _, 元, _ in 問讀['錢']:
        if 帳['手上'] is not None or not _問剩.search(問):
            return ''
        帳['手上'], 問數 = (元, 問數 + 1)
    for x in 問讀['物']:
        if x[2] is not None and re.search('(?i)\\bcosts?\\b', 問) and (k := 目.找(x[1], 帳['價'])):
            帳['次'][k] = 帳['次'].get(k, 0) + x[2]
            帳['筆'] += 2
            問數 += not x[3]
        elif x[2] == 1 and (not x[3]):
            問數 += 1
    問數 += sum((x[2] is not None and x[3] not in 目.一個的寫法 for x in 問讀['時']))
    if 問數 != 問讀['數有幾個']:
        return ''
    if 帳['組']:
        if not (幾組 := 帳['次'].pop(帳['組'], None)):
            return ''
        for k, v in 帳['組裡'].items():
            得 = 先.答(問一題, f'Each box holds {先.寫(v)} pens. How many pens are in {先.寫(幾組)} boxes?') if 幾組 > 1 else v
            if not 得:
                return ''
            帳['次'][k] = 帳['次'].get(k, 0) + 得
    價, 名們 = (帳['價'], {})
    沒價 = []
    if any(('@' in k and 目.找(k.partition('@')[0], 帳['次']) and (k.partition('@')[2] in 帳['次']) for k in 價)):
        return ''
    for 名, n in 帳['次'].items():
        k = 目.找(名, 價) or next((q for q in 價 if 名.partition('@')[0] == q.partition('@')[0] and ('@' in 名) != ('@' in q)), '')
        if k:
            名們[k] = 名們.get(k, 0) + n
        elif len((中 := [q for q in 價 if q.partition('@')[2] == 名])) == 1:
            名們[中[0]] = 名們.get(中[0], 0) + n
        elif 名.partition('@')[0] in 帳['一筆的']:
            return ''
        else:
            沒價.append((名, n))
    for k, 論 in {**帳['論'], **{k: k.partition('@')[2] for k in 價 if '@' in k and k.partition('@')[2] in 帳['次']}}.items():
        if k not in 名們 and (中 := [n for 名, n in 帳['次'].items() if 名 == 論]):
            if 論 in 帳['買的'] and any((x[0] == 論 for x in 沒價)):
                return ''
            名們[k], 沒價 = (中[0], [x for x in 沒價 if x[0] != 論])
    for k in [k for k in 價 if k not in 名們 and k not in 帳['論'] and _一定有的.search(k)]:
        帳['一筆'].append((價.pop(k), '買'))
    缺數 = [k for x in 帳['缺數'] for k in [目.找(x, 價)]]
    沒數 = [k for k in 價 if k not in 名們 and k not in 缺數]
    if '' in 缺數 or any((F(n).denominator != 1 for n in 名們.values())):
        return ''
    誰們 = {x for x in 人 | 問讀['主人']}
    if len(誰們) > 1 and (not re.search('(?i)\\b(?:they|together|in total|altogether|in all|(?:the )?two of them)\\b| and ', 問)):
        return ''
    利 = _問利.search(問)
    if 利 and (not 帳['賣']) and (not 帳['本']):
        return ''
    if 帳['手上'] is not None and 帳['付了'] is not None:
        帳['一筆'].append((帳['付了'], '買'))
        帳['付了'] = None
    花的 = [元 for 元, 類 in 帳['一筆'] if 類 == '花'] + [價[k] for k in 沒數] if 利 else []
    收的 = [元 for 元, 類 in 帳['一筆'] if not 利 or 類 != '花']
    問字 = [詞形.幹(w) or w for w in re.findall('[a-z]+', 問.lower())]
    if re.search('(?i)\\bper\\b|\\bin cents\\b', 問):
        return ''
    if re.search('(?i)\\bcosts?\\b|\\bprice\\b', 問) and (not (帳['組'] and re.match('(?i)^how much (?:do|did|will) (?:all )?the [a-z]+s cost\\b', 問))) and any((x[2] is not None or x[4] for x in 問讀['物'])) and (not re.search('(?i)\\bwith \\d', 問)) and (not (帳['付了'] is not None and len(沒價) == 1)):
        return ''
    if 帳['本'] and (not 帳['次']):
        return ''
    if (m := _問哪幾樣.search(問)):
        幹 = lambda x: 詞形.幹(x.partition('@')[0].split()[-1].lower()) or x.partition('@')[0].split()[-1].lower()
        要 = {幹(x) for x in re.split(',? and |, ', m[1])}
        有 = {幹(k) for k in 名們} | {幹(v) for v in 帳['叫'].values()} | {幹(k) for k, _ in 沒價}
        缺 = 要 - 有
        if 要 & 有 and (not (缺 and re.search('(?i)\\b(?:total|all|altogether)\\b', 問))):
            if 缺:
                from 事實種類 import 分不清
                raise 分不清(f"沒說 {'、'.join(sorted(缺))} 花了多少")
            留 = {k: n for k, n in 名們.items() if 幹(k) in 要}
            留收 = [元 for i, (元, 類) in enumerate(帳['一筆']) if 幹(帳['叫'].get(i, '-')) in 要]
            if len(留) + len(留收) < len(名們) + len(收的):
                if len(留) + len(留收) != len(要) or 帳['手上'] is not None or 帳['付了'] is not None or 利 or 帳['每'] or any((幹(k) in 要 for k, _ in 沒價)):
                    return ''
                名們, 收的, 沒價, 沒數 = (留, 留收, [], [])
    單子 = [(str(int(n)), 先.寫(價[k])) for k, n in 名們.items()] + [('1', 先.寫(x)) for x in 收的]
    if 帳['找回'] is not None and 帳['手上'] is not None and (not 單子) and (not 價):
        return f"Tom has {先.寫(帳['手上'])} dollars. Tom spends {先.寫(帳['找回'])} dollars. How many dollars does Tom have left?" if re.search('(?i)\\bspen[dt]|\\bcosts?\\b', 問) and 帳['手上'] > 帳['找回'] else ''
    if not 單子 or len(單子) > 5 or 帳['找回'] is not None:
        return ''
    加 = lambda 們: 先.答(問一題, 先.買(tuple(們)))
    減 = lambda 大, 小: f'Tom has {先.寫(大)} dollars. Tom spends {先.寫(小)} dollars. How many dollars does Tom have left?' if F(大) > F(小) else ''
    減完 = lambda 大, 小: 先.答(問一題, 減(大, 小)) if 小 and F(大) > F(小) else None
    if 帳['沒找'] and 帳['手上'] is not None:
        帳['付了'], 帳['手上'] = (帳['手上'], None)
    if 帳['本']:
        (物, 本), 賣們 = (帳['本'], [k for k in 名們 if k.partition('@')[0].split()[-1] == 帳['本'][0]])
        if len(名們) != 1 or len(賣們) != 1 or 收的 or 花的 or 沒價 or 缺數 or 沒數 or (帳['手上'] is not None) or (帳['付了'] is not None) or (not re.search('(?i)\\bprofit\\b|\\bafter\\b', 問)):
            return ''
        收, 花 = (加(單子), 加([(str(int(名們[賣們[0]])), 先.寫(本))]))
        return 減(收, 花) if 收 and 花 else ''
    if 利:
        if not 花的 or 沒價 or 缺數 or (帳['付了'] is not None) or (帳['手上'] is not None):
            return ''
        收, 花 = (加(單子), 加([('1', 先.寫(x)) for x in 花的]))
        return 減(收, 花) if 收 and 花 else ''
    if 帳['付了'] is not None:
        if 帳['手上'] is not None or not (餘 := 減完(帳['付了'], 加(單子))):
            return ''
        if len(沒價) == 1 and (not 缺數) and (not 沒數) and all((w in 問字 for w in 沒價[0][0].partition('@')[0].split())) and re.search('(?i)\\b(?:costs?|price|much)\\b', 問):
            n = 沒價[0][1]
            return f'Tom pays {先.寫(餘)} dollars for {int(n)} books. How much does each book cost?' if n > 1 else f'Tom has {先.寫(餘)} dollars. How many dollars does Tom have?'
        缺 = 缺數 or 沒數
        if 沒價 or len(缺) != 1 or (not re.match('(?i)^how many\\b', 問)) or (not 缺[0].partition('@')[0].split()[-1] in 問字) or ((餘 / 價[缺[0]]).denominator != 1):
            return ''
        return f'Tom spends {先.寫(餘)} dollars on pens. Each pen costs {先.寫(價[缺[0]])} dollars. How many pens does Tom buy?'
    if 帳['手上'] is not None and len(沒數) == 1 and (not 沒價) and (not 缺數) and re.match('(?i)^how many (?!dollars)[^?]*\\b(?:can|could|buy)\\b', 問) and (沒數[0].partition('@')[0].split()[-1] in 問字):
        餘 = 減完(帳['手上'], 加(單子))
        return f'Tom has {先.寫(餘)} dollars. Each pen costs {先.寫(價[沒數[0]])} dollars. How many pens can Tom buy?' if 餘 else ''
    if 沒數 and len(沒數) == 1 and re.search('(?i)\\bwith \\d+\\b', 問) and re.search('(?i)\\bcosts?\\b', 問):
        單子, 沒數 = ([('1', 先.寫(價[沒數[0]])), *單子], [])
    if 帳['每']:
        if not 目.問錢.search(問) or 沒價 or 缺數 or 沒數 or (帳['手上'] is not None) or 收的 or (not (要 := 目.週期問(問, 問讀))) or (not (一 := 加(單子))):
            return ''
        return 目.換期(一, 'day' if 帳['每'] in _時段 else 帳['每'], None, 要, 先.寫)
    if 沒價 or 缺數 or 沒數 or 問讀['每'] or (any((x[2] not in (None, 1) for x in 問讀['時'])) and (not _那些.search(問))):
        return ''
    if len(名們) + len(收的) < 1:
        return ''
    if _問剩.search(問):
        return 減(帳['手上'], 加(單子) or 帳['手上']) if 帳['手上'] is not None else ''
    if 帳['手上'] is not None or not _問總.search(問) or re.match('(?i)^how many (?!dollars)', 問):
        return ''
    return 先.買(tuple(單子))
if __name__ == '__main__':
    import sys
    import 描述入口
    for x in sys.argv[1:]:
        print(先算(x, 描述入口.解) or '（不換）')
