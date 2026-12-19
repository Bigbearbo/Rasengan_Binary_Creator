# -*- coding: utf-8 -*-
from __future__ import annotations
import importlib.util
import json
import random
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union
_詞庫檔名 = '類別尺詞庫.jsonl'
_樣板檔名 = '類別尺樣板庫.jsonl'
_核心不准拒格 = {(0, 0), (0, 1), (1, 0)}

def _找資料檔(檔名: str, 指定路徑: Optional[Union[str, Path]]=None) -> Path:
    if 指定路徑 is not None:
        路徑 = Path(指定路徑)
        if 路徑.is_file():
            return 路徑
        raise FileNotFoundError(f'找不到檔案：{路徑}')
    目前 = Path(__file__).resolve().parent
    候選: List[Path] = [目前 / 檔名, 目前 / '英文階梯' / '概念表_分' / 檔名]
    for 上層 in 目前.parents:
        候選.append(上層 / '英文階梯' / '概念表_分' / 檔名)
    for 路徑 in 候選:
        if 路徑.is_file():
            return 路徑
    raise FileNotFoundError(f'找不到 {檔名}')

def _找因果模擬函式() -> Optional[Callable[[str], Any]]:
    目前 = Path(__file__).resolve().parent
    候選根: List[Path] = [目前] + list(目前.parents)
    for 根 in 候選根:
        for 子徑 in (根 / '因果模擬.py', 根 / 'solver' / '手搓算術' / '語法模組' / '因果模擬.py', 根 / 'exp_cde' / 't1_fixes' / 'mainline_repo' / 'solver' / '手搓算術' / '語法模組' / '因果模擬.py'):
            if 子徑.is_file():
                父 = str(子徑.parent)
                if 父 not in sys.path:
                    sys.path.insert(0, 父)
                spec = importlib.util.spec_from_file_location('主線_因果模擬', str(子徑))
                if spec and spec.loader:
                    mod = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(mod)
                    fn = getattr(mod, '模擬', None)
                    if callable(fn):
                        return fn
    return None

def _找G1分級函式() -> Optional[Callable[[str], Dict[str, Any]]]:
    目前 = Path(__file__).resolve().parent
    for 根 in [目前] + list(目前.parents):
        for 子徑 in (根 / '分級.py', 根 / 'exp_cde' / 'g1_granularity_ruler' / '分級.py'):
            if 子徑.is_file():
                spec = importlib.util.spec_from_file_location('螺旋_G1分級', str(子徑))
                if spec and spec.loader:
                    mod = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(mod)
                    fn = getattr(mod, '分級', None)
                    if callable(fn):
                        return fn
    return None

def _首字大寫(s: str) -> str:
    return s[0].upper() + s[1:] if s else s

def _格式化數值(v: Any) -> str:
    if isinstance(v, Fraction):
        return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'
    try:
        f = Fraction(str(v))
        return str(f.numerator) if f.denominator == 1 else f'{f.numerator}/{f.denominator}'
    except Exception:
        return str(v)

def _取模擬答(結果: Any) -> Optional[str]:
    if isinstance(結果, list) and len(結果) >= 1 and isinstance(結果[0], dict):
        結果 = 結果[0]
    if isinstance(結果, dict):
        if 結果.get('ok') is False or 結果.get('錯誤') or 結果.get('判') == '拒':
            return None
        for 鍵 in ('值', '答', '答案'):
            if 鍵 in 結果 and 結果[鍵] is not None:
                return _格式化數值(結果[鍵])
        return None
    if isinstance(結果, (list, tuple)) and len(結果) >= 1:
        if isinstance(結果[0], bool):
            return _格式化數值(結果[1]) if 結果[0] and len(結果) >= 2 and (結果[1] is not None) else None
        if 結果[0] is not None:
            return _格式化數值(結果[0])
        return None
    if 結果 is not None:
        return _格式化數值(結果)
    return None

class 命名化樣板引擎:

    def __init__(self, 詞庫路徑: Optional[Union[str, Path]]=None, 樣板路徑: Optional[Union[str, Path]]=None) -> None:
        self.詞庫路徑 = _找資料檔(_詞庫檔名, 詞庫路徑)
        self.樣板路徑 = _找資料檔(_樣板檔名, 樣板路徑)
        self.詞庫: Dict[str, List[Dict[str, Any]]] = {}
        self.樣板們: List[Dict[str, Any]] = []
        self._模擬函式: Optional[Callable[[str], Any]] = None
        self._G1函式: Optional[Callable[[str], Dict[str, Any]]] = None
        self._已查外部 = False
        self._載入()

    def _載入(self) -> None:
        with self.詞庫路徑.open('r', encoding='utf-8') as f:
            for 行 in f:
                行 = 行.strip()
                if not 行:
                    continue
                錄 = json.loads(行)
                類 = str(錄.get('類', '')).strip()
                if 類:
                    self.詞庫.setdefault(類, []).append(錄)
        with self.樣板路徑.open('r', encoding='utf-8') as f:
            for 行 in f:
                行 = 行.strip()
                if not 行:
                    continue
                self.樣板們.append(json.loads(行))

    def _確保外部(self) -> None:
        if self._已查外部:
            return
        self._已查外部 = True
        self._模擬函式 = _找因果模擬函式()
        self._G1函式 = _找G1分級函式()

    def _抽數值槽(self, 數型: str, rng: random.Random) -> Dict[str, Any]:
        if 數型 == '雙小整數':
            return {'n': rng.randint(6, 35), 'm': rng.randint(3, 18)}
        if 數型 == '大減小':
            m = rng.randint(3, 15)
            n = m + rng.randint(4, 25)
            return {'n': n, 'm': m}
        if 數型 == '三數移轉':
            k = rng.randint(2, 10)
            n = k + rng.randint(4, 20)
            m = rng.randint(5, 22)
            return {'n': n, 'm': m, 'k': k}
        if 數型 == '整倍組':
            倍 = rng.randint(2, 6)
            m = rng.randint(4, 15)
            return {'n': m * 倍, 'm': m}
        if 數型 == '每份整數':
            return {'n': rng.randint(3, 9), 'm': rng.randint(3, 12)}
        if 數型 == '比例整份':
            a = rng.randint(2, 5)
            b = rng.randint(2, 6)
            if a == b:
                b += 1
            份 = rng.randint(3, 10)
            return {'a': a, 'b': b, '份和': a + b, '總': (a + b) * 份}
        if 數型 == '縮放整組':
            倍 = rng.randint(2, 5)
            單位 = rng.randint(1, 3)
            b = rng.randint(2, 6)
            return {'a': 單位 * b, 'b': b, 'c': b * 倍}
        if 數型 == '速度組':
            return {'a': rng.choice([20, 30, 40, 45, 50, 60]), 'b': rng.randint(2, 6)}
        if 數型 == '折扣反推':
            p = rng.choice([10, 20, 25, 40, 50])
            原 = rng.choice([40, 60, 80, 100, 120, 160, 200])
            折率 = Fraction(100 - p, 100)
            現價 = 原 * 折率
            return {'p': p, '現價': _格式化數值(現價), '折率': _格式化數值(折率)}
        if 數型 == '分數反推':
            b = rng.choice([3, 4, 5, 6, 8])
            a = rng.randint(1, b - 1)
            份 = rng.randint(3, 10)
            return {'a': a, 'b': b, 'n': a * 份}
        return {'n': rng.randint(5, 25), 'm': rng.randint(2, 12)}

    def _抽實體槽(self, rng: random.Random) -> Dict[str, Any]:
        人A, 人B = rng.sample(self.詞庫['人物'], 2)
        地A = rng.choice(self.詞庫['地點'])
        物X = rng.choice(self.詞庫['物品'])
        容A = rng.choice(self.詞庫['容器'])
        集 = rng.choice(self.詞庫['集合組'])
        譜 = rng.choice(self.詞庫['食譜組'])
        交 = rng.choice(self.詞庫['交通'])
        擾 = rng.choice(self.詞庫['干擾句'])
        return {'人物A': 人A['名'], '人物A主格': 人A['主格'], '人物A主格大': _首字大寫(人A['主格']), '人物A受格': 人A['受格'], '人物A所有格': 人A['所有格'], '人物B': 人B['名'], '人物B主格': 人B['主格'], '人物B主格大': _首字大寫(人B['主格']), '地點A': 地A['名'], '地點A無冠': 地A['無冠'], '地點A介': 地A['介詞'], '地點A介大': _首字大寫(地A['介詞']), '物品X單': 物X['單'], '物品X複': 物X['複'], '容器A單': 容A['單'], '容器A複': 容A['複'], '集合A單': 集['A單'], '集合A複': 集['A複'], '集合B單': 集['B單'], '集合B複': 集['B複'], '集合總單': 集['總單'], '集合總複': 集['總複'], '食譜材料': 譜['材料'], '食譜單位': 譜['單位'], '食譜成品單': 譜['成品單'], '食譜成品複': 譜['成品複'], '交通名': 交['名'], '交通動詞': 交['動詞'], '干擾句': 擾['文']}

    def 生成同表組(self, 樣板: Dict[str, Any], 組編號: str, rng: random.Random, 指定S: Optional[Sequence[int]]=None, 驗證因果模擬: bool=True) -> List[Dict[str, Any]]:
        self._確保外部()
        實體 = self._抽實體槽(rng)
        數值 = self._抽數值槽(str(樣板.get('數型', '')), rng)
        槽 = {**實體, **數值}
        應拒 = bool(樣板.get('應拒', False))
        事實行們 = [行.format(**槽) for 行 in 樣板.get('事實表模板', [])]
        事實表 = '\n'.join(事實行們)
        標答: str = '拒'
        if not 應拒:
            if 驗證因果模擬 and self._模擬函式 is not None:
                算 = _取模擬答(self._模擬函式(事實表))
                if 算 is None:
                    raise RuntimeError(f"因果模擬求解失敗：{樣板['模板名']}\n{事實表}")
                標答 = 算
            else:
                標答 = ''
        C階 = int(樣板['C'])
        說法表: Dict[str, str] = 樣板.get('說法', {})
        目標S = [str(s) for s in 指定S] if 指定S is not None else sorted(說法表.keys(), key=int)
        產出: List[Dict[str, Any]] = []
        for s_str in 目標S:
            if s_str not in 說法表:
                continue
            S階 = int(s_str)
            題目 = 說法表[s_str].format(**槽)
            G1_C = None
            G1_S = None
            if self._G1函式 is not None:
                try:
                    g = self._G1函式(題目)
                    if isinstance(g, dict):
                        G1_C = g.get('C')
                        G1_S = g.get('S')
                except Exception:
                    pass
            產出.append({'同表組': 組編號, '模板名': 樣板['模板名'], '概念': 樣板['概念'], 'C': C階, 'S': S階, '格': f'C{C階}×S{S階}', '核心不准拒': not 應拒 and (C階, S階) in _核心不准拒格, 'G1_C': G1_C, 'G1_S': G1_S, '題目': 題目, '標答': 標答, '應拒': 應拒, '拒因': 樣板.get('拒因', ''), '事實表': 事實表, '命名槽位': {k: 槽[k] for k in ('人物A', '人物B', '地點A', '物品X複', '容器A單', '集合A複', '集合B複', '集合總複') if k in 槽}})
        return 產出

    def 生成題組(self, 模板名: Optional[str]=None, C: Optional[int]=None, S: Optional[int]=None, 每模板組數: int=3, 種子: int=42, 含應拒: bool=True, 驗證因果模擬: bool=True) -> List[Dict[str, Any]]:
        rng = random.Random(種子)
        候選 = []
        for 樣 in self.樣板們:
            if 模板名 and 樣['模板名'] != 模板名:
                continue
            if C is not None and int(樣['C']) != int(C):
                continue
            if not 含應拒 and bool(樣.get('應拒', False)):
                continue
            候選.append(樣)
        指定S = [S] if S is not None else None
        全題: List[Dict[str, Any]] = []
        序號 = 0
        for 樣 in 候選:
            for g in range(1, 每模板組數 + 1):
                組號 = f"{樣['模板名']}-G{g:02d}"
                組題 = self.生成同表組(樣, 組號, rng, 指定S=指定S, 驗證因果模擬=驗證因果模擬)
                for 題 in 組題:
                    序號 += 1
                    題['題號'] = f'命-{序號:04d}'
                    全題.append(題)
        return 全題
