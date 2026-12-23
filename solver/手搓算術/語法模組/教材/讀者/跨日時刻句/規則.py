# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_星期 = _表['星期表']
_數詞 = _表['數詞表']
_詞表 = _表['詞表']
_距單 = _表['距離單位正規']
_主鍵 = ('行程', 'main')

def _詞組正則(詞們: list[str]) -> str:
    return '(?:' + '|'.join((re.escape(w).replace('\\ ', '\\s+') for w in sorted(詞們, key=len, reverse=True))) + ')'
_RE_起 = re.compile('(?i)\\b' + _詞組正則(_詞表['起點動詞']) + '\\b')
_RE_終 = re.compile('(?i)\\b' + _詞組正則(_詞表['終點動詞']) + '\\b')
_RE_歷 = re.compile('(?i)\\b' + _詞組正則(_詞表['歷時動詞']) + '\\b')
_RE_速動 = re.compile('(?i)\\b' + _詞組正則(_詞表['速率動詞']) + '\\b')
_RE_時刻 = re.compile('(?i)\\b(?P<h>\\d{1,2})(?::(?P<m>\\d{2}))?\\s*(?P<ap>a\\.?m\\.?|p\\.?m\\.?)(?!\\w)')
_RE_星期 = re.compile('(?i)\\b(?:on\\s+)?(?P<wd>' + '|'.join(_星期.keys()) + ')\\b')
_RE_幾天後 = re.compile('(?i)\\b(?:(?P<d>\\d+|' + '|'.join(_數詞.keys()) + ')\\s+days?\\s+later|the\\s+(?P<next>next|following)\\s+day)\\b')
_RE_歷時量 = re.compile('(?i)\\b(?P<dur>\\d+(?:\\.\\d+)?)\\s+(?P<u>minutes?|mins?|hours?|hrs?)\\b')
_RE_走多久 = re.compile('(?i)\\b(?:travel(?:s|ed)?|drives?|drove|flies|flew|goes|went|walks?|walked|rides?|rode) for \\d')
_RE_均速 = re.compile('(?i)(?:speed\\s+(?:of|is)\\s+|at\\s+)(?P<spd>\\d+(?:\\.\\d+)?)\\s+(?P<u>kilometers?|km|miles?|mi|meters?|m)\\s+(?:per\\s+hour|/\\s*h(?:r|our)?)')
_RE_午夜 = re.compile('(?i)\\bmidnight\\b')

def _轉24時(h: int, m: int, ap: str):
    if h < 1 or h > 12 or m < 0 or (m >= 60):
        return None
    low = ap.lower().replace('.', '')
    if low == 'am':
        return 0 if h == 12 else h
    if low == 'pm':
        return 12 if h == 12 else h + 12
    return None

def _拆子句(句: str) -> list[str]:
    parts = re.split('(?i)(?:,|;)?\\s+\\b(?:and|while)\\b\\s+(?!\\d+(?:\\.\\d+)?\\s+(?:minutes?|mins?)\\b)|\\s*;\\s*', 句.strip())
    parts = [p.strip(' .') for p in parts if p.strip(' .')]
    if len(parts) <= 1:
        return [句.strip()]
    有線索 = sum((1 for p in parts if _RE_時刻.search(p) or _RE_星期.search(p) or _RE_歷時量.search(p) or _RE_起.search(p) or _RE_終.search(p)))
    return parts if 有線索 >= 2 else [句.strip()]

def _解子句(子句: str, 狀態: dict) -> tuple[list[dict], str | None]:
    s = 子句.strip(' .')
    if not s:
        return ([], None)
    if re.fullmatch('(?i)(?:on\\s+)?(?:' + '|'.join(_星期.keys()) + ')', s):
        if 狀態.get('最近事件'):
            m_wd = _RE_星期.search(s)
            return ([{'事件': '星期補充', 'wd': _星期[m_wd.group('wd').lower()]}], None)
        return ([], None)
    if _RE_幾天後.fullmatch(s) and 狀態.get('最近事件') == '終點':
        m_dl0 = _RE_幾天後.fullmatch(s)
        if m_dl0.group('next'):
            return ([{'事件': '跨日補充', 'days_later': 1}], None)
        raw_d = m_dl0.group('d').lower()
        days_val = int(raw_d) if raw_d.isdigit() else _數詞.get(raw_d)
        if days_val is None or days_val <= 0:
            return ([], '【規則守門】跨日天數須為正整數')
        return ([{'事件': '跨日補充', 'days_later': days_val}], None)
    if _RE_午夜.search(s) and (狀態.get('有起點') or 狀態.get('有終點')):
        return ([{'事件': '午夜基準'}], None)
    m_tm = _RE_時刻.search(s)
    m_wd = _RE_星期.search(s)
    m_dl = _RE_幾天後.search(s)
    has_start = bool(_RE_起.search(s))
    has_end = bool(_RE_終.search(s))
    has_dur_v = bool(_RE_歷.search(s))
    事實們: list[dict] = []
    if m_tm and (has_start or has_end):
        h = _轉24時(int(m_tm.group('h')), int(m_tm.group('m') or 0), m_tm.group('ap'))
        if h is None:
            return ([], '【規則守門】時刻數值不合法（小時須 1–12、分鐘須 0–59）')
        m_val = int(m_tm.group('m') or 0)
        wd = _星期[m_wd.group('wd').lower()] if m_wd else None
        days_later = None
        if m_dl:
            if m_dl.group('next'):
                days_later = 1
            else:
                raw_d = m_dl.group('d').lower()
                days_later = int(raw_d) if raw_d.isdigit() else _數詞.get(raw_d)
                if days_later is None or days_later <= 0:
                    return ([], '【規則守門】跨日天數須為正整數')
        ev = '終點時刻' if has_end and (not has_start) else '起點時刻'
        item = {'事件': ev, 'h': h, 'm': m_val}
        if wd is not None:
            item['wd'] = wd
        if days_later is not None:
            item['days_later'] = days_later
        事實們.append(item)
        return (事實們, None)
    if not m_tm and m_wd and (has_start or has_end):
        ev = '終點缺時刻' if has_end and (not has_start) else '起點缺時刻'
        事實們.append({'事件': ev, 'wd': _星期[m_wd.group('wd').lower()]})
        return (事實們, None)
    if (has_dur_v or _RE_走多久.search(s)) and (狀態.get('有起點') or 狀態.get('本句有起點') or 狀態.get('有終點')):
        段們 = list(_RE_歷時量.finditer(s))
        if len(段們) >= 2 and re.search('(?i)\\b(?:longer|shorter|earlier|later|late|less|more|than|every|each|per|before|instead|usual(?:ly)?)\\b', s):
            return ([], '【規則守門】一句裡好幾段時間，有的是比較或週期，不是接著走的')
        組們, i = ([], 0)
        while i < len(段們):
            時 = 段們[i]['u'].lower().startswith('h')
            連 = 時 and i + 1 < len(段們) and 段們[i + 1]['u'].lower().startswith('m') and re.fullmatch('(?i),?\\s+(?:and\\s+)?', s[段們[i].end():段們[i + 1].start()])
            組們.append({'事件': '歷時', 'dur': F(段們[i]['dur']), 'unit': 'hour' if 時 else 'minute', **({'零': F(段們[i + 1]['dur'])} if 連 else {})})
            i += 2 if 連 else 1
        if len(組們) >= 2:
            return ([], '【規則守門】活動歷時須大於 0') if any((x['dur'] <= 0 for x in 組們)) else (事實們 + 組們, None)
        if len(段們) == 2 and 段們[0]['u'].lower().startswith('h') and 段們[1]['u'].lower().startswith('m') and re.fullmatch('(?i),?\\s+(?:and\\s+)?', s[段們[0].end():段們[1].start()]):
            事實們.append({'事件': '歷時', 'dur': F(段們[0]['dur']), 'unit': 'hour', '零': F(段們[1]['dur'])})
            return (事實們, None)
        if len(段們) == 1:
            m_du = 段們[0]
            dur = F(m_du.group('dur'))
            if dur <= 0:
                return ([], '【規則守門】活動歷時須大於 0')
            u = 'hour' if m_du.group('u').lower().startswith('h') else 'minute'
            事實們.append({'事件': '歷時', 'dur': dur, 'unit': u})
            return (事實們, None)
    if 狀態.get('有起點') or 狀態.get('有終點'):
        m_sp = _RE_均速.search(s)
        if m_sp and (_RE_速動.search(s) or re.search('(?i)\\bspeed\\b', s)):
            spd = F(m_sp.group('spd'))
            if spd <= 0:
                return ([], '【規則守門】平均速率須大於 0')
            u_dist = _距單.get(m_sp.group('u').lower(), 'kilometer')
            事實們.append({'事件': '平均速率', 'spd': spd, 'u_dist': u_dist})
            return (事實們, None)
    return ([], None)

def 讀(讀者, 句號: int, 句: str):
    import 子表
    import 教材
    import 每句出事實 as M
    模擬函 = 教材.模擬('跨日時刻')
    if 模擬函 is None:
        return '不歸：模擬教材 跨日時刻 沒上線'
    表 = 子表.取(讀者.簿)
    r_recent = 表.末('時刻', _主鍵, '最近')
    狀態 = {'有起點': bool(表.末('時刻', _主鍵, '起時')), '有終點': bool(表.末('時刻', _主鍵, '迄時')), '最近事件': r_recent['註'] if r_recent else None, '本句有起點': False}
    子句們 = _拆子句(句)
    全事實: list[dict] = []
    for sub in 子句們:
        fs, err = _解子句(sub, 狀態)
        if err:
            return err
        for f in fs:
            if f['事件'] == '起點時刻':
                狀態['有起點'] = True
                狀態['本句有起點'] = True
                狀態['最近事件'] = '起點'
            elif f['事件'] == '終點時刻':
                狀態['有終點'] = True
                狀態['最近事件'] = '終點'
            全事實.append(f)
    if not 全事實:
        return '不歸'
    收 = sum((1 + ('零' in f) for f in 全事實 if f['事件'] == '歷時'))
    if 收 and 收 != len(_RE_歷時量.findall(句)):
        return '不歸'
    結構 = {'事實們': 全事實, '問型': _表['問型']}
    因 = 模擬函(讀者, 句號, 句, 結構)
    if 因:
        return 因
    登量 = 結構.get('_登量') or '起總分'
    for x in M._數們(句):
        讀者.登記(句號, x, 登量, '', 'minute', '跨日時刻數', '')
    return None
