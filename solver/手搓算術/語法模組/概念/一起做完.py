# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(項: str, 文: str):
    return re.search(f'(?i){字()[項]}', 文)

def _數們(句: str) -> list:
    import 基本
    import 換成問的單位
    import 螺旋語 as 語
    from 基本.查 import 數是
    出 = []
    for d in 語.取欄(基本.讀(句), '數'):
        if d['值'] == 'x' or d['位'] == '' or 數是(d, '一個') or (d['原字'].lower().split()[-1] in ('one', 'once', 'second', 'third')) or (not re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', d['值'])):
            continue
        起, 迄 = (int(d['位']), int(d['位']) + len(d['原字']))
        跟 = re.match('[ -]([a-z]+)', 句[迄:])
        單 = 換成問的單位._單位(跟[1]) if 跟 else None
        if 單 and 單.dim == '時間' or (d['怎麼跟'] != '編號' and (not re.search('\\b[A-Z][a-z]+ $', 句[:起]))):
            出.append((F(d['值']), 起, 迄, 跟[1] if 單 and 單.dim == '時間' else ''))
    return 出

def _問和身(題: str):
    import 題文正規
    句們 = [x.strip() for x in 題文正規.切句(題, '縮寫合併') if x.strip()]
    if not 句們 or not (m := _有('問多久', 句們[-1])):
        return None
    前, 問 = (句們[-1][:m.start()], 句們[-1][m.start():])
    有時 = lambda x: x.strip() and any((k[3] for k in _數們(x)))
    身, 後 = (句們[:-1], '')
    if (切 := re.search(f"(?i){字()['附帶']}", 問)) and 有時(問[切.end():]):
        問, 後 = (問[:切.start()] + '?', 問[切.end():].rstrip('?') + '.')
    if 有時(前):
        身.append(前)
    else:
        問 = 前 + 問
    return (問, [*身, 後] if 後 else 身)

def _是人數(值: F, 前: str) -> bool:
    return 值.denominator == 1 and 2 <= 值 <= 9 and bool(re.fullmatch('(?i)\\s*(?:(?:the|all|if|when) )*', 前))

def _讀(題: str):
    if not (拆 := _問和身(題)):
        return None
    return _讀各段(*拆)

def _讀各段(問, 身):
    出, 幾人, 份量 = ([], 0, set())
    for 句 in 身:
        點 = [0, *(m.end() for m in re.finditer(f"(?i){字()['界']}", 句)), len(句)]
        數, 起 = (_數們(句), 0)
        有時, 剛說 = ([], False)
        for a, b in zip(點, 點[1:]):
            有 = any((k[3] and a <= k[1] < b for k in 數))
            if 有:
                有時.append(b)
            elif 剛說 and _有('弱界', 句[:a]):
                有時[-1] = b
            剛說 = 有 or (剛說 and bool(有時) and (有時[-1] == b))
        for i, 原 in enumerate(有時):
            b = len(句) if i == len(有時) - 1 else 原
            段, 這 = (句[起:b], [k for k in 數 if 起 <= k[1] < b])
            時 = [k for k in 這 if k[3]]
            if len(時) != 1 or _有('做了多久', 句[起:時[0][1]]):
                return None
            種 = '放' if _有('放掉', 句[起:原]) else '合' if _有('一起', 句[起:原] if _有('放掉的東西', 句[原:b]) else 段) and (not _有('自己', 段)) else '獨'
            for 值, 甲, 乙, _ in (k for k in 這 if not k[3]):
                if not _是人數(值, 句[max((x for x in 點 if x <= 甲)):甲]):
                    份量.add(值)
                elif len(有時) == 1 and _有('各自', 句[乙:b]) and (種 == '獨'):
                    出 += [('獨', 時[0][0], 時[0][3], f'{段} {n}') for n in range(int(值) - 1)]
                else:
                    幾人 = int(值)
            出.append((種, 時[0][0], 時[0][3], 段))
            起 = b
        for 值, 甲, _, _ in 數 if not 有時 else ():
            if not _是人數(值, 句[max((x for x in 點 if x <= 甲)):甲]):
                return None
            幾人 = int(值)
    if not 出 or (幾人 and 幾人 != len(出) and (not any((x[0] == '合' for x in 出)))):
        return None
    if len(份量) > 1 or (份量 and any((not _有('同一件', x[3]) and str(max(份量)) not in x[3] for x in 出))):
        return None
    if any((值 not in {*份量, 2, 3, 4} for 值, _, _, _ in _數們(問))):
        return None
    return (問, 出, 幾人, ' '.join(身))

def _做什麼(段: str) -> set:
    import 詞形
    return {詞形.幹(w) or w for w in re.findall('(?<![A-Za-z])[a-z]{3,}', 段) if w not in 字()['小字']}

def _是同一件(出: list) -> bool:
    import 換成問的單位
    頭 = _做什麼(出[0][3])
    for 種, _, 單, 段 in 出[1:]:
        if _有('只說多久', re.sub(f"(?i){字()['自己']}|\\brespectively\\b", '', 段.split(單)[0] + 單 + ' ' + 段.split(單, 1)[1])):
            continue
        這 = {w for w in _做什麼(段) if not 換成問的單位._單位(w)}
        if 這 and (not 這 & 頭) and (not _有('同一件', 段)) and (種 != '放'):
            return False
    return True

def _問的是別人(問: str, 段: str) -> bool:
    m = _有('問誰', 問)
    誰 = {w.lower() for w in re.findall('[A-Za-z]+', m['誰'])} - {*字()['小字']} if m else set()
    return bool(誰 - {w.lower() for w in re.findall('[A-Za-z]+', 段)})

def _在裡面(段: str, 合段: str) -> bool:
    名, 合名 = ({w for w in re.findall('\\b[A-Z][a-z]*\\b', x) if w.lower() not in 字()['小字']} for x in (段, 合段))
    return not 名 or len(合名) < 2 or bool(名 & 合名)

def _認(題: str):
    題 = 題.replace('—', ', ')
    if not 題.isascii() or not 題.rstrip().endswith('?') or (not re.search('\\d|\\b(?:two|three|four)\\b', 題)):
        return None
    題 = re.sub(字()['省了單位'], lambda m: f"{m['頭']} {m['單'].rstrip('s')}s", 題)
    淨 = re.sub(f"(?i){字()['可以有']}", ' ', 題)
    if _有('不是一件事', 淨) or (not (_有('一起', 題) or _有('自己', 題) or _有('放掉的東西', 題)) and (not _有('問這幾個', 題))):
        return None
    得 = _讀(題)
    if not 得 or not _是同一件(得[1]) or _有('分不了的事', f'{得[0]} {得[3]}'):
        return None
    問, 出, 幾人, 身 = 得
    import 換成問的單位
    倍們 = [換成問的單位.倍(u, 出[0][2]) for _, _, u, _ in 出]
    if None in 倍們:
        return None
    出 = [(種, 值 * 倍, 出[0][2], 段) for (種, 值, _, 段), 倍 in zip(出, 倍們)]
    return (問, 出, 幾人, 身)

def _換單位(值: F, 單: str, 問: str):
    import 換成問的單位
    m = re.search('(?i)\\bhow many ([a-z]+)', 問)
    return 值 if not m else None if (倍 := 換成問的單位.倍(單, m[1])) is None else 值 * 倍

def _接手(身):
    import 接基本行
    import 補空格
    from 基本.查 import 查行
    from .推 import 提到們
    行 = [接基本行.基本行(x) for x in 身]
    前, 後 = (查行(行[2]), 查行(行[-1]))
    動 = 前.動們 + (後.動們 if len(身) > 3 else [])
    式 = tuple((d['原形'] for d in 動))
    if 式 not in (('work', 'join'), ('work', 'start', 'help')):
        return None
    做, 加 = (動[0]['號'], 動[-1]['號'])
    if len(身) == 4 and (len(前.動們) != 1 or _數們(身[-1])):
        return None
    if len(身) == 3 and (not (前.有字.intersection(字()['接下來']) or len(前.全部('段')) == 2)):
        return None
    if _有('中斷', ' '.join(身[2:])) or not any((_有('自己', x['修']) for x in 前.修.get(做, []))):
        return None
    時 = _數們(身[2])
    if len(時) != 1 or not 時[0][3] or len(前.誰(做, '久')) != 1:
        return None
    久, _, _, 單 = 時[0]
    if not any((d['值'] == str(久) for d in 前.數.get(前.誰(做, '久')[0], []))):
        return None
    for 讀 in [前, 後] if len(身) == 4 else [前]:
        用到 = {格['誰'] for 動作 in 讀.動們 for 格 in 讀.角.get(動作['號'], [])}
        if any((x['號'] not in 用到 for 種 in ('詞', '代') for x in 讀.全部(種))):
            return None
        if any((格['角色'] not in ('主', '受', '久', '時') for 格們 in 讀.角.values() for 格 in 格們)):
            return None
    人 = 提到們(行[:2])
    名 = {x.號: x.字 for _, xs in 人 for x in xs}

    def 取(讀, 號, 格, 另=None):
        if len((格們 := 讀.誰(號, 格))) != 1:
            return None
        卡 = 讀.卡.get(格們[0])
        if not 卡:
            return None
        if not 卡['是代']:
            return 卡['原形']
        if not {'人', '單'}.issubset(卡['線索'].split()):
            return None
        候 = 補空格.找人(人, [k for k, v in 名.items() if v == 另])
        return 名[候[0][0]] if len(候) == 1 else None
    先 = 取(前, 做, '主')
    誰 = 取(後, 加, '主', 先)
    if not 先 or not 誰 or 誰 == 先:
        return None
    if 式[-1] == 'help' and 取(後, 動[-2]['號'], '主', 先) != 誰:
        return None
    if 後.誰(加, '受') or 式[-1] == 'join':
        if 取(後, 加, '受', 誰) != 先:
            return None
    return (先, 誰, 久, 單)

def _分段(題: str):
    if not 題.isascii() or not (拆 := _問和身(題)):
        return None
    問, 身 = 拆
    if len(身) not in (3, 4) or _有('分不了的事', 題) or _有('不是一件事', ' '.join(身[:2])):
        return None
    求 = re.fullmatch(字()['同做收尾'], 問)
    if not 求 or bool(_有('還要多久', 問)) == bool(_有('從頭算', 問)):
        return None
    if not (接 := _接手(身)):
        return None
    先, 後, 久, 單 = 接
    得 = _讀各段(問, 身[:2])
    if not 得 or len(得[1]) != 2 or (not _是同一件(得[1])):
        return None
    import 換成問的單位
    工時, 事 = ({}, set())
    for 種, 值, 尺, 段 in 得[1]:
        數 = _數們(段)
        if 種 != '獨' or 值 <= 0 or len(數) != 1 or (段[數[0][2]:].rstrip('.') != ' ' + 尺):
            return None
        誰 = re.fullmatch(字()['各自工時'], 段[:數[0][1]])
        倍 = 換成問的單位.倍(尺, 單)
        if not 誰 or not 倍:
            return None
        工時[誰['人']] = 值 * 倍
        事.add((誰['做'].lower(), 誰['物'].lower()))
    if len(工時) != 2 or set(工時) != {先, 後} or len(事) != 1:
        return None
    if 求['物'] and 求['物'].lower() != next(iter(事))[1]:
        return None
    全 = 工時[先]
    if not 0 < 久 < 全:
        return None
    率 = sum((1 / x for x in 工時.values()))
    剩 = (1 - 久 / 全) / 率
    總 = bool(_有('從頭算', 問))
    倍 = 換成問的單位.倍(單, 求['問單'].lower()) if 求['問單'] else F(1)
    if not 倍:
        return None
    答數 = (久 + 剩 if 總 else 剩) * 倍
    return (str(答數), f'{先} 先做 {久}/{全}，合做剩下的用 (1 - {久}/{全}) / ({率}) = {剩} {單}' + (f'，共 {久} + {剩} {單}' if 總 else ''))

def _拿掉幾天(問: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    行 = 接基本行.基本行(問)
    時 = {d['號'] for d in 語.取欄(行, '詞') if d['型別'] == '時間'}
    for d in sorted((d for d in 語.取欄(行, '數') if d['跟'] in 時 and d['位'] and d['值'].isdigit()), key=lambda d: -int(d['位'])):
        問 = 問[:int(d['位'])] + 問[int(d['位']) + len(d['原字']) + 1:]
    return 問

def 答(題: str) -> tuple:
    if _有('接手動作', 題) and (分段 := _分段(題)):
        return 分段
    if not (得 := _認(題)):
        return (None, '')
    問, 出, 幾人, 身 = 得
    問 = _拿掉幾天(問)
    獨, 合, 放 = ([x for x in 出 if x[0] == 種] for 種 in ('獨', '合', '放'))
    if any((x[1] <= 0 for x in 出)) or (not 合 and any((值 <= 4 and 值 != len(出) for 值, _, _, _ in _數們(問)))):
        return (None, '')
    if not 合 and len(獨) + len(放) >= 2 and 獨 and (not _有('自己', 問)) and (_有('一起', 問) or _有('一起', 身) or any((k[0] == len(出) for k in _數們(問))) or (放 and _有('開著', 身 + 問))):
        率 = sum((1 / x[1] for x in 獨)) - sum((1 / x[1] for x in 放))
        怎麼 = '一起做：' + ' + '.join((f'1/{x[1]}' for x in 獨)) + ''.join((f' - 1/{x[1]}' for x in 放))
    elif len(合) == 1 and len(獨) == 1 and (not 放) and (幾人 in (0, 2)) and (_有('自己', 問) or (_有('自己', 獨[0][3]) and _有('問另一個', 問))) and (not _有('一起', 問)) and _問的是別人(問, 獨[0][3]) and _在裡面(獨[0][3], 合[0][3]):
        率, 怎麼 = (1 / 合[0][1] - 1 / 獨[0][1], f'另一個自己做：1/{合[0][1]} - 1/{獨[0][1]}')
    else:
        return (None, '')
    if 率 <= 0 or (值 := _換單位(1 / 率, 出[0][2], 問)) is None:
        return (None, '')
    return (str(值), 怎麼)

def 少了什麼(題: str) -> str:
    if not (得 := _認(題)):
        return ''
    問, 出, _, 身 = 得
    if len(出) != 1:
        return ''
    if 出[0][0] == '獨' and (_有('一起', 問) or (_有('放掉的東西', 身) and _有('開著', 身))) and (not _有('自己', 問)) and _有('幫忙', 身):
        return '另一個自己做要多久，沒說'
    if 出[0][0] == '合' and _有('自己', 問) and (not _有('一起', 問)):
        return '其中一個自己做要多久，沒說'
    return ''
