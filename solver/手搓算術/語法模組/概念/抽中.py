# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import 拔問
import 載入
import 數詞
import 螺旋語 as 語
from .數之間 import 片們
我 = '抽中'
字表 = json.loads(載入.檔('概念/字表_機率.json').read_text(encoding='utf-8'))
_抽, _落, _擲, _平常, _問 = (字表[k] for k in ('抽', '停在', '擲', '平常的', '機率'))

class _不懂(Exception):
    pass

def 讀(行們) -> list:
    片 = 片們(行們)
    有 = {p.位 for p in 片}
    片 = sorted([*片, *(type(片[0])(d['修'].lower(), d['修'].lower(), None, int(d['位']), '字') for d in 語.取欄(行們, '修') if 片 and d['位'] not in ('', None) and (int(d['位']) not in 有) and d['修'].isalpha())], key=lambda p: p.位)
    有 = {p.位 for p in 片}
    片 = sorted([*片, *(type(片[0])(d['原字'].lower(), d['原字'].lower(), None, int(d['位']), '幾個都要') for d in 語.取欄(行們, '數') if 片 and d['位'] != '' and (int(d['位']) not in 有))], key=lambda p: p.位)
    字 = [p.字 for p in 片]
    原 = [p.原 for p in 片]
    try:
        if set(原) & set(_問):
            return _讀問(片, 字, 原)
        if (占 := _占幾成(行們)):
            return 占
        抽了 = set(原) & {*_抽, *_落, *_擲, *字表['轉']}
        if 抽了 and ({*字表['隨便']} & set(字) or {*字表['骰子']} & set(原)):
            _全讀懂(行們)
        if {*字表['隨便']} & set(字):
            數 = [p for p in 片 if p.種 == '數' and p.值 != 'x' and (p.字 not in 字表['一次'])]
            容器 = {int(d['位']) for d in 語.取欄(行們, '詞') if d['型別'] == '容器'}
            被抽 = {a['誰'] for a in 語.取欄(行們, '角') if a['角色'] == '受'}
            容器 -= {int(d['位']) for d in 語.取欄(行們, '詞') if d['號'] in 被抽}
            名 = [p for p in 片 if p.種 == '詞' and p.位 not in 容器]
            if not set(原) & {*_抽, *_落, *字表['轉']} or len(名) != 1 or any((p.值 != 1 for p in 數)) or (名[0].字 != 名[0].原 and (not 數)):
                raise _不懂('隨機抽了什麼、抽幾個，沒讀到')
            return [語.行('抽', 名[0].原, 1, ' '.join((str(p.值) for p in 數)), ' '.join((str(p.位) for p in 數)))]
        if {*字表['骰子']} & set(原) and set(原) & set(_擲):
            面 = [p for p, 後 in zip(片, 片[1:]) if p.種 == '數' and 後.字.startswith(字表['面'][0])]
            標號 = set()
            if len(面) == 1:
                for i in range(len(片) - 3):
                    if 片[i].原 == 'number' and 片[i + 1].種 == '數' and (片[i + 1].值 == 1) and (片[i + 2].字 in ('through', 'to')) and (片[i + 3].種 == '數') and (片[i + 3].值 == 面[0].值):
                        標號.update(片[i:i + 4])
                        break
            其他 = [p for p in 片 if p.種 == '數' and p not in 面 and (p not in 標號)]
            if len(面) != 1 or any((p.值 != 1 for p in 其他)):
                raise _不懂('骰子幾面、擲幾次，沒讀到')
            if (怪 := [p.字 for p in 片 if p not in 標號 and p.種 in ('字', '詞', '動') and (p.原 not in (*_擲, *_平常, *字表['骰子'], *字表['面'], 'time')) and (p.字 not in (*字表['隨便'], *字表['面']))]):
                raise _不懂('不知道骰子是不是每一面都一樣：' + ' '.join(怪))
            用數 = (*面, *(p for p in 標號 if p.種 == '數'), *其他)
            return [語.行('骰', 面[0].值, 1, ' '.join((str(p.值) for p in 用數)), ' '.join((str(p.位) for p in 用數)))]
    except _不懂 as e:
        return [語.行('不懂', 我, str(e), '')]
    return []

def _全讀懂(行們) -> None:
    字 = {d['號']: d['原字'].lower() for d in 語.取欄(行們, '字')}
    if any((d['情形'] not in ('發生', '沒說') for d in 語.取欄(行們, '動'))) or [d for d in 語.取欄(行們, '沒讀') if 字.get(d['號']) not in (*字表['隨便'], *字表['一次'], *字表['面'])]:
        raise _不懂('抽的那句有字沒讀懂，或是沒有抽')

def _占幾成(行們) -> list:
    問 = [d for d in 語.取欄(行們, '數') if d['值'] == 'x' and d['怎麼跟'] == '其中']
    詞們 = {d['號']: d for d in 語.取欄(行們, '詞')}
    if len(問) != 1 or 詞們.get(問[0]['跟'], {}).get('原形') not in 字表['結果']:
        return []
    樣號 = [a['誰'] for a in 語.取欄(行們, '角') if a['角色'] == '樣']
    字 = {d['號']: d['原字'].lower() for d in 語.取欄(行們, '字')}
    否 = any((d['情形'] in ('沒做', '不能') for d in 語.取欄(行們, '動')))
    if len(樣號) != 1:
        raise _不懂('要抽中哪一種，讀不懂')
    if 樣號[0] in 詞們:
        物 = 詞們[樣號[0]]['原形']
        樣 = [d['修'].lower() for d in 語.取欄(行們, '修') if d['號'] == 樣號[0]] or [物]
    else:
        物, 樣 = ('', [字.get(樣號[0], '')])
    成 = '%' if any((d['原字'].lower().startswith(('what percent', 'what percentage')) for d in 語.取欄(行們, '數'))) else ''
    return [語.行('求機率', '不是' if 否 else '是', ' '.join(樣), 物, 成, '', '')]

def _讀問(片, 字, 原) -> list:
    if any((p.值 == 'x' and p.字 != 'what' for p in 片)):
        raise _不懂('問的不是機率是多少')
    k = next((i for i, w in enumerate(原) if w in _問)) + 1
    前 = 字[:k - 1]
    if [w for w in 前 if w not in ('what', 'is', 'the', 'percent', 'percentage') and (not 拔問.是問(w + ' it.'))]:
        raise _不懂('機率前面還說了別的')
    餘 = 片[k:]
    if (都 := [p.字 for p in 餘 if p.種 == '幾個都要']):
        raise _不懂(f'說的是 {都[0]}，不只抽一個')
    成 = '%' if any((w in ('percent', 'percentage') for w in 前)) else ''
    if len(餘) >= 2 and [p.字 for p in 餘[:2]] in (['in', 'percent'], ['in', 'percentage']):
        成, 餘 = ('%', 餘[2:])
    for i, p in enumerate(餘):
        if p.字 in ('as', 'in') and [q.字 for q in 餘[i + 1:]] in (['a', 'percent'], ['a', 'percentage'], ['a', 'fraction'], ['percent'], ['percentage']):
            成 = '' if 餘[-1].字 == 'fraction' else '%'
            餘 = 餘[:i - 1] if i and 餘[i - 1].字 in 字表['寫成'] else 餘[:i]
            break
    字們 = [p.字 for p in 餘]
    while 字們[-2:] == ['at', 'random'] or 字們[-1:] == ['randomly'] or 字們[-1:] == ['random']:
        餘 = 餘[:-2] if 字們[-2:] == ['at', 'random'] else 餘[:-1]
        字們 = [p.字 for p in 餘]
    否 = [p for p in 餘 if p.字 in ('not', "n't", 'non')]
    餘 = [p for p in 餘 if p.字 != '-']
    if len(否) > 1:
        raise _不懂('說了兩次不是')
    餘 = [p for p in 餘 if p not in 否]
    是 = '不是' if 否 else '是'
    if len(餘) > 2 and 餘[0].字 == 'that':
        j = next((i for i, p in enumerate(餘) if p.原 == 'be'), None)
        名 = [p for p in 餘[1:j] if p.種 == '詞'] if j else []
        if not j or len(名) > 1 or (not 名 and 餘[1].字 != 'it'):
            raise _不懂('說的是哪一個，沒讀到')
        樣, 物 = (餘[j + 1:], 名[0].原 if 名 else '')
    else:
        if not 餘 or 餘[0].字 != 'of':
            raise _不懂('機率後面讀不懂')
        動 = next((i for i, p in enumerate(餘) if p.原 in (*_抽, *_落, *_擲)), None)
        if 動 is None and len(餘) > 1:
            try:
                return [語.行('求機率', 是, _點(餘[1:]), '點', 成, *_用(餘[1:]))]
            except _不懂:
                pass
        if 動 != 1:
            raise _不懂('怎麼抽的，沒讀到')
        樣, 物 = (餘[動 + 1:], '')
        if 餘[動].原 in _擲:
            return [語.行('求機率', 是, _點(樣), '點', 成, *_用(樣))]
        樣 = [p for p in 樣 if p.字 != 'on']
        i = next((i for i, p in enumerate(樣) if p.字 in ('from', 'in', 'out')), None)
        if i is not None:
            raise _不懂('從哪裡抽，寫在問句裡，還不會')
        樣 = [p for p in 樣 if p.字 not in (*數詞.冠, 'the', 'either')]
        if 樣 and 樣[-1].種 == '詞':
            物 = 樣[-1].原
            樣 = 樣[:-1] or 樣[-1:]
    樣 = [p for p in 樣 if p.字 not in (*數詞.冠, 'the', 'or', 'either')]
    if not 樣 or any((p.種 == '數' or (p.種 == '動' and (not p.字.endswith('ing'))) or p.字 in ('and', 'then', 'than') for p in 樣)):
        raise _不懂('要抽中哪一種，讀不懂')
    return [語.行('求機率', 是, ' '.join((p.字 for p in 樣)), 物, 成, '', '')]

def _用(片) -> tuple:
    數 = [p for p in 片 if p.種 == '數']
    return (' '.join((str(p.值) for p in 數)), ' '.join((str(p.位) for p in 數)))

def _點(片) -> str:
    字 = [p.字 for p in 片 if p.字 not in (*數詞.冠, 'the', 'number', 'that', 'is', *字表['結果'])]
    數 = [p.值 for p in 片 if p.種 == '數']
    if 字 in (['even'], ['odd']):
        return 字表['奇偶'][字[0]]
    if len(數) == 1 and len(字) == 1:
        return f'={數[0]}'
    if len(數) == 1 and 字[1:2] == ['than'] and (len(字) == 3) and (字[0] in ('greater', 'more', 'less')):
        return f"{('<' if 字[0] == 'less' else '>')}{數[0]}"
    raise _不懂('要擲出什麼，讀不懂')
