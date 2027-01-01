# -*- coding: utf-8 -*-
from 基本 import 查
from 讀者寫行 import 名字
_平常就這樣 = ('用掉', '拿到', '交出去', '用錢換出去')

def _幾個(料, 號):
    們 = [n for n in 料.數 if n['跟'] == 號 and n['怎麼跟'] == '幾個']
    return 們[0] if len(們) == 1 else None

def _哪幾格(料) -> tuple:
    花字 = 查.用處的字('花時間的動作') | 查.用處的字('花掉時間的動作')
    花 = [k for k, v in 料.動.items() if v['原形'] in 花字]
    做 = [k for k in 料.動 if k not in 花] if len(料.動) == 2 else [*料.動]
    if len(做) != 1 or (len(料.動) == 2 and len(花) != 1) or len(料.動) > 2:
        return ()
    號, 詞 = (做[0], 料.詞)
    是時 = lambda x: 詞.get(x, {}).get('型別') == '時間'
    主 = [x for x in 料.誰(號, '主') if x in 詞]
    時 = [(x, 色) for 色 in ('久', '每') for x in 料.誰(號, 色)]
    if 花:
        旁 = [*料.誰(花[0], '主'), *料.誰(花[0], '受'), *料.誰(花[0], '久'), *料.誰(花[0], '到')]
        主 = 主 or [x for x in 旁 if x in 詞 and (not 是時(x))]
        時 += [(x, '久') for x in 旁 if 是時(x)]
        if {x for x in 旁 if x in 詞 and (not 是時(x))} - {*主}:
            return ()
    受 = 料.誰(號, '受')
    if len(主) != 1 or len(受) != 1 or 受[0] not in 詞 or (len(時) != 1) or (not 是時(時[0][0])):
        return ()
    return (號, 主[0], 受[0], *時[0])

def 讀(寫, 誰或什麼) -> bool:
    料 = 寫.料
    if not (格 := _哪幾格(料)) or any((d['原字'].lower() != 'it' for d in 料.代.values())) or (料.代 and len(料.動) == 1):
        return False
    號, 主, 受, 時, 哪種 = 格
    動, 類, 兩 = (料.動[號], 料.類.get(號), len(料.動) == 2)
    if 動['情形'] not in ('發生', '沒說', '能', *(('不知道', '必須') if 兩 else ())) or (類 not in ('做', '做出', '移動', '放', '不明', None) and (not (類 in _平常就這樣 and 動['時態'] == '現在'))):
        return False
    別的 = [r for r in 料.角 if r['角色'] not in ('主', '受', '久', '每') and (not (r['角色'] == '內' and r['號'] == 受 and (料.跟的數(r['誰']) is None))) and (not (兩 and r['角色'] == '到' and (r['誰'] == 主)))]
    久 = 哪種 == '久'
    群, 做, 多久 = (_幾個(料, 主), _幾個(料, 受), _幾個(料, 時) if 久 else None)
    if 別的 or 料.詞[受]['型別'] in ('時間', '錢') or (not 群) or (not 做) or (久 and (not 多久)):
        return False
    數們 = [n for n in (群, 做, 多久) if n]
    餘 = [n for n in 料.數 if all((n is not k for k in 數們))]
    if 餘 and (not (not 久 and len(餘) == 1 and (餘[0]['跟'] == 時) and 查.數是(餘[0], '一個'))) or not all((n['值'] == 'x' or n['值'].replace('.', '', 1).isdigit() for n in 數們)) or (查.數是(群, '一個') and 群['原字'].lower() not in ('one', '1')) or 查.數是(群, '每一個'):
        return False
    if any((m['位'] and m['號'] in (主, 時, *料.動) for m in 料.修)):
        return False
    誰, 字, 物 = (誰或什麼(寫, 主), 名字(int(動['位']), 動['原字']), 寫.一包(受))
    時名 = 名字(int(料.詞[時]['位']), 料.詞[時]['原字'])
    單 = 物.字.replace(' ', '·')
    寫.筆.寫('量', 寫.筆.空('人'), 寫.物(主), 寫.數(群), 角色='一起做')
    if 久:
        寫.筆.寫('做量', 誰, 動['原字'], 時名.字, 寫.數(多久), 角色='做', 依=(字, 時名, 物))
        寫.筆.寫('做量', 誰, 動['原字'], 單, 寫.數(做), 角色='做', 依=(字, 物, 時名))
    else:
        寫.筆.寫('做率', 誰, 動['原字'], 單, 時名.字, 寫.數(做), 角色='做', 依=(字, 物, 時名, *(名字(int(n['位']), n['原字']) for n in 餘)))
    寫.用過 |= {int(n['位']) for n in (*數們, *餘)}
    for k, v in 料.動.items():
        寫.說過的動.add(k)
        寫.筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))
    寫.用字(('in', 'per', 'a', 'an', 'every', 'each', 'can', 'could', 'for', 'it', 'to', 'are', 'is', 'will', 'would'), '一起做多久')
    return True
