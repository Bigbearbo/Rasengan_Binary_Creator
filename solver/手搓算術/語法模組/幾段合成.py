# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '幾段合成.json').read_text(encoding='utf-8'))
_或 = lambda 詞們: '(?:' + '|'.join(sorted(詞們, key=len, reverse=True)) + ')'
_十 = ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']
_序 = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth']
_次, _做, _均字, _合字 = (_或(_表['次']), _或(_表['做']), _或(_表['平均']), _或(_表['合計']))
_K = '(?:\\d+|' + '|'.join(_十) + ')'
_V = '\\d+(?:\\.\\d+)?'
_列 = f'{_V}(?:(?:, | and |, and ){_V})*'
_物 = '(?: (?!on\\b|and\\b|in\\b|over\\b|for\\b|per\\b|each\\b)[a-z]+)?'
_第 = _或(_序)
_日 = _或(_表['日子'])

def _值(w: str) -> F:
    return F(_十.index(w.lower()) + 1) if w.lower() in _十 else F(w)

def _段(次, 合, 位, 第=None):
    return {'次': F(次), '合': F(合), '位': 位, '第': 第}
_式 = [(f'(?:the )?{_均字} of (?:the |his |her )?(?P<k>{_K}) (?:[a-z]+ )??{_次} (?:is|was) (?P<a>{_V}){_物}', '均'), (f'(?P<k>{_K}) (?:[a-z]+ )??{_次} (?:{_均字}|have an? {_均字} of) (?P<a>{_V}){_物}', '均'), (f'.*?\\b{_均字}(?: of)? (?P<a>{_V}){_物}(?: (?:per|each|a|every) [a-z]+)? (?:on|over|for|across|in) (?:the |his |her )?(?:first |last |past )?(?P<k>{_K}) (?:[a-z]+ )??{_次}', '均'), (f'(?:the )?{_合字} of (?:the |his |her )?(?P<k>{_K})(?: (?:of (?:the|them) ?)?(?:[a-z]+ )??{_次})?(?: of them)? (?:is|was) (?P<s>{_V}){_物}', '合'), (f'.*?\\b{_做} (?:a total of )?(?P<s>{_V}){_物}(?: {_合字}| in total)? (?:on|over|in|across|for) (?:the |his |her )?(?:first |last |past )?(?P<k>{_K}) (?:[a-z]+ )??{_次}(?: combined| in total| altogether)?', '合'), (f'(?:on |in |over )?(?:the |his |her )?first (?P<k>{_K}) {_次},? .*?(?P<l>{_列}){_物}', '列'), (f'(?P<k>{_K}) (?:of (?:the|his|her) (?:{_K} )?)?(?:[a-z]+ )??{_次} (?:are|were) (?P<l>{_列})', '列'), (f'.*?\\b{_做} (?P<l>{_V}(?:(?:, | and |, and ){_V})+){_物}(?: (?:on|over|in|across|for) (?:the |his |her )?(?:first )?(?P<k>{_K}) (?:[a-z]+ )??{_次})?', '列'), (f'(?:the |a |an |his |her )?(?P<第>{_第}|another|last)(?: [a-z]+)? {_次} (?:is|was) (?P<v>{_V}){_物}', '單'), (f'(?:.*?\\b{_做} )?(?P<v>{_V}){_物} (?:on|in|for) (?:the |a |an |his |her )?(?P<第>{_第}|another|last)(?: [a-z]+)?(?: {_次})?', '單'), (f'(?:.*?\\b{_做} )?(?P<v>{_V}){_物} on (?P<日>{_日})', '單')]
_式 = [(re.compile(f'^(?:{s})$', re.I), 類) for s, 類 in _式]
造段 = _段

def _切(s: str) -> list[str]:
    return [x for x in re.split(f',? and (?=(?:{_做}|{_均字}) |{_V}{_物} (?:on|in|for) (?:the |a |an )?(?:{_第}|{_日}|another)\\b)|, (?={_V}{_物} on (?:{_第}|{_日}|the {_第})\\b)|; ', s, flags=re.I) if x]

def 段們(句們: list[str]):
    出 = []
    for s in 句們:
        s = s.rstrip('. ')
        for 片 in _切(s):
            中 = next(((m, 類) for 式, 類 in _式 if (m := 式.match(片))), None)
            if not 中:
                if re.search(f"\\d|\\b(?:{'|'.join(_十[1:])}|twice|half|more|fewer|less)\\b", 片, re.I):
                    return None
                continue
            m, 類 = 中
            g = m.groupdict()
            if 類 == '均':
                出.append(_段(_值(g['k']), _值(g['k']) * F(g['a']), '全'))
            elif 類 == '合':
                出.append(_段(_值(g['k']), F(g['s']), '全'))
            elif 類 == '列':
                數 = [F(x) for x in re.findall(_V, g['l'])]
                if g.get('k') and _值(g['k']) != len(數):
                    return None
                出.append(_段(len(數), sum(數), '列'))
            else:
                第 = (g.get('第') or '').lower()
                出.append(_段(1, F(g['v']), '另' if 第 == 'another' else '單', _序.index(第) + 1 if 第 in _序 else None))
    return 出

def _排(段: list[dict]):
    全們 = [x for x in 段 if x['位'] == '全']
    if not 全們:
        return (None, 段)
    大 = max(全們, key=lambda x: x['次'])
    別 = [x for x in 段 if x is not 大]
    if not 別:
        return (大, [])
    外 = [x['位'] == '另' or (x['第'] is not None and x['第'] > 大['次']) for x in 別]
    內 = [x['位'] in ('列', '全') and x['次'] < 大['次'] or (x['第'] is not None and x['第'] <= 大['次']) for x in 別]
    if all(外):
        return (None, 段)
    if all(內) and (not any(外)) and (sum((x['次'] for x in 別)) < 大['次']):
        return (大, 別)
    return ('分不清', None)

def 寫表(全, 部, 問: str) -> str:
    import 共用線
    寫 = 共用線._寫
    行 = ['名 物1 = 個 ; 可分']
    for i, x in enumerate(部, 1):
        行 += [f"量 次{i} = {寫(x['次'])}", f"量 合{i} = {寫(x['合'])}"]
    n = len(部)
    if 全:
        n += 1
        行 += [f"量 全次 = {寫(全['次'])}", f"量 全合 = {寫(全['合'])}", f'量 次{n} = ?', f'量 合{n} = ?']
    else:
        行 += ['量 全次 = ?', '量 全合 = ?']
    行 += ['量 平均 = ?']
    行 += [f"t0 加總(全次, {', '.join((f'次{i}' for i in range(1, n + 1)))})", f"t0 加總(全合, {', '.join((f'合{i}' for i in range(1, n + 1)))})"] if n > 1 else [f't0 比較(全次, 次{n}, 物1, 等)', f't0 比較(全合, 合{n}, 物1, 等)']
    行 += ['t0 比較(全合, 全次, 物1, 倍 平均)']
    return '\n'.join([*行, f"問 { {'平均': '平均', '合計': '全合', '缺': f'合{n}'}[問]}"])

def _問裡換了人(問句: str) -> bool:
    import 基本
    from 基本.查 import 查行, 用處的字
    料 = 查行(基本.讀(問句))
    來 = 用處的字('來幫忙')
    新 = 用處的字('新來的', '又一份')
    新人 = {x['號'] for x in 料.全部('修') if x['修'].lower() in 新}
    動們 = {x['號'] for x in 料.全部('動') if x['原形'] in 來}
    return any((x['誰'] in 新人 and x['號'] in 動們 and (x['角色'] == '主') for x in 料.全部('角')))

def 答(句們: list[str]) -> dict | None:
    import 共用線
    import 交模擬算
    問句 = 句們[-1]
    if len(句們) < 2 or re.search('\\b(?:more|fewer|less|than|speed|percent|highest|lowest|difference|exceed[a-z]*|left|remain[a-z]*|above|below|(?:this|that|the|a|whole) (?:week|month|year))\\b|%|\\bround(?:ed|ing)?\\b|\\bnearest\\b', 問句, re.I):
        return None
    if not re.search(f'\\b(?:{_均字}|{_第}|{_日}|{_合字}|other|last|remaining)\\b', 問句, re.I):
        return None
    描述 = list(句們[:-1])
    人 = {w for x in 描述 for w in re.findall('(?:^|(?<=and )|(?<=while ))[A-Z][a-z]+(?= (?:[a-z]+ ){0,2}\\d)', x) if w.lower() not in _十 and w not in ('The', 'On', 'In', 'Over', 'A', 'An', 'One', 'She', 'He', 'They', 'It')}
    if len(人) > 1 or re.search('\\b(?:doubled?|tripled?|halved|dropped|removed|replaced|increased|decreased|changed|swapped|corrected|erased|added|left out|taken out|another (?:student|girl|boy|player|person|team|class))\\b', ' '.join(描述)):
        return None
    目標 = re.search(f'\\b(?:to|so that [a-z ]+?) (?:have an? |get an? )?{_均字}(?: of)? (?P<a>{_V}){_物}(?: (?:per|each|a) [a-z]+)? (?:over|for|on|across|in) (?:the |all )?(?P<k>{_K}) {_次}', 問句, re.I)
    段 = 段們(描述)
    if not 段:
        return None
    if 目標:
        段.append(_段(_值(目標['k']), _值(目標['k']) * F(目標['a']), '全'))
        for x in 段[:-1]:
            if x['位'] == '全' or x['次'] >= 段[-1]['次']:
                return None
            x['位'] = '列'
        全, 部, 要 = (段[-1], 段[:-1], '缺')
    else:
        全, 部 = _排(段)
        if 全 == '分不清':
            return None
        缺問 = re.search(f'\\b(?:the|his|her|on|on the) (?:{_第}|other|last|remaining|{_日})\\b', 問句, re.I)
        要 = '缺' if 全 and 部 and 缺問 else '平均' if re.search(f'\\b{_均字}\\b', 問句, re.I) else '合計' if re.search(f'\\b{_合字}\\b', 問句, re.I) else None
        幾 = re.search(f'\\b(?:the|all|these|those|over|on|of) (?P<k>{_K}) {_次}\\b', 問句, re.I)
        總次 = 全['次'] if 全 else sum((x['次'] for x in 部))
        if not 要 or (要 != '缺' and 幾 and (_值(幾['k']) != 總次)):
            return None
        if 要 == '平均' and _問裡換了人(問句):
            return None
        if 要 == '平均' and re.match('How many', 問句) and (not re.search('\\bon average\\b|\\b(?:per|each|a) [a-z]+', 問句)):
            return None
        if 要 != '缺' and 缺問:
            return None
        if 全 and (not 部):
            全, 部 = (None, [全])
    問第 = re.search(f'\\b({_第})\\b', 缺問[0], re.I) if 要 == '缺' and (not 目標) else None
    if 問第 and (n := (_序.index(問第[1].lower()) + 1)) != 全['次'] and (n > 全['次'] or not all((x['第'] for x in 部)) or n in [x['第'] for x in 部]):
        return None
    if 要 == '缺' and 全['次'] - sum((x['次'] for x in 部)) != 1:
        return None
    表 = 寫表(全, 部, 要)
    r = 交模擬算.算一張表(表)
    if r.get('判') != '答' or F(str(r['值'])) < 0:
        return None
    出 = 共用線._成({}, F(str(r['值'])), '幾段合成', f'問{要}；' + '；'.join((f"{共用線._寫(x['次'])} 次合計 {共用線._寫(x['合'])}" for x in [*([全] if 全 else []), *部])) + (f"（目標平均 {目標['a']}）" if 目標 else ''))
    出['表'] = f"{表}\n{出.get('表') or ''}"
    return 出
