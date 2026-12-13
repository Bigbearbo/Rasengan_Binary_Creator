# -*- coding: utf-8 -*-
import os
import re
import sys
_關 = ('0', 'false', 'False')
_HERE = os.path.dirname(os.path.abspath(__file__))

def 開():
    try:
        import 引擎請求開關 as _請求
        return str(_請求.取('方向未綁定', '1')) not in _關
    except Exception:
        return os.environ.get('方向未綁定', '1') not in _關

def _訂():
    工 = os.path.join(_HERE, '工具')
    if 工 not in sys.path:
        sys.path.append(工)
    import 訂正吸收 as 訂
    return 訂

def 已學(w):
    try:
        return _訂().已學詞(w)
    except Exception:
        return None

def _步驟(r):
    return [str(x) for x in r.get('步驟') or r.get('過程') or []]
_晉升 = re.compile('主答欄晉升|晉升')
_缺向 = re.compile('【缺常識】動詞 (\\S+) .*方向不明')

def 未綁定(q, r):
    步 = _步驟(r)
    用了訂正 = any(('訂正吸收：' in x or '自學規則：' in x for x in 步))
    try:
        import 英文讀解_四九守 as 四九
        因 = 四九._生字動詞(q, {'過程': 步}, 認學=用了訂正)
    except Exception:
        因 = None
    if 因:
        return 因.replace('生字動詞：', '生字動詞方向沒綁定：', 1)
    if any((_晉升.search(x) for x in 步)):
        for x in 步:
            m = _缺向.search(x)
            if m and (not (用了訂正 and 已學(m.group(1)))):
                return f'動詞 {m.group(1)} 方向不明（【缺常識】），答案卻是晉升進主答欄的——方向不明的事件量是還沒讀懂，不是干擾'
    return None

def 出口(q, r):
    if not 開() or r.get('欄') != '主' or r.get('答') is None:
        return r
    因 = 未綁定(q, r)
    if not 因:
        return r
    原 = r.get('答')
    r['欄'] = '通報'
    r['拒因'] = f'方向未綁定：{因}'
    步 = r.get('步驟')
    if isinstance(步, list):
        步.append(f'［方向未綁定］主答 {原} 改進通報欄：{因}（教訂正「生字 = 已會動詞」或補方向詞表後才進主答欄）')
    標們 = r.get('標記')
    if isinstance(標們, list):
        標們.append('【方向未綁定】')
    r['通報'] = [*(r.get('通報') or ()), f'方向未綁定：{因}（通報答 {原}）']
    return r
