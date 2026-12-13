# -*- coding: utf-8 -*-
from fractions import Fraction
螺旋宣告 = {'名': '不等式＋取邊界（共用基本零件；常＋係×t ≥ 0 取最大／最小、可取整）', '種類': '共用零件（無獨立入口）', '檔': '比較\\不等式.py', '層': '求解殼', '階': 3, '吃': ['常項（精確數）', '係數（精確數）', '向（大／小）', '整（是否取整）'], '禁': ['係數為 0', '方向和上下界不合'], '寫': ['邊界值（Fraction）'], '來源洞': [' 例十附註：高級指令＝基本詞組成的快捷；舊零件對照.md 搬移第 2 步：_不等式／_取邊界 搬成共用'], '前綴': '求解·不等式·取邊界', '開關': '--不要讀解_比較solver（英文讀解改回模組內的舊版，答案相同）', '入口': '（無；英文讀解.py import）', '註': '讀英文線第八任；倉鼠 VM 版見 倉鼠\\詞層\\不等式詞.py'}

class 邊界拒(ValueError):
    pass

def 不等式(常, 係, 向, 整=False, 說=''):
    if 向 not in ('大', '小'):
        raise 邊界拒(f'向只能是 大／小：{向}')
    return ('界', 常, 係, 向, bool(整), 說)

def 方向合(係號, 向):
    if 係號 == 0:
        return '不等式的係數是 0，取不到邊界'
    if (向 == '大') != (係號 < 0):
        return '不等式方向和所求（最大／最小）不合'
    return None

def 取整(向):
    return 'floor' if 向 == '大' else 'ceil'

def 取邊界(常, 係, 向, 整=False):
    常, 係 = (Fraction(常), Fraction(係))
    因 = 方向合((係 > 0) - (係 < 0), 向)
    if 因:
        raise 邊界拒(因)
    t = -常 / 係
    if 整:
        t = Fraction(t.numerator // t.denominator) if 向 == '大' else Fraction(-(-t.numerator // t.denominator))
    return t
if __name__ == '__main__':
    assert 取邊界(81, -9, '大') == 9
    assert 取邊界(-12, 3, '小', 整=True) == 4
    assert 取邊界(-13, 3, '小', 整=True) == 5
    assert 取邊界(55, -1, '大') == 55
    assert 取邊界(20, -3, '大', 整=True) == 6
    assert 不等式(1, 2, '大')[0] == '界'
    for 壞 in ((5, 0, '大'), (5, 2, '大'), (5, -2, '小')):
        try:
            取邊界(*壞)
            raise AssertionError(壞)
        except 邊界拒:
            pass
    print('不等式／取邊界 測試全過')
