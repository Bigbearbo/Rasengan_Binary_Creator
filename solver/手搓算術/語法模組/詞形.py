# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
import sys
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional, Set, Union
_預設表檔名 = '詞形.jsonl'
_空白正規 = re.compile('\\s+')
_關 = ('0', 'false', 'False')
_這裡 = Path(__file__).resolve().parent

def _找概念表路徑(指定路徑: Optional[Union[str, Path]]=None) -> Path:
    if 指定路徑 is not None:
        路徑 = Path(指定路徑)
        if 路徑.is_file():
            return 路徑
        raise FileNotFoundError(f'找不到指定的詞形概念表：{路徑}')
    路徑 = _這裡 / _預設表檔名
    if 路徑.is_file():
        return 路徑
    raise FileNotFoundError(f'找不到詞形概念表 {路徑}')

def _正規詞(詞: str) -> str:
    return _空白正規.sub(' ', 詞.strip()).lower()

@lru_cache(maxsize=1)
def _字典():
    p = str(_這裡 / '語形')
    if p not in sys.path:
        sys.path.append(p)
    import 還原
    return 還原

@lru_cache(maxsize=1)
def _wn():
    try:
        from 詞網帳 import wn
        wn.synsets('give', pos='v')
        return wn
    except Exception:
        return None
_形名 = {'現在三單': '三', '過去': '過', '過去或過去分詞': '過', '過去分詞': '分', '進行': '進', '原形': '原', '過去或原形': '原'}

class 詞形庫:

    def __init__(self, 概念表路徑: Optional[Union[str, Path]]=None) -> None:
        self.路徑 = _找概念表路徑(概念表路徑)
        self.不規則名詞: Dict[str, dict] = {}
        self.不變名詞: Set[str] = set()
        self.非動詞名詞: Set[str] = set()
        self.不規則動詞: Dict[str, dict] = {}
        self.靜音e動詞: Set[str] = set()
        self.非變化保護詞: Set[str] = set()
        self.多義表: Dict[str, List[str]] = {}
        self.母音: Set[str] = set()
        self.雙寫子音: Set[str] = set()
        self.噝音尾: List[str] = []
        self.名詞規則: List[dict] = []
        self.動詞規則: List[dict] = []
        self.變化例外: Dict[str, Dict[str, str]] = {}
        self._載入()

    def _載入(self) -> None:
        with self.路徑.open('r', encoding='utf-8') as 檔:
            for 原始行 in 檔:
                行 = 原始行.strip()
                if not 行:
                    continue
                資料 = json.loads(行)
                組別 = 資料['組別']
                if 組別 == '不規則名詞':
                    詞形 = 資料['詞形'].lower()
                    多義 = bool(資料.get('多義', False))
                    義項 = list(資料.get('義項', []))
                    self.不規則名詞[詞形] = {'幹': 資料['幹'].lower(), '多義': 多義, '義項': 義項}
                    if 多義 and 義項:
                        self.多義表[詞形] = 義項
                elif 組別 == '不變名詞':
                    self.不變名詞.update((c.lower() for c in 資料['詞形']))
                elif 組別 == '非動詞名詞':
                    self.非動詞名詞.update((c.lower() for c in 資料['詞形']))
                elif 組別 == '不規則動詞':
                    原形 = 資料['原形'].lower()
                    多義詞表 = 資料.get('多義詞', {})
                    for 變 in 資料['變化']:
                        鍵 = 變.lower()
                        義項 = list(多義詞表.get(鍵, []))
                        self.不規則動詞[鍵] = {'原形': 原形, '多義': bool(義項), '義項': 義項}
                        if 義項:
                            self.多義表[鍵] = 義項
                elif 組別 == '靜音e動詞':
                    self.靜音e動詞.update((c.lower() for c in 資料['原形清單']))
                elif 組別 == '非變化保護詞':
                    self.非變化保護詞.update((c.lower() for c in 資料['詞形']))
                elif 組別 == '音韻設定':
                    self.母音.update((c.lower() for c in 資料.get('母音', [])))
                    self.雙寫子音.update((c.lower() for c in 資料.get('雙寫子音', [])))
                    self.噝音尾 = [c.lower() for c in 資料.get('噝音尾', [])]
                elif 組別 == '名詞規則':
                    self.名詞規則.append(資料)
                elif 組別 == '動詞規則':
                    self.動詞規則.append(資料)
                elif 組別 == '變化例外':
                    self.變化例外.update(資料['表'])

    def _表(self):
        return _字典().表()

    def _名詞目(self, w: str) -> bool:
        if w in self._表()['_名原']:
            return True
        W = _wn()
        return bool(W is not None and any((l.name().lower() == w for s in W.synsets(w, 'n') for l in s.lemmas())))

    def _動詞目(self, w: str) -> bool:
        return w in self._表()['_動原'] or w in self.靜音e動詞

    def _功能詞(self, w: str) -> bool:
        return w in self._表()['_功能']

    def _字典認得(self, w: str) -> bool:
        t = self._表()
        if w in t['_名原'] or w in t['_動原'] or w in t['_功能'] or (w in t['名詞例外']) or (w in t['動詞例外']):
            return True
        W = _wn()
        return bool(W is not None and W.synsets(w))

    def _名詞候選(self, 淨: str) -> List[str]:
        out: List[str] = []
        if 淨.endswith('men') and len(淨) >= 5:
            out.append(淨[:-3] + 'man')
        if len(淨) < 3 or not 淨.endswith('s') or 淨.endswith(('ss', 'us', 'is')):
            return out
        out.append(淨[:-1])
        if 淨.endswith('es'):
            st = 淨[:-2]
            if any((st.endswith(噝) for 噝 in self.噝音尾)) or st.endswith(('o', 's')):
                out.append(st)
                if len(st) >= 3 and st[-1] == st[-2] and (st[-1] in self.噝音尾):
                    out.append(st[:-1])
        if 淨.endswith('ies'):
            out.append(淨[:-3] + 'y')
        if 淨.endswith('ves'):
            out += [淨[:-3] + 'f', 淨[:-3] + 'fe']
        return out

    def 查詞形(self, 詞: str) -> Optional[dict]:
        if not isinstance(詞, str):
            return None
        淨 = _正規詞(詞)
        m = re.fullmatch('([a-z]+(?:[- ][a-z]+)*[- ])([a-z]+)', 淨)
        if m:
            尾 = self.查詞形(m.group(2))
            return dict(尾, 詞=淨, 幹=m.group(1) + 尾['幹'])
        if not 淨 or not 淨.isalpha():
            return None

        def 果(幹, 來源, 多義=None):
            義項 = list(self.多義表.get(淨, [])) if 多義 is None else 多義
            return {'詞': 淨, '幹': 幹, '多義': bool(義項), '義項': 義項, '來源': 來源}
        if 淨 in self.不規則名詞:
            條目 = self.不規則名詞[淨]
            if not self._功能詞(淨):
                return 果(條目['幹'], '不規則名詞表', list(條目['義項']))
            return 果(淨, '功能詞', list(條目['義項']))
        t = self._表()
        if 淨 in self.不變名詞 or 淨 in t['_同形'] or 淨 in t['獨立名詞'] or self._功能詞(淨):
            return 果(淨, '不變名詞表')
        if 淨 in t['名詞例外']:
            return 果(t['名詞例外'][淨][0], 'WordNet例外')
        候 = [c for c in self._名詞候選(淨) if c != 淨 and self._名詞目(c)]
        if 候:
            return 果(next((c for c in 候 if not _只是名字(c)), 候[0]) if len(候) > 1 else 候[0], '規則＋詞目')
        if self._名詞目(淨) or self._字典認得(淨):
            return 果(淨, '原詞')
        for 規則 in self.名詞規則:
            類型, 尾, 替換 = (規則['類型'], 規則['尾'], 規則['替換'])
            if len(淨) < int(規則.get('最小長度', 1)) or not 淨.endswith(尾):
                continue
            前段 = 淨[:-len(尾)]
            if 類型 == '子音加ies':
                if 前段 and 前段[-1] not in self.母音:
                    return 果(前段 + 替換, f'規則:{類型}')
            elif 類型 == '噝音加es':
                if any((前段.endswith(噝) for 噝 in self.噝音尾)):
                    return 果(前段 + 替換, f'規則:{類型}')
            elif 類型 == '一般加s':
                if any((淨.endswith(排) for 排 in 規則.get('排除雙尾', []))):
                    continue
                return 果(前段 + 替換, f'規則:{類型}')
        return 果(淨, '原詞')

    def 幹(self, 詞: str) -> Optional[str]:
        果 = self.查詞形(詞)
        return None if 果 is None else 果['幹']

    def 同幹(self, 甲: str, 乙: str) -> bool:
        甲幹, 乙幹 = (self.幹(甲), self.幹(乙))
        return 甲幹 is not None and 乙幹 is not None and (甲幹 == 乙幹)

    def _雙寫(self, lem: str) -> bool:
        母 = self.母音
        return len(lem) >= 3 and lem[-1] not in 母 | {'w', 'x', 'y'} and (lem[-2] in 母) and (lem[-3] not in 母) and (len(re.findall('[aeiou]+', lem)) == 1)

    @property
    def _不規則反查(self) -> dict:
        if not hasattr(self, '_反'):
            out: dict = {}
            兩: dict = {}
            for form, xs in self._表()['動詞例外'].items():
                for x in xs:
                    d = out.setdefault(x['原形'], {})
                    f = x['形']
                    if f == '過去或過去分詞' and (not form.endswith(('s', 'ing'))):
                        兩.setdefault(x['原形'], []).append(form)
                    elif f == '過去':
                        d.setdefault('過', form)
                    elif f == '過去分詞':
                        d.setdefault('分', form)
                    elif f == '現在三單':
                        d.setdefault('三', form)
                    elif f == '進行':
                        d.setdefault('進', form)
            for l, fs in 兩.items():
                分 = [f for f in fs if re.search('(?:n|ne|en)$', f)]
                過 = [f for f in fs if f not in 分]
                out[l].setdefault('過', (過 or fs)[0])
                out[l].setdefault('分', (分 or 過 or fs)[0])
            for l, d in self.變化例外.items():
                out.setdefault(l, {}).update(d)
            self._反 = out
        return self._反

    def 第三稱(self, lem: str) -> str:
        if '三' in self.變化例外.get(lem, {}):
            return self.變化例外[lem]['三']
        if re.search('[^aeiou]y$', lem):
            return lem[:-1] + 'ies'
        return lem + ('es' if re.search('(?:s|sh|ch|x|z|o)$', lem) else 's')

    @staticmethod
    def _例形(例: dict, w: str) -> str:
        if 例['形'] in ('過去或過去分詞', '過去或原形') and w.endswith(('s', 'ing')):
            return '進' if w.endswith('ing') else '三'
        return _形名.get(例['形'], '過')

    def _規則過去(self, lem: str) -> str:
        if lem.endswith('e'):
            return lem + 'd'
        if re.search('[^aeiou]y$', lem):
            return lem[:-1] + 'ied'
        return lem + (lem[-1] if self._雙寫(lem) else '') + 'ed'

    def _規則進行(self, lem: str) -> str:
        if lem.endswith('ie'):
            return lem[:-2] + 'ying'
        if lem.endswith('e') and (not lem.endswith(('ee', 'ye', 'oe'))):
            return lem[:-1] + 'ing'
        return lem + (lem[-1] if self._雙寫(lem) else '') + 'ing'

    def 動詞變化(self, lem: str) -> dict:
        lem = lem.lower()
        ir = self._不規則反查.get(lem, {})
        過 = ir.get('過') or (lem if lem in self._表()['_同過'] else self._規則過去(lem))
        return {'原': lem, '三': ir.get('三') or self.第三稱(lem), '過': 過, '分': ir.get('分') or 過, '進': ir.get('進') or self._規則進行(lem)}

    def _形(self, lem: str, w: str) -> str:
        if lem == w:
            return '原'
        v = self.動詞變化(lem)
        預設 = '進' if w.endswith('ing') else '三' if w.endswith('s') else '過'
        return next((k for k in ('三', '過', '進', '分') if v[k] == w), 預設)

    def _生字候選(self, w: str) -> List[tuple]:
        out = []
        if w.endswith('ies') and len(w) > 4:
            out.append((w[:-3] + 'y', '三'))
        if w.endswith('es') and len(w) > 3:
            out.append((w[:-2], '三'))
        if w.endswith('s') and (not w.endswith(('ss', 'us', 'is'))) and (len(w) > 3):
            out.append((w[:-1], '三'))
        if w.endswith('ied') and len(w) > 4:
            out.append((w[:-3] + 'y', '過'))
        if w.endswith('ed') and len(w) > 4:
            st = w[:-2]
            if len(st) >= 3 and st[-1] == st[-2]:
                out.append((st[:-1], '過'))
            out += [(st, '過'), (st + 'e', '過')]
        if w.endswith('ing') and len(w) > 5:
            st = w[:-3]
            if len(st) >= 3 and st[-1] == st[-2]:
                out.append((st[:-1], '進'))
            out += [(st, '進'), (st + 'e', '進')]
            if st.endswith('y'):
                out.append((st[:-1] + 'ie', '進'))
        ok = []
        for lem, f in out:
            if self.動詞變化(lem)[f] == w and (lem, f) not in ok:
                ok.append((lem, f))
        return ok

    def 查動詞(self, 詞: str) -> Optional[dict]:
        if not isinstance(詞, str):
            return None
        淨 = _正規詞(詞)
        if not 淨 or not 淨.isalpha():
            return None

        def 果(原形, 形, 來源, 義項=None):
            義項 = list(self.多義表.get(淨, [])) if 義項 is None else 義項
            return {'詞': 淨, '原形': 原形, '形': 形, '多義': bool(義項), '義項': 義項, '來源': 來源}
        if 淨 in self.不規則動詞:
            條目 = self.不規則動詞[淨]
            return 果(條目['原形'], self._形(條目['原形'], 淨), '不規則動詞表', list(條目['義項']))
        if 淨 in self.非動詞名詞:
            return None
        if 淨 in self.非變化保護詞:
            return 果(淨, '原', '非變化保護表')
        t = self._表()
        例 = [a for a in t['動詞例外'].get(淨, [])]
        字典規則 = [(l, _形名.get(f, '原')) for 類, l, f, _ in _字典()._候選(淨) if 類 == 'v' and l != 淨 and self._動詞目(l)]
        候 = [l for l, _ in 字典規則]
        for 規則 in self.動詞規則:
            尾 = 規則['尾']
            if len(淨) < int(規則.get('最小長度', 1)) or not 淨.endswith(尾):
                continue
            前段 = 淨[:-len(尾)]
            候.append(前段 + 規則['替換'])
            if 規則.get('補e字元'):
                候.append(前段 + 規則['補e字元'])
            if 規則['類型'] in ('去ed', '去ing') and len(前段) >= 3 and (前段[-1] == 前段[-2]):
                候.append(前段[:-1])
        for c in dict.fromkeys(候):
            if c and c != 淨 and self._動詞目(c) and (淨 in self.動詞變化(c).values()):
                return 果(c, self._形(c, 淨), '規則＋詞目')
        if self._功能詞(淨):
            return 果(例[0]['原形'], self._例形(例[0], 淨), 'WordNet例外') if 例 else None
        if self._動詞目(淨):
            return 果(淨, '原', '動詞原形')
        if 例:
            return 果(例[0]['原形'], self._例形(例[0], 淨), 'WordNet例外')
        if 字典規則:
            return 果(字典規則[0][0], 字典規則[0][1], '規則＋詞目')
        W = _wn()
        if W is not None:
            m = W.morphy(淨, 'v')
            if m and (m == 淨 or self._動詞目(m) or any((l.count() for s in W.synsets(m, 'v') for l in s.lemmas() if l.name() == m))):
                return 果(m, self._形(m, 淨), 'WordNet')
            if m and m != 淨 and 淨.endswith(('ed', 'ing')) and (not W.morphy(淨, 'n')) and (not W.morphy(淨, 'a')) and (淨 in self.動詞變化(m).values()):
                return 果(m, self._形(m, 淨), 'WordNet')
        if self._字典認得(淨):
            return None
        if os.environ.get('詞形生字', '1') in _關:
            return None
        c = self._生字候選(淨)
        if c:
            return 果(c[0][0], c[0][1], '生字構詞')
        return 果(淨, '原', '生字') if len(淨) >= 3 else None

    def 動詞原形(self, 詞: str) -> Optional[str]:
        果 = self.查動詞(詞)
        return None if 果 is None else 果['原形']

    def 查多義(self, 詞: str) -> Optional[List[str]]:
        if not isinstance(詞, str):
            return None
        義項 = self.多義表.get(_正規詞(詞))
        return list(義項) if 義項 else None
_預設庫: Optional[詞形庫] = None

def _取預設庫() -> 詞形庫:
    global _預設庫
    if _預設庫 is None:
        _預設庫 = 詞形庫()
    return _預設庫

@lru_cache(maxsize=8192)
def 幹(詞: str) -> Optional[str]:
    return _取預設庫().幹(詞)

def 單(字: str) -> str:
    *前, 頭 = (字 or '').strip().lower().split() or ['']
    return ' '.join([*前, 頭 and (幹(頭) or 頭)])

def 同幹(甲: str, 乙: str) -> bool:
    return 幹(甲) is not None and 幹(甲) == 幹(乙)

def _只是名字(詞: str) -> bool:
    wn = _wn()
    條 = [n for x in wn.synsets(詞, 'n') for n in x.lemma_names() if n.lower() == 詞] if wn else []
    return bool(條) and all((n[:1].isupper() for n in 條))

@lru_cache(maxsize=8192)
def 查動詞(詞: str) -> Optional[dict]:
    return _取預設庫().查動詞(詞)

def 動詞原形(詞: str) -> Optional[str]:
    果 = 查動詞(詞)
    return None if 果 is None else 果['原形']

def 動詞還原(詞: str):
    果 = 查動詞(詞)
    return None if 果 is None else (果['原形'], 果['形'])

def 查詞形(詞: str) -> Optional[dict]:
    return _取預設庫().查詞形(詞)

def 查多義(詞: str) -> Optional[List[str]]:
    return _取預設庫().查多義(詞)

def 動詞變化(lem: str) -> dict:
    return _取預設庫().動詞變化(lem)

def 同形(lem: str, 形: str) -> str:
    return 動詞變化(lem).get(形, lem)

def 詞形們(w: str) -> set:
    x = 動詞還原(w)
    return {w.lower()} if not x else set(動詞變化(x[0]).values())

def 對齊(左: str, 右: str):
    a, b = ((左 or '').split(), (右 or '').split())
    if not a or not b:
        return None
    x, y = (動詞還原(a[0]), 動詞還原(b[0]))
    if not x or not y:
        return None
    return (' '.join([x[0]] + a[1:]), ' '.join([y[0]] + b[1:]))
if __name__ == '__main__':
    for w in sys.argv[1:] or ['daxes', 'daxed', 'daxing', 'gets', 'got', 'combined', 'added', 'including', 'this', 'during', 'morning', 'rent', 'james', 'mangoes', 'sizes', 'quizzes', 'cookies', 'apples']:
        print(w, '→ 動', 動詞還原(w), '｜名', 幹(w))
