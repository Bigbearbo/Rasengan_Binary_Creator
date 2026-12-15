# -*- coding: utf-8 -*-
import json
import os
import re
import sys
_夾 = os.path.dirname(os.path.abspath(__file__))
_專案 = os.path.normpath(os.path.join(_夾, '..', '..', '..'))
_帳路 = os.path.join(_夾, '字卡帳.jsonl')
_補丁檔 = os.path.join(_夾, '字卡帳補丁.json')
_領域補丁檔 = {'程式': os.path.join(_專案, '科目區', '程式語言', '詞', '字卡帳補丁.json')}
_快 = {}
_NLP = {}
_停同義 = {'be', 'have', 'do', 'get', 'make', 'become', 'go', 'come', 'take', 'give'}

def _讀帳():
    if '帳' not in _快:
        帳 = {}
        if os.path.exists(_帳路):
            for l in open(_帳路, encoding='utf-8', errors='replace'):
                if l.strip():
                    try:
                        x = json.loads(l)
                        帳[x['字']] = x
                    except (ValueError, KeyError, TypeError):
                        continue
        _快['帳'] = 帳
    return _快['帳']

def _追加(行):
    try:
        m = sys.modules.get('鎖追加')
        if m is None:
            import importlib.util
            p = os.path.join(_專案, '團隊系統', '鎖追加.py')
            spec = importlib.util.spec_from_file_location('鎖追加', p)
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            sys.modules['鎖追加'] = m
        m.追加(_帳路, 行)
    except Exception:
        with open(_帳路, 'ab') as f:
            f.write((行 + '\n').encode('utf-8'))

def _nlp():
    if 'n' not in _NLP:
        try:
            import spacy
            _NLP['n'] = spacy.load('en_core_web_sm')
        except Exception:
            _NLP['n'] = None
    return _NLP['n']

def _wn():
    if 'w' not in _NLP:
        try:
            from nltk.corpus import wordnet as wn
            wn.synsets('dog')
            _NLP['w'] = wn
        except Exception:
            _NLP['w'] = None
    return _NLP['w']

def _算(字):
    wn = _wn()
    n = _nlp()
    if wn is None and n is None:
        return ({'字': 字, '原形': 字, '詞性': None, '形原': 字, '同義': []}, False)
    詞性, 原 = (None, None)
    if n is not None:
        t = n(字)[0]
        詞性 = t.pos_
        if t.lemma_ and t.lemma_.lower() != 字:
            原 = t.lemma_.lower()
    if wn is not None:
        if 原 is None or not wn.synsets(原):
            for p in ('a', 'v', 'n', 'r'):
                m = wn.morphy(字, p)
                if m:
                    原 = m
                    break
    原 = 原 or 字
    形原 = 字
    if wn is not None:
        m = wn.morphy(字, 'a')
        if m:
            形原 = m
    if 形原 == 字 and 原 != 字 and (詞性 == 'ADJ'):
        形原 = 原
    同義 = []
    對應 = {'ADJ': 'a', 'VERB': 'v', 'NOUN': 'n', 'ADV': 'r'}.get(詞性)
    if wn is not None:
        for 基 in dict.fromkeys([原, 形原]):
            義 = (wn.synsets(基, 對應) if 對應 else []) or wn.synsets(基)
            for s in 義[:3]:
                for nm in s.lemma_names():
                    nm = nm.lower()
                    if '_' in nm or '-' in nm or (not re.fullmatch('[a-z]+', nm)):
                        continue
                    if nm in (字, 原, 形原) or nm in 同義 or nm in _停同義:
                        continue
                    同義.append(nm)
        同義 = 同義[:12]
    派生 = []
    if wn is not None:
        for s in (wn.synsets(原, 對應) if 對應 else wn.synsets(原))[:3]:
            for lm in s.lemmas():
                for d in lm.derivationally_related_forms():
                    nm = d.name().lower()
                    if re.fullmatch('[a-z]+', nm) and nm not in (原, 字) and (nm not in 派生):
                        派生.append(nm)
        派生 = 派生[:12]
    分詞性 = {}
    if wn is not None:
        for p in ('v', 'n', 'a', 'r'):
            出 = []
            for 基 in dict.fromkeys([原, 形原]):
                for s in wn.synsets(基, p)[:3]:
                    for nm in s.lemma_names():
                        nm = nm.lower()
                        if '_' in nm or '-' in nm or (not re.fullmatch('[a-z]+', nm)):
                            continue
                        if nm in (字, 原, 形原) or nm in 出 or nm in _停同義:
                            continue
                        出.append(nm)
            分詞性[p] = 出[:12]
    反義 = []
    if wn is not None:
        for 基 in dict.fromkeys([原, 形原]):
            for s in (wn.synsets(基, 對應) if 對應 else wn.synsets(基))[:3]:
                for lm in s.lemmas():
                    for a in lm.antonyms():
                        nm = a.name().lower()
                        if re.fullmatch('[a-z]+', nm) and nm not in 反義:
                            反義.append(nm)
    return ({'字': 字, '原形': 原, '詞性': 詞性, '形原': 形原, '同義': 同義, '派生': 派生, '同義分詞性': 分詞性, '反義': 反義[:12]}, True)

def _讀補(p):
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}

def _補丁(領域=None):
    k = ('補', 領域)
    if k not in _快:
        層們 = [_讀補(_補丁檔)]
        if 領域 and 領域 in _領域補丁檔:
            層們.append(_讀補(_領域補丁檔[領域]))
        合 = {'同義': {}, '派生': {}, '反義': {}, '領域義': {}}
        for 層 in 層們:
            for 欄 in ('同義', '派生', '反義'):
                for w, xs in (層.get(欄) or {}).items():
                    合[欄].setdefault(w, [])
                    合[欄][w] += [x for x in xs if x not in 合[欄][w]]
            for 領, 表 in (層.get('領域義') or {}).items():
                合['領域義'].setdefault(領, {}).update(表)
        _快[k] = 合
    return _快[k]

def _併補(卡, 領域=None):
    p = _補丁(領域)
    w, 原 = (卡['字'], 卡.get('原形') or 卡['字'])
    out = dict(卡)
    for 欄 in ('同義', '派生', '反義'):
        有 = list(卡.get(欄, []))
        for s in p[欄].get(原, []) + p[欄].get(w, []):
            if s not in 有:
                有.append(s)
        out[欄] = 有
    return out

def 查(字, 詞性=None, 領域=None):
    out = _查基本(字, 詞性, 領域)
    if 領域:
        w = str(字).lower().strip()
        領 = list(_補丁(領域)['領域義'].get(領域, {}).get(w, []))
        out = dict(out, 同義=領 + [s for s in out.get('同義', []) if s not in 領], 領域=領域)
    return out

def _查基本(字, 詞性=None, 領域=None):
    w = str(字).lower().strip()
    帳 = _讀帳()
    if w in 帳 and '同義分詞性' in 帳[w] and ('反義' in 帳[w]):
        卡 = 帳[w]
    else:
        卡, 可寫 = _算(w)
        if 可寫:
            帳[w] = 卡
            _追加(json.dumps(卡, ensure_ascii=False))
    out = _併補(卡, 領域)
    if 詞性 in ('v', 'n', 'a', 'r'):
        p = _補丁(領域)
        extra = p['同義'].get(卡.get('原形') or w, []) + p['同義'].get(w, [])
        同 = list(卡.get('同義分詞性', {}).get(詞性, []))
        for s in extra:
            if s not in 同:
                同.append(s)
        out = dict(out, 同義=同, 查詞性=詞性)
    return out

def 預載(檔們, 領域=None):
    英 = set()
    for p in 檔們:
        for l in open(p, encoding='utf-8'):
            if l.strip():
                for k in ('英文', '英文_換說法'):
                    x = json.loads(l).get(k)
                    if x:
                        英.update(re.findall('[A-Za-z]+', x.lower()))
    for w in sorted(英):
        查(w, 領域=領域)
    return len(英)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '查':
        print(json.dumps(查(a[1]), ensure_ascii=False, indent=1))
    elif a and a[0] == '預載':
        print('預載', 預載(a[1:]), '個字')
    else:
        print(__doc__)
