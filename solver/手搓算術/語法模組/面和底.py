# -*- coding: utf-8 -*-
import re
import 尺寸句 as 法
from 讀者寫行 import 一句
_數 = '\\d[\\d.]*(?:/\\d+)?|x'
_單 = '(?:(?:square|cubic) )?[a-z]+'
_物 = '(?:(?:the|a|an|his|her|this) )?(?P<主>[a-z]+(?: [a-z]+)??)'
_又 = '(?: in total| altogether| combined| together)?'
_面 = re.compile(f'^The (?:(?:total|combined) )?(?:sum of (?:the )?)?(?:surface )?areas? of (?:(?:all|each)(?: of)? )?(?:the |(?P<代>its) )?(?P<幾>six |6 )?(?:outer |outside )?(?:faces|surfaces)(?: of {_物})?{_又} is (?P<值>x)(?: (?P<單>{_單}))?{_又}$')
_包面 = re.compile(f'^(?P<值>x) (?:(?P<單>square [a-z]+) of )?(?:[a-z]+ )?(?:paper|cardboard|fabric|foil|cloth) (?:is|are) (?:needed|used|required) to (?:cover|wrap) (?:all )?(?:the |(?P<代>its) )?(?P<幾>six |6 )?(?:outer |outside )?(?:faces|surfaces)(?: of {_物})?$')
_稜 = re.compile(f'^(?:The|An?) (?P<主>[a-z]+(?: [a-z]+)?) (?:has|with) (?:an edge|edges)(?: (?:that|which) (?:is|are))? (?P<值>{_數}) (?P<單>{_單}?)(?: long)?$')
_一圈 = re.compile(f'^The (?:total )?distance (?:all the way |once )?around (?:(?P<代>it)|(?:the|this|his|her) (?P<主>[a-z]+(?: [a-z]+)?)) is (?P<值>x)(?: (?P<單>{_單}))?$')
_底 = [re.compile(f'^(?:The|An?) (?P<主>[a-z]+(?: [a-z]+)?) with an? (?:rectangular |flat )*base (?:measuring|of|that is|that measures) (?P<一>{_數}) (?P<單>{_單})(?: long)?,? by (?P<二>{_數}) (?P<單二>{_單})(?: wide)? (?:is|stands) (?P<三>{_數}) (?P<單三>{_單}) (?:tall|high)$'), re.compile(f'^(?:The|An?) (?P<主>[a-z]+(?: [a-z]+)?) (?:has|with) an? (?:rectangular |flat )*base (?:measuring|of|that is|that measures|which is|which measures) (?P<一>{_數}) (?P<單>{_單})(?: long)?,? (?:by|and) (?P<二>{_數}) (?P<單二>{_單})(?: wide)?$'), re.compile(f'^The base of (?:the|an?) (?P<主>[a-z]+(?: [a-z]+)?) (?:is|measures) (?:a rectangle )?(?:(?:that is|that measures|measuring|of) )?(?P<一>{_數}) (?P<單>{_單})(?: long)?,? (?:by|and) (?P<二>{_數}) (?P<單二>{_單})(?: wide)?$')]
_方底 = re.compile(f'^(?:The|An?) (?P<主>[a-z]+(?: [a-z]+)?) has a square base (?:with (?:sides|a side length|side lengths|a side)|whose sides are|that is)(?: of)? (?P<一>{_數}) (?P<單>{_單})(?: long)?(?: on each side)?$')
_水 = [(re.compile(f'^The (?:total )?(?:volume|amount) of (?:the )?water(?: (?:in|inside) (?P<代>it)| (?:in|inside) the (?P<主>[a-z]+(?: [a-z]+)?))?(?: in (?P<單>{_單}))? is (?P<值>x)(?: (?P<單二>{_單}))?$'), '水量'), (re.compile(f'^The (?:depth|height|level) of (?:the )?water(?: (?:in|inside) (?P<代>it)| (?:in|inside) the (?P<主>[a-z]+(?: [a-z]+)?))? is (?P<值>{_數}) (?P<單>{_單})$'), '水深'), (re.compile(f'^(?:(?P<代>It)|The (?P<主>[a-z]+(?: [a-z]+)?)) is filled to a (?:depth|height) of (?P<值>{_數}) (?P<單>{_單})$'), '水深')]
_倒滿 = re.compile(f'^It (?:takes|will take|would take) (?P<值>x) (?P<單>{_單}) of [a-z]+ to (?:completely )?fill (?:the|this|his|her|an?) (?P<主>[a-z]+(?: [a-z]+)?)$')
_圓 = re.compile(f'^The (?P<屬>radius|diameter|circumference) of {_物} is (?P<值>{_數})(?: (?P<單>{_單}))?$')
_塗多大 = re.compile(f'^The (?:total )?(?:painted area|area (?:that is |to be )?(?:painted|covered)|area of the (?:painted|covered) (?:faces|part|surface)) is (?P<值>x)(?: (?P<單>{_單}))?$')
_派 = re.compile('^Use pi = (?P<值>\\d+/\\d+)$')
_剪掉 = re.compile(f'^(?P<幾>\\w+) squares,? (?:each )?with (?:sides|side lengths|a side length|a side|sides each) (?:of )?(?P<值>{_數}) (?P<單>{_單})(?: long)?,? (?:are|were) (?:removed|cut|cut out|cut off|cut away)(?: (?:from|out of) (?:(?P<代>it)|the (?P<主>[a-z]+(?: [a-z]+)?)))?(?: without (?:overlap|overlapping|any overlap))?$', re.I)
_塗幾面 = re.compile('^(?:(?P<代>Its) (?P<幾>\\w+) (?:outer |outside )?faces(?: (?:other than|except|besides|not counting) the (?P<不塗>[a-z]+)(?: and (?:the )?(?P<不塗二>[a-z]+))?)? are (?:painted|covered|wrapped)|(?P<拿>[A-Z][a-z]+) covers? (?:all )?(?P<幾二>\\w+) (?:outer |outside )?faces(?: (?:of (?:the )?(?P<主>[a-z]+(?: [a-z]+)?)))?)$')
_轉 = re.compile('^The (?P<主>[a-z]+(?: [a-z]+)?) (?P<動>makes|completes|rolls|made) (?P<幾>\\S+) (?:complete |full )?(?:turns|rotations|revolutions)$')
_沒蓋到 = re.compile('^x of the (?P<整>[a-z]+(?: [a-z]+)?) is not covered by the (?P<小>[a-z]+(?: [a-z]+)?)$')

def _數在(筆, 位):
    return next((d for d in 筆.數 if d.位 == 位 and d.值 not in (None, 'x')), None)

def _別的寫法(句, 文) -> list:
    筆 = 一句(句, '幾何量')
    數們 = [d for d in 筆.數 if d.字.lower() not in ('all', 'each')]
    每 = [d for d in 筆.數 if d not in 數們]
    import 幾何寫行
    if (m := _剪掉.match(文)):
        幾, 值 = (_數在(筆, m.start('幾')), _數在(筆, m.start('值')))
        if not 幾 or not 值 or len(數們) != 2 or (_維(m['單']) != 1):
            return []
        塊 = 筆.名(m.end('幾') + 1, m.end('幾') + 8)
        整 = 筆.名(*m.span('主')) if m['主'] else 筆.空('東西', m.start('代'), m['代']) if m['代'] else 筆.空('東西')
        筆.寫('尺寸', 塊, '邊', m['單'], 值, 角色='尺寸', 依=(*每, 筆.名(*m.span('單'))))
        筆.寫('佔', 整, 塊, '整塊', 幾, 角色='佔掉')
        return 幾何寫行._交代(筆)
    if (m := _沒蓋到.match(文)):
        整 = 筆.名(*m.span('整'))
        筆.寫('尺寸', 整, '剩面積', '沒寫', 數們[0], 角色='尺寸')
        筆.寫('扣', 整, 筆.名(*m.span('小')), 角色='扣掉')
        return 幾何寫行._交代(筆)
    if (m := _塗幾面.match(文)):
        組 = '幾' if m['幾'] else '幾二'
        幾 = _數在(筆, m.start(組))
        if not 幾 or len(數們) != 1 or (not 1 <= float(幾.值) <= 6):
            return []
        整 = 筆.名(*m.span('主')) if m['主'] else 筆.空('東西', m.start('代'), m['代']) if m['代'] else 筆.空('東西')
        筆.寫('尺寸', 整, '幾面', '沒寫', 幾, 角色='尺寸', 依=(*每, *(筆.名(*m.span(k)) for k in ('不塗', '不塗二') if m[k])))
        return 幾何寫行._交代(筆)
    if (m := _轉.match(文)):
        幾 = _數在(筆, m.start('幾'))
        if not 幾 or len(數們) != 1 or 每:
            return []
        誰 = 筆.名(*m.span('主'))
        筆.寫('繞', 誰, m['動'], 誰, 幾, 角色='走')
        return 幾何寫行._交代(筆)
    return []

def _維(字) -> int:
    u = 法._記號(f'¿ {字}')
    return u[0][2][3] if len(u) == 1 and u[0][0] == '量' and u[0][2] else 0

def _寫(句, m, 們) -> list:
    g = m.groupdict()
    筆 = 一句(句, '幾何量')
    數 = {d.位: d for d in 筆.數 if d.值 is not None}
    用 = {m.start(組) for _, 組, _, _ in 們}
    依 = [數[m.start('幾')]] if g.get('幾') and m.start('幾') in 數 and (數[m.start('幾')].值 == '6') else []
    全 = [d for d in 筆.數 if d.字.lower() in ('all', 'each')]
    數 = {k: d for k, d in 數.items() if d not in 全}
    if {*數} != 用 | {d.位 for d in 依} or any((單 and g.get(單) and (_維(g[單]) != 維) for _, _, 單, 維 in 們)):
        return []
    誰 = 筆.名(*m.span('主')) if g.get('主') else None if 們[0][0] == '值' else 筆.空('東西', m.start('代'), g['代']) if g.get('代') else 筆.空('東西')
    依 += 全
    for 性, 組, 單, _ in 們:
        有單 = 單 and g.get(單)
        筆.寫('尺寸', '圓周率' if 性 == '值' else 誰, 性, g[單].replace(' ', '_') if 有單 else '沒寫', 數[m.start(組)], 角色='尺寸', 依=(*依, *((筆.名(*m.span(單)),) if 有單 else ())))
        依 = []
    import 幾何寫行
    return 幾何寫行._交代(筆)

def 讀(句: str) -> list:
    文 = 句.rstrip(' .')
    if (m := _面.match(文)):
        return _寫(句, m, [('表面積', '值', '單', 2)])
    for 式 in _底:
        if (m := 式.match(文)):
            return _寫(句, m, [('長', '一', '單', 1), ('寬', '二', '單二', 1), *([('高', '三', '單三', 1)] if '三' in 式.groupindex else [])])
    if (m := _塗多大.match(文)):
        return _寫(句, m, [('塗面積', '值', '單', 2)])
    if (m := _倒滿.match(文)):
        return _寫(句, m, [('體積', '值', '單', 3)])
    if (m := _包面.match(文)):
        return _寫(句, m, [('表面積', '值', '單', 2)])
    if (m := _稜.match(文)):
        return _寫(句, m, [('邊', '值', '單', 1)])
    if (m := _一圈.match(文)):
        return _寫(句, m, [('周長', '值', '單', 1)])
    if (m := _方底.match(文)):
        return _寫(句, m, [('長', '一', '單', 1), ('寬', '一', '單', 1)])
    for 式, 性 in _水:
        if (m := 式.match(文)):
            單 = '單' if m['單'] or 性 == '水深' else '單二'
            return _寫(句, m, [(性, '值', 單, 1 if 性 == '水深' else 3)])
    if (m := _圓.match(文)):
        return _寫(句, m, [(法._詞['屬'][m['屬']], '值', '單', 1)]) if m['值'] == 'x' or m['單'] else []
    if (m := _派.match(文)):
        return _寫(句, m, [('值', '值', None, 0)])
    return _別的寫法(句, 文)
