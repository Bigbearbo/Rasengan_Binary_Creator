# -*- coding: utf-8 -*-
from __future__ import annotations
import ast
import json
import re
import operator
import random
from fractions import Fraction
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union
_詞庫候選名 = ('類別尺詞庫.jsonl', '命名槽位詞庫_v2.jsonl', '命名槽位詞庫.jsonl')
_樣板候選名 = ('類別尺樣板庫.jsonl', '命名化概念樣板庫_v2_86類_含資訊原語.jsonl', '命名化概念樣板庫_v2.jsonl')
_核心不准拒格 = {(0, 0), (0, 1), (1, 0)}
_二元算符 = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Mod: operator.mod}
_比較算符 = {ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge, ast.Eq: operator.eq, ast.NotEq: operator.ne}

def _找資料檔(檔名或候選: Union[str, Sequence[str]], 指定路徑: Optional[Union[str, Path]]=None) -> Path:
    if 指定路徑 is not None:
        路徑 = Path(指定路徑)
        if 路徑.is_file():
            return 路徑
        raise FileNotFoundError(f'找不到檔案：{路徑}')
    名們 = [檔名或候選] if isinstance(檔名或候選, str) else list(檔名或候選)
    目前 = Path(__file__).resolve().parent
    候選: List[Path] = []
    for 名 in 名們:
        候選.append(目前 / 名)
        候選.append(目前 / '英文階梯' / '概念表_分' / 名)
    for 上層 in 目前.parents:
        for 名 in 名們:
            候選.append(上層 / '英文階梯' / '概念表_分' / 名)
    for 路徑 in 候選:
        if 路徑.is_file():
            return 路徑
    raise FileNotFoundError(f'找不到 {名們}')

def _首字大寫(s: str) -> str:
    return s[0].upper() + s[1:] if s else s
_冠詞例外_A = {'one', 'once', 'unit', 'units', 'uniform', 'used', 'euro', 'university', 'useful', 'unique'}
_冠詞例外_AN = {'hour', 'hours', 'honest', 'honor', 'heir'}
_前綴非冠詞A = re.compile('\\b(?:Group|Team|Class|Option|Part|Plan|Type|Line|Box|Bag|Set|Shop|Store|Train|Pump|Pipe|Bus|Grade)\\s+A\\b')

def _修整英文表層語法(文: str, 複轉單正則: Optional[re.Pattern], 複轉單表: Dict[str, str]) -> str:
    if 複轉單正則 is not None:

        def _fix_one(m: re.Match) -> str:
            w = m.group(1)
            sing = 複轉單表.get(w.lower())
            if not sing:
                return m.group(0)
            if w[:1].isupper():
                sing = sing[:1].upper() + sing[1:]
            return '1 ' + sing
        文 = 複轉單正則.sub(_fix_one, 文)

    def _fix_a(m: re.Match) -> str:
        art, nxt = (m.group(1), m.group(2))
        prefix = 文[max(0, m.start() - 14):m.start(1) + 1]
        if art == 'A' and _前綴非冠詞A.search(prefix):
            return m.group(0)
        if nxt.lower() in _冠詞例外_A:
            return m.group(0)
        return ('An ' if art == 'A' else 'an ') + nxt

    def _fix_an(m: re.Match) -> str:
        art, nxt = (m.group(1), m.group(2))
        if nxt.lower() in _冠詞例外_AN:
            return m.group(0)
        return ('A ' if art == 'An' else 'a ') + nxt
    文 = re.sub('\\b(A|a)\\s+([AEIOUaeiou][A-Za-z]+)\\b', _fix_a, 文)
    文 = re.sub('\\b(An|an)\\s+([BCDFGJKLMNPQRSTVWXYZbcdfgjklmnpqrstvwxyz][A-Za-z]+)\\b', _fix_an, 文)
    return 文

def 格式化分數(v: Any) -> str:
    if isinstance(v, Fraction):
        return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'
    f = Fraction(str(v))
    return str(f.numerator) if f.denominator == 1 else f'{f.numerator}/{f.denominator}'

def _求值節點(node: ast.AST, 環境: Dict[str, Fraction]) -> Any:
    if isinstance(node, ast.Expression):
        return _求值節點(node.body, 環境)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return Fraction(str(node.value))
        raise ValueError(f'不支援常數型別：{node.value!r}')
    if isinstance(node, ast.Name):
        if node.id not in 環境:
            raise KeyError(f'未定義變數：{node.id}')
        return 環境[node.id]
    if isinstance(node, ast.UnaryOp):
        v = _求值節點(node.operand, 環境)
        if isinstance(node.op, ast.UAdd):
            return +v
        if isinstance(node.op, ast.USub):
            return -v
        raise ValueError(f'不支援一元運算：{type(node.op).__name__}')
    if isinstance(node, ast.BinOp):
        op_fn = _二元算符.get(type(node.op))
        if op_fn is None:
            raise ValueError(f'不支援二元運算：{type(node.op).__name__}')
        左 = _求值節點(node.left, 環境)
        右 = _求值節點(node.right, 環境)
        if isinstance(node.op, (ast.Div, ast.Mod)) and 右 == 0:
            raise ZeroDivisionError('除數為零')
        return op_fn(左, 右)
    if isinstance(node, ast.Compare):
        左 = _求值節點(node.left, 環境)
        for op, comp in zip(node.ops, node.comparators):
            op_fn = _比較算符.get(type(op))
            if op_fn is None:
                raise ValueError(f'不支援比較運算：{type(op).__name__}')
            右 = _求值節點(comp, 環境)
            if not op_fn(左, 右):
                return False
            左 = 右
        return True
    if isinstance(node, ast.BoolOp):
        if isinstance(node.op, ast.And):
            return all((bool(_求值節點(v, 環境)) for v in node.values))
        if isinstance(node.op, ast.Or):
            return any((bool(_求值節點(v, 環境)) for v in node.values))
        raise ValueError(f'不支援布林運算：{type(node.op).__name__}')
    raise ValueError(f'不支援語法節點：{type(node).__name__}')

def 求值算式(式串: str, 環境: Dict[str, Fraction]) -> Fraction:
    樹 = ast.parse(式串.strip(), mode='eval')
    果 = _求值節點(樹, 環境)
    if isinstance(果, bool):
        raise ValueError(f'算式不應回傳布林：{式串}')
    return Fraction(果)

def 驗證限制(限制們: Sequence[str], 環境: Dict[str, Fraction]) -> bool:
    for 條 in 限制們:
        樹 = ast.parse(條.strip(), mode='eval')
        try:
            if not bool(_求值節點(樹, 環境)):
                return False
        except ZeroDivisionError:
            return False
    return True

def 驗證答型(值: Fraction, 答型: str) -> bool:
    if 答型 == '正整數':
        return 值.denominator == 1 and 值 > 0
    if 答型 == '非負整數':
        return 值.denominator == 1 and 值 >= 0
    if 答型 == '正分數':
        return 值 > 0
    if 答型 == '非負分數':
        return 值 >= 0
    if 答型 == '機率':
        return Fraction(0) <= 值 <= Fraction(1)
    if 答型 == '拒':
        return True
    raise ValueError(f'未知答型：{答型}')

def _展開變數候選(定義: Any) -> List[int]:
    if isinstance(定義, list):
        if len(定義) == 2:
            return list(range(int(定義[0]), int(定義[1]) + 1))
        if len(定義) == 3:
            return list(range(int(定義[0]), int(定義[1]) + 1, int(定義[2])))
    if isinstance(定義, dict) and '選' in 定義:
        return [int(x) for x in 定義['選']]
    raise ValueError(f'無法解析變數範圍定義：{定義!r}')

def _偵測等號對(限制們: Sequence[str], 變數名集: set) -> List[Tuple[str, str]]:
    對們: List[Tuple[str, str]] = []
    for 條 in 限制們:
        樹 = ast.parse(條.strip(), mode='eval').body
        if isinstance(樹, ast.Compare) and len(樹.ops) == 1 and isinstance(樹.ops[0], ast.Eq) and isinstance(樹.left, ast.Name) and isinstance(樹.comparators[0], ast.Name) and (樹.left.id in 變數名集) and (樹.comparators[0].id in 變數名集):
            對們.append((樹.left.id, 樹.comparators[0].id))
    return 對們

class 命名化樣板引擎:

    def __init__(self, 詞庫路徑: Optional[Union[str, Path]]=None, 樣板路徑: Optional[Union[str, Path]]=None) -> None:
        self.詞庫路徑 = _找資料檔(_詞庫候選名, 詞庫路徑)
        self.樣板路徑 = _找資料檔(_樣板候選名, 樣板路徑)
        self.詞庫: Dict[str, List[Dict[str, Any]]] = {}
        self.樣板們: List[Dict[str, Any]] = []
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
        self._複轉單表: Dict[str, str] = {}
        for 類, 項們 in self.詞庫.items():
            for r in 項們:
                for sf, pf in (('單', '複'), ('A單', 'A複'), ('B單', 'B複'), ('總單', '總複'), ('成品單', '成品複'), ('物單', '物複'), ('上層單', '上層複')):
                    sv, pv = (r.get(sf), r.get(pf))
                    if sv and pv and (str(sv).lower() != str(pv).lower()):
                        self._複轉單表[str(pv).lower()] = str(sv).lower()
        if self._複轉單表:
            ordered_pl = sorted(self._複轉單表.keys(), key=len, reverse=True)
            self._複轉單正則 = re.compile('(?<![\\d.])\\b1\\s+(' + '|'.join((re.escape(k) for k in ordered_pl)) + ')\\b', re.I)
        else:
            self._複轉單正則 = None
        with self.樣板路徑.open('r', encoding='utf-8') as f:
            for 行 in f:
                行 = 行.strip()
                if not 行:
                    continue
                self.樣板們.append(json.loads(行))

    def 抽代數變數(self, 變數定義: Dict[str, Any], 限制們: Sequence[str], 衍生定義: Optional[Dict[str, str]], rng: random.Random, 最大嘗試: int=8000) -> Tuple[Dict[str, Fraction], Dict[str, str]]:
        候選表 = {k: _展開變數候選(v) for k, v in 變數定義.items()}
        等號對們 = _偵測等號對(限制們, set(候選表.keys()))
        交集表: Dict[Tuple[str, str], List[int]] = {}
        for a, b in 等號對們:
            交 = sorted(set(候選表[a]) & set(候選表[b]))
            if 交:
                交集表[a, b] = 交
        for _ in range(最大嘗試):
            環境: Dict[str, Fraction] = {k: Fraction(rng.choice(表)) for k, 表 in 候選表.items()}
            for (a, b), 交 in 交集表.items():
                共用 = Fraction(rng.choice(交))
                環境[a] = 共用
                環境[b] = 共用
            衍生槽: Dict[str, str] = {}
            ok = True
            for 鍵, 式 in (衍生定義 or {}).items():
                try:
                    val = 求值算式(式, 環境)
                    環境[鍵] = val
                    衍生槽[鍵] = 格式化分數(val)
                except Exception:
                    ok = False
                    break
            if not ok:
                continue
            if not 驗證限制(限制們, 環境):
                continue
            return (環境, 衍生槽)
        raise RuntimeError(f'抽樣失敗（超過 {最大嘗試} 次）：變數={變數定義} 限制={list(限制們)}')

    def _抽實體槽(self, rng: random.Random) -> Dict[str, str]:
        人A, 人B, 人C = rng.sample(self.詞庫['人物'], 3)
        地A = rng.choice(self.詞庫['地點'])
        物X = rng.choice(self.詞庫['物品'])
        容A = rng.choice(self.詞庫['容器'])
        集 = rng.choice(self.詞庫['集合組'])
        譜 = rng.choice(self.詞庫['食譜組'])
        交 = rng.choice(self.詞庫['交通'])
        擾 = rng.choice(self.詞庫['干擾句'])
        活 = rng.choice(self.詞庫['活動'])
        液 = rng.choice(self.詞庫['液體容器'])
        色 = rng.choice(self.詞庫['色球組'])
        商 = rng.choice(self.詞庫['商品'])
        return {'人物A': 人A['名'], '人物A主格': 人A['主格'], '人物A主格大': _首字大寫(人A['主格']), '人物A受格': 人A['受格'], '人物A所有格': 人A['所有格'], '人物B': 人B['名'], '人物B主格': 人B['主格'], '人物B主格大': _首字大寫(人B['主格']), '人物B受格': 人B['受格'], '人物B所有格': 人B['所有格'], '人物C': 人C['名'], '人物C主格': 人C['主格'], '人物C主格大': _首字大寫(人C['主格']), '人物C受格': 人C['受格'], '人物C所有格': 人C['所有格'], '地點A': 地A['名'], '地點A無冠': 地A['無冠'], '地點A介': 地A['介詞'], '地點A介大': _首字大寫(地A['介詞']), '物品X單': 物X['單'], '物品X複': 物X['複'], '容器A單': 容A['單'], '容器A複': 容A['複'], '集合A單': 集['A單'], '集合A複': 集['A複'], '集合B單': 集['B單'], '集合B複': 集['B複'], '集合總單': 集['總單'], '集合總複': 集['總複'], '食譜材料': 譜['材料'], '食譜單位': 譜['單位'], '食譜成品單': 譜['成品單'], '食譜成品複': 譜['成品複'], '交通名': 交['名'], '交通動詞': 交['動詞'], '干擾句': 擾['文'], '活動A': 活['名'], '液體容器A': 液['名'], '色A': 色['A色'], '色B': 色['B色'], '色物單': 色['物單'], '色物複': 色['物複'], '商品A': 商['名']}

    def 生成同表組(self, 樣板: Dict[str, Any], 組編號: str, rng: random.Random, 邊界定義: Optional[Dict[str, Any]]=None, 指定S: Optional[Sequence[int]]=None) -> List[Dict[str, Any]]:
        實體 = self._抽實體槽(rng)
        變數表 = dict(樣板.get('變數', {}))
        衍生表 = dict(樣板.get('衍生', {}))
        if 邊界定義 is not None:
            for k, v in 邊界定義.get('變數覆寫', {}).items():
                變數表[k] = v
            for k, v in 邊界定義.get('衍生覆寫', {}).items():
                衍生表[k] = v
            限制們 = list(邊界定義.get('限制', []))
            應拒 = 邊界定義.get('期望') == '拒'
            答式 = str(邊界定義.get('答', '')) if not 應拒 else ''
            答型 = str(邊界定義.get('答型', 樣板.get('答型', '正分數'))) if not 應拒 else '拒'
            拒因 = str(邊界定義.get('拒因', '')) if 應拒 else ''
            抽樣型 = '邊界'
            邊界名 = str(邊界定義.get('名', '邊界'))
        else:
            限制們 = list(樣板.get('限制', []))
            應拒 = bool(樣板.get('應拒', False))
            答式 = str(樣板.get('答', '')) if not 應拒 else ''
            答型 = str(樣板.get('答型', '正分數')) if not 應拒 else '拒'
            拒因 = str(樣板.get('拒因', '')) if 應拒 else ''
            抽樣型 = '正常'
            邊界名 = ''
        環境, 衍生槽 = self.抽代數變數(變數表, 限制們, 衍生表, rng)
        數槽 = {k: 格式化分數(環境[k]) for k in 變數表.keys()}
        全數槽 = {**數槽, **衍生槽}
        槽 = {**實體, **全數槽}
        if 應拒:
            標答 = '拒'
        else:
            答值 = 求值算式(答式, 環境)
            if not 驗證答型(答值, 答型):
                raise RuntimeError(f"標答違反答型 {答型}：{樣板['模板名']} 變數={數槽} 答={答值}")
            標答 = 格式化分數(答值)
        事實表 = '\n'.join((行.format(**槽) for 行 in 樣板.get('事實表模板', []))) if not 應拒 else ''
        C階 = int(樣板['C'])
        說法表: Dict[str, str] = 樣板.get('說法', {})
        目標S = [str(s) for s in 指定S] if 指定S is not None else sorted(說法表.keys(), key=int)
        產出: List[Dict[str, Any]] = []
        for s_str in 目標S:
            if s_str not in 說法表:
                continue
            S階 = int(s_str)
            產出.append({'同表組': 組編號, '模板名': 樣板['模板名'], '類名': 樣板['模板名'], '資訊原語': 樣板.get('資訊原語', []), '概念': 樣板['概念'], '抽樣型': 抽樣型, '邊界名': 邊界名, 'C': C階, 'S': S階, '格': f'C{C階}×S{S階}', '層級': f'C{C階}×S{S階}', '核心不准拒': 抽樣型 == '正常' and (not 應拒) and ((C階, S階) in _核心不准拒格), '題目': _修整英文表層語法(說法表[s_str].format(**槽), self._複轉單正則, self._複轉單表), '題': _修整英文表層語法(說法表[s_str].format(**槽), self._複轉單正則, self._複轉單表), '變數值': dict(數槽), '衍生值': dict(衍生槽), '限制': 限制們, '答式': 答式, '答型': 答型, '標答': 標答, '答': 標答, '應拒': 應拒, '拒因': 拒因, '事實表': 事實表})
        return 產出

    def 生成類別尺(self, 每類正常組數: int=10, 每邊界組數: int=2, 種子: int=42, 模板名: Optional[str]=None, 指定S: Optional[Sequence[int]]=None) -> List[Dict[str, Any]]:
        rng = random.Random(種子)
        全題: List[Dict[str, Any]] = []
        序 = 0
        for 樣 in self.樣板們:
            if 模板名 and 樣['模板名'] != 模板名:
                continue
            for g in range(1, 每類正常組數 + 1):
                for 題 in self.生成同表組(樣, f"{樣['模板名']}-N{g:02d}", rng, None, 指定S):
                    序 += 1
                    題['題號'] = f'尺-{序:05d}'
                    全題.append(題)
            for bi, 邊 in enumerate(樣.get('邊界', []), 1):
                for g in range(1, 每邊界組數 + 1):
                    for 題 in self.生成同表組(樣, f"{樣['模板名']}-B{bi}-{g:02d}", rng, 邊, 指定S):
                        序 += 1
                        題['題號'] = f'尺-{序:05d}'
                        全題.append(題)
        return 全題

    def 量測類別尺(self, 解題函式: Callable[[str], Tuple[str, Optional[Fraction]]], 每類正常組數: int=10, 每邊界組數: int=2, 種子: int=42, 模板名: Optional[str]=None) -> Dict[str, Any]:
        題們 = self.生成類別尺(每類正常組數=每類正常組數, 每邊界組數=每邊界組數, 種子=種子, 模板名=模板名)
        類別表: Dict[str, Dict[str, Any]] = {}
        for 題 in 題們:
            類 = 題['模板名']
            桶 = 類別表.setdefault(類, {'正常': {'對': 0, '錯': 0, '拒': 0}, '邊界': {'該答答對': 0, '該答答錯': 0, '該答拒答': 0, '該拒拒住': 0, '該拒誤答': 0}, '錯例': []})
            判, 值 = 解題函式(題['題目'])
            應拒 = 題['應拒']
            if 題['抽樣型'] == '正常':
                if 應拒:
                    if 判 == '拒':
                        桶['正常']['對'] += 1
                    else:
                        桶['正常']['錯'] += 1
                        桶['錯例'].append((題['題號'], 題['S'], 題['題目'], '拒', 格式化分數(值)))
                elif 判 == '拒':
                    桶['正常']['拒'] += 1
                elif 值 == Fraction(題['標答']):
                    桶['正常']['對'] += 1
                else:
                    桶['正常']['錯'] += 1
                    桶['錯例'].append((題['題號'], 題['S'], 題['題目'], 題['標答'], 格式化分數(值)))
            elif 應拒:
                if 判 == '拒':
                    桶['邊界']['該拒拒住'] += 1
                else:
                    桶['邊界']['該拒誤答'] += 1
                    桶['錯例'].append((題['題號'], 題['邊界名'], 題['題目'], '拒', 格式化分數(值)))
            elif 判 == '拒':
                桶['邊界']['該答拒答'] += 1
            elif 值 == Fraction(題['標答']):
                桶['邊界']['該答答對'] += 1
            else:
                桶['邊界']['該答答錯'] += 1
                桶['錯例'].append((題['題號'], 題['邊界名'], 題['題目'], 題['標答'], 格式化分數(值)))
        return {'總題數': len(題們), '類別': 類別表}

    def 生成題組(self, 每模板組數: int=10, 種子: int=1219, 含邊界: bool=False, 每邊界組數: int=0, 模板名: Optional[str]=None, 指定S: Optional[Sequence[int]]=None) -> List[Dict[str, Any]]:
        邊數 = 每邊界組數 if 含邊界 else 0
        return self.生成類別尺(每類正常組數=每模板組數, 每邊界組數=邊數, 種子=種子, 模板名=模板名, 指定S=指定S)
命名化樣板引擎v2 = 命名化樣板引擎
命名化樣板引擎v3 = 命名化樣板引擎
