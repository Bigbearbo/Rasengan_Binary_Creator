# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 事實_率
import 數詞
import 率讀者
import 螺旋語 as 語
from 概念 import 字條
from 看表 import _文們, _源們
from 讀者寫行 import 一句
價 = '價'
標價 = '標' + 價
_標著 = re.compile(率讀者._標價 + '\\$?$')

def _說標價(前: str) -> bool:
    m = _標著.search(前)
    return bool(m) and m[0].split()[0] not in ('for', 'at')

def 拆(句: str, 回條們=()) -> list:
    源們 = _源們(率讀者.讀(句))
    if not 源們:
        return [句]
    if 字條.夾('拆價', 回條們).問(句, '整句讀得懂，除了 率讀者')[0]:
        return [句]
    物們, 文 = 率讀者._物們(句, 一句(句, '拆價'))
    剪, 價句 = ([], [])
    for 源 in 源們.values():
        格 = {k: (p, w) for k, p, w in _文們(源)}
        if '底' not in 格 or not ('每' in 格 or '總' in 格) or 源[4].split('·')[0] not in ('每一個', '整筆'):
            continue
        (底起, 底字), (值起, 值字) = (格['底'], 格.get('每') or 格['總'])
        底迄, 值迄 = (底起 + len(底字), 值起 + len(值字))
        if '物' in 格:
            值起, 值迄 = (min(值起, 格['物'][0]), max(值迄, 格['物'][0] + len(格['物'][1])))
        錢 = '物' in 格 and (not 源[4].endswith('·裝')) and any((x.起 == 格['物'][0] and 率讀者._錢的(x) for x in 物們))
        底物, 稱 = (next((x for x in 物們 if x.起 == 底起), None), 底字)
        if 句[:底起].endswith(' of ') and 數詞.單位的字(句[:底起].split()[-2], 數詞.一組當一件):
            continue
        if 底物 is None or not any((t.pos_ == 'VERB' and t.idx < min(底起, 值起) for t in 文)):
            continue
        if 底迄 <= 值起:
            if re.match(' (?:costs?|is|are|was|were|sells?)\\b', 句[底迄:值起]):
                continue
            if re.search('\\band\\b|,', 句[底迄:值起]) or len(句[底迄:值起].split()) > 3:
                continue
            頭, 尾 = (底迄, re.match(' (?:each|apiece)\\b(?: ' + re.escape(底字.split()[0]) + ')?', 句[值迄:]))
        else:
            if not (先 := [x for x in 物們 if x.頭 == 底物.頭 and x.數 is not None and (x.起 < 值起)]):
                continue
            if ' ' not in 底字 and ' of ' not in 句[先[-1].起:先[-1].迄]:
                稱 = ' '.join([*句[先[-1].起:先[-1].迄].split()[:-1], 底字])
            頭, 尾 = (值起 - len(re.search('(?: (?:for|at|with))? $', 句[:值起])[0]), re.match('(?: [a-z]+ing)?.{0,12}?\\b' + re.escape(底字) + '\\b', 句[值迄:]))
            if not 錢 and 句[:頭].endswith(' and') and ([x for x in 物們 if x.數 is not None and x.起 < 頭][-1:] == 先[-1:]):
                頭 -= 4
            elif not 錢 and re.search('\\band(?: [a-z]+)?$', 句[:頭]):
                continue
        剪.append((頭, 值迄 + (尾.end() if 尾 else 0)))
        值 = 句[值起:值迄]
        if 源[4] == '整筆':
            價句.append(f"The {稱} {('are' if 錢 else 'have')} {值}.")
        elif 底物.複 or (底物.數 is not None and 底物.數.值 != '1'):
            價句.append(f"The {稱} {('are' if 錢 else 'have')} {值} each.")
        else:
            價句.append(f"Each {稱} {('costs' if 錢 else 'has')} {值}.")
        if 底字.lower() in 率讀者._指物:
            去 = 價句[-1].partition(' ')[2]
            價句[-1] = 去[0].upper() + 去[1:]
    if 剪 and (動 := next((t.lemma_.lower() for t in 文 if t.pos_ == 'VERB'), '')) and (動 not in 率讀者._狀態動 | 事實_率._買 | 事實_率._賣) and (not 事實_率._方向(動)):
        return [句]
    for a, b in sorted(剪, reverse=True):
        句 = 句[:a] + 句[b:]
    return [句, *價句]

def 切(句: str, 回條們=()) -> list:
    段們 = 拆(句, 回條們)
    if len(段們) < 2:
        return []
    from 讀者寫行 import 數們
    出, 從 = ([(段們[0], [])], 0)
    for 段 in 段們[1:]:
        值 = next((d.字 for d in 數們(段) if d.值 is not None))
        從 = 句.find(值, 從)
        出.append((段, [(標價 if _說標價(句[:從]) else 價, 值, 從)]))
        從 += len(值)
    return 出

def 切一筆錢(句: str) -> list:
    import 接基本行
    from 基本 import 多義的, 查
    from 概念 import 行成事實
    基 = 接基本行.誰是誰(句)
    取 = lambda 種: 語.取欄(基, 種)
    沒說, 一共, 換 = (查.用處的字('沒說幾個'), {w for x in 行成事實._合計的字 for w in x.split()} | {'in', 'a', 'of'}, 描述入口字表()['換成買賣的說法'])
    詞, 動們, 錢們 = ({d['號']: d for d in 取('詞')}, 取('動'), [n for n in 取('數') if n['原字'].lower() not in {*沒說, 'a'}])
    if not 動們 or 動們[0]['情形'] != '發生' or len(錢們) != 1 or (not (動們[0]['位'] and 錢們[0]['位'])) or (not 句.endswith('.')):
        return []
    動, 起 = (動們[0], int(錢們[0]['位']))
    動起, 動迄, 元迄 = (int(動['位']), int(動['位']) + len(動['原字']), 起 + len(錢們[0]['原字']))
    if not 錢們[0]['原字'].startswith('$'):
        後 = re.match(' ([a-z]+)', 句[元迄:])
        if not 後 or '錢' not in 多義的.候選(後[1]):
            return []
        元迄 += 後.end()

    def 只有(段, 們):
        return {*段.lower().rstrip('.').split()} <= {*們}

    def 那樣(號):
        d = 詞.get(號)
        if d is None or d['單複'] != '多' or d['型別'] in ('錢', '時間', '人'):
            return None
        位 = [int(m['位']) for m in 取('修') if m['號'] == 號 and m['位'] and (int(m['位']) < int(d['位'])) and (m['修'].lower() not in 沒說)]
        return (min([int(d['位']), *位]), int(d['位']) + len(d['原字']))
    受 = lambda v: [r['誰'] for r in 取('角') if r['號'] == v['號'] and r['角色'] == '受' and (r['誰'] in 詞) and (詞[r['誰']]['型別'] != '錢')]
    值 = next((d for d in 詞.values() if d['原形'] in 查.用處的字('值多少') and int(d['位']) == 元迄 + 1), None)
    緊接 = 句[動迄:起] == ' '
    if 值 is not None:
        們, 頭, 間 = ([r['誰'] for r in 取('角') if r['號'] == 值['號'] and r['角色'] == '內'] if len(動們) == 1 and 緊接 else [], 句[:起], (int(值['位']) + len(值['原字']), {'of'}))
    elif len(動們) == 1 and 動['原形'] in 查.動作是('付錢') and 緊接:
        們, 頭, 間 = ([d['號'] for d in 詞.values() if int(d['位']) > 元迄 and d['型別'] != '錢'], 句[:動起] + 換['付錢'] + ' ', (元迄, {'for', *沒說}))
    elif len(動們) == 2 and 動們[1]['原形'] in 查.動作是('賣') and 緊接 and (not 受(動)) and (int(動們[1]['位']) > 元迄) and 只有(句[元迄:int(動們[1]['位'])], ('by', 'from')):
        們, 頭, 間 = (受(動們[1]), 句[:動起] + 換['賣東西'] + ' ', (int(動們[1]['位']) + len(動們[1]['原字']), 沒說))
    elif len(動們) == 1 and (動['原形'] in 查.動作是('買') or 動['原形'] in 查.動作是('賣')):
        們, 頭, 間 = (受(動), 句[:動迄] + ' ', (動迄, 沒說))
    else:
        return []
    範 = 那樣(們[0]) if len(們) == 1 else None
    if 範 is None or not 只有(句[間[0]:範[0]], 間[1]) or (not (只有(句[範[1]:起], 一共 | {'for'}) and 'for' in 句[範[1]:起].split() if 起 > 範[1] else True)) or (not 只有(句[max(範[1], 元迄):], 一共)):
        return []
    物, 元 = (句[slice(*範)], 句[起:元迄])
    return [(f'{頭}some {物}.', []), (f'The {物} are {元}.', [(價, 元, 起)])]

def 描述入口字表() -> dict:
    from 讀者寫行 import 字表
    return 字表()
一筆錢 = '(?:\\$\\d[\\d,.]*|\\d[\\d,.]*[- ]dollars?)'

def 元(字: str) -> str:
    return 字 if 字.startswith('$') else 字.rstrip('s').replace('-', ' ') + 's'
_價在前 = re.compile(f'^(?P<前>.+?) (?:(?P<一>an? )|(?P<幾>\\d+ (?:[a-z]+ of )?))(?P<元>{一筆錢}) (?P<物>[a-z]+(?: [a-z]+)?)(?P<尾>(?: (?:for|to|from) [A-Z][a-z]+)?)\\.$')

def 切價在前(句: str) -> list:
    import 接基本行
    from 基本 import 多義的, 查
    m = _價在前.match(句)
    if not m or not any((d['原形'] in 查.動作是('買') or d['原形'] in 查.動作是('賣') for d in 語.取欄(接基本行.誰是誰(句), '動'))):
        return []
    if m['物'].split()[-1] in 查.鈔票() or '錢' in 多義的.候選(m['物'].split()[-1]):
        return []
    錢數 = 元(m['元'])
    if m['幾']:
        if 'pairs' in m['幾'] and (not m['尾']):
            return [(f"{m['前']} {m['幾']}{m['物']} for {錢數} each.", [(價, 錢數.split()[0].lstrip('$'), m.start('元'))])]
        名 = re.sub('^\\d+ ', '', m['幾']) + m['物']
        return [(f"{m['前']} {m['幾']}{m['物']}{m['尾']}.", []), (f'The {名} are {錢數} each.', [(價, 錢數.split()[0].lstrip('$'), m.start('元'))])]
    return [(f"{m['前']} {m['一']}{m['物']}{m['尾']} for {錢數}.", [])]
_幾張鈔 = re.compile(f'\\bwith (?P<幾>[a-z]+|\\d+) (?P<元>{一筆錢}|\\$?\\d+) (?P<鈔>[a-z]+)\\b')

def _幾元(字: str) -> int:
    return int(re.search('\\d+', 字)[0])

def 切幾張鈔票(句: str) -> list:
    import 數詞
    m = _幾張鈔.search(句)
    from 基本 import 查
    幾 = m and m['鈔'] in 查.鈔票() and (int(m['幾']) if m['幾'].isdigit() else 數詞.個.get(m['幾']))
    return [(f"{句[:m.start()]}with {int(幾) * _幾元(m['元'])} dollars{句[m.end():]}", [])] if 幾 else []

def 換算過的數(題: str) -> list:
    import 數詞
    return [int(m[k]) for m in _第幾頁到.finditer(題) for k in ('起', '迄')] + [n for m in _幾張鈔.finditer(題) for n in (int(m['幾']) if m['幾'].isdigit() else 數詞.個.get(m['幾']), _幾元(m['元'])) if n is not None]
_第幾頁到 = re.compile('\\b(?P<前>[A-Za-z]+ [a-z]+) (?:from )?pages? (?P<起>\\d+) (?:to|through)(?: page)? (?P<迄>\\d+)(?= |\\.)')

def 切第幾頁到(句: str) -> list:
    m = _第幾頁到.search(句)
    if not m or int(m['迄']) < int(m['起']):
        return []
    return [(f"{句[:m.start()]}{m['前']} {int(m['迄']) - int(m['起']) + 1} pages{句[m.end():]}", [])]
