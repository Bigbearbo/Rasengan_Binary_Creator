# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
_夾 = Path(__file__).resolve().parent
_詞 = json.loads((_夾 / '高低位置.json').read_text(encoding='utf-8'))

def _或(詞們) -> str:
    return '(?:' + '|'.join((re.escape(w) for w in sorted(詞們, key=len, reverse=True))) + ')'

@lru_cache(maxsize=1)
def _表() -> tuple[dict, dict]:
    import 詞形
    主表 = json.loads((_夾 / '教材' / '讀者' / '量升降句' / '觸發.json').read_text(encoding='utf-8'))
    動 = {}
    for 詞們, 向 in ((_詞['要看方向字'], 0), ([w for w in 主表['升'] if ' ' not in w] + _詞['升'], 1), ([w for w in 主表['降'] if ' ' not in w] + _詞['降'], -1)):
        for w in 詞們:
            for x in [w, *詞形.動詞變化(w).values()]:
                動.setdefault(x, 向)
    動['dove'] = -1
    return (動, {**dict.fromkeys(_詞['往上'], 1), **dict.fromkeys(_詞['往下'], -1)})
_單 = '(?P<單>meters?|feet|foot|kilometers?|km|yards?|inches|centimeters?|cm|m|miles?)'
_初 = re.compile(f"^(?P<冠>An? |The )(?P<物>[a-z]+(?: [a-z]+)?) (?:was|is|started|flew|stood) (?:flying |floating |swimming |at )?(?P<n>\\d+(?:\\.\\d+)?) {_單} (?P<位>{_或(_詞['深'] + _詞['高'])})(?P<餘>.*)$")
_問 = re.compile(f"^(?:(?P<中>.+?), )?[Hh]ow (?:many (?P<單>[a-z]+) )?(?P<位>{_或(_詞['深'] + _詞['高'])}|far (?:below|above) [a-z ]+?) (?:is|was) (?P<誰>it|he|she|the [a-z]+(?: [a-z]+)?)(?: now)?\\?$")

def _別的尺寸(段: str) -> bool:
    import 尺寸句
    m = re.fullmatch('(?i)(?:(?:it|the [a-z]+) (?:is|was) )?(?:\\d+(?:\\.\\d+)?|[a-z]+) [a-z]+ ([a-z]+)', 段.strip())
    return bool(m) and m[1].lower() in 尺寸句.說尺寸的字('形')

def _事(段: str):
    動們, 向們 = _表()
    m = re.match(f"^(?:(?:[Tt]hen|[Ll]ater|[Nn]ext),? )?(?:(?:[Ii]t|[Hh]e|[Ss]he|[Tt]he [a-z]+(?: [a-z]+)?) )?(?:then |later )?(?P<動>[a-z]+)(?P<前>(?: {_或(_詞['再'])})*) (?P<n>\\d+(?:\\.\\d+)?)(?: more)? {_單}(?: (?P<後>{_或(向們)}))?$", 段.strip(' .,'))
    if not m or m['動'] not in 動們:
        return None
    向 = {動們[m['動']], *(向們[w] for w in re.findall('up|down', m['前'])), *([向們[m['後']]] if m['後'] else [])} - {0}
    return (向.pop(), m['n'], m['單']) if len(向) == 1 else None

def _讀(題: str):
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 2 or not (初 := _初.match(句們[0].rstrip('. '))) or (not (問 := _問.match(句們[-1]))):
        return None
    深 = 初['位'] in _詞['深']
    if 深 != (問['位'] in _詞['深'] or 問['位'].startswith('far below')):
        return None
    段們 = [x for s in [re.sub('^,? ?(?:and|but|then) ', '', 初['餘'].strip()), *句們[1:-1]] for x in re.split(',? (?:and|but)(?: then)? |, then ', s.rstrip('. ')) if x.strip() and (not _別的尺寸(x))]
    事們 = [_事(x) for x in 段們]
    if not 事們:
        return None
    if 問['中'] or None in 事們 or {k[2].rstrip('s') for k in 事們} != {初['單'].rstrip('s')}:
        return '不懂'
    高 = float(初['n'])
    for 向, n, _ in 事們:
        高 += (-向 if 深 else 向) * float(n)
        if 高 < 0:
            return '不懂'
    return ('depth' if 深 else 'height', 初['物'], 初['n'], 初['單'], [(-向 if 深 else 向, n) for 向, n, _ in 事們])

def 照題(題: str) -> str:
    r = _讀(題)
    if not isinstance(r, tuple):
        return 題
    量, 物, 起, 單, 事們 = r
    句 = [f'The {量} of the {物} was {起} {單}.'] + [f"The {量} {('increased' if 向 > 0 else 'decreased')} by {n} {單}." for 向, n in 事們]
    return ' '.join(句 + [f'What is the {量} of the {物} now?'])

def _問移動(題: str, 答) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 2 or not (初 := _初.match(句們[0].rstrip('. '))) or (not (問 := re.match('^How (?:many [a-z]+|far) did (?:it|he|she|the [a-z]+(?: [a-z]+)?) ([a-z]+)\\b', 句們[-1]))) or (問[1] not in _表()[0]):
        return ''
    數 = re.findall('\\d+(?:\\.\\d+)?', ' '.join([初['餘'], *句們[1:-1]]))
    return '' if not 數 or str(答) in 數 or str(答) == f'{sum(map(float, 數)):g}' else '問移動了多少，答的是位置'

def 沒動到(題: str, 答) -> str:
    if _讀(題) != '不懂':
        return _問移動(題, 答)
    起 = re.search('\\d+(?:\\.\\d+)?', 題)[0]
    return '上下移動了，答的還是一開始的位置' if str(答) == 起 else ''
自測例 = [('A submarine was 80 meters below sea level and dove another 35 meters deeper. How many meters below sea level is it now?', 115), ('A diver is at 15 meters below sea level and swims up 9 meters. How many meters below sea level is she now?', 6), ('A kite was 45 meters high and climbed 18 meters higher. How many meters high is it now?', 63), ('A climber was 500 meters up a cliff and slid 30 meters down. How many meters up is he now?', 470), ('A whale was 60 meters below sea level. It dove 25 meters. Then it rose 10 meters. How many meters below sea level is it now?', 75), ('A drone was 40 feet above the ground. It descended 15 feet. How many feet above the ground is it now?', 25), ('A tree was 12 feet high. It grew 3 feet. How many feet high is it now?', 15), ('A diver is at 15 meters below sea level and swims 9 meters. How many meters below sea level is she now?', None), ('A submarine was 80 meters below sea level and dove 35 meters deeper. How many meters did it dive?', None), ('A building is 45 meters high and a tower is 18 meters higher. How many meters high is the tower?', None)]
if __name__ == '__main__':
    import 指揮前置
    壞 = 0
    for 題, 標 in 自測例:
        r = 指揮前置.事實表答(題)
        答 = r.get('答') if r.get('判') == '答' else None
        好 = str(答) == str(標)
        壞 += not 好
        print('過' if 好 else '紅', 答, 標, r.get('因') or '', 照題(題), sep='｜')
    print(f'高低位置 {len(自測例) - 壞}/{len(自測例)}')
    raise SystemExit(bool(壞))
