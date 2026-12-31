# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
import 詞形

def _分(字: str):
    import 單位換算
    return 單位換算.倍(詞形.單(字.lower()), 'minute')

def _鐘(分: F) -> str:
    return f"{int(分) // 60 % 12 or 12}:{int(分) % 60:02d} {('p' if 分 >= 720 else 'a')}.m."

def _有(字, 用處: str) -> bool:
    from 基本.查 import 字的用處
    return 用處 in 字的用處(字.lower())

class _一句:

    def __init__(self, 句: str):
        from 接基本行 import 基本行
        from 基本.查 import 查行
        import 載入
        表 = 載入.表('時間速度讀者.json')
        self.句, self.料 = (句, 查行(list(基本行(句))))
        動位 = {int(v['位']): v['原形'] for v in self.料.動們 if v['位']}
        self.字們 = sorted({**{int(x['位']): x.get('原形') or x['原字'].lower() for x in self.料.卡.values() if x.get('位')}, **動位}.items())
        self.開始 = next((v for v in self.料.動們 if v['原形'] in 表['開始']), None)
        self.結束 = next((v for v in self.料.動們 if v['原形'] in 表['結束']), None)
        self.開始字, self.結束字 = ({*表['開始']}, {*表['結束'], 'over'})

    def 數(self, 號) -> F | None:
        n = next((n for n in self.料.全部('數') if n['跟'] == 號 and n['值'].replace('/', '').isdigit()), None)
        return n and F(n['值'])

    def 時段們(self) -> list:
        們 = [(c, self.數(c['號']), _分(c['原形'])) for c in self.料.卡.values() if c.get('型別') == '時間']
        return [(c, 幾 * F(倍)) for c, 幾, 倍 in 們 if 幾 is not None and 倍]

    def 幾點(self, 動) -> F | None:
        for 號 in self.料.誰(動['號'], '時'):
            午 = (self.料.卡.get(號) or {}).get('原字', '').lower()
            if 午[:2] in ('a.', 'p.') and (幾 := self.數(號)) is not None:
                return 幾 % 12 * 60 + (720 if 午[0] == 'p' else 0)
        return None

    def 多久(self) -> F | None:
        for v in self.料.動們:
            if _有(v['原形'], '持續多久'):
                們 = {*self.料.誰(v['號'], '受'), *self.料.誰(v['號'], '久'), *self.料.誰(v['號'], '量')}
                if len((中 := [分 for c, 分 in self.時段們() if c['號'] in 們])) == 1:
                    return 中[0]
        return None

    def 主(self, 動) -> dict:
        return self.料.卡.get((self.料.誰(動['號'], '主') or [''])[0]) or {}

    def 接在誰後面(self) -> tuple | None:
        起 = int(self.開始['位']) if self.開始 else -1
        隔 = next((位 for 位, w in self.字們 if 位 > 起 and _有(w, '過了多久')), None)
        中 = [(c, 分) for c, 分 in self.時段們() if 隔 is not None and 起 < int(c['位']) < 隔]
        後 = [w for 位, w in self.字們 if 隔 is not None and 位 > 隔]
        return (中[0][1], {*後}) if 起 >= 0 and len(中) == 1 and {*後} & (self.開始字 | self.結束字) else None

def 換(題: str) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題) or '.m.' not in 題 or ' after ' not in 題:
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    場們, 每場, 出, 換過 = ([], None, [], False)
    for s in 身:
        句 = _一句(s)
        if 句.開始 and (接 := 句.接在誰後面()):
            隔, 後 = 接
            前 = (場們[:1] if 'first' in 後 else 場們[1:2] if 'second' in 後 else 場們[-1:]) or [None]
            長 = 前[0] and (前[0]['長'] if 前[0]['長'] is not None else 每場)
            止 = 前[0] and (前[0]['起'] if not 後 & 句.結束字 else 前[0]['止'] if 前[0]['止'] is not None else 前[0]['起'] + 長 if None not in (前[0]['起'], 長) else None)
            if 止 is None or (止 + 隔).denominator != 1 or 止 + 隔 >= 1440:
                return 題
            主, 動, 幾 = (句.主(句.開始), 句.開始, len(場們) + 1)
            名 = 主['原字'] if 主.get('型別') and (not 句.料.是代(主.get('號', ''))) else 場們[0]['名'].split()[-1]
            叫 = f"the {('second', 'third', 'fourth')[幾 - 2]} {名}" if 2 <= 幾 <= 4 else ''
            if not 叫 or not 名:
                return 題
            場們.append({'名': 名, '叫': 叫, '起': 止 + 隔, '長': None, '止': None})
            出.append(f"T{叫[1:]} {動['原字']} at {_鐘(止 + 隔)}")
            換過 = True
            continue
        出.append(s)
        久 = 句.多久()
        止點 = 句.幾點(句.結束) if 句.結束 else None
        if 句.開始 and (點 := 句.幾點(句.開始)) is not None:
            主 = 句.主(句.開始)
            if 場們 and 句.料.是代(主.get('號', '')):
                場們[-1]['起'] = 點
            else:
                場們.append({'名': 主.get('原字', ''), '叫': '', '起': 點, '長': 久, '止': 止點})
        elif 止點 is not None:
            if 場們:
                場們[-1]['止'] = 止點
            else:
                場們.append({'名': 句.主(句.結束).get('原字', ''), '叫': '', '起': None, '長': None, '止': 止點})
        elif 久 is not None:
            if any((n['值'] == 'each' for n in 句.料.全部('數'))):
                每場 = 久
            elif 場們:
                場們[-1]['長'] = 久
            else:
                場們.append({'名': next((句.主(v).get('原字', '') for v in 句.料.動們), ''), '叫': '', '起': None, '長': 久, '止': None})
    if not 換過 or not 場們[0]['名']:
        return 題
    return ' '.join([*出, _問哪一場(問, 場們)])

def _問哪一場(問: str, 場們: list) -> str:
    if len(場們) != 2:
        return 問
    字們 = [(位, w) for 位, w in _一句(問).字們]
    這 = next((i for i, (_, w) in enumerate(字們) if _有(w, '後面那個')), None)
    if 這 is None:
        return 問
    起 = 問.lower().rfind('the ', 0, 字們[這][0])
    迄 = 字們[這][0] + len(字們[這][1])
    for 位, w in 字們[這 + 1:這 + 2]:
        if 位 == 迄 + 1 and w in ('one', 詞形.單(場們[1]['名'].lower())):
            迄 = 位 + len(w)
    return 問[:起] + 場們[1]['叫'] + 問[迄:] if 起 >= 0 else 問
