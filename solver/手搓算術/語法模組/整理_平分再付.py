# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 螺旋語 as 語
from 基本.查 import 動作是, 數是, 用處的字
from 看表 import 事實們, 指揮帳, 換空格, 源們, 看來源
我 = '整理_平分再付'
_數 = re.compile('\\d+(?:\\.\\d+|/\\d+)?')

def _句(g: list) -> int:
    return int(g[1][1:].split('.')[0])

def _均分的字() -> set:
    import 載入
    return {*載入.表('概念/每一個裡面.json')['均分']}

def _叫(帳, 號: str) -> str:
    import 詞形
    return 詞形.單(帳.提過[號].字.lower().split()[-1])

def 補(行們: list) -> list:
    if any((x.startswith('(收支 ') for x in 行們)):
        return []
    帳, 源 = (指揮帳(行們), 源們(行們))
    表, 看 = ([換空格(g, 帳.填) for g in 帳.事實], 看來源(帳, 源))
    型 = lambda o: 帳.提過[o].類 if o in 帳.提過 else ''

    def 平分的(g) -> tuple | None:
        群, 錢, 多少 = (g[4], g[5], g[3]) if g[0] == '率' and any((格 == '依' and w.lower() in _均分的字() for 格, _, w in 看.文們(g))) else (g[3], g[5], g[6]) if g[0] == '移轉' and g[4] == '外' and (['性質', '均分'] in g) else ('', '', '')
        return (群, 錢, 多少) if 型(群) == '人' and 型(錢) == '錢' and _數.fullmatch(str(多少)) else None
    帳單 = [g for g in 表 if 平分的(g)]
    if len(帳單) != 1:
        return []
    單 = 帳單[0]
    群, 錢, 全 = 平分的(單)
    幾 = [g for g in 表 if g[0] == '量' and g[4] == 群]
    另 = [g for g in 表 if g != 單 and (g[0] == '附加' and 型(g[3]) == '人' and (g[5] in ('差', '多成')) or (g[0] == '移轉' and g[4] == '外' and (型(g[3]) == '人') and (型(g[5]) == '錢') and (看.動詞(g) in 動作是('付錢'))))]
    別的 = [g for g in 表 if g not in (單, *幾, *另)]
    if len(幾) != 1 or len(另) != 1 or 別的 or (not re.fullmatch('[1-9]\\d*', str(幾[0][5]))) or (not _數.fullmatch(str(另[0][6]))):
        return []
    多, 全, 人數 = (另[0], F(全), int(幾[0][5]))
    誰 = 多[3]
    同句的人 = {x.號 for k, 們 in 帳.提到們 if k == _句(多) for x in 們 if x.類 == '人'} - {誰, 群}
    明講 = _叫(帳, 誰) == _叫(帳, 群)
    if 同句的人 and (not 明講):
        return []
    份, 加 = (全 / 人數, F(多[6]) * (全 if 多[5] == '多成' else 1))
    出, 號 = ([] if 明講 else [語.行('歸', 誰, '猜的', '那群裡的一個', 帳.提過[群].字, 我)], 多[1])
    for 尾, 人, 哪種, 值, 憑 in (('分', 誰, '分到', 份, [單[1], 幾[0][1]]), ('另', 誰, '另付', 加, [號, *([單[1]] if 多[5] == '多成' else [])]), ('共', 誰, '共付', 份 + 加, [號 + '分', 號 + '另']), ('每', 群, '分到', 份, [單[1], 幾[0][1]]), ('群', 群, '共付', 全 + 加, [單[1], 號 + '另'])):
        出 += [f'(收支 {號}{尾} {多[2]} {人} {哪種} 無 {錢} {值})', f'''(源 {號}{尾} {我} 句{_句(多)} {哪種} _ (文 依@0 "{' '.join(憑)}"))''']
    return 出

def 讀(問的基本行: list, 行們: list) -> list:
    import 詞形
    收 = {(f[3], f[4]): f for f in 事實們(行們) if f[0] == '收支'}
    誰 = next((人 for 人, 種 in 收 if 種 == '另付'), None)
    取 = lambda 種: 語.取欄(問的基本行, 種)
    動 = 取('動')
    if 誰 is None or len(動) != 1 or 動[0]['原形'].lower() not in 動作是('付錢') or (sum((d['值'] == 'x' for d in 取('數'))) != 1):
        return []
    帳 = 指揮帳(行們)
    群 = next((人 for 人, 種 in 收 if 種 == '共付' and 人 != 誰))
    詞, 代 = ({d['號']: d for d in 取(k)} for k in ('詞', '代'))
    主 = [d['誰'] for d in 取('角') if d['角色'] == '主']
    帶的 = {'the', *用處的字('指前面那個'), *用處的字('每一個'), *用處的字('其餘')}
    看懂 = {d['誰'] for d in 取('角') if d['角色'] in ('受', '共')}
    if len(主) != 1 or {*詞, *代} - {*主} or any((d['號'] not in 看懂 and d['原字'].lower() not in 帶的 for d in 取('字'))):
        return []
    主, 種 = (主[0], '共付')
    別的數 = [d for d in 取('數') if d['值'] != 'x']
    if 別的數:
        if len(別的數) != 1 or not 數是(別的數[0], '每一個') or 別的數[0]['跟'] != 主:
            return []
        種 = '分到'
    叫 = lambda d: 詞形.單(d['原形'].lower())
    if 主 in 代:
        問 = 群 if '多' in 代[主]['線索'] else 誰
    elif 詞[主]['單複'] == '多' or 種 == '分到':
        問 = 群 if 叫(詞[主]) == _叫(帳, 群) else None
    else:
        問 = 誰 if 叫(詞[主]) in (_叫(帳, 誰), 'person') else None
    if 問 is None:
        return []
    n = max((_句(f) for f in 事實們(行們)), default=0) + 1
    return [f'(收支 S{n}.1 t{帳.t + 1} {問} {種} 無 {收[問, 種][6]} x)', f'(源 S{n}.1 {我} 句{n} 問 _)']
