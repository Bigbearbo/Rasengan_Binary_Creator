# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 拔問
import 題文正規

@lru_cache(1)
def _表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _它(身: list, 要人: bool=False) -> tuple:
    import 接基本行
    import 螺旋語 as 語
    for 句 in reversed(身):
        底 = 接基本行.基本行(句)
        詞, 動們 = ({d['號']: d for d in 語.取欄(底, '詞')}, 語.取欄(底, '動'))
        主 = next((詞[a['誰']] for a in 語.取欄(底, '角') if a['誰'] in 詞 and (a['角色'] == '主' or (a['角色'] == '受' and '被動' in a['依據']))), None)
        if not 主 or 主['型別'] in ('度量', '單位', '數', '時間') or (主['型別'] == '人') != 要人:
            continue
        誰的 = re.match(f"((?:His|Her|Their|[A-Z][a-z]+'s) [a-z]+)\\b", 句)
        名 = 誰的[1][0].lower() + 誰的[1][1:] if 要人 and 誰的 and 誰的[1].endswith(主['原字']) and (not 誰的[1].split()[0].endswith("'s")) else 主['原字'] if 主['原字'][0].isupper() and 主['型別'] == '人' else f"the {主['原字']}"
        return (名, 動們[0]['原形'] if 動們 else '')
    return ('', '')

def _單位(字: str) -> str:
    import 單位換算
    return 字 if 字 and (單位換算.單位(字) or 單位換算.單位(字.rstrip('s'))) else ''

def 問某個量(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身:
        return 題
    量們 = '|'.join(sorted((w for 格 in _表()['量'].values() for w in 格['叫']), key=len, reverse=True))
    新 = '|'.join(_表()['現在的'])
    命 = '|'.join([*拔問.命令詞(), *_表()['換單位的動作']])
    誰 = "(?:its|their|his|her|the|this|that|[A-Z][a-z]+'s|(?:the|his|her) [a-z]+'s)"
    式們 = (f'(?:What (?:is|was|will be)|(?i:{命})) (?P<誰>{誰}) (?:(?P<新>{新}) )?(?:[a-z]+ (?=time|duration))?(?P<量>{量們})(?: of (?P<的>(?:the|his|her) [a-z]+))?(?P<今> now)?(?:,? (?:in|to|into) (?P<單>[A-Za-z]+))?(?P<今二> now)?[?.]', f'What (?P<量>{量們}) (?:(?P<今>remains|is left)|is it(?P<今二> now)?|does it have(?P<今三> now)?)(?:,? in (?P<單>[A-Za-z]+))?\\?', '(?:How (?P<多>long|heavy|tall|high|wide|deep) (?:is|was) (?P<的>it|this|that|(?:the|his|her) [a-z]+)|(?i:<命>) (?P<的二>this|it|that)),? (?:in|to|into) (?P<單>[A-Za-z]+)[?.]')
    m = next((x for x in (re.fullmatch(s.replace('<命>', 命), 問) for s in 式們) if x), None)
    if not m:
        return 題
    有 = {k: v for k, v in m.groupdict().items() if v}
    if '單' in 有 and (not _單位(有['單'])):
        return 題
    說的 = re.sub("'s$", '', 有.get('誰', '')) if 有.get('誰', '').endswith("'s") else 有.get('的') or ''
    它, 動 = _它(身, 有.get('誰') in ('his', 'her'))
    if 有.get('誰') in ('its', 'the', 'this', 'that') and '的' not in 有 and (len({x for x in (_它([s]) for s in 身) if x[0] and x[1] == 動}) > 1):
        return 題
    if 說的 and 說的 not in ('it', 'this', 'that'):
        動 = next((_它([s])[1] for s in reversed(身) if 說的.split()[-1] in s), 動)
        它 = 說的
    if not 它:
        return 題
    格 = next((g for g in _表()['量'].values() if 有.get('量') in g['叫'] or (有.get('多') and 有['多'] in g['多'])), None)
    if 有.get('量') == 'length' and '時' in _表()['字'] and (有.get('單', '') in _表()['字']['時']):
        格 = _表()['量']['久']
    if 格 is None or (格['多'] == ['long'] and 動 in _表()['多久的動作'] and ('量' not in 有)):
        格 = next((g for g in _表()['量'].values() if 動 in g['前面說']), None)
        if 格 is None:
            return 題
    今 = ' now' if {'新', '今', '今二', '今三'} & {*有} else ''
    if '{動}' in 格['單'] and 動 not in _表()['多久的動作']:
        return 題
    if 今 and (到 := re.fullmatch('(?:.+) (?:is|was|has been) (?:[a-z]+ed|cut) to (?P<量>\\d[\\d.]* [A-Za-z]+)\\.', 身[-1])) and _單位(到['量'].split()[1]) and 格['說成']:
        身 = [f"{它[0].upper()}{它[1:]} {格['說成'].format(量=到['量'])}."]
        今 = ''
    句 = 格['單' if '單' in 有 else '平'].format(它=它, 今=今, 動=動, 單=有.get('單', ''))
    return ' '.join([*身, 句])

def _已經有(句: str) -> str:
    裡 = '|'.join(_表()['在裡面'])
    m = re.fullmatch(f'(?:There are|It has|It) (?:already |currently |now )?(?:<有> )?(?P<數>\\d+)(?P<物> [a-z]+)? (?:already |currently )?(?:{裡})(?: (?:it|the [a-z]+))?\\.'.replace('<有> ', '(?:carries|contains|has|holds) '), 句) or re.fullmatch(f'(?P<數>\\d+)(?P<物> [a-z]+) (?:are|were) (?:already |currently )?(?:{裡})(?: (?:it|the [a-z]+))?\\.', 句) or re.fullmatch('(?:It|The [a-z]+) (?:already |currently |now )+(?:carries|contains|has|seats|stores|keeps) (?P<數>\\d+)(?P<物> [a-z]+)?\\.', 句)
    return f"It already holds {m['數']}{m['物'] or ''}." if m else 句

def 最少最多(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if (先 := re.match('(?:Starting|Beginning) with (\\d[\\d.]* [a-z]+), ([a-z].*)$', 問)):
        人 = _它(身, True)[0]
        if not 人:
            return 題
        身, 問 = ([f'{人[0].upper()}{人[1:]} had {先[1]} at first.', *身], 先[2][0].upper() + 先[2][1:])
    for 列 in _表()['最少最多']:
        for 式 in 列['說法']:
            for 名, 字 in _表()['字'].items():
                式 = 式.replace(f'<{名}>', '(?:' + '|'.join(字) + ')')
            if not (m := re.fullmatch(式, 問)):
                continue
            if m.groupdict().get('物') in _表()['字'].get(列.get('不是', ''), ()):
                return 題
            有 = {k: v or '' for k, v in m.groupdict().items()}
            if 有.get('做') in _表()['就是買'] and re.search('\\b(?:dollars|costs?)\\b|\\$', ' '.join(身)):
                有['做'] = 'buy'
            if '{多少} {器}' in 列['換成']:
                身 = [re.sub('^One (?=[a-z]+ (?:contains|holds|weighs)\\b)', 'Each ', x) for x in 身]
            if 列.get('意思') == '最少要幾個才載得完' and 有.get('物') and 有.get('多少'):
                import 詞形
                載 = '|'.join(_表()['字']['載'])
                次單, 物單 = (詞形.單(有['物'].lower()), 詞形.單(有['多少'].split()[-1].lower()))
                新身 = []
                for x in 身:
                    if (km := re.fullmatch(f'(?:An?|The|[A-Z][a-z]+) [a-z]+(?: [a-z]+)? (?:can |could )?(?P<動>{載}) (?:at most |up to |a maximum of )?(?P<每>[\\w-]+) (?P<物>[a-z]+) (?:per|in each|in every|each|every|a) (?P<次>[a-z]+)\\.', x)) and 詞形.單(km['次'].lower()) == 次單 and (詞形.單(km['物'].lower()) == 物單):
                        新身.append(f"Each {km['次']} can {km['動']} {km['每']} {km['物']}.")
                    else:
                        新身.append(x)
                身 = 新身
            if '{人}' in 列['換成']:
                if (誰m := re.search('\\b(his|her|their)\\b', 問)):
                    代 = {'his': 'he', 'her': 'she', 'their': 'they'}[誰m[1]]
                    出 = 列['換成'].format(人=代)
                    if 代 == 'they':
                        出 = 出.replace('does they', 'do they')
                    return ' '.join([*身, 出]) if 出 != 問 else 題
                if re.search('\\bthe\\b', 問) and len({_它([s], True)[0] for s in 身} - {''}) > 1:
                    return 題
                有['人'] = _它(身, True)[0]
                if not 有['人']:
                    return 題
            if '{它}' in 列['換成']:
                有['它'] = _它(身)[0]
                if not 有['它']:
                    return 題
            if 列.get('先存了') and re.search(f"\\b(?:been|passed|already)\\b[^.]*\\b\\d+ {有.get('物') or 'x'}\\b", ' '.join(身)):
                return 題
            if 列.get('先存了'):
                身 = [re.sub('^After (?:saving|earning|collecting|getting|raising) (\\d[\\d.]* [a-z]+), ([A-Z][a-z]+|he|she|they) ', lambda k: f"{k[2][0].upper()}{k[2][1:]} {('have' if k[2] == 'they' else 'has')} {k[1]}. {k[2][0].upper()}{k[2][1:]} ", x) for x in 身]
            if 列.get('裡面已經有'):
                身 = [_已經有(x) for x in 身]
            出 = ' '.join(列['換成'].format(**有).split()).replace(' ?', '?')
            return ' '.join([*身, 出]) if 出 != 問 else 題
    return 題
