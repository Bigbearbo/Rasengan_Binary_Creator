# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re

def _載表():
    檔 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '英文階梯', '概念表_分', '可略句.jsonl')
    表 = {}
    for l in open(檔, encoding='utf-8'):
        if l.strip():
            o = json.loads(l)
            表[o['表']] = re.compile(o['式']) if '式' in o else o['對'] if '對' in o else {k: set(v) for k, v in o['家'].items()} if '家' in o else set(o['詞'])
    return 表
_表 = _載表()
_家 = {w: 家 for 家, 詞 in _表['語義家族'].items() for w in 詞}
_容器, _動作, _比例, _未實現, _轉折 = (_表['容器詞'], _表['動作動詞'], _表['比例關係'], _表['未實現'], _表['實現轉折'])
_人代, _停用, _不規則, _非人名 = (_表['人代名'], _表['停用名詞'], _表['不規則複數'], _表['非人名'])
_合計問, _連帶, _時前, _時後, _連接 = (_表['合計問'], _表['連帶關係'], _表['靜態時間前'], _表['靜態時間後'], _表['靜態連接詞'])
_回指 = _表['回指量詞']
_情境問 = _表['問句情境式']

def _意圖即所問(s: str, 問: str) -> bool:
    if not _情境問.search(問):
        return False
    名 = set(_人名(s)) | set(_人名(問))
    幹 = lambda t: {_幹(w) for w in re.findall('[A-Za-z]+', t) if w not in 名} - _停用 - {''}
    意 = {w for w in 幹(s) if not _未實現.search(w)}
    return bool(意 & 幹(問))

def _幹(w: str) -> str:
    w = re.sub('[^a-z]', '', w.lower())
    if not w:
        return ''
    if w in _不規則:
        return _不規則[w]
    if len(w) > 4 and w.endswith('ies'):
        return w[:-3] + 'y'
    if len(w) > 4 and w.endswith(('shes', 'ches', 'xes', 'zes', 'sses')):
        return w[:-2]
    if len(w) > 3 and w.endswith('s') and (not w.endswith(('ss', 'us', 'is'))):
        return w[:-1]
    return w
from 句法解壓 import 切句 as _切句

def _人名(句: str) -> list[str]:
    return list(dict.fromkeys((w for w in re.findall('\\b([A-Z][a-z]{1,})\\b', 句) if w not in _非人名)))

def _問目標(問: str, 前句們: list[str]) -> dict:
    ql = 問.lower()
    合 = bool(_合計問.search(ql))
    主們 = _人名(問)
    if not 主們:
        if re.search('\\b(?:he|him|his|she|her)\\b', ql):
            for ps in reversed(前句們):
                if _人名(ps):
                    主們 = [_人名(ps)[0]]
                    break
        elif re.search('\\b(?:they|them|their)\\b', ql):
            合 = True
    物們 = []
    if re.search('\\bhow many\\s', ql):
        seg = re.search('\\bhow many\\s+(?:more\\s+|fewer\\s+)?([a-z][a-z\\s-]{0,35}?)(?:\\s+(?:does|do|did|is|are|was|were|will|can|remain|left|in|on|at|of|than)\\b|\\?|$)', ql)
        if seg:
            物們 += [_幹(t) for t in re.findall('[a-z]+', seg.group(1))]
        else:
            m = re.search('\\bhow many\\s+(?:more\\s+|fewer\\s+)?(?:[a-z-]+\\s+){0,2}?([a-z]+)\\b', ql)
            物們 += [_幹(m.group(1))] if m else []
    m = re.search('\\bhow much\\s+(?:more\\s+|less\\s+)?([a-z][a-z\\s-]{0,25}?)(?:\\s+(?:does|do|did|is|are|was|were|will|can|remain|left|in|on|at|of|than)\\b|\\?|$)', ql)
    if m:
        物們 += [_幹(t) for t in re.findall('[a-z]+', m.group(1))]
    if re.search('\\bhow long\\b', ql):
        物們 += ['length', 'time']
    if re.search('\\bhow old\\b', ql):
        物們.append('age')
    if re.search('\\b(?:what time|at what time)\\b', ql):
        物們.append('time')
    if re.search('\\b(?:cost|pay|paid|change|spend|spent|dollar|cent)\\b|\\$', ql):
        物們.append('money')
    物們 = list(dict.fromkeys((x for x in 物們 if x and x not in _停用)))
    return {'主': 主們, '物': 物們, '家': {_家[x] for x in 物們 if x in _家}, '合': 合}

def _純靜態(句: str):
    core = _時後.sub('.', _時前.sub('', 句.strip()))
    if _連接.search(core):
        return (False, None, [])
    m = re.match('^(He|She|They|[A-Z][a-z]+)\\s+(?:has|have|had)\\s+(?:\\$?\\d+(?:\\.\\d+)?)\\s+([a-zA-Z\\s-]+?)[.?!]?$', core)
    if m:
        if _比例.search(m.group(2)):
            return (False, None, [])
        名 = [n for n in (_幹(w) for w in re.findall('[a-zA-Z]+', m.group(2))) if n and n not in _停用]
        if '$' in core and 'dollar' not in 名:
            名.append('dollar')
        return (True, m.group(1), list(dict.fromkeys(名)))
    m = re.match('^There\\s+(?:is|are|was|were)\\s+\\d+(?:\\.\\d+)?\\s+([a-zA-Z\\s-]+?)(?:\\s+(?:in|on|at)\\s+[a-zA-Z\\s]+)?[.?!]?$', core, re.I)
    if m:
        if _比例.search(m.group(1)):
            return (False, None, [])
        名 = [n for n in (_幹(w) for w in re.findall('[a-zA-Z]+', m.group(1))) if n and n not in _停用]
        return (True, 'There', list(dict.fromkeys(名)))
    m = re.match('^(He|She|[A-Z][a-z]+)\\s+(?:is|was)\\s+\\d+\\s+years?\\s+old[.?!]?$', core)
    if m:
        return (True, m.group(1), ['age', 'year'])
    return (False, None, [])

def _被指到(句們: list[str], idx: int, 主: str | None, 物們: list[str]) -> str | None:
    前文 = ''
    for j, 句 in enumerate(句們):
        if j != idx:
            if 主 and re.search(f"\\b{re.escape(主)}'s\\b", 句):
                return 句
            代可指 = False
            if 主 and 主 not in ('There', 'He', 'She', 'They'):
                for m in re.finditer('[A-Za-z]+', 句):
                    if m.group(0).lower() in _人代 and re.search(f'\\b{re.escape(主)}\\b', 前文 + 句[:m.start()]):
                        代可指 = True
                        break
            elif 主 in ('He', 'She', 'They'):
                代可指 = any((w.lower() in _人代 for w in re.findall('[A-Za-z]+', 句)))
            if 代可指:
                return 句
            if _回指.search(句):
                詞幹 = {_幹(w) for w in re.findall('[A-Za-z]+', 句)}
                if 主 and re.search(f'\\b{re.escape(主)}\\b', 句) or 詞幹 & set(物們) or 代可指:
                    return 句
        前文 += 句 + ' '
    return None

def 判斷(題: str) -> list[dict]:
    句們 = _切句(題)
    if len(句們) < 2:
        return []
    問, 身 = (句們[-1], 句們[:-1])
    目 = _問目標(問, 身)
    出 = []
    for i, s in enumerate(身):

        def 判(定, 因):
            出.append({'索引': i, '句子': s, '判定': 定, '理由': 因})
        if not 目['物']:
            判('不可略', '問句沒鎖定單一所求物')
            continue
        if re.search('(?i)\\b\\d+(?:\\.\\d+)? of (?:them|these|those)\\b', s):
            判('不可略', 'of them 指前面的東西')
            continue
        if _未實現.search(s) and (not _轉折.search(s)):
            if _意圖即所問(s, 問):
                判('不可略', '意圖就是問句要算的情境（問句 will／would…，同一物）')
                continue
            指 = _被指到(句們, i, (_人名(s) or [None])[0], [])
            判('不可略', f'被別句指到：{指[:50]}') if 指 else 判('可略', 'S3 純未實現意圖句')
            continue
        if _比例.search(s):
            判('不可略', '含比例／剩餘／比較／回指詞')
            continue
        靜, 主, 名們 = _純靜態(s)
        if 靜 and 名們:
            指 = _被指到(句們, i, 主, 名們)
            if 指:
                判('不可略', f'硬守門：主詞或物被別句指到：{指[:50]}')
                continue
            問幹 = {_幹(w) for w in re.findall('[A-Za-z]+', 問)}
            if set(名們) - set(目['物']) & 問幹:
                判('不可略', f"問句點到這句的子類詞 {sorted(set(名們) - set(目['物']) & 問幹)}")
                continue
            句家 = {_家[n] for n in 名們 if n in _家}
            重疊 = bool(set(名們) & set(目['物'])) or bool(句家 & 目['家'])
            自己 = bool(主) and any((主.lower() == p.lower() for p in 目['主']))
            別句有 = bool(主) and 主 not in ('There',) and any((re.search(f'\\b{re.escape(主)}\\b', o) for o in 身 if o is not s))
            if not 重疊 and (not set(名們) & _容器) and ('money' not in 句家) and (not 自己) and (not 別句有):
                if not any((re.search(f'\\b{re.escape(n)}s?\\b', o.lower()) for o in 身 if o is not s for n in 名們)):
                    判('可略', f"S1 純靜態句，物件 {名們} 跟所求 {目['物']} 不相交")
                    continue
            無主 = [o for o in 身 if (m := re.match('^\\d[\\d,]* (?:of the )?([a-z]+) (?!(?:is|are|was|were|costs?)\\b)[a-z]+', o)) and _幹(m[1]) in 名們]
            if 重疊 and 無主:
                判('不可略', f'沒說是誰的：{無主[0][:50]}')
                continue
            if 重疊 and (not 目['合']) and (len(目['主']) == 1) and (主 not in (None, 'There', 'He', 'She', 'They', 'It')) and (主.lower() != 目['主'][0].lower()) and (not any((re.search(f'\\b{re.escape(主.lower())}\\b', o.lower()) and _連帶.search(o.lower()) for o in 身 if o is not s))):
                判('可略', f"S2 他者 {主} 的純靜態初始帳（問 {目['主'][0]}），沒有比較／合計連結")
                continue
        if any((w.lower() in _動作 for w in re.findall('[A-Za-z]+', s))):
            判('不可略', '含事件動詞')
            continue
        判('不可略', '證不出無關（保守）')
    return 出

def 略(題: str) -> tuple[str, list[str]]:
    句們 = _切句(題)
    if len(句們) < 3:
        return (題, [])
    可 = {j['索引'] for j in 判斷(題) if j['判定'] == '可略'}
    if not 可:
        return (題, [])
    return (' '.join((s for i, s in enumerate(句們) if i not in 可)), [句們[i] for i in sorted(可)])
