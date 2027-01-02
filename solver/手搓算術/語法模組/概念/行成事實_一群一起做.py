# -*- coding: utf-8 -*-
from __future__ import annotations
import 接基本行
import 看表
import 螺旋語 as 語
from 基本 import 查
_能做 = ('發生', '能', '必須', '還沒', '不知道')

def _名(寫, d):
    return 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))

def _幾個(料, 號):
    們 = [n for n in 料.數 if n['跟'] == 號 and n['怎麼跟'] == '幾個']
    return 們[0] if len(們) == 1 else None

def _誰做什麼(料):
    時們 = [x for x, d in 料.詞.items() if d['型別'] == '時間' and _幾個(料, x)]
    if len(時們) != 1 or len(料.動) > 2 or any((v['情形'] not in _能做 for v in 料.動.values())):
        return None
    時 = 時們[0]
    花 = [k for k in 料.動 if 時 in (*料.誰(k, '受'), *料.誰(k, '久')) and ('花時間的動作' in 查.字的用處(料.動[k]['原形']) or 料.動[k]['原形'] in ('need', 'require'))]
    別 = [k for k in 料.動 if k not in 花]
    if len(花) == 1 and len(別) == 1:
        帶頭 = [x for x in 料.誰(花[0], '主') if x not in 料.代 or 料.代[x]['原字'].lower() != 'it']
        誰們 = 帶頭 or 料.誰(花[0], '到') or [x for x in 料.誰(花[0], '受') if x != 時]
        return (別[0], 誰們[0], 花[0], 時) if len(誰們) == 1 else None
    做 = [k for k in 料.動 if any((r['號'] == k and r['誰'] == 時 and (r['角色'] == '久' and r['依據'] in ('in', 'within') or (r['角色'] == '時' and r['依據'] == 'in' and 查.數是(_幾個(料, 時), '一個'))) for r in 料.角))]
    if len(做) != 1:
        return None
    餘 = [k for k in 料.動 if k != 做[0]]
    if 餘:
        誰們 = 料.誰(餘[0], '受')
        return (做[0], 誰們[0], 餘[0], 時) if len(誰們) == 1 and 料.動[餘[0]]['原形'] == 'need' and (料.誰(做[0], '主') == 誰們) else None
    誰們 = 料.誰(做[0], '主')
    return (做[0], 誰們[0], None, 時) if len(誰們) == 1 else None

def 問一個人(句: str) -> bool:
    from 概念 import 行成事實
    行們 = list(接基本行.基本行(句))
    做的 = {r['誰'] for r in 語.取欄(行們, '角') if r['角色'] == '主'}
    時的 = {d['號'] for d in 語.取欄(行們, '詞') if d['型別'] == '時間'}
    if any((d['角色'] == '每' and d['誰'] in 時的 for d in 語.取欄(行們, '角'))) and 2 <= sum((d['怎麼跟'] == '幾個' for d in 語.取欄(行們, '數'))) <= 3 and any((d['跟'] in 做的 and d['值'].isdigit() for d in 語.取欄(行們, '數'))):
        讀到 = 行成事實.讀(句)
        if 讀到 and (not 語.取欄(讀到, '不懂')) and (語.取欄(讀到, '用')[-1]['說'] == '一群一起做') and (sum((x.startswith('(量 ') for x in 讀到)) == 1):
            return True
    if not any((d['值'] == 'x' for d in 語.取欄(行們, '數'))) or not any((d['位'] == '0' and (查.數是(d, '一個') or 查.數是(d, '每一個')) for d in 語.取欄(行們, '數'))):
        return False
    from 事實_做量 import 是哪種單位
    讀到 = 行成事實.讀(句)
    事 = 看表.事實們(讀到) if 讀到 and (not 語.取欄(讀到, '不懂')) else []
    return any((f[0] == '做量' and 是哪種單位(f[5]) == '時' or (f[0] == '做率' and 語.取欄(讀到, '用')[-1]['說'] == '一群一起做') for f in 事))

def 可能是(句: str) -> bool:
    字 = {w.strip('.,?!').lower() for w in 句.split()}
    行 = list(接基本行.基本行(句))
    動們, 有時 = (語.取欄(行, '動'), any((d['型別'] == '時間' for d in 語.取欄(行, '詞'))))
    if 'both' in 字:
        return True
    if not 有時 or len(語.取欄(行, '數')) > 4:
        return False
    return bool(字 & {'in', 'within'}) or (any((d['角色'] == '每' for d in 語.取欄(行, '角'))) and {r['誰'] for r in 語.取欄(行, '角') if r['角色'] == '主'} & {n['跟'] for n in 語.取欄(行, '數') if n['值'].isdigit()}) or (len(動們) > 1 and any(('花時間的動作' in 查.字的用處(d['原形']) or d['原形'] in ('need', 'require') for d in 動們)))

def 漏了什麼(句: str, 行們: list) -> bool:
    寫了 = {int(x[1].split('@')[1]) for 源 in 看表.源們(行們).values() for x in 源 if isinstance(x, list) and x[0] == '文' and (x[1].split('@')[0] == '值')}
    if any((f[0] == '做量' and '花時間的動作' in 查.字的用處(d['原形']) and (f[4] == d['原字']) for f in 看表.事實們(行們) for d in 語.取欄(接基本行.基本行(句), '動'))):
        return True
    return any((d['怎麼跟'] == '幾個' and d['位'] and (int(d['位']) not in 寫了) for d in 語.取欄(接基本行.基本行(句), '數')))

def _每個人一段時間(寫) -> bool:
    料 = 寫.料
    時們 = [x for x, d in 料.詞.items() if d['型別'] == '時間' and _幾個(料, x)]
    if len(料.動) != 1 or len(時們) != 1:
        return False
    做, v = next(iter(料.動.items()))
    主, 受 = (料.誰(做, '主'), [x for x in 料.誰(做, '受') if x in 料.詞])
    if len(主) != 1 or len(受) != 1 or 主[0] not in 料.詞 or (料.類.get(做) not in ('做', '做出', '用掉')) or (v['情形'] not in _能做) or (not any((r['號'] == 做 and r['誰'] == 時們[0] and (r['依據'] == 'in') for r in 料.角))):
        return False
    久 = _幾個(料, 時們[0])
    幾人, 幾件 = (_幾個(料, 主[0]), _幾個(料, 受[0]))
    if not 幾人 or not 查.數是(幾人, '每一個') or (not 幾件) or 查.數是(幾件, '一個') or (len(料.數) != 3):
        return False
    動, 件, 單 = (_名(寫, v), 料.詞[受[0]], _名(寫, 料.詞[時們[0]]))
    if 久['原字'].isalpha() and 久['值'] in ('1', 久['原字']) and 查.數是(久, '一個'):
        寫.筆.寫('做率', 寫.物(主[0]), 動.字, 件['原字'], 單.字, 寫.數(幾件), 角色='做', 依=(動, _名(寫, 件), 單, _名(寫, 幾人), _名(寫, 久)))
    elif 幾件['值'] == 'x':
        寫.筆.寫('做量', 寫.物(主[0]), 動.字, 單.字, 寫.數(久), 角色='做', 依=(動, 單, _名(寫, 幾人)))
        寫.筆.寫('做量', 寫.物(主[0]), 動.字, 件['原字'], 寫.數(幾件), 角色='做', 依=(動, _名(寫, 件), 單))
    else:
        return False
    寫.筆.用到('一群一起做', 0, len(料.句))
    寫.用過.update((int(n['位']) for n in 料.數 if n['位']))
    寫.說過的動 |= {*料.動}
    return True

def _一群每段時間(寫) -> bool:
    from 事實_做量 import 是哪種單位
    料 = 寫.料
    時們 = [x for x, d in 料.詞.items() if d['型別'] == '時間']
    if len(料.動) != 1 or len(時們) != 1:
        return False
    做, v = next(iter(料.動.items()))
    主, 受 = (料.誰(做, '主'), [x for x in 料.誰(做, '受') if x in 料.詞])
    每 = [r for r in 料.角 if r['號'] == 做 and r['角色'] == '每' and (r['誰'] == 時們[0])]
    if len(主) != 1 or len(受) != 1 or 主[0] not in 料.詞 or (len(每) != 1) or (v['情形'] not in _能做) or (料.類.get(做) not in ('做', '做出', '用掉', '交出去', '放')) or any((r['號'] == 做 and r['角色'] not in ('主', '受', '每', '共') for r in 料.角)):
        return False
    幾人, 幾件, 幾段 = (_幾個(料, 主[0]), _幾個(料, 受[0]), _幾個(料, 時們[0]))
    if not 幾人 or not 幾件 or 查.數是(幾人, '一個') or 查.數是(幾人, '每一個') or any(('每一個' in 查.字的用處(w) and w != 'every' and (w != 每[0]['依據'].lower()) for w in 料.句.lower().replace('.', ' ').split())):
        return False
    件 = 料.詞[受[0]]
    if 件['型別'] in ('時間', '度量', '錢') and 是哪種單位(件['原字'])[0] in ('時', '長', '錢') or 是哪種單位(件['原字'])[0] in ('時', '長', '錢') or (幾段 and (not (查.數是(幾段, '每一個') or 查.數是(幾段, '一個')))):
        return False
    if {n['位'] for n in 料.數} - {n['位'] for n in (幾人, 幾件, 幾段) if n}:
        return False
    他, 動, 單 = (寫.物(主[0]), _名(寫, v), _名(寫, 料.詞[時們[0]]))
    內 = [x for x in 料.誰(受[0], '內') if x in 料.詞 and (not _幾個(料, x))]
    件名 = 寫.筆.名(int(件['位']), 料.起迄(內[0])[1]) if len(內) == 1 else _名(寫, 件)
    寫.筆.寫('量', 寫.人(''), 他, 寫.數(幾人), 角色='持有')
    寫.筆.寫('做率', 他, 動.字, 件名.字.replace(' ', '·'), 單.字, 寫.數(幾件), 角色='做·一群', 依=(動, 件名, 單, *((_名(寫, 幾段),) if 幾段 else ())))
    寫.用字((每[0]['依據'],), '每一個')
    寫.筆.用到('一群一起做', 0, len(料.句))
    寫.用過.update((int(n['位']) for n in 料.數 if n['位']))
    寫.說過的動 |= {*料.動}
    return True

def _兩個都(寫) -> bool:
    料 = 寫.料
    if len(料.動) != 1:
        return False
    做, v = next(iter(料.動.items()))
    主, 受 = (料.誰(做, '主'), 料.誰(做, '受'))
    時 = [r['誰'] for r in 料.角 if r['號'] == 做 and r['角色'] == '久' and (r['依據'] in ('in', 'for')) and (料.詞.get(r['誰'], {}).get('型別') == '時間')]
    幾個 = _幾個(料, 主[0]) if len(主) == 1 and 主[0] in 料.詞 else None
    那字 = 料.字.get(主[0]) or 幾個 or {} if len(主) == 1 else {}
    if len(時) != 1 or 那字.get('原字', '').lower() != 'both' or v['情形'] not in _能做 or (len(受) > 1) or (受 and 受[0] not in 料.詞):
        return False
    久, 幾件 = (_幾個(料, 時[0]), _幾個(料, 受[0]) if 受 else None)
    if not 久 or (受 and (not 幾件 or 幾件['值'] != 'x' or 料.類.get(做) not in ('做', '做出', '用掉'))) or len(料.數) != 1 + len(受) + bool(幾個):
        return False
    動, 單, 他 = (_名(寫, v), _名(寫, 料.詞[時[0]]), 寫.筆.空('人', int(那字['位']), 那字['原字']))
    寫.筆.寫('做量', 他, 動.字, 單.字, 寫.數(久), 角色='做', 依=(動, 單))
    if 受:
        件 = _名(寫, 料.詞[受[0]])
        寫.筆.寫('做量', 他, 動.字, 件.字, 寫.數(幾件), 角色='做', 依=(動, 件, 單))
    寫.筆.用到('一群一起做', 0, len(料.句))
    寫.用過.update((int(n['位']) for n in 料.數 if n['位']))
    寫.說過的動 |= {*料.動}
    return True

def 讀(寫, 誰或什麼) -> bool:
    料 = 寫.料
    if _每個人一段時間(寫) or _一群每段時間(寫) or _兩個都(寫):
        return True
    if not (得 := _誰做什麼(料)):
        return False
    做, 誰, 花, 時 = 得
    受 = [x for x in 料.誰(做, '受') if x in 料.詞]
    if len(受) != 1 or 受[0] == 誰 or (料.類.get(做) not in ('做', '做出', '用掉', '不明', None) and (料.類.get(做) not in ('放', '拿到') or any((r['號'] == 做 and r['角色'] not in ('主', '受', '久', '時', '共') for r in 料.角)))) or any(('每一個' in 查.字的用處(d['原字'].lower()) for d in 料.字.values())) or any((查.數是(n, '每一個') for n in 料.數)):
        return False
    if 料.動[做]['原形'] in ('catch', 'overtake') and len(受) == 1 and (料.詞[受[0]]['型別'] in ('車', '人', '動物', '機器')):
        return False
    件, 幾件 = (料.詞[受[0]], _幾個(料, 受[0]))
    幾人 = _幾個(料, 誰) if 誰 in 料.詞 else None
    一群 = bool(幾人) and (not 查.數是(幾人, '一個')) and (料.詞[誰]['型別'] in ('人', '動物', '東西', '機器', '車', '物品', '家具', '容器', '不明'))
    整件 = 幾件 is None and 件['單複'] != '多' and (件['型別'] not in ('人', '動物', '一群人', '時間', '度量', '錢'))
    if not 一群 and (not 整件 or (幾人 and (not 查.數是(幾人, '一個')))):
        return False
    if {n['位'] for n in 料.數} - {n['位'] for n in (幾人, 幾件, _幾個(料, 時)) if n}:
        return False
    動 = _名(寫, 料.動[做])
    單 = _名(寫, 料.詞[時])
    那件 = _名(寫, 件)
    合 = '·合計' if any((r['角色'] == '共' for r in 料.角)) else ''
    兩個 = 幾人 if 幾人 and 幾人['原字'].lower() == 'both' else None
    他 = 寫.筆.空('人', int(兩個['位']), 兩個['原字']) if 兩個 else 寫.物(誰) if 一群 else 誰或什麼(寫, 誰)
    if 一群 and (not 兩個):
        寫.筆.寫('量', 寫.人(''), 他, 寫.數(幾人), 角色='持有')
    寫.筆.寫('做量', 他, 動.字, 單.字, 寫.數(_幾個(料, 時)), 角色='做' + 合, 依=(動, 單, 那件))
    寫.筆.寫('做量', 他, 動.字, 件['原字'].replace(' ', '·'), 寫.數(幾件) if 幾件 else 寫.筆.空('數', int(件['位']), 件['原字']), 角色='做' + ('' if 幾件 else '·整件'), 依=(動, 那件, 單))
    寫.筆.用到('一群一起做', 0, len(料.句))
    寫.用過.update((int(n['位']) for n in 料.數 if n['位']))
    寫.說過的動 |= {*料.動}
    return True
