# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
名 = '架子_大小'
_樣 = {'long', 'wide', 'deep', 'high', 'tall', 'thick'}
_冠詞 = {'a', 'an', 'the', 'his', 'her', 'their'}
_換新 = {'a', 'an', 'one'}

def _複(單: str) -> str:
    if 單 in ('feet', 'inches') or (單.endswith('s') and _哪類(單[:-1]) not in ('', '個')):
        return 單
    return {'foot': 'feet'}.get(單, 單 + ('es' if 單.endswith(('s', 'x', 'ch', 'sh')) else 's'))

def _哪類(單: str) -> str:
    import 文法部件
    import 換成問的單位
    單 = {'feet': 'foot', 'inches': 'inch'}.get(單, 單)
    型 = 文法部件.型別(單)
    if any((換成問的單位.倍(單, x) for x in ('inch', 'meter'))):
        return '長'
    if '錢' in 型 and 單 in ('dollar', 'cent'):
        return '錢'
    if any((換成問的單位.倍(單, x) for x in ('ounce', 'gram'))):
        return '重'
    if any((換成問的單位.倍(單, x) for x in ('cup', 'liter'))):
        return '裝'
    if '時間' in 型:
        return '久'
    return '個' if '度量' not in 型 and 單.isalpha() else ''

def _說多大(誰: str, 數: str, 單: str, 容器: bool, 樣: str='long') -> str:
    類 = _哪類(單)
    單 = _複(單) if 數 != '1' else 單
    if 類 == '重' and 容器 and 單.startswith('ounce'):
        類 = '裝'
    return {'長': f'{誰} is {數} {單} {樣}.', '重': f'{誰} weighs {數} {單}.', '裝': f'{誰} holds {數} {單}.', '久': f'{誰} is {數} {單} long.', '錢': f'{誰} costs {數} {單}.', '個': f'{誰} has {數} {單}.'}.get(類, '')

class _句:

    def __init__(self, 句: str, 底: list):
        self.句 = 句
        有位 = lambda 種: [d for d in 語.取欄(底, 種) if str(d['位']).isdigit()]
        self.詞 = {d['號']: d for d in 有位('詞')}
        self.數 = 有位('數')
        self.角 = 語.取欄(底, '角')
        self.動 = 有位('動')
        self.修 = 有位('修')
        self.冠 = {d['號']: (d['憑'], int(d['位'])) for d in 語.取欄(底, '提到') if d['憑'] and d['位'].isdigit()}
        self.在 = {}
        for d in [*self.動, *self.修, *語.取欄(底, '字'), *self.詞.values()]:
            字 = d.get('原字') or d.get('修') or ''
            if str(d.get('位', '')).isdigit() and 句[int(d['位']):].startswith(字):
                self.在[int(d['位'])] = 字
        被動 = {d['號'] for d in self.角 if d['寫的'] == '被動'}
        self.真的 = not any((d['情形'] in ('沒做', '不能') or (d['情形'] == '不知道' and d['號'] not in 被動) for d in self.動))

    def 迄(self, d) -> int:
        return int(d['位']) + len(d['原字'])

    def 全名(self, 號: str):
        詞 = self.詞.get(號)
        冠 = self.冠.get(號)
        if not 詞 or not 冠 or 詞['單複'] == '多' or (詞['型別'] == '人') or (冠[1] >= int(詞['位'])):
            return None
        return (冠[0], 冠[1], self.迄(詞), self.句[冠[1] + len(冠[0]) + 1:self.迄(詞)])

    def 量們(self) -> list:
        出 = []
        for n in sorted((n for n in self.數 if n['怎麼跟'] == '幾個' and self.詞.get(n['跟'], {}).get('型別') == '度量' and (n['值'] != '1')), key=lambda n: int(n['位'])):
            單 = self.詞[n['跟']]
            起, 迄 = (int(n['位']), self.迄(單))
            if _哪類(單['原形']) != '長' or self.句[起 + len(n['原字']):int(單['位'])] != ' ':
                continue
            樣 = self.在.get(迄 + 1, '')
            迄 = 迄 + 1 + len(樣) if 樣 in _樣 else 迄
            for 前 in sorted(self.數, key=lambda x: -int(x['位'])):
                if self.句[self.迄(前):起] == ' by ' and 前['怎麼跟'] == '省略':
                    起 = int(前['位'])
            if 出 and self.句[出[-1][1]:起] in (' and ', ', ', ', and ', ' by '):
                出[-1] = (出[-1][0], 迄, 單['原形'], 樣 in _樣 and 出[-1][3], 出[-1][4] + 1)
            else:
                出.append((起, 迄, 單['原形'], 樣 in _樣, 1 if 起 == int(n['位']) else 2))
        return 出

def _起頭(冠: str, 名字: str) -> str:
    新 = 冠.lower() in _換新
    return f"{('An' if 新 and 名字[0] in 'aeiou' else 'A' if 新 else 冠[0].upper() + 冠[1:])} {名字}"

def _再提(冠: str, 名字: str, 句首: bool) -> str:
    指 = 'the' if 冠.lower() in _換新 else 冠
    return f'{(指[0].upper() + 指[1:] if 句首 else 指)} {名字}'

def _長乘寬(看: _句) -> list:
    for 後 in 看.數:
        for 前 in 看.數:
            隔 = 看.句[看.迄(前):int(後['位'])].replace('-', ' ').split() if int(前['位']) < int(後['位']) else []
            if not 隔 or 隔[-1] != 'by' or len(隔) > 2 or (not all((d['原字'].replace('.', '').isdigit() for d in (前, 後)))):
                continue
            單 = 看.句[看.迄(後) + 1:].split(' ')[0]
            冠 = 看.句[:int(前['位'])].split(' ')[-2:-1]
            if not 冠 or 冠[0].lower() not in _冠詞 or _哪類(單) != '長' or (len(隔) == 2 and _複(隔[0]) != _複(單)):
                continue
            起, 頭 = (看.迄(後) + len(單) + 2, int(前['位']) - 1 - len(冠[0]))
            物 = min((d for d in 看.詞.values() if int(d['位']) >= 起 and d['單複'] == '單'), key=lambda d: int(d['位']), default=None)
            if not 物 or 看.句[起:int(物['位'])].count(' ') > 2 or (not 看.句[起:int(物['位'])].replace(' ', 'a').isalpha() and int(物['位']) != 起) or (物['型別'] in ('人', '度量')):
                return []
            名字 = 看.句[起:看.迄(物)]
            return [f"{_起頭(冠[0], 名字)} is {前['原字']} {_複(單)} by {後['原字']} {_複(單)}.", 看.句[:頭] + _再提(冠[0], 名字, not 頭) + 看.句[看.迄(物):]]
    return []

def _前面(看: _句) -> list:
    們 = sorted((n for n in 看.數 if n['怎麼跟'] == '修' and n['跟'] in 看.詞), key=lambda n: -int(n['位']))
    說們, 句 = ([], 看.句)
    for n in 們:
        名 = 看.全名(n['跟'])
        單位 = 看.在.get(看.迄(n) + 1, '')
        if not 名 or not 單位 or (not 名[1] < int(n['位']) < 名[2]):
            return []
        冠, 起, 迄, _ = 名
        後 = 看.迄(n) + 1 + len(單位) + 1
        樣 = 看.在.get(後, '')
        後 = 後 + len(樣) + 1 if 樣 in _樣 else 後
        名字 = 看.句[起 + len(冠) + 1:int(n['位'])] + 看.句[後:迄]
        說 = _說多大(_起頭(冠, 名字), n['原字'], 單位, 看.詞[n['跟']]['型別'] == '容器', 樣 if 樣 in _樣 else 'long') if n['原字'].replace('.', '').replace('/', '').isdigit() else ''
        if not 說:
            return []
        if any((x.split(' ', 1)[1].startswith(名字 + ' ') for x in 說們)):
            return []
        if len(們) == 1 and 冠.lower() in _換新 and __import__('re').fullmatch('(?: of [a-z]+(?: [a-z]+)?)?\\.', 看.句[迄:]) and (len(看.動) == 1) and (看.動[0]['原形'] == 'have') and (看.詞[n['跟']]['型別'] == '容器'):
            return [句[:起] + _起頭(冠, 名字).lower()[:2].strip() + ' ' + 名字 + 看.句[迄:], 'The ' + 說.split(' ', 1)[1]]
        說們, 句 = ([說, *說們], 句[:起] + _再提(冠, 名字, not 起) + 句[迄:])
    return [*說們, 句] if 說們 else []

def _後面(看: _句) -> list:
    for 起, 迄, _, 有樣, 幾段 in 看.量們():
        for 號, 詞 in 看.詞.items():
            隔 = 看.句[看.迄(詞):起]
            邊 = 隔.removeprefix(' whose ').removeprefix(' with ').split(' ')[0] if 隔.startswith((' whose ', ' with ')) else ''
            if 邊 in ('edges', 'sides') and 隔.endswith((' are ', ' of ', ' measuring ')) and (幾段 == 1) and (隔.count(' ') == 4):
                說 = 'has sides of'
            elif 隔 in (' ', ' measuring ', ' that is ', ' which is ') and (有樣 or 幾段 > 1):
                說 = 'is'
            elif 隔 in (' originally ', ' initially ', ' that was originally ', ' that is originally ') and 有樣:
                說 = 'was'
            else:
                continue
            if not (名 := 看.全名(號)):
                continue
            冠, 頭, _, 名字 = 名
            大 = 看.句[起:迄].removesuffix(' long') if 說 == 'has sides of' else 看.句[起:迄]
            餘 = 看.句[迄:].removeprefix(',')
            return [f'{_起頭(冠, 名字)} {說} {大}.', 看.句[:頭] + _再提(冠, 名字, not 頭) + 餘] if 餘 != '.' or 頭 else []
    return []

def _動作後面(看: _句) -> list:
    from 移轉字 import 得失
    量們 = 看.量們()
    if len(看.動) != 1 or len(量們) != 1:
        return []
    動, (起, 迄, _, 有樣, 段) = (看.動[0], 量們[0])
    if 段 != 1 or not 有樣 or 看.句[迄:] != '.' or (看.句[看.迄(動):起] != ' ') or (動['原形'] in ('be', 'have')) or 得失(動['原形']) or (動['原形'] in {'grow', 'rise', 'sink', 'fall', 'drop'}):
        return []
    誰 = 看.句[:int(動['位']) - 1]
    誰 = 誰 if ' ' in 誰 else 'The ' + 誰.lower()
    return [f"{誰} {('was' if 動['時態'] == '過去' else 'is')} {看.句[起:迄]}."]

def _繞一圈(看: _句) -> list:
    if (圍 := [d['誰'] for d in 看.角 if d['角色'] == '處' and d['依據'] == 'around']):
        量 = [n for n in 看.數 if n['怎麼跟'] == '幾個' and {'主', '內'} <= {d['角色'] for d in 看.角 if n['跟'] in (d['誰'], d['號'])}]
        名 = 看.全名(圍[0])
        if len(量) == 1 and 名 and (看.句[名[2]:] == '.') and (_哪類(看.詞[量[0]['跟']]['原形']) == '長') and (not int(量[0]['位'])):
            return [f"The perimeter of {_再提(名[0], 名[3], False)} is {量[0]['值']} {看.詞[量[0]['跟']]['原字']}."]
    if len(看.詞) == 1 and 看.真的 and ([d['原形'] for d in 看.動][-1:] == ['fence']) and (not [n for n in 看.數 if n['原字'].lower() not in _換新]):
        名 = 看.全名(next(iter(看.詞)))
        if 名 and (not 名[1]) and any((d['角色'] == '主' and d['寫的'] == '被動' for d in 看.角)):
            return [f'A fence goes around {名[0].lower()} {名[3]}.']
    return []

def 不影響(餘: str, 物們: set) -> bool:
    import 接基本行
    import 事實_尺寸
    from 移轉字 import 得失
    底 = 接基本行.基本行(餘)
    看 = _句(餘, 底)
    動們 = [d['原形'] for d in 看.動]
    量過 = {號 for 號, d in 看.詞.items() if d['原字'] in 物們}
    在那裡 = 量過 and 量過 <= {d['誰'] for d in 看.角 if d['角色'] == '處'}
    直接 = {d['誰'] for d in 看.角 if d['號'].startswith('動') and d['角色'] in ('主', '受', '處')}
    if not 動們 or not 看.真的 or (not 量過 <= 直接) or [n for n in 看.數 if n['原字'].lower() not in {*_換新, 'the'}] or {'be', 'have', 'become', 'remain', 'stay'} & {*動們}:
        return False
    return not any((得失(v) == '失' or (not 在那裡 and (得失(v) or 事實_尺寸.會改大小(v))) for v in 動們)) and (not {'half', 'all', 'some', 'rest'} & {*看.在.values()})

def 長乘寬(句: str, 底: list) -> list:
    return _長乘寬(_句(句, 底))

def 拆(句: str, 底: list) -> list:
    if 句.endswith('?'):
        return []
    看 = _句(句, 底)
    出 = _繞一圈(看) or (看.真的 and (_長乘寬(看) or _動作後面(看) or _前面(看) or _後面(看))) or []
    物們 = {字 for x in 出[:-1] for 字 in x.split(' ')}
    return 出[:-1] if len(出) > 1 and 不影響(出[-1], 物們) else 出
