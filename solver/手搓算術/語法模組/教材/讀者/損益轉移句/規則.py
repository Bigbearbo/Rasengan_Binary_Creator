# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_詞表 = _表['詞表']
_倍表 = _表['倍詞表']
_百表 = _表['百分詞表']

def _詞正(詞們: list[str]) -> str:
    return '(?:' + '|'.join((re.escape(w).replace('\\ ', '\\s+') for w in sorted(詞們, key=len, reverse=True))) + ')'
_NUM = '\\d+(?:\\.\\d+)?'
_PCT = '(?:' + _詞正(list(_百表.keys())) + f'|{_NUM})'
_BUY = _詞正(_詞表['買入動詞'])
_SELL = _詞正(_詞表['賣出動詞'])
_UNIT_P = _詞正(_詞表['單價詞'])
_GIVE = _詞正(_詞表['給出動詞'])
_REM = _詞正(_詞表['剩餘詞'])
_RE_買A = re.compile(f'(?i)\\b(?:{_BUY})\\s+(?P<q>{_NUM})\\s+(?P<item>[a-z]+)\\s+(?:for|at)\\s+\\$?(?P<p>{_NUM})\\s+dollars?\\s+(?:{_UNIT_P})\\b')
_RE_買B = re.compile(f'(?i)\\b(?:pays?|paid)\\s+\\$?(?P<p>{_NUM})\\s+dollars?\\s+(?:for|per)\\s+(?:each|every)\\s+(?:of\\s+(?:the\\s+)?)?(?P<q>{_NUM})\\s+(?P<item>[a-z]+)\\b')
_RE_箱裝 = re.compile(f'(?i)\\b(?:{_BUY})\\s+(?P<b>{_NUM})\\s+boxes?\\s+of\\s+(?P<item>[a-z]+),?\\s+with\\s+(?P<per>{_NUM})\\s+[a-z]+\\s+in\\s+each\\s+box\\b')
_RE_單本 = re.compile(f'(?i)\\beach\\s+[a-z]+\\s+costs?\\s+(?:the\\s+[a-z]+\\s+)?\\$?(?P<p>{_NUM})\\s+dollars?\\b')
_RE_原售 = re.compile(f'(?i)\\boriginal\\s+(?:selling\\s+)?price\\s+is\\s+\\$?(?P<p>{_NUM})\\s+dollars?\\s+(?:per|for\\s+each)\\b')
_RE_全折 = re.compile(f'(?i)\\ball\\s+[a-z]+\\s+(?:are|were)\\s+sold\\s+at\\s+a\\s+(?P<d>{_NUM})\\s*(?:%|percent)\\s+discount\\b')
_RE_批折 = re.compile(f'(?i)\\b(?:{_SELL})\\s+(?P<q>{_NUM})\\s+(?:[a-z]+\\s+)?(?P<item>[a-z]+)\\s+at\\s+a\\s+(?P<d>{_NUM})\\s*(?:%|percent)\\s+discount\\b')
_RE_總收 = re.compile(f'(?i)\\b(?:receives?|received|collects?|collected|gets?|got|earns?|earned)\\s+\\$?(?P<rev>{_NUM})\\s+dollars?(?:\\s+in\\s+total)?\\b')
_RE_賣主動 = re.compile(f'(?i)\\b(?:{_SELL})\\s+(?P<q>{_NUM})\\s+(?:of\\s+them|[a-z]+)\\s+(?:for|at)\\s+\\$?(?P<p>{_NUM})\\s+dollars?\\s+(?:{_UNIT_P})\\b')
_RE_賣被動 = re.compile(f'(?i)\\b(?P<q>{_NUM})\\s+(?:of\\s+them|[a-z]+)\\s+(?:were|are)\\s+sold\\s+(?:for|at)\\s+\\$?(?P<p>{_NUM})\\s+dollars?\\s+(?:{_UNIT_P})\\b')
_RE_賣剩餘 = re.compile(f'(?i)\\b(?:the\\s+)?(?:{_REM})(?:\\s+(?P<q>{_NUM}))?(?:\\s+(?:of\\s+them|[a-z]+))?\\s+(?:(?:were|are)\\s+sold\\s+)?(?:for|at)\\s+\\$?(?P<p>{_NUM})\\s+dollars?\\s+(?:{_UNIT_P})\\b')
_RE_溶液量 = re.compile(f'(?i)\\b(?:contains?|holds?|has|had|have)\\s+(?P<v0>{_NUM})\\s+(?P<u>liters?|ml|gallons?)\\s+of\\b')
_RE_濃度A = re.compile(f'(?i)\\b(?P<p0>{_PCT})\\s*(?:%|percent)\\s+of\\s+the\\s+solution(?:\\s+by\\s+volume)?\\s+is\\s+[a-z]+\\b')
_RE_濃度B = re.compile(f'(?i)\\bthat\\s+is\\s+(?P<p0>{_PCT})\\s*(?:%|percent)\\s+[a-z]+\\b')
_RE_濃度C = re.compile(f'(?i)\\bof\\s+(?:a\\s+)?(?P<p0>{_PCT})\\s*(?:%|percent)\\s+[a-z]+\\s+solution\\b')
_RE_純水 = re.compile(f'(?i)\\b(?P<add>{_PCT})\\s+(?P<u>liters?|ml|gallons?)\\s+of\\s+pure\\s+water\\s+(?:is|are)\\s+added\\b')
_RE_目標濃 = re.compile(f'(?i)\\bto\\s+(?:make|get|obtain|produce|create|reach)\\s+(?:a\\s+)?(?P<p1>{_PCT})\\s*(?:%|percent\\b)')
_RE_數百變 = re.compile(f'(?i)\\ba\\s+number\\s+is\\s+(?P<d1>increased|decreased)\\s+by\\s+(?P<pct>{_NUM})\\s*(?:%|percent)\\b')
_RE_續加減 = re.compile(f'(?i)\\b(?:resulting\\s+number\\s+is\\s+)?(?:then\\s+)?(?P<d2>increased|decreased)\\s+by\\s+(?P<c>{_NUM})(?!\\s*(?:%|percent))\\b')
_RE_終值 = re.compile(f'(?i)\\bfinal\\s+(?:number|result|value)\\s+is\\s+(?P<fin>{_NUM})\\b')
_RE_持有 = re.compile(f'^\\s*(?P<who>[A-Z][a-z]+)\\s+(?:has|owns?|holds?)\\s+(?P<n>{_NUM})\\s+(?P<item>[a-z]+)\\.?\\s*$')
_RE_移轉等 = re.compile(f'(?i)\\b(?:must|should|needs?\\s+to)\\s+(?P<fr>[A-Z][a-z]+)\\s+(?:{_GIVE})\\s+to\\s+(?P<to>[A-Z][a-z]+)\\s+so\\s+(?:that\\s+)?(?:they|both)\\b.*\\b(?:same\\s+number|equal\\s+numbers?|equal\\s+amounts?)\\b')
_RE_移轉倍 = re.compile(f'(?i)\\b(?:must|should|needs?\\s+to)\\s+(?P<fr>[A-Z][a-z]+)\\s+(?:{_GIVE})\\s+to\\s+(?P<to>[A-Z][a-z]+)\\s+so\\s+(?:that\\s+)?(?P<big>[A-Z][a-z]+)\\s+has\\s+(?P<mul>twice|double|two\\s+times|three\\s+times|triple|four\\s+times|five\\s+times|\\d+\\s+times)\\s+as\\s+many\\b.*\\bas\\s+(?P<small>[A-Z][a-z]+)\\b')

def _解百(raw: str) -> F:
    low = raw.strip().lower()
    if low in _百表:
        return F(_百表[low])
    return F(low)

def _解倍(raw: str) -> F:
    low = re.sub('\\s+', ' ', raw.strip().lower())
    if low in _倍表:
        return F(_倍表[low])
    m = re.match('^(\\d+)\\s+times$', low)
    return F(int(m.group(1))) if m else F(1)

def _拆子句(句: str) -> list[str]:
    parts = re.split('(?i)(?:,|;)?\\s+\\band\\b\\s+|\\s*;\\s*', 句.strip())
    parts = [p.strip(' .') for p in parts if p.strip(' .')]
    if len(parts) <= 1:
        return [句.strip(' .')]
    有線索 = sum((1 for p in parts if any((r.search(p) for r in (_RE_賣主動, _RE_賣被動, _RE_賣剩餘, _RE_批折, _RE_總收, _RE_數百變, _RE_續加減, _RE_溶液量, _RE_濃度A, _RE_濃度B, _RE_純水, _RE_持有)))))
    return parts if 有線索 >= 2 else [句.strip(' .')]

def _解子句(s: str, 狀態: dict, q_last: str, M) -> list[dict]:
    事實們: list[dict] = []
    m = _RE_箱裝.search(s)
    if m:
        事實們.append({'事實': '箱進貨', '箱數': F(m.group('b')), '每箱': F(m.group('per')), '物': M._幹(m.group('item'))})
        return 事實們
    m = _RE_單本.search(s)
    if m and 狀態.get('有箱進貨'):
        事實們.append({'事實': '單件成本', '價': F(m.group('p'))})
        return 事實們
    m = _RE_原售.search(s)
    if m and (狀態.get('有箱進貨') or 狀態.get('有進貨')):
        事實們.append({'事實': '原售價', '價': F(m.group('p'))})
        return 事實們
    m = _RE_全折.search(s)
    if m and (狀態.get('有箱進貨') or 狀態.get('有進貨')):
        事實們.append({'事實': '全批折扣', '折': F(m.group('d'))})
        return 事實們
    m = _RE_買A.search(s) or _RE_買B.search(s)
    if m:
        事實們.append({'事實': '進貨', '件': F(m.group('q')), '單價': F(m.group('p')), '物': M._幹(m.group('item'))})
        return 事實們
    m_d = _RE_批折.search(s)
    if m_d:
        事實們.append({'事實': '批折售', '件': F(m_d.group('q')), '折': F(m_d.group('d')), '物': M._幹(m_d.group('item'))})
    m_r = _RE_總收.search(s)
    if m_r and (m_d or 狀態.get('有批折')):
        事實們.append({'事實': '批折總收', '總收': F(m_r.group('rev'))})
    if 事實們:
        return 事實們
    m_rem = _RE_賣剩餘.search(s)
    if m_rem:
        q_val = F(m_rem.group('q')) if m_rem.group('q') else None
        事實們.append({'事實': '售出', '件': q_val, '單價': F(m_rem.group('p')), '是剩餘': True})
        return 事實們
    m_s = _RE_賣主動.search(s) or _RE_賣被動.search(s)
    if m_s:
        事實們.append({'事實': '售出', '件': F(m_s.group('q')), '單價': F(m_s.group('p')), '是剩餘': False})
        return 事實們
    m_v = _RE_溶液量.search(s)
    if m_v and re.search('(?i)\\b(?:solution|salt\\s+water|sugar\\s+water|acid|alcohol|vinegar|syrup|mixture)\\b', s):
        事實們.append({'事實': '溶液量', '量': F(m_v.group('v0')), '單位': M._幹(m_v.group('u'))})
        m_tg = _RE_目標濃.search(q_last)
        if m_tg:
            事實們.append({'事實': '目標濃度', '百': _解百(m_tg.group('p1'))})
    m_c = _RE_濃度A.search(s) or _RE_濃度B.search(s) or _RE_濃度C.search(s)
    if m_c:
        事實們.append({'事實': '溶液濃度', '百': _解百(m_c.group('p0'))})
    m_w = _RE_純水.search(s)
    if m_w:
        事實們.append({'事實': '加純水', '量': _解百(m_w.group('add')), '單位': M._幹(m_w.group('u'))})
    if 事實們:
        return 事實們
    m_p1 = _RE_數百變.search(s)
    if m_p1:
        事實們.append({'事實': '數百變', '方向': m_p1.group('d1').lower(), '百': F(m_p1.group('pct'))})
        return 事實們
    m_p2 = _RE_續加減.search(s)
    if m_p2 and 狀態.get('有數百變'):
        事實們.append({'事實': '續加減', '方向': m_p2.group('d2').lower(), '常': F(m_p2.group('c'))})
        return 事實們
    m_fin = _RE_終值.search(s)
    if m_fin and 狀態.get('有數百變'):
        事實們.append({'事實': '終值', '值': F(m_fin.group('fin'))})
        return 事實們
    m_h = _RE_持有.match(s)
    if m_h and (_RE_移轉等.search(q_last) or _RE_移轉倍.search(q_last)):
        事實們.append({'事實': '持有', '人': m_h.group('who'), '量': F(m_h.group('n')), '物': M._幹(m_h.group('item'))})
        m_eq = _RE_移轉等.search(q_last)
        m_ml = _RE_移轉倍.search(q_last)
        if m_eq:
            事實們.append({'事實': '移轉目標', '給方': m_eq.group('fr'), '收方': m_eq.group('to'), '倍': F(1), '大為收': True})
        elif m_ml:
            事實們.append({'事實': '移轉目標', '給方': m_ml.group('fr'), '收方': m_ml.group('to'), '倍': _解倍(m_ml.group('mul')), '大為收': m_ml.group('big').lower() == m_ml.group('to').lower()})
        return 事實們
    if 狀態.get('有批折') and re.search('(?i)\\bsame\\s+original\\s+price\\b', s):
        return [{'事實': '附帶確認'}]
    if 狀態.get('有溶液') and re.search('(?i)\\bvolumes?\\s+are\\s+additive\\b', s):
        return [{'事實': '附帶確認'}]
    if 狀態.get('有移轉') and re.search('(?i)\\b(?:transfer|fractional)\\b', s):
        return [{'事實': '附帶確認', '可分': bool(re.search('(?i)\\bfractional\\b', s))}]
    return 事實們

def 讀(讀者, 句號: int, 句: str):
    import 子表
    import 教材
    import 每句出事實 as M
    模擬函 = 教材.模擬('損益轉移')
    if 模擬函 is None:
        return '不歸：模擬教材 損益轉移 沒上線'
    表 = 子表.取(讀者.簿)
    狀態 = {'有箱進貨': bool(表.查('損益', None, '箱數')), '有進貨': bool(表.查('損益', None, '進件')), '有批折': bool(表.查('損益', None, '批折件')), '有溶液': bool(表.查('損益', None, '原液') or 表.查('損益', None, '原濃')), '有數百變': bool(表.查('損益', None, '百值')), '有移轉': bool(表.查('損益', None, '移轉量'))}
    句們 = getattr(讀者, '句們', None) or []
    q_last = 句們[-1] if 句們 else ''
    全事實: list[dict] = []
    for sub in _拆子句(句):
        fs = _解子句(sub, 狀態, q_last, M)
        for f in fs:
            k = f['事實']
            if k == '箱進貨':
                狀態['有箱進貨'] = True
            elif k == '進貨':
                狀態['有進貨'] = True
            elif k == '批折售':
                狀態['有批折'] = True
            elif k in ('溶液量', '溶液濃度'):
                狀態['有溶液'] = True
            elif k == '數百變':
                狀態['有數百變'] = True
            elif k == '移轉目標':
                狀態['有移轉'] = True
            全事實.append(f)
    if not 全事實:
        return '不歸'
    結構 = {'事實們': 全事實, '問型': _表['問型']}
    因 = 模擬函(讀者, 句號, 句, 結構)
    if 因:
        return 因
    登量 = 結構.get('_登量') or '損益量'
    登物 = 結構.get('_登物') or 'dollar'
    for x in M._數們(句):
        讀者.登記(句號, x, 登量, '', 登物, '損益轉移數', '')
    return None
