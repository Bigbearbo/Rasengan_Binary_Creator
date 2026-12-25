# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
import 單位換算
import 每句出事實 as 每
from 基本.查 import 字的用處
_表 = json.loads((Path(__file__).resolve().parent / '共用線_分份.json').read_text(encoding='utf-8'))
_問, _問剩 = (re.compile(_表['問']), re.compile(_表['問剩']))
_不清, _不直取 = (re.compile(_表['不清'], re.I), re.compile(_表['不直取'], re.I))
_靜句, _靜句不含, _持有句 = (re.compile(_表['靜句']), re.compile(_表['靜句不含'], re.I), re.compile(_表['持有句']))
_餘數問, _每份句 = ([re.compile(s) for s in _表['餘數問']], [re.compile(s) for s in _表['每份句']])
_當, _切 = (re.compile(_表['當']), re.compile(_表['切']))
_人 = '(?:(?!(?:The|His|Her|Their|My)\\b)[A-Z][a-z]+|(?:[Tt]he|[Hh]is|[Hh]er|[Tt]heir|[Mm]y) (?!rest\\b|remainder\\b|remaining\\b)[a-z]+)'
_分 = '(?:' + 每._分片.replace('(?P<f>', '(?:') + ')'
_序 = '(?:(?P<序>' + _表['順序詞'] + '),? )?'
_尾 = '(?: (?P<給>to|for) (?P<收>' + _人 + '))?$'
_剩 = '(?:(?P<剩>' + _表['剩詞'] + ")(?: of (?P<基剩>[a-z0-9' ]+?))?|(?P<剩2>the remaining [a-z0-9 ]+?))"
_主動 = '^' + _序 + '(?P<主>' + _人 + ') (?:(?P<動>[a-z]+(?: [a-z]+){0,4}?) )?'
_份式 = [('分', re.compile(_主動 + '(?P<f>' + _分 + ") of (?P<基>[a-z0-9' ]+?)" + _尾)), ('剩', re.compile(_主動 + _剩 + _尾)), ('數', re.compile(_主動 + "(?P<n>\\d+(?:\\.\\d+)?) (?:of (?P<基>[a-z' ]+?)|(?P<物>(?:[a-z]+ )?[a-z]+))" + _尾)), ('分', re.compile('^' + _序 + '(?P<f>' + _分 + ")(?: of (?P<基>[a-z0-9' ]+?))? (?P<被>go(?:es)?|went|belongs?|(?:is|are|was|were) [a-z]+) (?:to|by) (?P<收>" + _人 + ')$')), ('剩', re.compile('^' + _序 + _剩 + ' (?P<被>go(?:es)?|went|belongs?|(?:is|are|was|were) [a-z]+) (?:to|by) (?P<收>' + _人 + ')$')), ('分', re.compile('^(?P<f>' + _分 + ")(?: of (?P<基>[a-z0-9' ]+?))? (?P<給>to) (?P<收>" + _人 + ')$')), ('剩', re.compile('^' + _剩 + ' (?P<給>to) (?P<收>' + _人 + ')$'))]
_代名 = {'he', 'she', 'they', 'it', 'we', 'i', 'you', 'there', 'then'}

def _單數(w: str) -> str:
    import 詞形
    return 詞形.幹(w) or w

def _原(w: str) -> str:
    import 詞形
    return 詞形.動詞原形(w) or _單數(w)

def _類(頭: str) -> str:
    u = 單位換算.單位(頭)
    return next((k for k in ('時間', '長度', '貨幣') if k in u.dim), '其他') if u else '件數'

def _失(s: str) -> bool:
    向 = 每._方向()
    return any((向.get(w) == '失' for w in re.findall('[a-z]+', s)))

def _量們(s: str) -> list[dict]:
    出 = []
    for m in re.finditer('\\$(\\d+(?:\\.\\d+)?)|(?<![\\d./$])(\\d+(?:\\.\\d+)?)(?![\\d/%])((?: [a-z]+){0,6})', s):
        if m[1]:
            出.append({'值': F(m[1]), '頭': 'dollars', '修': set(), '裝': set(), '全': m[0]})
            continue
        詞 = m[3].split()
        i = next((i for i, w in enumerate(詞[:3]) if 單位換算.單位(w) or (_單數(w) != w and (not w.endswith('ss')))), None)
        d = {'值': F(m[2]), '頭': None, '修': set(), '裝': set(), '全': m[0]}
        if i is not None:
            d.update(頭=詞[i], 修=set(詞[:i]))
            if 詞[i + 1:i + 2] == ['of']:
                d['裝'] = {_單數(w) for w in 詞[i + 2:i + 4] if w not in ('the', 'in', 'on', 'at', 'to', 'and', 'for', 'with')}
        出.append(d)
    return 出

def _問配(問詞: str, 量: dict) -> F | None:
    詞 = 問詞.split()
    if 'of' in 詞:
        i = 詞.index('of')
        if not {_單數(w) for w in 詞[i + 1:]} <= 量['裝']:
            return None
        詞 = 詞[:i]
    if not 詞 or not 量['頭']:
        return None
    頭, 修 = (詞[-1], set(詞[:-1]))
    if not 修 <= 量['修']:
        return None
    if _單數(頭) == _單數(量['頭']):
        return F(1)
    if 頭 == 'money' and _類(量['頭']) == '貨幣':
        return F(1)
    if _單數(頭) in 量['裝']:
        return F(1) if 單位換算.單位(量['頭']) else None
    倍 = 單位換算.倍(量['頭'], 頭)
    return F(倍) if 倍 else None

def _全份(句們: list[str], 問詞: str, 只問主人: bool=False):
    import 共用線
    import 指揮前置
    候 = [(i, d, 倍) for i, s in enumerate(句們) for d in _量們(s) if (倍 := _問配(問詞, d))]
    if not 候 or len({_單數(d['頭']) for _, d, _ in 候}) != 1:
        return None
    if sum((bool(_持有句.match(s)) for s in 句們 if any((_問配(問詞, d) for d in _量們(s))))) > 1:
        return None
    i, d, 倍 = 候[0]
    整 = 句們[i]
    m = re.match('^(' + _人 + ') [a-z]', 整)
    主 = m[1] if m and m[1].lower() not in _代名 and ('每一個' not in 字的用處(m[1])) and (not re.match('\\S+ and ', 整)) else None
    出 = {'量': d, '倍': 倍, '句': i, '主': 主, 'r': {}}
    他 = [s for j, s in enumerate(句們) if j != i and re.search('\\d', s)]
    詞 = {_單數(w) for w in re.findall('[a-z]+', 整)}

    def 無關(s):
        k = _靜句.match(s)
        return k and (not _靜句不含.search(s)) and (len(re.findall('\\d+', s)) == 1) and (not {_單數(w) for w in k['物'].split()} & 詞)
    if len(候) == 1 and len(_量們(整)) == 1 and (not _不直取.search(整)) and all((無關(s) for s in 他)):
        return dict(出, 直=True)
    別 = [x for x in _量們(整) if x is not d and x['全'] != d['全']]
    if len(候) == 1 and 別 and all((x['頭'] and _單數(x['頭']) != _單數(d['頭']) for x in 別)) and (not _不直取.search(整)) and all((無關(s) for s in 他)) and (_類(d['頭']) != '件數' and all((x['頭'] and _類(x['頭']) != _類(d['頭']) for x in 別)) or re.match('^(?:There (?:are|were)|\\S+ (?:has|had)|The \\S+ (?:has|had)) \\d+ (?:[a-z]+ )?[a-z]+ and \\d+ (?:[a-z]+ )?[a-z]+\\.$', 整)):
        return dict(出, 直='混')
    if _類(d['頭']) != '件數' or len(問詞.split()) > 1:
        return None
    頭 = d['頭']
    句們 = [re.sub('^There (?:are|were) (\\d+) ([a-z]+) of (\\d+ [a-z]+)\\.$', lambda k: f'There are {k[1]} {k[2]}. Each {_單數(k[2])} has {k[3]}.', s) for s in 句們]
    子們 = [f'How many {頭} are there?', f'How many {頭} are there in total?'] + ([f"How many {頭} does {(主[:1].lower() + 主[1:] if ' ' in 主 else 主)} have?"] if 主 else [])
    if 只問主人 and 主:
        子們 = 子們[2:] + 子們[:2]
    得 = []
    共用線._深[0] += 1
    try:
        for 子 in 子們:
            if 只問主人 and 主 and 得:
                break
            r = 指揮前置._事實表答一(' '.join([*句們, 子]))
            if r.get('判') == '答' and 指揮前置.答者(r) == '事實表':
                得.append((F(str(r['答'])), r))
    finally:
        共用線._深[0] -= 1
    if not 得 or len({x[0] for x in 得}) != 1 or 得[0][0] <= 0:
        return None
    return dict(出, 直=False, 量=dict(d, 值=得[0][0], 修=set()), r=得[0][1])

def _動詞(片: str | None):
    if _當.match(片):
        return 'be'
    詞 = [w for w in 片.split() if not re.fullmatch(_表['順序詞'], w)]
    if len(詞) > 1 and 詞[0] in _表['助動'] and (詞[1] not in _表['動後虛詞']):
        詞 = 詞[1:]
    if not 詞 or not set(詞[1:]) <= set(_表['動後虛詞']):
        return None
    v = _原(詞[0])
    return v if v in _表['分走動詞'] or v in _表['給動詞'] or 每._方向().get(詞[0]) == '失' else None

def _讀份(片: str, 前: dict | None):
    for 種, 式 in _份式:
        m = 式.match(片)
        if not m:
            continue
        g = m.groupdict()
        動 = None
        if g.get('動'):
            動 = _動詞(g['動'])
        elif g.get('被'):
            詞 = g['被'].split()
            動 = 'get' if len(詞) == 1 else _原(詞[1])
            if len(詞) > 1 and 動 not in _表['分走動詞'] and (動 not in _表['給動詞']) and (每._方向().get(詞[1]) != '失'):
                動 = None
        elif 前 and 種 != '數':
            動 = 前['動']
        if not 動 or (種 == '數' and g.get('物') and (動 != 'take') and (not (前 and 前['動'] == 動 and (動 not in ('get', 'receive', 'buy', 'have')))) and (動 not in _表['給動詞']) and (每._方向().get(動) != '失')):
            continue
        if 種 == '數' and g.get('物') and (not 前) and (_類(g['物'].split()[-1]) == '時間'):
            continue
        誰, 給者 = (g.get('主'), None)
        if g.get('收'):
            if not g.get('被'):
                if 動 not in _表['給動詞'] and g.get('給'):
                    continue
                誰, 給者 = (g['收'], 誰 or (前 or {}).get('給者'))
            else:
                誰 = g['收']
        elif 動 in _表['給動詞'] and g.get('主') and (種 == '剩') and (not g.get('動')):
            continue
        序 = (g.get('序') or '') + ' ' + ' '.join(re.findall(_表['順序詞'], g.get('動') or ''))
        基 = g.get('基') or g.get('基剩') or (g['剩2'] if g.get('剩2') else None)
        return {'種': 種, '誰': 誰, '給者': 給者, '動': 動, '基': 基, '物': g.get('物'), '數': 每._分值(g['f']) if g.get('f') else F(g['n']) if g.get('n') else None, '換序': any((w in 序.lower().split() or w in 序.lower() for w in _表['換基順序詞'] if w in 序.lower())), '省基': 種 == '分' and (not 基)}
    return None

def _拆(句們: list[str]):
    前文, 份們 = ([], [])
    for s in 句們:
        身 = s.rstrip('.!')
        m = re.match('^(?:Out )?[Oo]f the (\\d+ (?:[a-z]+ )?[a-z]+), (.+)$', 身)
        if m and (not 份們):
            if not any((re.search(f'\\b{m[1]}\\b', x) for x in 前文)):
                前文.append(f'There are {m[1]}.')
            身 = re.sub('(' + _分 + ')(?= to |,| and |$)', '\\1 of them', m[2])
        m = re.search(_分 + ' of the (\\d+ (?:[a-z]+ )?[a-z]+?)(?= to |,| and |$)', 身)
        if m and (not 份們) and (not any((re.search('\\d', x) for x in 前文))):
            前文.append(f'There are {m[1]}.')
        單 = _讀份(身, 份們[-1] if 份們 else None)
        if 單:
            份們.append(單)
            continue
        片們, 暫 = ([p.strip() for p in _切.split(身) if p.strip()], [])
        可 = len(片們) > 1
        頭 = None
        for k, p in enumerate(片們 if 可 else []):
            p = re.sub('^(?:and|with) ', '', p)
            上 = (暫 or 份們 or [None])[-1]
            份 = _讀份(p, 上)
            if not 份 and 暫 and (主 := (暫[-1]['給者'] or 暫[-1]['誰'])):
                份 = _讀份(f'{主} {p}', 上)
            if 份:
                暫.append(份)
            elif k == 0 and (not 份們):
                頭 = p + '.'
            else:
                可 = False
                break
        if 可 and 暫:
            if 頭:
                前文.append(頭)
            份們 += 暫
        elif 份們:
            if re.search('\\d', s) or _失(s) or re.search('\\b(?:rest|remainder|remaining|left|them|it|share)\\b', s) or re.search(_分, s):
                return None
        else:
            if re.search(_分 + ' of\\b', s):
                return None
            前文.append(s)
    return (前文, 份們) if 份們 else None

def _基配(基: str, 全: dict, 份: dict, 前文: list[str]):
    if re.fullmatch(_表['剩詞'], 基):
        return '剩'
    量, 整 = (全['量'], 前文[全['句']])
    if 基 in _表['指回']:
        if 全['直'] is not True:
            return None
        for s in 前文[全['句'] + 1:]:
            if re.search('\\d', s) or any((_單數(w) != w and _原(w) == _單數(w) and (not 單位換算.單位(w)) and (w not in ('is', 'was', 'has', 'does', 'his', 'this')) for w in re.findall('[a-z]+', s))):
                return None
        return '原'
    if (m := re.match('^(.+?)( (?:in|on|at) the [a-z]+)$', 基)) and re.search(m[2] + '\\b', 整):
        基 = m[1]
    if (m := re.match('^the ([a-z]+) that (?:is|are|was|were) (?:left|remaining)$', 基)):
        基 = f'the remaining {m[1]}'
    m = re.match('^(?:all )?(the|his|her|their|its|this|that|these|those) (?:(\\d+(?:\\.\\d+)?) )?([a-z ]+)$', 基)
    if not m:
        return None
    if m[1] in ('his', 'her') and 全['主'] != 份['主原']:
        return None
    if m[2] and F(m[2]) != 量['值']:
        return None
    詞 = m[3].split()
    if 'of' in 詞:
        i = 詞.index('of')
        if not {_單數(w) for w in 詞[i + 1:]} - {'the'} <= 量['裝']:
            return None
        詞 = 詞[:i]
    頭, 修 = (_單數(詞[-1]), set(詞[:-1]))
    剩 = bool(修 & set(_表['剩形容']))
    if not 修 <= set(_表['基形容']) | set(_表['剩形容']) | 量['修'] | 量['裝']:
        return None
    類 = _類(量['頭'])
    if _單數(量['頭']) in _表['切成的'].get(頭, []) and (not 修) and (re.search(f"\\d {量['頭']} in the {頭}\\b", 整) or re.match(f'^(?:The|A|This) {頭} (?:has|had|is cut into|was cut into) \\d', 整)):
        return '原'
    if not (頭 == _單數(量['頭']) or 頭 in 量['裝'] or 頭 in _表['通稱'] or (頭 in _表['基'][類])):
        return None
    if 類 == '時間' and 頭 in _表['工作'] and (頭 not in 量['裝']):
        if re.search('\\btogether\\b', ' '.join(前文), re.I) or not re.match('^(?:(?:The|A|This) (?:[a-z]+ )?' + 頭 + '\\b|It (?:takes|took|will take) \\d)', 整):
            return None
    return '剩' if 剩 else '原'

def _同一回事(份們, 全) -> bool:
    動們 = {x['動'] for x in 份們} - {'be'}
    if 全['主'] and 動們 & {'have', 'own'}:
        return False
    if len(動們) <= 1 or _類(全['量']['頭']) == '時間':
        return True
    拿 = {*_表['同類動詞']['件數'], *_表['給動詞'], 'buy'}
    return all((v in 拿 or 每._方向().get(v) == '失' for v in 動們)) or (_類(全['量']['頭']) == '長度' and 動們 <= set(_表['同類動詞']['長度']))

def _分完(前文, 份們, 全):
    if not _同一回事(份們, 全):
        return None
    W = 全['量']['值']
    整數 = _類(全['量']['頭']) == '件數'
    餘, 出, 曾 = (W, [], set())
    前失 = any((_失(s) for i, s in enumerate(前文) if i != 全['句'] or not 全['直']))
    for k, x in enumerate(份們):
        if x['種'] == '剩':
            if not k or k != len(份們) - 1 or (x['基'] and (not _基配(x['基'], 全, x, 前文))):
                return None
            值 = 餘
        elif x['種'] == '數':
            倍 = F(1)
            if x['物']:
                if 全['主'] and 全['主'] != x['主原']:
                    return None
                倍 = _問配(x['物'], 全['量'])
                if not 倍:
                    return None
            elif _基配(x['基'], 全, x, 前文) is None:
                return None
            值 = x['數'] / 倍
            曾.add('數')
        else:
            配 = _基配(x['基'], 全, x, 前文) if x['基'] else 份們[k - 1]['配'] if k and 份們[k - 1]['種'] == '分' else None
            if not 配:
                return None
            if 配 == '原' and (前失 or 曾 & {'數', '剩'} or (曾 and x['換序'])):
                return None
            if 前失 and 全['直']:
                return None
            x['配'] = 配
            值 = x['數'] * (餘 if 配 == '剩' else W)
            曾.add(配)
        if not 0 <= 值 <= 餘 or (整數 and 值.denominator != 1):
            return None
        餘 -= 值
        出.append(值)
    if 前失 and (not any((x.get('配') == '剩' for x in 份們[:1]))):
        return None
    return (出, 餘)

def 分份(句們: list[str]):
    import 共用線
    問 = 句們[-1]
    m, 剩m = (_問.match(問), _問剩.match(問))
    if not (m or 剩m) or any((_不清.search(s) for s in 句們[:-1])) or _不清.search(re.sub('^How many ', '', 問)):
        return None
    拆 = _拆(句們[:-1])
    if not 拆 or not 拆[0]:
        return None
    前文, 份們 = 拆
    if 剩m:
        問詞 = 剩m['物']
    elif m['長']:
        問詞 = m['位'] or m['位2'] or ''
    else:
        問詞 = m['物']
        if m['位2']:
            return None
    if not 問詞:
        們 = [d['頭'] for s in 前文 for d in _量們(s) if d['頭'] and _類(d['頭']) == ('時間' if m['長'] == 'long' else '長度')]
        if len(們) != 1:
            return None
        問詞 = 們[0]
    if m and m['長'] and (_類(問詞) != ('時間' if m['長'] == 'long' else '長度')):
        return None
    全 = _全份(前文, 問詞)
    if not 全:
        return None
    類 = _類(全['量']['頭'])
    for x in 份們:
        x['主原'] = x['給者'] or x['誰']
    if 全['主'] and (not re.match('^(?:The|A|This) (?:[a-z]+ )?(?:' + '|'.join(_表['工作']) + ')\\b', 前文[全['句']])):
        動 = _原((re.findall('[a-z]+', 前文[全['句']][len(全['主']):]) or [''])[0])
        if 類 == '時間' or 動 in {x['動'] for x in 份們} or (類 == '長度' and 動 in _表['同類動詞']['長度']):
            return None
    分 = _分完(前文, 份們, 全)
    if not 分:
        return None
    值們, 餘 = 分
    if 剩m:
        if 份們[-1]['種'] == '剩' or not all((類 == '時間' or x['動'] in ('take', *_表['給動詞']) or 每._方向().get(x['動']) == '失' for x in 份們)):
            return None
        值, 誰 = (餘, '剩下')
    else:
        誰 = m['誰'].lower()
        if 誰 in _代名:
            return None
        是 = [k for k, x in enumerate(份們) if x['誰'].lower() == 誰]
        if len(是) != 1 or any((x['誰'].lower() in _代名 for x in 份們)):
            return None
        份, 尾 = (份們[是[0]], m['動'].split())
        身 = {_原(w) for s in 句們[:-1] for w in re.findall('[a-z]+', s)} | {_單數(w) for s in 句們[:-1] for w in re.findall('[a-z]+', s)}
        v = _原(尾[0])
        同 = v == 份['動'] or (份['動'] == 'be' and v in 身) or (類 == '時間' and v in _表['花時間']) or (v in _表['同類動詞'].get(類, []) and 份['動'] in _表['同類動詞'].get(類, [])) or (類 == '貨幣' and {v, 份['動']} <= set(_表['付錢']))
        if 份['給者'] is not None:
            同 = v in ('get', 'receive')
        if not 同 or not all((w in _表['問尾虛詞'] or _原(w) in 身 or _單數(w) in 身 for w in 尾[1:])) or {'left', 'remaining', 'than', 'more'} & set(尾):
            return None
        值, 誰 = (值們[是[0]], m['誰'])
    W = 全['量']
    說 = f"一整份 {共用線._寫(W['值'])} {W['頭']}，分成 " + '、'.join((f"{x['誰']} {共用線._寫(v)}" for x, v in zip(份們, 值們)))
    return 共用線._成(全['r'], 值 * 全['倍'], '分份', f"{說}；{誰} {共用線._寫(值)} {W['頭']}" + (f"，× {共用線._寫(全['倍'])}" if 全['倍'] != 1 else ''))

def 餘數(句們: list[str]):
    import 共用線
    問 = next((m for 式 in _餘數問 if (m := 式.match(句們[-1]))), None)
    if not 問:
        return None
    身 = []
    for s in 句們[:-1]:
        for 式, 換 in _表['餘數拆']:
            if re.match(式, s):
                s = re.sub(式, 換, s)
                break
        身 += re.split('(?<=\\.) ', s)
    if any((_不清.search(s) for s in 身)):
        return None
    們 = [(i, m) for i, s in enumerate(身) for 式 in _每份句 if (m := 式.match(s))][:2]
    if len(們) != 1 or not 們[0][0]:
        return None
    i, 份 = 們[0]
    n, 器 = (int(份['n']), _單數(份['器']))
    餘句 = 身[:i] + 身[i + 1:]
    後 = 身[i + 1:]
    if not n or any((re.search('\\d', s) or _失(s) for s in 後)):
        return None
    if any((re.search('\\d', s) and 器 in {_單數(w) for w in re.findall('[a-z]+', s)} for s in 餘句)):
        return None
    問g, 份g = (問.groupdict(), 份.groupdict())
    if 問g.get('器') and _單數(問g['器']) != 器:
        return None
    物 = 問g.get('物')
    if not 物:
        頭們 = {d['頭'] for s in 餘句 for d in _量們(s)}
        if len(頭們) != 1 or None in 頭們:
            return None
        物 = 頭們.pop()
    份物 = re.sub('^(?:of them|them|(?:the|his|her|their) )', '', 份g.get('物') or '')
    if 份物 and _單數(份物.split()[-1]) != _單數(物.split()[-1]):
        return None
    if len(份物.split()) > 1 and len(物.split()) > 1 and (份物.split()[0] != 物.split()[0]):
        return None
    if re.fullmatch('The [a-z]+', 份g.get('人') or '') and _單數(份['人'].split()[1]) != _單數(物) and (not any((re.search(f"\\b{份['人'].split()[1]}\\b", s, re.I) for s in 餘句))):
        return None
    全 = _全份(餘句, 物, 只問主人=True)
    if not 全 or 全['倍'] != 1 or _類(全['量']['頭']) != '件數' or (全['量']['值'].denominator != 1):
        return None
    人們 = [x for x in (份g.get('人'), 問g.get('誰')) if x and x.lower() not in _代名 and (x.lower() != 'the ' + 物)]
    if 全['主'] and any((x.lower() != 全['主'].lower() for x in 人們)):
        return None
    if 全['直'] and any((_失(s) for j, s in enumerate(餘句) if j != 全['句'])):
        return None
    W = int(全['量']['值'])
    return 共用線._成(全['r'], F(W % n), '餘數', f"{W} {物}，每 {份['器']} {n} 個 → {W} ÷ {n} ＝ {W // n} 餘 {W % n}")

def 接(題: str):
    from 句子成分 import 複合數詞正規
    import 問句讀法
    import 題文正規
    題 = re.sub('(?<=[a-z\\d]), (?=How (?:many|much|long)\\b)', '. ', 題)
    題 = 問句讀法.假設子句入身(題)
    題 = re.sub('(?:^|(?<=[.!] ))If ([a-z]|[A-Z])([^.?!]*), (?:then )?h(ow (?:many|much|long|far) [^.?!]*\\?)$', lambda m: f'{m[1].upper()}{m[2]}. H{m[3]}', 題)
    題 = 複合數詞正規(題)[0]
    句們 = [s.strip() for s in 題文正規.切句(題)]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    import 盡量裝滿
    return 餘數(句們) or 分份(句們) or 盡量裝滿.剩幾個(題)
