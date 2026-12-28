# -*- coding: utf-8 -*-
from __future__ import annotations
from 基本 import 查
我 = '行成事實'
得, 失 = (('拿到', '用錢換進來', '做出'), ('交出去', '用錢換出去', '用掉'))
量得到 = ('長', '寬', '高', '邊', '周長', '面積')
尺寸的字 = ('long', 'wide', 'tall', 'high', 'deep', 'length', 'width', 'height', 'side', 'sides', 'perimeter', 'area', 'square')

class 不懂(Exception):
    pass

def 哪天的字() -> set:
    from 讀者寫行 import 字表
    return {*字表()['哪天的字']}

def 哪一刻(寫, 動, 何時='') -> tuple:
    from 讀者寫行 import 名字
    寫.說過歲數.add(動)
    if 動 in 寫.那時 and 動 in 寫.同時:
        raise 不懂('說了幾年，又說跟別件事同時')
    if 動 in 寫.那時:
        if 寫.那時[動][0] not in ('年份', '往前', '往後'):
            raise 不懂('從哪一件事算起，歲數還不會')
        return 寫.那時[動]
    if 動 in 寫.同時:
        寫.用字(('when', 'will'), '哪一刻')
        沒數的 = [k for k in 寫.同時 - {動} if k in 寫.料.動] if sum((n['原字'].lower() not in 查.用處的字('一個') for n in 寫.料.數)) == 1 else []
        if len(沒數的) == 1:
            v = 寫.料.動[沒數的[0]]
            寫.說過歲數.add(沒數的[0])
            寫.筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))
            寫.用字(tuple(查.用處的字('做事的代名詞')), '哪一刻')
            for h in 寫.料.誰(沒數的[0], '受'):
                if h in 寫.料.詞:
                    寫.筆.用到('哪一刻', *寫.料.起迄(h))
                    寫.用過 |= {int(n['位']) for n in 寫.料.數 if n['跟'] == h}
            return ('同時', 名字(int(v['位']), v['原字']))
        return ('同時', '無')
    今 = any(({**寫.料.詞, **寫.料.字}.get(x, {}).get('原字', '').lower() in {'today', *查.用處的字('現在')} for x in 寫.料.誰(動, '時')))
    if 何時 not in ('現在', '沒說', '') and (not 今):
        raise 不懂('是哪一年的歲數，沒說')
    return ('現在', '無')
