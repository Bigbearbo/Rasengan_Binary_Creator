# -*- coding: utf-8 -*-
import re
import 螺旋語 as 語
import 詞形
import 載入
from 基本.查 import 鈔票, 用處的字, 查行, 看不懂 as 不會
from 移轉字 import 動詞表, 字
from 讀者寫行 import 一句, 數字
看得懂的角 = ('主', '受', '到', '從', '處', '時')
歸別人的角 = {'每', '比', '久'}
類的向 = {'拿到': '得', '用錢換進來': '得', '交出去': '失', '用掉': '失', '用錢換出去': '失'}
沒說死 = {'both', 'all', 'each', 'every', 'some', 'most', 'any', 'several', 'few', 'none', 'no'}
不是地方的 = {'時間', '錢', '度量', '不明'}
裝得下 = {'容器', '地方', '家具', '車'}
一起還是各自 = {'both', 'either', 'neither'}
失的類 = {'交出去', '用掉', '用錢換出去'}
數得出幾個 = ('幾個', '其中', '省略', '除了', '倍', '幾成')
可以少 = ('沒有跟到東西', '可是沒有東西', '沒進任何一件事')
只是想的說的 = {'verb.cognition', 'verb.communication', 'verb.emotion'}
在比 = {'than', 'each', 'every', 'per', 'average', 'plus', 'minus'}

def 是收錢的(字: str) -> bool:
    from 思考迴圈_價目 import _收錢人
    return bool(re.fullmatch(_收錢人, 字, re.I)) or 字 in 用處的字('收錢的人')

def 一張多少(行們) -> dict:
    查 = 查行(行們)
    付 = {v['號'] for v in 查.動們 if v['原形'] in (*用處的字('拿錢出來'), *用處的字('拿出去付'))}
    出 = {}
    for r in 查.全部('角'):
        物 = 查.卡.get(r['誰'], {})
        if r['角色'] == '每' and 查.型別(r['號']) == '錢' and any((n['值'].isdigit() for n in 查.數.get(r['誰'], []))) and (物.get('原形') in 用處的字('鈔票硬幣') or (物.get('線索') in {f'量詞 {x}' for x in 用處的字('鈔票的量詞')} and any((q['號'] in 付 and q['角色'] == '受' and (q['誰'] == r['誰']) for q in 查.全部('角'))))):
            出[r['誰']] = r['號']
    return 出

def 一定有對方(原形: str) -> bool:
    return 原形 in 字['一定有對方']

def 基本義(原形: str) -> str:
    from 詞網帳 import wn
    們 = wn.synsets(原形, 'v')
    return 們[0].lexname() if 們 else ''

class 不歸我(Exception):
    pass

class 筆記:

    def __init__(self):
        self.行們, self.剛才的, self.拿過的 = ([], None, set())

    def 寫(self, 來, 去, 物, 值, 動, v, 數=None, 留下='', 情形=''):
        self.行們.append(語.行('進出', 來, 去, 物, 值, 動, v['號'], f"{數['原字']}@{數['位']}" if 數 else '', 留下, 情形 or v['情形'], '移轉'))

def 讀(行們: list) -> list:
    料 = 句料(行們)
    付找們 = {v['號']: x for v in 料.動們 if (x := 料.付找(v))}
    料.走一趟()
    件們 = [(v, *得失) for v in 料.動們 if v['號'] not in {*付找們, *料.同一趟} and (得失 := 料.得失(v))]
    件們 = 料.拿出來再送(件們)
    記 = 筆記()
    記.行們 += 付找們.values()
    try:
        if 件們:
            料.先看能不能讀(件們)
    except 不會 as e:
        return [語.行('不懂', '移轉', str(e), '')] if any((v['原形'] not in 字['欠著'] for v, _, _ in 件們)) else []
    不懂 = []
    for v, 原, 向 in 件們:
        try:
            料.這件能不能讀(v)
            _寫(記, 料, v, 原, 向)
        except 不歸我:
            pass
        except 不會 as e:
            if v['原形'] not in 字['欠著']:
                不懂.append(語.行('不懂', '移轉', str(e), ''))
    return 記.行們 + 不懂

def 寫成事實(句: str, 行們: list, 進出們=None) -> list:
    進出們 = 讀(行們) if 進出們 is None else 進出們
    料, 筆 = (句料(行們), 一句(句, '移轉讀者'))
    if (還沒 := next((d for d in 語.取欄(進出們, '進出') if d['情形'] != '發生' and d['動'] not in 字['欠著']), None)):
        return 筆.不懂(next((v['原字'] for v in 料.動們 if v['號'] == 還沒['動號'])))
    if (不懂們 := 語.取欄(進出們, '不懂')):
        return 筆.不懂(不懂們[0]['詞'])

    def 叫(號, 缺):
        if 號 == '外':
            return '外'
        if 號 == '沒寫':
            return 筆.空(缺)
        return 筆.空(缺, 料.起迄(號)[0], 料.字(號)) if 料.是代(號) else 筆.名(*料.名(號, 誰的=缺 == '人'))
    for d in 語.取欄(進出們, '進出'):
        if d['動'] in 字['欠著']:
            continue
        原字, _, 位 = d['依據'].rpartition('@')
        沒說幾個 = not d['值'] or 原字.lower() in ('a', 'an')
        值 = 筆.空('數', int(位), 'all but') if d['留下'] else 筆.空('數', *((int(位), 原字) if 位 else ())) if 沒說幾個 else 數字(int(位), 原字, d['值']) if 位 else 筆.空('數', 料.起迄(d['物'])[0], 料.字(d['物']))
        來, 去, 物 = (叫(d['來'], '人'), 叫(d['去'], '人'), 叫(d['物'], '東西'))
        筆.寫('移轉', 來, 去, 物, 值, 角色=d['動'].replace(' ', '·'))
        if d['留下']:
            筆.寫('量', 來, 物, 數字(int(位), 原字, d['留下']), 角色='剩下', 時='現在')
        for n in (n for x in (d['來'], d['去']) for n in 料.數.get(x, []) if n['位']):
            筆.用到('幾個人', int(n['位']), int(n['位']) + len(n['原字']))
        v = next((v for v in 料.動們 if v['號'] == d['動號']))
        筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))
        for x in (x for 色 in ('時', '處', '為', '到') for x in 料.誰(v['號'], 色) if x not in (d['來'], d['去'])):
            if 料.卡.get(x, {}).get('位'):
                try:
                    筆.用到('地方、時候', *料.名(x))
                except 不會:
                    pass
        for m in 料.修.get(v['號'], []):
            筆.用到('動作', int(m['位']), int(m['位']) + len(m['修']))
    return 筆.行們

def 兩頭(行們: list, 動號: str) -> tuple | None:
    受 = {d['誰'] for d in 語.取欄(行們, '角') if d['號'] == 動號 and d['角色'] in ('受', '主')}
    多少 = [d for d in 語.取欄(行們, '數') if d['跟'] in 受 and (d['值'] in 沒說死 or '/' in d['值'])]
    換 = [語.改(x, 值='5') if 語.種類(x) == '數' and 語.取欄([x], '數')[0] in 多少 else x for x in 行們 if not (語.種類(x) == '字' and (d := 語.取欄([x], '字')[0])['位'] and any((d['位'] == n['位'] for n in 多少)))]
    return next(((d['來'], d['去']) for d in 語.取欄(讀(換), '進出') if d['動號'] == 動號 and d['情形'] == '發生'), None)

def 弄走(行們: list, 號: str) -> list:
    取 = lambda 種: 語.取欄(行們, 種)
    原 = next((d['原形'] for d in 取('動') if d['號'] == 號), '')
    return [m for m in 取('修') if m['號'] == 號 and 原 in 字['弄走'].get(m['修'], ())] if any((d['號'] == 號 and d['角色'] == '受' and (d['誰'] != '空') for d in 取('角'))) else []

def 給了誰(行們: list, 號: str) -> str:
    取 = lambda 種: 語.取欄(行們, 種)
    原 = next((d['原形'] for d in 取('動') if d['號'] == 號), '')
    if 原 not in 字['受詞是收的人'] + 字['挑人不是多了人'] or (原 in 字['挑人不是多了人'] and any((d['號'] == 號 and d['修'].lower() == 'up' for d in 取('修')))):
        return ''
    們 = [d['誰'] for d in 取('角') if d['號'] == 號 and d['角色'] in ('受', '到') and (d['誰'] != '空')]
    是 = {(d['號'], d['型別']) for 種 in ('詞', '候') for d in 取(種)}
    if 原 in 字['挑人不是多了人'] and any((d['號'] in 們 and d['型別'] in ('食物', '植物') for d in 取('詞'))):
        return ''
    活 = {(x, 型) for x in 們 for 型 in (('人', '動物') if 原 in 字['受詞是收的人'] else ('人',))}
    return 們[0] if len(們) == 1 and 活 & 是 else ''

def 買進來的(進出們: dict, 叫什麼) -> dict:
    沒說誰 = lambda d: (d['來'], d['去']) == ('沒寫', '外')
    賣的 = {叫什麼(k, d['物']) for k, 們 in 進出們.items() for d in 們 if d['動'] == 'sell' and 沒說誰(d)}
    return {k: [{**d, '來': '外', '去': '沒寫'} if d['動'] == 'buy' and 沒說誰(d) and (叫什麼(k, d['物']) in 賣的) else d for d in 們] for k, 們 in 進出們.items()}

def 放在別處(行們: list, 號: str) -> str:
    取 = lambda 種: 語.取欄(行們, 種)
    角 = {色: [d['誰'] for d in 取('角') if d['號'] == 號 and d['角色'] == 色] for 色 in ('主', '受', '到', '處')}
    型 = {d['號']: d['型別'] for 種 in ('詞', '代') for d in 取(種) if '型別' in d}
    if 角['到'] or not 角['受'] or (not 角['主']) or (型.get(角['受'][0]) in ('地方', '人')) or (not any((d['號'] == 號 and d['原形'] in 字['放在別處'] for d in 取('動')))):
        return ''
    return next((x for x in 角['處'] if 型.get(x) not in ('', '時間', None)), '')

class 句料(查行):

    def __init__(self, 行們):
        super().__init__(行們)
        self.場合過: set = set()
        self.同一趟: set = set()
        self.編 = {號: d for 號, 組 in self.數.items() for d in 組 if d['怎麼跟'] == '編號'}
        self.有面額 = {號 for 號, 組 in self.數.items() if self.卡.get(號, {}).get('原形') in 鈔票() and any((d['怎麼跟'] == '修' for d in 組))} | {*一張多少(行們)}
        self.數 = {號: [d for d in 組 if d['怎麼跟'] != '編號' and (not (d['怎麼跟'] == '修' and self.卡.get(號, {}).get('原形') in 鈔票()))] for 號, 組 in self.數.items()}

    def 名(self, 號, 誰的=False) -> tuple:
        起, 迄 = self.全名(號, 誰的, 不算=字['墊'])
        return (起, max(迄, int(self.編[號]['位']) + len(self.編[號]['原字'])) if 號 in self.編 else 迄)

    def 歸別人(self, 號) -> bool:
        價 = [int(n['位']) for x in self.誰(號, '價') for n in self.數.get(x, []) if n['位']]
        們 = [r for x in (號, *self.誰(號, '受')) for r in self.角.get(x, []) if r['角色'] in 歸別人的角]
        if 價:
            們 = [r for r in 們 if not (r['角色'] == '每' and (r['誰'].startswith('字') or (self.型別(r['誰']) not in ('時間', '人', '一群人') and any((r['誰'] in self.誰(m, '每') for m in self.誰(號, '價'))))) and (self.起迄(r['誰'])[0] > max(價)))]
        掛了 = {r['誰'] for 組 in self.角.values() for r in 組 if r['角色'] in 歸別人的角}
        每 = lambda x: any((n['值'] in ('each', 'every') for n in self.數.get(x, [])))
        起 = next((int(v['位'] or 0) for v in self.動們 if v['號'] == 號))
        每次 = any((每(x) for x in self.誰(號, '處'))) or any((每(x) and self.型別(x) == '時間' and (self.起迄(x)[0] > 起) for x in self.數))
        說了 = {n['位'] for 組 in self.數.values() for n in 組 if n['跟']}
        每的 = {r['依據'].lower() for 組 in self.角.values() for r in 組 if r['角色'] == '每'}
        代替 = {int(d['位']) + 7 for d in self.全部('字') if d['原字'].lower() == 'rather'}
        指回 = any((r['角色'] == '每' and len((據 := r['依據'].lower().split())) == 2 and (據[1] in 用處的字('每一個')) and (r['誰'] in self.誰(號, '受')) for 組 in self.角.values() for r in 組))
        return bool(們) or 每次 or any((d['原字'].lower() in 在比 and d['號'] not in 掛了 and (int(d['位']) not in 代替) and (not (指回 and d['原字'].lower() == 'each')) and (d['位'] not in 說了) and (not (d['原字'].lower() == 'per' and 'per' in 每的)) for d in self.全部('字')))

    def 搬(self, v):
        號 = v['號']
        兩頭 = [self.誰(號, '從'), self.誰(號, '到')]
        if not 兩頭[0] and (not self.誰(號, '受')) and any((self.是人(x) for x in 兩頭[1])):
            兩頭[0] = [y for x in self.誰(號, '主') for y in self.誰(x, '屬') if self.是人(y)]
        if not 兩頭[0] and v['原形'] == 'move' and self.誰(號, '受') and (len(兩頭[1]) == 1) and (self.型別(兩頭[1][0]) in ('地方', '容器')) and any((d['怎麼'] == '另外' for d in self.全部('提到', 號=兩頭[1][0]))):
            兩頭[0] = ['沒寫']
        if 兩頭[0] and (not 兩頭[1]) and (self.類.get(號) == '移動') and {v['原形'], *(m['修'] for m in self.修.get(號, []))} & {*字['往這裡來']}:
            兩頭[1] = ['沒寫']
        if any((們 != ['沒寫'] and (len(們) != 1 or (self.型別(們[0]) in 不是地方的 and (not (self.型別(們[0]) == '不明' and any((n['怎麼跟'] == '編號' and n['跟'] == 們[0] for n in 語.取欄(self.行們, '數'))))) or (not self.型別(們[0]) and (not self.是人(們[0])))) or any((n['值'] != '1' for n in self.數.get(們[0], [])))) for 們 in 兩頭)) or 兩頭[0] == 兩頭[1]:
            return None
        受 = self.誰(號, '受')
        物們 = 受 if 受 and (v['原形'] == 'move' or (self.誰(號, '主') == ['空'] and self.誰(號, '從') and self.誰(號, '到')) or 'transport' in self.據.get(號, '')) else [] if 受 else [x for x in self.誰(號, '主') if x != '空']
        有數 = [n for x in 物們 for n in self.數.get(x, []) if n['怎麼跟'] in ('幾個', '其中') and (n['值'] not in 沒說死 or (n['值'] in ('some', 'several') and n['怎麼跟'] == '幾個'))]
        return (物們[0], *兩頭[0], *兩頭[1]) if len(物們) == len(有數) == 1 and (self.型別(物們[0]) not in ('時間', '度量', '錢') or (self.型別(物們[0]) == '度量' and self.誰(物們[0], '內')) or (self.型別(物們[0]) == '錢' and v['原形'] == 'move' and (not any((self.型別(x[0]) in ('人', '一群人', '動物', '時間', '錢', '度量') for x in 兩頭))))) else None

    def 放著(self, 號) -> bool:
        if self.類.get(號) in ('移動', '做', '不明') and any((self.數.get(x) for x in self.誰(號, '受'))) and any((r['角色'] == '從' and r['依據'].lower() in ('of', 'out of', 'off') and (self.型別(r['誰']) in 裝得下 or (self.型別(r['誰']) == '東西' and self.類.get(號) == '移動')) or (r['角色'] == '從' and r['依據'].lower() == 'from' and (self.型別(r['誰']) == '容器') and (self.類.get(號) == '移動')) for r in self.角.get(號, []))):
            return True
        return self.類.get(號) == '放' and any((r['角色'] == '處' and r['依據'] == '語序' or (r['角色'] in ('從', '到') and self.型別(r['誰']) in 裝得下) for r in self.角.get(號, [])))

    def 付找(self, v) -> str:
        號, 錢的 = (v['號'], lambda x: (self.型別(x) == '錢' or x in self.有面額) and len(self.數.get(x, [])) == 1 and (self.數[x][0]['怎麼跟'] == '幾個'))
        主, 受, 帶, 到 = (self.誰(號, 色) for 色 in ('主', '受', '帶', '到'))
        找回 = lambda x: self.卡.get(x, {}).get('原形') in 用處的字('找回的錢')
        if v['原形'] in 用處的字('把多的錢還回去') and v['情形'] not in ('不能', '沒做') and (len((拿錢 := (到 if self.類.get(號) in 失的類 else 主))) == 1) and (拿錢[0] != '空') and (len((錢 := [x for x in 受 if 錢的(x)])) == 1):
            數 = self.數[錢[0]][0]
            return 語.行('找錢', 拿錢[0], 錢[0], '', 數['值'], 號, f"{數['原字']}@{數['位']}", '移轉') if 數['值'] == 'x' or re.fullmatch('\\d+(\\.\\d+)?(/\\d+)?', 數['值']) else ''
        if v['原形'] in 用處的字('把多的錢還回去') and 主 and (主[0] != '空') and 是收錢的(self.字(主[0])) and (not 到) and (len((錢 := [x for x in 受 if 錢的(x)])) == 1) and re.fullmatch('x|\\d+(\\.\\d+)?', self.數[錢[0]][0]['值']):
            數 = self.數[錢[0]][0]
            return 語.行('找錢', '', 錢[0], '', 數['值'], 號, f"{數['原字']}@{數['位']}", '移轉')
        if v['情形'] not in ('發生', '沒說') or len(主) != 1 or 主[0] == '空':
            return ''
        if len((錢 := [x for x in 受 if 錢的(x)])) == 1 and v['原形'] in 用處的字('拿錢出來') and any((w['位'] and int(w['位']) > int(v['位']) and (self.類.get(w['號']) == '用錢換進來' or w['原形'] in 用處的字('付帳')) and (self.誰(w['號'], '主') == 主) for w in self.動們)):
            格 = ('付', self.數[錢[0]][0])
        elif len(錢) == 1 and 錢[0] in self.有面額 and (v['原形'] in 用處的字('拿出去付')):
            格 = ('付', self.數[錢[0]][0])
        elif (錢 := ([x for x in 帶 if 錢的(x)] if v['原形'] == 'pay' else [x for x in 受 if 錢的(x)] if len(到) == 1 and 是收錢的(self.字(到[0])) and (self.類.get(號) in 失的類) else [])):
            格 = ('付', self.數[錢[0]][0])
        elif self.類.get(號) in ('拿到', '有') and (錢 := [x for x in 受 if len(self.數.get(x, [])) == 1 and (找回(x) or (錢的(x) and any((找回(y) for y in self.誰(號, '處')))))]):
            格 = ('找', self.數[錢[0]][0])
        else:
            return ''
        if len(錢) != 1 or not (格[1]['值'] == 'x' or re.fullmatch('\\d+(\\.\\d+)?(/\\d+)?', 格[1]['值'])):
            return ''
        return 語.行('找錢', 主[0], 錢[0], *((格[1]['值'], '') if 格[0] == '付' else ('', 格[1]['值'])), 號, f"{格[1]['原字']}@{格[1]['位']}", '移轉')

    def 自己走(self, v):
        import 文法部件
        主, 受 = (self.誰(v['號'], '主'), self.誰(v['號'], '受'))
        if not v['原字'].isascii():
            return self._中文走(v, 主)
        小 = [m['修'].lower() for m in self.修.get(v['號'], [])] or [d['原字'].lower() for d in self.動們 if v['原形'] in ('go', 'get') and int(d['位']) == int(v['位']) + len(v['原字']) + 1]
        片, 走 = 文法部件.自己走(v['原字'], 小, self.類.get(v['號'], ''), self.卡.get(主[0], {}).get('原形', '') if 主 else '')
        if 走 and (後 := next((d['號'] for d in self.動們 if d['原字'].lower() in 小 and int(d['位']) == int(v['位']) + len(v['原字']) + 1), '')):
            self.同一趟.add(後)
        if not 走 and (v['原形'] in 字['走去'] or __import__('基本.片語', fromlist=['說的是']).說的是(self.行們, v['號']) == '去某地') and any((self.型別(x) in 裝得下 and self.型別(x) != '車' for x in self.誰(v['號'], '到'))) and 主 and self.數.get(主[0]) and (self.型別(主[0]) in ('人', '動物')):
            走 = '去那裡'
        if not 走 and self.類.get(v['號']) == '移動' and 主 and (self.型別(主[0]) in ('人', '動物', '車') or any((r['角色'] == '到' and r['依據'].lower() in ('into', 'onto') and (self.型別(r['誰']) == '容器') for r in self.角.get(v['號'], [])))) and self.數.get(主[0]) and (not 受):
            依 = {r['依據'].lower() for r in self.角.get(v['號'], []) if r['角色'] in ('到', '從') and self.型別(r['誰']) not in ('人', '時間', '度量')}
            走 = '去那裡' if 依 & {'into', 'onto'} and (not 依 & {'of', 'off', 'from'}) else '離開' if 依 and 依 <= {'of', 'out of', 'off'} else ''
        if not 走 and 主 and (not 受) and (self.類.get(v['號']) == '做') and {'off', 'away'} & {*小} and (v['原形'] not in 字['off不是離開']) and self.數.get(主[0]):
            片, 走 = (f"{v['原形']} {next((x for x in 小 if x in ('off', 'away')))}", '離開')
        貼著的 = {x for x in 受 if {'off'} & {*小} and (not self.數.get(x))}
        if not 走 and 主 and (v['原形'] in 字['自己掉下來']) and self.數.get(主[0]) and (not {*受} - 貼著的) and (not self.誰(v['號'], '到')) and (v['情形'] in ('發生', '沒說')) and (貼著的 or any((r['角色'] == '從' and r['依據'].lower() in ('of', 'out of', 'off', 'from') and (self.型別(r['誰']) not in ('時間', '度量', '錢')) and (not self.數.get(r['誰'])) for r in self.角.get(v['號'], [])))):
            片, 走, 受 = (f"{v['原形']} off", '離開', [])
            if any((n['怎麼跟'] == '其中' for n in self.數[主[0]])):
                self.角[v['號']] = [r for r in self.角[v['號']] if r['角色'] != '從']
        if not 走 or len(主) != 1 or 主[0] == '空' or (self.型別(主[0]) in ('時間', '度量', '錢', '地方')) or (not (self._一個人(主[0]) and (v['原形'] == 'get' or v['原形'] in 字['上下車'] or (not self.字(主[0])[:1].isupper())) or any((n['怎麼跟'] in ('幾個', '其中', '省略') for n in self.數.get(主[0], []))))):
            return None
        if self._只是一個(主[0]) and any((r['角色'] == '時' and r['依據'] == 'at' and self.數.get(r['誰']) for r in self.角.get(v['號'], []))):
            return None
        if 受 and (走 == '離開' or len(受) > 1 or (self.數.get(受[0]) and (not self._只是一個(受[0]))) or (self.型別(受[0]) not in ('一群人', '地方', '車', '容器', '不明'))):
            return None
        return (' '.join([v['原形'], *片.split(' ')[1:]]), '自己失' if 走 == '離開' else '自己得')

    def _中文走(self, v, 主):
        if self.類.get(v['號']) != '移動' or len(主) != 1 or (self.型別(主[0]) not in ('人', '車', '動物') and (not self.卡.get(主[0], {}).get('線索', '').startswith('量詞'))) or (not any((n['怎麼跟'] == '幾個' for n in self.數.get(主[0], [])))):
            return None
        從, 到 = ([x for x in self.誰(v['號'], 色) if self.型別(x) in {*裝得下, '一群人'}] for 色 in ('從', '到'))
        詞們 = {v['原形'], *(m['修'] for m in self.修.get(v['號'], []))}
        往 = '自己失' if 從 or (not 到 and 詞們 & {*字['走掉']}) else '自己得' if 到 or 詞們 & {*字['走來']} else None
        return 往 and (v['原形'], 往)

    def 走一趟(self) -> None:
        鏈: list = []
        for v in [*self.動們, None]:
            接 = v and (not v['原字'].isascii()) and (self.類.get(v['號']) == '移動') and self.誰(v['號'], '主')
            if 接 and (not 鏈 or (self.誰(鏈[-1]['號'], '主') == 接 and any((r['角色'] == '主' and r['依據'] == '接著做的' for r in self.角.get(v['號'], []))))):
                鏈.append(v)
                continue
            有地 = [x for x in 鏈 if self.誰(x['號'], '從') or self.誰(x['號'], '到')]
            if len(鏈) > 1 and 有地:
                末 = 有地[-1]
                self.角[末['號']] = [*self.角[末['號']], *({**r, '號': 末['號']} for x in 有地[:-1] for r in self.角.get(x['號'], []) if r['角色'] == '從')]
                self.同一趟 |= {x['號'] for x in 鏈} - {末['號']}
            鏈 = [v] if 接 else []

    def _一個人(self, 號) -> bool:
        d = self.卡.get(號, {})
        return self.型別(號) in ('人', '動物') and d.get('單複') == '單' and (not self.數.get(號)) and (d['原字'][:1].isupper() or any((m['修'].lower() == 'another' for m in self.修.get(號, []))))

    def 場合(self, v) -> dict:
        from 概念 import 場合動詞
        號 = v['號']
        條 = 場合動詞.看(self.行們, v)
        if 條 and 號 not in self.場合過:
            self.場合過.add(號)
            換 = {條.get('付的') or 條.get('收的'): '主', 條.get('角'): '受'}
            if '主' in 換.values() and None not in 換:
                self.角[號] = [r for r in self.角[號] if not (r['角色'] == '主' and r['誰'] == '空')]
            self.角[號] = [{**r, '角色': 換[r['角色']], '依據': '場合'} if r['角色'] in 換 else r for r in self.角[號]]
        return 條

    def 得失(self, v):
        if self.搬(v):
            return (v['原形'], '搬')
        if (條 := self.場合(v)):
            return None if 條['向'] == '不是' else (v['原形'], 條['向'])
        if (走 := self.自己走(v)):
            return 走
        if v['原形'] == 'get' and self.類.get(v['號']) == '移動' and any((r['角色'] == '處' and r['依據'] == 'on' and (self.型別(r['誰']) == '車') for r in self.角.get(v['號'], []))):
            return 動詞表()['get on']
        if v['原形'] in 字['欠著']:
            return (v['原形'], '失')
        if v['原形'] in 字['不是進出'] or (v['原形'] == 'take' and (not self.誰(v['號'], '從')) and ([self.字(x).lower() for x in self.誰(v['號'], '主') if x != '空'] == ['it'])):
            return None
        if any((f"{v['原形']} {m['修']}" in 字['不是進出'] for m in self.修.get(v['號'], []))):
            return None
        受 = [x for x in self.誰(v['號'], '受') if x != '空']
        if 弄走(self.行們, v['號']):
            return (v['原形'], '弄走')
        if not self.誰(v['號'], '到') and any((v['原形'] in 字['送進來'].get(m['修'].lower(), ()) for m in self.修.get(v['號'], []))):
            return (v['原形'], '多了')
        if v['原形'] in 字['新的才是進來'] and 受 and (not self.誰(v['號'], '從')):
            if self.誰(v['號'], '到'):
                return (v['原形'], '失')
            if any((x != '空' and self.型別(x) == '車' for x in self.誰(v['號'], '主'))):
                return (v['原形'], '多了')
        if v['原形'] in 字['收進來'] and self.誰(v['號'], '主') == ['空'] and (not self.誰(v['號'], '到')) and (not self.誰(v['號'], '從')):
            return (v['原形'], '多了')
        if v['原形'] in 字['新的才是進來'] and self.誰(v['號'], '主') == ['空'] and (not self.誰(v['號'], '到')) and (not self.誰(v['號'], '從')) and any((m['修'].lower() in ('new', 'additional') for x in 受 for m in self.修.get(x, []))):
            return (v['原形'], '多了')
        if v['原字'].isascii() and ((類 := self.類.get(v['號'])) == '做出' or v['原形'] in 字['拿原來的去做'] or 類 == '做') and (變成 := [r for r in self.角.get(v['號'], []) if r['依據'].lower() in (('into', 'onto', 'on') if 類 != '做' or v['原形'] in 字['拿原來的去做'] else ('onto',)) and self.型別(r['誰']) != '時間']):
            if any((r['依據'].lower() == 'on' for r in 變成)):
                return None
            return (v['原形'], '失')
        if v['原形'] == 'hatch':
            return None
        if v['原形'] in 字['拿原來的去做'] and v['原形'] != 'cook':
            return None
        import 文法部件
        if any((文法部件.只是煮熟(v['原形'], self.卡.get(x, {}).get('原形', '')) for x in 受)):
            return None
        for 原 in (*(f"{v['原形']} {m['修']}" for m in self.修.get(v['號'], [])), v['原形']):
            if 原 in 動詞表():
                return 動詞表()[原]
        if self.放著(v['號']) or (self.類.get(v['號']) == '放' and self._倒掉(v)):
            return (v['原形'], '失')
        if self.類.get(v['號']) == '做出' and (not v['原字'].isascii() or (v['原形'] not in 字['拿原來的去做'] and self.誰(v['號'], '主'))) and (not self.全部('連', 號=v['號'], 怎麼連='形容')):
            return (v['原形'], '得')
        據 = self.據.get(v['號'], '')
        偏 = '詞網 ' in 據 and '.v.01' not in 據 and any((r['寫的'] == '借主語' for r in self.角.get(v['號'], [])))
        偏 = 偏 or (據 == '句子寫了給誰' and 基本義(v['原形']) == 'verb.motion' and (not any((self.是人(x) for x in self.誰(v['號'], '到')))))
        偏 = 偏 or (據 == '句子寫了給誰' and any((self.是人(x) for x in self.誰(v['號'], '受'))))
        return (v['原形'], 類的向[self.類[v['號']]]) if self.類.get(v['號']) in 類的向 and (not 偏) else None

    def _倒掉(self, v) -> bool:
        受 = self.誰(v['號'], '受')
        return bool(受) and any((x != '空' for x in self.誰(v['號'], '主'))) and all((self.型別(x) == '度量' for x in 受)) and (not self.誰(v['號'], '到')) and any((m['修'] in 字['拿出來'] for m in self.修.get(v['號'], [])))

    def _只是一個(self, 號) -> bool:
        們 = self.數.get(號, [])
        return bool(們) and all((n['原字'].lower() in ('a', 'an') for n in 們))

    def _礙事(self, 號) -> bool:
        if self.型別(號) in ('地方', '時間'):
            return bool(self.數.get(號)) and (not self._只是一個(號))
        return not 號.startswith('字') or bool(self.數.get(號)) or self.字(號).lower() in 字['沒讀到就不能算']

    def 這件能不能讀(self, v):
        補得了 = len(self.動們) == 1 and len(self.省略的數()) == 1
        if (疑 := [d for d in self.全部('疑') if d['號'] == v['號'] and (not (補得了 and d['為什麼'].endswith(可以少)))]):
            raise 不會('疑：' + 疑[0]['為什麼'])
        if self.類.get(v['號']) in ('拿到', '放') and any((m['修'] in 字['拿出來'] and f"{v['原形']} {m['修']}" not in 字['整個是借走'] for m in self.修.get(v['號'], []))) and (not self.誰(v['號'], '從')) and (not any((d['怎麼'] == '另外' for x in self.誰(v['號'], '受') for d in self.全部('提到', 號=x)))) and (self.類[v['號']] == '放' and (not self._倒掉(v)) or (self.類[v['號']] == '拿到' and (not self.誰(v['號'], '到')))):
            raise 不會(v['原字'] + '，從哪裡拿的沒說')
        if (看 := next((r['號'] for x in self.誰(v['號'], '到') for r in self.全部('角', 誰=x) if r['依據'] == '給誰做' and self.類.get(r['號']) == '做'), None)):
            raise 不會('給人' + next((d['原字'] for d in self.動們 if d['號'] == 看)))
        發生 = v['情形'] == '發生'
        想的 = 發生 and next((d for r in self.角.get(v['號'], []) if r['寫的'] == '借主語' for d in self.動們 if r['依據'] == f"跟 {d['原字']} 同一個"), None)
        if 想的 and v['原字'].lower().endswith('ing') and (not 想的['原字'].lower().endswith('ing')) and (基本義(想的['原形']) in 只是想的說的):
            raise 不會(想的['原字'] + ' ' + v['原字'])
        以為 = 發生 and next((d for d in self.動們 if d['原形'] in 字['不一定是真的'] and int(d['位'] or 0) < int(v['位'] or 0) and (not self.誰(d['號'], '受'))), None)
        if 以為:
            raise 不會(以為['原字'] + ' ' + v['原字'])
        帶們 = [x for x in self.誰(v['號'], '帶') if any((n['怎麼跟'] == '幾個' for n in self.數.get(x, [])))]
        if len(帶們) > 1:
            raise 不會('、'.join((self.字(x) for x in 帶們)))
        if v['原形'] in ('take', 'bring') and any((self.型別(x) == '錢' for x in self.誰(v['號'], '受'))) and self.誰(v['號'], '到') and all((self.型別(x) == '地方' for x in self.誰(v['號'], '到'))):
            raise 不歸我
        if v['原形'] in 字['放進去'] and (not self.誰(v['號'], '到')) and any((self.型別(d['號']) == '地方' for d in self.全部('沒讀'))):
            raise 不會(v['原字'])

    def 拿出來再送(self, 件們) -> list:
        丟 = set()
        for (甲, _, _), (乙, _, 向) in zip(件們, 件們[1:]):
            接 = {r['誰'] for r in self.角.get(乙['號'], []) if r['角色'] == '受' and r['依據'] == '接著做的'}
            從 = [r for r in self.角.get(甲['號'], []) if r['角色'] == '從']
            出來 = 從 or any((m['修'] in 字['拿出來'] for m in self.修.get(甲['號'], [])))
            if 向 in ('失', '搬') and 接 and (接 == set(self.誰(甲['號'], '受'))) and (self.類.get(甲['號']) == '拿到') and 出來 and (self.誰(甲['號'], '主') == self.誰(乙['號'], '主')) and (self.誰(乙['號'], '到') or self.誰(乙['號'], '處')) and (not self.誰(甲['號'], '到')) and (甲['情形'] in ('發生', '沒說')) and (not self.誰(乙['號'], '從')):
                丟.add(甲['號'])
                self.角[乙['號']] = [*self.角[乙['號']], *({**r, '號': 乙['號']} for r in 從)]
        return [x for x in 件們 if x[0]['號'] not in 丟]

    def 先看能不能讀(self, 件們):
        import 基本
        補得了 = len(self.動們) == 1 and len(self.省略的數()) == 1
        沒讀 = {d['號']: 1 for d in self.全部('沒讀')}
        if (礙 := [x for x in 沒讀 if x not in self.同一趟 and self._礙事(x)]):
            raise 不會('、'.join((self.字(x) for x in 礙)))
        動們 = {v['號'] for v in self.動們}
        if (疑 := [d for d in self.全部('疑') if d['號'] not in {*沒讀, *動們} and (not self._只是一個(d['號'])) and (not (補得了 and d['為什麼'].endswith(可以少)))]):
            raise 不會('疑：' + 疑[0]['為什麼'])
        if (各 := (self.有字 & 一起還是各自)):
            raise 不會('、'.join(各))
        受們 = [x for v, _, _ in 件們 if v['原形'] not in 字['欠著'] for x in self.誰(v['號'], '受')]
        if (重 := next((x for x in 受們 if 受們.count(x) > 1), None)):
            raise 不會(self.字(重) + ' 做了兩件事')
        if (撞 := 基本.衝突(self.行們)):
            raise 不會('、'.join((self.字(d['誰']) for d in 語.取欄(撞, '角'))))

def _人(料, 號, 是主=False) -> str:
    if not 料.是代(號) and (not 是主) and any((n['值'] != '1' for n in 料.數.get(號, []))):
        raise 不會(料.字(號))
    料.是代(號) or 料.名(號, 誰的=True)
    return 號

def 頭是(原, 字頭) -> bool:
    return 原.split()[0] == 字頭

def _寫(記, 料, v, 原, 向) -> None:
    號 = v['號']
    角 = {色: 料.誰(號, 色) for 色 in 看得懂的角}
    省主 = any((r['角色'] == '主' and r['誰'] == '空' and (r['寫的'] == '主動') for r in 料.角[號]))
    被 = '空' in 角['主'] and (not 省主)
    if 向 == '搬':
        物, 甲, 乙 = 料.搬(v)
        值, 數 = _多少(料, 物)
        return 記.寫(甲 if 甲 == '沒寫' else _人(料, 甲), 乙 if 乙 == '沒寫' else _人(料, 乙), 物, 值, 原, v, 數)
    主, 到, 從 = ([x for x in 角[色] if x != '空' and 料.字(x).lower() != 'more'] for 色 in ('主', '到', '從'))
    if 主 and 料.字(主[0]).lower() in ('who', 'that'):
        主 = [x for d in 料.動們 if d['原形'] == 'be' and any((料.是代(y) for y in 料.誰(d['號'], '主'))) for x in 料.誰(d['號'], '樣') if x in 料.卡]
        if len(主) != 1:
            raise 不會('who')
    if (自己 := (向 in ('自己失', '自己得'))):
        車 = [x for x in 角['處'] if 料.型別(x) == '車'][:1]
        去處 = [x for x in 到 if 料.型別(x) in {*裝得下, '一群人'}][:1] if not v['原字'].isascii() else []
        住處 = [x for x in 料.誰(主[0], '處') if 料.型別(x) not in ('人', '一群人', '動物', '時間', '度量', '錢', '數', '')][:1] if 主 else []
        角['受'], 主, 到, 從 = (主, [], (角['受'] or 到 or 車 or [r['誰'] for r in 料.角.get(號, []) if v['原形'] in 字['到達'] and r['角色'] == '處' and (r['依據'] in ('at', 'in', 'on')) and (料.字(r['誰']).lower() not in 用處的字('寄來的管道')) and (料.型別(r['誰']) not in ('', '時間', '數')) and (料.起迄(r['誰'])[0] > int(v['位']))])[:1] if 向 == '自己得' else 去處, 從 or 車 or 住處 if 向 == '自己失' else [])
        向 = '失' if 向 == '自己失' else '得' if 到 else '多了'
    elif 原 in 字['上下車'] and 頭是(原, 'get') and (not 角['受']) and 主:
        車 = [x for x in 角['處'] if 料.型別(x) == '車'][:1]
        角['受'], 主, 到, 從 = (主, [], 車 if 向 == '得' else [], 車 if 向 == '失' else [])
        if 向 == '得' and (not 車):
            向 = '多了'
    if any((r['寫的'] == '關係子句' and r['角色'] != '主' for r in 料.角.get(號, []))) or any((isinstance(x, str) and 料.全部('連', 號=號, 怎麼連='形容', 對誰=x) for x in 角['受'])):
        raise 不會(v['原字'] + ' 那句是在形容東西')
    if any((料.是人(x) for x in 角['受'])) and 到 and (not 料.是人(到[0])) and (料.型別(到[0]) not in ('一群人', '地方', '車')):
        raise 不會(料.字(到[0]) + ' 收到人')
    if not 到 and 頭是(原, 'give') and any((isinstance(x, str) and 料.是代(x) and 料.是人(x) for x in 角['受'])):
        raise 不會('給人')
    if not 到 and any((r['角色'] == '受' and r['依據'] == '被動後面的東西' for r in 料.角.get(號, []))):
        raise 不會('給誰')
    for 連 in [d for x in 角['受'] if isinstance(x, str) for d in 料.全部('連', 怎麼連='形容', 對誰=x)]:
        動二 = next((d for d in 料.動們 if d['號'] == 連['號']))
        for 色, 們 in (('從', 從), ('到', 到)):
            if (誰 := [x for x in 料.誰(連['號'], 色) if 料.是人(x)]) and (not 們):
                if 料.得失(動二) or 料.類.get(連['號']) in ('移動', '不明'):
                    raise 不會(料.字(誰[0]))
                們 += 誰[:1]
    if 原 in 字['受詞是收的人'] and (not 到) and [x for x in 角['受'] if 料.是代(x)]:
        raise 不會(v['原字'])
    if 給了誰(料.行們, 號):
        raise 不歸我
    if not 角['受']:
        角['受'] = [n for n in 料.省略的數() if n['位'] and int(n['位']) > int(v['位']) or 被][:1] if len(料.動們) == 1 else []
    if any((n['值'] in ('each', 'every') for x in 料.誰(號, '為') for n in 料.數.get(x, []))):
        raise 不歸我
    if 料.歸別人(號) or not 角['受'] or (被 and 原 == 'leave'):
        raise 不歸我
    if len(角['受']) == 1 and isinstance(角['受'][0], str) and (料.字(角['受'][0]).lower() == 'more'):
        角['受'] = 料.省略的數()[:1] or 角['受']
    if any((料.型別(x) == '時間' for x in (*角['受'], *主) if isinstance(x, str))):
        raise 不歸我
    if (多 := next((x for x in (主, 到, 從) if len(x) > 1), None)):
        raise 不會('、'.join(map(料.字, 多)))
    if any(('percent' in n['原字'].lower() or '%' in n['原字'] for x in (*主, *到) for n in 料.數.get(x, []))):
        raise 不會('percent')
    if any((料.字(x).lower() in 字['每個人'] for x in (*主, *到, *從))) or any((n['值'] in ('each', 'every') for x in (*主, *到, *從) for n in 料.數.get(x, []))):
        raise 不歸我
    if 主 and any((n['值'] in 沒說死 for n in 料.數.get(主[0], []))) or any((m['修'] in 沒說死 for m in 料.修.get(號, []))):
        raise 不會(料.字(主[0]) if 主 else 原)
    if 到 and any((r['角色'] == '到' and r['依據'] == 'for' and (r['誰'] == 到[0]) for r in 料.角[號])) and (not (料.是人(到[0]) and 料.卡[到[0]].get('單複', '單') == '單')):
        到 = []
    if any((r['角色'] == '到' and r['依據'] == 'for' for r in 料.角[號])) and 到 and (not (料.類.get(號) in ('用錢換進來', '做出') and 主 and (主 != 到))):
        raise 不會('for ' + 料.字(到[0]))
    if (壞 := next((x for x in 角['處'] if any((n['值'] not in ('1', 'some', 'several') for n in 料.數.get(x, [])))), None)):
        raise 不會(料.字(壞))
    受 = sorted(角['受'], key=lambda x: int(x['位']) if isinstance(x, dict) else 料.起迄(x)[0])
    if any((m['修'] in ('fewer', 'less') for x in 受 if isinstance(x, str) and (not any((n['原字'] == 'x' for n in 料.數.get(x, [])))) for m in 料.修.get(x, []))):
        raise 不歸我
    if len(受) > 1 and (或 := [(x, y) for x in 受 if isinstance(x, str) for y in 料.誰(x, '或') if y in 受]):
        同 = all(([n['值'] for n in 料.數.get(x, [])] == [n['值'] for n in 料.數.get(y, [])] and 料.卡[x]['原形'] == 料.卡[y]['原形'] for x, y in 或))
        if not 同:
            raise 不會('or')
        受 = [x for x in 受 if x not in {y for _, y in 或}]
    if 原 == 'drop' and any((料.字(x).lower() in 字['掉在旁邊'] for x in 角['處'])):
        raise 不會(原)
    if 料.類.get(號) == '做出' and any((isinstance(x, str) and 料.是代(x) and (料.字(x).lower() == 'it') for x in 受)):
        raise 不歸我
    if any((料.字(x).lower().endswith(('self', 'selves')) or 料.卡.get(x, {}).get('原形') == 'percent' for x in 受 if isinstance(x, str))):
        raise 不歸我
    頭 = 原.split()[0]
    if v['原字'].lower() == 'leaving' or (原 == 'leave' and isinstance(受[0], dict)) or any((n['值'] == 'number' for x in 受 if isinstance(x, str) for n in 料.數.get(x, []))):
        raise 不歸我
    if 原 == 'leave' and 主 and isinstance(受[0], str) and (not 料.數.get(受[0])):
        if not 料.數.get(主[0]):
            raise 不歸我
        受, 主, 從 = (主, [], 受[:1])
    if 向 == '看介詞':
        表 = 字['看介詞'][頭]
        向 = 從 and 表.get('from') or (到 and 表.get('to')) or 表.get('') or ('得' if 主 and 原 == 'take' else None)
        if 頭 == 'plant' and isinstance(受[0], str) and (詞形.幹(料.字(受[0]).lower()) in ('seed', 'bulb', 'seedling')):
            向 = '失'
    if 料.類.get(號) == '用錢換進來' and isinstance(受[0], str) and (料.型別(受[0]) == '錢'):
        原, 頭, 向 = ('spend', 'spend', '失')
    if 向 == '弄走':
        主, 向 = ([], '失')
    if 被 and (not 到) and (not 從) and (頭 in 字['看不出進出的被動']) and any((m['修'] in ('out', 'away', 'off') for m in 料.修.get(號, []))):
        主, 向 = ([], '失')
    elif not 向 or (被 and (not 到) and (not 從) and (向 != '多了') and (頭 in 字['看不出進出的被動']) and (原 not in 字['還'])):
        raise 不會(原)
    if 被 and 原 == 'pick up' and (not 到) and (not 從) and isinstance(受[0], str) and 料.是人(受[0]):
        if 料.卡.get(受[0], {}).get('原形') not in 載入.表('常識/在那裡的身分.json')['搭車的人']:
            raise 不會(原)
        向 = '多了'
    if 料.類.get(號) == '做出' and any((n['怎麼跟'] == '其中' for x in 受 if isinstance(x, str) for n in 料.數.get(x, []))):
        raise 不歸我
    if 被 and 向 == '得' and (not 到) and (not 從) and (料.類.get(號) == '做出') and (not (isinstance(受[0], str) and 料.是人(受[0]))):
        向 = '多了'
    放 = (原 in 字['放進去'] or 料.放著(號)) and (not 料._倒掉(v))
    if 放 and 從 and 主 and (料.型別(從[0]) == '東西'):
        放, 向 = (False, '得')
    if 放 and (not 到) and (not 被):
        到 = [x['誰'] for x in 料.角[號] if x['角色'] == '處' and x['依據'] in 字['放進去的依據'] and (料.卡[x['誰']].get('單複') != '多' or 料.型別(x['誰']) not in ('時間', '人')) and (not 料.數.get(x['誰'])) and (not 料.誰(x['誰'], '屬'))][:1]
        角['處'] = [x for x in 角['處'] if x not in 到]
    if 放 and 到 and (料.字(到[0]).lower() in 字['誰的一整堆']) and any((料.是代(x) for x in 料.誰(到[0], '屬'))):
        到, 向 = ([], '得')
    if 放 and (not 到) and (not (從 and 料.型別(從[0]) in 裝得下)) and (向 != '得'):
        if not 被 and (原 != 'add' or not 料.誰(號, '受')):
            raise 不歸我
        if any((m['修'] in ('out', 'away', 'off') for m in 料.修.get(號, []))):
            raise 不會(原)
        if any((n['怎麼跟'] == '其中' for x in 受 if isinstance(x, str) for n in 料.數.get(x, []))):
            raise 不歸我
        向 = '多了'
    if not 從 and isinstance(受[0], str) and any((n['怎麼跟'] == '其中' for n in 料.數.get(受[0], []))) and (主人 := [x for x in 料.誰(受[0], '屬') if not 料.是代(x) or (len(主) == 1 and _不會是他(料, x, 主[0]))]):
        if 原 in 字['自己找到的'] and 料.是代(主人[0]):
            raise 不會(原)
        if len({tuple(料.誰(x, '屬')) for x in 受 if isinstance(x, str)}) > 1:
            raise 不會(原)
        從, 主 = (主人, [] if 向 == '失' else 主)
    他的 = [x for x in 料.誰(受[0], '屬') if 料.是代(x)] if not 從 and 向 == '得' and (料.類.get(號) == '拿到') and isinstance(受[0], str) and 料.數.get(受[0]) else []
    if len(他的) == 1 and len(主) == 1 and (not 料.是代(主[0])) and (not any((m['修'] == 'back' for m in 料.修.get(號, [])))):
        從 = 他的
    還 = 原 in 字['還'] or any((m['修'] == 'back' for m in 料.修.get(號, [])))
    其中 = isinstance(受[0], str) and (料.是代(受[0]) and (not (料.類.get(號) in ('用錢換進來', '做出') and 料.卡.get(受[0], {}).get('線索', '').startswith('量詞'))) or any((n['怎麼跟'] == '其中' for n in 料.數.get(受[0], []))))
    對方 = 還 or 其中 or 被 or (any((r['角色'] == '主' and r['依據'] == 'by' for r in 料.角[號])) and 原 in 字['從別人手上']) or (原 in 字['一定有對方']) or (向 == '得' and 原 not in 字['自己找到的'] and any((m['修'] in 字['帶走的小字'] for m in 料.修.get(號, [])))) or (bool(主) and 原 in 字['從別人手上'] and (詞形.幹(料.字(主[0]).lower()) in 字['來拿的人']))
    切出 = (向 == '得' or (向 == '失' and 被 and 到 and (not 主))) and 料.類.get(號) not in ('用錢換進來', '做出') and isinstance(受[0], str) and (料.卡.get(受[0], {}).get('原形') in 字['切出來的']) and (not any((m['修'] in 用處的字('又一份') for m in 料.修.get(受[0], []))))
    if 頭 == 'take' and 向 == '得' and (not 從) and 主 and 料.是代(受[0]) and (not 料.數.get(受[0])) and (主[0] in 記.拿過的 or (記.拿過的 and 料.是代(主[0]))):
        raise 不歸我
    if 向 == '得':
        記.拿過的 |= {*主}
    for 物 in 受:
        留 = next((n for n in 料.數.get(物, []) if n['怎麼跟'] == '除了'), None) if isinstance(物, str) else None
        省了 = isinstance(物, dict) or 料.卡[物]['號'].startswith('字')
        if 留 is not None:
            值, 數 = ('', 留)
            _值(留)
        else:
            值, 數 = _值(物) if isinstance(物, dict) else _多少(料, 物, 自己)
        if 原 == 'leave' and 值 == 'x':
            raise 不會(v['原字'])
        來, 去 = _兩頭(向, 對方, 還, 頭, any((r['角色'] == '到' and r['依據'] == 'to' for r in 料.角[號])), bool(到), *(lambda 們=們: _人(料, 們[0], 們 is 主) if 們 else '沒寫' if 省主 and 們 is 主 else None for 們 in (主, 到, 從)), 倒出來=放 and bool(從) and (not 到) and (not [x for x in 料.誰(從[0], '屬') if x not in 主]))
        來 = '沒寫' if 切出 and 來 == '外' else 來
        if 被 and (來, 去) == ('沒寫', '外') and (向 == '得') and (值 != 'x') and isinstance(物, str) and any((m['修'] in 用處的字('又一份') for m in 料.修.get(物, []))):
            raise 不會(原)
        if 自己 and (not 從):
            來 = '沒寫' if 到 and 頭 in 字['走去'] else '外' if 向 != '失' else 來
        if 省了:
            這個 = 記.剛才的 or '沒寫'
        else:
            這個 = next((x for x in (物, *(料.誰(物, '內') if 留 is None else ())) if 料.是代(x)), 物)
            料.是代(這個) or 料.名(物)
            記.剛才的 = None if 料.是代(物) else 物
        記.寫(來, '沒寫' if 去 == '外' and 頭 in 字['欠著'] else 去, 這個, 值, 原, v, 數, 留['值'] if 留 else '', '' if v['情形'] != '發生' else '不知道' if 頭 in 字['只是提出'] else '還沒' if 頭 in 字['欠著'] else '')

def _不會是他(料, 代, 人) -> bool:
    import 補空格
    return not 料.是代(人) and 料.型別(人) == '人' and 補空格.不會是他(料.字(人), 料.字(代))

def _兩頭(向, 對方, 還, 頭, 寫了to, 到們, 主, 到, 從, 倒出來=False) -> tuple:
    if 向 == '多了':
        return ('外', '沒寫')
    if 向 == '失':
        return (從() or 主() or ('沒寫' if 寫了to or not 到們 else '外'), 到() or ('沒寫' if 還 or 倒出來 else '外'))
    if (收 := 到()):
        return (從() or (頭 in 字['拿自己的給'] and 主()) or ('沒寫' if 寫了to and (not 主()) else '外'), 收)
    if not (人 := 主()) and 頭 in ('bring', 'plant'):
        return ('外', '沒寫')
    return (從() or ('沒寫' if 對方 or not 人 else '外'), 人 or '外')

def _多少(料, 物, 自己=False) -> tuple:
    數們 = 料.數.get(物, [])
    整批 = 料.是代(物) or (not 數們 and any((料.是代(x) for x in 料.誰(物, '屬'))))
    大小 = [d for d in 數們 if _說大小(料, 物, d)]
    if 大小:
        數們 = [d for d in 數們 if d not in 大小]
        if not 數們 and 料.卡.get(物, {}).get('單複') == '單':
            return ('1', None)
    if len(數們) > 1:
        數們 = [n for n in 數們 if n['值'] not in ('all', 'total')] or 數們
    if not 數們 and (not 整批) and any((料.誰(v['號'], '價') for v in 料.動們 if 物 in 料.誰(v['號'], '受'))):
        raise 不歸我
    if 料._一個人(物) and 自己:
        return ('1', None)
    if len(數們) > 1 or (not 數們 and (not 整批)):
        raise 不會(料.字(物))
    if not 數們:
        return ('', None)
    if 料.型別(物) == '不明' and 料.卡[物].get('單複') == '單' and 數們[0]['值'].isdigit() and (int(數們[0]['值']) > 1):
        raise 不會(料.字(物))
    if 數們[0]['怎麼跟'] not in 數得出幾個:
        raise 不會(數們[0]['原字'])
    import 文法部件
    if not 大小 and any((m['位'] and 數們[0]['位'] and (int(數們[0]['位']) < int(m['位']) < 料.起迄(物)[0]) and ('度量' in 文法部件.型別(m['修'])) for m in 料.修.get(物, []))):
        raise 不會(數們[0]['原字'])
    return _值(數們[0])

def _說大小(料, 物, 數) -> bool:
    import 文法部件
    迄 = int(數['位'] or -9) + len(數['原字']) + 1
    return 數['怎麼跟'] == '修' and any((m['位'] and int(m['位']) == 迄 and ('度量' in 文法部件.型別(m['修'])) and (m['修'].lower() not in ('dollar', 'cent')) for m in 料.修.get(物, [])))

def _值(數) -> tuple:
    if not 數['位']:
        raise 不會(數['原字'])
    if '/' in 數['值'] and 數['原字'][0].isalpha():
        raise 不歸我
    if 'couple' in 數['原字'].lower():
        raise 不會(數['原字'])
    if '/' in 數['值'] and 數['怎麼跟'] != '幾個' or 數['值'] in 沒說死 - {'some', 'several', 'few', 'most'} | {'rest'} or 數['怎麼跟'] == '倍' or ('%' in 數['原字']) or ('percent' in 數['原字'].lower()):
        raise 不歸我
    if 數['值'] in ('amount', 'number'):
        raise 不會(數['原字'])
    是數 = 數['值'].replace('/', '').replace('.', '').isdigit() or 數['值'] == 'x'
    return (數['值'] if 是數 else '', 數)
