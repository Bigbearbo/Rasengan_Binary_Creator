# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
from 讀者寫行 import 一句, 名字

@lru_cache(maxsize=1)
def 字表() -> dict:
    表 = json.loads((Path(__file__).resolve().parent / '集合讀者.json').read_text(encoding='utf-8'))
    from 常識 import 兩半
    有, 壞掉的, 好的 = ({tuple(x) for x in 表['反面']}, 兩半.壞的字(), 兩半.好的字())
    表['反面'] += [x for 壞 in 壞掉的 for x in dict.fromkeys([(壞, f'un{壞}'), *((壞, 好) for 好 in 好的)]) if x not in 有]
    表['反面'] = [list(x) for x in 表['反面']]
    表['壞了的'] = [*dict.fromkeys([*表['壞了的'], *壞掉的])]
    return 表
_群 = "(?:(?P<代>them)|(?:the|these|those|(?P<誰的>his|her|their|its|[A-Z][a-z]+(?='s ))(?:'s)?|all the) (?P<物>[a-z]+(?: [a-z]+)?))"
_頭 = [('除了', f'(?i:all) (?:but|except(?: for)?) (?P<數>\\S+)(?: of {_群}| (?P<光物>[a-z]+))'), ('其餘', '(?P<餘>[Tt]he rest|[Aa]ll (?:the )?others?|[Tt]he others?|[Tt]he remaining|[Tt]he other)(?: of (?:them|the (?P<物>[a-z]+)))?(?: (?P<數>\\d+))?(?: (?P<光物>(?!are\\b|is\\b|were\\b|was\\b)[a-z]+(?= (?:are|is|were|was)\\b)))?'), ('幾個', f'(?P<數>.+?) of {_群}'), ('光幾個', '(?P<數>.+?) (?P<光物>[a-z]+)'), ('省', '(?P<數>\\S+)'), ('省', '(?P<數>\\S+ \\S+)')]
_接 = '(?:,? and |, )(?=(?:(?:all )?the (?:rest|others?|remaining)|all others|\\d+%?(?: of (?:them|the [a-z]+))?|x) (?:[a-z]+ ){0,2}?(?:are|is|were) |(?:all )?the (?:rest|others) (?:walk|ride|take|go|drive|play|like|live|have|study|sing) |\\d+ [a-z]+ (?:[a-z]+|both|neither)(?:,| and |\\.|$))'
_一個地方 = '(?:an?|the|this|that) (?P<處>[a-z]+)'

def 讀(句: str) -> list:
    if _幾成位子(句):
        return []
    文, 筆 = (_剖(句), 一句(句, '集合讀者'))
    筆.哪裡 = None
    頭 = 0
    if (h := re.match(f'[Ii]n {_一個地方}, ', 句)):
        頭, 筆.哪裡 = (h.end(), (h.start('處'), h['處']))
    縫 = [m for m in re.finditer(_接, 句) if m.start() > 頭]
    點, 止 = ([頭, *(m.end() for m in 縫)], [*(m.start() for m in 縫), len(句.rstrip('.'))])
    if not all((_一段(筆, 句, 文, a, b) for a, b in zip(點, 止))):
        return []
    return 筆.行們

def _一段(筆, 句, 文, 起, 迄) -> bool:
    for 型, 式 in _頭:
        for 式 in dict.fromkeys((式.replace('(?: [a-z]+)?)', ')'), 式)):
            for 尾 in ('', f' in {_一個地方}'):
                if 尾 and (not 式.endswith(_群)):
                    continue
                if (m := re.compile(f'{式}{尾} (?=[a-z])').match(句, 起, 迄)) and _寫(筆, 型, m, 句, 文, 迄):
                    return True
    return False

def _剖(句):
    import 骨架
    return 骨架._剖(re.sub('\\bx\\b', '7', 句))

@lru_cache(maxsize=1)
def _佔位字() -> dict:
    檔 = Path(__file__).with_name('占位讀者.json')
    return json.loads(檔.read_text(encoding='utf-8')) if 檔.exists() else {}

def _幾成位子(句: str) -> bool:
    try:
        from 占位讀者 import 幾成位子
    except ImportError:
        return False
    return bool(幾成位子(句))

def _佔位(物, 樣: str, 值) -> bool:
    import 詞形
    表 = _佔位字()
    if not 表 or not 物 or '/' in str(值):
        return False
    末 = 物.split()[-1].lower()
    return 樣 in 表['坐著'] or ((詞形.幹(末) or 末) in 表['位子'] and 樣 in {*表['佔了'], *表['空的']})

def _寫(筆, 型, m, 句, 文, 迄) -> bool:
    群 = m.groupdict()
    數 = None
    if 群.get('數'):
        數 = next((d for d in 筆.數 if d.位 == m.start('數') and d.字 == 群['數']), None)
        if 數 is None or 數.值 is None:
            return False
    別數 = [d for d in 筆.數 if d is not 數 and m.end() <= d.位 < 迄]
    物 = 群.get('物') or 群.get('光物')
    if 物 == 'ones':
        物 = None
    if 物 and 型 != '其餘' and (not _複數名(文, m.start('物') if 群.get('物') else m.start('光物'), 物)):
        return False
    if 型 == '其餘' and (not 數) and (群['餘'].lower() == 'the other') and (not 物):
        return False
    if not (樣 := _樣子(文, m.end(), 迄)):
        return False
    if 型 == '光幾個' and re.match('(?:in|on|at|under|inside|from) ', 句[樣[1]:]):
        return False
    非, 起, 終, 都 = 樣
    餘的數 = 都 and [d for d in 別數 if 起 <= d.位 < 終] or []
    if len(別數) != len(餘的數):
        return False
    的 = 群.get('誰的')
    if '處' in 群:
        if 筆.哪裡 or 的:
            return False
        筆.哪裡 = (m.start('處'), 群['處'])
    if 的 and 筆.哪裡:
        return False
    主 = (名字(*筆.哪裡) if 筆.哪裡 else 筆.空('人')) if not 的 else 名字(m.start('誰的'), 的) if 的[0].isupper() else 筆.空('人', m.start('誰的'), 的)
    if 物:
        物位 = m.start('物') if 群.get('物') else m.start('光物')
        物格 = 名字(物位, 物)
    elif 型 == '省' or 型 == '光幾個':
        物格 = 筆.空('東西')
    else:
        字 = 群.get('代') or 群['餘']
        物格 = 筆.空('東西', m.start('代') if 群.get('代') else m.start('餘'), 字)
    if 型 != '其餘' and 數 and _佔位(物, 句[起:終], 數.值):
        return False
    條 = 筆.空('東西', 起, 句[起:終]) if 都 else 名字(起, 句[起:終])
    前面的字 = [d for d in 筆.數 if m.start() <= d.位 < m.end() and d is not 數]
    if 型 == '其餘':
        值 = 數 or 筆.空('數', m.start('餘'), 群['餘'])
    else:
        值 = 數
    if 型 == '除了':
        非 = not 非
    筆.寫('份', 主, 物格, 條, 值, 角色='佔一份', 性質='非' if 非 else '', 依=tuple(前面的字 + 餘的數) + ((名字(m.start('餘'), 群['餘']),) if 型 == '其餘' and 數 else ()))
    if 都 and 起 > m.end():
        筆.用到('動作', m.end(), 起)
    if 群.get('光物') == 'ones' or 群.get('物') == 'ones':
        筆.用到('那幾個', m.start('光物' if 群.get('光物') else '物'), m.end('光物' if 群.get('光物') else '物'))
    for k in re.finditer("\\b(?:do|not|neither|only|except|today|currently|still|already|these|those)\\b|n't\\b", 句[:迄]):
        if k.start() >= m.start():
            筆.用到({'not': '不是', 'neither': '不是', "n't": '不是', 'except': '除了', 'only': '只有'}.get(k[0], '虛'), *k.span())
    return True

def _複數名(文, 位, 字) -> bool:
    t = next((t for t in 文 if t.idx == 位 + len(字) - len(字.split()[-1])), None)
    return t is not None and t.pos_ in ('NOUN', 'PROPN') and (t.tag_ in ('NNS', 'NNPS', 'NN')) and (t.tag_ != 'NN' or t.text in ('sheep', 'fish', 'people', 'deer'))

def _樣子(文, 起, 止):
    表 = 字表()
    詞 = [t for t in 文 if 起 <= t.idx < 止 and t.pos_ != 'PUNCT']
    if len(詞) > 2 and 詞[-1].text.lower() in 表['時間尾']:
        詞 = 詞[:-1]
    if any((t.pos_ == 'PUNCT' and 起 <= t.idx < 止 and (t.text not in '.-') for t in 文)) or len(詞) < 1:
        return None
    if {t.text.lower() for t in 詞} & set(表['走掉的詞']):
        return None
    迄 = 詞[-1].idx + len(詞[-1].text)
    if 詞[0].text.lower() in ('are', 'is', 'were', 'was'):
        餘 = 詞[1:]
        if [t.text.lower() for t in 餘 if t.text.lower() in ('neither', 'nor', 'not', 'or')] in (['neither', 'nor'], ['not', 'or']) and len(餘) == 4 and (餘[0].text.lower() in ('neither', 'not')) and (餘[2].text.lower() in ('nor', 'or')):
            return (True, 餘[1].idx, 迄, False)
        非 = bool(餘) and 餘[0].text.lower() == 'not'
        餘 = 餘[1:] if 非 else 餘
        while 餘 and 餘[0].text.lower() in ('still', 'already'):
            餘 = 餘[1:]
        if not 餘:
            return None
        頭 = 餘[0]
        if 頭.pos_ == 'ADP' and 頭.text in ('in', 'on', 'at', 'under', 'inside', 'from') and all((t.pos_ in ('ADP', 'DET', 'ADJ', 'NOUN', 'PROPN') for t in 餘)) and (sum((t.pos_ == 'ADP' for t in 餘)) == 1) and any((t.pos_ in ('NOUN', 'PROPN') for t in 餘)):
            return (非, 頭.idx, 迄, False)
        if 頭.text.lower() == 'born' and len(餘) == 3 and (餘[1].text in ('in', 'on')) and (餘[2].pos_ == 'PROPN'):
            return (非, 頭.idx, 迄, False)
        if 頭.tag_ in ('VBN', 'VBD') and 頭.text.lower() not in 表['狀態分詞']:
            return None
        if 頭.pos_ == 'ADJ' and len(餘) > 1 and __import__('補省略')._說哪一次([t.text if t.pos_ == 'PROPN' else t.text.lower() for t in 餘[1:]]):
            return (非, 頭.idx, 迄, False)
        if all((t.pos_ in ('ADJ', 'ADV', 'NOUN', 'PROPN') or t.text == '-' or t.text.lower() in 表['狀態分詞'] for t in 餘)) and (not any((t.tag_ == 'VBG' for t in 餘))) and (餘[-1].pos_ != 'ADV'):
            return (非, 頭.idx, 迄, False)
        return None
    if 詞[0].text.lower() == 'can' and 1 < len(詞) <= 4 and (詞[1].tag_ in ('VB', 'VBP')) and (詞[1].lemma_ not in 表['裝得下的動作']) and all((t.pos_ in ('NOUN', 'PROPN', 'ADJ', 'ADV') for t in 詞[2:])):
        return (False, 詞[0].idx, 迄, False)
    非 = 詞[0].text.lower() == 'do' and len(詞) > 2 and (詞[1].text.lower() in ('not', "n't"))
    餘 = 詞[2:] if 非 else 詞
    首 = 餘[0]
    if 首.text.lower() == 'only' and len(餘) > 1:
        餘 = 餘[1:]
    動 = 餘[0]
    兩樣 = len(餘) > 1 and ' '.join((t.text.lower() for t in 餘[1:])) in 表['兩樣裡的哪些']
    if 動.lemma_ == 'do' and 兩樣:
        return (非, 餘[1].idx, 迄, True)
    if not (動.pos_ == 'VERB' and 動.tag_ in ('VBP', 'VB') or (動.text == 'like' and 動.i == 詞[0].i)) or not (_平常做的(動) or (動.lemma_ in 表['通勤的動作'] and len(詞) > 1 and (詞[-2].text == 'to') and (詞[-1].text.lower() in ('school', 'work')))):
        return None
    if 兩樣:
        return (非, 餘[1].idx, 迄, True)
    去 = len(餘) >= 3 and 餘[-2].text == 'to' and (餘[-1].text.lower() in ('school', 'work')) and (動.lemma_ in 表['通勤的動作'])
    if 去 and all((t.pos_ in ('NOUN', 'DET', 'ADP') for t in 餘[1:])):
        return (非, 首.idx, 迄, False)
    介 = next((i for i, t in enumerate(餘) if i and t.pos_ in ('ADP', 'SCONJ') and (t.text in 表['在哪什麼時候'])), len(餘))
    if 介 < len(餘) and (not (len(餘) > 介 + 1 and 餘[-1].pos_ in ('NOUN', 'PROPN') and all((t.pos_ in ('NOUN', 'PROPN', 'ADJ', 'DET', 'ADP', 'PRON') for t in 餘[介:])) and (not {t.text.lower() for t in 餘[介:]} & {'them', 'it', 'each'}))):
        return None
    if all((t.pos_ in ('NOUN', 'PROPN', 'ADJ', 'DET') or t.text == 'only' for t in 餘[1:介])) and 介 <= 4:
        return (非, 首.idx, 迄, False)
    return None

def _平常做的(動) -> bool:
    from 詞網帳 import wn
    import 骨架
    原, 表 = (骨架._原形(動), 字表())
    義 = wn.synsets(原, 'v')
    if 原 in 表['一直是的動作']:
        return True
    return 原 not in 表['走掉的動作'] and bool(義) and (義[0].lexname() not in 表['不算樣子的動詞類'])
