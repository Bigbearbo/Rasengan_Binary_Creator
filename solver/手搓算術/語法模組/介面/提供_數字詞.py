# -*- coding: utf-8 -*-
import json
import os
_區 = os.path.dirname(os.path.abspath(__file__))
_檔 = os.path.join(_區, '數字詞表.json')
_快 = {}
_不規 = {'feet': 'foot', 'inches': 'inch', 'people': 'person', 'children': 'child', 'loaves': 'loaf', 'shelves': 'shelf', 'leaves': 'leaf', 'men': 'man', 'women': 'woman', 'knives': 'knife', 'mice': 'mouse', 'geese': 'goose', 'teeth': 'tooth'}

def _表():
    if '表' not in _快 or _快.get('mtime') != os.path.getmtime(_檔):
        _快['表'] = json.load(open(_檔, encoding='utf-8'))
        _快['mtime'] = os.path.getmtime(_檔)
    return _快['表']

def _單(w, 表):
    c = [w]
    if w in _不規:
        c.append(_不規[w])
    if w.endswith('ies') and len(w) > 4:
        c.append(w[:-3] + 'y')
    if w.endswith('ves') and len(w) > 4:
        c += [w[:-3] + 'f', w[:-3] + 'fe']
    if w.endswith('es'):
        c.append(w[:-2])
    if w.endswith('s') and (not w.endswith('ss')):
        c.append(w[:-1])
    for x in c:
        if x in 表:
            return x
    return None

def _提供_詞彙():
    if 'PV' not in _快:
        import importlib.util as u
        spec = u.spec_from_file_location('介面_提供_詞彙', os.path.join(_區, '提供_詞彙.py'))
        m = u.module_from_spec(spec)
        spec.loader.exec_module(m)
        _快['PV'] = m
    return _快['PV']

def 數字動詞(動詞):
    w = ' '.join(str(動詞).strip().lower().split())
    表 = _表()
    頭, _, 尾 = w.partition(' ')
    空 = {'方向': None, '轉移': False, '需對象': None, '類': [], '來源': [], '依據': '字典沒有這個動詞', '狀態': '未知'}
    if not w:
        return 空
    if not 尾:
        PV = _提供_詞彙()
        L = PV._ER()._lem(頭)
        for k in (L, 頭):
            if k in 表['動詞']:
                e = 表['動詞'][k]
                return {'方向': e['方向'], '轉移': e['轉移'], '需對象': e['需對象'], '類': e['類'], '來源': e['來源'], '依據': e.get('依據', ''), '狀態': e['狀態']}
        for k in (L, 頭):
            if k in 表['待審']['動詞']:
                空['依據'] = '待審：' + 表['待審']['動詞'][k]
                空['狀態'] = '待審'
                return 空
    r = _提供_詞彙().動詞方向(w)
    if r['方向'] in ('+', '-', '?'):
        return {'方向': r['方向'], '轉移': False, '需對象': None, '類': ['片語' if 尾 else '動詞方向'], '來源': ['介面.詞.動詞方向:' + '＋'.join(r['來源'])], '依據': r['依據'], '狀態': '即時'}
    return 空

def 數字名詞(名詞):
    w = ' '.join(str(名詞).strip().lower().split())
    表 = _表()['名詞']
    空 = {'種類': None, '容器': False, '內容物': [], '來源': [], '依據': '字典沒有這個名詞', '狀態': '未知'}
    if not w:
        return 空
    k = _單(w, 表)
    if k is None:
        if w in _表()['待審']['名詞'] or _單(w, _表()['待審']['名詞']):
            空['依據'] = '待審：' + (_表()['待審']['名詞'].get(w) or _表()['待審']['名詞'][_單(w, _表()['待審']['名詞'])])
            空['狀態'] = '待審'
        return 空
    e = dict(表[k])
    e.pop('次', None)
    return e
