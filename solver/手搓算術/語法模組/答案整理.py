# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 擋下
import 題文正規
舊路答者 = ('樹讀者', '吸附卡', '思考迴圈讀格', '英文讀解')
_舊路來源頭 = (('卡:', '吸附卡'), ('思考迴圈讀格', '思考迴圈讀格'), ('英文讀解', '英文讀解'), ('倒推卡', '吸附卡'))
_只說改過題文的來源 = ('可略句', '句法解壓', '每份句')

def 只差元和分(題: str, 甲, 乙) -> bool:
    from fractions import Fraction
    if not re.search('(?i)\\bcents?\\b', 題) or re.search('(?i)\\bdollars?\\b|\\$', 題):
        return False
    try:
        return Fraction(str(甲)) == Fraction(str(乙)) * 100
    except (ValueError, ZeroDivisionError):
        return False

def 一樣(甲, 乙) -> bool:
    try:
        return F(str(甲)) == F(str(乙))
    except (ValueError, ZeroDivisionError):
        return str(甲).strip().lower() == str(乙).strip().lower()

def 漏看時候(新: dict, 舊: dict) -> bool:
    return bool(新.get('看了時候')) and (not 新.get('補了0')) and (新.get('不看時候') is not None) and any((一樣(x, 舊['答']) for x in (新['不看時候'] if isinstance(新['不看時候'], list) else [新['不看時候']])))

def 哪條路答的(r: dict) -> str:
    if r.get('判') != '答':
        return '事實表'
    源 = str(r.get('來源') or '')
    if '樹讀者' in 源 or str(r.get('因') or '').startswith('（事實表拒'):
        return '樹讀者'
    段 = [x.strip() for x in re.split('[＋+]', 源) if x.strip() and (not x.strip().startswith(_只說改過題文的來源))]
    家 = [next((名 for 頭, 名 in _舊路來源頭 if x.startswith(頭)), None) for x in 段]
    if 段 and all(家):
        return 家[0]
    return '事實表'

def 換成問句要的單位(r: dict) -> dict:
    if r.get('判') != '答' or r.get('答者') == '事實表' or r.get('單位來源') != '問句' or (not r.get('單位')):
        return r
    表 = str(r.get('表') or '')
    m = re.search('(?m)^問 [^\\s.]+\\.(物\\d+)(?:@t\\d+)?\\s*$', 表)
    if not m:
        return r
    mm = re.search(f'(?m)^名 {m[1]} = ([a-z]+) ;', 表)
    if not mm:
        return r
    import 單位換算
    答單, 問單 = (單位換算.單位(mm[1]), 單位換算.單位(str(r['單位']).split()[-1]))
    if not 答單 or not 問單 or 答單.canon == 問單.canon:
        return r
    if any((k in 答單.dim for k in ('個數', '貨幣'))):
        return r
    倍 = 單位換算.倍(mm[1], str(r['單位']).split()[-1])
    if 倍 is None:
        return 擋下.擋(r, f"【規則守門】答出的量單位 {mm[1]} 跟問句要的 {r['單位']} 不同維度（{r.get('來源')}）")
    try:
        值 = F(str(r['答'])) * 倍
    except (ValueError, ZeroDivisionError):
        return 擋下.擋(r, f"【規則守門】答出的量單位 {mm[1]} 要換成 {r['單位']}，答案不是數")
    return dict(r, 答=str(值.numerator) if 值.denominator == 1 else str(值), 來源=f"{r.get('來源')}｜問句單位換算 {mm[1]}→{r['單位']}")

def 分鐘換回鐘面(r: dict) -> dict:
    if r.get('判') != '答':
        return r
    import 時刻帳
    答 = 時刻帳.出口答(r.get('表') or '', r.get('答'))
    return r if 答 == r.get('答') else dict(r, 答=答)

def 多個答照問句順序排(q: str, r: dict) -> dict:
    a = r.get('答')
    if r.get('判') != '答' or not isinstance(a, str) or ', ' not in a or (not isinstance(r.get('表'), str)):
        return r
    表 = r['表']
    值們 = a.split(', ')
    問們 = re.findall('(?m)^問 (.+)$', 表)
    名表 = dict(re.findall('(?m)^名 (\\S+) = ([^;]+?)\\s*;', 表))
    if len(問們) != len(值們):
        return r
    名們 = [{名表[k].strip().lower() for k in re.findall('[^\\s.@,()]+', 行) if k in 名表} for 行 in 問們]
    共 = set.intersection(*名們)
    問句們 = [s for s in 題文正規.切句(q) if s.endswith('?')]
    問句 = (問句們[-1] if 問句們 else q).lower()
    位們 = []
    for 名 in 名們:
        位 = [m.start() for n in 名 - 共 for m in re.finditer('\\b' + re.escape(n.split('的')[-1]) + '(?:s|es)?\\b', 問句)]
        位們.append(min(位) if 位 else None)
    if None in 位們 or len(set(位們)) != len(位們):
        return {'判': '拒', '答': None, '因': f'【關係讀錯】多個所求配不準問句順序：{問們}（原答 {a}）', '表': 表, '類': '關係讀錯', '來源': '雙答排序'}
    排 = [v for _, v in sorted(zip(位們, 值們))]
    return r if 排 == 值們 else dict(r, 答=', '.join(排), 因=f"{r.get('因') or ''}（多所求照問句順序排：{a} → {', '.join(排)}）")
