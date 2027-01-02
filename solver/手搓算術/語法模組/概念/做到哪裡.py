# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
_答什麼 = ('yes', 'no')

def 後面的(料, 動: str):
    v = 料.動[動]
    if v.get('時態') == '現在' and v['原字'].lower() == v['原形']:
        return None
    尾 = int(v['位']) + len(v['原字'])
    到 = [r for r in 料.角 if r['號'] == 動 and (r['角色'] == '到' or (r['角色'] == '為' and r['依據'] == 'for'))]
    if len(到) == 1 and 到[0]['誰'] in 料.詞 and (料.詞[到[0]['誰']]['型別'] not in ('時間', '度量', '錢')) and (not any((n['跟'] == 到[0]['誰'] and n['怎麼跟'] == '幾個' and (n['值'] not in ('1', 'a', 'an')) for n in 料.數))):
        return (料.起迄(到[0]['誰'])[1], ('到', '為'))
    if 到:
        return None
    沒 = [d['號'] for d in 語.取欄(料.行, '沒讀')]
    for x in 沒:
        if x in 料.詞 and 料.句[尾:料.起迄(x)[0]].strip() == 'for' and (料.詞[x]['型別'] not in ('時間', '度量', '錢')):
            return (料.起迄(x)[1], ())
    from 文法部件 import 型別
    餘 = 料.句[尾:].strip(' .?')
    if 餘.isalpha() and (餘 in _答什麼 or '地方' in 型別(餘)):
        return (尾 + 1 + len(餘), ())
    return None

def 又來的(料, 號: str):
    if any((n['跟'] == 號 and n['值'] == 'x' for n in 料.數)) and any((d['號'] == 號 and d['憑'] == 'more' for d in 語.取欄(料.行, '提到'))):
        from .行成事實_共用 import 不懂
        raise 不懂('more')
    from 讀者寫行 import 名字
    return next((名字(int(d['位']), d['憑']) for d in 語.取欄(料.行, '提到') if d['號'] == 號 and d['怎麼'] == '另外' and (d['憑'] == 'more')), None)

def 做了就在那裡(句: str, 帳) -> list:
    import 字義
    import 接基本行
    from 分開說 import 段
    from 基本 import 查
    if 接基本行.中文題(句) or 句.rstrip().endswith('?'):
        return []
    料 = 查.查行(list(接基本行.基本行(句)))
    if len(料.動們) != 1 or 料.動們[0]['情形'] != '發生' or 料.類.get(料.動們[0]['號']) != '做':
        return []
    動 = 料.動們[0]
    主, 處 = (料.誰(動['號'], '主'), 料.誰(動['號'], '處'))
    數 = [n for n in 料.全部('數') if n['怎麼跟'] == '幾個' and n['跟'] in 主]
    if len(主) != 1 or len(處) != 1 or len(數) != 1 or (not 數[0]['值'].isdigit()) or (數[0]['值'] == '1') or (len(料.全部('數')) > 2):
        return []
    誰, 地 = (料.卡.get(主[0], {}), 料.卡.get(處[0], {}))
    r = next((r for r in 料.全部('角') if r['號'] == 動['號'] and r['角色'] == '處'))
    if 誰.get('型別') not in ('人', '動物') or 地.get('型別') in (None, '時間', '度量', '錢', '人') or any((r['角色'] not in ('主', '處') for r in 料.全部('角') if r['號'] == 動['號'])) or 語.取欄(料.行們, '沒讀'):
        return []
    if 地['原形'].lower() in __import__('載入').表('概念/每一個裡面.json')['人排成的']:
        return []
    if 字義.進出方向(動['原形']):
        return []
    from 詞形 import 單
    數過 = any((單(帳.提過[h].字.lower().split()[-1]) == 單(誰['原形'].lower()) for f in 帳.事實 for h in map(str, f[3:6]) if h in 帳.提過))
    末 = 帳.事實[-1] if 帳.事實 else ()
    if 末 and 末[0] in ('量', '移轉') and (str(末[-1]) == 數[0]['值']) and (str(末[5 if 末[0] == '移轉' else 4]) in 帳.提過) and (單(帳.提過[str(末[5 if 末[0] == '移轉' else 4])].字.lower().split()[-1]) == 單(誰['原形'].lower())):
        return []
    import 詞形
    是他 = lambda w: 單(str(w).lower().split('·')[-1].split()[-1]) == 單(誰['原形'].lower())
    同樣做 = [f for f in 帳.事實 if f[0] == '做量' and f[3] == '外' and 是他(f[5]) and ((詞形.動詞原形(str(f[4]).lower()) or str(f[4]).lower()) == 動['原形'])]
    有的 = [f for f in 帳.事實 if f[0] in ('量', '移轉') and any((h in 帳.提過 and 是他(帳.提過[h].字) for h in map(str, f[3:6])))]
    if 同樣做 and len(同樣做) == len(有的) and (not any((單(x.字.lower().split()[-1]) == 單(地['原形'].lower()) for x in 帳.提過.values()))):
        數過 = False
    if 數過 and (not any((d['號'] == 主[0] and d['憑'] == 'more' for d in 料.全部('提到')))):
        return []
    前, 後 = (int(動['位']), int(動['位']) + len(動['原字']))
    if int(數[0]['位']) or not 句[後:].startswith(f" {r['依據']} ") or (not 句.rstrip().endswith(f"{地['原字']}.")):
        return []
    return [(段([('There were ', None), (句[:前].strip(), 0), (句[後:], 後)]), []), (句, [])]

def 同一件事(事們: list, 要: list, 看) -> tuple:
    if not 要 or (str(要[-1]) != 'x' and 要[0] != '份') or 要[0] not in ('做量', '移轉', '份') or 看.同問 or 看.哪天(要):
        return (事們, 要)
    if 要[0] == '做量' and 要[3] == '外' and ((原來 := 看.原形(str(要[4]).split('·')[0].lower())) in ('come', 'go')):
        if '·' not in str(要[4]) and any((f[0] == '做量' and f[3] == '外' and (f[5] == 要[5]) and (看.原形(str(f[4]).split('·')[0].lower()) in {'come', 'go'} - {原來}) for f in 事們)):
            from 事實種類 import 分不清
            raise 分不清('有的寫來、有的寫去，問的算不算都在裡面，沒說')
    寫的 = {格 for 格, _, _ in 看.文們(要)}
    if 要[0] == '做量':
        if 要[3] != '外' or '·' in str(要[4]):
            return (事們, 要)
        動, 誰 = (要[4], str(要[5]))
    elif 要[0] == '移轉':
        if {'去', '來', '主'} & 寫的:
            return (事們, 要)
        動, 誰 = (看.動詞(要), 看.叫(要[5]))
    else:
        if str(要[6]) != 'x' or len(要) > 7:
            return (事們, 要)
        動, 誰 = (str(要[5]).strip('"'), 看.叫(要[4]))
    from 詞形 import 單
    原, 誰 = (看.原形(str(動).lower()), 單(誰.lower()))
    做 = [f for f in 事們 if f[0] == '做量' and f[3] == '外' and (看.原形(str(f[4]).split('·')[0].lower()) == 原) and (單(str(f[5]).lower()) == 誰) and str(f[6]).isdigit()]
    搬 = [f for f in 事們 if f[0] == '移轉' and str(f[6]).isdigit() and (看.原形(str(看.動詞(f))) == 原) and (單(看.叫(f[5]).lower()) == 誰)]
    if not 做 or (要[0] == '做量' and (not 搬)) or len(做) + len(搬) < 2:
        return (事們, 要)
    名 = 做[0][5]
    換 = {f[1]: ['做量', f[1], f[2], '外', f'{原}·{f[1]}', 名, f[6]] for f in 搬}
    for f in 搬:
        看.抄來源(f, 換[f[1]], '做')
    新 = ['做量', *要[1:3], '外', 原, 名, 'x']
    看.抄來源(要, 新, '做')
    return ([換.get(f[1], f) if f in 搬 else f for f in 事們], 新)
