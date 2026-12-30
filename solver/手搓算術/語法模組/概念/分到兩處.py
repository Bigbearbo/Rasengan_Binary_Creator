# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 載入
import 詞形
from 基本.查 import 字式
_都一樣 = f"(?:the same|an equal) (?:number|amount|distance)(?: of [a-z]+)? (?:(?:on|in|at|for) )?{字式('每一個')} [a-z]+"
_尾巴 = re.compile(f'(?:, | with |, with ){_都一樣}(?=\\.$)')
_一樣多 = 'in equal (?:numbers|amounts|parts|shares)'

def _平分的(句: str) -> list:
    平 = '|'.join(載入.表('概念/在裡面.json')['平均'])
    去 = {i for 式 in (_尾巴, re.compile(f',? \\b(?:{平}|{_一樣多})\\b,?')) for m in 式.finditer(句) for i in range(*m.span())}
    return [i for i in range(len(句)) if i not in 去] if 去 else []

def 說了平分(句: str) -> bool:
    return bool(_平分的(句))

def _認(句: str, 其餘也算: bool=False, 人也算: bool=False) -> tuple:
    留 = _平分的(句)
    短 = ''.join((句[i] for i in 留))
    if not 留 or not 句.endswith('.') or ' and ' not in 短:
        return ()
    from 接基本行 import 基本行
    from 基本.查 import 查行
    料 = 查行(list(基本行(短)))
    if len(料.動們) != 1:
        return ()
    動 = 料.動們[0]
    物們 = [x for 角 in ('受', '久', '量') for x in 料.誰(動['號'], 角)]
    數們 = [n for x in 物們 for n in 料.數.get(x, []) if n['值'].isdigit() and int(n['值']) > 1]
    if len(物們) != 1 or (len(數們) != 1 and (not (其餘也算 and (not 數們) and ('其餘' in 料.用處(物們[0]) or any((d['號'] == 物們[0] and d['哪種'] == '其餘' for d in 料.全部('用處'))))))):
        return ()
    物位 = int(料.卡[物們[0]]['位']) + len(料.卡[物們[0]]['原字']) if 物們[0] in 料.卡 else -1
    if not (m := re.match(' (?P<介>[a-z]+) (?P<處>.+)\\.$', 短[物位:])) or 物位 < 0:
        return ()
    起 = 物位 + m.start('處')
    片 = [re.sub(f"^{m['介']} ", '', x) for x in re.split(', and |, | and ', m['處'])]
    尾名 = 片[-1].split()
    if len(尾名) > 1 and all((len(x.split()) == 1 or (x.split()[0] == 'the' and len(x.split()) == 2) for x in 片[:-1])) and (詞形.單(尾名[-1]) != 尾名[-1]):
        單名 = 詞形.單(尾名[-1])
        片 = [f"the {x.removeprefix('the ')} {單名}" for x in (*片[:-1], ' '.join(尾名[:-1]))]
        名們 = [next((d for d in 料.卡.values() if d['位'] and int(d['位']) >= 起 and (d['原形'] == 單名)), None)] * len(片)
    else:
        名們 = [next((d for d in 料.卡.values() if d['位'] and int(d['位']) >= 起 and (d['原字'] == x.split()[-1])), None) for x in 片]
    if len(片) < 2 or len(set(片)) != len(片) or None in 名們 or re.search('\\d', m['處']) or (not 人也算 and any((d['型別'] in ('人', '一群人', '動物') for d in 名們))):
        return ()
    return (留, 料, 動, 數們[0] if 數們 else None, 物位, m['介'], [(x, d) for x, d in zip(片, 名們)])

def _其餘那件(句: str) -> str:
    if ' the rest ' not in 句 and ' remaining ' not in 句:
        return ''
    from 接基本行 import 基本行
    from 基本.查 import 查行
    料 = 查行(list(基本行(句)))
    其 = {d['號'] for d in 料.全部('用處') if d['哪種'] == '其餘'}
    做 = next((v for v in 料.動們[1:] if any((x in 其 or '其餘' in 料.用處(x) for 角 in ('受', '久', '量') for x in 料.誰(v['號'], 角)))), None)
    return f"He {句[int(做['位']):]}" if 做 else ''

def 幾處(句: str, 只看日子: bool=False, 人也算: bool=False) -> int:
    認 = _認(句, True, 人也算) or _認(_其餘那件(句), True, 人也算)
    return len(認[-1]) if 認 and (not (只看日子 and any((d['型別'] != '時間' for _, d in 認[-1])))) else 0

def 問的是其中一處(題: str) -> bool:
    if ' and ' not in 題 or not _平分的(題):
        return False
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    問字 = {*re.findall('[a-z]+', 問.lower())}
    名們 = next(([x.lower().split() for x, _ in 認[-1]] for s in reversed(身) if (認 := _認(s, True))), [])
    return any(({*名} - {'the', 'a', 'an'} <= 問字 for 名 in 名們))

def _在那處(介: str, 名: dict) -> str:
    import 休息日
    if 介 not in ('between', 'among', 'over', 'across', 'into'):
        return 介
    if 名['型別'] == '時間':
        return 'on' if 休息日.第幾天(名['原字']) is not None else 'in'
    return 'in'

def 拆(句: str) -> list:
    if not (認 := _認(句)):
        return []
    from 基本.查 import 字的用處
    import 拆兩句
    留, 料, 動, 數, 物位, 介, 處們 = 認
    if int(數['值']) % len(處們):
        return []
    動起, 動迄 = (int(動['位']), int(動['位']) + len(動['原字']))
    做 = 動['原字']
    if '大家分' in 字的用處(動['原形']):
        if all((d['型別'] == '時間' for _, d in 處們)):
            return []
        是久 = 料.誰(動['號'], '久')
        from . import 走一段
        做 = 走一段.換動詞(動['原字'], 動['原形'], 'spend' if 是久 else 'put')
        介 = 'on' if 是久 else 'in'
    份, 起 = (str(int(數['值']) // len(處們)), int(數['位']))
    段們 = 拆兩句.寫(句, *([(0, 留[動起]), 做, (留[動迄], 留[起]), 份, (留[起 + len(數['原字'])], 留[物位 - 1] + 1), f' {_在那處(介, d)} {x}'] for x, d in 處們))
    return [(段們[0][0], [('值', f"{份}＝{數['值']}÷{len(處們)}", 留[起])]), *段們[1:]]

def 每一處幾個(看, 動: str, 物: str) -> str:
    import 螺旋語 as 語
    份們 = {str(d['號']): m[1] for d in 語.取欄(看.帳.行們, '拆') if (m := re.search('值=(\\d+)＝\\d+÷\\d+', str(d['補的'])))}
    中 = {f[6] for f in 看.搬的們() if f[1][1:].split('.')[0] in 份們 and f[6] == 份們[f[1][1:].split('.')[0]] and (看.動詞(f) == 動) and (物 in (看.叫(f[5]).lower(), 詞形.單(看.叫(f[5]).lower())))}
    return next(iter(中)) if len(份們) == len(中) == 1 else ''
