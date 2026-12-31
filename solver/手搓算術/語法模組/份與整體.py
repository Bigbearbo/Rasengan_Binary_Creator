# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 句子成分
import 單位換算
import 每句出事實 as 每
import 詞形
import 開題守門
_詞 = json.loads((Path(__file__).resolve().parent / '份與整體.json').read_text(encoding='utf-8'))
_縮寫 = [(re.compile(a, re.I), b) for a, b in _詞['縮寫']]
_分片 = 每._分片.replace('(?P<f>', '(?:')
_量式 = [(型, re.compile('(?:' + s.replace('{分}', _分片) + ')(?= |$)')) for 型, s in _詞['量'].items()]
_剩基 = re.compile('(?:' + _詞['剩基'] + ')(?= |$)')
_名停, _不變, _限定 = (set(_詞['名停']), set(_詞['不變複數']), '(?:' + '|'.join(_詞['限定']) + ')')
_時 = re.compile('(?:^| )(' + _詞['時'] + ')(?=$| )', re.I)
_句首, _句中 = (re.compile('^(?:' + _詞['句首可去'] + ')\\b,? '), re.compile(' (?:' + _詞['句中可去'] + ')(?= )'))
_合尾, _合頭 = (re.compile(',? (?:' + _詞['合計尾'] + ')$'), re.compile('^(?:' + _詞['合計頭'] + '),? '))
_剩尾, _剩述 = (re.compile(' (?:' + _詞['剩尾'] + ')$'), re.compile('^(?:' + _詞['剩尾'] + ')$'))
_起頭 = re.compile(',? (?:' + _詞['起頭'] + ')(?= |$)')
_be, _每, _單價動, _每個尾, _總動 = (_詞[k] for k in ('be', '每', '單價動', '每個尾', '總動'))
_地 = re.compile(' (' + _詞['地'] + ')$')
_數 = '\\d+(?:\\.\\d+)?'
_人 = '(?:[A-Z][a-z]+(?: [A-Z][a-z]+)?|he|she|they|it|him|her|them|' + '(?:the|a|an|his|her|their|one|this|that|my) (?!rest\\b|other|remain)[a-z-]+(?: [a-z-]+)??)'
_人長 = _人[:-3] + ')'
_附 = re.compile(" (to|for|on|in|at|with|from|into|inside) ((?:(?:the|a|an|his|her|their|another|one) )?[A-Za-z][A-Za-z'-]*(?: [a-z-]+){0,2})$")
_代 = {'he', 'she', 'they', 'it', 'him', 'her', 'them'}
_虛 = set(_詞['虛'])
_不在了 = set(_詞['不在了'])

class 不懂(Exception):
    pass

@lru_cache(None)
def 說不在(樣: str) -> bool:
    return 樣.lower() in _不在了 or 樣.lower() in _詞['不在了的片語']

def 根(w: str) -> str:
    w = re.sub("'s?$", '', w.lower())
    if w == 'ones':
        return 'one'
    return w if w in _虛 else 詞形.動詞原形(w) or 詞形.幹(w) or w
_組 = {}
for _g, _ws in _詞['互斥組'].items():
    for _w in _ws:
        _組.setdefault(根(_w), set()).add(_g)
_集 = {k: {根(w) for w in _詞[k]} for k in ('不可數', '錢', '通稱', '真類', '人稱', '部件', '單個部件', '持', '養', '留', '活動', '取用', '失補', '得補', '收到', '賺付', '單選動', '染', '離開', '看到', '處理', '吃喝', '向誰拿', '被動不明', '平均詞', '成人', '靜動', '小孩')}
_近 = [{根(w) for w in g} for g in _詞['互斥同邊']]

def 哪幾種分法(字: str) -> set:
    return {*_組.get(根(字), ())}

def 互斥(甲: str, 乙: str) -> bool:
    a, b = (根(甲), 根(乙))
    return a != b and (bool(_組.get(a, set()) & _組.get(b, set())) or any(({a, b} <= set(g) for g in _詞['互斥_點名'].values()))) and (not any(({a, b} <= g for g in _近)))
_也 = re.compile('\\b(?:' + _詞['也'] + ')\\b', re.I)
_同動 = [{根(w) for w in g} for g in _詞['同動']]

def _詞根(s: str) -> frozenset:
    return frozenset((根(w) for w in re.findall("[A-Za-z][A-Za-z'-]*", s) if w.lower() not in _虛))

def _複數(w: str) -> bool:
    return w in _不變 or (w.endswith('s') and (not w.endswith('ss')) and (詞形.幹(w) != w))

@lru_cache(None)
def _屬(a: str, b: str) -> bool:
    from 常識 import 集合
    return 集合.屬於(a, b).get('值') == 1

def _只算是的(z, g, 名: str):
    from 常識 import 集合
    判 = [(p['值'], 集合.屬於(p['頭'], 名)['值'] if p.get('頭') else None) for p in g['份']]
    是 = [v for v, x in 判 if x == 1]
    if len(是) == len(判) or all((x is None for _, x in 判)):
        return None
    if not 是 or any((x is None for _, x in 判)):
        raise 不懂(f'有的東西算不算 {名} 說不準')
    v = z.新(名, 'item')
    z.加總(v, 是)
    return v

def _合稱(g, 名: str, 題: str) -> bool:
    from 常識 import 集合
    種 = [p.get('頭') for p in g['份']]
    地 = {根(w) for w in re.findall('\\b(?:an?|the) ([a-z]+)', 題)}
    return len(種) > 1 and all(種) and any((all((集合.合稱(a, b, 名, c)['值'] == 1 for a, b in zip(種, 種[1:]))) for c in 地 if 集合.屬於(名, c).get('方式') == '成員'))

def _是人(a: str) -> bool:
    return _屬(a, 'person') and (not _屬(a, 'animal'))

def _一人一物(p: str, q: str) -> bool:
    from 常識 import 集合
    return any((_是人(a) and (集合.屬於(b, 'person').get('值') == 0 or _屬(b, 'animal')) for a, b in ((p, q), (q, p))))

@lru_cache(None)
def _每件(種: str, 部: str):
    if 部 in _集['單個部件']:
        return F(1) if _屬(種, 'animal') or _屬(種, 'person') else None
    from 分層 import 常識工具
    r = 常識工具.查(種, 部)
    if not r or (r[1].startswith('WordNet') and r[1].split('：')[1].split('.')[0] != 種):
        return None
    return r[0]

def _名詞(s: str) -> list:
    s0 = s = s.lstrip()
    字, 出 = ([], [])
    while (m := re.match('([a-z][a-z-]*)(?= |$|,)', s)) and m[1] not in _名停 and (len(字) < 4):
        字.append(m[1])
        s = s[m.end():].lstrip()
        if _複數(m[1]):
            if 單位換算.單位(m[1]) and (m2 := re.match('of (?!the\\b|them\\b|his\\b|her\\b|their\\b|it\\b)([a-z]+)(?= |$|,)', s)):
                字, s = ([*字[:-1], m2[1], 字[-1]], s[m2.end():].lstrip())
            出.append((字, s))
            break
    return 出 + [([], s0)]

def _量(s: str) -> list:
    if (m0 := re.match('a [a-z]+ (?:of|with|containing) (?=\\d)', s)):
        s = s[m0.end():]
    out = []
    for 型, 式 in _量式:
        m = 式.match(s)
        if not m:
            continue
        if 型 == '除':
            q = {'型': '除', '數': F(m['除數']), '字': [], '基': None}
            餘 = s[m.end():].lstrip()
            名 = re.sub('^(?:them|(?:the|his|her|their)\\b) ?', '', m['除名'] or '').split()
            out += [(dict(q, 字=名), 餘)] if 名 else [(dict(q, 字=字), 餘2) for 字, 餘2 in _名詞(餘)]
            continue
        g = {k: v for k, v in m.groupdict().items() if v}
        q = {'型': 型, '數': None, '字': [], '基': None}
        if 型 == '數':
            q['數'] = F(g['數'])
        elif 型 == '分':
            q['數'] = 每._分值(g['分'])
        elif 型 == '剩' and '剩數' in g:
            q['數'] = F(g['剩數'])
        elif 型 == '又':
            n = g.get('又數') or g.get('又數2') or ''
            q['數'] = F(n) if n[:1].isdigit() else None
        餘 = s[m.end():].lstrip()
        if 餘.startswith('of '):
            out += [(dict(q, 基=基), 餘2) for 基, 餘2 in _基(餘[3:])]
            continue
        if 型 == '數' and q['數'] == 1 and (m1 := re.match('([a-z-]+)(?= |$)', 餘)) and (m1[1] not in _名停):
            out.append((dict(q, 字=[m1[1]]), 餘[m1.end():].lstrip()))
        out += [(dict(q, 字=字), 餘2) for 字, 餘2 in _名詞(餘)]
    return out

def _基(s: str) -> list:
    if (m := _剩基.match(s)):
        n = re.match('(?:the|his|her|their) (?:remaining|leftover|other|rest of the) (?!ones\\b)([a-z -]+)$', m[0])
        return [({'型': '剩', '字': n[1].split() if n else []}, s[m.end():].lstrip())]
    for w in _詞['指回']:
        if re.match(w + '(?= |$)', s):
            return [({'型': '指', '字': []}, s[len(w):].lstrip())]
    if (m := re.match('(?:the|his|her|their) ([a-z-]+) (?:that|who|which) (?:' + _be + ') not ([a-z-]+)(?= |$)', s)):
        if _複數(m[1]):
            return [({'型': '非份', '字': [m[1]], '述': m[2]}, s[m.end():].lstrip())]
    if (m := re.match(_限定 + ' (?:(' + _數 + ') )?', s)):
        return [({'型': '名', '數': F(m[1]) if m[1] else None, '字': 字}, 餘) for 字, 餘 in _名詞(s[m.end():]) if 字]
    return []

def _清(s: str) -> tuple:
    旗 = {'合': False, '時': []}
    while (t := _句首.sub('', s, 1)) != s:
        s = t
    s = _句中.sub('', ' ' + s).strip()
    for 式 in (_合頭, _合尾):
        if 式.search(s):
            旗['合'], s = (True, 式.sub('', s))
    旗['時'] = [m[1] for m in _時.finditer(s)]
    s = _時.sub('', s).strip(' ,')
    if _合尾.search(s):
        旗['合'], s = (True, _合尾.sub('', s))
    return (s, 旗)

def _項們(s: str):
    裸 = lambda 字: {'型': '裸', '數': None, '字': 字, '基': None}
    if (m := re.match('(?:(' + _數 + ') )?((?:[a-z-]+, )*[a-z-]+,? and [a-z-]+) ([a-z-]+)$', s)):
        形 = re.split(',? and |, ', m[2])
        if _複數(m[3]) and len(形) > 1 and (not any((w in _名停 or _複數(w) for w in 形))):
            頭 = [{'型': '數', '數': F(m[1]), '字': [m[3]], '基': None}] if m[1] else []
            return (頭 + [裸([w, m[3]]) for w in 形], bool(m[1]))
    if re.fullmatch(_數, s):
        return ([dict(裸([]), 型='數', 數=F(s))], False)
    出, 餘 = ([], s)
    while 餘:
        候 = [(q, r) for q, r in _量(餘) if (q['字'] or q['型'] == '剩') and (not q['基'])]
        候 += [(dict(q, 字=['ones'], 基=None), r) for q, r in _量(餘) if q['型'] == '數' and q['基'] and (q['基']['型'] == '指')]
        if not 候:
            候 = [(裸(字), r) for 字, r in _名詞(re.sub('^both ', '', 餘)) if 字]
        if not 候:
            m = re.match('(' + _數 + '|some|several) ([a-z-]+(?: [a-z-]+)?)(?=,| and )', 餘)
            if not m or any((w in _名停 for w in m[2].split())):
                return (None, False)
            數 = m[1][0].isdigit()
            候 = [({'型': '數' if 數 else '些', '數': F(m[1]) if 數 else None, '字': m[2].split(), '基': None, '借': True}, 餘[m.end():].lstrip())]
        q, 餘 = 候[0]
        if (m := re.match('(?:at|for|costing|worth) (' + _數 + ') ([a-z]+) ' + _每個尾, 餘)):
            q, 餘 = (dict(q, 價=(根(m[2]), F(m[1]))), 餘[m.end():].lstrip())
        出.append(q)
        if 餘:
            m = re.match('(?:, and |and |, )', 餘)
            if not m:
                return (None, False)
            餘 = 餘[m.end():]
    if not 出:
        return (None, False)
    if any((q.get('借') for q in 出)):
        if 出[-1].get('借') or not 出[-1]['字']:
            return (None, False)
        出 = [dict(q, 字=q['字'] + 出[-1]['字'][-1:]) if q.get('借') else q for q in 出]
    if len(出) > 1 and 出[0]['型'] == '數' and all((q['型'] == '裸' for q in 出[1:])):
        return ([出[0]] + [裸(q['字']) for q in 出], True)
    return (出, False)

def _附們(s: str):
    出 = []
    while (m := _附.search(' ' + s)) and len(出) < 2 and (not re.search('\\b(?:and|or|left)\\b', m[2])):
        s, 出 = ((' ' + s)[:m.start()].strip(), [(m[1], m[2])] + 出)
    return (s, 出)

def _是動詞(w: str) -> bool:
    return bool(w.isalpha() and w.islower() and (w not in _名停) and 詞形.動詞原形(w))

def _子句(s: str, 前: dict) -> dict | None:
    s, 旗 = _清(s)
    if not s:
        return None
    頭 = '^(?:there ' + _be + ' |(?P<主>' + _人 + ') (?:has|have|had) )'
    倍 = '|'.join(_詞['倍字'])
    if (m := re.match(頭 + '(?:(?P<倍>' + 倍 + ')|(?P<n>' + _數 + ') times) as many (?P<甲>[a-z -]+?) as (?P<乙>[a-z -]+)$', s)):
        return {'種': '比', '主': m['主'], '甲': m['甲'], '乙': m['乙'], '倍': F(_詞['倍字'][m['倍']]) if m['倍'] else F(m['n'])}
    if (m := re.match(頭 + '(?P<n>' + _數 + ') (?P<向>more|fewer|less) (?P<甲>[a-z -]+?) than (?P<乙>[a-z -]+)$', s)):
        甲, 乙 = (m['甲'], m['乙']) if m['向'] == 'more' else (m['乙'], m['甲'])
        return {'種': '比', '主': m['主'], '甲': 甲, '乙': 乙, '差': F(m['n'])}
    if (m := re.match('^' + _每 + ' ([a-z -]+?) ' + _單價動 + ' (' + _數 + ') ([a-z]+)$', s)) and 根(m[3]) in _集['部件'] | _集['單個部件'] | _集['錢']:
        return {'種': '每', '類': m[1], '數': F(m[2]), '位': 根(m[3])}
    if (m := re.match('^(?:the )?([a-z -]+?) ' + _單價動 + ' (' + _數 + ') ([a-z]+) ' + _每個尾 + '$', s)):
        return {'種': '每', '類': m[1], '數': F(m[2]), '位': 根(m[3])}
    if (m := re.match('^(?:each|every|all|all of)(?: the)? ([a-z]+) ' + _be + ' (?:either )?([a-z -]+(?:, [a-z -]+)*),? or ([a-z -]+)$', s)):
        return {'種': '類', '名': m[1], '類們': [*m[2].split(', '), m[3]]}
    if (m := re.match('^(?:the )?total(?: cost| price| amount| bill)? ' + _be + ' (' + _數 + ') ([a-z]+)$', s)):
        return {'種': '總', '主': None, '數': F(m[1]), '位': 根(m[2])}
    if (m := re.match('^the (?:number of )?([a-z -]+?) (?:number|' + _be + ') (' + _數 + ')$', s)):
        return {'種': '數', '類': m[1], '數': F(m[2])}
    地 = None
    if (m := re.match('^(' + _詞['地'] + '),? (?=there )', s)):
        地, s = (m[1], s[m.end():])
    if (m := re.match('^there ' + _be + ' (.+)$', s)):
        for 體, 處 in [(m[1], 地)] + ([(m[1][:x.start()], x[1])] if not 地 and (x := _地.search(m[1])) else []):
            項, 合 = _項們(_剩尾.sub('', 體))
            if 項:
                return {'種': '有', '主': None, '地': 處, '項': 項, '合': 合, '剩': bool(_剩尾.search(體) or _剩尾.search(m[1])), '合計': 旗['合'], '時': 旗['時']}
        return None
    for 人式 in (_人, _人長):
        m = re.match('^(?P<主>' + 人式 + ')(?: (?:of|with) (?P<總>\\d+ [a-z]+))? (?P<動>[a-z]+) (?P<體>.+)$', s)
        if not m:
            break
        v, 體 = (根(m['動']), m['體'])
        if m['主'].split()[-1] in _名停 - {'he', 'she', 'they', 'it'}:
            break
        if v in _集['持'] or m['動'] in ('has', 'have', 'had') or (v in _集['養'] and (not 旗['時']) and re.match('a |the ', m['主'])):
            for t in dict.fromkeys((_剩尾.sub('', 體), _地.sub('', 體))):
                項, 合 = _項們(t)
                if 項:
                    return {'種': '有', '主': m['主'], '動': m['動'], '地': None, '項': 項, '合': 合, '剩': bool(_剩尾.search(體)), '合計': 旗['合'], '時': 旗['時'], '總': m['總']}
    if (m := re.match('^(?:the )?([a-z -]+|[A-Z][a-z]+) (?:' + _總動 + ') (' + _數 + ') ([a-z]+)$', s)) and 根(m[3]) in _集['錢'] and (not _量(s)):
        if 旗['合'] or 'ticket' in m[1] or 前 == {}:
            return {'種': '總', '主': m[1], '數': F(m[2]), '位': 根(m[3]), '原': None}
    if (m := re.match('^(?P<n>' + _數 + ') (?P<甲>[a-z -]+?) (?:' + _詞['佔'] + ') (?P<分>' + _分片 + ') of (?:(?P<冠>a|an|the|his|her|their) )(?P<乙>[a-z -]+?)(?: (?P<地>(?:in|on|at) (?:a|an|the|his|her|their) [a-z ]+))?$', s)):
        if _複數(m['甲'].split()[-1]) or F(m['n']) == 1:
            return {'種': '佔', '數': F(m['n']), '甲': m['甲'], '分': 每._分值(m['分']), '乙': m['乙'], '地': m['地']}
    if (m := re.match('^the ratio of (?P<甲>[a-z -]+?) to (?P<乙>[a-z -]+?) (?:is|was) (?P<a>\\d+)(?::| to )(?P<b>\\d+)$', s)):
        return {'種': '比', '主': None, '甲': m['甲'], '乙': m['乙'], '倍': F(int(m['a']), int(m['b'])) if int(m['b']) else F(0), '用': (F(m['a']), F(m['b']))}
    一份 = '(?:all(?: of)?|' + _分片 + ' of|' + _數 + ' of)(?: the)? [a-z]+'
    if (m := re.match('^(' + 一份 + '(?:, ' + 一份 + ')*,? and ' + 一份 + ') (.+)$', s)) and (_是動詞(m[2].split()[0]) or m[2].startswith('have ')) and (not re.search('\\d', m[2])):
        各 = []
        for x in re.split(',? and |, ', m[1]):
            y = re.match('(?:(all)(?: of)?|(' + _分片 + ') of|(' + _數 + ') of)(?: the)? ([a-z]+)$', x)
            各.append((y[4], F(1) if y[1] else 每._分值(y[2]) if y[2] else None, F(y[3]) if y[3] else None))
        return {'種': '同做', '各': 各, '述': m[2]}
    for q, 餘 in _量(s):
        if (m := re.match('^' + _be + ' (.+)$', 餘)):
            return _述(q, m[1], 旗, True)
        首 = 餘.split()[0] if 餘 else ''
        if 前.get('種') == '每':
            return None
        if 前.get('種') == '是' and 前.get('be') and 餘 and (not re.search('\\d', 餘)) and (not 餘.startswith(('to ', 'of '))) and (首 not in ('do', 'did', 'does')):
            return _述(q, 餘, 旗, True)
        if q['型'] != '又' and (首 in ('do', 'did', 'does') or ((前.get('動') is None or 前.get('種') == '有') and _是動詞(首) and (根(首) not in _組 or 首 != 根(首)))):
            return _述(q, 餘, 旗, False)
    主, 動, 餘 = (前.get('主'), None, None)
    if (m := re.match('^(?P<主>' + _人 + ') (?P<體>.+)$', s)):
        for 主長 in dict.fromkeys((m['主'], m['主'].rsplit(' ', 1)[0])):
            體 = s[len(主長):].strip()
            if 體 and _是動詞(體.split()[0]) and (主長 not in ('the', 'a', 'an', 'his', 'her', 'their', 'one', 'this', 'that', 'my')):
                主, 動 = (主長, 體.split()[0])
                餘 = 體[len(動):].strip()
                break
    if 動 is None and 主 is not None:
        w = s.split()[0]
        if _是動詞(w) and (not _量(s)):
            動, 餘 = (w, s[len(w):].strip())
        elif w in ('has', 'have', 'had'):
            項, 合 = _項們(_剩尾.sub('', s[len(w):].strip()))
            return 項 and {'種': '有', '主': 主, '動': w, '地': None, '項': 項, '合': 合, '剩': bool(_剩尾.search(s)), '合計': 旗['合'], '時': 旗['時']}
        elif 前.get('動'):
            動, 餘 = (前['動'], s)
    if 動 is None or not 餘:
        return None
    附詞 = '(?:' + '|'.join(_詞['動詞附']) + ')\\b ?'
    餘, 收 = (re.sub('^' + 附詞 + '(?=.)', '', 餘), None)
    if not _量(餘) and (m := re.match('^(' + _人 + ') (?=.)', 餘)):
        for 收長 in dict.fromkeys((m[1], m[1].rsplit(' ', 1)[0])):
            if _量(餘[len(收長):].strip()):
                收, 餘 = (收長, 餘[len(收長):].strip())
                break
    for q, 尾 in _量(餘):
        if 根(動) in _集['染'] and re.fullmatch('[a-z]+', 尾):
            return {'種': '染', '主': 主, '動': 動, '量': q, '述': 尾}
        剩, 附 = _附們(re.sub('^' + 附詞, '', 尾))
        if not 剩:
            return {'種': '事', '主': 主, '動': 動, '量': q, '收': 收 or next((x for p, x in 附 if p == 'to'), None), '附': 附, '時': 旗['時'], '合計': 旗['合']}
    return None

def _述(q, 述, 旗, be):
    價 = None
    if (m := re.search(' (?:at|for|costing|worth) (' + _數 + ') ([a-z]+) ' + _每個尾 + '$', 述)):
        價, 述 = ((根(m[2]), F(m[1])), 述[:m.start()])
    if (m := re.match('(?:(?:do|did|does|can|have|has|had) )?not (.+)$', 述)):
        述 = m[1]
    if len(述.split()) > 7 or re.search('\\d|\\b(?:and|or|than|as|some|rest|more|less|half|except|but|not|no|never|neither|none|each|who|that)\\b', 述):
        return None
    return {'種': '是', '量': q, '述': 述, '否': bool(m), 'be': be, '價': 價, '時': 旗['時']}

def _切子句(s: str) -> list:

    def 走(s, 前, 深):
        if (c := _子句(s, 前)):
            return [c]
        if 深 > 5:
            return None
        for m in reversed(list(re.finditer(',? and (?:then )?|,? but |; |,? while |, (?:then )?', s))):
            if (c := _子句(s[:m.start()], 前)):
                前2 = dict(c, 主=前.get('主')) if c['種'] == '是' else dict(c)
                if (餘 := 走(s[m.end():], 前2, 深 + 1)):
                    return [c, *餘]
        return None
    if (r := 走(s, {}, 0)):
        return r
    raise 不懂(f'讀不懂「{s}」')

class 帳:

    def __init__(self):
        self.名, self.行, self.些, self.群們, self.事們, self.價, self.主詞, self.類們, self.延後, self.人們 = ({}, [], set(), [], [], {}, None, [], [], [])
        self.可直答, self.用過, self.無重疊 = (set(), set(), False)

    def 新(self, 字, 物='item'):
        v = f'v{len(self.名) + 1}'
        self.名[v] = (re.sub('[^a-z ]', '', 字.lower()).strip() or 'part', 物)
        return v

    def 等於(self, v, n):
        self.行.append(('量', v, F(n)))

    def 倍於(self, a, b, k):
        self.行.append(('倍', a, b, F(k)))

    def 加總(self, 整, 份):
        if len(份) == 1:
            self.倍於(份[0], 整, 1)
        else:
            self.行.append(('和', 整, list(份)))

    def 誰(self, s, 收=False):
        s = s.strip()
        if s.lower() in _代:
            性 = {'he': 'm', 'him': 'm', 'she': 'f', 'her': 'f'}.get(s)
            if 性 is None and (not 收) and (not self.主詞) and self.群們:
                return None
            合 = [p for p in self.人們 if not 性 or 每._人性別(p.split()[0]) in (性, None)]
            if len(合) > 1 or 收 or (not self.主詞) or (性 and 每._人性別(self.主詞.split()[0]) not in (性, None)):
                raise 不懂(f'{s} 是誰')
            return self.主詞
        w = re.sub('^(?:the|a|an|his|her|their|one|this|that|my) ', '', s)
        if not w[0].isupper():
            return ' '.join((根(x) for x in w.split()))
        if not 收 and w not in self.人們:
            self.人們.append(w)
        return w

    def 開群(self, 名, 主, 地=None, 飾=frozenset(), 值=None, 動=None, 現=None, 父=None):
        v = 現 or self.新(' '.join([主 or '', *sorted(飾), 名 or 'all']), 名 or 'item')
        if 值 is not None:
            self.等於(v, 值)
        g = {'名': 名, '主': 主, '地': _詞根(地 or ''), '飾': frozenset(飾), '起': v, '現': v, '動': 動, '份': [], '底': v, '底份': [], '封': False, '出': 0, '事': 0, '種': False, '父': 父}
        self.群們.append(g)
        return g

    def 群詞(self, g):
        return {x for x in (g['名'], g['動']) if x} | g['地'] | {根(w) for w in (g['主'] or '').split()} | g['飾']

    def 不同主(self, g, 主):
        return bool(主 and g['主'] and (g['主'] != 主) and 主[0].isupper() and g['主'][0].isupper())

    def 找群(self, 字, 主=None):
        候 = [g for g in reversed(self.群們) if not self.不同主(g, 主)]
        形 = frozenset((根(w) for w in 字[:-1]))
        if not 字 or 根(字[-1]) == 'one':
            return (候[0] if 候 else None, 形)
        名 = 根(字[-1])
        for g in 候 if 形 else ():
            for p in g['份']:
                if g['名'] == 名 and p['詞'] == 形 and (not p['否']) and (not p.get('沒給')):
                    p['群'] = p.get('群') or self.開群(名, g['主'], None, 形, 現=p['值'], 父=g)
                    return (p['群'], frozenset())
        for g in 候:
            if not 形 and g['父'] and (g['父']['名'] == 名):
                continue
            if (g['名'] == 名 or {g['名'], 名} <= _集['錢']) and (not g['飾'] or not 形 or g['飾'] == 形):
                return (g, 形 - g['飾'])
        for g in 候:
            for p in g['份']:
                if p['詞'] == 形 | {名}:
                    p['群'] = p.get('群') or self.開群(名, g['主'], None, 形, 現=p['值'], 父=g)
                    return (p['群'], frozenset())
        if 形 and 名 in _集['人稱']:
            中 = [(g, p) for g in 候 for p in g['份'] if p['類'] == '動' and 形 <= p['詞'] and (not p['否'])]
            if len(中) == 1:
                g, p = 中[0]
                p['群'] = p.get('群') or self.開群(g['名'], g['主'], None, 形, 現=p['值'], 父=g)
                return (p['群'], frozenset())
        for g in 候:
            if g['種'] and (not 形) and (名 in _集['通稱']):
                return (g, frozenset())
        return (None, 形)

    def 可分(self, g, 名):
        if g['名'] in _集['人稱']:
            return bool(_組.get(名, set()) & {'性別', '長幼', '身分'})
        return g['名'] in _集['通稱'] and _屬(名, g['名'])

    def 互斥(self, a, b):
        x, y = (a['詞'], b['詞'])
        if x == y:
            return a['否'] != b['否']
        if a['否'] or b['否']:
            return False
        if any((p != q and _組.get(p, set()) & _組.get(q, set()) for p in x - y for q in y - x)):
            return True
        if a['類'] != b['類']:
            return False
        p, q = (a['頭'], b['頭'])
        if a['類'] == '名':
            if _是人(p) != _是人(q):
                return _一人一物(p, q)
            果 = p != q and all((_屬(w, 'fruit') for w in (p, q)))
            組 = lambda w: _組.get(w, set()) - ({'味'} if 果 else set())
            return not (p == q or 組(p) or 組(q) or _是人(p) or _屬(p, q) or _屬(q, p))
        if a['類'] == '地':
            return a['介'] == b['介']
        if a['類'] == '動':
            return a['餘'] or b['餘'] or (p == q and p in _集['單選動'])
        return False

    def 加份(self, g, q, 份):
        舊 = next((p for p in g['份'] if p['詞'] == 份['詞'] and p['否'] == 份['否'] and p.get('沒給')), None)
        if 舊 and (not g['事']) and (q['型'] in ('數', '分') or (q['型'] == '剩' and len(g['份']) == 2 and g['封'])):
            舊['沒給'] = False
            if q['型'] == '分':
                if q['基'] and q['基']['型'] == '剩':
                    raise 不懂('種類講完了，哪來的 rest')
                self.倍於(舊['值'], g['現'], q['數'])
            elif q['數'] is not None:
                self.等於(舊['值'], q['數'])
            elif all((p.get('沒給') for p in g['份'] if p is not 舊)):
                raise 不懂('前面沒有講過份')
            return 舊
        if g['封']:
            raise 不懂('份已經講完了')
        份['沒給'] = q['數'] is None and q['型'] != '剩'
        份['只是樣子'] = bool(q['基'] and q['基']['型'] in ('名', '指')) and 份['類'] in ('形', '名') and (not 份['否']) and all((w not in _不在了 and (w in _組 or not 詞形.動詞原形(w)) for w in 份['詞']))
        if q['型'] == '又':
            raise 不懂('more 不是整體的一份')
        份['餘'] = q['型'] == '剩'
        基剩 = bool(q['基'] and q['基']['型'] == '剩')
        if g['飾'] and 份['餘'] and (not g['父']):
            raise 不懂('只講了一種，不知道其餘的整體')
        if g['出'] and (not 份['餘']) and (not 基剩) and (not g['份']):
            raise 不懂('拿走以後說的份，不知道是算原來的還是剩下的')
        if 份['餘'] and (not g['份']) and (not g['出']):
            raise 不懂('前面沒有講過份')
        for p in g['份']:
            if not self.無重疊 and (not self.互斥(p, 份)):
                raise 不懂(f"{'/'.join(sorted(p['詞']))} 和 {'/'.join(sorted(份['詞']))} 可能重疊")
        v = 份['值'] = self.取(g, q, ' '.join([*sorted(份['詞']), g['名'] or '']))
        g['份'].append(份)
        g['底份'].append(v)
        if 份['餘']:
            self.封(g)
        return 份

    def 封(self, g):
        if not g['封']:
            self.加總(g['底'], g['底份'])
            g['封'] = True

    def 取(self, g, q, 字):
        if q['型'] == '除':
            raise 不懂('all but 只有拿走、或說是哪一種的時候才懂')
        基 = q['基']
        if 基 and 基['型'] == '非份':
            中 = [p for p in g['份'] if not p['否'] and p['詞'] == _詞根(基['述']) - {g['名']}]
            if len(中) != 1 or g['事'] or q['型'] not in ('分', '數'):
                raise 不懂('不是那一份的，是哪些')
            餘 = self.新('not ' + 基['述'], g['名'] or 'item')
            self.加總(g['現'], [中[0]['值'], 餘])
            v = self.新(字, g['名'] or 'item')
            self.倍於(v, 餘, q['數']) if q['型'] == '分' else self.等於(v, q['數'])
            外 = self.新('else', g['名'] or 'item')
            self.加總(餘, [v, 外])
            return v
        if 基 and 基['型'] == '剩':
            if not g['底份'] and (not g['出']):
                raise 不懂('前面沒有講過份，哪來的 rest')
            if g['底份']:
                r = self.新('rest ' + (g['名'] or ''), g['名'] or 'item')
                self.加總(g['底'], [*g['底份'], r])
                g['底'], g['底份'] = (r, [])
        elif 基 and 基.get('數') is not None:
            if g['事']:
                raise 不懂('of the N 是哪一刻')
            self.等於(g['現'], 基['數'])
        v = self.新(字, g['名'] or 'item')
        if q['型'] == '分':
            if not (基 and 基['型'] == '剩') and (g['出'] or g['底'] != g['現']):
                raise 不懂('已經拿走過一些，幾分之幾是哪一刻的說不清')
            if g.get('剛入') and 基 and (基['型'] == '指'):
                raise 不懂('them 是新來的還是全部')
            self.倍於(v, g['底'] if 基 and 基['型'] == '剩' else g['現'], q['數'])
        elif q['數'] is not None:
            self.等於(v, q['數'])
        elif q['型'] == '全':
            self.倍於(v, g['現'], 1)
        else:
            self.些.add(v)
        return v

    def 份述(self, 述, g, 否=False):
        字 = 述.split()
        詞 = _詞根(述) - {g['名']}
        if not 詞 or 字[0] == 'left':
            raise 不懂(f'「{述}」沒有分出一份')
        頭 = 根(字[-1])
        份 = {'詞': 詞, '類': '形', '頭': 頭, '否': 否, '餘': False}
        if (m := re.match('(?:parked |kept |stored )?(in|on|at|under|from|inside|near) ', 述)):
            份.update(類='地', 介=m[1])
        elif 根(字[0]) == 'have' or (_是動詞(字[0]) and (not _複數(字[0])) and (根(字[0]) not in _組) and (頭 != g['名'])) or (_是動詞(字[0]) and len(字) > 1 and (not _複數(字[-1])) and (根(字[0]) not in _組)):
            份.update(類='動', 頭=根(字[0]))
        elif _複數(字[-1]) and 頭 != g['名']:
            份['類'] = '名'
        return 份
_裸量 = {'型': '裸', '數': None, '字': [], '基': None}

def _讀子句(z: 帳, c: dict):
    if c['種'] == '有':
        if c['主']:
            誰 = z.誰(c['主'])
            c = dict(c, 主=誰)
        _讀有(z, c)
    else:
        {'事': _讀事, '是': _讀是, '染': _讀染, '比': _讀比, '每': _讀每, '類': _讀類, '總': _讀總, '數': _讀數, '佔': _讀佔, '同做': _讀同做}[c['種']](z, c)

def _讀佔(z, c):
    if z.群們:
        raise 不懂('前面講過別的東西，佔的是哪個整體')
    if not 0 < c['分'] < 1:
        raise 不懂('佔的不是一部分')
    乙, 甲 = (c['乙'].split(), c['甲'].split())
    集體 = not _複數(乙[-1])
    if 集體 and (c['地'] or len(乙) > 2 or (not any((_是成員(w, 根(乙[-1])) for w in ('member', 'student', 'player', 'person', 根(甲[-1])))))):
        raise 不懂('整體不是一群')
    g = z.開群(None, 根(乙[-1])) if 集體 else z.開群(根(乙[-1]), None, c['地'], frozenset((根(w) for w in 乙[:-1])))
    if 集體:
        g['集體'] = 根(乙[-1])
        g['地'] = frozenset((根(w) for w in 乙[:-1]))
    無名 = 集體 and len(甲) == 1 and _是成員(根(甲[0]), g['集體']) or (not 集體 and 根(甲[-1]) == g['名'] and (len(甲) == 1))
    v = z.新(c['甲'], g['名'] or 'item')
    z.等於(v, c['數'])
    z.倍於(v, g['現'], c['分'])
    if not 無名:
        份 = dict(z.份述(c['甲'], g), 值=v, 沒給=False)
        g['份'].append(份)
        g['底份'].append(v)

def _讀重疊(z, 三):
    if any((c['種'] != '是' or c['否'] or c['量']['型'] not in ('數', '分') or ((c['量']['基'] or {}).get('型') == '剩') for c in 三)):
        raise 不懂('重疊的三個數')
    g = _選群(z, 三[0]['量'])
    if g['份'] or g['事']:
        raise 不懂('重疊以前就分過')
    a, b = (z.份述(c['述'], g) for c in 三[:2])
    if a['類'] != b['類'] or a['詞'] == b['詞'] or (a['類'] == '動' and a['頭'] != b['頭']):
        raise 不懂('both 說的不是同一類事')
    va, vb, 都 = (z.取(g, c['量'], c['述']) for c in 三)
    只a, 只b, 無 = (z.新(x, g['名'] or 'item') for x in ('only ' + 三[0]['述'], 'only ' + 三[1]['述'], 'neither'))
    z.加總(va, [只a, 都])
    z.加總(vb, [只b, 都])
    z.加總(g['現'], [只a, 只b, 都, 無])
    z.可直答 |= {va, vb, 都}
    g['重'] = {'甲': (a, va, 只a), '乙': (b, vb, 只b), '都': 都, '無': 無}

def _問重疊(z, g, 尾: str):
    重, 尾 = (g['重'], 尾.strip())
    (a, va, 只a), (b, vb, 只b) = (重['甲'], 重['乙'])
    共 = a['詞'] & b['詞']
    詞 = _詞根(re.sub('\\b(?:exactly|only|just|at least|either|or|both|and|neither|nor|one|of|two|\\d+|activit(?:y|ies)|languages?|subjects?|groups?|things?|not)\\b', ' ', 尾))
    if 詞 - 共 - (a['詞'] | b['詞']) - {g['名']}:
        raise 不懂('重疊的問句')
    特 = 詞 - 共 - {g['名']}
    兩, 甲, 乙 = (not 特 or 特 == (a['詞'] | b['詞']) - 共, 特 == a['詞'] - 共, 特 == b['詞'] - 共)

    def 和(*份):
        v = z.新('union', g['名'] or 'item')
        z.加總(v, list(份))
        return v
    if re.search('\\bneither\\b', 尾) and 兩:
        return 重['無']
    if re.search('\\bonly\\b.*\\b(?:one|1)\\b', 尾) and 兩:
        return 和(只a, 只b)
    if re.search('\\bboth\\b', 尾) and 兩:
        return 重['都']
    if re.search('\\b(?:at least one|or)\\b', 尾) and 兩 and (not re.search('\\bnot\\b', 尾)):
        return 和(只a, 只b, 重['都'])
    if 甲 or 乙:
        只 = re.search('\\b(?:only|just)\\b', 尾)
        if re.search('\\bnot\\b', 尾):
            if 只:
                raise 不懂('重疊的問句')
            return 和(重['無'], 只b if 甲 else 只a)
        return (只a if 只 else va) if 甲 else 只b if 只 else vb
    raise 不懂('重疊的問句')

def _是成員(名: str, 集體: str) -> bool:
    from 常識 import 集合
    return 集合.屬於(名, 集體).get('方式') == '成員' or (名 in _集['人稱'] and 名 in ('member', 'person', 'people') and any((集合.屬於(w, 集體).get('方式') == '成員' for w in ('student', 'player', 'child', 'member'))))

def _讀同做(z, c):
    g = next((x for x in reversed(z.群們) if not x['父']), None)
    if not g or g['事'] or sum((not x['父'] for x in z.群們)) != 1:
        raise 不懂('哪一群的人一起做')
    用, 份們 = ([], [])
    for 名, 分, 數 in c['各']:
        p = _份照詞(z, 名)
        if p in 份們 or p not in g['份']:
            raise 不懂('同一份說兩次')
        v = z.新(名 + ' ' + c['述'], g['名'] or 'item')
        z.倍於(v, p['值'], 分) if 分 is not None else z.等於(v, 數)
        if 分 is None or 分 != 1:
            差 = z.新(名 + ' not ' + c['述'], g['名'] or 'item')
            z.加總(p['值'], [v, 差])
        用.append(v)
        份們.append(p)
    if not g['封'] or len(份們) != len(g['份']):
        raise 不懂('還有別的份，沒說他們做不做')
    v = z.新(c['述'], g['名'] or 'item')
    z.加總(v, 用)
    g.setdefault('同做', []).append((_詞根(c['述']), v))
    g.setdefault('各做', []).extend(((p, _詞根(c['述']), x) for p, x in zip(份們, 用)))

def _讀有(z, c):
    項, 主, 地 = (c['項'], c['主'], c['地'])
    頭們 = [根(q['字'][-1]) if q['字'] else None for q in 項]
    if any((q['型'] in ('又', '全') for q in 項)):
        raise 不懂('清單裡的 more')
    份頭 = {p['頭'] for g in z.群們 for p in g['份']}
    if 主 and 主 not in 份頭:
        z.主詞 = 主
    if len(項) == 1 and 頭們[0] in _集['部件'] | _集['單個部件']:
        if 項[0]['型'] != '數' or len(項[0]['字']) != 1 or sum((not g['父'] for g in z.群們)) != 1:
            raise 不懂('腳數沒給數、或不知道是哪一群的')
        z.延後.append((z.群們[-1], 頭們[0], 項[0]['數'], 主 if 主 in 份頭 else None))
        return
    if len(項) == 2 and z.群們 and any((h in _集['部件'] for h in 頭們)) and all((h in _集['部件'] | _集['單個部件'] | _集['通稱'] or q['字'] == ['ones'] for h, q in zip(頭們, 項))) and (not c['合']):
        for q in 項:
            _讀有(z, dict(c, 項=[q]))
        return
    if c.get('總'):
        n, 名 = c['總'].split()
        z.開群(根(名), 主, 值=F(n))
    if len(項) == 1:
        return _讀有一(z, c, 項[0], 頭們[0], 主, 地)
    整 = None
    if c['合']:
        整, 項, 頭們 = (項[0]['數'], 項[1:], 頭們[1:])
    同名, g = (len(set(頭們)) == 1, None)
    末 = z.群們[-1] if z.群們 else None
    if 末 and (not z.不同主(末, 主)) and (not 末['份']) and (not 末['事']):
        if 同名 and 末['名'] == 頭們[0] or (not 同名 and all((z.可分(末, h) for h in 頭們 if h))):
            g = 末
    if g is None:
        if any((q['型'] in ('剩', '分') for q in 項)):
            raise 不懂('清單沒有整體')
        g = z.開群(頭們[0] if 同名 else None, 主, 地)
        g['種'] = True
    if 整 is not None:
        z.等於(g['現'], 整)
    for q in 項:
        份 = z.加份(g, q, z.份述(' '.join(q['字']), g))
        if '價' in q:
            z.價[份['值'], q['價'][0]] = q['價'][1]
    z.封(g)

def _讀有一(z, c, q, 名, 主, 地):
    if q['型'] == '剩':
        g, 形 = z.找群(q['字'], 主)
        if not g or 形 or g['份'] or (not g['出']) or (q['數'] is None):
            raise 不懂('have the rest')
        z.等於(g['現'], q['數'])
        return
    if q['型'] == '裸':
        raise 不懂('只有一種、沒給數')
    if not q['字'] and (not c['剩']):
        raise 不懂('只有一個數')
    g, 多 = z.找群(q['字'], 主)
    if g and (主 and g['主'] and (g['主'] != 主) and (not g['種']) or (地 and g['地'] and (g['地'] != _詞根(地)))):
        g = None
    形 = frozenset((根(w) for w in q['字'][:-1]))
    末 = z.群們[-1] if z.群們 else None
    if not g and 末 and (not 末['種']) and (not z.不同主(末, 主)) and z.可分(末, 名):
        g, 多 = (末, frozenset({名}))
    if g and (not 多):
        if q['型'] != '數':
            raise 不懂('整體又說一次、沒給數')
        if g['事'] and (not c['剩']) and (not c['合計']) and (c.get('動') == 'had'):
            raise 不懂('had 是哪一刻')
        if c['剩'] and (not g['出']):
            raise 不懂('還沒拿走就說剩下')
        if g['種'] and (not g['事']):
            pass
        elif not g['事'] and (not g['份']) and (not g['起'] in z.些):
            raise 不懂('整體說了兩次')
        z.等於(g['現'], q['數'])
        return
    if c['剩']:
        raise 不懂('剩下哪一群')
    if g:
        if c.get('也'):
            raise 不懂('also 是多出來的')
        份 = z.加份(g, q, z.份述(' '.join(q['字']), g))
        if '價' in q:
            z.價[份['值'], q['價'][0]] = q['價'][1]
        return
    if q['型'] == '分':
        raise 不懂('不知道是哪一群的幾分之幾')
    舊 = next((x for x in reversed(z.群們) if x['名'] == 名 and x['飾'] and 形 and (x['飾'] != 形) and (x['主'] == 主) and (not x['事']) and (not x['份']) and (not x['父'])), None)
    if 舊:
        整 = z.開群(名, 主)
        整['種'], 整['地'] = (True, 舊['地'])
        z.群們.remove(舊)
        頭 = z.份述(' '.join([*舊['飾'], 名]), 整)
        頭['值'] = 舊['現']
        整['份'].append(頭)
        整['底份'].append(舊['現'])
        z.加份(整, q, z.份述(' '.join(q['字']), 整))
        z.封(整)
        return
    g = z.開群(名, 主, 地, 形, q['數'])
    if q['型'] == '些':
        z.些.add(g['現'])

def _部件總(z, g, 部, 誰=None):
    份們 = g['份'] or [{'詞': g['飾'] | {g['名']}, '頭': g['名'], '值': g['現'], '類': '名'}]
    if 誰 is not None:
        份們 = [p for p in g['份'] if p['詞'] == _詞根(誰) - {g['名']}]
        if len(份們) != 1:
            raise 不懂(f'{誰} 不是哪一份')
    elif g['份'] and (not g['封']):
        raise 不懂('種類還沒講完')
    鍵 = ('總', 部, tuple((p['值'] for p in 份們)))
    if 鍵 in z.價:
        return z.價[鍵]
    各 = []
    for p in 份們:
        說 = {n for 詞, 位, n in z.類們 if 位 == 部 and (詞 - {g['名']} == p['詞'] - {g['名']} or 詞 == {g['名']})}
        if (p['值'], 部) in z.價:
            說.add(z.價[p['值'], 部])
        if len(說) > 1:
            raise 不懂('每個幾說了兩次')
        if 說:
            k = 說.pop()
        elif 部 in _集['錢'] or not (種 := (p['頭'] if p['類'] == '名' else g['名'])):
            k = None
        else:
            k = _每件(種, 部)
        if k is None:
            raise 不懂(f"不知道每個 {'/'.join(sorted(p['詞']))} 有幾個 {部}")
        v = z.新(' '.join([*sorted(p['詞']), 部]), 部)
        z.行.append(('率', v, p['值'], k))
        各.append(v)
    v = 各[0]
    if len(各) > 1:
        v = z.新('all ' + 部, 部)
        z.加總(v, 各)
    z.價[鍵] = v
    return v

def _讀每(z, c):
    z.類們.append((_詞根(c['類']), c['位'], c['數']))

def _讀類(z, c):
    g, 形 = z.找群([c['名']])
    if not g or 形 or g['份'] or g['事']:
        raise 不懂('哪一群分成這些類')
    for w in c['類們']:
        z.加份(g, _裸量, z.份述(w, g))
    z.封(g)

def _讀總(z, c):
    g = z.群們[-1] if z.群們 else None
    if not g or sum((not h['父'] for h in z.群們)) != 1 or (c['主'] and (not _詞根(c['主']) <= z.群詞(g))):
        raise 不懂('總額是誰的')
    z.延後.append((g, c['位'], c['數'], None))

def _份照詞(z, 字):
    詞 = _詞根(字)
    中 = [p for g in z.群們 for p in g['份'] if not p['否'] and 詞 - {g['名']} == p['詞']]
    if len(中) != 1:
        raise 不懂(f'「{字}」對不到一份')
    return 中[0]

def _讀數(z, c):
    if _詞根(c['類']) & _集['平均詞']:
        raise 不懂('平均、每組的數')
    try:
        z.等於(_份照詞(z, c['類'])['值'], c['數'])
    except 不懂:
        g = z.找群(c['類'].split())[0] or (z.群們[-1] if z.群們 else None)
        if not g:
            raise
        z.加份(g, dict(_裸量, 型='數', 數=c['數']), z.份述(c['類'], g))

def _讀比(z, c):
    z.用過 |= set(c.get('用') or ())
    if z.群們 and (not z.群們[-1]['份']) and (not z.群們[-1]['事']):
        g = z.群們[-1]
        a, b = (z.份述(s, g) for s in (c['甲'], c['乙']))
        if g['名'] in _集['成人'] and (a['詞'] | b['詞']) & {'boy', 'girl', 'child', 'kid'}:
            raise 不懂('大人裡面沒有小孩')
        老少 = a['詞'] | b['詞'] in ({'child', 'adult'}, {'kid', 'adult'}) and bool(c.get('用'))
        if not (老少 or any(('性別' in _組.get(x, set()) for x in a['詞']))) or not z.互斥(a, b):
            raise 不懂('這兩種不一定是全部')
        甲, 乙 = (z.加份(g, _裸量, a)['值'], z.加份(g, _裸量, b)['值'])
        z.封(g)
    else:
        甲, 乙 = (_份照詞(z, c['甲'])['值'], _份照詞(z, c['乙'])['值'])
    z.行.append(('倍', 甲, 乙, c['倍']) if '倍' in c else ('差', 甲, 乙, c['差']))

def _讀染(z, c):
    if c['主']:
        z.主詞 = z.誰(c['主'])
    _讀是(z, {'量': c['量'], '述': c['述'], '否': False, 'be': True, '價': None, '時': []})

def _選群(z, q, 主=None):
    字 = q['字'] or (q['基'] or {}).get('字') or []
    if q['基'] and q['基'].get('數') is not None and (not z.找群(字, 主)[0]):
        return z.開群(根(字[-1]), 主, None, frozenset((根(w) for w in 字[:-1])))
    g, 形 = z.找群(字, 主)
    if not g or 形:
        raise 不懂(f"「{' '.join(字) or '它們'}」是哪一群")
    同 = [x for x in z.群們 if not x['父'] and (not z.不同主(x, 主)) and (not 字 or (x['名'] == g['名'] and (len(字) == 1 or x['飾'] == g['飾'])))]
    if not 字 and g['父'] or (len(同) > 1 and (not (主 and g['主'] == 主 and (sum((x['主'] == 主 for x in 同)) == 1)))):
        raise 不懂('沒說是哪一群的')
    if not 字 and (not g['父']) and (g['主'] != 主) and (next((x for x in reversed(z.群們) if not x['父'])) is not g):
        raise 不懂('中間講過別的東西')
    return g

def _讀是(z, c):
    q, 述 = (c['量'], c['述'])
    處 = re.match('(?:in|on|at|inside) ', 述) if c['be'] else 根(述.split()[0]) in _集['單選動']
    if q['型'] == '數' and len(q['字']) == 1 and (not q['基']) and 處 and (not c['否']) and (not c['價']) and (not z.找群(q['字'])[0]):
        z.開群(根(q['字'][0]), None, 述, 值=q['數'])
        return
    g = _選群(z, q)
    if _剩述.match(述):
        if c['否'] or q['型'] != '數' or (not g['出']) or g['份']:
            raise 不懂('剩下的從哪裡來')
        z.等於(g['現'], q['數'])
        return
    首 = 述.split()[0]
    if (首 in _詞['不在了'] and (not re.match('[a-z]+ from ', 述)) or (每._方向().get(首) == '失' and 根(首) not in _組) if c['be'] else 根(首) in _集['離開'] and re.search('^left$|away$| off$|^escaped$', 述)) and (not c['否']):
        附 = _附們(述)[1]
        if 根(首) in _集['被動不明'] or ' by ' in 述 or any((p == 'to' and z.誰(x, True) == g['主'] for p, x in 附)):
            raise 不懂('是拿走還是得到')
        _出(z, g, q, {'主': None, '動': 根(首), '詞': _詞根(述), '收': next((z.誰(x, True) for p, x in 附 if p == 'to'), None), '附': 附, '時': c['時']})
        return
    if c['時']:
        raise 不懂('份帶了時間')
    if q['型'] == '除':
        if c['否'] or c['價'] or g['份'] or g['事'] or (not (c['be'] or 根(首) in _集['靜動'] or '及格' in _組.get(根(首), ()))):
            raise 不懂('除了哪些以外說不清')
        z.可直答.add(z.加份(g, dict(_裸量, 型='數', 數=q['數']), z.份述(述, g, True))['值'])
        z.加份(g, dict(_裸量, 型='剩'), z.份述(述, g))
        return
    份 = z.加份(g, q, z.份述(述, g, c['否']))
    份['動過'] = not c['be'] and 根(首) not in _集['靜動']
    if c['價']:
        z.價[份['值'], c['價'][0]] = c['價'][1]

def _出(z, g, q, 事):
    if g['封']:
        raise 不懂('分好類以後又拿走，不知道拿的是哪一類')
    if g['份'] and (not (q['型'] == '剩' or (q['型'] == '些' and all((p['類'] == '留' for p in g['份']))))):
        raise 不懂('分類分到一半又拿走')
    if q['型'] in ('又', '剩') and (not g['出']) and (not g['份']):
        raise 不懂('前面沒有拿過，哪來的 more／rest')
    if q['型'] == '全':
        raise 不懂('全部拿走')
    份 = g['份']
    if 份:
        底, 底份 = (g['底'], g['底份'])
    動們 = {e['動'] for e in z.事們 if e['群'] is g and e['向'] == '出'} | {事['動']}
    if len(動們) > 1 and 動們 & (_集['處理'] | _集['活動']) and (not any((動們 <= x for x in _同動))):
        raise 不懂('東西沒有真的拿走，rest 是哪些')
    g['處理'] = bool(動們 & _集['處理'])
    除 = q['型'] == '除'
    if 除 and (份 or g['處理']):
        raise 不懂('除了哪些以外都拿走')
    v = z.新(事['動'] + ' ' + (g['名'] or ''), g['名'] or 'item') if 除 else z.取(g, q, 事['動'] + ' ' + (g['名'] or ''))
    新 = z.新('left ' + (g['名'] or ''), g['名'] or 'item')
    if 除:
        z.等於(新, q['數'])
        z.可直答.add(新)
    if 份:
        z.加總(底, [*底份, v])
        z.加總(新, [p['值'] for p in 份])
    elif q['型'] == '剩':
        z.倍於(v, g['現'], 1)
        z.等於(新, 0)
    else:
        z.加總(g['現'], [v, 新])
    g.update(現=新, 底=新, 底份=[], 出=g['出'] + 1, 事=g['事'] + 1, 份=[], 剛入=False)
    z.事們.append(dict(事, 群=g, 值=v, 向='出'))
    _傳上(z, g)
    if 事['收'] and any((h['主'] == 事['收'] and any((p['詞'] == {g['名']} for p in h['份'])) for h in z.群們)):
        z.找群([g['名']], 事['收'])
    for h in z.群們:
        if 事['收'] and h is not g and (h['主'] == 事['收']) and (h['名'] == g['名']):
            _入(z, h, v)

def _入(z, g, v):
    if g['份']:
        raise 不懂('分類以後又多了')
    新 = z.新('now ' + (g['名'] or ''), g['名'] or 'item')
    z.加總(新, [g['現'], v])
    g.update(現=新, 底=新, 底份=[], 事=g['事'] + 1, 剛入=True)
    _傳上(z, g)

def _傳上(z, g):
    while (父 := g['父']):
        if not 父['封']:
            raise 不懂('種類還沒講完就變了')
        for p in 父['份']:
            if p.get('群') is g:
                p['值'] = g['現']
        新 = z.新('now ' + (父['名'] or ''), 父['名'] or 'item')
        z.加總(新, [p['值'] for p in 父['份']])
        父.update(現=新, 底=新, 底份=[], 事=父['事'] + 1, 變=父.get('變') or bool(g['出']))
        g = 父

def _讀事(z, c):
    q, v, 先 = (c['量'], 根(c['動']), z.主詞)
    主 = z.誰(c['主']) if c['主'] else 先
    if 主 is None or v in _集['持']:
        raise 不懂('誰做了什麼')
    收 = z.誰(c['收'], True) if c['收'] else None
    if c['收'] and any((w in _名停 or (w in c['收'].split()[:1] and _是動詞(w) and (len(c['收'].split()) > 1)) for w in c['收'].split())):
        raise 不懂('to 後面不是人')
    if 收 == 主:
        raise 不懂('給自己')
    if any((_詞根(x) & _集['平均詞'] or (p != 'to' and any((h['主'] and _詞根(x) == _詞根(h['主']) for h in z.群們))) for p, x in c['附'])):
        raise 不懂('每人幾個、或從別人那裡拿')
    事 = {'主': 主, '動': v, '詞': frozenset({v}), '收': 收, '附': c['附'], '時': c['時']}
    z.主詞 = 主
    g = z.找群(q['字'] or (q['基'] or {}).get('字') or [], 主)[0]
    if v in _集['留'] and g:
        g = _選群(z, q, 主)
        if g['出'] and (not g['份']):
            if q['型'] not in ('數', '剩'):
                raise 不懂('留的是哪一刻的幾分之幾')
            if q['數'] is not None:
                z.等於(g['現'], q['數'])
            值 = g['現']
        else:
            值 = z.加份(g, q, {'詞': frozenset({v}), '類': '留', '頭': v, '否': False})['值']
        z.事們.append(dict(事, 群=g, 值=值, 向='留'))
        return
    向 = 每._方向().get(c['動'])
    if v in _集['活動'] | _集['取用']:
        向 = '失' if g and g['動'] != v else '得'
    elif 向 is None:
        向 = '失' if v in _集['失補'] and g else '得' if v in _集['得補'] else None
    if v in _集['看到'] and g and (q['型'] != '又'):
        raise 不懂('看到的可能就是同一批')
    if 向 == '得' and g and z.不同主(g, 主):
        g = None
    if 向 == '得' and q['型'] in ('剩', '分') and g:
        if g['主'] == 主:
            raise 不懂('自己的東西又買一次')
        向 = '失'
    if g and v in _集['向誰拿'] and (g['主'] == 主) and (向 == '失') and (not (q['基'] or q['型'] == '剩')) or (向 == '得' and 收):
        raise 不懂('是拿來還是拿走')
    if q['型'] != '又' and any((e['主'] == 主 and e['動'] == v and (e['收'] == 收) and (e.get('數') == q['數'] is not None) and (e['時'] == c['時']) for e in z.事們)):
        raise 不懂('同一件事說了兩次')
    事['數'] = q['數']
    取自 = g and (not g['主'][:1].isupper()) and (v in _集['取用'] | _集['吃喝']) if g and g['主'] else False
    if g and g['主'] and (g['主'] != 主) and (not 取自) and (向 != '失' or not (q['基'] or q['型'] == '剩')):
        raise 不懂('別人對誰的東西做了什麼')
    if 向 == '失' and g and (not g['主']) and c['收'] and (not (q['基'] or q['型'] == '剩')):
        raise 不懂('給人的是誰的')
    if 向 == '得' and g and (not g['主']) and (q['型'] != '又'):
        raise 不懂('得到的算不算進這一群')
    if g and g['地'] and (v not in _集['失補']) and any((p != 'to' and p != 'for' and (not _詞根(x) <= g['地']) for p, x in c['附'])):
        raise 不懂('地方不一樣')
    if 向 == '得' and v in _集['向誰拿'] and any((h['主'] and h['主'] != 主 and (h['名'] == 根((q['字'] or ['one'])[-1])) for h in z.群們)):
        raise 不懂('可能是從別人那裡來的')
    if 向 == '失' and g is None and q['基'] and (q['基'].get('數') is not None):
        pass
    elif g is None:
        if 向 is None or q['型'] not in ('數', '些') or (not q['字']) or q['基'] or 收 or (c['附'] and 向 == '失'):
            raise 不懂('第一次說的東西、原來有多少沒說')
        if 向 == '失' and any((h['名'] == 根(q['字'][-1]) for h in z.群們)):
            raise 不懂('給出去的是從哪來的')
        g = z.開群(根(q['字'][-1]), 主, None, frozenset((根(w) for w in q['字'][:-1])), q['數'], v)
        if q['型'] == '些':
            z.些.add(g['現'])
        z.事們.append(dict(事, 群=g, 值=g['現'], 向='得' if 向 == '得' else '起', 起=True))
        return
    if 向 is None:
        raise 不懂(f"{c['動']} 是得還是失")
    g = _選群(z, q, 主)
    if 向 == '得':
        if g['動'] not in (None, v):
            raise 不懂('兩種得法')
        if c['合計']:
            if q['型'] != '數' or g['出']:
                raise 不懂('合計沒給數、或中間拿走過')
            z.等於(g['現'], q['數'])
            return
        if q['型'] not in ('數', '些', '又') or q['基']:
            raise 不懂('得到的幾分之幾')
        if q['型'] != '又' and c['時'] and any((e.get('起') and e['群'] is g and (not e['時']) for e in z.事們)):
            raise 不懂('可能是前面那次的一份')
        x = z.取(g, q, v + ' ' + (g['名'] or ''))
        _入(z, g, x)
        z.事們.append(dict(事, 群=g, 值=x, 向='得'))
        return
    if g['動'] == v and g['事'] == 0 and any((e.get('起') and e['向'] == '起' and (e['群'] is g) for e in z.事們)) or c['合計']:
        raise 不懂('同一個動作又說一次')
    _出(z, g, q, 事)
    if v in _集['活動']:
        g['活'] = True

def _讀問(z, s):
    s, 旗 = _清(s)
    s = re.sub(' (?:now|currently)$', '', s)
    起 = bool(_起頭.search(s))
    s = _起頭.sub('', s)
    if (m := re.match('^how much (?:money )?((?:does|did|do|will|is|was|were|has)\\b.+)$', s)):
        return _問(z, ['money'], m[1], 旗, 起, True)
    if (m := re.match('^how many ([a-z -]+?) (?:are|were|is) neither (?:in |on )?([a-z -]+?) nor (?:in |on )?([a-z -]+?)$', s)):
        群們 = [g for g in z.群們 if g['名'] == 根(m[1].split()[-1])]
        if len(群們) != 1 or 群們[0]['事']:
            raise 不懂('neither 的整體')
        g, 份們 = (群們[0], [])
        for x in (m[2], m[3]):
            詞 = _詞根(x) - z.群詞(g) - {g['名']}
            中 = [p for p in g['份'] if 詞 and 詞 <= p['詞'] and (not p['否'])]
            if len(中) != 1:
                raise 不懂('neither 的那一份')
            份們.append(中[0]['值'])
        v = z.新('neither', g['名'])
        z.加總(g['現'], [*份們, v])
        return v
    if (m := re.match('^(?:how many|what number of) (more|fewer) ([a-z -]+?) than ([a-z -]+?)(?: (?:' + _be + '|do|does|did) .+)?$', s)):
        甲, 乙 = (m[2], m[3]) if m[1] == 'more' else (m[3], m[2])
        d = z.新('difference')
        z.加總(_份照詞(z, 甲)['值'], [_份照詞(z, 乙)['值'], d])
        return d
    if (m := re.match('^(?:how many|how much|what number of|what (?:is|was) the (?:total )?number of) (?:of (?:them|the|his|her|their|these|those) )?(.+)$', s)):
        字, 尾 = _名詞(m[1])[0]
        if not 字 and (x := re.match('([a-z]+) (?=' + _be + '\\b|do\\b|does\\b|did\\b)', m[1])) and (x[1] not in _名停):
            raise 不懂('問句的名詞')
        return _問(z, 字, 尾, 旗, 起, False)
    raise 不懂('問句')

def _對附(e, 詞):
    return 詞 <= frozenset().union(e['詞'], _詞根(e['收'] or ''), *[_詞根(x) for _, x in e['附']], *[_詞根(t) for t in e['時']])

def _問(z, 字, 尾, 旗, 起, 錢):
    名, 形 = (根(字[-1]) if 字 else None, frozenset((根(w) for w in 字[:-1])))
    名, 原尾 = (None if 名 == 'one' else 名, 尾)
    if any((g['出'] for g in z.群們)):
        尾 = re.sub('^((?:' + _be + ')) (?:here|present|there)$', '\\1 left', 尾)
    剩, 尾 = (bool(_剩尾.search(' ' + 尾)), _剩尾.sub('', ' ' + 尾).strip())
    if (m := re.match('^(?:' + _be + ') neither ([A-Za-z -]+?) nor ([A-Za-z -]+)$', 尾)):
        if 剩 or 起 or 錢 or 形:
            raise 不懂('neither 的時間')
        a, b = (_份照詞(z, m[1]), _份照詞(z, m[2]))
        中 = [g for g in z.群們 if any((p is a for p in g['份'])) and any((p is b for p in g['份']))]
        if a is b or len(中) != 1 or 名 not in (None, 中[0]['名']) or 中[0]['事']:
            raise 不懂('neither 的兩份不在同一群')
        v = z.新('neither', 中[0]['名'] or 'item')
        z.加總(中[0]['現'], [a['值'], b['值'], v])
        return v
    時 = frozenset().union(*[_詞根(t) for t in 旗['時']])
    if (否 := bool(re.search('(?:^| )(?:not|no)\\b', 尾))):
        尾 = re.sub('(?:^| )(?:(?:do|does|did|have|has|had|can) )?(?:not|no)\\b', ' ', 尾).strip()
    主, 動, 餘 = (None, None, 尾)
    if not 否 and (m := re.match('^(?:do|does|did|will|would|can) (.+)$', 尾)):
        w = m[1].split()
        for k in range(1, min(4, len(w))):
            if (w[k] in ('have', 'own') or 詞形.動詞原形(w[k]) == w[k]) and w[k - 1] not in ('the', 'a', 'his', 'her', 'their'):
                主, 動, 餘 = (' '.join(w[:k]), 'have' if w[k] == 'own' else w[k], ' '.join(w[k + 1:]))
                break
        else:
            raise 不懂('問誰做什麼')
    if not z.群們:
        raise 不懂('沒有東西')
    末, 代 = (z.群們[-1], bool(主 and 主 in _代))
    if 末.get('重'):
        if 名 not in (None, 末['名']) or 形 or 剩 or 起 or 錢 or 時:
            raise 不懂('重疊的問句')
        return _問重疊(z, 末, 原尾 if not re.search('\\b(?:only|just|exactly)\\b', z.題問) else 'only ' + 原尾)
    人 = z.誰(主) if 主 else None
    if re.search('\\bown\\b', 尾) and (any((g['事'] for g in z.群們)) or 開題守門.問擁有卻只寫借還(f'{z.題} {z.題問}')):
        raise 不懂('own 問的是誰的，不是現在有幾個')
    if 名 in _集['部件'] | _集['單個部件']:
        if 否 or 剩 or 起 or 形 or 時 or 末['事']:
            raise 不懂('問句的部件')
        return _全部件(z, 名, (_詞根(餘) | (_詞根(主) if 主 and (not 代) else frozenset())) - {'have'} - _集['通稱'])
    if 錢 and (z.類們 or z.價):
        if any((h['事'] or h['名'] in _集['錢'] for h in z.群們)) or 剩 or 起 or 否 or 時 or re.search('\\b(?:' + _詞['單個'] + ')\\b', 尾) or (人 and (not 代) and 末['主'] and 人[0].isupper() and (人 != 末['主'])):
            raise 不懂('錢和別的事混在一起')
        return _全部件(z, 'dollar', _詞根(尾) - _集['賺付'] - {'altogether', 'total', 'sale'})
    if 主 and 動 != 'have' and (根(動) not in _集['持']) and (not (形 and (not any((形 <= e['群']['飾'] for e in z.事們))))):
        v, 附 = (根(動), (_詞根(餘) | 時) - {根(w) for w in _詞['動詞附']})
        對名 = lambda e: 名 in (None, e['群']['名']) or (錢 and e['群']['名'] in _集['錢'])
        if v in _集['收到'] and (中 := [e for e in z.事們 if e['收'] == 人 and _對附(e, 附 - _詞根(e['主'] or '')) and 對名(e)]):
            if any((h['主'] == 人 and h['名'] == 中[0]['群']['名'] for h in z.群們)):
                raise 不懂('他自己也有')
            if 剩 or 起:
                raise 不懂('問句的時間')
            return _一或和(z, 中, 旗)
        if (中 := [e for e in z.事們 if e['主'] == 人 and any((e['動'] == v or {e['動'], v} <= g for g in [set(), *_同動])) and _對附(e, 附) and 對名(e)]):
            if 剩 or 起:
                raise 不懂('問句的時間')
            if 中[0].get('起') and 中[0]['向'] == '得' and (not 附) and all((e['群'] is 中[0]['群'] for e in 中)) and (旗['合'] or len(中) > 1) and (not 中[0]['群']['出']):
                return 中[0]['群']['現']
            if 中[0].get('起') and len(中) == 1 and 中[0]['群']['事'] and (not 附) and (中[0]['群']['主'] != 人):
                raise 不懂('第一次還是全部')
            return _一或和(z, 中, 旗)
        if any((e['主'] == 人 and e['動'] == v and (e['向'] != '起') for e in z.事們)):
            raise 不懂('問的那件事沒說過')
    詞 = _詞根(' '.join(字)) | _詞根(餘) | 時 | ({根(動)} if 動 else set()) | (_詞根(人) if 主 and (not 代) else set())
    詞 = frozenset(詞) - {'one', 'have', 'total'}
    if 起 or 剩:
        g, 多 = z.找群(字, 人)
        if not g or 多 or 否 or (人 and g['主'] and (人 != g['主'])) or (g['份'] and 剩 and (not g.get('變'))) or 詞 - z.群詞(g) - {名} or (起 and 剩) or (剩 and (g.get('處理') or not (g['出'] or g.get('變')))):
            raise 不懂('問哪一群、哪一刻')
        return g['起'] if 起 else g['現']
    中 = []
    for g in z.群們:
        餘詞 = 詞 - z.群詞(g) - (_集['錢'] if g['名'] in _集['錢'] else set())
        員 = bool(g['父'] and 形 and (形 <= g['飾']) and (名 in _集['人稱'])) or bool(名 and g.get('集體') and _是成員(名, g['集體']) and (not any((名 in p['詞'] for p in g['份']))))
        if 員:
            餘詞 -= {名}
        做 = [v for 述, v in g.get('同做', ()) if 餘詞 - ({名} if 名 in _集['人稱'] | _集['通稱'] else set()) == 述]
        for p, 述, x in g.get('各做', ()):
            if 餘詞 == 述 | p['詞']:
                做 = [x]
                if 否:
                    做 = [z.新('not doing', g['名'] or 'item')]
                    z.加總(p['值'], [x, 做[0]])
                中.append(做[0])
                break
        else:
            x = None
        if x is not None:
            continue
        if 做:
            if 否:
                v = z.新('not doing', g['名'] or 'item')
                z.加總(g['現'], [做[0], v])
                做 = [v]
            中.append(做[0])
            continue
        if 人 and g['主'] and (人 != g['主']) and (人[0].isupper() or not 餘詞):
            continue
        if not 否 and (not 餘詞 or (餘詞 == {名} and g['種'] and (名 in _集['通稱'] or (名 and _合稱(g, 名, z.題))) and (not any((名 in p['詞'] for p in g['份']))))):
            if g['事'] and re.match('^(?:did|were|was)\\b', 尾):
                raise 不懂('過去的哪一刻')
            if 餘詞 and sum((not h['父'] for h in z.群們)) > 1:
                raise 不懂('統稱不只一群')
            靜 = not g['事'] and g['起'] == g['現'] and all((p['類'] in ('形', '名') and (not p.get('動過')) or (p['類'] == '動' and p['頭'] in _集['靜動']) for p in g['份']))
            if g['份'] and 靜 and (sum((not h['父'] for h in z.群們)) == 1):
                z.可直答.add(g['現'])
            講過 = _只說了樣子(g) and any((r[0] == '量' and r[1] == g['現'] for r in z.行))
            if g['份'] and (not g['封']) and (not 靜) and (not 講過) or ((g.get('活') or g.get('處理')) and 動 == 'have'):
                raise 不懂('講了幾份又問整體')
            只 = _只算是的(z, g, 名) if 餘詞 and 名 in _集['真類'] and (len(g['份']) > 1) and all((p['類'] == '名' for p in g['份'])) else None
            中.append(只 or g['現'])
        for p in g['份']:
            標 = p['詞'] - z.群詞(g) or p['詞']
            if (餘詞 == 標 or (餘詞 and 餘詞 < 標 and (not any((w in _組 for w in 標 - 餘詞))))) and (員 or 名 in (None, g['名']) or 名 in p['詞'] or (g['名'] is None and 名 in _集['通稱'])):
                if 否 == p['否']:
                    中.append(p['值'])
                elif not any((x is not p and x['詞'] == p['詞'] and (x['否'] == 否) for x in g['份'])):
                    中.append(z.新('not ' + ' '.join(sorted(p['詞'])), g['名'] or 'item'))
                    z.加總(g['現'], [p['值'], 中[-1]])
    if not 中 and (not 否) and (名 in ('boy', 'girl')):
        另 = {'girl', 'boy'} - {名}
        有 = [(g, p) for g in z.群們 for p in g['份'] if g['名'] in _集['小孩'] and p['詞'] == 另 and (not p['否']) and (not g['事']) and (not g['封'])]
        if len(有) == 1 and 詞 - z.群詞(有[0][0]) <= {名}:
            中.append(z.新(名, 有[0][0]['名']))
            z.加總(有[0][0]['現'], [有[0][1]['值'], 中[-1]])
    for e in z.事們:
        餘詞 = 詞 - z.群詞(e['群'])
        if e['主'] is None and (not 主) and (not 否) and 餘詞 and (餘詞 <= e['詞'] | _詞根(e['收'] or '')):
            中.append(e['值'])
            z.可直答.add(e['值'])
    if len(set(中)) != 1:
        raise 不懂(f'問句對到 {len(set(中))} 個量')
    return 中[0]

def _全部件(z, 部, 詞):
    群們 = [g for g in z.群們 if not g['父']]
    if len(群們) == 1:
        餘 = 詞 - z.群詞(群們[0])
        return _部件總(z, 群們[0], 部, ' '.join(餘) if 餘 else None)
    if len({g['主'] for g in 群們}) > 1 or 詞 - _詞根(群們[0]['主'] or ''):
        raise 不懂('好幾群，問的是哪一群')
    各 = [_部件總(z, g, 部) for g in 群們]
    v = z.新('all ' + 部, 部)
    z.加總(v, 各)
    return v

def _一或和(z, 中, 旗):
    if len(中) == 1:
        return 中[0]['值']
    if not 旗['合']:
        raise 不懂('同樣的事不只一件')
    v = z.新('sum', 中[0]['群']['名'] or 'item')
    z.加總(v, [e['值'] for e in 中])
    return v
_限定集 = set(_詞['限定']) | {'each', 'every', 'then', 'now', 'there', 'how', 'some', 'all'}
_頭群 = re.compile('^(?:in|out of|of|from|among|at|on) (?:(?:a|the|one) (?P<主>[a-z]+) (?:of|with) )?(?:the |a total of )?(?P<n>\\d+) (?P<名>[a-z]+)(?: (?P<地>(?:in|on|at) (?:a|the|an) [a-z ]+?))?, (?P<餘>.+)$')
_分母 = '(?:half|halves|thirds?|fourths?|quarters?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)\\b'

def _前處理(題: str) -> list:
    import 數詞
    import 題文正規
    t = re.sub('[’`]', "'", re.sub('\\s+', ' ', 題.strip()))
    t = re.sub('\\$(\\d[\\d,]*(?:\\.\\d+)?)', '\\1 dollars', t)
    t = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', t)
    大 = 數詞.整數詞(百=False, 打=False)
    個, 十 = ('|'.join((w for w in 大 if w in 數詞.個 and 0 < 大[w] < 10)), '|'.join(數詞.十))
    t = re.sub(f'\\b({十})[- ]({個})\\b', lambda m: str(大[m[1].lower()] + 大[m[2].lower()]), t, flags=re.I)
    t = re.sub('\\b(' + '|'.join((w for w in 大 if w not in ('zero', 'one'))) + ')\\b(?![ -]' + _分母 + ')', lambda m: str(大[m[1].lower()]), t, flags=re.I)
    if re.search('\\b(?:dozens?|hundred|thousand|pairs?|couple)\\b', t, re.I):
        raise 不懂('大數詞')
    出 = []
    for s in 題文正規.切句(t):
        s = s.strip().rstrip('.!').strip()
        w = re.match('[A-Z][a-z]*', s)
        if w and (w[0].lower() in _名停 | _限定集 or not 句子成分.是人名(w[0], t, t.find(s))):
            s = w[0].lower() + s[w.end():]
        for a, b in _縮寫:
            s = a.sub(b, s)
        出.append(s)
    return 出

def 讀(題: str):
    import 數
    from 讀者寫行 import 幾枚
    幣 = [n for n in 數.吃數(題) if 幾枚(題, n)]
    if len(幣) > 1 or (幣 and re.search('(?i)\\b(?:a|one) quarter\\b(?! (?:of|as|full)\\b)', 題)):
        raise 不懂('quarters 說的是幾枚硬幣，不是四分之幾')
    句們 = _前處理(題)
    if not 句們 or '?' not in 句們[-1] or any(('?' in s for s in 句們[:-1])):
        raise 不懂('問句不是最後一句')
    身, 問 = (句們[:-1], 句們[-1].rstrip('? ').strip())
    if (m := re.match('^(?:if )?(.+?), (how (?:many|much) .+)$', 問)):
        身, 問 = ([*身, m[1]], m[2])
    z = 帳()
    z.題, z.題問 = (' '.join(句們), 問)
    _無 = re.compile('(?:' + _詞['無重疊'] + ')$')
    z.無重疊 = any((_無.match(s) for s in 身))
    for s in 身:
        if _無.match(s):
            if not any((g['份'] for g in z.群們)):
                raise 不懂('說的是哪幾份不重疊')
            continue
        if (m := _頭群.match(s)):
            z.開群(根(m['名']), 根(m['主']) if m['主'] else None, m['地'], 值=F(m['n']))
            s = m['餘']
        子們 = [dict(c, 也=bool(_也.search(s))) for c in _切子句(s)]
        if len(子們) == 3 and 子們[2]['種'] == '是' and re.search('(?:^| )both$', 子們[2]['述']):
            _讀重疊(z, 子們)
            continue
        for c in 子們:
            _讀子句(z, c)
        if len(子們) > 1 and all((c['種'] == '是' for c in 子們)) and any((c['量']['型'] == '些' for c in 子們)) and z.群們[-1]['份'] and (not z.群們[-1]['出']):
            z.封(z.群們[-1])
    for g, 位, n, 誰 in z.延後:
        z.等於(_部件總(z, g, 位, 誰), n)
    v = _讀問(z, 問)
    if any((r[0] == '量' and r[1] == v for r in z.行)) and (因 := _不能直接照抄(身, 問)):
        raise 不懂(因)
    if v not in z.可直答 and (sum((not g['父'] for g in z.群們)) != 1 or any((g['事'] or any((p.get('動過') for p in g['份'])) for g in z.群們))) and any((r[0] == '量' and r[1] == v for r in z.行)) and (not (_問整體或其中一份(z, v) and (not re.search('\\b(?:now|currently|still|left|alive|today)\\b', 問)))):
        raise 不懂('問的就是題目講過的數')
    用 = {x for r in z.行 for x in r if isinstance(x, F)} | {n for *_, n in z.類們}
    全 = {F(n) for n in re.findall('(?<![\\d/.])\\d+(?:\\.\\d+)?(?![\\d/%]|\\.\\d| percent|[ -]' + _分母 + ')', ' '.join(身))}
    if (漏 := (全 - 用 - z.用過 - {F(1)})):
        raise 不懂(f'{[str(x) for x in 漏]} 沒用到')
    return (z, v)

def _不能直接照抄(身: list, 問: str) -> str:
    import 詞形
    if re.search('\\d', 問):
        return '問句裡的數沒用到'
    根動 = lambda s: {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', s.lower())}
    m = re.search('\\b(?:did|does|do) (.+)', 問)
    if m and (動 := (根動(m[1]) - {'have', 'own', 'be', 'the', 'in', 'on', 'to'})):
        有數 = [根動(s) for s in 身 if re.search('\\d', s)]
        if any((sum((v in x for x in 有數)) > 1 and any((詞形.動詞原形(w) == v and w != v for s in 身 for w in re.findall('[a-z]+', s.lower()))) for v in 動)):
            return '同一個動作不只一筆，不能只挑一筆'
    return ''

def _只說了樣子(g) -> bool:
    return bool(g['份']) and (not g['事']) and all((p.get('只是樣子') for p in g['份']))

def _問整體或其中一份(z, v) -> bool:
    return len(z.群們) == 1 and (not z.延後) and _只說了樣子(z.群們[0]) and (v in {z.群們[0]['現'], *[p['值'] for p in z.群們[0]['份']]})

def 表文(z, v) -> tuple:
    物 = {}
    for _, o in z.名.values():
        物.setdefault(o, f'o{len(物) + 1}')
    格 = lambda x: 物[z.名[x][1]]
    點 = lambda x: f'{x}.{格(x)}'
    出 = [f"名 {k} = {字.replace(' ', '_')} ; 量" for k, (字, _) in z.名.items()]
    有小數 = {z.名[r[1]][1] for r in z.行 if r[0] == '量' and getattr(r[2], 'denominator', 1) != 1}
    出 += [f'名 {k} = {o} ;' + (' 物' if o in _集['不可數'] or o in 有小數 else ' 可數 不可分') for o, k in 物.items()]
    for r in z.行:
        出.append({'量': lambda: f't0 量({r[1]}, {格(r[1])}, {r[2]})', '和': lambda: f"t0 加總({', '.join((點(x) for x in [r[1], *r[2]]))})", '倍': lambda: f't0 率({點(r[1])}, {點(r[2])}, {格(r[1])}, {r[3]})' if 格(r[1]) != 格(r[2]) else f't0 比較({r[1]}, {r[2]}, {格(r[1])}, 倍 {r[3]})', '差': lambda: f't0 比較({r[1]}, {r[2]}, {格(r[1])}, 差 {r[3]})', '率': lambda: f't0 率({點(r[1])}, {點(r[2])}, {格(r[1])}, {r[3]})'}[r[0]]())
    return ('\n'.join(出 + [f'問 {點(v)}']), {k: 點(k) for k in z.名})

def 接(題: str, 因們: list | None=None) -> dict | None:
    try:
        z, v = 讀(題)
    except 不懂 as e:
        if 因們 is not None:
            因們.append(str(e))
        return None
    import 共用線
    import 因果模擬
    表, 點們 = 表文(z, v)
    別 = [k for k in z.名 if k != v]
    果 = 因果模擬.模擬('\n'.join([表, *[f'問 {點們[k]}' for k in 別]]))
    基 = {'判': '拒', '答': None, '表': 表, '來源': '份與整體', '單位': None, '類': '守門'}
    if 果[0]['判'] != '答':
        return dict(基, 因=f"【份與整體】{果[0].get('拒因') or '資訊不夠，解不出來'}")
    for k, r in zip([v, *別], 果):
        if r['判'] == '拒':
            return dict(基, 因=f"【份與整體】{r['拒因']}")
        if r['判'] == '答' and k in z.些 and (F(str(r['值'])) == 0):
            return dict(基, 因=f'【份與整體】說有「{z.名[k][0]}」，算出來是 0')
    return dict(基, 判='答', 答=共用線._寫(F(str(果[0]['值']))), 因='', 類='答', 共用線='份與整體')

def 同答(甲: dict, 乙: dict) -> bool:
    try:
        return 甲['判'] == 乙['判'] and F(str(甲['答'])) == F(str(乙['答']))
    except (ValueError, ZeroDivisionError):
        return str(甲['答']) == str(乙['答'])
if __name__ == '__main__':
    import sys
    for 題 in sys.argv[1:]:
        因 = []
        r = 接(題, 因)
        print(題, '\n→', (r or {}).get('判'), (r or {}).get('答'), (r or {}).get('因') or 因)
        if r:
            print(r['表'])
