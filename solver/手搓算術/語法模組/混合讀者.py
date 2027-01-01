# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
from 讀者寫行 import 一句
_表 = json.loads(Path(__file__).with_name('混合讀者.json').read_text(encoding='utf-8'))

def _或(詞們):
    return '(?:' + '|'.join(sorted(詞們, key=len, reverse=True)) + ')'
_單 = '(?:' + '|'.join(sorted([*_表['單位'], 'mL', 'L'], key=len, reverse=True)) + ')\\b'
_混 = _或(_表['混的東西'])
_容 = '(?P<容>[a-z]+(?: [a-z]+)?)'
_尾副詞 = 'now|today|thoroughly'
_料 = f'[a-z]+(?: (?!mixture|solution|drink|and|with|is|are|by|in|to|for|so|until|must|(?:{_尾副詞})\\b)[a-z]+)?'
_成 = '(?:\\d+(?:\\.\\d+)?%|\\d+(?:\\.\\d+)? percent|x%|x percent|half|\\d+/\\d+|(?:a|one|two|three) (?:half|third|quarter|fourth|fifth|tenth)s?)'
_數 = '(?:\\d+(?:,\\d{3})*(?:\\.\\d+)?(?: \\d+/\\d+|/\\d+)?|x|one|two|three|four|five|six|seven|eight|nine|ten)'
_形 = f"(?:{_或(_表['形容'])} )*"
_冠 = '(?:(?i:a|an|the|one|another|this|that) )?'
_尾 = f'(?: by (?:volume|weight|mass))?(?: (?:{_尾副詞}|in the sun))?'
_後 = '(?:,? (?:after|and|then) (?:mixing|stirring|mix|stir)(?: (?:thoroughly|well|evenly|it))*)?'
_到 = [f'to (?:make|get|reduce|dilute|bring|turn)(?: (?:it|the {_混}))?(?: to)?(?: an?)? (?P<到成>{_成}) (?P<到料>{_料})(?: {_混})?', f'to make (?P<到料>{_料}) (?P<到成>{_成}) of (?:the )?(?:{_混}|it)', f'(?:so that|until|so) (?P<到料>{_料}) (?:makes up|is|makes) (?P<到成>{_成}) of (?:the )?(?:{_混}|it)', f'(?:so that|until|so|to make it so) (?:the {_混}|it) (?:is|becomes|contains) (?P<到成>{_成}) (?P<到料>{_料})']

def _編(文: str) -> re.Pattern:
    return re.compile(f'(?:Then,? |Next,? |Now,? |Later,? )?{文}{_尾}{_後}\\.?$')
_杯們 = [_編(f'{_冠}(?P<整>{_數})[- ](?P<單>{_單}) (?P<杯>{_混}) (?:is|contains|that is|has|with) (?P<成>{_成}) (?P<料>{_料})(?: and (?P<成二>{_成}) (?P<料二>{_料}))?'), _編(f'{_冠}{_形}(?P<整>{_數})[- ](?P<單>{_單}) (?P<杯>{_混}) (?:is|contains|has) (?P<成>{_成}) (?P<料>{_料})'), _編(f'{_冠}(?P<杯>[a-z]+(?: [a-z]+)?) (?:holds|contains|has|had|held) (?P<整>{_數}) (?P<單>{_單}) of (?:an? |the )?{_混} (?:that|which) (?:is|contains) (?P<成>{_成}) (?P<料>{_料})'), _編(f'{_冠}(?P<杯>[a-z]+(?: [a-z]+)?) (?:holds|contains|has|had|held) (?P<整>{_數}) (?P<單>{_單}) of (?:an? )?(?P<成>{_成}) (?P<料>{_料})(?: {_混})?'), _編(f'{_冠}(?P<整>{_數})[- ](?P<單>{_單}) (?P<杯>{_混}) contains (?P<有>{_數}) (?P<單二>{_單}) of (?P<料>{_料})')]
_兩杯 = [_編(f'Mix (?P<整>{_數}) (?P<單>{_單}) of (?:an? )?(?P<成>{_成}) (?P<料>{_料})(?: {_混})? with (?P<整乙>{_數}) (?P<單乙>{_單}) of (?:an? )?(?P<成乙>{_成}) (?P<料乙>{_料})(?: {_混})?'), _編(f'{_冠}(?P<整>{_數})[- ](?P<單>{_單}) {_混} that is (?P<成>{_成}) (?P<料>{_料}) is mixed with an? (?P<整乙>{_數})[- ](?P<單乙>{_單}) {_混} that is (?P<成乙>{_成}) (?P<料乙>{_料})')]
_助 = '(?:is|are|was|were|must be|should be|needs? to be|have to be|has to be)(?: then)?'
_後到 = '(?: (?:' + '|'.join((re.sub('\\?P<到(.)>', f'?P<到\\g<1>{i}>', x) for i, x in enumerate(_到))) + '))?'
_加 = [_編(f"(?:(?P<量>{_數}) (?:(?P<單>{_單}) of )?)?{_形}(?P<料>{_料}) {_助} {_或(_表['加'])}(?: (?:to|into) (?:it|the [a-z]+))?{_後到}"), _編(f'(?:Add|Pour in|Mix in|Stir in) (?P<量>{_數}) (?P<單>{_單}) of {_形}(?P<料>{_料}){_後到}')]
_去 = [_編(f"(?:(?P<量>{_數}) (?:(?P<單>{_單}) of )?){_形}(?P<料>{_料}) (?:{_助} {_或(_表['倒'])}|{_或(_表['蒸'])})(?: without removing (?:any )?[a-z]+)?{_後到}")]
_倒 = [_編(f"{_冠}(?P<量>{_數}) (?P<單>{_單})(?: (?:portion|of (?:it|the {_混})))? {_助} {_或(_表['倒'])}"), _編(f"(?P<成>{_成})(?: of (?:it|the {_混}))? {_助} {_或(_表['倒'])}"), _編(f'(?:Remove|Pour out|Drain|Take out) (?P<成>{_成})(?: of (?:it|the {_混}))?'), _編(f'(?:Remove|Pour out|Drain|Take out) (?P<量>{_數}) (?P<單>{_單})(?: of (?:it|the {_混}))?')]
_問份 = _編(f'(?P<x>x) of the mixture is (?P<料>{_料})')
_問濃度單 = '(?:in|as) (?:%|percent|(?:a )?percentage)'
_問濃度杯 = f'(?: (?:of|in) (?:the )?(?:(?:new|resulting|final) )?{_混})?'
_問成 = [_編(f'The (?:new |resulting |final |total )?(?P<料>{_料}) concentration{_問濃度杯} {_問濃度單} (?:now )?is (?P<x>x)'), _編(f'The (?:new |resulting |final |total )?concentration of (?P<料>{_料}){_問濃度杯} {_問濃度單} (?:now )?is (?P<x>x)'), _編(f'The (?:new |resulting |final |total )?(?P<料>[a-z]+) percentage (?:now )?is (?P<x>x)'), _編(f'(?P<x>x) percent(?: of (?:the )?(?:(?:new|resulting|final) )?(?:{_混}|it))? is (?P<料>{_料})')]
_問量 = _編(f'(?P<x>x) (?:{_單} of )?{_形}(?P<料>{_料}) (?:is|remains?|is left)(?: left)?(?: in (?:the |that )?(?P<處>it|[a-z]+))?')

def _小(s: str) -> str:
    return s if re.match('(?:Then|Next|Now|Later|Mix|Add|Pour|Stir|Remove|Drain|Take|The)\\b', s) else s[0].lower() + s[1:]

def _交代(筆, m) -> list:
    到, 們 = (0, [])
    for a, b in sorted((m.span(k) for k, v in m.groupdict().items() if v and (not k.startswith('單')))):
        們 += [(到, a)] if a > 到 else []
        到 = max(到, b)
    for a, b in [*們, (到, len(筆.句))]:
        for w in re.finditer('[A-Za-z]+|%', 筆.句[a:b]):
            筆.用到('一杯東西怎麼了', a + w.start(), a + w.end())
    return 筆.行們

def 讀(句: str) -> list:
    筆 = 一句(句, '混合讀者')
    數 = {d.位: d for d in 筆.數}
    if re.match('(?:It|The [a-z]+) is (?:then )?(?:stirred|mixed|shaken)(?: (?:evenly|well|thoroughly))?\\.?$', 句):
        筆.寫('混', '外', '外', 筆.空('數'), 角色='攪')
        筆.用到('攪勻', 0, len(句))
        return 筆.行們
    if not 數:
        return []
    文, 用 = (_小(句), set())

    def 取(m, 格):
        位 = m.start(格)
        d = 數.get(位)
        if d and m.end(格) >= 位 + len(d.字):
            用.add(位)
            return d
        return None

    def 名(m, 格):
        return 筆.名(*m.span(格))

    def 單(m, 格='單'):
        return '·' + _表['單位'][m[格].lower()] if m.groupdict().get(格) else ''

    def 完(m):
        剩 = [d for p, d in 數.items() if p not in 用 and (not (d.值 is None or (d.位 == 0 and d.字.lower() in ('one', 'another'))))]
        缺 = tuple((d for p, d in 數.items() if p not in 用))
        if 剩 or not all(件):
            return []
        for i, (*格們, 角) in enumerate(件):
            筆.寫('混', *格們, 角色=角, 依=缺 if i == 0 else ())
        return _交代(筆, m)
    件 = []
    for 式 in _兩杯:
        if (m := 式.match(文)):
            for 尾, 杯 in (('', '甲'), ('乙', '乙')):
                整, 成 = (取(m, '整' + 尾), 取(m, '成' + 尾))
                if not 整 or not 成:
                    return []
                件 += [('外', '外', 整, f"整{單(m, '單' + 尾)}·杯{杯}"), ('外', 名(m, '料' + 尾), 成, f'成·杯{杯}')]
            return 完(m)
    for 式 in _杯們:
        if (m := 式.match(文)):
            整, 有 = (取(m, '整'), 取(m, '有') if m.groupdict().get('有') else None)
            成 = None if 有 else 取(m, '成')
            if not 整 or not (有 or 成):
                return []
            件 += [(名(m, '杯'), '外', 整, '整' + 單(m)), (名(m, '杯'), 名(m, '料'), 有 or 成, '有' + 單(m, '單二') if 有 else '成')]
            if m.groupdict().get('成二'):
                件.append((名(m, '杯'), 名(m, '料二'), 取(m, '成二'), '成'))
            return 完(m)
    if (m := _問份.match(文)):
        件.append(('外', 名(m, '料'), 取(m, 'x'), '問份'))
        return 完(m)
    for 式 in _問成:
        if (m := 式.match(文)):
            件.append(('外', 名(m, '料'), 取(m, 'x'), '問成'))
            return 完(m)
    if (m := _問量.match(文)) and m['料'] not in ('money', 'time') and (' of ' in 文 or not m['料'].endswith('s')) and (not re.search('^x (?:[a-z]+ of )?[a-z]+ (?:is|remains) in (?:the )?(?!it\\b|that\\b|the\\b|portion\\b)[a-z]+\\.?$', 文)):
        處 = '外' if not m['處'] else 筆.空('東西', m.start('處'), m['處']) if m['處'] == 'it' else 名(m, '處')
        件.append((處, 名(m, '料'), 取(m, 'x'), '問量'))
        return 完(m)
    for 式 in _倒:
        if (m := 式.match(文)):
            d = 取(m, '量') if m.groupdict().get('量') else 取(m, '成')
            件.append(('外', '外', d, '倒' + 單(m) if m.groupdict().get('量') else '倒成'))
            return 完(m) if d else []
    for 種, 式們 in (('加', _加), ('去', _去)):
        for 式 in 式們:
            if not (m := 式.match(文)):
                continue
            到 = next(((m[f'到料{i}'], i) for i in range(len(_到)) if m.groupdict().get(f'到料{i}')), None)
            d = 取(m, '量') if m.groupdict().get('量') else None
            if m.groupdict().get('量') and (not d) or (not 到 and (not m.groupdict().get('單'))):
                return []
            if not d:
                d = 筆.空('數')
            件.append(('外', 名(m, '料'), d, 種 + 單(m)))
            if 到:
                成 = 取(m, f'到成{到[1]}')
                if not 成:
                    return []
                件.append(('外', 名(m, f'到料{到[1]}'), 成, '到成'))
            return 完(m)
    return []
讀.__name__ = '混合讀者'
