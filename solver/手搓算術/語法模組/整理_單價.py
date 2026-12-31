# -*- coding: utf-8 -*-
from fractions import Fraction
from 螺旋語 import 取欄
from 看表 import 指揮帳, 換空格, 源們
from 基本.查 import 動作是
_買, _賣 = (動作是('買'), 動作是('賣'))

def _動(源):
    return 源[4].split('·')[0]

def 每一次都是這個價(f, 有們, 表, 名, 看, 同名, 數得, 跟錢沒關係) -> list:
    if 看.提過[f[5]].類 != '錢' or 看.角色(f) != '每一個':
        return []
    if any((g[0] == '率' and g[1] != f[1] and (g[5] == f[5]) and (同名(名(g[4]), 名(f[4])) or 數得(名(g[4]), 名(f[4]))) for g in 表)):
        return []
    成 = [g for g in 有們 if g[0] == '移轉' and g[6] != '全部' and (_動(看.源們[g[1]]) in _買 and g[3] == '外' or (_動(看.源們[g[1]]) in _賣 and g[4] == '外'))]
    買家, 賣家 = ({g[4] for g in 成 if g[3] == '外'}, {g[3] for g in 成 if g[4] == '外'})
    別的 = [g for g in 有們 if g not in 成 and (not 跟錢沒關係(g, 看))]
    return 成 if 成 and (not 別的) and (not 買家 & 賣家) else []

def 補(行們):
    同價 = {d['代號'] for d in 取欄(行們, '歸') if d['哪種'] == '什麼價' and d['值'].lower() in {'same price', 'same unit price', 'same price each'}}
    if not 同價:
        return []
    帳 = 指揮帳(行們)
    表 = [換空格(g, 帳.填) for g in 帳.事實]
    源 = 源們(行們)
    出 = []
    已有 = set(源)
    for 次 in 表:
        if 次[0] != '移轉' or 次[1] not in 同價 or 次[3] != '外' or (次[4] not in 帳.提過):
            continue
        物 = 次[5]
        if _動(源[次[1]]) not in _買 or not str(次[6]).isdigit() or (not int(次[6])):
            continue
        筆 = [g for g in 表 if g[0] == '移轉' and g[5] == 物 and (_動(源[g[1]]) in _買)]
        價 = [g for g in 表 if g[0] == '率' and g[4] == 物 and (g[5] in 帳.提過) and (帳.提過[g[5]].類 == '錢')]
        if len(筆) != 2 or 筆[1] != 次 or len(價) != 1:
            continue
        首, 總 = (筆[0], 價[0])
        if 首[3:5] != 次[3:5] or 源[總[1]][3] != 源[首[1]][3] or 源[總[1]][4] != '合起來':
            continue
        if not str(首[6]).isdigit() or not int(首[6]) or (not str(總[3]).replace('.', '', 1).isdigit()):
            continue
        if not str(總[6]).startswith('k') or any((g[0] == '移轉' and g[5] == 總[5] for g in 表)):
            continue
        每 = Fraction(str(總[3])) / int(首[6])
        號 = 次[1] + '單價'
        if 號 in 已有:
            continue
        出.extend([f'(率 {號} {次[2]} {每 * int(次[6])} {物} {總[5]} {每})', f'(源 {號} 整理單價 {源[次[1]][3]} 每一個 _ (文 依@0 "{首[1]} {總[1]} {次[1]}"))'])
    return 出
