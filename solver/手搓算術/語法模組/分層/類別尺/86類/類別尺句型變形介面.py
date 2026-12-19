# -*- coding: utf-8 -*-
from __future__ import annotations
import importlib.util
import sys
from pathlib import Path
from typing import Any, Optional, Sequence, Union
_詞庫候選 = ('類別尺詞庫.jsonl', '命名槽位詞庫_正式87筆.jsonl', '命名槽位詞庫_v2.jsonl', '命名槽位詞庫.jsonl')
_樣板候選 = ('類別尺樣板庫.jsonl', '命名化概念樣板庫_v2_86類_含資訊原語.jsonl', '命名化概念樣板庫_v2.jsonl')
_句型庫候選 = ('通用句型變形樣板庫_v7_r2_全保施事.jsonl', '通用句型變形樣板庫_v7_大修版.jsonl')
_引擎候選 = ('命名化樣板引擎_v3_r2.py', '命名化樣板引擎_v3.py', '類別尺引擎.py')
_套用器候選 = ('句型變形套用器_v3.py',)

def _找檔案(候選名們: Sequence[str], 指定: Optional[Union[str, Path]]=None) -> Path:
    if 指定 is not None:
        p = Path(指定)
        if p.is_file():
            return p
        raise FileNotFoundError(f'找不到指定檔案：{p}')
    起點 = Path(__file__).resolve().parent
    for 根 in (起點, 起點.parent):
        for 名 in 候選名們:
            p = 根 / 名
            if p.is_file():
                return p
            for 子 in 根.glob(f'*/{名}'):
                if 子.is_file():
                    return 子
    raise FileNotFoundError(f'找不到任何候選檔：{候選名們}')

def _載入模組(名: str, 路徑: Path):
    spec = importlib.util.spec_from_file_location(名, str(路徑))
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[名] = mod
    spec.loader.exec_module(mod)
    return mod

class 類別尺句型變形介面:

    def __init__(self, 詞庫路徑: Optional[Union[str, Path]]=None, 樣板路徑: Optional[Union[str, Path]]=None, 句型庫路徑: Optional[Union[str, Path]]=None, 引擎路徑: Optional[Union[str, Path]]=None, 套用器路徑: Optional[Union[str, Path]]=None) -> None:
        self.詞庫路徑 = _找檔案(_詞庫候選, 詞庫路徑)
        self.樣板路徑 = _找檔案(_樣板候選, 樣板路徑)
        self.句型庫路徑 = _找檔案(_句型庫候選, 句型庫路徑)
        eng_mod = _載入模組('_ruler_engine_v3', _找檔案(_引擎候選, 引擎路徑))
        app_mod = _載入模組('_ruler_transform_v3', _找檔案(_套用器候選, 套用器路徑))
        self.引擎 = eng_mod.命名化樣板引擎(詞庫路徑=self.詞庫路徑, 樣板路徑=self.樣板路徑)
        self.套用器 = app_mod.通用句型變形套用器(self.句型庫路徑)

    def 生成題組(self, 每模板組數: int=2, 種子: int=1219, 含S2複合: bool=True, 每題最多複合: int=2, 排除類型: Optional[set[str]]=None, 僅從S0展開: bool=True) -> list[dict[str, Any]]:
        if 排除類型 is None:
            排除類型 = {'干擾句'}
        基線 = self.引擎.生成題組(每模板組數=每模板組數, 種子=種子)
        來源 = [q for q in 基線 if not 僅從S0展開 or q.get('S') == 0]
        產出: list[dict[str, Any]] = []
        for q in 來源:
            c_lvl = q.get('C', 0)
            原題 = str(q.get('題') or q.get('題目') or '')
            for v in self.套用器.套用單題(原題, 排除類型=排除類型):
                s_tag = v['變形階']
                層級 = f'C{c_lvl}×{s_tag}'
                產出.append({**q, '原題目': 原題, '題': v['變形後題目'], '題目': v['變形後題目'], '層級': 層級, '格': 層級, 'S': 1 if s_tag == 'S1' else 2, '變形ID': v['變形ID'], '變形類型': v['變形類型'], '變形階': s_tag})
            if 含S2複合:
                for v in self.套用器.展開複合變體(原題, 排除類型=排除類型, 最多筆數=每題最多複合):
                    層級 = f'C{c_lvl}×S2'
                    產出.append({**q, '原題目': 原題, '題': v['變形後題目'], '題目': v['變形後題目'], '層級': 層級, '格': 層級, 'S': 2, '變形ID': v['變形ID'], '變形類型': v['變形類型'], '變形階': 'S2'})
        return 產出
