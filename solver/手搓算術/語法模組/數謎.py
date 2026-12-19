# -*- coding: utf-8 -*-
import re
from fractions import Fraction

def _表() -> dict:
    import 問句讀法
    return 問句讀法.載().get('數謎') or {}

def _數(w: str):
    w = w.lower().strip()
    字 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'twenty': 20}
    if w in 字:
        return Fraction(字[w])
    try:
        return Fraction(w.replace(',', ''))
    except (ValueError, ZeroDivisionError):
        return None
_數片 = '(\\d+(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty)'

def _步們(文: str, 表: dict):
    步 = []
    餘 = 文.strip(' ,.')
    樣們 = [(re.compile(p.replace('{k}', '(?P<k>' + _數片[1:-1] + ')'), re.I), 運, 固) for 運, 列 in (表.get('步') or {}).items() for p, 固 in ((x, None) if isinstance(x, str) else (x[0], x[1]) for x in 列)]
    接 = 表.get('接主詞') or '(?:he|she|they|you|I)'

    def 配(x):
        for 樣, 運, 固 in 樣們:
            m = 樣.match(x)
            if m:
                return (m, 運, 固)
        return None
    while 餘:
        餘 = re.sub('^(?:[,.]\\s*)?(?:[Aa]nd\\s+)?(?:[Tt]hen\\s+)?(?:,\\s*)?', '', 餘).strip()
        if not 餘:
            break
        中 = 配(餘)
        if not 中:
            m主 = re.match('(?:' + 接 + ')\\s+(?=[a-z])', 餘)
            中 = 配(餘[m主.end():]) if m主 else None
            if 中:
                餘 = 餘[m主.end():]
        if not 中:
            return None
        m, 運, 固 = 中
        k = Fraction(固) if 固 is not None else _數(m.group('k'))
        if k is None:
            return None
        步.append((運, k))
        餘 = 餘[m.end():].strip()
    return 步 or None

def 讀(讀者, 句們: list) -> str | None:
    表 = _表()
    if not 表 or len(句們) < 2:
        return '不歸'
    全 = ' '.join(句們)
    if not re.search('(?i)\\b(?:' + '|'.join(表.get('主詞') or ['a number']) + ')\\b', 全):
        return '不歸'
    問 = 句們[-1]
    if not re.match('(?i)^(?:' + '|'.join(表.get('問句') or []) + ')\\s*[?.]?$', 問.strip()):
        return '不歸'
    身 = ' '.join(句們[:-1])
    m結 = re.search('(?i)(?:^|[.,]\\s*|\\s)(?:' + '|'.join(表.get('結果') or []) + ')\\s+' + _數片 + '\\s*\\.?$', 身)
    if not m結:
        return '不歸'
    R = _數(m結.group(1))
    串 = 身[:m結.start()].strip(' ,.')
    串 = re.sub('^(?i:' + '|'.join(表.get('開頭') or []) + ')\\s*[,.]?\\s*', '', 串)
    步 = _步們(串, 表)
    if not 步:
        return '【漏讀】數謎：運算步驟讀不完：' + 串[:80]
    if any((運 == '除' and k == 0 for 運, k in 步)):
        return '【規則守門】數謎：除以 0'
    簿 = 讀者.簿
    物 = 簿.物號('數')
    簿.物註[物] = '可分'

    def 開(值, 前='a'):
        名 = 簿.新量名(前)
        簿.量名[名] = 值
        簿.量註[名] = '可負'
        return 名
    簿.量名['答'] = None
    簿.量註['答'] = '可負'
    前 = '答'
    for i, (運, k) in enumerate(步):
        後 = 開(R if i == len(步) - 1 else None, 'y')
        ID = f'W數謎{i + 1}'
        if 運 == '乘':
            簿.事實.append(('比較', ID, 0, 後, 前, 物, '倍', k))
        elif 運 == '除':
            簿.事實.append(('比較', ID, 0, 前, 後, 物, '倍', k))
        elif 運 == '加':
            簿.事實.append(('加總', ID, 0, 後, [前, 開(k)]))
        elif 運 == '減':
            簿.事實.append(('加總', ID, 0, 前, [後, 開(k)]))
        前 = 後
    簿.問 = '答'
    return None
