# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 單位換算
import 英文拆接
import 拔問
import 數詞
import 詞形
import 題文正規
import 字義
import 移轉字
import 載入
from 基本 import 查

@lru_cache(1)
def _表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

@lru_cache(4096)
def _幹(字: str) -> str:
    return 詞形.幹(字) or 字

def _有(文: str, 字們) -> str:
    m = re.search(f"\\b(?:{'|'.join((re.escape(w) for w in sorted(字們, key=len, reverse=True)))})\\b", 文)
    return m[0] if m else ''

def _單位名(字: str) -> tuple:
    u = 單位換算.單位(字)
    if not u:
        return ()
    種 = next((v for k, v in {'長度': '長', '重量': '重', '容量': '體', '時間': '久', '美元': '錢'}.items() if u.dim.startswith(k)), '')
    return (種, u.english[1]) if 種 else ()

class _前面:

    def __init__(self, 身: list):
        import 接基本行
        import 螺旋語 as 語
        self.數過人 = False
        self.身, self.字們 = (身, {_幹(w) for 句 in 身 for w in re.findall('[a-z]+', 句.lower())})
        self.東西, self.主, self.單位, self.做了, self.動在, 裝 = ([], [], [], [], [], set())
        for k, 句 in enumerate(身):
            底 = 接基本行.基本行(句)
            詞, 動 = ({d['號']: d for d in 語.取欄(底, '詞')}, {d['號']: d['原形'] for d in 語.取欄(底, '動')})
            self.做了 += 動.values()
            self.動在.append(list(動.values()))
            數的 = {d['跟'] for d in 語.取欄(底, '數') if d['原字'].lower() not in ('a', 'an')}
            for d in 詞.values():
                if (名 := _單位名(d['原字'].lower())):
                    self.單位.append(名)
                elif d['型別'] not in ('人', '時間', '度量', '單位', '數') and d['原字'].islower():
                    self.東西.append((_幹(d['原字']), d['原字'], k, d['號'] in 數的))
            self.數過人 |= any((d['型別'] == '人' and h in 數的 for h, d in 詞.items()))
            裝 |= {_幹(詞[a['誰']]['原字']) for a in 語.取欄(底, '角') if a['角色'] == '主' and a['誰'] in 詞 and any((d['跟'] == a['誰'] and d['值'] == 'each' for d in 語.取欄(底, '數')))}
            主們 = {}
            for a in 語.取欄(底, '角'):
                if a['角色'] == '主' and a['誰'] in 詞:
                    d = 詞[a['誰']]
                    主們[a['號']] = d['原字']
                    self.主.append((d['原字'], d['型別'], k, 動.get(a['號'], '')))
            for a in 語.取欄(底, '角'):
                if a['角色'] in ('內', '帶') and a['誰'] in 詞 and (a['誰'] in 數的) and (not _單位名(詞[a['誰']]['原字'].lower())):
                    裝.add(_幹(詞[a['號']]['原字'] if a['號'] in 詞 else 主們.get(a['號'], '')))
        self.裝 = 裝

    def 說過裝得下(self) -> bool:
        return bool({*self.做了} & {'hold', 'store', 'contain'}) or 'capacity' in self.字們

    def 這量的單位(self, 種: str) -> str:
        們 = list(dict.fromkeys((u for t, u in self.單位 if t == 種)))
        return 們[0] if len(們) == 1 else ''

    def 它(self, 多: bool=False) -> str:
        數過 = list(dict.fromkeys((g for g, _, _, 數 in self.東西 if 數 and g not in self.裝)))
        if 多 and len(數過) == 1:
            return f'the {_複(數過[0])}'
        for 字, 型, _, _ in reversed(self.主):
            if 型 not in ('人', '單位', '度量', '時間', '數') and 字.lower() not in ('it', 'they', 'this', 'that', 'each', 'one'):
                return f'the {(_複(字) if 多 else 字)}'
        們 = {g: 字 for g, 字, k, _ in self.東西 if g not in {_幹(w) for w in ('side', 'edge', 'length', 'width', 'height')}}
        return f'the {(_複(字) if 多 else 字)}' if len(們) == 1 and (字 := next(iter(們.values()))) else ''

    def 誰(self) -> str:
        們 = list(dict.fromkeys((字 for 字, 型, _, _ in self.主 if 字.lower() not in ('it', 'he', 'she', 'they', 'this', 'that', 'each', 'one') and 型 in ('人', '組織', '動物', '未分類', '地點'))))
        return '' if len(們) != 1 else 們[0] if 們[0][0].isupper() else f'the {們[0]}'

def _複(字: str) -> str:
    import 詞形通用
    return 字 if _幹(字) != 字 else 詞形通用.生(字, 'n', '複') or 字 + 's'

def _格(問: str, 前: _前面) -> dict | None:
    表 = _表()
    文 = re.sub(f"^(?:{'|'.join(拔問.命令詞())}|express|give|report|state) ", '', 問.rstrip('?.').lower())
    文 = re.sub(',? (?:ignoring|assuming|if (?:they|the [a-z]+) (?:do|does) not overlap|if all pay)\\b.*$|,? all at (?:once|the same time)$|,? at the same time$', '', 文)
    文 = re.sub("(?<=[a-z])'s (?:collection|stack|pile|total|count|supply|share)\\b|(?<=[a-z])'s$", '', 文)
    if re.search('\\b(?:in|on|from|at) that [a-z]+$', 文):
        return None
    格 = {'文': 文, '單': '', '幾份': (), '物': []}
    留 = 文
    if (m := re.search(',? (?:in|to) (?P<單>(?:(?:square|cubic) )?[a-z]+)\\b(?= |$|,)', 留)):
        單 = m['單'].split()[-1]
        if _單位名(單):
            格['單'] = m['單'] if ' ' in m['單'] else _單位名(單)[1]
            留 = 留[:m.start()] + 留[m.end():]
    前一件 = m[0] if (m := re.search('\\b(?:just )?before (?:(?:the|her|his|their|its) [a-z]+|[a-z]+ing\\b.*)$', 留)) else ''
    if 前一件 and len([v for v in 前.做了 if v not in ('have', 'be', 'count', 'own')]) > 1:
        return None
    留 = 留.replace(前一件, ' ') if 前一件 else 留
    周 = _有(留, 表['周'])
    留 = 留.replace(周, ' ') if 周 else 留
    數 = f'(?:\\d[\\d,]*(?:\\.\\d+)?|{數詞.串(數詞.整數詞())})'
    份 = re.findall(f'\\b({數}) (?:such |identical |of these )?([a-z]+)\\b', 留)
    if len(份) > 1:
        return None
    if not 份 and (m := re.search(f'\\b(?:of|for) ({數})$', 留.strip())):
        x = _省了的(前)
        份, 留 = ([(m[1], x)] if x else [], 留.strip()[:m.start(1)] if x else 留)
    if 份:
        n, x = 份[0]
        格['幾份'] = (n if n[0].isdigit() else str(數詞.整數詞()[n]), x)
        留 = re.sub(f'\\b{re.escape(n)} (?:such |identical |of these )?{x}\\b', '', 留)
        if _幹(x) not in 前.字們 and (not _單位名(x)):
            return None
    for 名 in ('合', '剩', '原', '要', '最少', '裝', '比', '全程', '回程', '對邊', '不是', '過了', '用了', '有', '花在'):
        格[名] = _有(留, 表[名])
    格['周'], 格['原'] = (周, 前一件 or 格['原'])
    格['幾趟'] = m[1] if (m := re.search('\\bnumber of ([a-z]+) (?:needed|required|necessary|to|that)\\b', 留)) else ''
    格['量'] = [k for k, 字 in 表['量'].items() if _有(留, 字)]
    if not 格['量'] and 格['最少']:
        格['量'] = ['數']
    for 字 in sorted({w for k, v in 表.items() if isinstance(v, list) for w in v} | {w for v in 表['量'].values() for w in v}, key=len, reverse=True):
        留 = re.sub(f'\\b{re.escape(字)}\\b', ' ', 留)
    if re.search('\\d', 留):
        return None
    for w in re.findall('[a-z]+', 留.replace("'s", '')):
        if _單位名(w) and re.match(f'how many (?:square |cubic )?{w}\\b', 文):
            格['單'] = 格['單'] or _單位名(w)[1]
        elif w in ('he', 'she') and 前.誰():
            continue
        elif _幹(w) in 前.字們 or w == 格['幾趟']:
            格['物'].append(w)
        else:
            return None
    return 格

def _省了的(前: _前面, 不要: str='', 跟著: str='') -> str:
    if 跟著:
        們 = {_幹(字) for 字, 型, k, _ in 前.主 if 型 != '人' and re.search(f'\\b{跟著}\\b', 前.身[k].lower())}
        return _複(們.pop()) if len(們) == 1 else ''
    們 = list(dict.fromkeys((g for g, _, _, 數 in 前.東西 if 數 and g not in 前.裝 and (g != _幹(不要)))))
    return _複(們[0]) if len(們) == 1 and (not 前.數過人) else ''

def 平常問(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身 or not re.match(f"(?:What|How|By how|By what percent(?:age)?|In|{'|'.join((w.capitalize() for w in 拔問.命令詞()))}|Express|Give|Report|State)\\b", 問):
        return 題
    if (m := re.fullmatch('(?:Unfortunately|Sadly|Luckily|Fortunately|However|But|So), ((?!if\\b)[^,]*\\b(?:had|has|have|were|was|are|is)\\b[^,]*), (how (?:many|much) .*)', 問)):
        身, 問 = ([*身, m[1][0].upper() + m[1][1:] + '.'], m[2][0].upper() + m[2][1:])
    前 = _前面(身)
    問 = _補名字(問, 前)
    if (新 := (_最多最少(問, 前) or _一份多少(問, 前))):
        return ' '.join([*身, 新])
    if (新 := _照事改(問, 前)):
        return ' '.join([*身, 新])
    格 = _格(問, 前)
    新 = _寫(格, 前) if 格 else ''
    if 新 and (_掉了(格, 前, 新) or __import__('接基本行').指那裡(問)):
        新 = ''
    return ' '.join([*身, 新 or 問]) if (新 or 問) != 題文正規.切句(題)[-1] else 題

def _一份多少(問: str, 前: _前面) -> str:
    表 = _表()
    文 = re.sub(f"^(?:{'|'.join(拔問.命令詞())}|express|give|report|state),? ", '', 問.rstrip('?.').lower()).replace("'s ", ' ')
    單 = [m for m in re.finditer(',? ?\\bin ((?:square |cubic )?[a-z]+)\\b,?', 文) if _單位名(m[1].split()[-1]) and ' ' not in m[1]]
    if len(單) != 1:
        return ''
    種, 名 = _單位名(單[0][1])
    留 = f'{文[:單[0].start()]} {文[單[0].end():]}'
    件 = list(re.finditer(f'\\b(?P<冠>one|each|every|a single|single|a|an)(?: of (?:the |these |those |them )?(?:\\d+|{數詞.串(數詞.整數詞())})?)?(?: ?(?:equal|identical|such|same)\\b)* ?(?P<物>[a-z]+)(?: of (?P<裝>[a-z]+))?\\b', 留))
    件 = [m for m in 件 if _幹(m['物']) in 前.字們 and (not _單位名(m['物']) or (_單位名(m['物'])[1] != 名 and re.search(f"\\b(?:\\d+|{數詞.串(數詞.整數詞())}) (?:[a-z]+ )?{_複(m['物'])}\\b(?! of\\b)", ' '.join(前.身).lower()))) and (not (m['裝'] and _幹(m['裝']) not in 前.字們))]
    if len(件) != 1:
        return ''
    m = 件[0]
    留 = f'{留[:m.start()]} {留[m.end():]}'
    動 = {'長': ['measure', 'long', 'have', 'has'], '重': ['weigh', 'have', 'has'], '體': ['hold', 'contain', 'have', 'has'], '久': ['take', 'last', 'long'], '錢': ['cost', 'worth']}.get(種)
    認得 = {*動, *(w for k in (種, '多少', '數') for w in 表['量'][k])} if 動 else set()
    餘 = [w for w in re.findall('[a-z]+', 留) if w not in 認得 and w not in 表['虛']]
    材 = [w for w in 餘 if _幹(w) in 前.字們]
    if not 動 or len(材) > (種 in ('體', '重')) or len(餘) > len(材) or re.search('\\d', 留):
        return ''
    冠, 物 = ('one' if 'one' in m['冠'] or 'single' in m['冠'] else 'each', 詞形.單(m['物']) or m['物'])
    if m['裝'] and len(set(re.findall(f'\\b{re.escape(物)}(?:s|es)? of ([a-z]+)', ' '.join(前.身).lower()))) > 1:
        物 += f" of {m['裝']}"
    材 = f' of {材[0]}' if 材 else ''
    if 材 and 種 == '重' or 種 == '體':
        return f'How many {名}{材} are in each {物}?'
    return f'How many {名} long is {冠} {物}?' if 種 == '長' else f'How many {名} does {冠} {物} {動[0]}?'

def 一份幾分錢(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身 or not re.search('(?i)\\bin cents\\b', 問) or (not (新 := _一份多少(問, _前面(身)))):
        return 題
    return ' '.join([*身, 新])

def _最多最少(問: str, 前: _前面) -> str:
    表 = _表()
    少, 多, 全 = ('|'.join(表[k]) for k in ('最少', '最多', '全部的人'))
    文 = re.sub("^(?:what is|what's|what are|" + '|'.join(拔問.命令詞()) + '|give|state) ', '', 問.rstrip('?.')[:1].lower() + 問.rstrip('?.')[1:])
    if re.search('\\b(?:guarantee\\w*|certain|sure|ensure)\\b', 文):
        return ''
    說過 = lambda w: _幹(w.lower()) in 前.字們
    做全部 = f'(?: (?:to|and still|so that|while still|in order to) (?:{全})\\b(?: (?:the |of the )?(?P<全>[a-z]+))?(?: (?:can|could|will) [a-z]+| (?:has|have|gets?) (?:a|an|one) [a-z]+| at once)?| (?:to|and still|in order to) [a-z]+ (?:{全})\\b(?: (?:the |of the )?(?P<全二>[a-z]+))?(?: at once)?)?'
    要 = '|'.join(表['要'])
    誰 = '(?:[A-Z][a-z]+|he|she|they|you|we|the [a-z]+)'
    m = re.fullmatch(f'the (?:{少})(?: possible)?(?: number of)? (?P<物>[a-z]+(?: [a-z]+)?) (?:(?:that (?:is|are|will be) )?(?:{要})|(?:that )?{誰} (?:can use|could use|must use|has to use|have to use|will need|would need|needs|need|requires))(?P<尾>{做全部})', 文)
    if m and 說過(m['物'].split()[-1]) and all((w is None or w in ('one', 'them') or 說過(w) for w in (m['全'], m['全二']))):
        return f"How many {m['物']} are needed?"
    m = re.fullmatch(f'how many (?P<物>[a-z]+) are (?:{要})(?P<尾>{做全部})', 文)
    if m and m['尾'] and 說過(m['物']) and all((w is None or w in ('one', 'them') or 說過(w) for w in (m['全'], m['全二']))):
        return f"How many {m['物']} are needed?"
    m = re.fullmatch(f'the (?:{多})(?: possible)? number of (?P<物>(?:full |complete |whole )?[a-z]+(?: [a-z]+)?) (?:that )?(?P<誰>{誰}) (?P<能>can|could) (?P<動>[a-z]+)(?P<尾>(?: [a-z]+){{0,4}})', 文)
    return f"How many {m['物']} {m['能']} {m['誰']} {m['動']}{m['尾']}?" if m and 說過(m['物'].split()[-1]) else ''
_尾巴 = '(?:,? (?:if (?:they|the [a-z]+) (?:do|does) not overlap|by (?:selecting|choosing|picking|taking|wearing) one of each|with one of each))?'

def _照事改(問: str, 前: _前面) -> str:
    文 = 問[0].lower() + 問[1:].rstrip('?.')
    if (新 := (_做得更遠(文, 前) or _那裡有(文, 前) or _差多少(文, 前) or _有多高(問, 前) or _還在那樣(文, 前))):
        return 新
    if (新 := _裝滿以後問(文, 前)):
        return 新
    說過 = lambda 段: all((_幹(w) in 前.字們 or w in ('the', 'of', 'in', 'on', 'at', 'a', 'an', 'is', 'are', 'was', 'were') for w in re.findall('[a-z]+', 段.lower())))
    if (m := re.fullmatch('what percent(?:age)? of (?:the |all (?:the )?)?(?:total )?(?P<物>[a-z]+) (?P<動>[a-z]+)(?P<尾>(?: [A-Za-z ]+)?)', 文)):
        if _幹(m['物']) not in 前.字們 or not 說過(m['尾']):
            return ''
        過 = 'were' if m['動'] in ('is', 'are') else 詞形.動詞變化(_幹動(m['動'])).get('過') if _幹動(m['動']) in 前.做了 else ''
        return f"What percent of the {m['物']} {過}{m['尾']}?" if 過 and 過 != m['動'] else ''
    它的價 = '(?:(?:the|its) (?:price|value|cost)|it)'
    if (m := re.fullmatch(f'by what percent(?:age)?(?: of (?:its|the) (?:original|initial|starting) (?:price|value|cost))? (?:(?:does|did|has|is|was) {它的價}|has {它的價} been) (?P<動>[a-z]+)(?: (?P<向>up|down))?', 文)):
        動 = _幹動(m['動'])
        向 = next((做 for 做, 們 in (('increase', ('increase', 'rise', 'raise', 'go up', 'mark up', 'climb', 'grow')), ('drop', ('decrease', 'fall', 'drop', 'reduce', 'lower', 'cut', 'discount', 'go down', 'mark down', 'decline'))) if f"{動} {m['向'] or ''}".strip() in 們), '')
        return f'By what percentage does the price {向}?' if 向 and {'price', 'cost'} & {*前.字們} else ''
    不在 = '|'.join(載入.表('份與整體.json')['不在了'])
    if (m := re.fullmatch(f'(?P<頭>how many|what percent of the|what percentage of the) (?P<物>[a-z]+) are (?:{不在})(?: now)?', 文)):
        事 = [s for s in 前.身 if re.search('\\d', s) and (not re.match('There (?:is|are|was|were)\\b', s)) and (not re.search('\\b(?:has|have|had)\\b', s))]
        if len(事) == 1 and (k := re.fullmatch(f"(?:Then |Later,? )?(?:\\d+ (?P<物>{m['物']}|of them) (?P<動>[a-z]+)(?P<尾>[^\\d]*)|(?P<誰>(?:The )?[A-Za-z]+) (?P<動二>[a-z]+)(?P<後> up| away| out| off)? \\d+ (?:of the )?(?:{m['物']}|of them))\\.", 事[0])):
            動 = _幹動(k['動'] or k['動二'])
            if '失' in (移轉字.得失(動), 字義.進出方向((k['動'] or k['動二']) + (k['尾'] or k['後'] or ''))):
                尾 = f"{詞形.動詞變化(動).get('過')}{k['尾']}" if k['物'] else f"did {k['誰'].replace('The ', 'the ')} {動}{k['後'] or ''}"
                return f"{m['頭'][0].upper()}{m['頭'][1:]} {m['物']} {尾}?"
        return ''
    if (m := re.fullmatch('how old (?:in years )?will (?P<誰>it|he|she|the [a-z]+|[A-Z][a-z]+) be (?:after another|after|in another) (?P<n>\\d+|[a-z]+) (?:more )?years(?: (?:pass|go by))?', 文)):
        return f"How old will {m['誰']} be in {m['n']} years?"
    if (m := re.fullmatch('(?:express|give|write|state) (?:this|that|it|its (?P<量>mass|weight|length)) in (?P<單>[a-z]+)', 文)) and (單 := _單位名(m['單'])) and (len({t for t, _ in 前.單位}) == 1) and (前.單位[0][0] == 單[0]) and 前.它():
        return {'重': f'How many {單[1]} does {前.它()} weigh?', '長': f'How many {單[1]} long is {前.它()}?'}.get(單[0], '')
    if (m := re.fullmatch('how many (?:different )?(?P<物>[a-z]+) (?:can|could) be (?:formed|made|created|put together)' + _尾巴, 文)) and 前.誰():
        return f"How many different {m['物']} can {前.誰()} make?"
    if (m := re.fullmatch('how many (?P<物>[a-z]+) (?:is|are|was|were) (?P<動>[a-z]+)(?: in (?:all|total)| altogether)?', 文)) and (動 := _幹動(m['動'])) in 前.做了 and (_單位名(m['物']) or _幹(m['物']) in 前.字們):
        們 = [(字, k) for 字, _, k, v in 前.主 if v == 動 and (not re.search(f"\\b(?:is|are|was|were|be|been) {m['動']}\\b", 前.身[k]))]
        if len(們) == 1 and re.search(f"(?i)\\b{查.字式('每一個')}\\b", 前.身[們[0][1]]):
            return ''
        if len(們) == 1 and 前.做了.count(動) == 1:
            誰 = 們[0][0] if 們[0][0][0].isupper() else f'the {們[0][0]}'
            return f"How many {m['物']} {('did' if m[0].split()[3] in ('was', 'were') else 'do' if _複(誰.split()[-1]) == 誰.split()[-1] and 誰[0].islower() else 'does')} {誰} {動}?"
    return ''

def _沒裝到(字: str) -> bool:
    底 = 字[2:]
    return 字.startswith('un') and 底.endswith('ed') and (詞形.動詞原形(底) not in (None, '', 底))

def 差的是誰(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if re.search('(?i)\\b(?:do|did) they differ\\b|\\bbetween them\\b', 問) and 'each' not in 題.lower() and (len({w for x in 身 for w in re.findall('^([A-Z][a-z]+) (?:has|had|have|weighs|is|scored|read|ran) \\d', x)}) > 2):
        from 事實種類 import 分不清
        raise 分不清('有三個以上，誰跟誰差多少沒說')
    return 題

def 要做的那面(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.fullmatch('(?P<頭>What (?:is|was|will be) the [a-z]+ of (?:the|his|her|their) (?P<物>[a-z]+))(?: that)? (?:he|she|they|it|[A-Z][a-z]+) (?:has|have|had|needs?|wants?|plans?|is going) to [a-z]+\\?', 問)
    if not m or len(re.findall(f"\\b(?:an?|the|\\d+|another|one|two|other|second) (?:[a-z]+ )?{m['物']}s?\\b", ' '.join(身), re.I)) > 2 or re.search(f"\\b{m['物']}s\\b|\\b(?:another|other|second|two) (?:[a-z]+ )?{m['物']}", ' '.join(身)):
        return 題
    return ' '.join([*身, m['頭'] + '?'])
_去處 = '(?: (?P<介%s>to|into|onto))? (?P<冠%s>a|an|the|his|her|their) (?P<地%s>[a-z]+(?: [a-z]+)?)'

def 補去處(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.fullmatch('How many (?P<物>[a-z]+(?: [a-z]+)?) (?P<動>[a-z]+)(?P<尾> in all| in total| altogether)?\\?', 問)
    if not 身 or not m or m['動'] in ('remain', 'remained', 'stay', 'stayed', 'left', 'are', 'were', 'was', 'is', 'there') or (not (原 := 詞形.動詞原形(m['動']))) or (原 == m['動']):
        return 題
    去, 新, 又 = ({}, [], [])
    for k, 句 in enumerate(身):
        件 = [x for x in re.finditer('\\b[a-z]+\\b', 句) if x[0] == m['動']]
        for x in 件:
            後 = re.match(_去處 % ('', '', '') + '(?=[.,]| (?:on|in|at|and|yesterday|today|after|before)\\b)', 句[x.end():])
            if 後:
                去[後['介'] or '', 後['地']] = 1
            elif len(件) == 1 and re.fullmatch('\\d+ (?:[a-z]+ ){0,2}[a-z]+ [a-z]+(?:,? (?:too|also|as well|later))?\\.', 句) and k:
                又.append((k, x))
            else:
                return 題
    if len(去) != 1:
        return 題
    (介, 地), = 去
    if 原 in ('come', 'go') and any((re.search(f"\\b(?:{('went|go|goes' if 原 == 'come' else 'came|come|comes')}) to (?!(?:the|a|an) {re.escape(地)}\\b)", 句) for 句 in 身)):
        return 題
    補 = f"{(' ' + 介 if 介 else '')} the {地}"
    for k, x in 又:
        身[k] = f'{身[k][:x.end()]}{補}.'
    return ' '.join([*身, f"How many {m['物']} {m['動']}{補}{m['尾'] or ''}?"])

def _差多少(文: str, 前: _前面) -> str:
    if not re.search('\\b(?:differ|difference|apart)\\b', 文) or re.search('\\b(?:between (?!their|the two|them)|hours?|minutes?|days?)\\b', 文) or re.search('\\d', 文):
        return ''
    字 = {w: v for w, v in 數詞.一到(99).items() if v > 1}
    身 = [re.sub('\\b[a-z]+(?:-[a-z]+)?\\b', lambda k: str(字.get(k[0], k[0])), x) for x in 前.身]
    段們 = [y.strip(' .') for x in 身 for y in re.split(',? (?:and|while|but) (?=(?:the |an? )?[A-Za-z ]+? [a-z]+ \\d)', x)]
    式 = re.compile('(?P<誰>(?:(?:The|An?|the|an?) )?[A-Za-z][a-z]*(?: [a-z]+){0,2}?) (?P<動>[a-z]+) (?P<數>\\d+(?:\\.\\d+)?) (?P<單>[a-z]+)(?: (?P<樣>long|tall|high|wide|deep|old|heavy|thick))?$')
    們 = [式.match(x) for x in 段們]
    if len(們) != 2 or not all(們) or 們[0]['誰'].lower() == 們[1]['誰'].lower() or (_幹(們[0]['單']) != _幹(們[1]['單'])) or ((們[0]['樣'] or '') != (們[1]['樣'] or '')) or (們[0]['動'] != 們[1]['動']) or (not 詞形.查動詞(們[0]['動'])):
        return ''
    單 = _單位名(們[0]['單'])
    if (m := re.search('\\bhow many ([a-z]+)\\b|\\bin ([a-z]+)$', 文)) and _單位名(m[1] or m[2]) and (_單位名(m[1] or m[2]) != 單):
        return ''
    if 單 and 單[0] in ('長', '重') or 們[0]['樣'] == 'old':
        名 = {'長': 'lengths', '重': 'weights'}.get(單[0] if 單 else '', 'ages') if 們[0]['樣'] != 'old' else 'ages'
        return f'What is the difference between their {名}?'
    大, 小 = sorted(們, key=lambda x: -float(x['數']))
    叫 = lambda x: re.sub('^(?:An?|The|an?) ', 'the ', x['誰'])
    多 = 叫(大).endswith('s') and 叫(大)[0].islower()
    助 = 'did' if 詞形.動詞還原(大['動'])[1] == '過' else 'do' if 多 else 'does'
    if 單 and 單[0] == '錢':
        return f'How much more {助} {叫(大)} cost than {叫(小)}?' if 大['動'].startswith('cost') else f'How many more dollars {助} {叫(大)} have than {叫(小)}?' if 大['動'] in ('has', 'have', 'had') else ''
    if 單 or _幹動(大['動']) in ('be', 'weigh', 'measure', 'cost'):
        return ''
    return f"How many more {_複(大['單'])} {助} {叫(大)} {_幹動(大['動'])} than {叫(小)}?"

def _做得更遠(文: str, 前: _前面) -> str:
    m = re.fullmatch('how (?:much|many (?P<單>[a-z]+)) (?P<更>[a-z]+er|more) (?P<助>did|does|do|can|will) (?P<甲>(?:the |his |her )?[A-Za-z]+(?: [a-z]+)?) (?P<動>[a-z]+)(?P<乙> than (?:the |his |her )?[A-Za-z]+(?: [a-z]+)?)(?: (?:did|does|do|can|will))?', 文)
    if not m:
        return ''
    量 = {}
    for 句 in 前.身:
        for x in re.finditer('\\b(?P<誰>[A-Za-z]+) (?:can )?(?P<動>[a-z]+) (?P<數>\\d+(?:\\.\\d+)?) (?P<單>[a-z]+)\\b', 句):
            if _幹動(x['動']) != _幹動(m['動']):
                continue
            量[x['誰'].lower()] = _單位名(x['單'])
    們 = [量.get(m[k].split()[-1].lower()) for k in ('甲', '乙')]
    if not all(們) or 們[0] != 們[1] or m['更'] not in _表()['做得更'].get(們[0][0], ()) or (m['單'] and _單位名(m['單']) != 們[0]):
        return ''
    return f"How many more {們[0][1]} {m['助']} {m['甲']} {m['動']}{m['乙']}?"

def _那裡有(文: str, 前: _前面) -> str:
    if (m := re.fullmatch('how many (?P<物>[a-z]+(?: [a-z]+)?) (?P<是>are|were|is|was) present(?P<尾> (?:in|at|on) (?:the |this |that )?[a-z ]+| in all| altogether)?', 文)):
        return f"How many {m['物']} {m['是']} there{m['尾'] or ''}?"
    m = re.fullmatch('how many (?P<物>[a-z]+(?: of [a-z]+)?) (?:(?:would|will) there be|are there|were there)(?: in all| in total| altogether)?', 文)
    數句 = [k for k, 句 in enumerate(前.身) if re.search('\\d', 句)]
    if (n := re.fullmatch('(how many [a-z]+ (?:are|is|was|were) not [a-z]+) (?:in all|in total|altogether)', 文)):
        return f'{n[1][0].upper()}{n[1][1:]}?'
    事 = {(字, v) for 字, _, k, v in 前.主 if k in 數句} or {(代[1], v) for k in 數句 if (代 := re.match('(She|He|They) ', 前.身[k])) for v in 前.動在[k]}
    if not m or len(事) != 1 or len({v for k in 數句 for v in 前.動在[k]}) != 1 or (_幹(m['物'].split()[0]) not in {g for g, _, _, 數 in 前.東西 if 數}):
        return ''
    物 = [w for w in m['物'].split() if w != 'of']
    if any((移轉字.得失(v) or v in ('give', 'put') for k, 們 in enumerate(前.動在) if k not in 數句 for v in 們)) or any((w in 物 or _幹(w) in map(_幹, 物) or '幾倍' in 查.字的用處(w) or (w in ('some', 'more', 'them')) or (w in 數詞.倍數詞) or (w in 數詞.整數詞()) for k, 句 in enumerate(前.身) if k not in 數句 for w in re.findall('[a-z]+', 句.lower()))):
        return ''
    (誰, 動), = 事
    if re.search(f"(?i)\\b(?:{查.字式('另外的')}) {re.escape(誰)}\\b", ' '.join(前.身)):
        return ''
    if 移轉字.得失(動) == '失' or 動 in ('be', 'have'):
        return ''
    return f"How many {m['物']} did {(誰 if 誰[0].isupper() and 誰.lower() not in ('he', 'she', 'they', 'it') else 誰.lower() if 誰.lower() in ('he', 'she', 'they', 'it') else 'the ' + 誰)} {動}?"

def _有多高(問: str, 前: _前面) -> str:
    m = re.fullmatch("(?P<頭>How (?:many [a-z]+ )?(?:tall|high|long|wide|deep|thick)) (?P<助>does|do|did) (?P<誰>(?:the |his |her |its |their )?[A-Za-z' ]+?) (?:stand|run|measure|reach|rise|go|stretch|extend)(?P<尾>(?: (?:now|together|in all|altogether))?)\\?", 問)
    if not m or not any((_幹(w.lower()) in 前.字們 for w in m['誰'].split()[-1:])):
        return ''
    if re.match('How long', m['頭']) and (not any((t == '長' for t, _ in 前.單位))):
        return ''
    是 = {'does': 'is', 'do': 'are', 'did': 'was'}[m['助']]
    return f"{m['頭']} {是} {m['誰']}{m['尾']}?"

def _還在那樣(文: str, 前: _前面) -> str:
    m = re.fullmatch('how many (?P<物>[a-z]+) (?:are still|remain|stay|are left) (?P<樣>[a-z]+)(?P<處> (?:on|in|at|to|by) the [a-z]+)?', 文)
    首 = re.match('(?:There (?:are|were) )?\\d+ (?P<物>[a-z]+)(?: (?:are|were))? (?P<樣>[a-z]+)(?P<處> (?:on|in|at|to|by) (?:the|an?) [a-z]+)', 前.身[0]) if 前.身 else None
    if not m or not 首 or _幹(m['物']) != _幹(首['物']) or (_幹動(m['樣']) != _幹動(首['樣'])):
        return ''
    return f"How many {m['物']} stay{m['處'] or re.sub(' an? ', ' the ', 首['處'])}?"

def _裝滿以後問(文: str, 前: _前面) -> str:
    表 = _表()
    if re.search('\\b(?:needed|required|necessary|need|needs)\\b', 文) and (少 := _有(文, 表['最少說法'])) and re.match('how many\\b', 文) and ('minimum number' not in 文):
        問 = re.sub(f',? {少}\\b', '', 文, count=1)
        return 問[0].upper() + 問[1:] + '?'
    字值 = {w: str(v) for w, v in 數詞.整數詞().items() if v > 1}
    前文 = re.sub(f'\\b(?:{數詞.串(字值)})\\b', lambda m: 字值[m[0]], 英文拆接.大數字(' '.join(前.身)).lower())
    文 = re.sub(f"^(?:{'|'.join(拔問.命令詞())}) ", '', 文)
    組 = re.search(f"\\bof \\d+\\b|\\b(?:{查.字式('每一個')}|per|apiece|at a time)\\b", 前文)
    if not 組 or len(set(re.findall('\\d+', 前文))) != 2:
        return ''
    滿, 零 = ('|'.join(表['滿的']), '|'.join(表['零頭']))
    if (m := re.fullmatch(f'(?:how many|(?:what is )?the (?:total )?(?:number|count) of) (?:{滿}) (?P<物>[a-z]+)(?: (?:are there|are made|are filled|are formed|(?:can|could|will) (?:be [a-z]+|(?:he|she|it|they) [a-z]+)|(?:does|do|did) (?:he|she|it|they) [a-z]+)(?: from (?:it|them))?)?', 文)) and _幹(m['物']) in 前.字們:
        return f"How many full {m['物']} are there?"
    m = re.fullmatch(f'how many (?:(?P<零>{零}) )?(?P<物>[a-z]+)(?: (?:are there|are|is|were|remain|remains|stay|will be|will remain|does (?:he|she) have|do they have))(?: left)?(?: over)?(?: (?P<沒>[a-z]+))?(?: (?:on|in|at) the (?P<地>[a-z]+))?', 文)
    if not m or _幹(m['物']) not in 前.字們 or (m['沒'] and (not (_沒裝到(m['沒']) or m['沒'] in 表['零頭']))):
        return ''
    憑 = [w for w in (m['零'], m['沒'], m['地']) if w]
    return f"How many {m['物']} are left over?" if 憑 and (not any((re.search(f'\\b{w}\\b', 前文) for w in 憑))) else ''

def _掉了(格: dict, 前: _前面, 新: str) -> list:
    if 格['單'] and _單位名(格['單'].split()[-1])[:1] != ('錢',) and (_幹(格['單'].split()[-1]) not in {_幹(w) for w in re.findall('[a-z]+', 新.lower())}):
        return [格['單']]
    if re.search(f"\\b{查.字式('每一個')}\\b", 格['文']) and (not re.search(f"\\b{查.字式('每一個')}\\b", 新)):
        return ['each']
    寫了 = {_幹(w) for w in re.findall('[a-z]+', 新.lower())}
    動作 = {v for _, _, _, v in 前.主}
    if 格['幾份'] and 格['幾份'][0] not in re.findall('\\d+', 新.replace(',', '')):
        return [' '.join(格['幾份'])]
    return [w for w in 格['物'] if _幹(w) not in 寫了 | 前.裝 and w not in 前.誰().lower().split() and (_幹動(w) not in 動作 | 寫了)]

def _補名字(問: str, 前: _前面) -> str:
    問 = re.sub('\\bthe latter\\b', 'the second', re.sub('\\bthe former\\b', 'the first', 問))
    if (m := re.match('How many (?=(?:are|were|is|was|remain|will|do|did|does|can)\\b)(?P<後>.*)', 問)):
        不 = re.search('\\bnot ([a-z]+)', m['後'])
        if (名 := _省了的(前, 跟著=不[1] if 不 else '')):
            return f"How many {名} {m['後']}"
    if (m := re.fullmatch('(How many (?:more|additional) ([a-z]+) .*? needs?)(?: to (?:buy|get|find|make|collect|pick|add))? to (?:have|get|reach|own) (\\d+)\\?', 問)):
        return f'{m[1]} to have {m[3]} {m[2]}?'
    return 問

def _寫(格: dict, 前: _前面) -> str:
    量, 物, 份, 文 = (set(格['量']), 格['物'], 格['幾份'], 格['文'])
    數過 = {g for g, _, _, 數 in 前.東西 if 數}
    數的 = 格['幾趟'] or next((w for w in 物 if _幹(w) in 數過), '') or next((w for w in 物 if any((_幹(w) == g for g, _, _, _ in 前.東西))), '')
    單的種 = _單位名(格['單'].split()[-1])[0] if 格['單'] and ' ' not in 格['單'] else {'square': '面', 'cubic': '體'}.get(格['單'].split(' ')[0], '')
    種 = next((k for k in ('長', '重', '面', '體', '錢') if k in 量), '') or 單的種 or ('久' if '久' in 量 else '')
    單 = 格['單'] or (前.這量的單位(種) if 種 else '')
    單尾, 他們的 = (f" in {格['單']}" if 格['單'] else '', 'their' in 文.split())
    人 = 前.誰()
    if 格['不是']:
        return ''
    if 格['周'] and (種 in ('長', '') or (種 == '久' and 文.startswith('how long is'))):
        return f'What is the perimeter of {前.它()}{單尾}?' if 前.它() else ''
    if 格['對邊'] and 種 == '長' and 前.它() and any((re.search('\\bsquare [a-z]+', s.lower()) for s in 前.身)):
        return f'How long is each side of {前.它()}{單尾}?'
    if 格['回程'] and (種 == '久' or 單的種 == '久'):
        return f"How many {單 or 'hours'} does the return trip take?"
    if 格['全程'] and 種 == '久' and 單:
        return f'How many {單} does the trip take?'
    if 格['原']:
        名 = 數的 or _省了的(前)
        if 數的 and (not 人) and (not 種) and (單的種 == ''):
            return f'How many {_複(數的)} were there at first?'
        return f'How many {_複(名)} did {人} have at first?' if 名 and 人 and (not 種) else ''
    if 種 == '錢':
        多 = f"How many {格['單']}" if 格['單'] and 格['單'] != 'dollars' else 'How much'
        if 份 and (not _單位名(份[1])):
            return f"{多} do{('es' if 份[0] == '1' else '')} {份[0]} {份[1]} cost?" if not 物 or [_幹(w) for w in 物] == [_幹(份[1])] else ''
        return ''
    if re.search('\\bleft to (?!go\\b|be\\b)[a-z]+', 文):
        return ''
    if 格['剩'].replace(' ', '') == 'leftover' and any((re.search(f"(?i)\\b(?:{查.字式('每一個')}|groups? of|equal(?:ly)?)\\b", x) for x in 前.身)):
        return ''
    if 格['剩']:
        if 數的 and (m := re.match('how many ([a-z]+) of ', 文)) and _單位名(m[1]):
            return ''
        if 數的 and _幹(數的) in 前.裝 and re.match(f'how much (?:of the )?{數的}\\b', 文):
            return ''
        數的 = '' if _幹(數的) in 前.裝 and (not re.search(f'\\b(?:how many|number of|count of)(?: the)? {數的}\\b', 文)) else 數的
        if 種 and 單 and (not 數的):
            return f'How many {單} are left?'
        名 = 數的 or _省了的(前)
        return f'How many {_複(名)} are left?' if 名 else ''
    if 格['比']:
        大寫 = {字.lower(): 字 for 字, 型, _, _ in 前.主 if 型 == '人'}
        文 = ' '.join((大寫.get(w, w) for w in 文.split()))
        甲乙 = re.search('\\b(?:does|do|did) (.+?) (?:exceed|exceeds|surpass|outnumber) (?:that of )?(.+)$', 文)
        名 = re.match('by how (?:many|much) ([a-z]+)', 文)
        return f'How many more {名[1]} does {甲乙[1]} have than {甲乙[2]}?' if 甲乙 and 名 else ''
    if (格['要'] or 格['裝']) and 數的 and ('數' in 量):
        if 份:
            return f"How many {_複(數的)} are needed {('to ' + 格['裝'] if 格['幾趟'] and 格['裝'] and (_幹(格['幾趟']) not in 前.字們) else 'for')} {份[0]} {份[1]}?"
        return f'How many {_複(數的)} are needed?' if 格['要'] and re.search('\\b(?:them|all)\\b', 文) else ''
    if 種 == '面' and 份 and (數的 == '') and (not 物) and (not _單位名(份[1])):
        return f'What is the total area of {份[0]} {_複(份[1])}{單尾}?'
    if 種 == '面' and 前.它():
        return f'What is the total area of {前.它(多=bool(份) or 他們的)}{單尾}?' if 格['合'] else f'What is the area of {前.它()}{單尾}?'
    if 種 == '體' and 前.它() and ('體' in 量) and (not (re.search('\\bcapacity\\b', 文) and 前.說過裝得下())):
        return f'What is the volume of {前.它()}{單尾}?'
    if 種 == '體' and 前.它() and ('體' in 量) and ('full' in 前.字們):
        return f'How much can {前.它()} hold?'
    if 種 == '久' and 份 and 單 and (not _單位名(份[1])) and (not re.search('\\bto (?:have|get|reach|own|save|earn)\\b', 文)):
        return f'How many {單} do {份[0]} {份[1]} take?'
    if 種 in ('長', '重') and 他們的 and 單 and 前.它(多=True):
        return f'How many {單} long are {前.它(多=True)} in all?' if 種 == '長' else f'How many {單} do {前.它(多=True)} weigh in all?'
    if 種 == '長' and 單 and (not 數的) and (not 物) and (not 他們的):
        if 格['合'] and '長' in 量 and re.search('\\blengths?\\b', 文):
            return f'What is the total length of {前.它()}{單尾}?' if 前.它() else ''
        們 = {v for 字, _, _, v in 前.主 if v and 字 in 人.split()}
        動 = 們.pop() if len(們) == 1 else 'travel' if 們 else ''
        return f'How many {單} does {人} {動} in all?' if 人 and 動 else ''
    if 種 in ('長', '重', '體') and 單 and (m := re.match('what (?:is the )?(?:total |combined )?[a-z]+(?P<的> of [a-z]+)? (?P<後>(?:is|are|was|were|remains?|has|have) .+)$', re.sub(' (?:in|to) [a-z ]*$', '', 文) if 格['單'] else 文)):
        後 = re.sub('^(?:is|are) ', 'are ', re.sub('^(?:was) ', 'were ', m['後']))
        後 = re.sub('^are present$', 'are there', 後)
        return f"How many {單}{m['的'] or ''} {後}{(' in all' if 格['用了'] else '')}?"
    if 量 <= {'數', '多少'} and 種 and 單 and 格['合'] and (not 物) and (not 份):
        return f'How many {單} are there in all?'
    if '數' in 量 and 份 and (份[0] == '1') and 數的 and (_幹(份[1]) != _幹(數的)):
        return f'How many {_複(數的)} are in each {份[1]}?'
    if 量 <= {'數', '多少'} and 格['合'] and (名 := (數的 or _省了的(前))):
        有人 = next((字 for 字, 型, _, _ in 前.主 if 型 == '人' and 字.lower() in 物), '')
        動 = next((_幹動(w) for w in 物 if any((v == _幹動(w) for _, _, _, v in 前.主))), '') if 有人 else ''
        return f'How many {_複(名)} did {有人} {動} in all?' if 動 else f'How many {_複(名)} are there in all?' if not 有人 else ''
    return ''

def _幹動(字: str) -> str:
    return 詞形.動詞原形(字) or 字
