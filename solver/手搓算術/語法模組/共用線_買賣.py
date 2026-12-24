# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
_買, _賣 = ('(?:buys?|bought|purchase[sd]?)', '(?:sells?|sold)')
_錢 = '(?:\\$ ?\\d|\\d[\\d.,]* dollars?\\b)'
_主 = '(?:[Tt]he [a-z]+(?: [a-z]+)?|[A-Z][a-z]+|he|she|it|they)'
_花問 = re.compile(f'How much(?: money)? (?P<助>does|did) (?P<主>{_主}) (?:pay|spend)(?: in total| altogether)?(?: (?:for|on|to buy) (?:the |all the )?[a-z]+)?\\?')
_收問 = re.compile(f'How much(?: (?P<收入>revenue)| money)? (?P<助>does|did) (?P<主>{_主}) (?:receive|take in|collect|bring in|(?(收入)(?:make|earn|get)|receive))(?: in total| altogether)?(?: (?:(?:from selling|for) (?:the |all the )?[a-z]+|(?:from|in) (?:the |its |his |her |their )?sales?))?\\?')
_賺問 = re.compile(f'How much money (?:does|did) (?P<主>{_主}) (?:make|earn)(?: in total| altogether)?\\?')
_率問 = re.compile('What (?:is|was) (?:the|his|her|its|their) (?:percent(?:age)? (?P<種甲>profit|loss)|(?P<種乙>profit|loss) percent(?:age)?|(?P<種丙>profit|loss) as a percent(?:age)?)(?: (?:of|based on|on) (?:the|his|her|its|their) (?:original |total )?(?:cost|purchase|buying)(?: price)?)?\\?')
_首 = re.compile(f'(?P<主>An? [a-z]+|The [a-z]+|[A-Z][a-z]+) {_買}\\b')
_賣接 = re.compile(f',? and (?:then |later |subsequently )?{_賣} (?=it\\b|them\\b|all\\b|the\\b|each\\b|every\\b|\\d)')
_賣句 = re.compile(f'(?P<主>{_主}|(?:(?:Later|Then|Next),? )?(?:He|She|It|They|he|she|it|they)) (?:then |later )?{_賣} (?=it\\b|them\\b|all\\b|the\\b|each\\b|every\\b|\\d)')

def _拆(句們: list[str]):
    m = _首.match(句們[0])
    if not m:
        return None
    主 = re.sub('^An? ', 'the ', m['主'])
    主 = 'the' + 主[3:] if 主.startswith('The ') else 主
    買, 賣 = ([], [])
    for s in 句們:
        if (k := _賣接.search(s)):
            前, 後 = (s[:k.start()] + '.', s[k.end():])
            動 = re.search(_賣, k[0])[0]
            段們 = [前, f'{主[0].upper() + 主[1:]} {動} {後}']
        else:
            段們 = [s]
        for t in 段們:
            有買, 有賣 = (bool(re.search(f'\\b{_買}\\b', t)), bool(re.search(f'\\b{_賣}\\b', t)))
            if 有買 and 有賣:
                return None
            if 有賣:
                g = _賣句.match(t)
                if not g or re.sub('^(?:later|then|next),? ', '', g['主'].lower()) not in (主.lower(), 'he', 'she', 'it', 'they') or (not re.search(_錢, t)):
                    return None
                賣.append(t)
            elif 有買:
                if not re.search(_錢, t) or ((t is not 段們[0] or s is not 句們[0]) and (not re.match(f'(?:{re.escape(主)}|He|She|It|They)\\b', t, re.I))):
                    return None
                買.append(t)
            elif re.search(_錢 + '|%', t):
                return None
    return (主, 買, 賣) if 買 else None

def _問(解, 句們, 子):
    r = 解(' '.join([*句們, 子])) or {}
    if r.get('判') != '答' or not re.fullmatch('-?\\d+(?:[./]\\d+)?', str(r.get('答'))):
        return None
    return (F(str(r['答'])), r)

def _不回頭(解):

    def 問(題):
        _深[0] += 1
        try:
            return 解(題)
        finally:
            _深[0] -= 1
    return 問

def _指回(賣: list[str], 買: list[str]) -> list[str] | None:
    出 = []
    for t in 賣:
        if (m := re.search(f'({_賣}) (\\d+) of (?:them|these|those|the [a-z]+)\\b', t)):
            名 = re.findall(f'\\b{_買} \\d+ ([a-z]+(?: [a-z]+)?) (?:for|at)\\b', ' '.join(買))
            if len(名) != 1:
                return None
            t = f'{t[:m.end(2)]} {名[0]}{t[m.end():]}'
        m = re.search(f'({_賣}) (it|them|all|the|each|every)\\b', t)
        if m:
            物 = re.search(f'\\b{_買} (an? [a-z]+(?: [a-z]+)?) for\\b', ' '.join(買))
            if m[2] != 'it' or not 物:
                return None
            t = t[:m.start(2)] + 物[1] + t[m.end(2):]
        出.append(t)
    return 出
_量問 = re.compile(f'How (?:many (?P<物>[a-z]+(?: [a-z]+)?)|much(?: money)?) (?P<助>does|did) (?P<主>{_主}) (?P<動>[a-z]+)(?: in total| altogether| in all)?\\?')
_回頭 = re.compile('\\b(?:rest|remaining|left|half|twice|as (?:many|much)|than|of (?:them|it|these|those)|%|percent|if|would|net)\\b|\\d/\\d', re.I)
_深 = [0]
_同問 = re.compile(f'How (?:many (?P<物>[a-z]+(?: [a-z]+)?)|much money) (?:does|did) (?P<主>{_主}) (?P<動>[a-z]+)(?P<粒> away| up)?(?P<時> (?:on|in|at|during) [A-Za-z ]+?)?(?: in total| altogether| in all)?\\?')
_幾人問 = re.compile('How many (?P<物>[a-z]+) (?P<動>[a-z]+) (?P<粒>off|on|away|out|in|up|down)(?: in total| altogether| in all)?\\?')
_不加 = re.compile("\\b(?:each|every|per|both|together|apiece|times|about|if|would|will|not|only|another|average)\\b|n't\\b", re.I)

def _同字(a: str, b: str) -> bool:
    import 共用線
    return 共用線._單數(a.lower()) == 共用線._單數(b.lower())

def _同動作(句們: list[str], m) -> F | None:
    import 詞形
    文 = ' '.join(句們)
    if _不加.search(文) or _回頭.search(文):
        return None
    原 = lambda w: 詞形.動詞原形(w.lower()) or w.lower()
    動, 主 = (m['動'], m['主'])
    g = re.match('(?P<主>An? [a-z]+|The [a-z]+|[A-Z][a-z]+) [a-z]+ ', 句們[0])
    首 = re.sub('^(?:An?|The) ', 'the ', g['主']) if g else None
    人們 = ({re.sub('^(?:An?|The) ', 'the ', x) for s in 句們 for x in re.findall('^(?:(?:An?|The) [a-z]+|[A-Z][a-z]+)(?= [a-z]+)', s)} | set(re.findall('(?:and|but|, while) ([A-Z][a-z]+)(?= [a-z]+)', 文))) - {'He', 'She', 'It', 'They', 'There', 'Then', 'Later', 'On', 'In', 'At'}
    if re.fullmatch('he|she|it|they', 主):
        if not 首 or len(人們) != 1 or (主 == 'they' and (not 首.endswith('s'))):
            return None
        主 = 首
    單一 = len(人們) == 1
    物 = (m['物'] or 'dollars').split()
    筆, 段時 = ([], None)
    for s in 句們:
        if not any((原(w) == 動 or re.fullmatch(f"{(動[:-1] if 動.endswith('e') else 動)}(?:ing|ed)", w) for w in re.findall('[a-z]+', s))):
            continue
        h = re.match('(?P<主>(?:An?|The) [a-z]+|[A-Z][a-z]+) (?:then |later |also )?(?=[a-z])', s)
        if not h:
            return None
        誰 = re.sub('^(?:An?|The) ', 'the ', h['主'])
        if 誰 in ('He', 'She', 'It', 'They'):
            if not 單一:
                return None
            誰 = 首
        現動 = 現物 = None
        for 段 in re.split(',? (?:and|but) (?:then |later |also )?|, (?:then )?', s[h.end():].rstrip('.')):
            if (換 := re.match('(?P<主>[A-Z][a-z]+) (?=[a-z]+ )', 段)):
                誰, 段, 單一 = (換['主'], 段[換.end():], False)
            k = re.fullmatch('(?:(?P<動>[a-z]+) (?:away |up )?)?\\$?(?P<n>\\d+(?:\\.\\d+)?)(?: (?P<多>more|extra|new))?(?P<物>(?: (?!on\\b|in\\b|at\\b|to\\b|for\\b|from\\b|during\\b|with\\b|of\\b)[a-z]+){0,3})(?P<尾> (?:on|in|at|to|for|from|during|with|away|up)\\b.*)?', 段)
            if not k and (首詞 := re.match('[a-z]+', 段)) and (原(首詞[0]) != 動) and 詞形.動詞原形(首詞[0]) and (not any((原(w) == 動 for w in re.findall('[a-z]+', 段)))):
                現動 = 首詞[0]
                continue
            if not k or (k['尾'] and re.search('\\d', k['尾'])):
                return None
            if k['多'] == 'more' and re.search('\\b(?:on|in|at|during) ', k['尾'] or '') and (len(re.findall('\\d+', 文)) > 1):
                return None
            現動 = k['動'] or 現動
            現物 = k['物'].split() or 現物
            if not 現動:
                return None
            if 原(現動) != 動:
                continue
            if 誰 != 主:
                if 單一:
                    return None
                continue
            名 = 現物 or (['dollars'] if '$' in 段 else None)
            if not 名:
                return None
            if not _同字(名[-1], 物[-1]):
                import 單位換算
                甲, 乙 = (單位換算.單位(w) or 單位換算.單位(w.rstrip('s')) for w in (名[-1], 物[-1]))
                if 甲 and 乙 and (甲.dim == 乙.dim):
                    return None
                continue
            if len(物) == 2 and 物[0] not in 名:
                continue
            筆.append((F(k['n']), k['尾'] or ''))
    if m.groupdict().get('時'):
        時 = m['時'].strip().lower()
        筆 = [x for x in 筆 if re.search(f'(?:^|\\s){re.escape(時)}\\b', x[1].lower())]
        if len(筆) != 1:
            return None
    return sum((x[0] for x in 筆)) if 筆 else None

def _幾人做(句們: list[str], m) -> F | None:
    文 = ' '.join(句們)
    import 詞形
    if _不加.search(文) or _回頭.search(文):
        return None
    原 = lambda w: 詞形.動詞原形(w) or w
    筆, 現物 = ([], None)
    for k in re.finditer('\\b(\\d+)(?: more)? (?:([a-z]+) )?([a-z]+) (off|on|away|out|in|up|down)\\b', 文):
        現物 = k[2] or 現物
        if 原(k[3]) == 原(m['動']) and k[4] == m['粒'] and 現物 and _同字(現物, m['物']):
            筆.append(F(k[1]))
    次 = sum((1 for k in re.finditer('\\b([a-z]+) (off|on|away|out|in|up|down)\\b', 文) if 原(k[1]) == 原(m['動']) and k[2] == m['粒']))
    return sum(筆) if 筆 and 次 == len(筆) else None
_還要做 = re.compile(f'How (?:many|much) [a-z ]*?(?:does|did|do) {_主} still have (?:left )?to [a-z]+(?: [a-z ]+)?\\?')
_分數字 = re.compile('\\b(?:half|quarter|third)\\b|\\d/\\d|%')

def _樹不算(句們: list[str], 解) -> dict | None:
    import 指揮前置
    _深[0] += 1
    try:
        r = 解(' '.join(句們)) or {}
    finally:
        _深[0] -= 1
    if r.get('判') == '答' and 指揮前置.答者(r) in 指揮前置.舊路答者:
        return {'判': '拒', '答': None, '因': '【漏讀】事實表讀不全，後備讀者只用到一部分的數', '表': '', '類': '漏讀', '來源': '共用線·同一個動作'}
    return r
_原有 = re.compile('(?P<主>[A-Z][a-z]+|(?:An?|The) [a-z]+) (?:has|had) \\$?(?P<n>\\d+(?:\\.\\d+)?)(?: dollars)?\\.')
_剩下 = re.compile('\\b(?:has|had|have) \\$?(?P<n>\\d+(?:\\.\\d+)?)(?: dollars)? left\\b')
_多少錢問 = re.compile(f'How much(?: money)? (?:does|did) (?:{_主} (?:spend|pay)|(?:the|it) ?[a-z]* cost)(?: (?:for|on) (?:the |it)?[a-z]*)?\\?')

def _花掉(句們: list[str]) -> F | None:
    文 = ' '.join(句們)
    甲, 乙 = (_原有.match(句們[0]), _剩下.search(文))
    if not (甲 and 乙) or len(re.findall('\\d+(?:\\.\\d+)?', 文)) != 2 or F(乙['n']) > F(甲['n']) or re.search('\\b(?:earn|find|found|got|receiv|gave|give|lost|lose|half)', 文):
        return None
    return F(甲['n']) - F(乙['n'])
_錢數 = re.compile('\\$(\\d+(?:\\.\\d+)?)|(\\d+(?:\\.\\d+)?) dollars?')
_買字, _賣字 = (re.compile('\\b(?:buys?|bought|purchase[sd]?|costs?|pa(?:ys?|id)|orders?|ordered)\\b', re.I), re.compile('\\b(?:sells?|sold|resells?|resold)\\b', re.I))

def _每個賺(句們: list[str]) -> tuple | None:
    import 共用線
    身, 問 = (' '.join(句們[:-1]), 句們[-1])
    if not re.search('\\bprofit\\b', 問) or re.search('\\b(?:percent|percentage|rate|margin|if|more|than)\\b|%|\\d', 問) or re.search('\\b(?:half|rest|other|remaining|broken|tax|fee|rent|discount|except|only|dozen|pack|box|twice|more|less|than|gives?|gave|lost|unsold)\\b|%|\\d/\\d', 身):
        return None
    價 = {'買': [], '賣': []}
    每 = False
    for 段 in re.split('(?<=\\.)\\s+|,? (?:and|but|then) |, ', 身):
        錢 = [F(a or b) for a, b in _錢數.findall(段)]
        買, 賣 = (_買字.search(段), _賣字.search(段))
        if not 錢:
            continue
        if len(錢) != 1 or bool(買) == bool(賣) or (not re.search('\\b(?:each|apiece|every|per|a piece|one)\\b', 段, re.I) and (not 每)):
            return None
        每 = bool(re.match('(?:Each|Every|One|An?)\\b', 段)) and (not 段.endswith('.'))
        價['買' if 買 else '賣'].append(錢[0])
    件 = {x for x in re.findall('\\b\\d+(?:\\.\\d+)?\\b', _錢數.sub(' ', 身))}
    if len(價['買']) != 1 or len(價['賣']) != 1 or len(件) != 1:
        return None
    賺 = 價['賣'][0] - 價['買'][0]
    if 賺 < 0:
        return None
    一個 = re.search('\\b(?:each|per|every|one)\\b', 問)
    n = F(1) if 一個 else F(件.pop())
    return (n * 賺, f"{共用線._寫(n)} 個 ×（賣 {共用線._寫(價['賣'][0])} − 買 {共用線._寫(價['買'][0])}）")
_問某樣 = re.compile('^How much do (?:the|these|those) (?P<x>[a-z]+s(?:(?:, | and |, and )(?:the )?[a-z]+s?)*) cost(?: in total| altogether)?\\?$')

def _沒提到(句們: list[str]) -> dict | None:
    if not (m := _問某樣.fullmatch(句們[-1])):
        return None
    價 = [w for s in 句們[:-1] for w in re.findall('\\b\\d+ (?:[a-z]+ )?([a-z]+) (?:at|for) \\$?\\d+(?:\\.\\d+)?(?: dollars?)? each\\b', s)]
    import 世界事實
    import 問句讀法
    單 = 世界事實._單
    有 = {單(w) for s in 句們[:-1] for w in re.findall('[a-z]+', s.lower())} | {單(w) for w in 問句讀法.載().get('總稱') or []}
    缺 = [x for x in re.split('(?:,? and |, )(?:the )?', m['x']) if 單(x) not in 有 and (not any((世界事實._上位含(w, 單(x)) for w in 價)))]
    if len(價) < 2 or not 缺:
        return None
    return {'判': '拒', '答': None, '因': f"【規則守門】題裡沒有 {'、'.join(缺)}，標價的是 {'、'.join(價)}", '表': '', '類': '規則守門', '來源': '共用線_買賣'}

def _省多少(句們: list[str]) -> dict | None:
    if not re.fullmatch('How much(?: money)? (?:does|did|do|will) [A-Za-z ]+ save(?: in total| altogether)?\\?', 句們[-1]):
        return None
    import 描述展開
    import 交模擬算
    import 共用線
    折 = [k for s in 句們[:-1] if (k := 描述展開._折.match(s.rstrip('. ')))]
    if not 折:
        return None
    帳 = 描述展開.展開帳(句們[:-1])
    記 = [m for _, _, x in 帳 if (m := re.fullmatch('第 (\\d+) 句的單價 (\\S+) → (\\S+)（每個.*）', x))]
    拒 = {'判': '拒', '答': None, '因': '【規則守門】問省多少，折扣對不上唯一一樣東西', '表': '', '類': '規則守門', '來源': '共用線_買賣'}
    if len(折) != 1 or len(記) != 1:
        return 拒
    件 = [m for x in 帳[int(記[0][1]) - 1][1] for m in re.finditer('\\b(\\d+) (?:[a-z]+ )?[a-z]+ (?:at|for) (\\S+) dollars', x) if m[2] == 記[0][3]]
    if len(件) != 1 or len(re.findall('\\d+', ' '.join(句們[:-1]))) != 3:
        return 拒
    表 = f'名 物1 = dollar ; 可分\n量 件 = {件[0][1]}\n量 折前 = {記[0][2]}\n量 折後 = {記[0][3]}\n量 每個省 = ?\n量 省 = ?\nt1 比較(折前, 折後, 物1, 差 每個省)\nt1 率(省, 件, 物1, 每個省)\n問 省\n'
    r = 交模擬算.算一張表(表)
    return 共用線._成({}, r['值'], '省', 記[0][0]) if r.get('判') == '答' else 拒

def 答(題: str, 解) -> dict | None:
    import 共用線
    import 題文正規
    if _深[0]:
        return None
    句們 = [s.strip() for s in 題文正規.切句(題.strip())]
    if len(句們) < 2:
        return None
    import 一輪事件
    import 幾段合成
    import 共用線_同一堆
    import 共用線_價目
    import 共用線_到貨
    if (r := 一輪事件.答(句們)):
        return r
    if (r := 幾段合成.答(句們)):
        return r
    if (r := 共用線_同一堆.答(句們, 解)):
        return r
    if (賺 := _每個賺(句們)) is not None:
        return 共用線._成({}, 賺[0], '每個賺', 賺[1])
    if (r := 共用線_到貨.答(句們)):
        return r
    if (r := 共用線_價目.答(句們, 解)):
        return r
    if (r := _沒提到(句們)):
        return r
    if (r := _省多少(句們)):
        return r
    if (r := 一輪事件.沒讀懂(句們)):
        return r
    if _多少錢問.fullmatch(句們[-1]) and (v := _花掉(句們[:-1])) is not None:
        return 共用線._成({}, v, '花掉', '原有 − 剩下')
    問 = re.sub('^How much d', 'How much money d', 句們[-1])
    for 式, 算 in ((_同問, _同動作), (_幾人問, _幾人做)):
        if (m := 式.fullmatch(問)) and (not (m['動'] in ('have', 'need', 'want', 'make', 'get', 'pay', 'cost') and (not m['物']))) and (m['動'] not in ('have', 'need', 'want')) and ((v := 算(句們[:-1], m)) is not None):
            return 共用線._成({}, v, '同一個動作', f"{m['動']} 的每一筆相加")
    if _還要做.fullmatch(句們[-1]) or ((m := _量問.fullmatch(問)) and any((_分數字.search(s) and re.search('\\band \\$?\\d', s) and re.search(f"\\b{re.escape(m['動'][:3])}", s) for s in 句們[:-1]))):
        return _樹不算(句們, 解)
    if (m := re.fullmatch('How much (?:does|did|do) the [a-z]+ cost(?: (?:[Tt]he [a-z]+|[A-Z][a-z]+|him|her|them|it))?(?: in total| altogether)?\\?', 句們[-1])) and re.search('\\b(?:sells?|sold)\\b', ' '.join(句們[:-1])) and (拆 := _拆(句們[:-1])) and 拆[1] and 拆[2]:
        句們 = [*句們[:-1], f'How much did {拆[0]} spend?']
    if _賺問.fullmatch(句們[-1]) and (拆 := _拆(句們[:-1])) and 拆[1] and 拆[2] and (r := _問(_不回頭(解), 句們, '')):
        花 = _問(解, 拆[1], f'How much money did {拆[0]} spend?')
        得 = _問(解, _指回(拆[2], 拆[1]) or ['-'], f'How much money did {拆[0]} receive?')
        if 花 and 得 and (r[0] == 花[0] + 得[0]):
            return {'判': '拒', '答': None, '因': '【漏讀】買的錢和賣的錢混在一起加', '表': '', '類': '漏讀', '來源': '共用線·買賣'}
    花, 收, 率 = (_花問.fullmatch(句們[-1]), _收問.fullmatch(句們[-1]), _率問.fullmatch(句們[-1]))
    if not (花 or 收 or 率) or not (拆 := _拆(句們[:-1])):
        return None
    主, 買, 賣 = 拆
    if not 賣 and (not (花 and re.search('\\bpay\\b', 句們[-1]))):
        return None
    if (花 or 收) and (花 or 收)['主'].lower() not in (主.lower(), 'he', 'she', 'it', 'they'):
        return None
    助, 花子 = ('did', 'spend') if re.search('\\b(?:bought|purchased)\\b', 買[0]) else ('does', 'spend')
    if 收:
        賣 = _指回(賣, 買)
        得 = next((x for 動 in ('receive', 'earn', 'get') if (x := _問(解, 賣, f'How much money {助} {主} {動}?'))), None) if 賣 else None
        說 = '收的錢'
    else:
        得 = _問(解, 買, f'How much money {助} {主} {花子}?')
        說 = '花的錢'
    if not 得:
        return None if 率 or (not 賣 and (not 收)) or (收 and (not 拆[2])) else {'判': '拒', '答': None, '因': f'【漏讀】買賣題只問{說}，這邊單獨答不出', '表': '', '類': '漏讀', '來源': '共用線·買賣'}
    值, r = 得
    if not 率:
        return 共用線._成(r, 值, '買賣', f'只看{說}')
    種 = 率['種甲'] or 率['種乙'] or 率['種丙']
    利 = _問(解, 句們[:-1], f"How much {('profit' if 種 == 'profit' else 'money')} {助} {主} {('make' if 種 == 'profit' else 'lose')}?")
    if not 利 or 利[0] <= 0 or 值 <= 0:
        return None
    出 = 共用線._成(利[1], 利[0] / 值 * 100, '買賣', f'{種} {共用線._寫(利[0])} ÷ 成本 {共用線._寫(值)}')
    出['單位'] = '%'
    return 出
