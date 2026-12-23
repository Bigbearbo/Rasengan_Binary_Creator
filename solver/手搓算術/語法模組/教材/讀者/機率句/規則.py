# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_觸 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_域 = '機率'
_主鍵 = ('機率', '主')

def _取原文(讀者, 備: str='') -> str:
    return getattr(讀者, '原文', '') or ' '.join(getattr(讀者, '句們', None) or []) or 備

def _是機率題(讀者) -> bool:
    全 = _取原文(讀者)
    return any((re.search(p, 全) for p in _觸.get('題文') or []))

def _正規單數(詞: str) -> str:
    w = ' '.join(詞.strip().lower().split())
    if not w:
        return w
    字們 = w.split()
    尾 = 字們[-1]
    複 = _觸.get('複數規則') or {}
    ies, y, es, 前, s = (複.get('去三尾', ''), 複.get('補尾字', ''), 複.get('去二尾', ''), tuple(複.get('二尾前字') or ()), 複.get('去單尾', ''))
    if ies and len(尾) > 4 and 尾.endswith(ies):
        尾 = 尾[:-3] + y
    elif es and len(尾) > 3 and 尾.endswith(es) and (尾[-3] in 前):
        尾 = 尾[:-2]
    elif s and len(尾) > 2 and 尾.endswith(s) and (not 尾.endswith(s + s)):
        尾 = 尾[:-1]
    字們[-1] = 尾
    return ' '.join(字們)

def _去停詞(詞: str) -> list[str]:
    停 = set(_觸.get('停用冠詞') or [])
    return [t for t in _正規單數(詞).split() if t and t not in 停]

def _比對物(目標文: str, 候選們: list[tuple[str, str]]) -> list[str]:
    目 = _正規單數(目標文)
    目核 = _去停詞(目標文)
    精準 = []
    模糊 = []
    for 物名, 格 in 候選們:
        物正 = _正規單數(物名)
        if 物正 == 目:
            精準.append(格)
            continue
        物核 = _去停詞(物名)
        if 目核 and 物核 and (目核 == 物核 or all((t in 物核 for t in 目核))):
            模糊.append(格)
    return 精準 if 精準 else 模糊

def _查禁詞(全: str) -> str | None:
    for p in _觸.get('多抽禁詞') or []:
        if re.search(p, 全):
            return '【規則守門】機率句目前僅支援單次隨機抽取，多抽／放回與不放回請另行處理'
    for p in _觸.get('未知禁詞') or []:
        if re.search(p, 全):
            return '【規則守門】樣本空間含未知或非公正條件，無法唯一求機率'
    return None

def _解析項列(項文: str) -> list[tuple[F, str]] | None:
    段們 = [x.strip() for x in re.split(_觸['項切分'], 項文.strip()) if x.strip()]
    if len(段們) < 2:
        return None
    出 = []
    單正 = _觸['單項']
    for 段 in 段們:
        m = re.match(單正, 段)
        if not m:
            return None
        出.append((F(m.group('數')), _正規單數(m.group('標'))))
    return 出

def _主容器(簿) -> str:
    if 簿.人:
        for _, 人號 in 簿.人.items():
            return 人號
    return 簿.人號('容器')

def _登數(讀者, 句號: int, 數列: list, 格列: list[tuple[str, str, str, str, str]]) -> None:
    for idx, x in enumerate(數列):
        格, 主, 物, 角色, ID = 格列[idx] if idx < len(格列) else 格列[-1]
        讀者.登記(句號, x, 格, 主, 物, 角色, ID)

def 讀(讀者, 句號: int, 句: str):
    import 子表
    import 教材
    import 每句出事實 as M
    if not _是機率題(讀者):
        return '不歸'
    sim = 教材.模擬('機率')
    if sim is None:
        return '不歸'
    全 = _取原文(讀者, 句)
    禁 = _查禁詞(全)
    if 禁:
        return 禁
    s = 句.strip()
    簿 = 讀者.簿
    表 = 子表.取(簿)
    數列 = M._數們(句)
    for p in _觸.get('單抽句') or []:
        if re.match(p, s):
            if 數列:
                _登數(讀者, 句號, 數列, [('單抽', '*', '個', '機率抽數', f'機抽{句號}')])
            表.記(_域, _主鍵, '單抽', None, 句號, 註='單抽')
            return None
    for p in _觸.get('骰子句') or []:
        m = re.match(p, s)
        if m:
            面數 = int(m.groupdict().get('面') or 6)
            if 面數 < 2:
                return '【規則守門】骰子面數須至少為 2'
            if 數列:
                _登數(讀者, 句號, 數列, [('骰面數', '*', '個', '骰面數', f'機骰{句號}')])
            表.記(_域, _主鍵, '骰面數', None, 句號, 註=str(面數))
            return None
    for p in _觸.get('硬幣句') or []:
        if re.match(p, s):
            if 數列:
                _登數(讀者, 句號, 數列, [('幣面數', '*', '個', '幣面數', f'機幣{句號}')])
            表.記(_域, _主鍵, '硬幣', None, 句號, 註='2')
            return None
    for p in _觸.get('轉盤句') or []:
        m = re.match(p, s)
        if not m:
            continue
        gd = m.groupdict()
        總 = F(gd['總'])
        if 總 <= 0:
            return '【規則守門】轉盤等分數須大於 0'
        主 = 簿.人號(gd['容'].lower())
        t = 讀者.t
        總物 = 簿.物號(gd['容'].lower())
        總ID = f'機盤{句號}總'
        簿.事實.append(('量', 總ID, t, 主, 總物, 總))
        教材.註(簿, 總ID, '機率句', '機率')
        總格 = f'{主}.{總物}'
        表.記(_域, _主鍵, '總格', None, 句號, 物號=總物, 註=總格)
        格列 = [(總格, 主, gd['容'].lower(), '轉盤總數', 總ID)]
        if gd.get('項'):
            項們 = _解析項列(gd['項'])
            if not 項們:
                return '不歸'
            for idx, (數, 標) in enumerate(項們):
                物 = 簿.物號(標)
                ID = f'機盤{句號}.{idx}'
                簿.事實.append(('量', ID, t, 主, 物, 數))
                教材.註(簿, ID, '機率句', '機率')
                格列.append((f'{主}.{物}', 主, 標, '轉盤分區', ID))
            if 數列:
                _登數(讀者, 句號, 數列, 格列)
            return None
        部 = F(gd.get('部') or gd.get('部二'))
        標 = _正規單數(gd.get('標') or gd.get('標二') or '')
        if 部 < 0 or 部 > 總:
            return '【規則守門】轉盤子區數不可大於總等分數'
        物 = 簿.物號(標)
        部ID = f'機盤{句號}部'
        簿.事實.append(('量', 部ID, t, 主, 物, 部))
        教材.註(簿, 部ID, '機率句', '機率')
        格列.append((f'{主}.{物}', 主, 標, '轉盤子數', 部ID))
        if 數列:
            _登數(讀者, 句號, 數列, 格列)
        return None
    for p in _觸.get('母群子集句') or []:
        m = re.match(p, s)
        if not m:
            continue
        gd = m.groupdict()
        總 = F(gd['總'])
        部 = F(gd['部'])
        if 總 <= 0 or 部 < 0 or 部 > 總:
            return '【規則守門】母群子集數量不合法'
        主 = 簿.人號((gd.get('容') or gd.get('單') or '群').lower())
        t = 讀者.t
        總物 = 簿.物號(_正規單數(gd['單']))
        部物 = 簿.物號(_正規單數(gd['標']))
        總ID, 部ID = (f'機群{句號}總', f'機群{句號}部')
        簿.事實.append(('量', 總ID, t, 主, 總物, 總))
        簿.事實.append(('量', 部ID, t, 主, 部物, 部))
        教材.註(簿, 總ID, '機率句', '機率')
        教材.註(簿, 部ID, '機率句', '機率')
        總格 = f'{主}.{總物}'
        表.記(_域, _主鍵, '總格', None, 句號, 物號=總物, 註=總格)
        if 數列:
            _登數(讀者, 句號, 數列, [(總格, 主, _正規單數(gd['單']), '母群總數', 總ID), (f'{主}.{部物}', 主, _正規單數(gd['標']), '母群子數', 部ID)])
        return None
    for p in _觸.get('單項容器句') or []:
        m = re.match(p, s)
        if not m:
            continue
        gd = m.groupdict()
        數 = F(gd['數'])
        標 = _正規單數(gd['標'])
        if 數 < 0:
            return '【規則守門】容器內數量不可為負'
        主 = _主容器(簿)
        物 = 簿.物號(標)
        ID = f'機單{句號}'
        簿.事實.append(('量', ID, 讀者.t, 主, 物, 數))
        教材.註(簿, ID, '機率句', '機率')
        if 數列:
            _登數(讀者, 句號, 數列, [(f'{主}.{物}', 主, 標, '容器類別', ID)])
        return None
    for p in _觸.get('多項容器句') or []:
        m = re.match(p, s)
        if not m:
            continue
        項們 = _解析項列(m.group('項'))
        if not 項們 or len(項們) < 3:
            return '不歸'
        主 = 簿.人號(m.group('容').lower())
        t = 讀者.t
        格列 = []
        for idx, (數, 標) in enumerate(項們):
            if 數 < 0:
                return '【規則守門】容器內數量不可為負'
            物 = 簿.物號(標)
            ID = f'機多{句號}.{idx}'
            簿.事實.append(('量', ID, t, 主, 物, 數))
            教材.註(簿, ID, '機率句', '機率')
            格列.append((f'{主}.{物}', 主, 標, '多色容器', ID))
        if 數列:
            _登數(讀者, 句號, 數列, 格列)
        return None
    for p in _觸.get('增減事件句') or []:
        m = re.match(p, s)
        if not m or not 簿.事實:
            continue
        gd = m.groupdict()
        數 = F(gd.get('數') or gd.get('數二'))
        標 = _正規單數(gd.get('標') or gd.get('標二') or '')
        動 = (gd.get('動') or gd.get('動二') or '').lower()
        主 = _主容器(簿)
        物 = 簿.物號(標)
        讀者.t += 1
        t = 讀者.t
        ID = f'機動{句號}'
        if 動 in (_觸.get('增動詞') or []):
            簿.事實.append(('移轉', ID, t, '外', 主, 物, 數))
        elif 動 in (_觸.get('減動詞') or []):
            簿.事實.append(('移轉', ID, t, 主, '外', 物, 數))
        else:
            return '不歸'
        教材.註(簿, ID, '機率句', '機率')
        if 數列:
            _登數(讀者, 句號, 數列, [(f'{主}.{物}', 主, 標, '機率事件變動', ID)])
        return None
    return '不歸'

def _收集類別格(簿, 表) -> tuple[str | None, list[tuple[str, str]]]:
    物反 = {v: k for k, v in 簿.物.items()}
    總記 = 表.末(_域, _主鍵, '總格')
    總格 = 總記['註'] if 總記 else None
    總物號 = 總記['物號'] if 總記 else None
    加總子集 = set()
    for f in 簿.事實:
        if f[0] == '加總' and isinstance(f[4], list) and (len(f[4]) >= 2):
            if '.' in str(f[3]):
                總格 = 總格 or str(f[3])
                總物號 = 總物號 or str(f[3]).split('.', 1)[1]
                for 子 in f[4]:
                    加總子集.add(str(子))
    格序 = []
    見 = set()
    for f in 簿.事實:
        if f[0] == '量':
            格 = f'{f[3]}.{f[4]}'
            if 格 == 總格 or f[4] == 總物號:
                continue
            if 格 not in 見:
                見.add(格)
                格序.append((物反.get(f[4], f[4]), 格))
    for 子 in sorted(加總子集):
        if 子 not in 見 and '.' in 子:
            見.add(子)
            物號 = 子.split('.', 1)[1]
            格序.append((物反.get(物號, 物號), 子))
    return (總格, 格序)

def _解骰事件(事件文: str) -> tuple[str, int | None] | None:
    s = 事件文.strip()
    if re.match(_觸['骰事件_偶'], s):
        return ('偶', None)
    if re.match(_觸['骰事件_奇'], s):
        return ('奇', None)
    m = re.match(_觸['骰事件_大於'], s)
    if m:
        return ('大於', int(m.group('界')))
    m = re.match(_觸['骰事件_小於'], s)
    if m:
        return ('小於', int(m.group('界')))
    m = re.match(_觸['骰事件_至少'], s)
    if m:
        return ('至少', int(m.group('界')))
    m = re.match(_觸['骰事件_至多'], s)
    if m:
        return ('至多', int(m.group('界')))
    m = re.match(_觸['骰事件_單面'], s)
    if m:
        return ('單面', int(m.group('界')))
    return None

def 讀機率問(讀者, 問句: str):
    import 子表
    import 教材
    if not any((re.search(p, 問句) for p in _觸.get('題文') or [])):
        return '不歸'
    sim = 教材.模擬('機率')
    if sim is None:
        return '不歸'
    全 = _取原文(讀者, 問句)
    禁 = _查禁詞(全)
    if 禁:
        return 禁
    要百分 = bool(re.search(_觸['百分比問詞'], 問句))
    去頭 = re.sub(_觸['問句前綴'], '', 問句.strip(), count=1)
    if 去頭 == 問句.strip():
        return '不歸'
    核心 = re.sub(_觸['問句尾雜'], '', 去頭).strip()
    簿 = 讀者.簿
    表 = 子表.取(簿)
    幣記 = 表.末(_域, _主鍵, '硬幣')
    if 幣記:
        for p in _觸.get('問型_幣') or []:
            if re.match(p, 核心):
                return sim(讀者, {'模式': '直接', '有利值': 1, '總值': 2, '要百分': 要百分, '機率物名': _觸['可分物名'], '百分物名': _觸['百分物名']})
    骰記 = 表.末(_域, _主鍵, '骰面數')
    if 骰記:
        面數 = int(骰記['註'])
        for p in _觸.get('問型_骰') or []:
            m = re.match(p, 核心)
            if m:
                解 = _解骰事件(m.group('事'))
                if 解 is None:
                    return '【規則守門】骰子事件超出合法面數範圍'
                骰型, 界 = 解
                return sim(讀者, {'模式': '骰', '面數': 面數, '骰型': 骰型, '界': 界, '要百分': 要百分, '機率物名': _觸['可分物名'], '百分物名': _觸['百分物名']})
    總格, 候選們 = _收集類別格(簿, 表)
    if not 候選們:
        return '【規則守門】機率題缺少可辨識的樣本空間類別數量'
    全部格們 = [g for _, g in 候選們]
    for p in _觸.get('問型_補') or []:
        m = re.match(p, 核心)
        if m:
            命中 = _比對物(m.group('目'), 候選們)
            if len(命中) != 1:
                return f'【規則守門】補事件目標對到 {len(命中)} 個類別，無法唯一決定'
            return sim(讀者, {'模式': '補', '目標格': 命中[0], '總格': 總格, '全部格們': 全部格們, '要百分': 要百分, '機率物名': _觸['可分物名'], '百分物名': _觸['百分物名']})
    for p in _觸.get('問型_聯') or []:
        m = re.match(p, 核心)
        if m:
            中1 = _比對物(m.group('目一'), 候選們)
            中2 = _比對物(m.group('目二'), 候選們)
            if len(中1) != 1 or len(中2) != 1 or 中1[0] == 中2[0]:
                return '【規則守門】聯集事件目標無法唯一對應兩個相異類別'
            return sim(讀者, {'模式': '聯', '目標格們': [中1[0], 中2[0]], '總格': 總格, '全部格們': 全部格們, '要百分': 要百分, '機率物名': _觸['可分物名'], '百分物名': _觸['百分物名']})
    for p in _觸.get('問型_單') or []:
        m = re.match(p, 核心)
        if m:
            命中 = _比對物(m.group('目'), 候選們)
            if len(命中) != 1:
                return f'【規則守門】單事件目標對到 {len(命中)} 個類別，無法唯一決定'
            return sim(讀者, {'模式': '單', '目標格': 命中[0], '總格': 總格, '全部格們': 全部格們, '要百分': 要百分, '機率物名': _觸['可分物名'], '百分物名': _觸['百分物名']})
    return '不歸'
