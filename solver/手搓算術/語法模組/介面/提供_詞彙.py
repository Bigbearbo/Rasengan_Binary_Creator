# -*- coding: utf-8 -*-
import os
import sys
import importlib.util
_根 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_字表檔 = os.path.join(_根, '造表線', '字表.py')
_快 = {}

def _ER():
    if 'ER' not in _快:
        if _根 not in sys.path:
            sys.path.insert(0, _根)
        import 英文讀解 as ER
        _快['ER'] = ER
    return _快['ER']

def _字表():
    if '字表' not in _快:
        m = sys.modules.get('字表')
        if m is None or not os.path.samefile(getattr(m, '__file__', _字表檔) or _字表檔, _字表檔):
            spec = importlib.util.spec_from_file_location('字表', _字表檔)
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
        _快['字表'] = m
    return _快['字表']

def _主線依據(ER, 頭, 尾, 類):
    L = ER._lem(頭)
    k = (L + ' ' + 尾).strip()
    for 名 in ('失動詞', '離場動詞', '得動詞', '到場動詞'):
        詞們 = ER._詞們(名)
        if k in 詞們 or L in 詞們:
            return f'英文讀解._動類＝{類}（{名}：{(k if k in 詞們 else L)}）'
    if L in ER._四二框架表():
        return f'英文讀解._動類＝{類}（知識庫\\框架動詞_FrameNet.json 上線：{L}）'
    if L in ER._四九數字動詞表():
        return f'英文讀解._動類＝{類}（知識庫\\數字動詞表.json：{L}）'
    return f'英文讀解._動類＝{類}（特例：{k}）'

def 動詞方向(動詞):
    w = ' '.join(str(動詞).strip().lower().split())
    頭, _, 尾 = w.partition(' ')
    來源, 向們, 依據 = ([], [], [])
    ER = _ER()
    T = _字表()
    if 尾:
        k = T.片語.get((頭, 尾))
        d = '+' if k == '進' else '-' if k == '出' else None
        if d:
            依據.append(f'樹 字表.片語 ({頭}, {尾})＝{k}')
    else:
        d = T.向(頭)
        形查 = getattr(ER, '_字典借樹動詞形', None)
        if d and 形查 and (not 形查(頭)):
            依據.append(f'樹 字表.向({頭})＝{d}，但 {頭} 不是那個動詞的詞形（roses→rose→rise），不收')
            d = None
        if d:
            依據.append(f"樹 字表.{('進' if d == '+' else '出')}（{頭}→{T._原形(頭)}）")
    if d:
        來源.append('樹')
        向們.append(d)
    else:
        角 = [名 for 名 in ('給', '兩頭', '分離') if 頭 in getattr(T, 名, ())]
        if 角:
            依據.append(f"樹 字表.{'／'.join(角)} 有 {頭}（方向看誰給誰／哪一頭是這本帳，字本身不帶方向）")
    借 = getattr(ER, '_字典借樹中', None)
    if 借 is not None:
        借.append(1)
    try:
        r = ER._動類(頭, 尾)
    except Exception:
        r = None
    finally:
        if 借 is not None:
            借.pop()
    d = '+' if r in ('+', '到') else '-' if r in ('-', '離') else None
    if d:
        來源.append('主線')
        向們.append(d)
        依據.append('主線 ' + _主線依據(ER, 頭, 尾, r))
    if not 向們:
        return {'方向': None, '來源': [], '依據': '樹、主線都不認得'}
    方向 = 向們[0] if len(set(向們)) == 1 else '?'
    return {'方向': 方向, '來源': 來源, '依據': '；'.join(依據)}
if __name__ == '__main__':
    for x in sys.argv[1:] or ['bought', 'devoured', 'served', 'gave away', 'looked']:
        print(x, 動詞方向(x))
