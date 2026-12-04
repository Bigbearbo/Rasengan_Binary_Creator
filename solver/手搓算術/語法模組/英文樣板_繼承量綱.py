"""#381 繼承缺口。英文先綁定物、角色與單位，量綱積木負責計算。"""

import os
import re
import sys
from fractions import Fraction as F

import 英文樣板_A1三十五 as 語


整 = r'[1-9]\d{0,8}'
數 = r'(?:\d{1,9}(?:\.\d{1,6})?|\.\d{1,6})'
名 = r'[a-z][a-z-]*(?: [a-z][a-z-]*){0,3}'
時 = r'(?:seconds?|minutes?|hours?|days?|weeks?)'
長 = r'(?:inches?|feet|foot|yards?|meters?|centimeters?|millimeters?)'


def _物(s):
    words = s.lower().split()
    return ' '.join(words[:-1] + [語._單數(words[-1])])


def _句(q):
    return [s.rstrip('.?') for s in 語._句(語.正規(q))] if q.rstrip().endswith('?') else []


def _配(pattern, text):
    return re.fullmatch(pattern, text, re.I)


def _量(value, name, up, down=None):
    dimension = {(up, 1)}
    if down is not None:
        dimension.add((down, -1))
    return {'量綱': frozenset(dimension), '值': F(value), '主': (), '句': None, '名': name}


def _鏈(factors, target, *, 下=None):
    from 分層 import 量綱鏈

    wanted = _量(1, '所求', target, 下)['量綱']
    choices = 量綱鏈.候選(factors, wanted, 最多=len(factors), 可合=False)
    full = {value for count, value, _steps, _rows in choices if count == len(factors)}
    if len(full) == 1:
        return next(iter(full))
    return None


def _換(count, source, target):
    from 英文樣板_A1四十 import _比值

    factor = _比值(source, target)
    return F(count) * factor if factor is not None else None


def _ok(value, story):
    return {'status': 'ok', '路由': '英文讀解', 'value': value, '推測': False,
            '拒因': '', '過程': list(story) + [f'答：{value}']}


# 暫解：屬於「不同品項各自換算再合計」的子集，限同品名的兩種明示包裝。
def 分款包裝(q):
    parts = _句(q)
    if len(parts) == 3:
        parts[1:2] = re.split(r', and (?=the )', parts[1], flags=re.I)
    if len(parts) != 4:
        return None
    buy = _配(rf'([a-z]+) bought ({整}) packs of ({名}) and ({整}) packs of ({名})'
              rf'(?: for (?:his|her|their) (?:[a-z]+ )?team)?', parts[0])
    ask = _配(rf'how many ({名}) did ([a-z]+) buy(?: in all| altogether| in total)?', parts[3])
    if not buy or not ask or buy[1].lower() != ask[2].lower():
        return None
    goal = _物(ask[1])
    stocks = {_物(buy[3]): F(buy[2]), _物(buy[5]): F(buy[4])}
    if len(stocks) != 2 or any(not kind.endswith(' ' + goal) for kind in stocks):
        return None
    per_pack = {}
    for part in parts[1:3]:
        m = _配(rf'(?:the )?({名}) (?:come in packs of|are sold in packs of) ({整})', part)
        if not m or (kind := _物(m[1])) in per_pack:
            return None
        per_pack[kind] = F(m[2])
    if stocks.keys() != per_pack.keys():
        return None
    subtotals = []
    for kind, boxes in stocks.items():
        pack = 'pack:' + kind
        value = _鏈([_量(boxes, kind, pack), _量(per_pack[kind], kind, goal, pack)], goal)
        if value is None:
            return None
        subtotals.append(value)
    return _ok(sum(subtotals), [f'同一買家分款換算：{kind} {stocks[kind]} 包×{per_pack[kind]} 件／包'
                                for kind in stocks])


# 暫解：屬於「產量乘耗材率」的子集。只接明示、同一產物和原料的一條生產線。
def 生產耗料(q):
    parts = _句(q)
    if len(parts) != 3:
        return None
    recipe = _配(rf'to (?:produce|make) (?:1|a|an) ({名}), ((?:a |the )?[a-z]+) (?:needs|uses) '
                 rf'({數}) ({名}) of ({名})', parts[0])
    production = _配(rf'every ({時}),? ((?:the )?[a-z]+) (?:produces|makes) ({整}) ({名})', parts[1])
    ask = _配(rf'how many ({名}) of ({名}) will ((?:the )?[a-z]+) use in ({整}) ({時})', parts[2])
    if not recipe or not production or not ask:
        return None
    owner = tuple(re.sub(r'^(?:a|the) ', '', name.lower()) for name in (recipe[2], production[2], ask[3]))
    if len(set(owner)) != 1 or _物(recipe[1]) != _物(production[4]):
        return None
    material = (_物(recipe[4]), _物(recipe[5]))
    if material != (_物(ask[1]), _物(ask[2])) or F(recipe[3]) <= 0:
        return None
    period = _換(ask[4], ask[5], production[1])
    if period is None:
        return None
    value = _鏈([_量(recipe[3], parts[0], material, '成品'), _量(production[3], parts[1], '成品', '時間'),
                 _量(period, parts[2], '時間')], material)
    if value is None:
        return None
    return _ok(value, [f'同一產物 {_物(recipe[1])} 每件耗材 {recipe[3]} {recipe[4]}',
                       f'生產 {production[3]} 件／{production[1]}，連續 {period} {production[1]}'])


# 暫解：屬於「需求減現量」的子集，先接明示製作數及同種可換算長度的材料。
def 用量缺額(q):
    parts = _句(q)
    if len(parts) != 4:
        return None
    recipe = _配(rf'(?:1|a|an) ({名}) requires ({數}) ({長}) of ({名})', parts[0])
    target = _配(rf'([a-z]+) needs to (?:make|produce) ({整}) ({名}?)(?: for the {名})?', parts[1])
    stock = _配(rf'([a-z]+) has ({數}) ({長}) of ({名})', parts[2])
    ask = _配(rf'how many ({長}) of ({名}) does ([a-z]+) still need for (?:the )?({名})', parts[3])
    if not recipe or not target or not stock or not ask:
        return None
    owner = target[1].lower()
    if owner in {'he', 'she', 'they'} or ask[3].lower() != owner or stock[1].lower() not in {owner, 'he', 'she', 'they'}:
        return None
    item = _物(recipe[1])
    counted = re.sub(r'^pairs of ', 'pair of ', _物(target[3]))
    if item != counted or _物(ask[4]) not in {item, item.removeprefix('pair of ')}:
        return None
    if len({_物(recipe[4]), _物(stock[4]), _物(ask[2])}) != 1 or F(recipe[2]) <= 0:
        return None
    unit = ask[1]
    need = _換(F(recipe[2]) * int(target[2]), recipe[3], unit)
    have = _換(stock[2], stock[3], unit)
    if need is None or have is None or need <= have:
        return None
    return _ok(need - have, [f'{target[2]} 件 {_物(recipe[1])} 需 {need} {unit}',
                             f'同人同材料已有 {have} {unit}，只問還需要的差額'])


# 暫解：屬於「總量已知，扣掉已知部分再反推」的子集，限明示的美元支出。
def _支出反推(total, known, rate, unit, target, *, integer=False):
    remaining = F(total) - sum(known)
    if remaining <= 0 or F(rate) <= 0 or any(cost <= 0 for cost in known):
        return None
    if target == '單價':
        value = _鏈([_量(remaining, '未分配支出', '美元'), _量(rate, '已知件數', unit)], '美元', 下=unit)
    else:
        value = _鏈([_量(remaining, '未分配支出', '美元'), _量(rate, '已知單價', '美元', unit)], unit)
    if value is None or (target == '單價' and (value * 100).denominator != 1):
        return None
    if integer and value.denominator != 1:
        return None
    return _ok(value, [f'美元總額 {total} 減已知支出或餘額 {sum(known)}，剩 {remaining}',
                       f'以 {rate} 反推{target}（{unit}）'])


def _同一主(name, *references):
    pronouns = {ref.lower() for ref in references} - {name}
    return len(pronouns) <= 1 and pronouns <= {'he', 'she', 'they'}


def _購買項(text):
    return _配(rf'({整}) ({名})(?: at| for| that cost) \$({數}) each', text)


def _支出求件(parts):
    if len(parts) != 3:
        return None
    first = _配(rf'([a-z]+) (?:bought|purchased) (.+)', parts[0])
    second = _配(rf'([a-z]+) also (?:bought|purchased) ({名}) at \$({數}) each', parts[1])
    ask = _配(rf'how many ({名}) did ([a-z]+) (?:buy|purchase) if ([a-z]+) paid a total of '
               rf'\$({數}) for the ({名}) and (?:the )?({名})', parts[2])
    if not first or not second or not ask or not (item := _購買項(first[2])):
        return None
    owner = first[1].lower()
    known, wanted = _物(item[2]), _物(second[2])
    if (owner in {'he', 'she', 'they'} or owner != ask[2].lower()
            or not _同一主(owner, second[1], ask[3])
            or known == wanted or wanted != _物(ask[1]) or {known, wanted} != {_物(ask[5]), _物(ask[6])}):
        return None
    return _支出反推(ask[4], [F(item[1]) * F(item[3])], second[3], wanted, '件數', integer=True)


def _支出求單價(parts):
    if len(parts) not in (3, 4):
        return None
    if len(parts) == 4:
        context = _配(r"([a-z]+)'s (?:favorite )?store (?:was having|had) a [a-z]+ clearance", parts.pop(0))
        if not context:
            return None
        owner = context[1].lower()
    else:
        owner = None
    total = _配(rf'for \$({數}),? ([a-z]+) (?:bought|purchased) (.+)', parts[0])
    extra = _配(rf'([a-z]+) also (?:bought|purchased) ({整}) ({名}), all at the same price', parts[1])
    ask = _配(rf'how much did each ({名}) cost', parts[2])
    if not total or not extra or not ask:
        return None
    if owner is None:
        owner = total[2].lower()
        if owner in {'he', 'she', 'they'}:
            return None
    wanted = _物(extra[3])
    if not _同一主(owner, total[2], extra[1]) or wanted != _物(ask[1]):
        return None
    known = {}
    for text in re.split(r'\s+and\s+', total[3], flags=re.I):
        item = _購買項(text)
        if not item or (kind := _物(item[2])) in known or kind == wanted:
            return None
        known[kind] = F(item[1]) * F(item[3])
    return _支出反推(total[1], list(known.values()), extra[2], wanted, '單價') if len(known) == 2 else None


def _支出求工時(parts):
    if len(parts) != 3:
        return None
    total = _配(rf"([a-z]+) (?:spent|paid) (?:\$({數})|({數}) dollars) to (?:fix|repair) (?:his|her|their) (?:car|truck)", parts[0])
    item = _配(rf'it needed ({整}) (?:parts|components) that cost (?:\$({數})|({數}) dollars) each, '
                rf'and labor cost (?:\$({數})|({數}) dollars) (?:a|per) ({時})', parts[1])
    ask = _配(rf'how many ({時}) did the mechanic work', parts[2])
    if not total or not item or not ask or total[1].lower() in {'he', 'she', 'they'}:
        return None
    unit = ask[1].lower()
    rate = _換(item[4] or item[5], unit, item[6])
    if rate is None:
        return None
    return _支出反推(total[2] or total[3], [F(item[1]) * F(item[2] or item[3])], rate, _物(unit), '工時')


def _支出求用量(parts):
    if len(parts) not in (3, 4):
        return None
    if len(parts) == 4:
        context = _配(rf'([a-z]+) goes to the store to buy (?:a|an|some) ({名})', parts.pop(0))
        if not context:
            return None
        owner, item = context[1].lower(), _物(context[2])
    else:
        owner = item = None
    price = _配(rf'(?:the )?({名}) costs \$({數}) (?:an?|per) ({名})', parts[0])
    balance = _配(rf'([a-z]+) (?:brought|had) \$({數})(?: with (?:him|her|them))? and '
                  rf'(?:leaves|left) with \$({數})', parts[1])
    ask = _配(rf'how many ({名}) of ({名}) did ([a-z]+) buy', parts[2])
    if not price or not balance or not ask:
        return None
    if owner is None:
        owner = balance[1].lower()
    unit, wanted = _物(ask[1]), _物(ask[2])
    if (owner in {'he', 'she', 'they'} or not _同一主(owner, balance[1], ask[3])
            or (item is not None and wanted != item) or wanted != _物(price[1]) or unit != _物(price[3])):
        return None
    return _支出反推(balance[2], [F(balance[3])], price[2], unit, '用量')


def 支出反推(q):
    parts = _句(q)
    for parse in (_支出求件, _支出求單價, _支出求工時, _支出求用量):
        if result := parse(parts.copy()):
            return result
    return None


def _折後(subtotals, discount):
    percent = F(discount)
    if not 0 < percent < 100 or any(x <= 0 for x in subtotals):
        return None
    expression = '＋'.join(str(value) for value in subtotals)
    return _ok(sum(subtotals) * (1 - percent / 100),
               [f'原價小計：{expression}，同一購買範圍折扣 {percent}%'])


# 暫解：屬於「折扣套用至指定購買範圍」的子集，限原價及折扣寫明、問折後付款。
def 原價折扣(q):
    parts = _句(q)
    if len(parts) not in (1, 2):
        return None
    ask = _配(rf'how much money should ([a-z]+) bring to buy (?:1|a|an) ({名}),? if the original '
               rf'price is \$({數}) and there is a discount of ({數})(?:%| percent)', parts[-1])
    if not ask:
        return None
    if len(parts) == 2:
        context = _配(rf'([a-z]+) needs to know how much money to have with (?:her|him|them) when '
                        rf'(?:she|he|they) goes? to the ({名}) store', parts[0])
        if not context or context[1].lower() != ask[1].lower():
            return None
    return _折後([F(ask[3])], ask[4])


def 全品折扣(q):
    parts = _句(q)
    if len(parts) != 3:
        return None
    person = _配(r'([a-z]+) (?:buys|bought) (.+)', parts[0])
    discount = _配(rf'([a-z]+) (?:gets|got|receives|received) (?:a|an) ({數})(?:%| percent) discount '
                    r'on all (?:the )?items (?:([a-z]+) )?(?:purchased|bought)', parts[1])
    ask = _配(r'how much (?:does|did|will) ([a-z]+) pay(?: in all| in total| altogether)?', parts[2])
    if not person or not discount or not ask:
        return None
    name = person[1].lower()
    references = {name, 'she', 'he', 'they'}
    discount_ref, ask_ref = discount[1].lower(), ask[1].lower()
    if name in {'he', 'she', 'they'} or discount_ref not in references or ask_ref not in {name, discount_ref}:
        return None
    if discount[3] and discount[3].lower() not in {name, discount_ref}:
        return None
    kinds = {}
    for line in re.split(r'\s+and\s+', person[2], flags=re.I):
        item = _配(rf'({整}) ({名}) at \$({數})(?: each| apiece)?', line)
        if not item or (kind := _物(item[2])) in kinds:
            return None
        kinds[kind] = F(item[1]) * F(item[3])
    return _折後(list(kinds.values()), discount[2]) if len(kinds) == 2 else None


# 暫解：屬於「期間明示的反覆事件」子集，未給足曆法或計價期間時不猜。
def _期間累計(rate, duration, metric):
    limit = _換(1, 'day', metric)
    if limit is None or not 0 < rate <= limit:
        return None
    return _鏈([_量(rate, '每個有效日的時長', metric, '有效日'),
                 _量(duration, '適用日數', '有效日')], metric)


def _網站次數日收入(parts):
    if len(parts) != 3:
        return None
    visits = _配(rf'([a-z]+) (?:runs|owns) a website that (?:gets|receives) ({整}) visits '
                  rf'(?:a|per) month,? (?:for|in) a (?:normal )?({整})[- ]day month', parts[0])
    earnings = _配(rf'([a-z]+) (?:gets|earns|receives) \$({數}) (?:per|for each) visit', parts[1])
    ask = _配(r'how much(?: money)? does ([a-z]+) (?:make|earn|get) (?:per|each) day', parts[2])
    if not visits or not earnings or not ask:
        return None
    owner = visits[1].lower()
    if owner in {'he', 'she', 'they'} or not _同一主(owner, earnings[1], ask[1]):
        return None
    if not 28 <= int(visits[3]) <= 31 or F(earnings[2]) <= 0:
        return None
    value = _鏈([_量(visits[2], parts[0], '造訪', '月'), _量(visits[3], parts[0], '日', '月'),
                 _量(earnings[2], parts[1], '美元', '造訪')], '美元', 下='日')
    if value is not None:
        return _ok(value, [f'同一網站每月 {visits[2]} 次造訪，明示每月 {visits[3]} 日',
                           f'每次收入 {earnings[2]} 美元，求平均每日收入'])
    return None


def _課時收費(parts):
    if len(parts) != 3:
        return None
    intro = _配(rf'([a-z]+) (?:is taking|takes) ({名}) lessons', parts[0])
    pay = _配(rf'her mother pays the teacher \$({數}) for (?:every|each) half[- ]hour of teaching her daughter', parts[1])
    schedule = _配(rf'(?:if )?([a-z]+) (?:is taking|takes) ({整}) lessons? (?:per|each) week,? and the lesson '
                   rf'(?:lasts|takes) ({數}) (minutes?|hours?),? how much(?: money)? (?:would|will) the teacher '
                   rf'(?:earn|make) in ({整}) weeks?', parts[2])
    if not intro or not pay or not schedule or intro[1].lower() != schedule[1].lower():
        return None
    if intro[1].lower() in {'he', 'she', 'they'} or F(pay[1]) <= 0:
        return None
    duration = _換(schedule[3], schedule[4], 'hour')
    if duration is None or duration <= 0 or (duration * 2).denominator != 1:
        return None
    value = _鏈([_量(pay[1], parts[1], '美元', '半小時'),
                 _量(duration * 2, parts[2], '半小時', '課'),
                 _量(schedule[2], parts[2], '課', '週'), _量(schedule[5], parts[2], '週')], '美元')
    if value is not None:
        return _ok(value, [f'同一學生每週 {schedule[2]} 課，共 {schedule[5]} 週',
                           f'每課 {duration * 2} 個半小時，教師每半小時收 {pay[1]} 美元'])
    return None


def _兩週有效日(parts):
    if len(parts) != 3:
        return None
    daily = _配(rf'([a-z]+) (jogs|runs|walks) for ({數}) (minutes?|hours?) (?:each|every) day', parts[0])
    days = _配(rf'in the first week,? ([a-z]+) (jogs|runs|walks) for ({整}) days? '
                rf'(?:while|and) ([a-z]+) (jogs|runs|walks) for ({整}) days? in the second week', parts[1])
    ask = _配(r'how many (minutes?|hours?) does ([a-z]+) (jog|run|walk) in total (?:for|over) 2 weeks', parts[2])
    if not daily or not days or not ask:
        return None
    owner = daily[1].lower()
    if owner in {'he', 'she', 'they'} or not _同一主(owner, days[1], days[4], ask[2]):
        return None
    if len({daily[2].lower(), days[2].lower(), days[5].lower(), ask[3].lower() + 's'}) != 1:
        return None
    counts = int(days[3]), int(days[6])
    week = _換(1, 'week', 'day')
    rate = _換(daily[3], daily[4], ask[1])
    if week is None or max(counts) > week or rate is None or rate <= 0:
        return None
    value = _期間累計(rate, sum(counts), _物(ask[1]))
    return None if value is None else _ok(value, [f'兩週有效日分別 {counts[0]}、{counts[1]}',
                                                  f'同一活動每有效日 {rate} {ask[1]}'])


def _延長既有期間(parts):
    if len(parts) not in (2, 3):
        return None
    if len(parts) == 3:
        intro = _配(r'([a-z]+) is training at the gym to prepare for a competition', parts.pop(0))
        if not intro:
            return None
        owner = intro[1].lower()
    else:
        owner = None
    daily = _配(rf'([a-z]+) trained for ({數}) (minutes?|hours?) (?:every|each) day for '
                 rf'(?:a|1) month \(({整}) days?\)', parts[0])
    ask = _配(rf'if ([a-z]+) continues to train for the next ({整}) days?,? how many (minutes?|hours?) '
               r'will ([a-z]+) spend on training in total', parts[1])
    if not daily or not ask:
        return None
    owner = owner or daily[1].lower()
    if owner in {'he', 'she', 'they'} or not _同一主(owner, daily[1], ask[1], ask[4]):
        return None
    month, extra = int(daily[4]), int(ask[2])
    rate = _換(daily[2], daily[3], ask[3])
    if not 28 <= month <= 31 or rate is None or rate <= 0:
        return None
    value = _期間累計(rate, month + extra, _物(ask[3]))
    return None if value is None else _ok(value, [f'原期間 {month} 日，繼續 {extra} 日',
                                                  f'同一活動每日 {rate} {ask[3]}'])


def 明示期間(q):
    parts = _句(q)
    for parse in (_網站次數日收入, _課時收費, _兩週有效日, _延長既有期間):
        if result := parse(parts.copy()):
            return result
    return None


# 暫解：屬於「明示換率的反向量綱鏈」子集，先核對每段的物、主人和所求。
def _容積逆推服務時間(q):
    original = 語.正規(q)
    appendix = re.fullmatch(rf'(.*\?)\s*\(there are ({整}) (?:fluid )?ounces to (?:a|1) gallon\.\)', original, re.I)
    if not appendix:
        return None
    question, multiplier = appendix.groups()
    parts = _句(question)
    if len(parts) not in (2, 3):
        return None
    context = None
    if len(parts) == 3:
        context = _配(rf'([a-z]+) works in (?:a|the) {名} serving ({名})', parts.pop(0))
        if not context:
            return None
    rate = _配(rf'each bowl of ({名}) (?:has|contains) ({數}) (?:fluid )?ounces,? and '
               rf'([a-z]+) can serve ({整}) bowls per minute', parts[0])
    goal = _配(rf'if the pot of ({名}) (?:has|contains) ({數}) gallons? of ({名}),? '
               rf'how long will it take ([a-z]+) to serve all the ({名}),? rounded to the nearest minute', parts[1])
    if not rate or not goal:
        return None
    owner = rate[3].lower()
    objects = {_物(rate[1]), _物(goal[1]), _物(goal[3]), _物(goal[5])}
    if owner in {'he', 'she', 'they'} or owner != goal[4].lower() or len(objects) != 1:
        return None
    if context and (owner != context[1].lower() or _物(context[2]) not in objects):
        return None
    if F(rate[2]) <= 0 or F(goal[2]) <= 0:
        return None
    bowls = _鏈([_量(goal[2], parts[1], '加侖'), _量(multiplier, appendix[0], '液量盎司', '加侖'),
                 _量(rate[2], parts[0], '液量盎司', '碗')], '碗')
    if bowls is None:
        return None
    from 說式.數 import 取整

    per_minute = F(rate[4])
    elapsed = _鏈([_量(bowls, '同鍋的等量碗數', '碗'), _量(per_minute, parts[0], '碗', '分鐘')], '分鐘')
    if elapsed is None:
        return None
    result = 取整(elapsed, '四捨五入')
    full_bowl_time = 取整(bowls, '進位') / per_minute
    if result != 取整(full_bowl_time, '四捨五入'):
        return None
    return _ok(result, [f'同鍋連續供應 {bowls} 等量碗，每分鐘 {per_minute} 碗',
                        f'連續模型 {elapsed} 分鐘，最後一碗佔整個區段時為 {full_bowl_time} 分鐘，兩者取整相同'])


def _車耗換率(parts):
    if len(parts) != 3:
        return None
    first = _配(rf"([a-z]+)'s car (?:gets|averages) ({數}) miles? ?(?:/|per )gallon", parts[0])
    ratio = _配(rf"([a-z]+)'s car (?:gets|averages) ({語._KRX}) as many miles per gallon as ([a-z]+)'s car", parts[1])
    ask = _配(rf"how many gallons does ([a-z]+)'s car (?:require|need) to make (?:a|an) ({數})[- ]mile trip", parts[2])
    if not first or not ratio or not ask:
        return None
    actual, comparison = ratio[1].lower(), first[1].lower()
    if actual == comparison or actual != ask[1].lower() or comparison != ratio[3].lower():
        return None
    try:
        factor = 語._K(ratio[2])
    except ZeroDivisionError:
        return None
    if factor is None or min(factor, F(first[2]), F(ask[2])) <= 0:
        return None
    value = _鏈([_量(first[2], parts[0], '比較車同份油里程', '加侖'),
                 _量(factor, parts[1], '所求車里程', '比較車同份油里程'),
                 _量(ask[2], parts[2], '所求車里程')], '加侖')
    return None if value is None else _ok(value, [f'{ratio[1]} 車一加侖里程為 {first[1]} 車的 {factor} 倍',
                                                   f'按所求車的 {ask[2]} 英里反推加侖'])


def _樓層換件(parts):
    if len(parts) != 5:
        return None
    intro = _配(rf'([a-z]+) is climbing to the top of (?:a|the) (?:{名} )?tower(?: with stone stairs)?', parts[0])
    step = _配(rf'each level has ({整}) (?:huge |large |small |stone )?steps(?: in the stairs)?', parts[1])
    block = _配(rf'every step is (?:made up of|made of) ({整}) (?:massive |large |small )?blocks of ({名})', parts[2])
    total = _配(rf'by the time ([a-z]+) reaches the top,? ([a-z]+) has climbed past ({整}) blocks of ({名})', parts[3])
    ask = _配(r'how many levels are there in the tower', parts[4])
    if not intro or not step or not block or not total or not ask:
        return None
    owner = intro[1].lower()
    if owner in {'he', 'she', 'they'} or not _同一主(owner, total[1], total[2]) or _物(block[2]) != _物(total[4]):
        return None
    value = _鏈([_量(step[1], parts[1], '梯級', '樓層'), _量(block[1], parts[2], '石塊', '梯級'),
                 _量(total[3], parts[3], '石塊')], '樓層')
    if value is not None and value.denominator == 1:
        return _ok(value, [f'每層 {step[1]} 級，每級 {block[1]} 塊同材質方塊', f'全部共經過 {total[3]} 塊'])
    return None


def _定產率換工作日(parts):
    if len(parts) != 2:
        return None
    certain = _配(rf'making an equal number of ({名}) each day,? (?:a|the) ({名}) takes ({整}) days? '
                   rf'to make ({整}) ({名})', parts[0])
    ask = _配(rf'how many days will it take (?:for (him|her|them|the {名}) )?to make ({整}) ({名})', parts[1])
    if not certain or not ask or len({_物(certain[1]), _物(certain[5]), _物(ask[3])}) != 1:
        return None
    if ask[1] and ask[1].lower().startswith('the ') and _物(ask[1][4:]) != _物(certain[2]):
        return None
    rate = _鏈([_量(certain[3], parts[0], '天'), _量(certain[4], parts[0], '同品件數')], '同品件數', 下='天')
    if rate is None:
        return None
    value = _鏈([_量(rate, '固定日產率', '同品件數', '天'), _量(ask[2], parts[1], '同品件數')], '天')
    if value is not None and value.denominator == 1:
        return _ok(value, [f'已知同品 {certain[4]} 件用 {certain[3]} 天，即每日 {rate} 件',
                           f'用目標 {ask[2]} 件反推完整工作日'])
    return None


def 換率反推(q):
    if result := _容積逆推服務時間(q):
        return result
    parts = _句(q)
    for parse in (_車耗換率, _樓層換件, _定產率換工作日):
        if result := parse(parts):
            return result
    return None


def 暫解包開():
    # X 第十一任併入：多收 --要繼承量綱樣板（外池.py 判 --臂 同程序兩臂用）
    return (os.environ.get('繼承量綱') == '1' or '--要繼承量綱樣板' in sys.argv) and '--不要繼承量綱樣板' not in sys.argv


_FAMILIES = (分款包裝, 生產耗料, 用量缺額, 原價折扣, 全品折扣, 支出反推, 明示期間, 換率反推)
觸發詞 = {'換率反推': {'gallon', 'each level', 'equal number'}, '明示期間': {'day', 'week', 'month'}, '支出反推': {'$',' dollars'}, '分款包裝': {'pack'}, '生產耗料': {'produce', 'make'},
          '用量缺額': {'still need'}, '原價折扣': {'discount'}, '全品折扣': {'discount'}}
_原族 = {'換率反推': '量綱鏈', '明示期間': '量綱鏈', '支出反推': '量綱鏈', '分款包裝': '量綱鏈', '生產耗料': '量綱鏈', '用量缺額': '差額', '原價折扣': '折扣', '全品折扣': '折扣'}
族來源 = {f.__name__: {'誰': '電腦Codex', '時間': '2026-12-04',
                       '依據': '#381 繼承缺口／' + _原族[f.__name__],
                       '實作': f.__name__} for f in _FAMILIES}


def 試(q):
    if not 暫解包開():
        return None
    words = q.lower()
    candidates = []
    for f in _FAMILIES:
        name = f.__name__
        if f'--不要繼承量綱{name}' in sys.argv or not any(t in words for t in 觸發詞[name]):
            continue
        result = f(q)
        if result:
            candidates.append((name, result))
    if candidates and len({r['value'] for _, r in candidates}) == 1:
        return candidates[0]
    return None
