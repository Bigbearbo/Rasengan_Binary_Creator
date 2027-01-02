# -*- coding: utf-8 -*-
from fractions import Fraction
import 螺旋語 as 語
from 基本.查 import 用處的字
from 看表 import 指揮帳, 換空格, 源們
交接版 = 1

def _原形(字: str) -> str:
    import 詞形
    return 詞形.動詞原形(字.lower())

def _時間(字: str) -> str:
    import 單位換算
    u = 單位換算.單位(字.lower())
    return 字.lower().rstrip('s') if u and u.dim == 單位換算.單位('hour').dim else ''

def _是錢(字: str, 帳) -> bool:
    return 字 == '$' or 字.lower() in 用處的字('錢的單位') or (字 in 帳.提過 and 帳.提過[字].類 == '錢')
是錢 = _是錢

def _數(值):
    try:
        return Fraction(str(值))
    except ValueError:
        return None

def _表(行們: list) -> tuple:
    帳 = 指揮帳(行們)
    return (帳, [換空格(f, 帳.填) for f in 帳.事實])

def _工錢率(帳, 表: list) -> list:
    return [f for f in 表 if f[0] == '做率' and len(f) == 8 and (f[3] in 帳.提過) and (_原形(f[4]) in 用處的字('做工拿到錢的動作')) and _是錢(f[5], 帳) and _時間(f[6]) and (_數(f[7]) is not None)]

def 補(行們: list, 回=None) -> list:
    from 時間速度讀者 import 是在做工
    if not any((x.startswith('(做量 ') for x in 行們)) or not any((x.startswith('(移轉 ') for x in 行們)):
        return []
    帳, 表 = _表(行們)
    源, 說過 = (源們(行們), {f[3] for f in 表 if f[0] == '做率'})
    出 = []
    for 誰 in dict.fromkeys((f[3] for f in 表 if f[0] == '做量')):
        工 = [f for f in 表 if f[0] in ('做量', '做率', '做') and f[3] == 誰]
        拿 = [f for f in 表 if f[0] == '移轉' and 誰 in f[3:5] and _是錢(f[5], 帳)]
        if 誰 in 說過 or len(工) != 1 or len(拿) != 1 or (工[0][0] != '做量') or (not 是在做工([_原形(工[0][4])])) or (not (單 := _時間(工[0][5]))):
            continue
        動, 久, 錢 = (源[拿[0][1]][4].split('·')[0], _數(工[0][6]), _數(拿[0][6]))
        if 拿[0][3:5] != ['外', 誰] or _原形(動) not in 用處的字('做工拿到錢的動作') or (not 久) or (久 < 0) or (錢 is None):
            continue
        號 = f'{拿[0][1]}工錢'
        出 += [f'(做率 {號} {拿[0][2]} {誰} {動} dollars {單} {錢 / 久})', f'(源 {號} 整理_工錢 {源[拿[0][1]][3]} 做 _ (文 依@0 "{工[0][1]} {拿[0][1]}"))', 語.行('衍生', 號, f'{工[0][1]} {拿[0][1]}', '錢除以時間', '整理_工錢')]
    return 出

def _問哪段時間(行們: list) -> str:
    from 基本.換寫 import 每什麼
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    問的 = [d for d in 語.取欄(行們, '數') if d['值'] == 'x']
    if len(問的) != 1:
        return ''
    動 = {d['號']: d['原形'] for d in 語.取欄(行們, '動')}
    for r in 語.取欄(行們, '角'):
        if r['角色'] == '每' and 動.get(r['號']) in 用處的字('做工拿到錢的動作') and (r['誰'] in 詞) and (問的[0]['原字'].lower() == 'how much'):
            return _時間(詞[r['誰']]['原字'])
    物 = 詞.get(問的[0]['跟'], {})
    修 = [每什麼(d['修']) for d in 語.取欄(行們, '修') if d['號'] == 問的[0]['跟']]
    return next((x for x in 修 if x), '') if 物.get('原形') in 用處的字('工錢的名字') else ''

def 讀(問的: list, 行們: list, 回=None) -> list:
    if not (單 := _問哪段時間(問的)):
        return []
    帳, 表 = _表(行們)
    率們 = [f for f in _工錢率(帳, 表) if _時間(f[6]) == 單]
    名 = {d['原字'].lower() for d in 語.取欄(問的, '詞') if d['型別'] == '人'}
    率們 = [f for f in 率們 if 帳.提過[f[3]].字.lower() in 名] if 名 else 率們
    if len(率們) != 1:
        return []
    return [語.行('問格', 率們[0][1], '值', '整理_工錢')]
