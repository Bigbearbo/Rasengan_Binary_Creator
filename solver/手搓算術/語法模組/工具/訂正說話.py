# -*- coding: utf-8 -*-
import json
import os
import re
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
表檔 = MOD / '英文階梯' / '中文說法表.jsonl'
_連 = '(?:就等於|就是|等於|的意思是|意思是|意思跟|意思和|跟|和|是|=|＝)'
_模 = re.compile("^\\s*([A-Za-z][A-Za-z'\\- ]*?)\\s*(?:的意思)?\\s*" + _連 + '\\s*(.+?)\\s*$')
_尾 = re.compile('(?:的意思一樣|意思一樣|的意思|一樣|相同|的說法)$')

def 開():
    return os.environ.get('訂正說話', '1') != '0'

def 中文表():
    if not hasattr(中文表, '快'):
        d = {}
        try:
            for l in open(表檔, encoding='utf-8'):
                l = l.strip()
                if l:
                    x = json.loads(l)
                    d[x['中']] = x['英']
        except OSError:
            pass
        中文表.快 = d
    return 中文表.快

def _字形(基, 參考):
    基, 參 = (基.lower(), 參考.lower())
    if ' ' in 基:
        return 基
    try:
        import 訂正吸收 as T
        元基, 元參 = (T._詞元(基), T._詞元(參))
        原 = 元基[0] if 元基 else 基
        if 元參 and 元參[1] == '過':
            return T._過去式(原)
        if 元參 and 元參[1] == '三':
            基 = 原
        elif 元參 and 元參[1] == '原':
            return 原
    except Exception:
        pass

    def 去(w):
        for 尾 in ('ies', 'es', 's'):
            if w.endswith(尾) and len(w) > len(尾) + 2:
                return w[:-len(尾)] + ('y' if 尾 == 'ies' else '')
        return w
    if 參.endswith('ing'):
        b = 去(基)
        return (b[:-1] if b.endswith('e') else b) + 'ing'
    if 參.endswith('ed'):
        b = 去(基)
        return b + 'd' if b.endswith('e') else b + 'ed'
    if 參.endswith('s') and (not 參.endswith('ss')):
        if 基.endswith('s'):
            return 基
        if 基.endswith(('sh', 'ch', 'x', 'o')):
            return 基 + 'es'
        if 基.endswith('y') and 基[-2:-1] not in 'aeiou':
            return 基[:-1] + 'ies'
        return 基 + 's'
    return 去(基) if 基.endswith('s') and (not 基.endswith('ss')) else 基

def _題文字形(左, 題文):
    if not 題文:
        return 左
    詞們 = [w.lower() for w in re.findall('[A-Za-z]+', 題文)]
    if 左 in 詞們:
        return 左
    幹 = 左[:-1] if 左.endswith('e') else 左
    for w in 詞們:
        if w.startswith(幹) and 0 < len(w) - len(左) <= 3:
            return w
    return 左

def 解析說話(說, 題文=None):
    if not 開() or not 說:
        return None
    s = str(說).strip()
    if re.match('^\\s*(?:訂正|解釋|概念)\\s*[:：]', s):
        return None
    主, *補 = re.split('[，,。；;]', s, maxsplit=1)
    m = _模.match(主)
    if not m:
        return None
    左 = m.group(1).strip().lower()
    右 = _尾.sub('', m.group(2).strip()).strip()
    if not 右 or not 左:
        return None
    if re.fullmatch("[A-Za-z][A-Za-z'\\- ]*", 右):
        右英, 來 = (右.lower(), '英文')
    else:
        右英, 來 = (中文表().get(右), '中文說法表')
        if not 右英:
            短 = re.sub('(?:出去|下去|進去|起來|出來|走|掉|了|去)+$', '', 右)
            if 短 and 短 != 右:
                右英 = 中文表().get(短)
        if not 右英:
            try:
                import 訂正吸收 as T
                找, _, 錯 = T.找右英(右)
            except Exception:
                找, 錯 = (None, '查不到')
            if not 找:
                return {'層': '說話', '左': 左, '右': 右, '懂': False, '缺': f'「{右}」我還不會。可以說成我會的英文詞（例：{左} 就是 gives／eats／gets），或在 英文階梯\\中文說法表.jsonl 加一行 {{"中": "{右}", "英": "…"}}'}
            右英, 來 = (找, '找右英')
    左形 = _題文字形(左, 題文)
    右形 = _字形(右英, 左形) if 題文 else 右英
    return {'層': '詞', '左': 左形, '右': 右形, '範圍': None, '說話': s, '說話右來源': 來, '補充': 補[0].strip() if 補 else None}

def 說話學(題文, 答, 說, 來源='使用者'):
    import 訂正吸收 as T
    d = T.解析(說) or 解析說話(說, 題文)
    if not d:
        return {'生效': False, '行': [f'❓ 我聽不懂「{說}」。可以這樣說：「gobbles 就是吃掉」「splurge 是 spend 的意思」「misplaces 跟 loses 一樣」']}
    if d.get('層') == '說話':
        return {'生效': False, '行': ['❓ ' + d['缺']]}
    結 = T.學並檢測(題文, 答, d, 來源=來源)
    結['行'] = [f"🗣 聽到：{d.get('左')} → {d.get('右')}（{d.get('說話右來源', '格式')}）"] + list(結.get('行') or [])
    return 結
if __name__ == '__main__':
    import sys
    if len(sys.argv) >= 2 and sys.argv[1] == '試':
        for 說 in sys.argv[2:]:
            print(說, '→', 解析說話(說))
    elif len(sys.argv) == 5 and sys.argv[1] == '學':
        for l in 說話學(sys.argv[2], sys.argv[3], sys.argv[4]).get('行') or []:
            print(l)
    else:
        print('用法：訂正說話.py 試 "<說話>" …｜訂正說話.py 學 "<題文>" <答> "<說話>"')
