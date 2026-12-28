# -*- coding: utf-8 -*-
from 補省略 import 段

def 照句(句: str) -> list:
    import 基本
    import 螺旋語 as 語
    行 = 基本.讀(句)
    字 = {d['號']: d for 種 in ('字', '詞', '代') for d in 語.取欄(行, 種)}
    角 = {(d['號'], d['角色']): d['誰'] for d in 語.取欄(行, '角')}
    動們 = 語.取欄(行, '動')
    動 = next((d for d in 動們 if 字.get(角.get((d['號'], '樣')), {}).get('原形', '').lower() == 'short'), None)
    主, 錢 = (字.get(角.get((動['號'], k))) for k in ('主', '量')) if 動 else (None, None)
    數 = [d for d in 語.取欄(行, '數') if 錢 and d['跟'] == 錢['號']]
    if not 主 or not 錢 or 錢.get('型別') != '錢' or (len(數) != 1) or (not 數[0]['值'].replace('.', '', 1).isdigit()):
        return []
    夠了 = _夠了要買的(行, 字, 角, int(動['位']), {主['號'], 錢['號']})
    if 夠了 is None:
        return []
    要 = 'need ' if 主.get('單複') == '多' or {'多', '聽的人', '說的人'} & {*主.get('線索', '').split()} else 'needs '
    新 = [(句[:int(動['位'])], 0), (要, int(動['位'])), (數[0]['值'], int(數[0]['位'])), (' more dollars', None)]
    買 = [(' to buy ', None), (句[夠了:].rstrip('. '), 夠了)] if 夠了 else []
    return [(段([*新, *買, ('.', None)]), [])]

def _夠了要買的(行, 字, 角, 位: int, 說過: set):
    import 螺旋語 as 語
    類 = {d['號']: d['類'] for d in 語.取欄(行, '類')}
    後的 = [d for d in 語.取欄(行, '動') if int(d['位']) > 位 and (類.get(d['號']) in ('用錢換進來', '拿到') or d['原形'] == 'afford')]
    物 = [角.get((d['號'], '受')) for d in 後的] or [角.get((d['號'], '內')) for d in 語.取欄(行, '詞') if d['原形'] in ('price', 'cost') and int(d['位']) > 位]
    if not 物:
        return None if any((d['號'] not in 說過 for 種 in ('詞', '代') for d in 語.取欄(行, 種) if int(d['位']) > 位)) else 0
    if len(物) != 1 or 物[0] not in 字:
        return None
    頭 = [int(d['位']) for d in 語.取欄(行, '數') if d['跟'] == 物[0]] + [int(d['位']) for d in 語.取欄(行, '修') if d['號'] == 物[0]] + [int(d['位']) for d in 語.取欄(行, '提到') if d['號'] == 物[0]]
    return min([int(字[物[0]]['位']), *頭])
if __name__ == '__main__':
    for x in ('He is 8 dollars short of buying a toy.', 'He is short by 8 dollars.', 'Tom was $8 short of the price of a toy.', 'She is 15 dollars short of affording a coat.', 'He is short.', 'He is 8 cards short of a full set.', 'The board is 3 inches short.', 'He is 8 dollars short of his goal.', 'He is still 8 dollars short of buying 2 red toys.', 'He is 8 dollars short.', 'The twins are 5 dollars short of getting the new game.'):
        print(x, '→', *(y for y, _ in 照句(x)))
