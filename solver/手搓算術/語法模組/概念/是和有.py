# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
import 詞形
_主 = ('主詞', '被動的主詞')
from 基本.查 import 用處的字

@lru_cache(None)
def _字(哪排: str):
    return json.loads((Path(__file__).parent / '是和有.json').read_text(encoding='utf-8'))[哪排]

def _寫(句, *每句):
    import 拆兩句
    return 拆兩句.寫(句, *每句)

class _一句:

    def __init__(self, 句: str):
        import 接基本行
        self.句, 行 = (句, 接基本行.基本行(句))
        self.行 = 行
        self.詞 = {d['號']: d for d in 語.取欄(行, '詞') if d['位'].isdigit()}
        self.字 = {d['號']: d for d in 語.取欄(行, '字') if d['位'].isdigit()}
        self.角 = 語.取欄(行, '角')
        self.動們 = [d for d in 語.取欄(行, '動') if d['位'].isdigit()]
        self.全數 = [d for d in 語.取欄(行, '數') if d['位'].isdigit()]
        self.數 = [n for n in self.全數 if n['值'].replace('.', '').replace(',', '').replace('/', '').isdigit() and (not (n['值'] == '1' and n['原字'].lower() in ('a', 'an', 'one')))]
        self.用處 = {(d['哪種'], d['位']) for d in 語.取欄(行, '用處') if d['位'].isdigit()}

    def 誰(self, 動號, *角色) -> list:
        return [r['誰'] for r in self.角 if r['號'] == 動號 and r['角色'] in 角色]

    def 主(self, 動號) -> list:
        return [r['誰'] for r in self.角 if r['號'] == 動號 and r['依據'] in _主]

    def 迄(self, d) -> int:
        return int(d['位']) + len(d['原字'])

    def 內(self, 號) -> list:
        return [r['誰'] for r in self.角 if r['號'] == 號 and r['角色'] == '內']

    def 幾(self, 號):
        們 = [n for n in self.數 if n['跟'] == 號]
        return 們[0] if len(們) == 1 else None

    def 主要動(self):
        動位, 詞位 = ({d['位'] for d in self.動們}, {k: v['位'] for k, v in self.詞.items()})
        們 = [d for d in self.動們 if d['情形'] == '發生' and (主 := self.主(d['號'])) and (not any((詞位.get(x) in 動位 for x in 主)))]
        return 們[0] if len(們) == 1 else None

    def 動前(self, 動) -> tuple:
        前 = self.句[:int(動['位'])].rstrip()
        末 = 前.rsplit(' ', 1)
        return (len(末[0]), 末[1]) if len(末) == 2 and 末[1] in ('is', 'are', 'was', 'were') else (len(前), '')

def _開(句: str):
    return None if 句.rstrip().endswith('?') or not 句.isascii() else _一句(句)

def _有字(過去: bool, 多: bool) -> str:
    return ' had ' if 過去 else ' have ' if 多 else ' has '

def 組成就是有(句: str) -> list:
    if not (看 := _開(句)) or not 看.數:
        return []
    數 = min(看.數, key=lambda n: int(n['位']))
    動 = next((d for d in 看.動們 if d['原形'] in _字('組成就是有') and int(d['位']) < int(數['位']) and 看.主(d['號'])), None)
    if not 動 or 數['跟'] not in 看.詞 or 看.詞[數['跟']]['型別'] in ('度量', '錢', '時間') or ('/' in 數['值']):
        return []
    為 = next((x for x in 看.角 if x['號'] == 動['號'] and x['角色'] == '為' and (x['誰'] in 看.詞) and (看.迄(看.詞[x['誰']]) < int(數['位']))), None)
    斷 = 句.find(f" {為['依據']} ", 看.迄(動)) if 為 else -1
    中 = (句[看.迄(動):斷] + 句[看.迄(看.詞[為['誰']]):int(數['位'])] if 斷 > 0 else 句[看.迄(動):int(數['位'])]).split()
    頭 = next((x for x in sorted(_字('組成就是有')[動['原形']], key=len, reverse=True) if ' '.join(中).startswith(x)), None)
    if 頭 is None or [w for w in 中[len(頭.split()):] if w not in _字('數前面不影響的字')]:
        return []
    主 = 看.詞.get(看.主(動['號'])[0])
    尾, 助 = 看.動前(動)
    if 主 is None or (主['型別'] == '人' and 主['單複'] == '單') or (頭 == 'into' and 主['單複'] == '多') or (動['原形'] != 'consist' and 頭 and (not 助) and (動['原形'] != 'come') and (動['原形'] != 'comprise')):
        return []
    if 頭 == 'into' and re.search('\\binto [\\w-]+ (?:equal|identical|congruent)\\b', 句):
        return []
    if 頭 == 'into' and any((哪 == '每一個' and int(位) > int(動['位']) for 哪, 位 in 看.用處)) or (頭 == 'into' and 看.內(數['跟'])):
        return []
    return _寫(句, [(0, 尾), _有字(助 in ('was', 'were') or (not 助 and 動['時態'] == '過去'), 主['單複'] == '多'), (int(數['位']) if 頭 == 'into' or 動['原形'] in ('set', 'lay', 'arrange') else 看.迄(動) + (1 + len(頭) if 頭 else 0) + 1, len(句))])

def _有幾個(看, 句, 過去, 數, 起, 迄) -> list:
    return _寫(句, [f"There {('were' if 過去 else 'are')} ", (int(數['位']), 看.迄(數)), ' ', (起, 迄)])

def 個數是幾(句: str) -> list:
    if not (看 := _開(句)) or len(看.數) != 1 or (not (動 := (看.動們 and max((d for d in 看.動們 if d['情形'] == '發生'), key=lambda d: int(d['位']), default=None)))):
        return []
    數, 主們, 過去 = (看.數[0], 看.主(動['號']), 動['時態'] == '過去')
    if 數['怎麼跟'] != '省略' or len(主們) != 1 or 主們[0] not in 看.詞 or 看.誰(動['號'], '比') or (看.迄(數) < len(句.rstrip(' .')) and 句[看.迄(數):].strip(' .') != 'in number'):
        return []
    主, 起 = (看.詞[主們[0]], 0)
    if 動['原形'] == 'number' or 句[看.迄(數):].strip(' .'):
        if 主['單複'] != '多' or 動['原形'] not in ('number', 'be'):
            return []
        冠 = next((int(d['位']) for d in 語.取欄(看.行, '提到') if d['號'] == 主['號'] and d['怎麼'] == '前面的'), None)
        return _有幾個(看, 句, 過去, 數, len(句[:int(主['位'])].split(' ')[0]) + 1, len(句[:int(動['位'])].rstrip())) if 冠 == 0 else []
    if 動['原形'] != 'be':
        return []
    名 = next((n for n in 看.全數 if n['值'] in _字('個數的名字') and n['跟'] == 主['號']), None)
    if 名 is None and 主['原形'] in _字('個數的名字') and (len(看.內(主['號'])) == 1):
        名, 主 = (主, 看.詞.get(看.內(主['號'])[0]))
    if 名 is None or 主 is None or 主['單複'] != '多':
        return []
    if {*句[:int(名['位'])].lower().split()} - {'the', *_字('個數的名字')}:
        return []
    起 = 看.迄(名) + 4
    if 句[起 - 4:起] != ' of ' or 句[起:int(主['位'])].split(' ')[0] in ('the', 'his', 'her', 'their', 'a', 'an'):
        return []
    末 = len(句[:int(動['位'])].rstrip())
    形 = [d for d in 看.動們 if d is not 動 and any((r['號'] == d['號'] and r['誰'] == 主['號'] and (r['依據'] == '前面那個名詞') for r in 看.角))]
    if len(看.動們) != 1 + len(形) or len(形) > 1:
        return []
    段 = (int(數['位']), 看.迄(數))
    if not 形:
        return _有幾個(看, 句, 過去, 數, 起, 末)
    做 = 形[0]
    間, 做主 = (句[看.迄(主):int(做['位'])].split(), [看.詞[x] for x in 看.誰(做['號'], '主') if x in 看.詞 and x != 主['號']])
    if 做主 and len(做主) == 1 and (做主[0]['位'] == str(看.迄(主) + 1)) and (看.迄(做) == 末):
        return _寫(句, [(int(做主[0]['位']), 看.迄(做)), ' ', 段, ' ', (起, 看.迄(主))])
    if len(間) == 1 and 間[0] in ('who', 'that', 'which'):
        return _寫(句, [段, ' ', (起, 看.迄(主)), ' ', (int(做['位']), 末)])
    if not 間 and (not 做主):
        return _寫(句, [段, ' ', (起, 看.迄(主)), ' were ' if 過去 else ' are ', (int(做['位']), 末)])
    return []

@lru_cache(None)
def _說是多少(原: str) -> bool:
    from 詞網帳 import wn
    if 原 in 用處的字('不是在說多少的動作'):
        return False
    return 原 in _字('說是多少的動作') or any((h.name() == 'be.v.03' for x in wn.synsets(原, 'v')[:3] for p in x.hypernym_paths() for h in p))

def 單位就是量(句: str) -> list:
    if not (看 := _開(句)) or len(看.數) != 1 or (not (動 := 看.主要動())):
        return []
    數, 動號 = (看.數[0], 動['號'])
    量, 主們 = (看.詞.get(數['跟']), 看.主(動號))
    if 量 is None or 量['型別'] not in ('度量', '錢') or 數['怎麼跟'] != '幾個' or (len(主們) != 1) or (主們[0] not in 看.詞) or 語.取欄(看.行, '代') or 語.取欄(看.行, '連'):
        return []
    主, 原 = (看.詞[主們[0]], 動['原形'])
    尾, 助 = 看.動前(動)
    if 主['型別'] in ('人', '一群人', '車', '時間', '錢', '度量') or 尾 <= 0 or 助 in ('was', 'were'):
        return []
    怎 = {r['角色'] for r in 看.角 if r['號'] == 動號 and r['誰'] == 量['號']}
    if any((r['號'] == 動號 and r['誰'] == 量['號'] and (r['依據'] == 'by') for r in 看.角)):
        return []
    受 = [看.詞[x] for x in 看.誰(動號, '受') if x in 看.詞 and x not in 主們]
    類 = next((d['類'] for d in 語.取欄(看.行, '類') if d['號'] == 動號), '')
    屬, 多, 起, 末 = (量['屬於'].split(), 主['單複'] == '多', int(數['位']), 看.迄(量))
    是錢, 是重, 是長 = (量['型別'] == '錢', any((x.endswith(('weight_unit', 'mass_unit')) for x in 屬)), any((x.endswith('linear_unit') for x in 屬)))
    後 = next((d for d in 看.字.values() if int(d['位']) == 末 + 1), None)
    修們 = {m['修'].lower() for m in 語.取欄(看.行, '修') if m['號'] in (量['號'], 動號)}
    是 = ' are ' if 多 else ' is '
    if 看.誰(動號, '比') or {'more', 'less', 'another', 'extra', 'fewer'} & 修們 or any((哪 == '又一份' for 哪, _ in 看.用處)):
        return _寫(句, [(0, 尾), 是, (起, len(句))]) if 是長 and (not 助) and _說是多少(原) and 後 and (後['級'] == '比較') and _是尺寸字(後['原形']) else []
    if 是重 and len(受) == 1 and (受[0]['原形'] in _字('秤')) and ('處' in 怎):
        pass
    elif 原 == 'be':
        尾巴 = 是長 and 後 and ('量' in 怎) and (後['級'] != '比較') and any((int(d['位']) > 看.迄(後) for d in 看.詞.values()))
        return _寫(句, [(0, 看.迄(後))]) if 尾巴 and len(看.動們) == 1 and (',' not in 句) else []
    elif any((看.內(x['號']) == [量['號']] and x['原形'] in 用處的字('量和價錢的名字') for x in 受)):
        pass
    elif 是錢:
        if '價' not in 怎 or 受 or 類 == '用錢換進來' or (原 not in 用處的字('標多少錢的動作' if 助 else '說是多少錢的動作')):
            return []
    elif any((r['號'] == 動號 and r['誰'] == 量['號'] and (r['角色'] == '量') and r['依據'] for r in 看.角)):
        return []
    elif 是重 or 是長:
        緊接 = 看.迄(動) + 1 == 起
        if not 怎 and (not 緊接) or (受 and 量 not in 受) or (not (助 and 類 == '做' or (not 助 and (_說是多少(原) or (原 == 'rise' and 主['型別'] in ('地方', '植物')))))):
            return []
    if 是錢:
        return _寫(句, [(0, 尾), ' cost ' if 多 else ' costs ', (起, len(句))])
    if any((int(n['位']) > 末 for n in 看.全數)) or any((哪 == '每一個' and int(位) > 末 for 哪, 位 in 看.用處)):
        return []
    if 是長 and 主['原形'].lower() in __import__('載入').表('尺寸圖.json')['屬']:
        return []
    if 是長 and any((d['原形'].lower() in ('map', 'model', 'drawing', 'blueprint', 'diagram', 'photo') for d in 看.詞.values())):
        return []
    if 是長 and any((int(d['位']) > 末 and d['原形'].lower() in ('length', 'width', 'height', 'depth', 'thickness', 'area', 'perimeter') for d in 看.詞.values())) or (是長 and 後 and (後['原形'].lower() in ('across', 'around'))):
        return []
    if 是重:
        return _寫(句, [(0, 尾), ' weigh ' if 多 else ' weighs ', (起, 末)])
    if not 是長:
        return []
    import 尺寸句
    名 = 尺寸句.說尺寸的字('屬')
    if any((int(d['位']) >= 末 and d['原形'] in 名 for d in 看.詞.values())) or any((int(d['位']) >= 末 and d['原形'] in 名 for d in 看.字.values())):
        return []
    if 主['原形'] in 名:
        return _寫(句, [(0, 尾), 是, (起, 末)])
    return _寫(句, [(0, 尾), 是, (起, 看.迄(後))] if 後 and 後['級'] != '比較' and _是尺寸字(後['原形']) else [(0, 尾), 是, (起, 末), ' tall' if 原 in _字('豎著的') else ' long'])

def _是尺寸字(w: str) -> bool:
    return w in _字('尺寸字')

def 是一群幾個(句: str) -> list:
    if not (看 := _開(句)) or len(看.數) != 1 or (not (動 := 看.主要動())) or (動['原形'] != 'be'):
        return []
    數, 主們 = (看.數[0], 看.主(動['號']))
    群 = [看.詞[x] for x in 看.誰(動['號'], '樣') if x in 看.詞 and 看.內(x) == [數['跟']]]
    if len(群) != 1 or len(主們) != 1 or 主們[0] not in 看.詞 or (數['跟'] not in 看.詞) or (看.詞[數['跟']]['型別'] in ('度量', '錢', '時間')):
        return []
    from 常識 import 集合
    if 群[0]['型別'] != '一群人' and (not any((集合.屬於(群[0]['原形'], 類).get('值') == 1 for 類 in ('group', 'collection', 'set')))):
        return []
    return _寫(句, [(0, len(句[:int(動['位'])].rstrip())), _有字(動['時態'] == '過去', 看.詞[主們[0]]['單複'] == '多'), (int(數['位']), len(句))])

def 一群裡各幾個(句: str) -> list:
    if not (看 := _開(句)) or not (動 := 看.主要動()) or 看.主要動() != 看.動們[-1]:
        return []
    主們 = 看.主(動['號'])
    from 常識 import 兩半
    群 = 看.詞.get(主們[0]) if 主們 else None
    裡 = [x for x in 看.內(群['號']) if x in 看.詞 and 看.幾(x)] if 群 else []
    旁 = [x for x in 主們[1:] if x in 看.詞 and 看.幾(x)]
    if 旁 and (not (len(旁) == len(主們) - 1 == len(裡) == 1 and 句[看.迄(看.詞[裡[0]]):int(看.幾(旁[0])['位'])] == ' and ' and (看.詞[旁[0]]['原形'] in {兩半.另一種(看.詞[裡[0]]['原形'], 群名) for 群名 in ('child', 'adult')}))):
        return []
    if not 裡 or (len(主們) > 1 and (not 旁)) or 群['型別'] not in ('一群人', '容器', '未分類') or (句[:int(群['位'])].strip().lower() not in ('a', 'an', 'the')) or (len(裡) != len(看.內(群['號']))) or any((看.詞[x]['型別'] != '人' for x in 裡)):
        return []
    裡 += 旁
    頭 = (int(看.幾(裡[0])['位']), 看.迄(看.詞[裡[-1]]))
    在 = ['There are ', 頭, ' in ', 句[:1].lower(), (1, 看.迄(群))]
    if len(裡) > 1:
        return _寫(句, 在, ['The ', (int(群['位']), 看.迄(群)), (頭[1], len(句))]) if 看.內(群['號']) else []
    有 = [x for x in 看.誰(動['號'], '受') if x in 看.詞 and 看.幾(x)]
    和, 全 = (sum((int(看.幾(x)['值']) for x in 有)), int(看.幾(裡[0])['值']))
    if 動['原形'] not in ('have', 'include', 'contain') or not 有 or 和 > 全 or (和 < 全 and (not all((兩半.另一種(看.詞[x]['原形'], 看.詞[裡[0]]['原形']) or 兩半.只說了一種人(看.詞[x]['原形'], 看.詞[裡[0]]['原形']) for x in 有)))) or 句[看.迄(看.詞[有[-1]]):].strip(' .'):
        return []
    人 = (int(看.詞[裡[0]]['位']), 看.迄(看.詞[裡[0]]))
    塊 = []
    for i, x in enumerate(有):
        n = 看.幾(x)
        塊 += [' and ' if i else '', (int(n['位']), 看.迄(n)), ' ', 人, ' are ', (int(看.詞[x]['位']), 看.迄(看.詞[x]))]
    return _寫(句, 在, 塊)

def 待在那裡(句: str) -> list:
    if not (看 := _開(句)) or len(看.數) != 1 or (not (動 := 看.主要動())) or (動['原形'] not in 用處的字('待在那裡的動作')):
        return []
    數, 主們 = (看.數[0], 看.主(動['號']))
    處 = [r for r in 看.角 if r['號'] == 動['號'] and r['角色'] == '處' and (r['誰'] in 看.詞)]
    if len(主們) != 1 or 數['跟'] != 主們[0] or 數['位'] != '0' or (len(處) != 1) or 看.誰(動['號'], '受', '去', '到', '從'):
        return []
    介 = 句.rfind(f" {處[0]['依據']} ", 看.迄(動) - 1, int(看.詞[處[0]['誰']]['位']))
    if 介 < 0 or (介 <= 看.迄(動) and 動['原形'] not in 用處的字('待在那裡容易讀錯的')):
        return []
    return _寫(句, [f"There {('were' if 動['時態'] == '過去' else 'are')} ", (0, 看.迄(看.詞[主們[0]])), (介, len(句))])

def 兩個量一起(句: str) -> list:
    if not (看 := _開(句)) or not (動 := 看.主要動()) or 動['原形'] != 'be':
        return []
    量 = sorted((看.詞[x] for x in 看.主(動['號']) if x in 看.詞 and 看.詞[x]['原形'] in (*_字('尺寸的名字'), *用處的字('量和價錢的名字'))), key=lambda d: int(d['位']))
    數 = sorted(看.數, key=lambda n: int(n['位']))
    if len(量) < 2 or len(量) != len(看.主(動['號'])) or len(數) != len(量) or any((int(n['位']) < int(動['位']) for n in 數)):
        return []
    單 = [看.詞.get(n['跟']) for n in 數]
    if 單[-1] is None or 單[-1]['型別'] not in ('度量', '錢'):
        return []
    的, 是 = ((看.迄(量[-1]), len(句[:int(動['位'])].rstrip())), ' was ' if 動['時態'] == '過去' else ' is ')
    又的 = 句[slice(*的)].replace(' of a ', ' of the ').replace(' of an ', ' of the ')
    return _寫(句, *[[(0, int(量[0]['位'])), (int(q['位']), 看.迄(q)), 又的 if k else 的, 是, (int(n['位']), 看.迄(n)), ' ', (int((u or 單[-1])['位']), 看.迄(u or 單[-1]))] for k, (q, n, u) in enumerate(zip(量, 數, 單))])

def 幾個一共多重(句: str) -> list:
    if not (看 := _開(句)) or len(看.數) != 2 or (not (動 := 看.主要動())) or (動['原形'] != 'be'):
        return []
    主們 = [看.詞[x] for x in 看.主(動['號']) if x in 看.詞]
    if len(主們) != 1 or 主們[0]['原形'] not in (*_字('多重的名字'), *用處的字('價錢的名字')) or len((裡 := 看.內(主們[0]['號']))) != 1 or (not (幾 := 看.幾(裡[0]))) or (not 看.內(裡[0])):
        return []
    if {w.lower() for w in re.findall('[A-Za-z]+', 句[:int(動['位'])])} & {'total', 'combined', 'average'}:
        return []
    值 = next((n for n in 看.數 if n is not 幾))
    單 = 看.詞.get(值['跟'])
    if 單 is None or 單['型別'] not in ('度量', '錢') or int(值['位']) < int(動['位']):
        return []
    重 = 主們[0]['原形'] in _字('多重的名字')
    if 重 == (單['型別'] == '錢'):
        return []
    寫的 = (' weighed ' if 動['時態'] == '過去' else ' weigh ') if 重 else ' cost '
    return _寫(句, [(int(幾['位']), len(句[:int(動['位'])].rstrip())), 寫的, (int(值['位']), 看.迄(單))])

def 兩個裡那個(句: str) -> list:
    if not (看 := _開(句)) or not (動 := 看.主要動()) or len((主們 := 看.主(動['號']))) != 1 or (主們[0] not in 看.字):
        return []
    樣, 群 = (看.字[主們[0]], next((n for n in 看.數 if n['跟'] in 看.詞 and int(n['位']) < int(動['位'])), None))
    if 群 is None or (樣['級'] != '比較' and 樣['原形'] not in _第幾) or int(樣['位']) > int(群['位']):
        return []
    物 = 看.詞[群['跟']]
    if 物['單複'] != '多' or 物['型別'] in ('數', '度量') or 物['原形'] in ('number', 'integer', 'digit', 'angle', 'side'):
        return []
    return _寫(句, [(0, 看.迄(樣)), ' ', (看.迄(群) + 1, int(物['位'])), 物['原形'], (看.迄(物), len(句))])

def 一個帶著幾個(句: str) -> list:
    if ' with ' not in 句 or not (看 := _開(句)) or len(看.數) != 1:
        return []
    幾 = 看.數[0]
    帶 = [r for r in 看.角 if r['角色'] == '帶' and r['誰'] == 幾['跟'] and (r['號'] in 看.詞)]
    動 = 看.主要動()
    if len(帶) != 1 or not 動 or (not any((d['號'] == 動['號'] and d['類'] == '有' for d in 語.取欄(看.行, '類')))) or (看.誰(動['號'], '受') != [帶[0]['號']]):
        return []
    物, 裡 = (看.詞[帶[0]['號']], 看.詞.get(幾['跟']))
    冠 = next((n for n in 看.全數 if n['跟'] == 物['號'] and n['原字'].lower() in ('a', 'an')), None)
    if not 裡 or not 冠 or 物['型別'] in ('容器', '人', '一群人', '動物') or (裡['型別'] in ('度量', '錢', '時間')) or (句[看.迄(物):int(幾['位'])] != ' with ') or (句[看.迄(裡):] != '.'):
        return []
    return _寫(句, [(0, 看.迄(物))], [f"The {句[看.迄(冠) + 1:int(物['位'])]}{物['原形']}{_有字(動['情態'] == '過去' if '情態' in 動 else 動['原字'] in ('had', 'owned'), False)}", (int(幾['位']), 看.迄(裡))])

@lru_cache(maxsize=1)
def _裝在每個():
    from 基本.查 import 字式
    每 = f"(?:{字式('每一個')})"
    return re.compile(f'(?:^|,? and |, )(?P<幾>\\d+) (?P<物>[a-z]+(?: [a-z]+)?) (?:can )?fit (?:[a-z]+ )?{每} (?P<箱>[a-z]+)(?:, [a-z]+ {每} (?P=箱) (?:is )?(?:completely )?(?:full|filled))?\\.$')

def 每個裝得下(句: str) -> list:
    if ' fit ' in 句 and (m := _裝在每個().search(句)):
        return _寫(句, *([[(0, m.start())]] if m.start() else []), [f"Each {m['箱']} holds ", m.span('幾'), ' ', m.span('物'), '.'])
    if not (看 := _開(句)) or len(看.數) != 2:
        return []
    堆, 每 = sorted(看.數, key=lambda n: int(n['位']))
    動 = next((d for d in 看.動們 if d['原形'] in _字('裝得下的動作') and d['原字'].endswith('ing') and (看.誰(d['號'], '受') == [每['跟']])), None)
    if 動 is None or 堆['跟'] not in 看.詞 or 看.詞[堆['跟']]['單複'] != '多':
        return []
    物, 動位 = (看.詞[堆['跟']], int(動['位']))
    夾 = 句[看.迄(物):動位].split()
    每個 = next((哪 for 哪, 位 in 看.用處 if 哪 in ('每一個', '全部') and 看.迄(物) < int(位) < 動位), None)
    寫全 = len(夾) > 1 and 每個 == '每一個' and next((d for d in 看.詞.values() if d['原形'] == 物['原形'] and d is not 物 and (看.迄(d) == 動位 - 1)), None)
    句尾每 = not 每個 and any((哪 == '每一個' and int(位) > 動位 and (' ' not in 句[int(位):]) for 哪, 位 in 看.用處))
    if 寫全 or 句尾每:
        頭 = 句[:int(next((位 for 哪, 位 in 看.用處 if 哪 == '每一個' and int(位) < 動位))) if 寫全 else 動位].rstrip(' ,')
        尾 = len(句) if 寫全 else 句.rindex(' ')
        前綴 = 句[看.迄(堆) + 1:int(物['位'])] if 句尾每 else ''
        return _寫(句, [(0, len(頭))], [f"Each {前綴}{物['原形']} {_字('裝得下的動作')[動['原形']]} ", (int(每['位']), 尾), '' if 寫全 else '.'])
    if not 每個 or 句[看.迄(物)] != ',' or (len(夾) == 2 and 每個 == '每一個' and (動['原形'] != 'seat')):
        return []
    前綴 = 句[看.迄(堆) + 1:int(物['位'])]
    return _寫(句, [(0, 看.迄(物))], [f"Each {前綴}{物['原形']} {_字('裝得下的動作')[動['原形']]} ", (int(每['位']), len(句))])
_第幾 = ('first', 'second', 'third', 'fourth', 'fifth', 'last', 'other')

def 兩堆差幾倍(句: str) -> list:
    if not (看 := _開(句)) or not (動 := 看.主要動()) or 動['原形'] != 'be' or (len(看.動們) != 1) or (len((主們 := 看.主(動['號']))) != 1):
        return []
    屬 = {r['號']: r['誰'] for r in 看.角 if r['角色'] == '屬' and r['誰'] in 看.詞}
    物, 倍 = (看.詞.get(主們[0]), [n for n in 看.全數 if n['怎麼跟'] == '倍' and int(n['位']) > int(動['位'])])
    另 = [x for x in 屬 if x in 看.詞 and int(看.詞[x]['位']) > int(動['位'])]
    if not 物 or 主們[0] not in 屬 or len(倍) != 1 or (len(另) != 1) or (not (幾 := 看.幾(主們[0]))) or 句[看.迄(看.詞[另[0]]):].strip(' .'):
        return []
    甲, 乙 = (看.詞[屬[主們[0]]], 看.詞[屬[另[0]]])
    中 = 句[int(倍[0]['位']):int(乙['位'])].split()
    多 = [w for w in 中 if w in ('as', 'many')]
    if 多 not in ([], ['as', 'many', 'as']) or len(中) - len(多) > 2 or 詞形.幹(句[:int(甲['位'])].strip().lower() or 'the') not in ('the', ''):
        return []
    誰 = (0, 看.迄(甲))
    幾倍 = (int(倍[0]['位']), int(倍[0]['位']) + len(' '.join(中[:len(中) - len(多)])))
    名 = (int(物['位']), 看.迄(物))
    return _寫(句, [誰, _有字(動['時態'] == '過去', False), (int(幾['位']), 名[1])], [誰, _有字(動['時態'] == '過去', False), 幾倍, ' as many ', 名, ' as ', (int(乙['位']), 看.迄(乙))])

def 原來多長(句: str) -> list:
    if not (看 := _開(句)) or not (動 := 看.主要動()) or len((主們 := 看.主(動['號']))) != 1 or (主們[0] not in 看.詞):
        return []
    物 = 看.詞[主們[0]]
    前 = 看.動前(動)
    夾 = 句[看.迄(物):前[0]]
    量 = [n for n in 看.數 if 看.迄(物) < int(n['位']) < 前[0] and n['跟'] in 看.詞 and (看.詞[n['跟']]['型別'] == '度量')]
    if len(量) != 1 or 句[:int(物['位'])].split(' ')[0].lower() not in ('a', 'an', 'the'):
        return []
    先, 尾 = (句[看.迄(物):int(量[0]['位'])].strip(), 句[看.迄(看.詞[量[0]['跟']]):前[0]].strip())
    if 先 and 先.lower() not in 用處的字('一開始') or not _是尺寸字(尾) or (not 夾.strip()):
        return []
    return _寫(句, [(0, 看.迄(物)), ' is ', (int(量[0]['位']), 前[0])], ['The ', (句.index(' ') + 1, 看.迄(物)), (前[0], len(句))])

def 沒說是長(句: str) -> list:
    import 帶多大
    import 單位換算
    if not (看 := _開(句)) or not (動 := 看.主要動()) or 動['原形'] != 'be' or (len(看.動們) != 1) or (len((主們 := 看.主(動['號']))) != 1) or (len(看.數) != 1):
        return []
    量, 物 = (看.詞.get(看.數[0]['跟']), 看.詞.get(主們[0]))
    if not 量 or not 物 or 量['型別'] != '度量' or 句[看.迄(量):].strip(' .') or (not (位 := 單位換算.單位(量['原形']))) or (not 位.dim.startswith('長度')) or (not 帶多大.是長條的(物['原形'])):
        return []
    return _寫(句, [(0, 看.迄(量)), ' long'])

def 後半省了是(句: str) -> list:
    if not (看 := _開(句)) or len(看.動們) != 1 or 看.動們[0]['原形'] != 'be' or (len(看.數) != 2) or (' and ' not in 句) or (len((主們 := 看.主(看.動們[0]['號']))) != 1):
        return []
    前數, 後數 = sorted(看.數, key=lambda n: int(n['位']))
    接 = 句.find(' and ', int(前數['位']))
    另 = [d for d in 看.詞.values() if 接 < int(d['位']) and 看.迄(d) + 1 == int(後數['位'])]
    if 接 < 0 or len(另) != 1 or 主們[0] not in 看.詞 or (not int(看.詞[主們[0]]['位']) < int(看.動們[0]['位']) < int(前數['位'])) or (另[0]['單複'] != '單') or (看.詞[主們[0]]['型別'] != 另[0]['型別']):
        return []
    頭 = 句[接 + 5:int(另[0]['位'])].split()
    if 另[0]['型別'] != '人' and (not (頭 and 頭[0].lower() in ('a', 'an', 'the', 'his', 'her', 'its', 'their', 'my'))) or len(頭) > 3:
        return []
    單, 後尾 = ((看.迄(前數), 接), 句[看.迄(後數):].strip(' .'))
    前尾 = 句[單[0]:單[1]].split()
    補 = [(看.迄(後數), len(句.rstrip(' .'))), ' ' + 前尾[-1] if len(前尾) > 1 and len(後尾.split()) == 1 and (後尾 != 前尾[-1]) else ''] if 後尾 else [單]
    if not 前尾 or (後尾 and 詞形.幹(後尾.split()[0]) != 詞形.幹(前尾[0])):
        return []
    return _寫(句, [(0, 接)], [(接 + 5, 看.迄(另[0])), _是動(看.動們[0]), (int(後數['位']), 看.迄(後數)), *補])

def _是動(動) -> str:
    return ' was ' if 動['時態'] == '過去' else ' is '

def 借出去了(句: str) -> list:
    if not (看 := _開(句)) or len(看.數) != 1 or (not (動 := next((d for d in 看.動們 if d['原形'] == 'be'), None))) or (int(看.數[0]['位']) > int(動['位'])):
        return []
    import 份與整體
    尾 = 句[看.迄(動):].strip(' .')
    return _寫(句, [(0, 看.迄(動)), ' checked out']) if 'loan' in 尾 and any((份與整體.說不在(x) for x in (尾, 尾.split(' ', 1)[-1]))) else []

def 過了一晚(句: str) -> list:
    if not (看 := _開(句)):
        return []
    晚 = [d for d in 看.字.values() if d['原形'] in 用處的字('過了一個晚上') and 看.迄(d) == len(句.rstrip(' .'))]
    return _寫(句, [(0, int(晚[0]['位'])), 'last night']) if 晚 else []

def 省的是同一種(句: str) -> list:
    if not (看 := _開(句)) or not (動 := 看.主要動()) or len((主們 := 看.主(動['號']))) != 1 or (主們[0] not in 看.詞):
        return []
    比 = [看.字[x] for x in 看.誰(動['號'], '比') if x in 看.字]
    主修 = {m['修'].lower() for m in 語.取欄(看.行, '修') if m['號'] == 主們[0]}
    if len(比) != 1 or (比[0]['原形'] not in _第幾 and 比[0]['級'] != '比較') or (not (主修 & {*_第幾} or any((d['級'] == '比較' and d['原字'].lower() in 主修 for d in 看.字.values())))) or (看.迄(比[0]) != len(句.rstrip(' .'))):
        return []
    return _寫(句, [(0, 看.迄(比[0])), ' ', 看.詞[主們[0]]['原字']])

def 省了裝法(句: str) -> list:
    if not (看 := _開(句)) or not (動 := 看.主要動()) or len((比 := 看.誰(動['號'], '比'))) != 1 or (比[0] not in 看.詞):
        return []
    後 = 看.詞[比[0]]
    器們 = [看.詞[h] for h in 看.誰(動['號'], '受') if h in 看.詞 and len((內 := 看.誰(h, '內'))) == 1 and (內[0] in 看.詞) and (內[0] != 比[0]) and (看.詞[內[0]]['型別'] == 後['型別'] != '人')]
    if len(器們) != 1 or 看.誰(比[0], '內') or 句[:int(後['位'])].split()[-1:] != ['than']:
        return []
    return _寫(句, [(0, int(後['位'])), 器們[0]['原字'], ' of ', (int(後['位']), len(句))])

def 省了名字(句: str, 帳) -> list:
    if not (看 := _開(句)) or not 看.動們 or (not 看.數):
        return []
    動 = 看.動們[0]
    樣 = next((d for d in 看.字.values() if 看.迄(d) + 1 == int(動['位']) and (d['級'] == '比較' or d['原形'] in _第幾)), None)
    if 樣 is None or 句[:int(樣['位'])].strip().lower() != 'the':
        return []
    是第幾 = 樣['原形'] in _第幾
    叫 = {}
    for x in 帳.提過.values():
        片 = x.字.lower().split()
        if len(片) == 2:
            叫.setdefault(片[1], []).append(片[0])
    同 = [名 for 名, 們 in 叫.items() if any((w in _第幾 if 是第幾 and 樣['原形'] != 'other' else w.endswith('er') or w in _第幾 for w in 們))]
    return _寫(句, [(0, 看.迄(樣)), ' ', 同[0], (看.迄(樣), len(句))]) if len(同) == 1 else []

def 只說都滿(料) -> bool:
    if len(料.動) != 1 or any((料.誰(v, '內') for v in 料.誰(next(iter(料.動)), '主'))):
        return False
    號, 動 = next(iter(料.動.items()))
    樣 = [料.字[w] for w in 料.誰(號, '樣') if w in 料.字]
    return 料.類.get(號) == '是' and 動['情形'] == '發生' and (len(樣) == 1) and (樣[0]['原形'] in _字('滿')) and bool(料.數) and all((n['跟'] in 料.誰(號, '主') and (not n['值'][:1].isdigit()) and any((d['位'] == n['位'] and d['哪種'] in ('每一個', '全部') for d in 語.取欄(料.行, '用處'))) for n in 料.數))

def _人數們() -> str:
    return '|'.join(_字('人數的名字'))

def 人數就是有(句: str) -> list:
    m = re.fullmatch(f"(?i)(?:the )?(?:(?:{'|'.join(sorted({*用處的字('原來那些'), 'first'}))}) )?(?P<名>{_人數們()}) (?P<動>[a-z]+)(?: at| with)? (?P<列>\\d[^.]*)\\.", 句)
    if not m or (詞形.動詞原形(m['動']) or m['動']) not in ('be', 'begin', 'start', 'stand') or (not re.fullmatch('\\d+ [a-z]+(?:(?:, and |, | and )\\d+ [a-z]+)*', m['列'])):
        return []
    return _寫(句, ['the ', _字('人數的名字')[m['名'].lower()], ' has ', m.span('列')])

def 只說會變(句: str) -> list:
    m = re.fullmatch(f'(?i)(?:(?:the )?(?:{_人數們()})|it|this) (?:then )?(?:changes|changed) (?:when|after|as) (?P<後>\\d[^.]*)\\.', 句)
    return _寫(句, [m.span('後')]) if m else []

def 先說本來有(句: str) -> list:
    import 文法部件
    import 數詞
    from 字義 import 進出方向
    數 = f'(?:\\d+|(?i:{數詞.串(數詞.整數詞())}))'
    m = re.fullmatch(f"(?P<前>{數} [^.]*?)(?P<一> an? )(?P<場>[a-z]+(?: [a-z]+)??) (?:(?:originally|initially) )?(?:{'|'.join(_字('一群人本來有'))}) (?P<列>{數} [a-z]+(?:(?:, and |, | and ){數} [a-z]+)*)\\.", 句)
    if not m or not {'一群人', '地方', '組織'} & {*文法部件.型別(m['場'].split()[-1])}:
        return []
    動們 = re.findall(f'(?:^|and ){數} [a-z]+ ([a-z]+)', m['前'])
    if not 動們 or len(動們) != len(re.findall(f'\\b{數}\\b', m['前'])) or (not all((進出方向(w) or 進出方向(詞形.動詞原形(w) or w) for w in 動們))):
        return []
    return _寫(句, ['a ', m.span('場'), ' has ', m.span('列')], [m.span('前'), ' the ', m.span('場')])
