# -*- coding: utf-8 -*-
from fractions import Fraction
_向 = {'最少容器': '進位', '進位': '進位', '最多滿容器': '捨去', '捨去': '捨去'}

def 取整(輸入):
    if not isinstance(輸入, dict):
        return {'判': '未明', '結果': None, '因': '輸入要是 dict'}
    表文 = 輸入.get('表文')
    行號 = 輸入.get('來源行')
    向 = _向.get(str(輸入.get('所求方向', '')).strip())
    原 = 輸入.get('值')
    基 = {'值': 原 if isinstance(原, (int, str)) or 原 is None else str(原), '來源行': 行號}
    if not isinstance(表文, str) or not 表文.strip():
        return dict(基, 判='未明', 結果=None, 因='缺表')
    列 = 表文.split('\n')
    if not isinstance(行號, int) or isinstance(行號, bool) or (not 1 <= 行號 <= len(列)) or (not 列[行號 - 1].strip()):
        return dict(基, 判='未明', 結果=None, 因='來源行對不上表')
    if 向 is None:
        return dict(基, 判='未明', 結果=None, 因='所求方向缺或不是 最少容器／最多滿容器')
    try:
        f = Fraction(str(原))
    except (ValueError, ZeroDivisionError):
        return dict(基, 判='未明', 結果=None, 因='值不是數')
    if f.denominator == 1:
        return dict(基, 判='整數免取整', 結果=int(f))
    if 向 == '進位':
        return dict(基, 判='進位', 結果=-(-f.numerator // f.denominator))
    return dict(基, 判='捨去', 結果=f.numerator // f.denominator)
