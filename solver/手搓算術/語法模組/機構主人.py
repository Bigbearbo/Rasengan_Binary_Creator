# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
_表 = None

def _載():
    global _表
    if _表 is None:
        _表 = json.loads((Path(__file__).parent / '英文階梯' / '概念表_分' / '機構主人.json').read_text(encoding='utf-8'))
    return _表

def 是機構(名: str) -> bool:
    return 名.lower() in _載()['機構']

def 是店(名: str) -> bool:
    return (名.lower().split() or [''])[-1] in _載()['機構']

def _式(L):
    return '(?:' + '|'.join(sorted(map(re.escape, L), key=len, reverse=True)) + ')'
_介 = 'in|out|over|away|home|behind|off|up|back|down'

def _判向(原: str, 附們: list, 自己: bool, 到: bool, 別: bool, 表, 新的: bool=False) -> str | None:
    片 = 表['自己人片語' if 自己 else '外人片語']
    for 附 in 附們:
        for 向 in ('得', '失'):
            if f'{原} {附}' in 片[向]:
                return 向
    if 到:
        return '得'
    if 別 and 自己:
        return '失'
    進 = 表['進出字']
    if 自己 and 新的 and 附們 and any((附 in 進['失'] for 附 in 附們)) and (原 not in 表['送走']):
        return None
    if 附們 and 原 not in 進['例外得']:
        for 向 in ('得', '失'):
            if any((附 in 進[向] for 附 in 附們)):
                return 向
    if 自己:
        return '得' if 原 in 表['自己人得'] else None
    if 別 and 原 in 表['送走']:
        return '失'
    if 原 in 表['外人給'] and 原 != 'give':
        return '得'
    return '失' if 原 in 表['外人拿'] else None
_時頭 = '(?:On|In|At|This|That|Then|Later|Next|After|Before|Yesterday|Today|During|By|All|Earlier|Afterward|Afterwards)'

def _主動(x: str) -> str:
    m = re.match("^(?P<頭>(?:[A-Z][a-z]+(?: [a-z]+){0,2}, )?)(?:(?:[Aa]nother|[Aa]bout|[Tt]hen) )?(?P<n>\\d+)(?P<物>(?: [a-z-]+){0,4}?) (?:was|were|got) (?:then |later |also )?(?P<v>[a-z]+)(?P<附>(?: (?:up|out|in|away|off))?) by (?P<主>(?:the|an?|its|some|two|three)? ?[A-Za-z][A-Za-z' -]*?)(?P<尾>(?: (?:in|on|at|during|before|after|this|that|yesterday|today)\\b[^\\d]*)?)$", x)
    import 詞形
    if not m or (詞形.動詞還原(m['v']) or ('', ''))[1] not in ('過', '分', '原'):
        return x
    過 = 詞形.動詞變化(詞形.動詞原形(m['v'])).get('過') or m['v']
    return f"{m['頭']}{m['主'].strip()} {過}{m['附']} {m['n']}{m['物'] or ' more'}{m['尾']}"

def _拆事(s: str) -> list:
    串 = _式(_載()['串句字'])
    主 = "(?:(?:the|an?|some|its|this|today|morning|afternoon|evening|early|weekend) )*[A-Za-z][A-Za-z'-]*(?: [a-z][a-z'-]*){0,4}?"
    段 = [x for x in re.split(f',? (?:{串}) (?:then )?(?=\\d+ [a-z]+ [a-z]+|{主} [a-z]+(?: [a-z]+){{0,2}} \\d)|, (?={主} [a-z]+(?: [a-z]+){{0,2}} \\d)', s.rstrip('.! ')) if x and x.strip()]
    出 = []
    for x in 段:
        x = _主動(x)
        if 出 and (not re.search('\\d', 出[-1])) and re.match(_時頭 + '\\b', 出[-1]):
            出[-1] += ', ' + x
        else:
            出.append(x)
    return 出
_介後 = '(?:from|to|into|onto|for|at|in|on|by|before|after|during|out|away|back|home|over|off|off-site|around|across|along|among|and|with|inside|while|yesterday|today|early|late|again)\\b'

def _是那種(右: str, 物: str, 表):
    m = re.match(f' (?:of (?:the |these |those |them\\b ?))?(?:(?:more|new|extra|additional) )?{re.escape(物)}\\b', 右) or re.match(' of (?:them|these|those)\\b', 右)
    if m:
        return (True, 右[m.end():])
    m = re.match(f'(?: more| extra)?(?=$|[,.]| {_介後})', 右)
    if m:
        return (True, 右[m.end():])
    詞 = 物.split()
    m = re.match(f' (?:of (?:the|these|those|its) )?(?P<修>(?:[a-z-]+ ){{0,4}}?)(?:{re.escape(詞[-1])}|ones)\\b(?!-)', 右)
    if m and re.search(' ones$', m.group()) and (not re.search(f'\\b{_介後}', m['修'])):
        return (True, 右[m.end():])
    if not m or re.search(f'\\b{_介後}', m['修']):
        return (False, 右)
    for w in m['修'].split():
        if len(詞) > 1 and w not in 詞 and (w not in 表['狀態詞']['字']) and (not re.search('(?:ed|en|ly)$', w)):
            return (False, 右)
    return (True, 右[m.end():])

def _兩種合計(後: str) -> bool:
    return bool(re.match(',? (?:and|or) (?:[a-z-]+ ){0,2}[a-z-]+s[.]?$', 後))

def _別的東西(右: str, 物: str, 表) -> bool:
    import 詞形
    m = re.match('((?: [a-z-]+){1,4}?)(?= (?:from|to|into|onto|for|at|in|on|by|before|after|outside|inside|beside|near|with|along|under|over|across)\\b|$|[,.])', 右)
    if not m or re.search('\\b(?:of|ones|more)\\b', 右[:m.end() + 4]):
        return False
    甲, 乙 = (詞形.幹(m[1].split()[-1]) or '', 詞形.幹(物.split()[-1]) or '')
    if not m[1].endswith('s') or not 甲 or 甲 in 表['泛指詞']['字'] or (甲 == 乙) or 乙.endswith(甲) or (甲 in [詞形.幹(w) for w in 物.split()]):
        return False
    import 大類小類
    if 大類小類._是一種(甲, 乙) or 大類小類._是一種(乙, 甲):
        return False
    try:
        from 詞網帳 import wn
        return bool(wn.synsets(甲, wn.NOUN)) and (not set(wn.synsets(甲, wn.NOUN)) & set(wn.synsets(乙, wn.NOUN)))
    except Exception:
        return False

def _找件(段: str, 物: str, 表):
    數 = list(re.finditer('\\d+', 段))
    if len(數) != 1:
        return None
    左, 右 = (段[:數[0].start()].rstrip(), 段[數[0].end():])
    是, 後 = _是那種(右, 物, 表)
    m = re.match(f"^(?:{_時頭}\\b[^,]*, |(?:Then|Later|Next|Finally|Today|Yesterday|today|yesterday|later) )?(?P<主>(?:(?:[Tt]he|[Aa]n?|[Ss]ome|[Ii]ts) )?[A-Za-z][A-Za-z' -]*?)(?: (?:then|later|also|[a-z]+ly))? (?P<v>[a-z]+)(?: (?P<p>{_介}|(?<=left )with|(?<=leaves )with|(?<=leave )with))?(?: and (?:then )?(?P<v2>[a-z]+)(?: (?P<p2>{_介}))?)?(?: (?:about|the|its|their|all|another))?$", 左)
    if not 是 or not m or _兩種合計(後):
        return None
    return (m['主'], [(m['v'], m['p'])] + ([(m['v2'], m['p2'])] if m['v2'] else []), 數[0].group(), 後)

def 照題(題: str):
    import 不動句
    import 詞形
    import 題文正規
    from 每句出事實 import _外人向, _方向
    表 = _載()
    句們 = 題文正規.切句(re.sub(',? (?:so |and |then |now )?how many (?=[a-z -]+? (?:do|does|did|are|were|remain(?:s|ed)?|was|stayed|could)\\b)', '. How many ', 題) if re.search('[a-z],? (?:so |and |then |now )?how many ', 題) else 題)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return (題, None)
    機, 問 = (_式(表['機構']), 句們[-1])
    名式 = f"(?P<名>(?:The |An? |Our )?(?:[A-Za-z][A-Za-z']* ){{0,4}}?(?P<機>{機}))"
    問物 = re.match('(?i)how many ([a-z][a-z -]*?) (?:do|does|did|are|were|remain(?:s|ed)?|was|stayed|could)\\b', 問)
    if not 問物 or re.search(f'%|(?i:\\b(?:another|different|other|second|nearby|neighboring|each|every|per) {機}\\b)|\\b(?:than|some|half|each [a-z]+ (?:gets|got|has|had))\\b', ' '.join(句們[:-1])):
        return (題, None)
    物 = 問物[1].lower()
    件們 = [x for s in 句們[:-1] for x in _拆事(s)]
    if len(件們) < 2:
        return (題, None)
    首 = re.sub(f'^{_時頭}\\b[^,\\d]*, (\\w)', lambda k: k[1].upper(), 件們[0])
    平動 = '(?!(?:not|never|will)\\b)[a-z]+'
    起動 = _式(表['起始動詞'] + 表['起始片語'])
    m = re.match(f'^{名式} (?:(?:starts?|started|opens?|opened|begins?|began) the [a-z]+ with|{起動}|(?P<別動>{平動})) (?P<n>\\d+)(?P<右>.*)$', 首, re.I) or re.match(f'^There (?:are|were) (?P<n>\\d+) (?P<右>{re.escape(物)}) (?:at|in) {名式}\\b.*$', 首, re.I)
    if not m or not (首.startswith('There') or _是那種(m['右'], 物, 表)[0]):
        return (題, None)
    if _兩種合計(_是那種(m['右'], 物, 表)[1]):
        return (題, None)
    if not 首.startswith('There') and m['別動'] and (m['別動'].lower() in _方向() or m['別動'].lower() in _外人向()) and (詞形.動詞原形(m['別動']) not in ('grow', 'collect')):
        return (題, None)
    餘數 = [首[k.end():] for k in re.finditer('\\d+', 首)][1:]
    if any((_是那種(x, 物, 表)[0] for x in 餘數)) or (餘數 and (not re.search('\\b(?:and|beside|near|alongside|along with|next to|beneath|with|behind)\\b[^\\d]*\\d', 首))):
        return (題, None)
    種 = m['機'].lower()
    身名 = re.sub('(?i)^(?:The|An?|Our) ', '', m['名'])
    身詞 = 身名.split()
    if any((w[0].islower() for w in 身詞[:-1])) and any((w[0].isupper() for w in 身詞)):
        return (題, None)
    前詞 = {x.lower() for x in re.findall(f"(?i)\\b([a-z']+) {re.escape(種)}\\b", 題)} - {'the', 'our', 'a', 'an'} - {w.lower() for w in 身詞}
    專 = ' ' in 身名
    尾名 = [' '.join(身詞[k:]) for k in range(len(身詞) - len(種.split()))]
    本 = f"(?:{('(?:[Tt]he )?' + re.escape(身名) + '|' if 專 else '')}(?:[Tt]he|[Oo]ur|[Ii]ts) {_式([*尾名, 種, *表['泛稱']])})(?!')\\b"
    if not re.search(本, 問) or 前詞 & {'west', 'east', 'north', 'south', 'new', 'old', 'larger', 'smaller', 'big', 'small'}:
        return (題, None)
    問餘 = re.sub(本, '', 問[問物.end():])
    if re.search(f"\\b(?:{_式(表['自己人'])}|buy|sell|make|bake|rescue|give|pick|print|build|get|use|first|originally|start|begin)\\b", 問餘, re.I):
        return (題, None)
    人 = _式(表['自己人'])
    主人 = re.compile(f'^(?:(?:the|an?|its|some) )?(?:[a-z]+ )?{人}(?: members?)?$', re.I)
    新, 有事 = ([f"The {種} had {m['n']} {物}."], 專 or 首.startswith('There') or len(件們) > len(句們) - 1)
    for 段 in 件們[1:]:
        if not re.search('\\d', 段):
            if re.search('(?i)\\b(?:rest|all|half|remaining|both|every|some|several|many|a few|a number)\\b', 段):
                return (題, None)
            import 字義
            import 自己翻倍
            if 自己翻倍.是(段):
                return (題, None)
            if 字義.誰進出(段, 問, 題):
                return (題, None)
            continue
        if re.match('(?:Each|Every)\\b', 段) or re.search('\\b(?:contains?|holds?)\\b', 段):
            return (題, None)
        if re.search(f'\\d (?:[a-z-]+ ){{0,3}}?{re.escape(物.split()[-1])},? (?:and|or) (?:[a-z-]+ ){{0,2}}[a-z-]+s$', 段):
            return (題, None)
        g = _找件(段, 物, 表)
        if not g and (自動 := re.match('(?:Then )?\\d+ (?:of the )?([a-z]+) [a-z]+', 段)) and (詞形.幹(自動[1]) == 詞形.幹(物.split()[-1])):
            return (題, None)
        if not g and len(re.findall('\\d+', 段)) == 1 and _別的東西(段[re.search('\\d+', 段).end():], 物, 表):
            有事 = True
            continue
        擦 = None if g else re.match(f"^(?:[A-Za-z' -]+?) (?P<v>[a-z]+) (?:the|their|its) [a-z]+ (?:on|of|for|in) \\d+", 段)
        if 擦 and 不動句._是不動(詞形.動詞原形(擦['v']) or '', None, 段):
            有事 = True
            continue
        if not g:
            return (題, None)
        主, 動們, 個數, 後 = g
        g = {'v': 動們[0][0], 'p': 動們[0][1], 'n': 個數}
        if len(動們) > 1 and _方向().get(動們[0][0]) is None:
            g.update(v=動們[1][0], p=動們[1][1])
        if re.search('\\b(?:put|puts|return|returns|returning|place|places|roll|rolls) (?:them|all of them|every [a-z]+) (?:back|down)|\\breturning (?:all|them)', 後 + ' ' + 段):
            有事 = True
            continue
        原 = 詞形.動詞原形(g['v']) or g['v']
        主詞們 = re.sub('(?i)^(?:the|an?|some|its) ', '', 主).lower().split()
        本人 = bool(re.fullmatch(本, 主))
        限 = 表['只在這裡算自己人'].get(主.split()[-1].lower())
        記號 = bool(re.search(f"(?i)\\b(?:{_式(表['自己人記號']['字'])}|{re.escape(種)}'s)\\b [a-z]", 主))
        別家 = any((re.fullmatch(機, w, re.I) and w != 種 for w in 主詞們[:-1]))
        光著 = len(主詞們) == 1 or 主詞們[-1] not in 表['要光著說才算自己人']['字']
        自己 = 本人 or 記號 or (bool(主人.match(主)) and (not 限 or 種 in 限) and (not 別家) and 光著)
        if 原 in ('have', 'own', 'be', 'need', 'want', 'plan', 'order') or re.search('\\b(?:will|not|never)\\b', 段):
            return (題, None)
        片語 = {x for k in ('自己人片語', '外人片語') for 向 in ('得', '失') for x in 表[k][向]}
        if 原 in 表['擺放']['字'] and (not re.search(f'\\bto (?!{本})', 後)):
            if re.search('\\d+ of (?:them|these|those|the|its)\\b', 段):
                有事 = True
                continue
            if (自己 or not 別家) and re.search('\\d+ (?:(?:[a-z-]+ ){0,3}ones|(?:[a-z-]+ )?more|more|new|extra|fresh|spare|additional)\\b', 段):
                有事 = True
                新.append(f"The {種} got {g['n']} {物}.")
                continue
            return (題, None)
        if 原 in 表['同處搬'] and re.search(f'\\b(?:inside|of|in|around|within) {本}', 後) or (f"{原} {g['p']}" not in 片語 and 不動句._是不動(原, g['p'], 段) and (not re.match(' (?:in|on)?to ', 後))):
            有事 = True
            continue
        if 自己 and (not 本人) and (原 in ('buy', 'purchase')) and (主.split()[-1].lower() in 表['買了不一定歸機構']):
            return (題, None)
        附 = re.match(f'((?: (?:{_介})(?= (?:to|from|on|at|for|before|after|during|{_介})\\b|$))*)', 後)[1].split()
        到 = bool(re.search(f'\\b(?:in)?to {本}', 後)) or (原 in ('drop', 'leave', 'return', 'deliver') and bool(re.search(f'\\bat {本}', 後)))
        到 = 到 or (not 自己 and bool(re.search(f'\\bto (?:the|its) {人}\\b', 後)))
        從本 = bool(re.search(f'\\bfrom {本}', 後))
        別 = bool(re.match(f'(?: (?:{_介}))* (?:on)?to (?!{本})(?:the |an? |another |his |her |their |[a-z]+s\\b|[A-Z])', 後)) and (not 到)
        頭 = re.escape(主詞們[-1])
        前文 = ' '.join(件們)[:' '.join(件們).find(段)]
        if not 自己 and (not 從本) and (not 到) and re.search(f'(?i)\\b(?:to|for) (?:an?|the|another) (?:[a-z]+ )?{頭}\\b', 前文) and (not (原 in ('return', 'bring') or (原 in ('send', 'give') and 'back' in 段))):
            有事 = True
            continue
        if not 自己 and (not 從本) and re.match('(?i)the ', 主) and re.fullmatch(機, 主詞們[-1], re.I) and (not re.search(f'(?i)\\b(?:an?|another|the) (?:[a-z]+ )?{頭}\\b', 前文)):
            return (題, None)
        if not 自己 and (not 從本) and (別 and 原 in 表['外人給'] + ['deliver', 'bring', 'send', 'carry'] or re.search('\\bat home\\b|\\b(?:his|her|their) own\\b', 後)):
            return (題, None)
        向 = '失' if 從本 else _判向(原, [x for x in [g['p'], *附] if x and x != 'back'] + (['back'] if 'back' in [g['p'], *附] else []), 自己, 到, 別, 表, bool(re.search('\\d+ (?:[a-z-]+ ){0,2}?(?:fresh|new|more|extra|additional)\\b', 段)))
        if 向 is None and (not 本人) and (原 in ('donate', 'contribute')):
            向 = '得'
        if 向 is None and (not 別):
            向 = '得' if 原 in 表['誰做都一樣']['得'] else '失' if 原 in 表['誰做都一樣']['失'] else None
        if 向 is None:
            片 = f"{g['v']} {g['p']}" if g['p'] else g['v']
            向 = _方向().get(片) or _方向().get(g['v']) if 自己 else _外人向().get(g['v'])
        if not 自己 and (not 從本) and (原 in ('buy', 'purchase')) and re.search('\\bfrom\\b', 後):
            return (題, None)
        if re.search(f'^ into (?!{本})', 後):
            return (題, None)
        if any((f'{原} {x}' in 表['不敢判的片語'] for x in [g['p'], *附] if x)) or (自己 and 別 and (原 in 表['自己人得'] or re.search('\\b(?:inside|within|in) (?:the|its)\\b', 後))):
            return (題, None)
        if 向 not in ('得', '失'):
            return (題, None)
        有事 = 有事 or not 本人
        新.append(f"The {種} {('got' if 向 == '得' else 'lost')} {g['n']} {物}.")
    return (' '.join(新 + [f'How many {物} does the {種} have now?']), 種) if 有事 else (題, None)
_店 = '(?:store|shop|stand|stall|market|booth|kiosk|cart|truck|bar|factory|farm|plant|school|class|center|studio|salon|parlor|house|company|rental|dealership|dealer|seller|vendor|maker|club|show|park|museum)'

def _列們() -> dict:
    表 = _載()
    if '提供_開' not in 表:
        表['提供_開'] = {x.strip().lower(): v for k, v in 表.get('提供什麼', {}).items() if k != '說明' for x in k.split(',')}
    return 表['提供_開']

def 提供什麼(名: str):
    import 詞形
    低 = re.sub('^(?:the|an?|his|her|their|its|our|local|this|that) ', '', 名.lower()).strip()
    表 = _列們()
    字 = 低.split()
    for k in range(len(字)):
        if (v := 表.get(' '.join(字[k:]))) is not None or (v := 表.get(' '.join([*字[k:-1], 詞形.幹(字[-1]) or 字[-1]]))) is not None:
            return [x.removeprefix('上:') for x in v if not x.startswith('怎:')] + (['person'] if {'怎:看', '怎:住', '怎:教', '怎:修'} & {*v} else []) + (['ticket'] if '怎:看' in v else [])
    m = re.fullmatch(f'(?:.* )?([a-z]+) {_店}s?', 低) or re.fullmatch('(?:.* )?([a-z]+?)(?:store|shop)s?', 低)
    if not m:
        return None
    if m[1].endswith('ing') and re.search('(?:school|class|studio|center|club)s?$', 低):
        return ['lesson', 'class', 'student']
    if m[1] in ('department', 'general', 'convenience', 'corner', 'local', 'big', 'small', 'new', 'old', 'gift', 'thrift', 'discount', 'online', 'grocery', 'variety'):
        return []
    return [詞形.幹(m[1]) or m[1]]

def _是它提供的(物: str, 提: list) -> bool:
    import 大類小類
    import 詞形
    詞 = [詞形.幹(w) or w for w in re.findall('[a-z]+', 物.lower())]
    頭們 = {詞[-1], *([詞[詞.index('of') - 1]] if 'of' in 詞[1:] else [])}
    return any((h in _載()['泛指詞']['字'] or h == p.split()[-1] or 大類小類._是一種(h, p.split()[-1]) or 大類小類._是一種(p.split()[-1], h) for h in 頭們 for p in 提))

def 補東西(題: str) -> str:
    import 分開說
    import 基本
    import 螺旋語 as 語
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    問錢 = re.match('(?i)how (?:much|many dollars)\\b.*\\b(?:pay|pays|spend|spends|spent|cost|earn|make|collect)\\b', 問)
    if not 身 or not 題.isascii() or (not 問錢 and (not (m := re.match('(?i)how many (?:more |fewer )?((?:[a-z-]+ ){0,3}?[a-z-]+)(?= (?:do|does|did|are|were|is|was|will|can|could|have|has|had|remain\\w*|left)\\b)', 問)))):
        return 題
    物 = '' if 問錢 else m[1] if re.search('[A-Z]{2}', m[1]) else m[1].lower()
    文 = ' '.join(身)
    提們 = []
    for d in re.finditer("\\b(?:[Aa]n?|[Tt]he|[Hh]is|[Hh]er|[Tt]heir|[Ii]ts) (?=((?:[A-Za-z'-]+ ?){1,5}))", 文):
        後 = d[1].split()
        提們 += [p for k in range(len(後), 0, -1) if (p := 提供什麼(' '.join(後[:k]))) is not None][:1]
    if 問錢:
        if len(提們) != 1 or not 提們[0] or re.search('(?i)\\bcharges?\\b', 文):
            return 題
        if re.search('(?i)\\b(?:in|by the) (?:[a-z]+ )?[a-z]+ of \\d+(?:,| (?:for|at|and|that|which)\\b|\\.)', 文):
            return 題
        物 = 提們[0][0] + ('' if 提們[0][0].endswith('s') else 's')
    if not any((p and _是它提供的(物, p) for p in 提們)):
        return 題
    if ' ' in 物 and re.search(f'\\b\\d+ (?:[a-z-]+ )?{re.escape(物.split()[-1])}\\b', 文) and (not re.search(f'\\b{re.escape(物)}\\b', 文)):
        return 題
    if re.search(f'(?i)\\b(?:in|into) {re.escape(物.split()[-1])} of \\d', 文):
        return 題
    from 基本.查 import 數是
    表 = _載()
    新 = []
    for s in 身:
        位 = sorted((int(d['位']) + len(d['原字']) for d in 語.取欄(基本.讀(s), '數') if d['位'] and ':' not in d['原字'] and (not 數是(d, '每一個')) and (d['怎麼跟'] == '省略' or (d['怎麼跟'] == '幾個' and s[int(d['位']) + len(d['原字']):].split()[:1] and (s[int(d['位']) + len(d['原字']):].split()[0].strip('.,') in 表['提供_後面不是東西']))) and (not re.search('[$#]\\s*$', s[:int(d['位'])]))), reverse=True)
        成 = {int(d['位']) + len(d['原字']): '/' in d['值'] for d in 語.取欄(基本.讀(s), '數') if d['位']}
        for p in 位:
            if re.search(f"(?i)\\b(?:{'|'.join(分開說._裡面的是())})\\b[^,.]*\\b(?:is|was|of) \\d+$", s[:p]):
                continue
            if s[:p].rstrip().endswith(('%', 'percent')):
                continue
            if 新 and re.match(' (?:are|were) (?!there\\b)[a-z]', s[p:]) and (前 := re.search('\\b\\d+ ([a-z]+s)\\b', ' '.join(新))) and (not 物.endswith(前[1])):
                continue
            if re.match(',? (?:or (?:more|fewer|less)|and (?:over|under)|that|who|which)\\b', s[p:]) or re.search('(?i)\\b(?:groups?|part(?:y|ies)|famil(?:y|ies)|teams?) of \\d+$', s[:p]):
                continue
            if (m := re.match(' (?:more|fewer|less|extra|new|additional)\\b', s[p:])):
                p += m.end()
            s = f"{s[:p]} {('of the ' if 成.get(p) else '')}{物}{s[p:]}"
        s = re.sub('(?<=[a-z] )(\\d+) of them(?=[.,]| (?:in|on|at|to|by|before|after)\\b)', f'\\1 {物}', s)
        新.append(s)
    return ' '.join([*新, 問]) if 新 != 身 else 題
_收 = re.compile("^(?P<處>(?:An?|The) [A-Za-z' ]+?) charges? (?P<錢>\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars?)(?: (?:for|per) (?:(?:an?|each|one) )?(?P<物>[a-z]+(?: [a-z]+)?))?\\.$")
_去 = re.compile('^(?P<誰>[A-Z][a-z]+) (?:goes|went|comes|came|visits?|visited|stops by)(?: (?:there|to it|it|to the [a-z ]+?|the [a-z ]+?))? (?P<幾>\\d+ times|twice|once)\\.$')
_堂 = re.compile('^(?P<誰>[A-Z][a-z]+) (?:pays? for|paid for|takes?|took|buys?|bought|has|had) (?P<幾>\\d+) (?P<物>[a-z]+)\\.$')
_各 = re.compile('^(?P<誰>[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+) each (?:gets?|got|has|had|takes?|took|buys?|bought) (?:an?|one) (?P<物>[a-z]+(?: [a-z]+)?)(?: (?:at|from|in) the [a-z ]+)?\\.$')

def 補收費(題: str) -> str:
    import 數詞
    import 詞形
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if len(身) != 2 or not re.match('(?i)how (?:much|many dollars)\\b.*\\b(?:pay|pays|paid|spend|spends|spent|cost)\\b', 問):
        return 題
    if not (甲 := _收.match(身[0])):
        身.reverse()
        甲 = _收.match(身[0])
    if not 甲 or 甲['物'] in ('hour', 'day', 'week', 'month', 'person', 'mile', 'minute'):
        return 題
    去們 = [_去.match(x.strip(' ,.') + '.') for x in re.split(',? and (?=[A-Z])', 身[1])]
    if all(去們):
        物, 帳 = ('visit', [(m['誰'], 數詞.次數詞.get(m['幾']) or int(m['幾'].split()[0])) for m in 去們])
    elif (乙 := _各.match(身[1])) and (not 甲['物'] or 乙['物'].split()[-1] == 甲['物'].split()[-1]):
        物, 帳 = (乙['物'], [(n, 1) for n in re.findall('[A-Z][a-z]+', 乙['誰'])])
    elif (乙 := _堂.match(身[1])) and (not 甲['物']) and ((物 := (詞形.幹(乙['物']) or 乙['物'])) in (提供什麼(re.sub('^(?:An?|The) ', '', 甲['處'])) or [])):
        帳 = [(乙['誰'], int(乙['幾']))]
    else:
        return 題
    問誰 = [n for n, _ in 帳 if re.search(f'\\b{n}\\b', 問)]
    if len(問誰) == 1:
        帳 = [x for x in 帳 if x[0] == 問誰[0]]
    elif 問誰 and len(問誰) != len(帳) or (not 問誰 and (not (re.search('(?i)\\bthey\\b', 問) or (len(帳) == 1 and re.search('(?i)\\b(?:he|she|it)\\b', 問))))):
        return 題
    if len(帳) > 1:
        誰 = 帳[0][0]
        問 = re.sub(f"(?i)\\b(?:do|did) (?:they|{'(?:,? and |, )'.join(問誰) or 'they'})\\b", f'does {誰}', 問)
        if f'does {誰}' not in 問:
            return 題
        帳 = [(誰, sum((k for _, k in 帳)))]
    誰, 幾 = 帳[0]
    return f"Each {物} costs {甲['錢']}. {誰} buys {幾} {物}{('' if 幾 == 1 else 's')}. {問}"
自測例 = [('Sunny Paws Shelter has 19 puppies. The staff rescues 7 puppies. How many puppies does Sunny Paws Shelter have now?', 'The shelter had 19 puppies. The shelter got 7 puppies. How many puppies does the shelter have now?'), ('A bakery had 40 muffins. Customers bought 12 muffins. The baker baked 20 muffins. How many muffins are at the bakery now?', 'The bakery had 40 muffins. The bakery lost 12 muffins. The bakery got 20 muffins. How many muffins does the bakery have now?'), ('A flower shop has 40 roses. Workers add 18 roses. Staff send 6 roses away. A donor brings 5 roses to the flower shop. How many roses does the flower shop have now?', 'The shop had 40 roses. The shop got 18 roses. The shop lost 6 roses. The shop got 5 roses. How many roses does the shop have now?'), ('The local print shop had 55 calendars. Clients picked up 38 calendars. A vendor shipped in 9 calendars. Movers carried out 5 calendars. How many calendars does the local print shop have now?', 'The shop had 55 calendars. The shop lost 38 calendars. The shop got 9 calendars. The shop lost 5 calendars. How many calendars does the shop have now?'), ('There are 72 roses at the town flower shop. A florist sells 29 roses in the afternoon, and a bride picks up 15 roses before closing. How many roses are left at the town flower shop now?', 'The shop had 72 roses. The shop lost 29 roses. The shop lost 15 roses. How many roses does the shop have now?'), ('The zoo had 30 birds. Keepers moved 8 birds to another cage in the zoo. How many birds does the zoo have now?', 'The zoo had 30 birds. How many birds does the zoo have now?'), ('A warehouse has 50 boxes. A truck delivers 20 boxes to a store. How many boxes does the warehouse have now?', None), ('The boathouse had 42 wooden oars on the rack before a supplier delivered 16 more, then visitors took 19 of them, and the caretaker hung up 7 spare ones, so how many wooden oars does the boathouse have now?', 'The boathouse had 42 wooden oars. The boathouse got 16 wooden oars. The boathouse lost 19 wooden oars. The boathouse got 7 wooden oars. How many wooden oars does the boathouse have now?'), ('The bike shop had 41 mountain bikes. The mechanic hung 7 of them on the wall while a clerk printed 28 paper maps. How many mountain bikes does the bike shop have now?', 'The shop had 41 mountain bikes. How many mountain bikes does the shop have now?'), ('A bakery had 40 muffins. Its baker turned out 20 fresh ones. How many muffins does the bakery have now?', 'The bakery had 40 muffins. The bakery got 20 muffins. How many muffins does the bakery have now?'), ('A flower shop had 72 roses. 15 roses were collected by a bride. A guest left with 5 of them. How many roses does the flower shop have now?', 'The shop had 72 roses. The shop lost 15 roses. The shop lost 5 roses. How many roses does the shop have now?'), ('A bakery had 40 muffins. The staff rolled out 20 fresh ones. How many muffins does the bakery have now?', None), ('The flower shop had 30 red roses. A farmer delivered 12 white roses. How many red roses does the flower shop have now?', None), ('A farm has 30 chickens and goats. Together they have 80 legs. Later the farmer sells 4 chickens. How many chickens does the farm have now?', None), ('The shop had 12 cards. The crew purchased 3 cards. How many cards does the shop have now?', None), ('Tom had 5 apples. The baker gave him 3 apples. How many apples does Tom have now?', None), ('A bakery had 40 muffins. The baker had 5 muffins. How many muffins does the bakery have now?', None), ('A farm had 40 hens. A shop had 5 hens. The farm sold 3 hens. How many hens does the farm have now?', None)]
if __name__ == '__main__':
    壞 = [(q, 照題(q)[0]) for q, 期 in 自測例 if 照題(q)[0] != (期 or q)]
    print(f'機構主人 {len(自測例) - len(壞)}/{len(自測例)}', *壞, sep='\n  ')
    raise SystemExit(1 if 壞 else 0)
