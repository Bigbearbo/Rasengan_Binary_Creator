# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
import 數詞
_表快: dict = {}

def _表() -> dict:
    if not _表快:
        _表快.update(json.loads((Path(__file__).resolve().parent / '英文階梯' / '概念表_分' / '約略詞.json').read_text(encoding='utf-8')))
    return _表快
_數字詞 = None

def _數片() -> str:
    global _數字詞
    if _數字詞 is None:
        字 = [w for w in 數詞.一到(19) if w != 'zero'] + ['twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety']
        _數字詞 = '(?:\\$\\s?)?\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?|(?:an?\\s+)?(?:half|dozen|third|quarter|hundred|thousand)\\b|twice\\b|an\\s+hour\\b|(?:' + '|'.join(sorted(字, key=len, reverse=True)) + ')\\b'
    return _數字詞

def 拆(q: str) -> tuple[str, list[dict]]:
    表 = _表()
    if not 表:
        return (q, [])
    類 = {w: k for k in ('約', '略少') for w in 表.get(k) or []}
    if not re.search('(?i)\\b(?:' + '|'.join((re.escape(w) for w in [*類, *(表.get('數後') or [])])) + ')(?!\\w)', q):
        return (q, [])
    前 = '|'.join((re.escape(w) for w in sorted(類, key=len, reverse=True)))
    後 = '|'.join((re.escape(w) for w in 表.get('數後') or [])) or '(?!)'
    不 = 表.get('不是約略前') or {}
    記: list[dict] = []

    def 換(m):
        詞 = m['w'].lower()
        上 = re.findall('[A-Za-z]+', m.string[:m.start()].rsplit('.', 1)[-1].lower())
        if 上 and 上[-1] in (不.get(詞) or []):
            return m.group(0)
        記.append({'詞': 詞, '類': 類[詞], '數': m['n'].strip()})
        return m['n'][0].upper() + m['n'][1:] if m['w'][0].isupper() else m['n']

    def 換後(m):
        記.append({'詞': m['w'].lower(), '類': '約', '數': m['n'].strip()})
        return m['n']
    import 題文正規
    片 = 題文正規.切句(q, '舊留空白')
    for i in range(0, len(片), 2):
        s = 片[i]
        if not s or s.rstrip().endswith('?'):
            continue
        s = re.sub('\\b(?P<w>' + 前 + ')\\s+(?P<n>' + _數片() + ')', 換, s, flags=re.I)
        片[i] = re.sub('(?P<n>\\b\\d[\\d,]*(?:\\.\\d+)?)\\s+(?P<w>' + 後 + ')\\b', 換後, s, flags=re.I)
    return (''.join(片), 記) if 記 else (q, [])

def _用到(淨: str, 記: list[dict], 答, 解) -> bool:
    數們 = {x['數'].lstrip('$ ').replace(',', '') for x in 記}
    if not all((re.fullmatch('\\d+(?:\\.\\d+)?', n) for n in 數們)):
        return True
    for 變 in (lambda v: v + 1, lambda v: v * 2):

        def 換(m):
            n = m.group(0).replace(',', '')
            if n not in 數們:
                return m.group(0)
            v = 變(float(n))
            return str(int(v)) if v == int(v) else str(v)
        r = 解(re.sub('(?<![\\d.])\\d[\\d,]*(?:\\.\\d+)?(?![\\d])', 換, 淨))
        if r.get('判') != '答' or str(r.get('答')) != str(答):
            return True
    return False

def _加約(文: str, 答) -> str:
    if not 文:
        return 文
    形 = {str(答)}
    if re.fullmatch('\\d{4,}', str(答)):
        形.add(f'{int(str(答)):,}')
    式 = '(?<![\\w.,/$])(?<!about )(\\$\\s?)?(' + '|'.join((re.escape(x) for x in sorted(形, key=len, reverse=True))) + ')(?![\\w/]|[.,]\\d)'
    return re.sub(式, lambda m: 'about ' + (m.group(1) or '') + m.group(2), 文)

def 答(q: str, 解) -> dict:
    淨, 記 = 拆(q)
    if not 記:
        return 解(q)
    r = 解(淨)
    if not isinstance(r, dict):
        return r
    r = dict(r, 約略=記)
    if r.get('判') == '答' and r.get('答') is not None:
        r['約略答'] = _用到(淨, 記, r['答'], 解)
        import 題文正規
        if r['約略答'] and re.search('(?i)\\b(?:' + '|'.join(_表()['剛好']) + ')\\b', 題文正規.切句(q)[-1]):
            return dict(r, 判='拒', 答=None, 因=f"【規則守門】題目只說 {記[0]['詞']} {記[0]['數']}，問的是剛好（原答 {r['答']}）", 類='規則守門', 來源='約略量·問剛好', 約略答=False, 答顯示=None, 答句=None)
        if r['約略答']:
            for k in ('答顯示', '答句'):
                if isinstance(r.get(k), str):
                    r[k] = _加約(r[k], r['答'])
    return r
