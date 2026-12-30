# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 文法部件
import 螺旋語 as 語
import 詞形
from 事實種類 import 分不清

def _行(句: str, *種們) -> list:
    from 接基本行 import 基本行
    底 = list(基本行(句))
    return [語.取欄(底, 種) for 種 in 種們]

def _句首人名(句: str, 詞們: list, 代們: list, 主號: str) -> str:
    if 主號 in {d['號'] for d in 詞們}:
        d = next((d for d in 詞們 if d['號'] == 主號))
        位 = int(d['位'])
        前 = 句[:位].rstrip().split()
        冠 = 前[-1] if 前 and 前[-1].lower() in ('a', 'an', 'the') else ''
        詞 = f"{冠} {d['原字']}" if 冠 else d['原字']
        return 詞[0].upper() + 詞[1:]
    if 主號 in {d['號'] for d in 代們}:
        d = next((d for d in 代們 if d['號'] == 主號))
        w = d['原字']
        return w[0].upper() + w[1:]
    return ''

def _每件花(句: str) -> tuple:
    from 基本 import 查
    詞們, 動們, 數們, 角們, 用處 = _行(句, '詞', '動', '數', '角', '用處')
    if not any((u['哪種'] == '每一個' and str(u['位']).isdigit() and (int(u['位']) == 0) for u in 用處)):
        return ()
    有位動 = sorted((d for d in 動們 if str(d['位']).isdigit()), key=lambda d: int(d['位']))
    if len(有位動) < 2:
        return ()
    做動, 花動 = (有位動[0], 有位動[-1])
    做原 = 詞形.動詞原形(做動['原字'].lower()) or 做動['原形']
    分 = (詞形.動詞變化(做原) or {}).get('分')
    if not 做原 or (分 != 做動['原字'].lower() and 做動['時態'] != '過去'):
        return ()
    花原 = 花動['原形']
    if 花原 not in 查.用處的字('花時間的動作') | {'cost', 'need', 'use'}:
        return ()
    花起, 做起 = (int(花動['位']), int(做動['位']))
    前詞 = [d for d in 詞們 if str(d['位']).isdigit() and int(d['位']) < 做起]
    if not 前詞:
        return ()
    物 = 前詞[-1]
    物尾 = int(物['位']) + len(物['原字'])
    花後數 = [n for n in 數們 if str(n['位']).isdigit() and int(n['位']) > 花起 and n['值'].isdigit()]
    if len(花後數) != 1:
        return ()
    單詞 = next((d for d in 詞們 if d['號'] == 花後數[0]['跟']), None)
    if not 單詞:
        return ()
    主型 = 文法部件.主型(詞形.單(單詞['原字'].lower())) or 單詞['型別']
    if 主型 not in ('時間', '錢', '長度', '重量', '容積', '面積', '度量'):
        return ()
    限定人 = ''
    for r in 角們:
        if r['號'] == 做動['號'] and r['角色'] == '主' and (r.get('依據') == 'by'):
            人 = next((d for d in 詞們 if d['號'] == r['誰'] and d['型別'] == '人'), None)
            if 人 and 人['原字'][:1].isupper():
                限定人 = 人['原字']
    return (物['原形'], 物尾, 做原, 花動, 單詞, 主型, 限定人)

def _問得上(問句: str, 主型: str, 單原: str) -> bool:
    if re.search('\\d', 問句):
        return False
    詞們 = _行(問句, '詞')[0]
    for d in 詞們:
        w = 詞形.單(d['原字'].lower())
        if w == 單原 or (文法部件.主型(w) or d['型別']) == 主型:
            return True
    return False

def _找做了(句們: list, 跳: int, 物: str, 做: str) -> tuple:
    做了, 別數, 非發生同動 = ([], [], False)
    for k, s in enumerate(句們):
        if k == 跳:
            continue
        詞們, 動們, 數們, 角們, 代們 = _行(s, '詞', '動', '數', '角', '代')
        是物 = {d['號'] for d in 詞們 if d['原形'] == 物}
        是代 = {d['號'] for d in 代們}
        用掉數 = set()
        for d in 動們:
            if d['原形'] != 做:
                continue
            受們 = [r['誰'] for r in 角們 if r['號'] == d['號'] and r['角色'] == '受']
            主們 = [r['誰'] for r in 角們 if r['號'] == d['號'] and r['角色'] == '主']
            配物 = [u for u in 受們 if u in 是物 or u in 是代]
            if not 配物:
                continue
            if d['情形'] != '發生':
                非發生同動 = True
                continue
            數配 = [n for n in 數們 if n['跟'] in 配物 and n['值'].isdigit() and (int(n['值']) > 0)]
            if len(數配) != 1:
                非發生同動 = True
                continue
            人詞 = _句首人名(s, 詞們, 代們, 主們[0]) if 主們 else ''
            if not 人詞:
                continue
            用掉數.add(id(數配[0]))
            做了.append((k, 人詞, d['原字'], 數配[0]['值'], 數配[0]['位']))
        for n in 數們:
            if id(n) in 用掉數 or not n['值'].isdigit():
                continue
            if n['跟'] in 是物 or n['怎麼跟'] in ('省略', '其中'):
                別數.append((k, n['值']))
    return (做了, 別數, 非發生同動)

def _問句去重(問句: str, 做: str, 物: str) -> str:
    m = re.search('^(?P<前>.* spend) (?P<做>[a-z]+ing)(?: (?:the |these |those |all )*(?P<物>[a-z]+))?\\?$', 問句)
    if not m:
        return 問句
    if (詞形.動詞原形(m['做']) or '') == 做 and (not m['物'] or 詞形.單(m['物']) == 物):
        return m['前'] + '?'
    return 問句

def 換(題: str) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 3:
        return 題
    候選 = [(i, 句, 資) for i, 句 in enumerate(句們[:-1]) if (資 := _每件花(句))]
    if len(候選) != 1:
        return 題
    i, 句0, (物, 物尾, 做, 花動, 單詞, 主型, 限定人) = 候選[0]
    if 做 in ('cost', 'price', 'charge'):
        return 題
    問句 = 句們[-1]
    if not _問得上(問句, 主型, 單詞['原形']):
        return 題
    做了, 別數, 非發生同動 = _找做了(句們[:-1], i, 物, 做)
    if not 做了:
        if 別數 or 非發生同動:
            raise 分不清(f'只說了有 {物}，沒說真的 {做} 了幾個')
        return 題
    if len(做了) != 1 or not 別數 or 非發生同動:
        return 題
    k, 人詞, 做原字, 做數, _ = 做了[0]
    if 限定人 and 人詞[:1].isupper() and (人詞.lower() not in ('she', 'he', 'they')) and (人詞 != 限定人):
        return 題
    if any((int(v) < int(做數) for _, v in 別數)):
        return 題
    複物 = next((w for s in 句們 for w in re.findall('[a-z]+', s) if w != 物 and 詞形.單(w) == 物), 物 + 's')
    花起 = int(花動['位'])
    if 主型 == '時間' and 花動['原形'] == 'take':
        新句0 = f"{句0[:物尾]} {句0[花起:].rstrip('. ')} to {做}."
        新動作 = f'{人詞} {做原字} {做數} {複物}.'
        新問 = _問句去重(問句, 做, 物)
    elif 主型 == '錢' and 花動['原形'] == 'cost':
        新句0 = f"{句0[:物尾]} {句0[花起:].rstrip('. ')}."
        買字 = 'buy' if 人詞.lower() in ('they', 'i', 'we', 'you') else 'buys'
        新動作 = f'{人詞} {買字} {做數} {複物}.'
        新問 = 問句
    else:
        尾餘 = 句0[花起 + len(花動['原字']):].rstrip('. ')
        新句0 = f'{句0[:物尾]} uses{尾餘}.'
        新動作 = f'{人詞} {做原字} {做數} {複物}.'
        新問 = 問句
    拿掉 = {m_k for m_k, _ in 別數 if m_k != k}
    新句們 = []
    for idx, s in enumerate(句們[:-1]):
        if idx == i:
            新句們.append(新句0)
        elif idx == k:
            新句們.append(新動作)
        elif idx in 拿掉:
            continue
        else:
            新句們.append(s)
    新句們.append(新問)
    return ' '.join(新句們)

def _說得出(題: str, 句: str) -> str:
    try:
        新 = 換(題)
    except 分不清:
        return ''
    return '只算真的做了的那幾個，沒做的數量不算' if 新 != 題 and 句 not in 新 else ''
換.說得出 = _說得出
