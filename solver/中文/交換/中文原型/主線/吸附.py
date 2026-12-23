# -*- coding: utf-8 -*-
from __future__ import annotations
import re
數字 = '一二兩三四五六七八九十'
_快 = {}

def _句法(條):
    return 條.get('句法') or 條.get('詞庫', {}).get('句法') or {}

def _詞式(讀者, 鍵, 條件):
    if 鍵 not in _快:
        詞們 = {詞 for 詞, 條 in 讀者.字典.items() if 條件(條)}
        _快[鍵] = re.compile('|'.join(map(re.escape, sorted(詞們, key=lambda 詞: (-len(詞), 詞))))) if 詞們 else None
    return _快[鍵]

def _給予式(讀者):
    return _詞式(讀者, '給', lambda 條: 條.get('數量概念') == '給予' or _句法(條).get('同義詞') == '給' or _句法(條).get('讀法') == "'轉移' 連線 人")

def _認知式(讀者):
    return _詞式(讀者, '認', lambda 條: _句法(條).get('受詞') == '子句')

def _時段單位(讀者):
    if '時段' not in _快:
        詞們 = [詞 for 詞, 條 in 讀者.字典.items() if any((特.get('類別') == '時段單位' for 特 in 條.get('詞庫', {}).get('來源', {}).values()))]
        _快['時段'] = '|'.join(map(re.escape, sorted(詞們, key=lambda 詞: (-len(詞), 詞)))) or '(?!)'
    return _快['時段']

def _多字單位(讀者):
    if '多字單位' not in _快:
        _快['多字單位'] = '|'.join(map(re.escape, 讀者.多字單位)) or '(?!)'
    return _快['多字單位']

def _失去長(讀者, 文字):
    for 式 in (讀者.得失詞形['失'], 讀者.單字得失詞形['失']):
        if 式 and (m := 式.match(文字)):
            return m.end()
    類, m = 讀者.動補方向(文字)
    return m.end('補') if 類 == '失' else 0

def _取得長(讀者, 文字):
    for 式 in (讀者.得失詞形['得'], 讀者.單字得失詞形['得']):
        if 式 and (m := 式.match(文字)):
            return m.end()
    類, m = 讀者.動補方向(文字)
    return m.end('補') if 類 == '得' else 0

def _副詞長(讀者, 文字):
    if (m := re.match('(?:又|再|也|還|另外|接著|然後|後來|會|將|實際上?|結果|其實|只)', 文字)):
        return m.end()
    return len(文字) - len(讀者.略過狀語(讀者.略過時間(文字)))

def 詞性(子句, 讀者, 起點=0):
    數量式 = re.compile(f'(?<!第)([0-9]+|[{數字}]|幾)((?:{讀者.量詞片})|{_時段單位(讀者)}|{_多字單位(讀者)})')
    價式 = re.compile(f'(?:每(?:{讀者.量詞片}))?(?:[0-9]+|[{數字}])元的')
    量後價式 = re.compile(f'(?:單價|一(?:{讀者.量詞片}))(?:[0-9]+|[{數字}])元的')
    源式 = re.compile('[一-鿿]{1,4}?(?:寄來|送來|帶來|買來|寄給我|給)的(?=[0-9]|[一二兩三四五六七八九十])')
    給式, 認式 = (_給予式(讀者), _認知式(讀者))
    詞們, i, n = ([], 0, len(子句))

    def 動詞在(j):
        j += len(m[0]) if (m := re.match('(?:也|又|還|都)?(?:不|沒有|沒|未)', 子句[j:])) else 0
        return bool(給式 and 給式.match(子句, j) or (認式 and 認式.match(子句, j)) or _失去長(讀者, 子句[j:]) or _取得長(讀者, 子句[j:]))

    def 位長(j):
        if (m := re.match(f'(?:{讀者.人持有位置詞}|(?:書包|袋子|口袋)(?:裡|內))', 子句[j:])):
            return m.end()
        if (m := re.match('([一-鿿]{1,3}?)(?:裡|內)', 子句[j:])) and 讀者.是容器(m[1]):
            return m.end()
        return 0

    def 地長(j):
        前字 = 詞們[-1][0][-1:] if 詞們 else ''
        起 = 1 if re.match('(?:在|到|去)', 子句[j:]) else 0 if 前字 in ('去', '到') else None
        if 起 is None:
            return 0
        for 長 in range(min(6, n - j - 起), 0, -1):
            if 讀者.是地點(子句[j + 起:j + 起 + 長]) and (動詞在(j + 起 + 長) or _副詞長(讀者, 子句[j + 起 + 長:])):
                return 起 + 長
        return 0

    def 伴長(j):
        if 子句[j:j + 1] not in ('跟', '和', '與', '陪'):
            return 0
        for k in range(j + 3, min(n, j + 10)):
            if 動詞在(k):
                段 = 子句[j:k]
                if re.search('一共|總共|共有|合計|合起來|加起來|共', 段):
                    return 0
                if _取得長(讀者, 子句[k:]) and (not re.search('一起|一同|共同|合', 段)) and (re.search('[他她我你]', 段) or any((w.flag.startswith('nr') for w in (_jieba().cut(段[1:]) if _jieba() else ()))) or any((讀者.讀人物稱謂(段[a:b]) for a in range(1, len(段)) for b in range(a + 2, min(len(段), a + 4) + 1)))):
                    return 0
                return 0 if re.search('給|送|借|買|賣', 段) else k - j
        return 0

    def 下一個是詞(j):
        if j >= n:
            return True
        return bool(動詞在(j) or 子句[j] == '了' or 數量式.match(子句, j) or _副詞長(讀者, 子句[j:]) or 位長(j) or 地長(j) or 未知修飾長(j))

    def 記(字, 性, a, b):
        詞們.append((字, 性, 起點 + a, 起點 + b))
    詞界 = {}

    def 算詞界():
        if '界' in 詞界 or not (切 := _jieba()):
            詞界.setdefault('界', set())
            詞界.setdefault('虛', set())
            return
        位, 詞界['界'], 詞界['虛'] = (0, {0}, set())
        for w in 切.cut(子句):
            if w.flag[:1] in ('p', 'c'):
                詞界['虛'].add(位)
            位 += len(w.word)
            詞界['界'].add(位)

    def 詞界上(j):
        算詞界()
        return not 詞界['界'] or j in 詞界['界']

    def 名內含虛詞(a, b):
        if not _jieba():
            return False
        算詞界()
        if any((a < 位 < b for 位 in 詞界['虛'])):
            return True
        if a in 詞界['虛']:
            if b - a >= 3:
                return True
            後 = min((位 for 位 in 詞界['界'] if 位 > a), default=b)
            餘 = 子句[後:b]
            return bool(餘) and (餘 in ('他', '她', '我', '你') or (len(餘) >= 2 and (bool(讀者.讀人物稱謂(餘)) or any((w.flag.startswith('nr') for w in _jieba().cut(餘))))))
        return False

    def 句首介副(j):
        if not (切 := _jieba()):
            return False
        位 = 0
        for w in 切.cut(子句):
            if 位 == j:
                return w.flag[:1] in ('p', 'd')
            if 位 > j:
                return False
            位 += len(w.word)
        return False

    def jieba主詞長(j):
        切 = _jieba()
        if not 切:
            return 0
        位 = 0
        for w in 切.cut(子句):
            if 位 == j:
                if not (w.flag.startswith(('nr', 'nz')) or w.flag == 'n') or not 2 <= len(w.word) <= 4:
                    return 0
                if 讀者.是地點(w.word) or 讀者.是存放處(w.word) or re.search('[0-9的和與跟及從把比給]', w.word):
                    return 0
                try:
                    讀者.角色姓名(w.word)
                except ValueError:
                    return 0
                return len(w.word)
            if 位 > j:
                return 0
            位 += len(w.word)
        return 0

    def 未知修飾長(j):
        切 = _jieba()
        if not 切 or not (段 := re.match('[一-鿿]+', 子句[j:])):
            return 0
        算詞界()
        if j not in 詞界['界']:
            return 0
        長 = 0
        for w in 切.cut(段[0]):
            if w.flag.startswith(('nr', 'r')) or 讀者.讀人物稱謂(w.word) or 讀者.字典.get(w.word, {}).get('名詞') == '人' or re.search('[的之和與跟及給他她我你們幫替為代從向被把讓叫對那這比]|手上|手中|身上', w.word):
                return 0
            長 += len(w.word)
            if 長 > 8:
                return 0
            if 動詞在(j + 長):
                break
        else:
            return 0
        飾 = 子句[j:j + 長]
        if any((讀者.讀人物稱謂(飾[a:b]) for a in range(len(飾)) for b in range(a + 2, min(len(飾), a + 4) + 1))):
            return 0
        位 = 0
        for w in 切.cut(子句):
            if w.flag.startswith('nr') and 位 < j + 長 and (位 + len(w.word) > j):
                return 0
            位 += len(w.word)
        return 長
    while i < n:
        前性 = 詞們[-1][1] if 詞們 else None
        if 前性 == '量' and (not 價式.match(子句, i)) and (m := re.match(f'({數量式.pattern})(?:裝)?的', 子句[i:])):
            內 = 數量式.match(子句, i)
            記(內[0] + '的', '包', i, i + m.end())
            i += m.end()
            continue
        if 前性 in ('量', '價', '包') or (前性 in ('得', '了', '失') and 價式.match(子句, i)):
            if 前性 == '量' and getattr(讀者, '_同換算類', None):
                進 = 1 if 子句[i:i + 1] == '又' else 0
                if (次量 := 數量式.match(子句, i + 進)) and 讀者._同換算類(詞們[-1][0], 次量[2]):
                    記(次量[1], '數', i + 進, 次量.end(1))
                    記(次量[2], '量', 次量.start(2), 次量.end())
                    i = 次量.end()
                    continue
            if (m := (價式.match(子句, i) or (前性 == '量' and 量後價式.match(子句, i)))):
                記(m[0], '價', i, m.end())
                i = m.end()
                continue
            m = re.match('[一-鿿A-Za-z]{1,8}?(?=[0-9]|[和及與、]|$)', 子句[i:])
            if not m or not m[0]:
                _快['卡'] = (子句, list(詞們), i)
                return None
            記(m[0], '物', i, i + m.end())
            i += m.end()
            if i < n and (子句[i] in '和及與、' or 數量式.match(子句, i)):
                記(子句[i:], '尾', i, n)
                break
            continue
        if 前性 == '認':
            記(子句[i:], '子句', i, n)
            break
        if (前性 == '給' or (前性 == '了' and len(詞們) >= 2 and (詞們[-2][1] == '給'))) and getattr(讀者, '_辨認無名群', None):
            for 長 in range(min(8, n - i), 1, -1):
                片 = 子句[i:i + 長]
                if 讀者._辨認無名群(片) and 數量式.match(子句, i + 長):
                    記(片, '外', i, i + 長)
                    i += 長
                    break
            else:
                片 = None
            if 片 is not None:
                continue
        if (m := 數量式.match(子句, i)):
            記(m[1], '數', i, m.end(1))
            記(m[2], '量', m.start(2), m.end())
            i = m.end()
            continue
        if 子句[i] == '了' and 前性 in ('給', '失', '得'):
            記('了', '了', i, i + 1)
            i += 1
            continue
        if (前性 == '給' or (前性 in ('代', '人') and any((x[1] == '給' for x in 詞們)))) and 子句[i] == '的' and 數量式.match(子句, i + 1):
            記('的', '的', i, i + 1)
            i += 1
            continue
        if 前性 in ('得', '了') and (m := 源式.match(子句, i)):
            記(m[0], '源', i, m.end())
            i = m.end()
            continue
        if 前性 in ('人', '代') and (長 := 位長(i)):
            記(子句[i:i + 長], '位', i, i + 長)
            i += 長
            continue
        if 前性 in (None, '人', '代', '副', '位', '地', '伴') and ((長 := 地長(i)) or (長 := 伴長(i))):
            記(子句[i:i + 長], '地' if 地長(i) else '伴', i, i + 長)
            i += 長
            continue
        if 前性 in (None, '人', '代', '副', '否', '位', '地', '伴', '飾'):
            if (m := re.match('不|沒有|沒|未', 子句[i:])) and 動詞在(i + m.end()):
                記(m[0], '否', i, i + m.end())
                i += m.end()
                continue
            if 認式 and (m := 認式.match(子句, i)):
                記(m[0], '認', i, m.end())
                i = m.end()
                continue
            if 給式 and (m := 給式.match(子句, i)) and (not _失去長(讀者, 子句[i:]) > len(m[0])):
                記(m[0], '給', i, m.end())
                i = m.end()
                continue
            if (長 := _失去長(讀者, 子句[i:])):
                記(子句[i:i + 長], '失', i, i + 長)
                i += 長
                continue
            if (長 := _取得長(讀者, 子句[i:])):
                if (殘 := re.match(f'(?:回來|起來|進來|出來|來|去)(?=了?(?:[0-9]|[{數字}]))', 子句[i + 長:])):
                    長 += 殘.end()
                記(子句[i:i + 長], '得', i, i + 長)
                i += 長
                continue
            if 前性 != '否' and (長 := _副詞長(讀者, 子句[i:])):
                記(子句[i:i + 長], '副', i, i + 長)
                i += 長
                continue
        if 前性 in ('人', '代') and (not _副詞長(讀者, 子句[i:])) and (not 動詞在(i)) and (not 位長(i)) and (not 地長(i)) and (not 伴長(i)) and (長 := 未知修飾長(i)):
            記(子句[i:i + 長], '飾', i, i + 長)
            i += 長
            continue
        if (m := re.match('人物(?:集合)?[甲乙丙丁戊己庚辛壬癸]', 子句[i:])):
            if 下一個是詞(i + m.end()):
                記(m[0], '人', i, i + m.end())
                i += m.end()
                continue
        if 前性 is None and (長 := 句首人長(子句[i:], 讀者, 接=lambda 長: 下一個是詞(i + 長) and 詞界上(i + 長))):
            記(複合角色名(子句[i:i + 長], 讀者) or 子句[i:i + 長], '人', i, i + 長)
            i += 長
            continue
        for 長 in range(1, min(6, n - i) + 1):
            片 = 子句[i:i + 長]
            if not 下一個是詞(i + 長):
                continue
            if 前性 in ('給', '了') and any((片.startswith(補) for 補們 in 讀者.動補補語.values() for 補 in 補們)):
                _快['卡'] = (子句, list(詞們), i)
                return None
            if 片 in ('他', '她', '我', '你'):
                記(片, '代', i, i + 長)
                break
            if 片[:1] in '他她我你':
                continue
            if 名內含虛詞(i, i + 長):
                continue
            try:
                讀者.角色姓名(片)
                記(片, '人', i, i + 長)
                break
            except ValueError:
                if 前性 is None and 下一個是詞(i + 長) and (讀者.是地點(片) or 讀者.是存放處(片)):
                    記(片, '人', i, i + 長)
                    break
                if re.fullmatch('[一-鿿]{1,6}', 片) and (not set(片) & set('的了著過')) and (前性 in ('給', '了') and 數量式.match(子句, i + 長) or (前性 in ('得', '了') and 給式 and (g := 給式.match(子句, i + 長)) and 子句.startswith('的', g.end()) and 數量式.match(子句, g.end() + 1))):
                    記(片, '外', i, i + 長)
                    break
        else:
            if 前性 in ('人', '代', '副') and (長 := 未知修飾長(i)):
                記(子句[i:i + 長], '飾', i, i + 長)
                i += 長
                continue
            if 前性 is None and 句首介副(i) and (長 := 未知修飾長(i)):
                記(子句[i:i + 長], '飾', i, i + 長)
                i += 長
                continue
            if 前性 is None and (長 := jieba主詞長(i)):
                記(子句[i:i + 長], '人', i, i + 長)
                i += 長
                continue
            _快['卡'] = (子句, list(詞們), i)
            return None
        i = 詞們[-1][3] - 起點
    return 詞們
外界 = '外界'

def 得失向(關):
    if not 關 or 關.get('概念') != '移轉':
        return None
    return '得' if 關['槽'].get('給方') == 外界 else '失' if 關['槽'].get('收方') == 外界 else None
句型們 = {'給': re.compile('(?P<主>[人代])?(?P<修>[副否]*)給了?(?P<收>[人代外])數量包?物?'), '反向給': re.compile('(?P<主>[人代])?(?P<修>[副否]*)得了?(?P<給>[人代外])給[人代]?的數量包?物?'), '失去': re.compile('(?P<主>[人代])?(?P<修>[副否位地伴飾]*)失了?(?:數量包?價?物?尾?|價物數量)'), '取得': re.compile('(?P<主>[人代])?(?P<修>[副否位地伴飾]*)得了?源?(?:數量包?價?物?尾?|價物數量)'), '認知': re.compile('(?P<主>[人代])?(?P<修>[副否]*)認句?')}
_碼 = {'子句': '句'}

def 讀子句(子句, 讀者, *, 區間起=0, 序=None):
    子句 = 讀者.去數字空白(子句)
    去時 = 讀者.略過時間(子句)
    時間 = 子句[:len(子句) - len(去時)] or None
    偏 = len(子句) - len(去時)
    詞們 = 詞性(去時, 讀者, 區間起 + 偏)
    if not 詞們:
        return 讀持有(子句, 讀者, 區間起=區間起, 序=序)
    序列 = ''.join((_碼.get(性, 性) for _, 性, _, _ in 詞們))
    for 名, 式 in 句型們.items():
        if not (m := 式.fullmatch(序列)):
            continue
        取 = {性: (字, a, b) for 字, 性, a, b in 詞們}
        修 = [詞們[k][0] for k in range(m.start('修'), m.end('修'))]
        否定 = any((詞們[k][1] == '否' for k in range(m.start('修'), m.end('修'))))
        主 = 詞們[m.start('主')][0] if m.group('主') else None
        動 = next((字 for 字, 性, _, _ in 詞們 if 性 in ('得', '給', '失', '認') if 名 == '反向給' or 性 != '給' or 名 == '給'))
        表名 = {'給': '給', '反向給': '給', '失去': '移轉', '取得': '移轉', '認知': '認知'}[名]
        動名 = {'給': '給予', '反向給': '給予', '失去': '失去', '取得': '取得', '認知': '認知'}[名]
        關 = {'概念': 表名, '句型': 名, '槽': {'主': 主}, '動': 動, '動概': [動名], '修飾': 修, '否定': 否定, '@': 時間, '來源': f'句{序}' if 序 is not None else None, '區間': (區間起, 區間起 + len(子句)), '認知': None, '預測': any((字 in ('會', '將') for 字 in 修)), '對照實際': any((字.startswith(('實際', '結果', '其實')) for 字 in 修))}
        if 名 in ('給', '反向給', '失去', '取得'):
            關['槽'].update(物=取.get('物', (None,))[0], 量=取['數'][0], 單位=取['量'][0])
            if 名 not in ('給', '反向給'):
                關['槽'].update(給方=外界 if 名 == '取得' else 主, 收方=主 if 名 == '取得' else 外界)
            if (包 := 取.get('包')):
                內 = re.match(f'([0-9]+|[{數字}])(.+)的$', 包[0])
                關['槽']['包裝'] = (內[1], 內[2])
            首 = next((a for _, 性, a, _ in 詞們 if 性 in ('源', '數', '價')))
            關['剩'] = 去時[首 - (區間起 + 偏):]
        if 名 == '給':
            關['槽']['收'] = 詞們[m.start('收')][0]
            關['槽']['收外'] = 詞們[m.start('收')][1] == '外'
            關['槽'].update(給方=主, 收方=關['槽']['收'])
        elif 名 == '反向給':
            給詞 = next((字 for 字, 性, _, _ in 詞們 if 性 == '給'))
            關['槽']['收'] = 主
            關['槽']['給'] = 詞們[m.start('給')][0]
            關['槽']['給外'] = 詞們[m.start('給')][1] == '外'
            關['槽']['給動'] = 給詞
            關['槽'].update(給方=關['槽']['給'], 收方=主)
        if 名 == '認知':
            條 = 讀者.字典.get(動, {})
            關['事實'] = bool(_句法(條).get('事實'))
            關['未實現'] = not 關['事實']
            關['虛擬狀態'] = _句法(條).get('虛擬狀態')
            內 = 取.get('子句')
            關['槽']['內容'] = None
            if 內:
                內文, a, b = 內
                內關 = 讀子句(內文, 讀者, 區間起=a, 序=序)
                關['槽']['內容'] = {'原文': 內文, '區間': (a, b), '關係': 內關}
                if 內關:
                    內關['認知'] = 關
                    if 內關['槽'].get('主') is None and 關['虛擬狀態'] == '未證實':
                        內關['槽']['主'] = 主
        關['過程'] = [f"{' ＋ '.join((字 for 字, _, _, _ in 詞們))} → {名}（{_槽文(關)}）｜核心動詞「{動}」，詞性序列 {序列}"]
        return 關
    return 讀持有(子句, 讀者, 區間起=區間起, 序=序)

def _持有式(讀者):
    if '持有' not in _快:
        得 = 讀者.得失詞形['得']
        詞們 = [詞 for 詞, 概 in 讀者.數量詞彙.items() if 概 == '持有' and (not (得 and 得.fullmatch(詞)))]
        _快['持有'] = re.compile('|'.join(map(re.escape, sorted(詞們, key=lambda 詞: (-len(詞), 詞))))) if 詞們 else None
    return _快['持有']

def _修飾剝(讀者, 段, 有主):
    剝們 = []
    while 段:
        新 = 讀者.略過狀語(讀者.略過時間(段))
        for 類 in ('起始時點', '限定'):
            if 類 in 讀者.數量詞形:
                詞, 後 = 讀者.數量詞首(類, 新)
                if 詞:
                    新 = 後
        if 有主 and (m := re.match(f'(?:{讀者.人持有位置詞}|(?:書包|袋子|口袋)(?:裡|內))', 新)):
            新 = 新[m.end():]
        if 新 == 段:
            return None
        剝們.append(段[:len(段) - len(新)])
        段 = 新
    return 剝們

def 讀持有(子句, 讀者, *, 區間起=0, 序=None):
    式 = _持有式(讀者)
    if not 式:
        return None
    去時 = 讀者.略過狀語(讀者.略過時間(子句))
    時間 = 子句[:len(子句) - len(去時)] or None
    for m in 式.finditer(去時):
        左, 右 = (去時[:m.start()], 去時[m.end():])
        未知物 = None
        if m[0] == '有' and (未 := re.fullmatch('(?:一些|些|若干)([^\\W\\d]+)', 右)) and (not 讀者.非物品詞(未[1])):
            未知物 = 未[1]
        elif not (re.match(f'(?:[0-9]+|[{數字}])', 右) or any((右.startswith(物) for 物 in 讀者.長名優先商品))):
            continue
        for 界 in range(len(左) + 1):
            主, 段 = (左[:界] or None, 左[界:])
            修 = _修飾剝(讀者, 段, bool(主))
            if 修 is None:
                continue
            if 主:
                try:
                    讀者.拆存量持有人(主)
                except ValueError:
                    continue
            內容 = f'未知：{未知物}' if 未知物 else 右
            return {'概念': '擁有', '槽': {'主': 主, '內容': 內容}, '動': m[0], '動概': ['持有'], '修飾': 修, '否定': False, '@': 時間, '來源': f'句{序}' if 序 is not None else None, '區間': (區間起, 區間起 + len(子句)), '認知': None, '預測': False, '對照實際': False, '過程': [f"{主 or '（沒寫主詞）'} ＋ {''.join(修)} ＋ {m[0]} ＋ {內容} → 擁有（主 {主}）｜核心動詞「{m[0]}」先找，左＝持有者＋修飾"]}
    return None

def 所有格處所(句, 讀者):
    數 = f'(?P<數>[0-9]+|[{數字}])'
    m = re.fullmatch(f'(?P<主>[^\\W\\d的]{{1,5}})的(?P<處>[^\\W\\d的]{{1,5}}?)(?:裡面|裡|內|中|上面|上)?(?:原本|本來|原來|原先)?(?:只)?(?:已經)?(?:裝了|裝有|放著|原有|共有|有){數}(?P<單位>{讀者.量詞片})(?P<物>[^\\W\\d]*)', 讀者.去數字空白(句))
    if not m or not (讀者.是容器(m['處']) or 讀者.是存放處(m['處'])):
        return None
    try:
        主 = 讀者.角色姓名(m['主'])
    except ValueError:
        return None
    if 主 in ('他', '她'):
        return None
    return {'主': 主, '處': m['處'], '數': m['數'], '單位': m['單位'], '物片': m['物']}

def 留原處句(句, 處們=()):
    m = re.fullmatch('(?:但|可是|不過|而)?(?:[^\\W\\d在於留]{0,6}?)(?:全部?|都)?(?:仍|還)?(?:留|放)?(?:在|於)?(?:原[盒箱籃袋櫃抽屜處]|(?P<處>[一-鿿]{1,5}?)(?:裡面|裡|內|中|上面|上)?)', 句)
    if not m or not re.search('原[盒箱籃袋櫃抽屜處]|仍|留', 句):
        return False
    if m['處'] and 處們 and (m['處'] not in 處們):
        return False
    return True

def 語序還原(子句們, 讀者):
    數 = f'(?:[0-9]+|[{數字}])'
    出 = []
    移動註.clear()
    子句們 = 句式前處理(子句們, 讀者)
    i = 0
    while i < len(子句們):
        句 = 子句們[i]
        if (m := re.fullmatch(f'(?P<修>(?:原本|本來|原來|一開始)?(?:有|擁有){數}(?:{讀者.量詞片})[^\\W\\d的]*)的(?P<名>[^\\W\\d的]{{2,4}})', 句)):
            try:
                名 = 讀者.角色姓名(m['名'])
            except ValueError:
                名 = None
            if 名 and 名 not in ('他', '她') and (i + 1 < len(子句們)):
                出.append(名 + m['修'])
                i += 1
                continue
        if (m := re.match('(?P<修>[^，0-9的]{2,10})的(?P<尾>.+)', 句)) and (not re.search('有|是|給', m['修'])) and (not re.search('剩下|剩餘|餘下|拿到|收到|分到|得到|領到|其餘|一半', m['修'])) and (not any((_取得長(讀者, m['修'][k:]) or _失去長(讀者, m['修'][k:]) for k in range(len(m['修']))))) and (not 讀者.讀人物稱謂(m['修'])) and (not _可當人名(m['修'], 讀者)) and _尾是人(m['尾'], 讀者):
            句 = m['尾']
        if re.fullmatch('在.+?(?:之後|以後)', 句) and i + 1 < len(子句們) and re.search(f'(?:有|剩下?|還有){數}', 子句們[i + 1]):
            raise ValueError('在…之後的狀態：起始時點不足')
        if (m := re.fullmatch('在(?P<事>.+?)(?:之前|以前)', 句)) and i + 1 < len(子句們) and (not re.match('在|如果|要是', 子句們[i + 1])):
            出.extend((子句們[i + 1], m['事']))
            i += 2
            continue
        句 = 取得補進(句, [子 for k, 子 in enumerate(子句們) if k != i], 讀者)
        if (給式 := _給予式(讀者)) and (m := re.fullmatch(f'其中(?P<量>{數}(?:{讀者.量詞片})[^\\W\\d]*?)(?P<主>[^\\W\\d]{{1,5}}?)(?P<動>{給式.pattern})了?(?P<收>[^\\W\\d]{{1,5}})', 句)):
            if (_可當人名(m['主'], 讀者) or 讀者.讀人物稱謂(m['主']) or m['主'] in ('他', '她')) and (not (m['量'] and 給式.fullmatch(m['量'][-1] + m['動']))):
                句 = f"{m['主']}{m['動']}{m['收']}{m['量']}"
        出.append(容器動作改寫(被字翻轉(後置收者(把字給予(句, 讀者), 讀者), 讀者), [子 for k, 子 in enumerate(子句們) if k != i], 讀者))
        i += 1
    return 出
_位置片式 = re.compile('從[^，那這]{1,8}?(?:裡|中|上)|放回|放進|放入|放到|放在|補進|補到|裝進|裝到|倒進|倒入|塞進|收進')

def 連動或位置(句):
    return bool(_位置片式.search(句))

def 句式前處理(子句們, 讀者):
    子句們 = 時序重排(子句們, 讀者)
    子句們 = 時間背景句(子句們, 讀者)
    子句們 = 每量改寫(子句們, 讀者)
    子句們 = [幫受益改寫(句, 讀者, 子句們) for 句 in 子句們]
    子句們 = [動給歸一(句) for 句 in 子句們]
    子句們 = [前置動作略(句, 讀者, 子句們) if k else 句 for k, 句 in enumerate(子句們)]
    子句們 = [re.sub('也(?=再|又)|又(?=再)', '', 句) for 句 in 子句們]
    子句們 = [錢包裝略(句) for 句 in 子句們]
    子句們 = [找到處略(句, 子句們) for 句 in 子句們]
    子句們 = [片 for 句 in 子句們 for 片 in 同句拆事件(句, 讀者)]
    拆留 = []
    for 句 in 子句們:
        if (m := re.search('(?:但|可是|不過|而)?(?:全部?|都)?(?:仍|還)?留(?:在|於)?原[盒箱籃袋櫃抽屜處]$', 句)) and m.start() > 0:
            拆留.extend((句[:m.start()], m[0]))
        else:
            拆留.append(句)
    子句們 = [片 for 句 in 拆留 for 片 in 把總部拆(句, 讀者)]
    return [原本沒有(時間子句(句, 讀者), 子句們, 讀者) for 句 in 子句們]
_已懂動給 = set('送分借交還拿轉賣付找帶寄傳遞發補退租贈獻')

def 動給歸一(句):
    import jieba.posseg as 切

    def 換(m):
        V = m['V']
        if V in _已懂動給 or V in '也又再都還就才先後':
            return m[0]
        if re.search('[0-9]|[一二兩三四五六七八九十][^\\W\\d]', 句[:m.start('V')]):
            return m[0]
        if not all((w.flag.startswith('v') for w in 切.cut(V))):
            import sys as _sys
            位 = _sys.modules.get('位置')
            if not (位 and any((位._得失概念(位.字典.get(V + 尾, {})) == '失' for 尾 in ('', '了', '掉')))):
                return m[0]
        return m['前'] + '送給'
    句 = re.sub('(?:退回|還回|送回|拿回)給|退給|給回(?=[他她一-鿿])', '還給', 句)
    return re.sub('(?P<前>^|[一-鿿](?:也|又|再|都)?)(?P<V>[一-鿿])給(?=了?[一-鿿])', 換, 句)
_方位修 = '後面|前面|旁邊|門邊|門口|中間|入口|出口|角落|盡頭|外面|上面|下面|左邊|右邊|對面|附近|裡面|最高|最低|最上層|最下層|最上面|最下面'

def 處所修飾略(文字):
    文字 = _問處修飾略(文字)
    式 = re.compile(f'(?P<修>[一-鿿]{{1,6}}?(?:{_方位修}))的(?P<處>[一-鿿]{{1,4}}?)(?=裡|上|中|內)')
    對們 = [(m['修'], m['處']) for m in 式.finditer(文字)]
    if not 對們:
        return 文字
    修們 = {}
    for 修, 處 in 對們:
        修們.setdefault(處, set()).add(修)
    if any((len(修) > 1 for 修 in 修們.values())):
        return 文字
    return 式.sub(lambda m: m['處'], 文字)

def _問處修飾略(文字):
    句們 = re.split('(?<=[，。])', 文字)
    if len(句們) < 2:
        return 文字
    問 = 句們[-1]
    m = re.match(f'(?:請問)?(?:現在)?(?P<地>[一-鿿]{{1,4}}?)(?:裡面|裡|上面|上|內|中|邊|底下|下面|下)?(?:現在|還|一共|共|總共|剩|有(?:幾|多少)|(?:{_擺狀式})(?:幾|多少))', 問)
    if not m:
        return 文字
    地 = m['地']
    首 = 句們[0]
    i = 首.find(地)
    if i <= 0:
        return 文字
    修 = 首[:i]
    if not 修.endswith('的') and len(地) < 2:
        return 文字
    核 = 修.removesuffix('的')
    if re.search('[0-9，]', 修) or len(核) > 8 or (not 核) or re.search('有|了|著|把|被|給|送|買|與|和|跟|、|及|同', 核):
        return 文字
    if not re.match(f'(?:裡面|裡|上面|上|內|中|邊|門口|底下|下面|下)|(?:早上|上午|中午|下午|晚上)?(?:原本|本來|原來|一開始)?(?:有|{_擺狀式})', 首[i + len(地):]):
        return 文字
    if _讀者稱謂原文(核):
        return 文字
    import sys as _sys
    位 = _sys.modules.get('位置')
    if 位 and _可當人名(核, 位) and (not 位.是存放處(核)):
        return 文字
    if re.fullmatch('(?:在)?(?:空空|空著|空|一個空|原本空著)', 核):
        return 文字
    if any((地 in 別 and 修 + 地 not in 別 and re.search(f'[一-鿿]的{re.escape(地)}', 別) for 別 in 句們[1:])):
        return 文字
    return 首[i:] + ''.join(句們[1:])

def _讀者稱謂原文(片):
    import sys as _sys
    位 = _sys.modules.get('位置')
    if 位 is None:
        return False
    稱 = 位.讀人物稱謂(片)
    return bool(稱 and 稱.get('原文') == 片)

def 錢包裝略(句):
    import jieba.posseg as 切
    m = re.search('(?P<數>[0-9]+)元(?P<名>[一-鿿]{1,3})$', 句)
    if not m or not all((w.flag.startswith('n') for w in 切.cut(m['名']))):
        return 句
    return 句[:m.start('名')]

def 找到處略(句, 子句們):
    m = re.search('從(?P<處>[^，從]{1,8}?)(?:裡面|裡|中|上面|上|底下|下面|後面|旁邊)?(?=(?:又|再)?(?:找回|找到|找出|撿到|撿回))', 句)
    if not m:
        return 句
    處 = m['處']
    if any((處 in 別 and 別 != 句 for 別 in 子句們)):
        return 句
    return 句[:m.start()] + 句[m.end():]

def 幫受益改寫(句, 讀者, 子句們=()):
    m = re.fullmatch('(?P<前>[^，幫]*?)幫(?!忙|助)(?P<後>.+)', 句)
    if not m:
        return 句
    受 = next((代 for 代 in ('他們', '她們', '他', '她') if m['後'].startswith(代)), None)
    if not 受:
        for 長 in range(min(6, len(m['後']) - 1), 0, -1):
            片 = m['後'][:長]
            try:
                if 讀者.角色姓名(片) == 片:
                    受 = 片
                    break
            except ValueError:
                if (稱 := 讀者.讀人物稱謂(片)) and 稱.get('原文') == 片:
                    受 = 片
                    break
        if not 受:
            return 句
    m = {'前': m['前'], '受': 受, '餘': m['後'][len(受):]}
    if not re.match('(?:從|把|在)?[一-鿿0-9]', m['餘']):
        return 句
    前 = m['前']
    for 界 in range(len(前), -1, -1):
        尾 = 前[界:]
        if not 尾:
            continue
        try:
            讀者.角色姓名(尾)
            前, 幫者 = (前[:界], 尾)
            break
        except ValueError:
            if 讀者.讀人物稱謂(尾):
                前, 幫者 = (前[:界], 尾)
                break
    else:
        return 句
    if any((幫者 in 子 for 子 in 子句們 if 子 != 句)):
        return 句
    return f"{前}{受}{m['餘']}"
_小數字 = {'一': 1, '二': 2, '兩': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9, '十': 10}
每量註 = {}

def _整(字):
    return int(字) if 字.isdecimal() else _小數字.get(字)

def 每量改寫(子句們, 讀者):
    數 = f'(?:[0-9]+|[{數字}])'
    量 = 讀者.量詞片
    定義們 = []
    主們 = {}
    for k, 句 in enumerate(子句們):
        if (m := re.fullmatch(f'(?P<主>[^每，]*?)(?:每|一)(?P<外>{量})(?P<物1>[^\\W\\d]{{0,4}}?)(?:有|裝|放|用|分|裝了|放了|用了|是)?(?P<數>{數})(?P<內>{量})(?P<物2>[^\\W\\d]{{0,6}})', 句)):
            import jieba.posseg as 切
            物1名詞 = not m['物1'] or all((w.flag[:1] == 'n' for w in 切.cut(m['物1'])))
            if 物1名詞 and m['外'] != m['內'] and (m['內'] != '元') and _整(m['數']) and (not re.search('可以|能|幾', 句)):
                定義們.append((k, m['外'], _整(m['數']), m['內'], m['物2'] or m['物1'], None))
        elif (m := re.fullmatch(f'(?P<主>[^每，]*?)每(?P<外>人|個人|位|天|週|次|局|回|場|趟)(?P<動>[一-鿿]{{1,2}}?)(?P<數>{數})(?P<內>{量})(?P<物>[^\\W\\d]{{0,6}})', 句)):

            def 是人(片):
                try:
                    讀者.角色姓名(片)
                    return True
                except ValueError:
                    return bool(讀者.讀人物稱謂(片))
            處所持有 = any((re.match('[一-鿿]{1,6}?(?:裡面|裡|上面|上|內)(?:原本|本來)?有', 子) for 子 in 子句們))
            if _整(m['數']) and (not 讀者.拆群體類名(m['物'])) and (是人(m['主']) if m['主'] else not 處所持有):
                定義們.append((k, m['外'], _整(m['數']), m['內'], m['物'], m['動']))
                主們[k] = m['主']
    if not 定義們:
        return 子句們
    出, 用掉 = (list(子句們), set())
    for k, 外, 每, 內, 物, 動 in 定義們:
        for j, 句 in enumerate(出):
            if j == k:
                continue
            新 = 句
            if 外 in ('人', '個人', '位'):
                if (m := re.search(f'(?P<給>分給|送給|發給|給)了?(?P<n>{數})(?:個|位|名)(?P<收>[一-鿿]{{1,4}})$', 句)):
                    n = _整(m['n'])
                    新 = 句[:m.start()] + f"{m['給']}{m['收']}{n * 每}{內}{物}"
            elif 外 in ('天', '週', '次'):
                if (m := re.search(f'(?P<動>[一-鿿]{{1,2}}?)了(?P<n>{數}){外}$', 句)):
                    n = _整(m['n'])
                    新 = 句[:m.start()] + f"{m['動']}了{n * 每}{內}{物}"
            else:

                def 換(mm):
                    return f"{_整(mm['n']) * 每}{內}{物}"

                def 換二(mm):
                    if not _整(mm['n']) or (mm['物'] and mm['物'].endswith(外)):
                        return mm[0]
                    return f"{_整(mm['n']) * 每}{內}{mm['物'] or ''}"
                新 = re.sub(f'(?P<n>{數}){re.escape(外)}(?:{re.escape(物)})?(?=$|又|和|，)', lambda mm: 換(mm) if _整(mm['n']) else mm[0], 句) if 物 else re.sub(f'(?P<n>{數}){re.escape(外)}(?P<物>[^\\W\\d又和]{{0,6}}?)(?=$|又|和|，)', 換二, 句)
                新 = re.sub(f'(?P<a>[0-9]+){內}(?P<物>[^\\W\\d又]*)又(?P<b>{數}){內}', lambda mm: f"{int(mm['a']) + _整(mm['b'])}{內}{mm['物']}", 新)
            if 新 != 句:
                if 主們.get(k) and (not 新.startswith(主們[k])) and (j > k) and re.match('(?:又|再|也)?[一-鿿]{1,2}了', 新):
                    新 = 主們[k] + 新
                出[j] = 新
                每量註[新] = (None, 每, 內, 物)
                用掉.add(k)
    return [句 for k, 句 in enumerate(出) if k not in 用掉]

def 把總部拆(句, 讀者):
    數 = f'(?:[0-9]+|[{數字}])'
    量 = f'{數}(?:{讀者.量詞片})'
    處 = '[一-鿿]{1,6}?(?:裡面|裡|上面|上|中)'
    if (m := re.fullmatch(f'(?P<A>.+?)把(?P<放>{量}[^\\W\\d]{{0,6}}?)(?P<動>放進|放到|放入|倒進|裝進|加進)(?:原本|本來|原來)?(?:裝著|裝了|有|放著|放了)(?P<原>{量}[^\\W\\d]{{0,6}}?)的(?P<容>[一-鿿]{{1,6}}?)(?:裡面|裡|中|上)?', 句)):
        return [f"{m['容']}裡原本有{m['原']}", f"{m['A']}把{m['放']}{m['動']}{m['容']}裡"]
    if (m := re.fullmatch(f'(?P<處>{處})(?:原本|原有)?的(?P<量>{量}[^\\W\\d]{{0,6}})', 句)):
        return [f"{m['處']}有{m['量']}"]
    if (m := re.fullmatch(f'(?:原本|本來|原來)?(?:有|裝著|放著|裝了)(?P<量>{量}[^\\W\\d]{{0,6}}?)的(?P<容>[一-鿿]{{1,6}})', 句)):
        import jieba.posseg as 切
        詞 = list(切.cut(m['容']))
        if (讀者.是容器(m['容']) or 讀者.是存放處(m['容']) or (len(詞) == 1 and 詞[0].flag == 'n')) and (not 讀者.讀人物稱謂(m['容'])):
            return [f"{m['容']}裡原本有{m['量']}"]
    if (m := re.fullmatch(f'這(?P<量>{量}[^\\W\\d]{{0,6}}?)全部(?P<尾>被.+?)', 句)):
        return [f"{m['尾']}{m['量']}"]
    if (m := re.fullmatch(f'(?P<A>[^把，]*?)(?<![每0-9一二兩三四五六七八九十])把(?P<處>{處})?的?(?:原有的|原本的|剛[一-鿿]{{1,3}}來的)?(?P<總量>{量})(?P<餘>[^0-9]*?{數}.*)', 句)):
        if re.search(f'{讀者.平分動詞}|每人|各自|每個|每位|每名|各(?=[0-9一二兩三四五六七八九十])', m['餘']):
            return [句]

        def _含非人群量(尾文):
            for q in re.finditer(f'({量})([^\\W\\d]*)', 尾文):
                if not (getattr(讀者, '_辨認無名群', None) and any((讀者._辨認無名群(q[1] + q[2][:j]) for j in range(1, min(6, len(q[2])) + 1)))):
                    return True
            return False
        for k in range(0, min(6, len(m['餘'])) + 1):
            物, 尾 = (m['餘'][:k], m['餘'][k:])
            if re.fullmatch('[^\\W\\d]*', 物) and _核心動詞開頭(尾, 讀者) and (not re.search(f'{_擺放詞}|分進|分成|分到', 尾)) and re.match(f'[^0-9]*?{量}', 尾) and _含非人群量(尾):
                if m['處']:
                    return [f"{m['處']}有{m['總量']}{物}", 尾]
                return [f"{m['A']}有{m['總量']}{物}", f"{m['A']}{尾}"]
    return [句]

def 時序重排(子句們, 讀者):
    數 = f'(?:[0-9]+|[{數字}])'
    出 = []
    前人們 = []
    跳 = set()
    全文 = ''.join(子句們)
    for k, 句 in enumerate(子句們):
        if k in 跳:
            continue
        頭 = re.sub('^(?:下課後|放學後|下課|放學|早上|上午|中午|下午|傍晚|晚上|今天|昨天|後來|然後|接著)', '', 讀者.略過時間(句))
        if (n := 句首人長(頭, 讀者)):
            前人們.append(頭[:n])
        else:
            for 長 in (3, 2):
                片 = 頭[:長]
                if 長 == 3 and 全文.count(片) < 2:
                    continue
                if _像人名(片, 讀者) and re.match('[一-鿿]', 頭[長:長 + 1]):
                    前人們.append(片)
                    break
        if k and (m := re.fullmatch(f'(?:在這之前|在此之前|這之前|之前|先前|[一-鿿]{{1,3}}之前|前天)(?P<主>他|她|[一-鿿]{{2,3}}?)?(?:原本|本來|原來)?(?P<持>有{數}.*)', 句)) and (not 句.startswith('前天') or any((re.search('昨天|今天', 別) for 別 in 子句們 if 別 != 句))):
            主 = m['主']
            if 主 in (None, '他', '她'):
                人們 = list(dict.fromkeys(前人們))
                if len(人們) != 1:
                    出.append(句)
                    continue
                主 = 人們[0]
            出.append(f"{主}原本{m['持']}")
            continue
        if (m := re.fullmatch(f'(?P<主>[一-鿿]{{2,4}}?)(?:在)?(?P<事>[一-鿿0-9]{{1,12}}?)(?:以前|之前)(?P<持>(?:就|只)?有{數}.*)', 句)):
            if (讀者.讀人物稱謂(m['主']) or m['主'] in 前人們 or _像人名(m['主'], 讀者)) and (not _jieba虛詞字(m['主'])):
                出.append(m['主'] + m['持'])
                if re.search(數, m['事']) and _核心動詞開頭(m['事'], 讀者):
                    出.append(m['主'] + m['事'])
                continue
        if k + 1 < len(子句們) and (m := re.fullmatch('(?:在)?(?P<事>.+?)(?:以前|之前)', 句)) and re.search(f'有{數}', 子句們[k + 1]):
            出.append(子句們[k + 1])
            if re.search(數, m['事']):
                出.append(m['事'])
            跳.add(k + 1)
            continue
        if k and (m := re.fullmatch(f'(?P<主>他|她)(?P<持>(?:原本|本來|原來|一開始)有{數}.*)', 句)):
            人們 = list(dict.fromkeys(前人們))
            if len(人們) == 1:
                出.append(人們[0] + m['持'])
                continue
        出.append(句)
    return 出

def _jieba虛詞字(片):
    return bool(re.search('[的了著過也又再都就才先後要會能可把被從往向到在給有是不沒之前以]', 片))

def _像人名(片, 讀者):
    try:
        return 讀者.角色姓名(片) == 片 and (not _jieba虛詞字(片))
    except ValueError:
        return False

def 時間背景句(子句們, 讀者):
    數 = f'(?:[0-9]+|[{數字}])'
    物們 = {m[1][:k] for 子 in 子句們 for m in re.finditer(f'{數}(?:{讀者.量詞片})([一-鿿]{{1,4}})', 子) for k in (2, 3, 4) if len(m[1]) >= k}
    題中人 = {子[:n] for 子 in 子句們 if (n := 句首人長(子, 讀者))}
    for 子 in 子句們:
        for n in (3, 2):
            片 = 子[:n]
            try:
                if 讀者.角色姓名(片) == 片 and any((片 in 別 for 別 in 子句們 if 別 != 子)):
                    題中人.add(片)
                    break
            except ValueError:
                pass

    def 有轉移詞(句):
        式們 = [讀者.得失詞形['得'].pattern, 讀者.得失詞形['失'].pattern, 讀者.數量詞形['給予'].pattern, 讀者.取出概念詞, 讀者.放入概念詞]
        return any((re.search(式, 句) for 式 in 式們 if 式)) or bool(re.search('借|給|拿|送|買|賣|收|偷|搶|換|分', 句))

    def 有量(句):
        句 = re.sub(f'(?:[0-9]+|[{數字}幾半])(?:個)?(?:早上|上午|中午|下午|晚上|小時|鐘頭|分鐘|天|星期|禮拜|月|年|會兒)', '', 句)
        return bool(re.search(f'[0-9幾]|多少|一半|全部|一些|{數}(?:{讀者.量詞片})', 句))

    def 有人(句):
        return any((人 in 句 for 人 in 題中人)) or any(((稱 := 讀者.讀人物稱謂(句[i:i + n])) and 稱.get('原文') == 句[i:i + n] for i in range(len(句)) for n in (2, 3) if i + n <= len(句)))

    def 是背景(句, k=1):
        if re.fullmatch('(?:在)?(?:這|此)(?:之後|以後)|後來|接著|然後|之後', 句):
            return True
        if re.fullmatch('(?:在)?(?:這|此)(?:之前|以前)|更早(?:以前|之前)?|以前|很久以前', 句):
            return k == 0
        if k == 0 and re.fullmatch('在[一-鿿]{1,10}?(?:之前|以前|前)', 句) and (not 有量(句)) and (not 有人(句)):
            return True
        if re.search('[被把]', 句) or re.search(f'第(?:[0-9]+|[{數字}])(?:次|個|件)', 句):
            return False
        句 = re.sub('^(?:在|經過|過了)(?=[一-鿿]{1,12}(?:的時候|時|之後|以後|後)$)', '', 句)
        if not (re.fullmatch('[一-鿿]{1,14}?(?:的時候|時|那天|當天|那年|期間|之後|以後|後)', 句) and (not 有量(句))) or 有人(句):
            return False
        if not _有核心動詞(句, 讀者):
            return True
        if re.search('[完好]([一-鿿]{1,4})(?:之後|以後|後)$', 句) and (not any((物 in 句 for 物 in 物們))):
            return True
        if 有轉移詞(句):
            return False
        return not 有人(句) and (not any((物 in 句 for 物 in 物們))) and (not re.search('[完光掉](?:的時候|時|之後|以後|後)$', 句))

    def 是人(片):
        try:
            讀者.角色姓名(片)
            return True
        except ValueError:
            return bool(讀者.讀人物稱謂(片))

    def 下句人開頭(k):
        return k + 1 < len(子句們) and (any((是人(子句們[k + 1][:n]) for n in (2, 3))) or bool(re.match(f'[一-鿿]{{1,6}}?(?:裡面|裡|上面|上|內|中|下)(?:原本|本來|原來|一開始)?(?:有|{_擺狀式})', 子句們[k + 1])))

    def 首段背景(k, 句):
        if not (k == 0 and len(句) <= 10 and (not 有量(句)) and (not 是人(句)) and (not 有人(句)) and 下句人開頭(k) and ('有' not in 句)):
            return False
        return not _有核心動詞(句, 讀者) or (not 有轉移詞(句) and (not any((物 in 句 for 物 in 物們))) and (not re.search('[完光掉]$', 句)))
    留 = [句 for k, 句 in enumerate(子句們) if not (是背景(句, k) or 首段背景(k, 句))]
    return 留 if 留 else 子句們

def 時間背景段略(文字, 讀者):
    段們 = re.split('([，。,])', 文字)
    if (空m := re.fullmatch('(?:在)?(?:空空的|空著的|空的|一個空的|原本空著的)(?P<處>[一-鿿]{1,6}?)(?P<尾>裡面|裡|上面|上|內)', 段們[0])) and (問量 := re.search(f'(?:幾|多少)(?P<量>{讀者.量詞片})(?P<物>[一-鿿]{{0,6}})[？?]?$', 段們[-1])):
        段們[0] = f"{空m['處']}{空m['尾']}原本有0{問量['量']}{問量['物']}"
    段們 = [re.sub('^在[一-鿿]{1,6}?(?:裡面|裡|上|中|那裡|那邊)(?=[他她])', '', 段) if i % 2 == 0 else 段 for i, 段 in enumerate(段們)]
    段們 = [re.sub('^(?:在)?(?:這|此|那)(?:之後|以後)(?=[一-鿿])', '', 段) if i % 2 == 0 else 段 for i, 段 in enumerate(段們)]

    def _純敘述(段):
        return bool(段) and (not re.search(f'[0-9{數字}]|幾|些|全|都|光|剩|比|倍|每|一樣|同樣|一半|沒|所有|多少|拿到|收到|分到|得到|領到|第', 段)) and (not re.search('[給送借拿買賣收吃用花丟掉走來進出放搬倒裝存還換分交付撿摘採賺贏輸發幫領塞贈捐寄]', 段)) and (not _有核心動詞(段, 讀者))
    if len(段們[0::2]) >= 3:
        新 = [段們[i] + 段們[i + 1] for i in range(0, len(段們) - 1, 2) if i == 0 or not _純敘述(段們[i])]
        段們 = re.split('([，。,])', ''.join(新) + 段們[-1])
    文字 = ''.join(段們)
    內容 = 段們[0::2]
    if len(內容) < 3:
        return 文字
    已知 = 內容[:-1]
    留 = 時間背景句([段 for 段 in 已知 if 段], 讀者)
    if len(留) == len([段 for 段 in 已知 if 段]):
        return 文字
    留集 = list(留)
    新形 = re.compile('(?:在)?(?:這|此)(?:之後|以後|之前|以前)|後來|接著|然後|之後|更早(?:以前|之前)?|以前|很久以前|(?:在|經過|過了)[一-鿿]{1,12}|[一-鿿]{1,4}[完好][一-鿿]{1,4}(?:之後|以後|後)')
    出 = []
    for i in range(0, len(段們) - 1, 2):
        段, 標 = (段們[i], 段們[i + 1])
        if 段 and 留集 and (留集[0] == 段):
            留集.pop(0)
            出.append(段 + 標)
        elif 段 and (not 新形.fullmatch(段)):
            出.append(段 + 標)
    return ''.join(出) + 段們[-1]

def 時間子句(句, 讀者):
    m = re.match('(?:[一-鿿]{1,4}(?:的時候|時)|下課(?:後|時)?|放學(?:後)?|停下來|回家(?:後)?|到家(?:後)?)(?:以後|後)?，?', 句)
    尾 = 句[m.end():] if m else 句
    尾 = re.sub('^(?:又|再|也)?自己', lambda x: x[0].replace('自己', ''), 尾)
    if 尾 != 句 and 尾 and _有核心動詞(re.sub('^(?:又|再|也)', '', 尾), 讀者) and (not re.match('[他她我你]', 尾)):
        try:
            讀者.角色姓名(尾[:2])
            return 句
        except ValueError:
            return 尾
    return 句

def 原本沒有(句, 子句們, 讀者):
    m = re.fullmatch('(?P<主>.+?)(?:原本|本來|原來|一開始)?沒有(?P<物>[一-鿿]{1,6})', 句)
    if not m or re.search('[0-9]', 句):
        return 句
    數 = f'(?:[0-9]+|[{數字}])'
    for 子 in 子句們:
        if (n := re.search(f"{數}(?P<量>{讀者.量詞片})(?:{re.escape(m['物'])})?", 子)) and 子 != 句:
            return f"{m['主']}原本有0{n['量']}{m['物']}"
    return 句

def _核心動詞開頭(片, 讀者):
    片 = re.sub('^(?:又|再|也)', '', 片)
    給式 = _給予式(讀者)
    return bool(_取得長(讀者, 片) or _失去長(讀者, 片) or (給式 and 給式.match(片)) or (讀者.取出概念詞 and re.match(f'(?:{讀者.取出概念詞})', 片)))
擺放字 = '放擺插掛貼吊疊堆盛裝種養冰泡排停'
_擺狀式 = f'[{擺放字}收躺坐住游關載](?:著|了)|擺放著|放置著'

def 處所主題句(句們, 讀者):
    數 = f'(?:[0-9]+|[{數字}])'
    出 = []
    for 句 in 句們:
        人在 = re.match(f'(?P<人>[一-鿿]{{1,4}}?)(?:又|再|也)?在(?P<處>[一-鿿]{{1,6}}?)(?P<尾>裡面|裡|上面|上|內|中)(?P<時>原本|本來|原來|一開始)?(?P<V>{_擺狀式})(?={數})', 句)
        if not 出:
            if 人在 and (讀者.讀人物稱謂(人在['人']) or _像人名(人在['人'], 讀者)):
                句 = 句[人在.start('處'):]
            句 = re.sub(f'^([一-鿿]{{1,6}}?)(?:早上|上午|中午|下午|晚上)(?=(?:原本|本來|原來|一開始)?(?:有|{_擺狀式}){數})', '\\1', 句)
        if (not 出 or re.search('原本|本來|原來|一開始|著', 句)) and (擺m := re.match(f'^(?P<處>[一-鿿]{{1,6}}?(?:裡面|裡|上面|上|中|門口|邊)?)(?P<時>原本|本來|原來|一開始)?(?:{_擺狀式})(?={數})', 句)) and (not re.search('[又再也還在]', 擺m['處'])) and (not 讀者.讀人物稱謂(擺m['處'])):
            句 = 擺m['處'] + (擺m['時'] or '') + '有' + 句[擺m.end():]
        if (m := re.match(f'(?P<前>(?:後來|接著|然後)?(?:又|再)?)被(?P<餘>[一-鿿]{{2,8}}?了?{數}.*)', 句)):
            import jieba.posseg as 切
            for k in range(min(4, len(m['餘']) - 2), 0, -1):
                施, 尾 = (m['餘'][:k], m['餘'][k:])
                詞 = list(切.cut(施))
                if (len(詞) == 1 and 詞[0].flag[:1] in 'nx' or 讀者.讀人物稱謂(施)) and re.match(f'[一-鿿]{{1,4}}?了?{數}', 尾):
                    句 = m['前'] + 尾
                    break
            else:
                if re.match(f'[一-鿿]{{1,4}}?了?{數}', m['餘']):
                    句 = m['前'] + m['餘']
        出.append(句)
    return 出

def _有核心動詞(片, 讀者):
    給式 = _給予式(讀者)
    return any((_取得長(讀者, 片[k:]) or _失去長(讀者, 片[k:]) or (給式 and 給式.match(片, k)) for k in range(len(片))))

def _去句首人(句, 讀者):
    for n in (3, 2):
        片 = 句[:n]
        稱 = 讀者.讀人物稱謂(片)
        if 稱 and 稱.get('原文') == 片 or (re.match('從|[一-鿿](?:出|走|下)', 句[n:]) and (not re.search('[0-9]', 片))):
            try:
                if 稱 or 讀者.角色姓名(片) == 片:
                    return 句[n:]
            except ValueError:
                pass
    return 句

def 前置動作略(句, 讀者, 子句們=()):
    if 句首人長(句, 讀者) or re.match('[他她]', 句):
        return 句
    for i in range(1, min(11, len(句) - 2)):
        前, 後 = (句[:i], 句[i:])
        if re.search('[0-9]|給|送|借|賣|被|把|有|跟|和|與|他|她|向|從', 前):
            return 句
        if _核心動詞開頭(後, 讀者) and re.search('[0-9一二兩三四五六七八九十]', 後[:8]):
            if re.fullmatch('(?:又|再|也|還|先|就|都|後來|接著|然後)+', 前):
                return 句
            核 = re.sub('(?:又|再|也|還|先|就|都|多)+$', '', 前)
            核 = re.sub('^(?:後來|然後|接著|之後|最後|早上|上午|中午|下午|傍晚|晚上|週末|今天|昨天|明天|下課後|放學後)+', '', 核)
            if not 核:
                return 句
            if re.search('打算|想|要|準備|計畫|預計|決定', 核) or any((any((核[i:i + n] in 別 for 別 in 子句們 if 別 != 句)) or ((稱3 := 讀者.讀人物稱謂(核[i:i + n])) and 稱3.get('原文') == 核[i:i + n]) for i in range(len(核)) for n in (2, 3) if i + n <= len(核))):
                return 句
            稱 = 讀者.讀人物稱謂(核)
            if 稱 and 稱.get('原文') == 核 or any((核 in 別 for 別 in 子句們 if 別 != 句)):
                return 句
            if len(核) <= 3 and (not re.search('(?:來|去|下|出)$', 核)):
                return 句
            if any(((稱2 := 讀者.讀人物稱謂(核[:n])) and 稱2.get('原文') == 核[:n] for n in (2, 3))) or 複合角色名(核, 讀者):
                return 句
            return 後
    return 句

def 同句拆事件(句, 讀者):
    數 = f'(?:[0-9]+|[{數字}])'
    m = re.fullmatch(f'(?P<甲>.*?{數}(?:{讀者.量詞片})[^\\W\\d又再後、然接]{{0,6}}?)(?:(?:以後|之後|後)(?:、|然後|接著|又|再)?|、|然後|接著|又|再)(?P<乙>[^0-9]*?{數}.*)', 句)
    if not m or not (_有核心動詞(m['甲'], 讀者) and _有核心動詞(m['乙'], 讀者)):
        return [句]
    return [m['甲'], *同句拆事件(m['乙'], 讀者)]
_擺放詞 = '補進|補到|放進|放回|放到|放在|放入|加進|加到|裝進|裝到|倒進|收進'

def 取得補進(句, 其他句, 讀者):
    數 = f'(?:[0-9]+|[{數字}])'
    m = re.fullmatch(f'(?P<前>.*?{數}(?:{讀者.量詞片})[^\\W\\d]{{0,6}}?)(?:{_擺放詞})(?P<處>[^\\W\\d]{{1,6}}?)(?:裡面|裡|中|上)?(?:去|來)?', 句)
    if not m or re.search('從[^，那這]{1,8}?(?:裡|中|上)', m['前']):
        return 句
    前 = m['前']
    if not any((_取得長(讀者, 前[k:]) for k in range(len(前)))):
        return 句
    處 = m['處']
    if any((處 in 子 for 子 in 其他句)):
        raise ValueError('取得後補進的地方另有存量：跟持有者是不是同一處待確認')
    return 前

def _尾是人(尾, 讀者):
    if 句首人長(尾, 讀者) or any((讀者.讀人物稱謂(尾[:k]) for k in (2, 3))):
        return True
    import jieba.posseg as 切
    首 = next(iter(切.cut(尾)), None)
    return bool(首) and 首.flag.startswith('nr') and (2 <= len(首.word) <= 3)

def 把字給予(句, 讀者):
    數 = f'(?:[0-9]+|[{數字}])'
    if re.search(讀者.平分動詞, 句):
        return 句
    給式 = _給予式(讀者)
    if 給式 and (m := re.fullmatch(f'(?P<A>[^把，]*?)(?<![每0-9一二兩三四五六七八九十])把(?:其中|自己的)?(?P<量>{數}(?:{讀者.量詞片})[^\\W\\d給]{{0,6}}?)(?P<動>{給式.pattern})了?(?P<收>(?:[0-9]+|[{數字}])?(?:個|位|名)?[^\\W\\d]{{1,5}})', 句)):
        if not (m['量'] and 給式.fullmatch(m['量'][-1] + m['動'])):
            try:
                讀者.角色姓名(m['收'])
                return f"{m['A']}{m['動']}{m['收']}{m['量']}"
            except ValueError:
                if 讀者.讀人物稱謂(m['收']) or (getattr(讀者, '_辨認無名群', None) and 讀者._辨認無名群(m['收'])):
                    return f"{m['A']}{m['動']}{m['收']}{m['量']}"
    if (m := re.fullmatch(f'(?P<A>[^把，]*?)(?<![每0-9一二兩三四五六七八九十])把(?:其中)?(?P<餘>{數}(?:{讀者.量詞片})[^\\W\\d從到進]+)', 句)):
        餘 = m['餘']
        for k in range(max(0, len(餘) - 5), len(餘)):
            量, 動 = (餘[:k], 餘[k:])
            if not re.search(讀者.處所動作詞, 動) and (長 := _失去長(讀者, 動 + 量)) and (長 >= len(動.rstrip('了'))):
                return f"{m['A']}{動.rstrip('了')}了{量}"
    return 句

def 後置收者(句, 讀者):
    if re.search(讀者.平分動詞, 句):
        return 句
    數 = f'(?:[0-9]+|[{數字}])'
    if not (m := re.fullmatch(f'(?P<前>.+?)了?(?P<量>{數}(?:{讀者.量詞片})[^\\W\\d給]{{0,6}}?)給(?P<收>[^\\W\\d]{{1,5}})', 句)):
        return 句
    try:
        讀者.角色姓名(m['收'])
    except ValueError:
        if not 讀者.讀人物稱謂(m['收']):
            return 句
    給式 = _給予式(讀者)
    前 = re.sub('了$', '', m['前'])
    for s in range(len(前)):
        動, 全 = (前[s:], 前[s:] + '了' + m['量'])
        if _取得長(讀者, 全) in (len(動), len(動) + 1) or (給式 and (g := 給式.match(全)) and (g.end() in (len(動), len(動) + 1))):
            return f"{前[:s]}送給{m['收']}{m['量']}"
    return 句

def 容器動作改寫(句, 其他句, 讀者):
    數 = f'(?:[0-9]+|[{數字}])'
    量片 = f'{數}(?:{讀者.量詞片})[^\\W\\d到進入在從]*?'
    方位 = '(?:裡面|裡|上面|上|中|內)'
    改 = None
    if 讀者.放入概念詞 and (m := re.fullmatch(f'(?P<A>[^把從，]*?)(?:又|再|也)?(?:把(?P<量>{量片})(?:{讀者.放入概念詞}|放|擺)了?(?:進去|進|到|入|在)?|(?:{讀者.放入概念詞}|放|擺)了?(?P<量二>{量片})(?:到|進|在))(?P<X>[一-鿿]{{1,6}}?){方位}', 句)):
        改 = m['A'] + '失去了' + (m['量'] or m['量二'])
    elif 讀者.取出概念詞 and (m := re.fullmatch(f'(?P<A>[^把從，]*?)(?:又|再|也)?從(?P<X>[一-鿿]{{1,6}}?){方位}?(?:{讀者.取出概念詞})了?(?P<量>{量片})', 句)):
        if re.search(_擺放詞, m['量']):
            raise ValueError('從容器取出又擺到別處：持有者帳有沒有變待確認')
        改 = m['A'] + '收到了' + m['量']
    if not 改 or not (讀者.是存放處(m['X']) or 讀者.是容器(m['X'])) or any((m['X'] in 別 for 別 in 其他句)):
        return 句
    移動註[改] = ('放入' if '失去了' in 改 else '取出', m['X'])
    return 改
移動註 = {}
_家人稱謂 = ('哥哥', '姐姐', '姊姊', '弟弟', '妹妹', '爸爸', '媽媽', '爺爺', '奶奶', '外公', '外婆', '叔叔', '阿姨', '伯伯', '舅舅', '姑姑', '寶寶', '老師', '先生', '小姐', '太太', '公公', '婆婆')

def 複合角色名(詞, 讀者):
    if 句首人長(詞, 讀者) != len(詞):
        return None
    if not any((詞.endswith(稱) for 稱 in _家人稱謂)):
        for k in range(min(4, len(詞) - 2), 1, -1):
            if _身分加人名(詞[:k], 詞[k:], 讀者):
                return 詞[k:]
    return 詞

def _身分加人名(前, 後, 讀者):
    import jieba.posseg as 切
    return 2 <= len(後) <= 3 and (not 讀者.讀人物稱謂(後)) and _可當人名(後, 讀者) and (not any((w.flag[:1] in 'vpdc' for w in 切.cut(後)))) and (讀者.讀人物稱謂(前) or 前.endswith(('師', '長', '生', '員')) or _jieba名詞(前, ('n',)) or any((前.endswith(稱) and 1 <= len(前) - len(稱) <= 2 and _jieba名詞(前[:-len(稱)]) and (not 讀者.讀人物稱謂(前[:-len(稱)])) for 稱 in _家人稱謂)))

def 句首人長(文, 讀者, 接=None):
    if (m := re.match('人物(?:集合)?[甲乙丙丁戊己庚辛壬癸]', 文)):
        if not 接 or 接(m.end()):
            return m.end()
    for 長 in range(min(7, len(文)), 2, -1):
        片 = 文[:長]
        if re.search('[的之和與跟及給把被從向他她我你]', 片) or (接 and (not 接(長))):
            continue
        for 稱 in _家人稱謂:
            前 = 片[:-len(稱)]
            if 片.endswith(稱) and 1 <= len(前) <= 3 and (not 讀者.讀人物稱謂(前)) and _jieba名詞(前):
                return 長
        for k in range(min(4, 長 - 2), 1, -1):
            if _身分加人名(片[:k], 片[k:], 讀者):
                return 長
    return 0

def _jieba名詞(詞, 標=('n', 'ng', 'nr', 'nz')):
    import jieba.posseg as 切
    詞們 = list(切.cut(詞))
    return len(詞們) == 1 and 詞們[0].flag in 標

def 被字翻轉(句, 讀者):
    數 = f'(?:[0-9]+|[{數字}])'
    if not (m := re.fullmatch(f'(?P<A>[^被]*?)(?:又|再|也)?被(?P<後>.+)', 句)):
        return 句
    A, 物前 = (m['A'], '')
    if '的' in A:
        A, 物前 = A.rsplit('的', 1)
    後 = m['後']
    for 長 in range(0, 5):
        B, 餘 = (後[:長], 後[長:])
        if 長 and (not (B in ('他', '她') or 讀者.讀人物稱謂(B) or _可當人名(B, 讀者))):
            continue
        if not (v := re.match(f'(?P<V>[一-鿿]{{1,3}}?)了?(?P<量>{數}(?:{讀者.量詞片}).*)', 餘)):
            continue
        V = v['V']
        if _給予式(讀者).fullmatch(V) or V in ('送', '發', '發給'):
            動 = '收到了'
        elif 讀者._得失概念(讀者.字典.get(V, {})) in ('得', '失') or re.fullmatch(f'{讀者.取出概念詞}', V) or re.fullmatch('[一-鿿](?:走|掉)', V):
            動 = '失去了'
        else:
            continue
        量 = v['量'] + (物前 if re.fullmatch(f'{數}(?:{讀者.量詞片})', v['量']) else '')
        return A + 動 + 量
    return 句

def _可當人名(片, 讀者):
    try:
        return 讀者.角色姓名(片) not in (None, '')
    except ValueError:
        return False

def 拆子句(句, 讀者):
    句 = 讀者.去數字空白(句)
    數 = f'(?:[0-9]+|[{數字}])'
    量 = f'(?:(?:{讀者.量詞片})|{_多字單位(讀者)})'
    if (m := re.fullmatch(f'(.*?(?:付|支付)(?:了|給)?(?:了)?(?:[一-鿿]{{0,3}}?)(?:(?:[0-9]+|[一二兩三四五六七八九十])張)?{數}元(?:的)?(?:鈔票|紙鈔|紙幣|現金)?)(?:又|再|才|就)?((?:買|購買).+)', 句)):
        前主 = re.sub('(?:先)?(?:付|支付).*$', '', m[1])
        前去 = 讀者.略過狀語(讀者.略過時間(前主))
        try:
            主名 = 讀者.角色姓名(前去) if 前去 else None
        except ValueError:
            try:
                主名 = 讀者.角色姓名(re.sub('(?:先|剛|才|又|再|也)+$', '', 前去)) if 前去 else None
            except ValueError:
                主名 = None
        if not 主名:
            首 = _句首主詞(前主, 讀者)
            主名 = 首[0] if 首 else ''
        後 = 主名 + m[2]
        return [m[1], *拆子句(後, 讀者)]
    if (m := re.fullmatch(f'(.*?(?:付|支付)(?:了|給)?(?:了)?(?:[一-鿿]{{0,3}}?)(?:(?:[0-9]+|[一二兩三四五六七八九十])張)?{數}元(?:的)?(?:鈔票|紙鈔|紙幣|現金)?)(?:並|而且|然後)?((?:老闆|店員|收銀員)?找(?:回|給|了).*)', 句)):
        return [m[1], *拆子句(m[2], 讀者)]
    if (m := re.fullmatch(f'(.+?{數}{量}[一-鿿]+?)[（(]?((?:每一?|一){量}{數}元)[）)]?', 句)):
        if re.search('買|購', m[1]):
            return [*拆子句(m[1], 讀者), m[2]]
    關 = 讀子句(句, 讀者)
    if 關 and 關['概念'] == '擁有' and 關['槽'].get('主') and isinstance((內容 := 關['槽'].get('內容')), str):
        主 = 關['槽']['主']
        if (首 := re.match(f'{數}{量}', 內容)) and re.search(f'{數}', 內容[首.end():]):
            for 切 in range(首.end(), len(內容)):
                持, 中, 後 = (內容[:切], '', 內容[切:])
                if (地 := re.fullmatch(f'({數}{量}[一-鿿]{{0,6}}?)((?:去|到)[一-鿿]{{1,6}})', 持)):
                    持, 中 = (地[1], 地[2])
                elif not re.fullmatch(f'{數}{量}[一-鿿]{{0,6}}', 持):
                    continue
                if (後關 := 讀子句(主 + 後, 讀者)) and 後關['概念'] in ('移轉', '給') and (後關['槽'].get('主') == 主):
                    return [句[:len(句) - len(內容)] + 持, *拆子句(主 + 後, 讀者)]
    if not (得失向(關) and 關.get('剩')):
        return [句]
    剩 = 關['剩']
    if 關['槽'].get('單位') == '元' and re.match(f'{數}元(?:去[一-鿿]{{1,4}}?)?(?:買|購買|買進)了?{數}{量}', 剩):
        return [句]
    項式 = re.compile(f'({數}{量}(?:(?:每{量}|單價|一{量})?{數}元的)?(?![0-9])[一-鿿A-Za-z]{{1,8}}?)(?:[和及與、](?={數}{量})|(?={數}{量})|$)')
    項們, 位 = ([], 0)
    while 位 < len(剩) and (項 := 項式.match(剩, 位)) and (項.end() > 位):
        項們.append(項[1])
        位 = 項.end()
    if len(項們) < 2 or 位 != len(剩) or any((項.endswith(('了', '又')) for 項 in 項們)):
        return [句]
    前綴 = 句[:len(句) - len(剩)]
    return [前綴 + 項 for 項 in 項們]

def 包裝換算(關, 問單位, 讀者):
    包 = 關['槽'].get('包裝')
    if not 包:
        return None

    def 數(字):
        return int(字) if 字.isdecimal() else 讀者.量詞數字.get(字)
    外數, 內數 = (數(關['槽']['量']), 數(包[0]))
    if 問單位 == 包[1] and 外數 is not None and (內數 is not None):
        return f"{外數 * 內數}{包[1]}{關['槽']['物'] or ''}"
    if 問單位 == 關['槽']['單位']:
        return f"{關['槽']['量']}{關['槽']['單位']}{關['槽']['物'] or ''}"
    raise ValueError('包裝規格與所求單位對不上')

def _jieba():
    if 'jieba' not in _快:
        try:
            import logging
            import jieba
            import jieba.posseg
            jieba.setLogLevel(logging.WARNING)
            _快['jieba'] = jieba.posseg
        except ImportError:
            _快['jieba'] = None
    return _快['jieba']

def 實形(子句, 讀者):
    文 = 讀者.略過時間(讀者.去數字空白(子句))
    _快.pop('卡', None)
    if (詞們 := 詞性(文, 讀者)):
        return ' '.join((性 for _, 性, _, _ in 詞們)) + '｜（切得完，句型對不上）'
    if (卡 := _快.get('卡')) and 卡[0] == 文:
        _, 詞們, 位 = 卡
        字 = 文[位:位 + 1]
        類 = '數' if re.match(f'[0-9{數字}]', 字) else '漢' if re.match('[一-鿿]', 字) else '符'
        形 = (' '.join((性 for _, 性, _, _ in 詞們)) or '（開頭）') + f' 卡〔{類}〕'
        if 類 == '漢':
            形 += 卡住原因(文, 位, 詞們[-1][1] if 詞們 else None, 讀者)
        return 形
    for 長 in range(len(文) - 1, 0, -1):
        if (詞們 := 詞性(文[:長], 讀者)):
            卡 = 文[長]
            類 = '數' if re.match(f'[0-9{數字}]', 卡) else '漢' if re.match('[一-鿿]', 卡) else '符'
            形 = ' '.join((性 for _, 性, _, _ in 詞們)) + f' 卡〔{類}〕'
            if 類 == '漢':
                形 += 卡住原因(文, 詞們[-1][3], 詞們[-1][1], 讀者)
            return 形
    return '（開頭就切不了）'

def 卡住原因(文, 位, 前性, 讀者):
    切 = _jieba()
    段 = re.match('[一-鿿]+', 文[位:])
    if not 切 or not 段:
        return '｜卡段：—｜卡住原因：沒裝 jieba 或卡段不是漢字'
    詞們 = list(切.cut(段[0]))
    序 = ' '.join((w.flag for w in 詞們))
    給式, 認式 = (_給予式(讀者), _認知式(讀者))

    def 核心在(j):
        j += len(m[0]) if (m := re.match('(?:也|又|還|都)?(?:不|沒有|沒|未)', 文[j:])) else 0
        return bool(給式 and 給式.match(文, j) or (認式 and 認式.match(文, j)) or _失去長(讀者, 文[j:]) or _取得長(讀者, 文[j:]))

    def 回(因):
        return f'｜卡段：{序}｜卡住原因：{因}'
    if 前性 is None:
        首 = 詞們[0].flag if 詞們 else '—'
        return 回(f'開頭主詞沒認出（jieba 首詞 {首}' + ('，是人名但名後接不上' if 首.startswith('nr') else '') + '）')
    if 前性 not in ('人', '代', '副'):
        return 回(f'前一詞是「{前性}」（退路只接在人／代／副後）')
    界, 累 = ({0}, 0)
    for w in 切.cut(文):
        累 += len(w.word)
        界.add(累)
    if 位 not in 界:
        return 回('擋：非詞界')
    長 = 0
    for w in 詞們:
        if w.flag.startswith('nr'):
            return 回('擋：含人名')
        if w.flag.startswith('r'):
            return 回('擋：含代詞')
        if 讀者.讀人物稱謂(w.word):
            return 回('擋：含稱謂')
        if (m := re.search('[的之和與跟及給他她我你們幫替為代從向被把讓叫對那這比]|手上|手中|身上', w.word)):
            return 回(f'擋：含「{m[0]}」')
        長 += len(w.word)
        if 長 > 8:
            return 回('擋：修飾段超過 8 字')
        if 核心在(位 + 長):
            飾 = 文[位:位 + 長]
            if any((讀者.讀人物稱謂(飾[a:b]) for a in range(len(飾)) for b in range(a + 2, min(len(飾), a + 4) + 1))):
                return 回('擋：含稱謂（子片段）')
            return 回('退路接得上（應已讀；若仍拒，是句型對不上）')
    if any((w.flag.startswith('v') for w in 詞們)):
        return 回('核心動詞無方向（段裡有 jieba 動詞，但字典沒給／得／失方向）')
    return 回('後面找不到核心動詞')

def 診斷(子句, 讀者):
    文 = 讀者.略過時間(讀者.去數字空白(子句))
    數量式 = re.compile(f'(?<!第)([0-9]+|[{數字}]|幾)((?:{讀者.量詞片})|{_時段單位(讀者)}|{_多字單位(讀者)})')
    裸數式 = re.compile('(?<!第)[0-9]+')
    每式 = re.compile(f'每(?:(?:{讀者.量詞片})|{_時段單位(讀者)}|{_多字單位(讀者)}|人|位)')
    給式, 認式, 持式 = (_給予式(讀者), _認知式(讀者), _持有式(讀者))
    形, 原們, i, n = ([], [], 0, len(文))

    def 記(性, 字):
        if 性 == '名' and 形 and (形[-1] == '名'):
            原們[-1] += 字
        else:
            形.append(性)
            原們.append(字)
    while i < n:
        if (m := 每式.match(文, i)):
            記('每', m[0])
            i = m.end()
            continue
        if (m := 數量式.match(文, i)):
            記('數', m[1])
            記('量', m[2])
            i = m.end()
            continue
        if (m := 裸數式.match(文, i)):
            記('數', m[0])
            記('量?', '')
            i = m.end()
            continue
        if 文[i] == '了':
            記('了', '了')
            i += 1
            continue
        if 文[i] in '，、和及與的':
            記('虛', 文[i])
            i += 1
            continue
        比 = [(性, m.end() - i) for 性, 式 in (('給', 給式), ('認', 認式), ('有', 持式)) if 式 and (m := 式.match(文, i))]
        比 += [(性, 長) for 性, 長 in (('失', _失去長(讀者, 文[i:])), ('得', _取得長(讀者, 文[i:]))) if 長]
        if 比:
            性, 長 = max(比, key=lambda x: x[1])
            記('動' + 性, 文[i:i + 長])
            i += 長
            continue
        if (長 := _副詞長(讀者, 文[i:])):
            記('副', 文[i:i + 長])
            i += 長
            continue
        for 長 in (3, 2):
            片 = 文[i:i + 長]
            if len(片) != 長:
                continue
            是人 = bool(讀者.讀人物稱謂(片))
            if not 是人 and i == 0:
                後 = 文[i + 長:]
                接得上 = bool(後[:1] in tuple('跟和與在把從向給也又都還再') or _副詞長(讀者, 後) or _失去長(讀者, 後) or _取得長(讀者, 後) or any((式 and 式.match(後) for 式 in (給式, 認式, 持式))) or re.match('[一-鿿]{1,2}了(?:[0-9]|[一二兩三四五六七八九十])', 後))
                try:
                    讀者.角色姓名(片)
                    是人 = 接得上 and (片 not in 讀者.字典 or 讀者.字典[片].get('名詞') == '人')
                except ValueError:
                    pass
            if 是人:
                記('人', 片)
                i += 長
                break
        else:
            if 文[i] in '他她我你':
                記('人', 文[i])
                i += 1
            else:
                記('名', 文[i])
                i += 1
    未知動 = None
    切 = _jieba()
    新形 = []
    for k, 性 in enumerate(形):
        if 性 != '名':
            新形.append(性)
            continue
        if 切:
            片們 = [(w.word, w.flag) for w in 切.cut(原們[k])]
            for 詞, 旗 in 片們:
                if 旗.startswith('v') and (not 未知動):
                    未知動 = 詞
                新 = '動?' if 旗.startswith('v') else '名'
                if not (新 == '名' and 新形 and (新形[-1] == '名')):
                    新形.append(新)
        elif k + 2 < len(形) and 形[k + 1] == '了' and (形[k + 2] == '數'):
            未知動 = 原們[k][-2:] if 原們[k][-2:] in 讀者.字典 else 原們[k][-1:]
            新形 += ['名', '動?'] if len(原們[k]) > len(未知動) else ['動?']
        else:
            新形.append('名')
    形 = 新形
    形文 = ' '.join(形)
    動們 = [性 for 性 in 形 if 性.startswith('動') and 性 != '動?']
    數個 = 形.count('數')
    if '每' in 形:
        子類 = '每量句'
    elif '量?' in 形:
        子類 = '數量後的量詞不認得'
    elif 數個 >= 2:
        子類 = '句中兩個以上數量'
    elif 未知動 and (not 動們):
        概 = set(讀者.字典.get(未知動, {}).get('詞庫', {}).get('概念候選', []))
        if 概 & {'容器進入', '容器取出'}:
            子類 = '核心動詞是放入／取出（人帳沒方向）'
        else:
            子類 = '核心動詞在字典但沒方向概念' if 未知動 in 讀者.字典 else '核心動詞不在字典'
    elif not 動們:
        子類 = '找不到核心動詞'
    elif 數個 == 0:
        子類 = '角色槽缺數量'
    elif 形[0] not in ('人', '副', '動給', '動失', '動得', '動有', '動認'):
        子類 = '角色槽缺持有者（主詞認不得）'
    else:
        子類 = '句型對不上'
    return (子類, 形文)

def _槽文(關):
    項 = [f"{k} {(v['原文'] if isinstance(v, dict) else v)}" for k, v in 關['槽'].items() if v not in (None, False, '')]
    if 關['修飾']:
        項.append(f"修飾 {'、'.join(關['修飾'])}")
    if 關['@']:
        項.append(f"時間 {關['@']}")
    return '，'.join(項)

def 標記行(關, 題文=None):
    欄 = []
    if 關['@']:
        欄.append(f"'時間（{關['@']}）'")
    欄.append(f"'{關['動']}（否定）'" if 關['否定'] else f"'{關['動']}'")
    欄 += [f"'{字}'" for 字 in 關['修飾'] if not re.fullmatch('不|沒有|沒|未', 字)]
    if 關['槽']['主']:
        欄.append(f"'人（{關['槽']['主']}）'")
    內 = 關['槽'].get('內容')
    欄.append(f"'內容（區間 {內['區間'][0]}-{內['區間'][1]}）'" if 內 else "'內容（待補）'")
    return "'認知' " + ' '.join(欄)

def 虛擬帳行們(關, 序, 主=None):
    人 = 主 or 關['槽']['主'] or '未名'
    名 = f"'虛擬帳（{關['動']}·{人}·E{序}）'"
    內 = 關['槽']['內容']
    行們 = [f"{名} '實現性（未發生）' '狀態（{關.get('虛擬狀態') or '未證實'}）'" + (f" '內容（區間 {內['區間'][0]}-{內['區間'][1]}）'" if 內 else " '內容（待補）'")]
    內關 = 內 and 內['關係']
    if 內關 and 內關['概念'] in ('給', '移轉'):
        槽 = 內關['槽']
        量 = f"'數量（{槽['量']}{槽['單位']}）' '物體（{槽['物'] or '待帶入'}）'"
        if 內關['概念'] == '給':
            行們.append(f"{名} '轉移' '來源（{槽['主'] or 人}）' '去向（{槽['收']}）' {量}")
        else:
            行們.append(f"{名} '物品{('減少' if 得失向(內關) == '失' else '增加')}' '人（{槽['主'] or 人}）' {量}")
        if 內關['預測'] or 關['動'] == '以為':
            行們.append(f"{名} '對照' '實際（待後文）'")
    return 行們

def 虛擬事件(關, 人, 物):
    內 = 關['槽']['內容'] and 關['槽']['內容']['關係']
    if not 得失向(內):
        return None
    槽 = 內['槽']
    return (槽['主'] or 人, '增加' if 得失向(內) == '得' else '減少', int(槽['量']) if 槽['量'].isdecimal() else None, 槽['單位'], 槽['物'] or 物)

def 前文帶入(槽名, 前文, *, 單位=None):
    if 槽名 == '主':
        if 前文['主'] is None:
            raise ValueError('省略主體缺前文')
        if len(前文['持有人']) >= 2:
            raise ValueError('省略主體有兩個以上平行持有人')
        return (前文['主'], 前文.get('主來源'))
    if 槽名 == '物':
        同 = [(物, 源) for (量詞, 物), 源 in 前文['物們'].items() if 量詞 == 單位]
        return 同[0] if len(同) == 1 else (None, None)
    if 槽名 == '處':
        if len(前文['處們']) != 1:
            raise ValueError('位置帳句型待確認')
        if 前文.get('有第二處'):
            raise ValueError('題中有第二個存放處，省略地點的事件不猜')
        處, = 前文['處們']
        return (處, 前文.get('處來源'))
    raise ValueError(f'前文帶入：不認得的槽 {槽名}')

def 讀處所句(原, 讀者, 狀態):
    r = 讀者
    數 = '(?P<數>[0-9]+|[一二兩三四五六七八九十])'
    量片 = f'{數}(?P<單位>{r.量詞片})(?P<物>(?:新)?[^\\W\\d到進從把裡內]+?)?'
    處片 = r.容器片式
    存量, 序 = (狀態['存量'], 狀態['序'])
    句 = re.sub('^(?:看到|看見)', '', r.略過狀語(r.略過時間(原)))
    句 = re.sub('^[一-鿿]{1,4}旁邊的', '', 句)
    if 序:
        句 = re.sub('^[一-鿿]{2,6}?(?:之後|以後|後|之前|以前|前|的時候|時)(?=[一-鿿]{0,5}?(?:從|在|又|再))', '', 句)
    帳處們0 = {位 for 位, 單, _ in 存量 if 單 != '位'}

    def _簡稱對得上(位0, 短):
        return 短 != 位0 and (位0.endswith(短) or (len(位0) >= 2 and 短 == 位0[-1] + '子'))
    if not re.search('別的|另一|另外一', 句):
        for 短m in list(re.finditer('(?<=從|在)(?P<短>[一-鿿]{1,4}?)(?=上面|上|裡面|裡|中|內)', 句))[::-1]:
            短 = 短m['短']
            對 = [位0 for 位0 in 帳處們0 if _簡稱對得上(位0, 短)]
            if 短 not in 帳處們0 and len(對) == 1 and (對[0] not in 句):
                句 = 句[:短m.start()] + 對[0] + 句[短m.end():]

    def 關(概念, **槽):
        return {'概念': 概念, '槽': 槽, '原文': 原}
    if (m := re.fullmatch(f"{處片.format(名='位')}(?:原本|本來|原來)?(?:只)?(?:已經)?(?:裝了|裝有|放著|原有|有){量片}", 句)) and (not (not r.是容器(m['位']) and r.是存放處(m['位']) and (not 序))):
        if 序 or (not r.是容器(m['位']) and (r.讀人物稱謂(m['位']) or not re.search('(?:裡面|裡|內)', 句))):
            raise ValueError('位置起始存量待確認')
        return 關('處有', 主=m['位'], 數=m['數'], 單位=m['單位'], 物片=m['物'], 猜=None)
    if not 序 and (起 := r.地點起始存量(句, 量片)):
        位, m = 起
        return 關('處有', 主=位, 數=m['數'], 單位=m['單位'], 物片=m['物'], 猜=m['動'] or '有')
    if (m := re.fullmatch(f'(?P<位>[一-鿿]{{1,6}}?)(?:裡面|裡|上面|上|內)?(?:原本|本來|原來)?(?:只)?有{r.位數式}(?:在[一-鿿]{{1,4}})?', 句)):
        if not r.是地點(m['位']) or 序:
            raise ValueError('位置起始存量待確認')
        return 關('人在處', 主=m['位'], 數=m['數'], 人類=m['人類'])
    if (m := r.批次帶式.fullmatch(句)):
        if 狀態['批次'] or 序:
            raise ValueError('位置帳批次待確認')
        return 關('批次帶', 數=m['數'], 每=m['每'], 單位=m['單位'], 物片=m['物'], 人類=m['人類'])
    if (m := re.fullmatch(f"(?:全部|都)(?:{r.放入概念詞})了?(?:一個)?(?:原本)?(?:空著的)?{處片.format(名='位')}", 句)):
        if not 狀態['批次'] or not r.是容器(m['位']):
            raise ValueError('位置帳批次待確認')
        return 關('批次放入', 處=m['位'])
    if (m := re.fullmatch('(?:旁邊)?(?:原本)?空著的(?P<位>[一-鿿]{1,5})什麼都沒有', 句)):
        if not r.是容器(m['位']):
            raise ValueError('空容器待確認')
        return 關('空容器', 處=m['位'])
    if re.fullmatch(f'[一-鿿]{{2,4}}?(?:{r.移動方式詞})?(?:來到|走到|到了)[一-鿿]{{1,6}}', 句) and (not re.search('[0-9]', 句)):
        人, 尾 = r._略人與方式(句)
        if 人 is not None and r.是地點(re.sub('^(?:來到|走到|到了)', '', 尾)):
            return 關('路過', 主=人)
    人, 尾 = r._略人與方式(句)
    帳處0 = {位 for 位, 單, _ in 存量 if 單 != '位'}

    def _對帳處(位):
        if not 位:
            return None
        if 位 in 帳處0:
            return 位
        短 = re.sub('(?:裡面|裡|內|中|上面|上|邊)$', '', 位)
        return next((c for c in 帳處0 if c == 短 or re.sub('(?:裡面|裡|內|中|上面|上|邊)$', '', c) == 短), None)

    def _實處(位):
        if (帳位 := _對帳處(位)):
            return 帳位
        return 位 if r.是容器(位) or r.是存放處(位) else None
    處片全 = '(?P<{名}>[^\\W\\d到進入從把放裝倒擺拿取出的了去來往在]{{1,5}}?)(?:裡面|裡|內|中|上面|上|邊)?'
    取動 = f'(?:{r.取出概念詞}|[一-鿿](?:出|走|下))(?:來|去)?'
    放動 = f'(?:{r.放入概念詞}|[{擺放字}](?:進去|進|上去|上|回去|回)?)'
    if (m := (re.fullmatch(f"(?:把|將)(?:其中|自己的)?{量片}從{處片全.format(名='甲')}(?:{r.從到動詞}|{取動})了?(?:放|移|搬|擺|倒|丟)?(?:到|進|回)了?{處片全.format(名='乙')}(?:放好)?", 尾) or re.fullmatch(f"(?:從{處片全.format(名='甲')})?{取動}了?{量片}(?:放|移|搬|擺|倒|丟)(?:到|進|回)了?{處片全.format(名='乙')}", _去句首人(尾, r)))):
        甲0 = _對帳處(m['甲']) or (next(iter(帳處0 - {_對帳處(m['乙'])}), None) if not m['甲'] and len(帳處0 - {_對帳處(m['乙'])}) == 1 else m['甲'])
        乙0 = _對帳處(m['乙'])
        甲實 = _實處(甲0) if 甲0 else None
        if 甲實 and 乙0 and (甲實 != 乙0):
            物片 = '' if (m['物'] or '').endswith('的') else m['物']
            return 關('搬移', 主=人, 處=甲實, 處二=乙0, 數=m['數'], 單位=m['單位'], 物片=物片)
    去處式 = '(?:(?:收|放|拿|丟|裝|擺)(?:進|到|回)(?P<去處>[一-鿿]{1,6}?)(?:裡面|裡|上面|上)?|給[一-鿿]{1,4}?(?:玩|吃|用)?|去[一-鿿]{1,4})'
    尾去 = 尾
    if (去m := re.search(f'(?<=[^\\W\\d])(?:{去處式})$', 尾)) and (not _對帳處(去m['去處'])):
        尾去 = 尾[:去m.start()]
    尾去 = re.sub('^從(?:裡面|上面)', lambda 從: f'從{next(iter(帳處0))}裡' if len(帳處0) == 1 else 從[0], 尾去)
    if (m := (re.fullmatch(f"從{處片全.format(名='位')}{取動}了?{量片}", 尾去) or re.fullmatch(f"(?:把|將)(?:其中|自己的)?{量片}從{處片全.format(名='位')}{取動}了?", 尾去))):
        if not (實位 := _實處(m['位'])):
            raise ValueError('位置帳容器待確認')
        return 關('取出', 主=人, 處=實位, 數=m['數'], 單位=m['單位'], 物片=m['物'])
    if (m := (re.fullmatch(f"(?:把|將)(?:其中|自己的)?{量片}{取動}了?{處片全.format(名='位')}", 尾去) or re.fullmatch(f"{取動}了?{處片全.format(名='位')}{量片}", _去句首人(尾去, r)))) and (實位 := _實處(m['位'])):
        return 關('取出', 主=人, 處=實位, 數=m['數'], 單位=m['單位'], 物片=m['物'])
    尾無主 = _去句首人(尾, r)
    if (m := (re.fullmatch(f"(?:又|再|也)?(?:在|往|向){處片全.format(名='位')}(?:又|再|也)?{放動}了?{量片}", 尾無主) or re.fullmatch(f"(?:又|再)?{放動}了?{量片}(?:到|進|在){處片全.format(名='位')}", 尾) or re.fullmatch(f"(?:又|再)?(?:把|將)(?:其中|自己的)?{量片}{放動}了?(?:進去|進|到|在)?{處片全.format(名='位')}(?:放好)?", 尾) or re.fullmatch(f"(?:又|再)?(?:把|將)(?:其中|自己的)?{量片}(?:在|往|到){處片全.format(名='位')}{放動}了?(?:放好)?", 尾))):
        if not (實位 := _實處(m['位'])):
            raise ValueError('位置帳容器待確認')
        return 關('放入', 主=人, 處=實位, 數=m['數'], 單位=m['單位'], 物片=m['物'])
    if (m := (re.fullmatch(f"(?:又|再)?{處片全.format(名='位')}(?:又|再|也)+{放動}了?{量片}", 尾無主) or re.fullmatch(f"(?:又|再)?{放動}了?{處片全.format(名='位')}{量片}", 尾無主) or re.fullmatch(f"(?:又|再)?{放動}了?{量片}{處片全.format(名='位')}", 尾))) and (實位 := _實處(m['位'])):
        return 關('放入', 主=人, 處=實位, 數=m['數'], 單位=m['單位'], 物片=m['物'])
    處們 = {位 for 位, 單, _ in 存量 if 單 != '位' and r.是存放處(位)}
    if len(處們) == 1 and (離 := (_其中離開(re.sub('^(?:接著|然後|後來|之後)', '', r.略過時間(原)), r) or _其中離開(句, r))):
        處 = next(iter(處們))
        return 關('省處增減', 主=None, 處=處, 數=離['數'], 單位=離['單位'], 物片='', 向='減少', 帶入='處')
    if len(處們) == 1:
        唯 = next(iter(處們))
        處, _ = 前文帶入('處', {'處們': 處們, '有第二處': not re.search(f'在{re.escape(唯)}', 句) and r.有第二存放處(狀態['已知'], 狀態['問'], 唯)})
        if (m := _省處增減(尾, 人, 原, 處, 存量, r)):
            return m
    if (m := re.fullmatch(f'(?:同時)?(?:又)?(?:有)?{r.位數式}(?:{r.移動方式詞})?(?P<向>離開|來到|去到|回到|走到|到)了?(?P<位>[一-鿿]{{1,6}}?)(?:去[一-鿿]{{1,6}})?', 句)):
        if not r.是地點(m['位']):
            raise ValueError('位置帳地點待確認')
        return 關('人進出', 處=m['位'], 數=m['數'], 人類=m['人類'], 向='減少' if m['向'] == '離開' else '增加')
    人進出 = f'(?P<向>[{r.自移字}]?(?:進來|進去|過來|來|回來)|上車|上船|[{r.自移字}]?出去|離開|[{r.自移字}]?走|走掉|下車|下船)'
    句 = re.sub('(?<=後|時|又|再)從[一-鿿]{1,5}?(?=[走跑進出])|^從[一-鿿]{1,5}?(?=[走跑進出])', '', 句)
    時頭 = '(?:[一-鿿]{1,4}?(?:之後|以後|後|時)|在[一-鿿]{1,5}?站)?'
    人地們0 = {(位, 類) for 位, 單, 類 in 存量 if 單 == '位'}
    if len(人地們0) == 1 and re.search('[0-9一二兩三四五六七八九十]位$', 句):
        句 = 句 + next(iter(人地們0))[1]
    連 = '(?:接著|後來|然後|同時)?'
    if (m := (re.fullmatch(f'{時頭}{連}(?:同時)?(?:又|再)?(?:有)?{r.位數式}(?:{r.移動方式詞})?{人進出}了?', 句) or re.fullmatch(f'{時頭}{連}(?:同時)?(?:又|再)?{人進出}了?{r.位數式}', 句))):
        人地們 = {位 for 位, 單, _ in 存量 if 單 == '位'}
        if len(人地們) != 1 or r.有第二存放處(狀態['已知'], 狀態['問'], next(iter(人地們))):
            raise ValueError('人進出沒寫地點，地點待確認')
        if (next(iter(人地們)), '位', m['人類']) not in 存量:
            raise ValueError('人進出的人類別待確認')
        return 關('人進出', 處=next(iter(人地們)), 數=m['數'], 人類=m['人類'], 向='減少' if re.search('出去|離開|走|下車|下船', m['向']) else '增加')
    if 人 and re.search('的|都|們|全部|所有|大家', 人):
        raise ValueError('進出地點的是一群人（不是具名個人），人數待確認')
    if 人 and (m := re.fullmatch('(?P<向>離開|來到|去到|回到|走到|到)(?P<位>[一-鿿]{1,6})', 尾)) and r.是地點(m['位']):
        return 關('具名進出', 主=人, 處=m['位'], 人數=len(re.split('[和與、]', 人)), 向='減少' if m['向'] == '離開' else '增加')
    return None

def _其中離開(句, r):
    數 = '(?P<數>[0-9]+|[一二兩三四五六七八九十])'
    m = re.fullmatch(f'(?P<頭>(?:其中|另外|另|剩下的[一-鿿]{{0,3}}?(?:裡面|裡|中))?(?:還|又)?(?:有)?)(?:的)?{數}(?P<單位>{r.量詞片})(?P<被>被)?(?P<R>[^\\W\\d]+?)了?', 句)
    if not m or not (re.search('其中|另|剩下', m['頭']) or m['被']):
        return None
    離式 = '|'.join((式 for 式 in (r.取出概念詞, r.得失詞形['失'].pattern, r.數量詞形['給予'].pattern) if 式))
    離式 = f'(?:{離式}|[一-鿿]{{1,2}}?(?:走|掉|落)|[^\\W\\d回進上下過來]去)'
    for 長 in range(0, 5):
        R = re.sub('^(?:先|又|也|都)+', '', m['R'][長:])
        if re.match(離式, R) and (not re.match('[一-鿿]?(?:回|進|上)', R)):
            return {'數': m['數'], '單位': m['單位']}
    return None

def _去用途尾(物片, 處, 存量, r):
    if not 物片 or any((物片.startswith(舊) for 地, _, 舊 in 存量 if 地 == 處)):
        return 物片
    import jieba.posseg as 切
    首 = next(iter(切.cut(物片)), None)
    if 物片[0] in 擺放字 + '去在找採曬靠休捕吃玩散加躲' or (首 and 首.flag.startswith('v')):
        return ''
    return 物片

def _省處增減(尾, 人, 原, 處, 存量, r):
    提到本處 = 處 in 原
    if re.search('(?<=[^\\W\\d])(?:放|擺|倒|丟)(?:進|回)(?:去|來)$', 尾) and re.search('[0-9一二兩三四五六七八九十]', 尾):
        尾 = re.sub('(?:放|擺|倒|丟)(?:進|回)(?:去|來)$', '', 尾)
        提到本處 = True
    尾 = re.sub('^[一-鿿]{1,8}?(?:的時候|時候|之前|以前|之後|以後|的時間|時間|時段|時|前|後)(?![來面天頭])(?=[一-鿿]*(?:[0-9]|[一二兩三四五六七八九十]))', '', 尾)
    尾 = re.sub('^(?:過了[0-9一二兩三四五六七八九十半幾]{1,3}(?:分鐘|個小時|小時|天|會兒)|過了?一會兒|不一會兒|一會兒|沒多久|過不久|不久)', '', 尾)
    明說本處 = bool(re.search(f'在{re.escape(處)}(?:上面|上)', 尾))
    尾 = re.sub(f'((?:接著|然後|後來|之後)?(?:又|再)?)在{re.escape(處)}(?:裡面|裡|上面|上|中)?', '\\1', 尾)
    尾 = re.sub('^被(?=[一-鿿]{1,6}?了?(?:[0-9]|[一二兩三四五六七八九十]))', '', 尾)
    尾 = re.sub('^(?:的時候|時候|時(?![間刻光鐘段]))(?=[一-鿿])', '', 尾)
    尾 = re.sub(f'(?<=[{r.量詞字}])(?:之後|以後|後)$', '', 尾)
    有尾 = re.sub('^(?:後來|接著|然後|之後|以後)', '', 尾)
    if (有前 := (re.fullmatch(f'(?P<副>(?:接著)?(?:又|再)?)(?:只)?(?:有)?(?P<量>(?:[0-9]+|[一二兩三四五六七八九十])(?:{r.量詞片}))(?P<物>[^\\W\\d了從把被在到給]{{0,4}}?)(?P<V>[一-鿿]{{1,3}}?(?:進來|進去|出去|出來|過來|回來|走|掉|來))了?(?P<尾>[一-鿿]{{0,4}})', 有尾) or re.fullmatch(f'(?P<副>(?:接著)?(?:又|再)?)(?:只)?有(?P<量>(?:[0-9]+|[一二兩三四五六七八九十])(?:{r.量詞片}))(?P<V>[一-鿿]{{1,3}}?)了?(?P<尾>)', 有尾))) and (not r.讀人物稱謂(有前['物'])) and (有前['V'][0] not in '他她我你們的了著過也又再都就才把被從往向到在給'):
        尾 = 有前['副'] + 有前['V'] + 有前['量'] + 有前['物'] + 有前['尾']
    尾 = re.sub('^((?:又|再)?)[一-鿿]{1,2}?(?:好|完)(?=(?:只|又|再|先)?[^\\W\\d了])', '\\1', 尾)
    增式 = f'{r.放入概念詞}|(?:還|放|送|擺|撿|收|拿)回(?!去)|[一-鿿]{{0,2}}?進來|[{r.自移字}]?(?:過)?來|新[一-鿿]{{1,2}}?|[{r.放入首字}](?:上|進|入)|(?:又|再)?[種放擺存裝插埋留]下|(?:又|再)?[{擺放字}](?:回去|上去|回|上|進)?' + (f"|{r.得失詞形['得'].pattern}|[一-鿿]{{1,2}}?(?:回來|過來)" if 提到本處 else '')
    減式 = f"{r.取出概念詞}|{r.得失詞形['失'].pattern}{('|' + r.單字得失詞形['失'].pattern if r.單字得失詞形['失'] else '')}|[一-鿿]{{0,2}}?走|[一-鿿]{{0,1}}(?<![種放擺存裝插埋留])(?:下去|下)"
    容 = re.escape(處)
    尾 = re.sub('^拿(?:去|來)[一-鿿]{0,4}?(?=[一-鿿]了?(?:[0-9]|[一二兩三四五六七八九十][^\\W\\d]))', '', 尾)
    尾 = re.sub(f'(?<=[{r.量詞字}])([一-鿿]*?)到{容}(?:裡面|裡|內|上面|上)?$', '\\1', 尾)
    if 人 is None:
        for 長 in range(min(4, len(尾) - 1), 0, -1):
            if r.讀人物稱謂(尾[:長]) and r.讀人物稱謂(尾[:長]).get('數') == '單':
                尾 = r.略過狀語(re.sub('^自己', '', 尾[長:]))
                break
    尾 = re.sub(f'(?<=[{r.量詞字}])([一-鿿]*?)(?:去[一-鿿]{{1,4}}|放(?:進|回|到){容}(?:裡面|裡|內|上面|上)?)$', '\\1', 尾)
    if re.match(f'(?:又|再)?[{擺放字}]了?(?:[0-9]+|[一二兩三四五六七八九十])', 尾):
        尾 = re.sub(f'(?<=[{r.量詞字}])([一-鿿]*?)(?:進去|上去|進來)$', '\\1', 尾)
    if (給 := re.match(f"(?:{r.數量詞形['給予'].pattern})了?(?P<收>[一-鿿]{{1,4}}?)(?=(?:[0-9]+|[一二兩三四五六七八九十])(?:{r.量詞片}))", 尾)) and (not r.是存放處(給['收'])):
        尾 = '給出' + 尾[給.end():]
    趨尾 = re.sub('^(?:[一-鿿]{0,3}?(?:早上|上午|中午|下午|傍晚|晚上|半夜|白天|後來|接著|然後|之後|以後|後(?=又|再)))', '', r.略過時間(尾))
    import jieba.posseg as 切

    def _像動作者(首):
        詞 = list(切.cut(首))
        return (稱 := r.讀人物稱謂(首)) and 稱.get('原文') == 首 or (len(首) < 4 and len(詞) == 1 and (詞[0].flag in ('n', 'nr'))) or (len(詞) == 2 and 詞[0].flag == 'n' and r.讀人物稱謂(詞[1].word)) or ((len(首) in (2, 3) and len(詞) == 1 or (len(首) == 4 and len(詞) == 2 and 詞[1].flag.startswith('n'))) and 首[-1] in '生員長師工夫客匠' and (not r.是存放處(首)))

    def _二字名吃動詞(首):
        詞二 = list(切.cut(首[:2]))
        return len(首) == 3 and len(詞二) == 1 and (詞二[0].flag == 'nr') and (首[2] in r.放入首字 + 擺放字 or any((詞.startswith(首[2]) for 詞 in r.取出概念詞.split('|') if 詞)))
    for 長 in (4, 3, 2):
        首 = 趨尾[:長]
        if len(趨尾) > 長 + 2 and _像動作者(首) and (not _二字名吃動詞(首)):
            趨尾 = 趨尾[長:]
            break
    趨尾 = re.sub('^(?:早上|上午|中午|下午|傍晚|晚上)?(?:只|先)?', '', 趨尾)
    趨尾 = re.sub('^(?:牠們|他們|她們|它們)的[一-鿿]{1,2}?(?=又|再|也|[一-鿿](?:來|走|進|出))', '', 趨尾)
    趨尾 = re.sub('^(?:(?:突然|忽然|偷偷地?|悄悄地?|陸續|一起|自己|嚇得|先|只有|只|又|再|接著|後來|同時|往(?:上|下|裡|外)面?)+)', '', 趨尾)
    趨尾 = re.sub('^從[一-鿿]{1,6}?(?=[飛游跑跳爬走開騎](?:進來|過來|來|出去|進去|回來|出來|走))', '', 趨尾)
    趨尾 = re.sub(f'^((?:又|再)?)補(?=[{擺放字}])', '\\1', 趨尾)
    趨尾 = re.sub('^(?:又)?(?:剛好|剛剛|剛|已經|曾經|曾)(?:又)?', '', 趨尾)
    if (來路 := re.match('從(?P<X>[一-鿿]{1,8}?)(?:裡面|裡|那裡|那邊)?(?=[一-鿿](?:進來|過來|來|回來))', 趨尾)) and (not any((來路['X'].endswith(地) or 地.endswith(來路['X']) for 地, _, _ in 存量))):
        趨尾 = 趨尾[來路.end():]
    趨尾 = re.sub('^[一-鿿]{0,8}?嚇得', '', 趨尾)
    趨尾 = re.sub(f'(?<=[{r.量詞字}])[一-鿿]{{1,3}}地(?=[{r.自移字}開騎爬])', '', 趨尾)
    趨尾 = re.sub('^(?:又|再)', '', 趨尾)
    趨尾 = re.sub(f'(?<=[{r.量詞字}])[停站坐躺落]?在[一-鿿]{{1,6}}?(?:裡|上|中|邊)[一-鿿]{{0,6}}$', '', 趨尾)
    趨尾 = re.sub('(?:送給|發給|賣給|分給|交給|給)[一-鿿]{1,4}?(?:吃|用|玩)?$', '', 趨尾)
    if (m2 := re.fullmatch(f'(?:又|再|先)?(?:拿|取|掏|倒)出來?[一-鿿]{{1,2}}?掉?了?(?P<數>[0-9]+|[一二兩三四五六七八九十])(?P<單位>{r.量詞片})(?P<物>[^\\W\\d]*)', 趨尾)):
        return {'概念': '省處增減', '槽': {'主': 人, '處': 處, '數': m2['數'], '單位': m2['單位'], '物片': m2['物'], '向': '減少', '帶入': '處'}, '原文': 原}
    if (去 := re.search('(?:放|移|搬|擺|倒|送)(?:到|進|回)(?P<他>[一-鿿]{1,6}?)(?:裡面|裡|上面|上|內)?$', 趨尾)) and 去['他'] != 處 and (not any((地 == 去['他'] for 地, _, _ in 存量))):
        趨尾 = 趨尾[:去.start()]
        if (m2 := re.fullmatch(f'(?:又|再|先)?(?:{r.取出概念詞}|[一-鿿]出|[一-鿿]走)了?(?P<數>[0-9]+|[一二兩三四五六七八九十])(?P<單位>{r.量詞片})(?P<物>[^\\W\\d]*)', 趨尾)):
            return {'概念': '省處增減', '槽': {'主': 人, '處': 處, '數': m2['數'], '單位': m2['單位'], '物片': m2['物'], '向': '減少', '帶入': '處'}, '原文': 原}
    if (趨m := re.fullmatch(f'(?:又|再|先|後來|接著)?(?P<V>[一-鿿])(?P<趨>出去|出來|出|進去|進來|進|上去|上來|下去|下來|下|回來|回去|回|走|掉|過來|來)了?(?P<數>[0-9]+|[一二兩三四五六七八九十])(?P<單位>{r.量詞片})(?P<物>[^\\W\\d到進從把裡內{擺放字}]*?)(?P<擺>[{擺放字}](?:上去|進去|上|進|回去))?', 趨尾)) and (趨m['V'] not in '長生冒開結孵做畫印寫種烤煮炸蒸作造產變找算想說看' or 趨m['趨'] not in ('出', '出來')) and (趨m['V'] not in '拿放取倒') and (趨m['V'] not in '他她我你們的了著過也又再都就才先後要會能可把被從往向到在給'):
        趨 = '來' if 趨m['趨'] == '過來' else 趨m['趨']
        自移 = 趨m['V'] in '跳飛爬游跑開騎滾'
        擺回 = 趨m['V'] in 擺放字 and 趨 in ('回去', '回', '上去', '上來', '進去', '進來', '進', '來')
        上下 = 趨 in ('下來', '下去', '上來', '上去', '下')
        if 上下 and (not 擺回) and (not (明說本處 and 趨 == '上去')) and (趨m['V'] not in '摘撕剪割拔取拿卸收種放擺存埋留'):
            高 = bool(re.search('樹|枝|屋頂|屋簷|電線|牆|上空', 處))
            水 = bool(re.search('池|塘|湖|河|海|溪|水|坑|洞|井|缸|箱|籠', 處))
            地面 = bool(re.search('地|草|操場|院|廣場|田|沙|路|街|園', 處)) and (not 高) and (not 水)
            if 趨 == '下來' and 趨m['V'] in '停坐蹲趴躺住留':
                方向0 = '增加'
            elif 趨 in ('下來', '下去', '下'):
                方向0 = '減少' if 高 else '增加' if 地面 and 趨 == '下來' or (水 and 趨 == '下去') else None
            else:
                方向0 = '增加' if 高 else '減少' if 水 else None
            if 方向0 is None:
                raise ValueError('上下方向待確認（處所在上面還是下面判不出）')
            return {'概念': '省處增減', '槽': {'主': 人, '處': 處, '數': 趨m['數'], '單位': 趨m['單位'], '物片': _去用途尾(趨m['物'], 處, 存量, r), '向': 方向0, '帶入': '處'}, '原文': 原}
        方向 = '增加' if 擺回 else None if 趨 == '下' and 趨m['V'] in 擺放字 + '存埋留收' else '減少' if 趨.startswith('出') or 趨 in ('回去', '走', '掉', '下') else '增加' if 趨 in ('進去', '進來', '進', '上去', '上來', '回') else '增加' if 趨 == '回來' and (趨m['V'] in '還退送搬運' or 自移) else '增加' if 趨 == '來' and 趨m['V'] in '送運寄搬載' else '增加' if 趨 == '來' and 自移 else '增加' if 趨 in ('來', '回來') and (趨m['擺'] or 提到本處) else None
        if 方向:
            return {'概念': '省處增減', '槽': {'主': 人, '處': 處, '數': 趨m['數'], '單位': 趨m['單位'], '物片': _去用途尾(趨m['物'], 處, 存量, r), '向': 方向, '帶入': '處'}, '原文': 原}
    主式 = f'(?P<向>給出|{增式}|{減式})了?(?P<趨>進去|進來|出來|出去)?(?P<數>[0-9]+|[一二兩三四五六七八九十])(?P<單位>{r.量詞片})(?P<物>[^\\W\\d到進從把裡內]*)'
    m = re.fullmatch(主式, 尾)
    if not m and (m := re.fullmatch(主式, 趨尾)):
        失式們 = [r.得失詞形['失']] + ([r.單字得失詞形['失']] if r.單字得失詞形['失'] else [])
        if any((式.fullmatch(m['向']) for 式 in 失式們)):
            m = None
    if not m:
        return None
    物片 = m['物']
    if 物片.endswith('的'):
        物片 = ''
    用途式 = 物片 and ('動詞' in r.字典.get(物片[0], {}).get('詞庫', {}).get('詞性', []) or any((物片.endswith(器) and 1 <= len(物片) - len(器) <= 2 and (not set(物片[:-len(器)]) & set('小大新舊空紅藍綠白黑黃彩')) for 器 in r._容器詞們 if len(器) >= 2)))
    if 用途式 and (not any((物片.startswith(舊) for 地, _, 舊 in 存量 if 地 == 處))):
        物片 = ''
    物片 = _去用途尾(物片, 處, 存量, r)
    向 = m['向']
    增, 減 = (bool(re.fullmatch(增式, 向)), bool(re.fullmatch(減式, 向)))
    if m['趨'] in ('出來', '出去'):
        方向 = '減少'
    elif m['趨'] in ('進來', '進去'):
        方向 = '增加'
    elif re.fullmatch(r.放入概念詞, 向):
        方向 = '增加'
    elif 向 == '給出' or (減 and (not 增)):
        方向 = '減少'
    elif 增 and (not 減):
        方向 = '增加'
    else:
        raise ValueError('位置帳動詞方向待確認')
    return {'概念': '省處增減', '槽': {'主': 人, '處': 處, '數': m['數'], '單位': m['單位'], '物片': 物片, '向': 方向, '帶入': '處'}, '原文': 原}

class 懸置:

    def __init__(self, 關, 槽名):
        self.關, self.槽名, self.值, self.來源 = (關, 槽名, None, None)

    def __repr__(self):
        return f'〔待後文：{self.槽名}〕' if self.值 is None else f'{self.值}〔後文回填〕'
接續詞 = ('竟然', '居然', '仍然', '還', '卻', '竟', '仍')

def _句首主詞(子句, 讀者):
    偏 = len(子句) - len(讀者.略過時間(子句))
    句 = 子句[偏:]
    主 = 句[:1] if 句[:1] in ('你', '我', '他', '她') else None
    if not 主 and (m := re.match('人物(?:集合)?[甲乙丙丁戊己庚辛壬癸]', 句)):
        主 = m[0]
    if not 主:
        for 長 in (3, 2):
            try:
                主 = 讀者.角色姓名(句[:長])
                break
            except ValueError:
                continue
    if not 主:
        return None
    接 = next((詞 for 詞 in 接續詞 if 句.startswith(詞, len(主))), None)
    return (主, (偏, 偏 + len(主)), (偏 + len(主), 偏 + len(主) + len(接)) if 接 else None)

def 讀句們(子句們, 讀者, *, 起點們=None):
    關們, 待 = ([], [])
    上主 = None
    for k, 句 in enumerate(子句們):
        起 = 起點們[k] if 起點們 else 0
        關 = 讀子句(句, 讀者, 區間起=起, 序=k)
        首 = _句首主詞(句, 讀者)
        主 = 關['槽'].get('主') if 關 else 首[0] if 首 else None
        if 待 and 首 and 首[2]:
            for 懸 in 待:
                懸.值 = 首[0]
                懸.來源 = {'子句': k, '主詞區間': (起 + 首[1][0], 起 + 首[1][1]), '接續區間': (起 + 首[2][0], 起 + 首[2][1])}
            待 = []
        if 關 and 關['槽'].get('主') is None:
            if 上主:
                關['槽']['主'] = 上主
            else:
                懸 = 懸置(關, '主')
                關['槽']['主'] = 懸
                待.append(懸)
        if 關:
            關們.append(關)
        上主 = 主 or 上主
    return {'關係': 關們, '懸置未補': 待}

def 帶入行(槽名, 值, 來源原文, 題文):
    起 = 題文.find(來源原文) if 來源原文 else -1
    區 = f'區間 {起}-{起 + len(來源原文)}' if 起 >= 0 else '前文'
    return f"'帶入' '{槽名}（{值}）' '來源（{區}）'"
