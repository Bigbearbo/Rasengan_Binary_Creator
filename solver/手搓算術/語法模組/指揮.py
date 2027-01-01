# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import copy
import re
import 字義
import 備援
import 七格
import 出口檢查
import 寫了沒讀進去
import 分段時薪
import 分裝比例
import 原來在前
import 放在別處
import 平均說法
import 戶頭說法
import 找錢說法
import 換算說法
import 年齡的說法
import 量的說法
import 錢的說法
import 英文拆接
import 價錢說法
import 吸附_發生
import 句法解壓
import 開題守門
import 盡量裝滿
import 短稱
import 量少幾成
import 誰的那堆
import 賺幾成
import 加入哪裡
import 題文正規_擴充
import 題面改寫
import 一樣多幾倍
import 共用線
import 共用線_名目
import 共用線_買賣
import 共用線_還差
import 尺寸圖
import 成組期間
import 拒因白話
import 教材
import 數量正規
import 文法還原
import 標準說法
import 讀說法
import 混合物
import 前後帳
import 機構主人
import 不動句
import 大類小類
import 指回那群
import 每句出事實
import 答案規格
import 答案整理
import 擋下
import 答題顯示
import 問句讀法
import 一題內記住
import 補成整句
import 被動問法
import 每份進出
import 還回去
import 沒有名字
import 自己翻倍
import 休息日
import 那段幾天
from 基本 import 換寫
import 高低位置
import 問到哪一刻
import 每天重複
import 倒進去
import 問什麼
import 那些東西
import 問句說法
import 問句說法二
import 問誰答誰
import 時刻起訖
import 編號
import 約略量
import 走新入口
import 每個數都用到
import 換了還分得出
from 概念 import 相距 as 概念_相距
import 題文正規
from 交模擬算 import 算一張表, 起始沒提到補零再算, 轉成分數, 逐組試算候選配法
末路: list = []
末各源: list = []
末缺數源: list = []
末改寫: list = []

def 拒答(因, 類, 來源, 表='') -> dict:
    return {'判': '拒', '答': None, '因': 因, '表': 表, '類': 類, '來源': 來源}

def 解題(q: str) -> dict:
    import 模式
    if (m := re.search('(?<![\\d/.])\\d+/0+(?![\\d/]|\\.\\d)', q)):
        return 拒答(f'{m[0]} 不是一個數（不能除以 0）', '題目怪', '數量正規')
    with 一題內記住.開一題(), 模式.開(q) as q:
        r = _解題本(問句讀法.問一份(數量正規.點幾(英文拆接.大數字(q))))
    if r.get('換過') and r.get('來源') == '描述入口':
        r['表'] = '\n'.join([*r['換過'], str(r.get('表') or '')])
    return {**r, '怎麼答的': 怎麼答的(r)}

def 怎麼答的(r: dict) -> str:
    if r.get('判') != '答':
        return ''
    if r.get('來源') != '描述入口':
        return '舊版讀法'
    if r.get('答者') == '認角色':
        return '預測：只看數字（認角色）'
    import 螺旋語 as 語
    換們 = [d for x in r.get('換過') or () if 語.拆(x)[0] == '選' for d in [語.取欄([x], '選')[0]] if d['代號'] in ('這張表算的不是原題', '換了說法再算')]
    if (換 := next((d for d in 換們 if d['代號'] == '這張表算的不是原題' or d['誰'] != '進門換說法'), None)):
        return f"預測：換成像的題（{換['誰']}）"
    因 = str((r.get('過程') or {}).get('因') or '')
    if 因.startswith('整題零件：'):
        return f"預測：整題零件（{因.removeprefix('整題零件：')}）"
    if any((x.startswith('(') and (not x.startswith('(源')) for x in str(r.get('表') or '').splitlines())):
        return '真讀題'
    return '預測：整題零件（沒記名字）'

def _解題本(q: str) -> dict:
    q = 題文正規.去題號(q)
    選擇題 = 教材.找('選擇題')
    if not (選擇題 and 教材.上線('選擇題')):
        return 解一題(q)
    if (選項 := 教材.函式(選擇題, '拆函式')(q)):
        return 教材.函式(選擇題, '答函式')(q, 選項, 解一題)
    r = 解一題(q)
    r['答型'] = 教材.函式(選擇題, '答型函式')(q, r)
    return r

def _她不是收的人(q: str) -> bool:
    import 句子成分
    人 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', q) if 句子成分.是人名(w)}
    收 = [re.search('\\bto ([A-Z][a-z]+)\\b', 句) for 句 in re.findall('\\b(?:She|He) [^.?]*[.?]', q)]
    return len(人) == 2 and bool(收) and all(收) and (len({m[1] for m in 收}) == 1) and (收[0][1] in 人)

def 解一題(q: str) -> dict:
    平常 = 文法還原.分詞問(文法還原.直接問(q))
    import 描述入口
    牌 = 描述入口._先不換.set(frozenset(描述入口.字表()['後備的說法']))
    try:
        r = _解一題(q)
        倍漏 = 每個數都用到.幾倍沒用到(q, r, _解一題) if r.get('判') == '答' and re.search('(?i)\\bas many\\b', q) else ''
    finally:
        描述入口._先不換.reset(牌)
    if 倍漏 and 每個數都用到.幾倍沒用到(q, (後 := _解一題(q)), _解一題) == '' and (後.get('判') == '答'):
        r, 倍漏 = (後, '')
    if 倍漏:
        r = 擋下.擋(r, 倍漏, '規則守門', '每個數都用到')
    if r.get('判') != '答' and ('代名詞指誰不明' in str(r) and _她不是收的人(q) or (not _擋下的(r) and 擋下.標態(dict(r), 平常).get('態') != '拒答')):
        r = _解一題(q)
    if re.search('(?i)\\b(?:returns?|retraces?|[a-z]+ back|makes? a return|apart|separation|between them)\\b', q):
        import 幾段路
        r = 幾段路.補路程(q, 描述入口.解, r)
    if r.get('判') != '答' and (not _擋下的(r)) and ((拆 := 文法還原.大小都說出來(q)) != q) and ((新 := _解一題(拆)).get('判') == '答'):
        r = dict(新, 拆大小=拆)
    if r.get('判') != '答' and (not _擋下的(r)) and (擋下.標態(dict(r), 平常).get('態') == '不會'):
        r = next((dict(新, 數字換寫=x) for x in 數量正規.另一種寫法(q) if (新 := _解一題(x)).get('判') == '答'), r)
    if r.get('判') != '答' and (not _擋下的(r)) and ((短 := 文法還原.平常話(q)) != q) and (not 換了還分得出.丟了(文法還原.平常話, q, 短)) and (擋下.標態(dict(r), 平常).get('態') != '拒答') and ((新 := _解一題(短)).get('判') == '答') and (not 新.get('會擋')):
        r = dict(新, 平常話=短)
    if r.get('判') != '答' and (not _擋下的(r)) and ((短 := 量的說法.長句(q)) != q) and (not 換了還分得出.丟了(量的說法.長句, q, 短)) and (not 換了還分得出.掉了字(q, 短)) and (擋下.標態(dict(r), 平常).get('態') != '拒答') and ((新 := _解一題(短)).get('判') == '答'):
        r = 答題顯示.加顯示(q, {k: v for k, v in 新.items() if k not in ('單位', '答顯示', '答句', '單位來源', '答句自檢')})
    if r.get('判') == '答' and (怪 := 擋下.概念說怪(平常)):
        r = 擋下.擋(r, 怪, '題目怪', '概念自己說', '真正的')
    if r.get('判') == '答' and re.search('(?i)\\b(?:at (?:least|most)|more [a-z]+ [a-z]+ than|some|several|a few|wants?|wanted|wish\\w*|hop(?:es|ed))\\b', q) and (怪 := 每個數都用到.拿範圍去算(q, r, _解一題)):
        r = 擋下.擋(r, 怪, '題目怪', '每個數都用到', '真正的')
    if r.get('判') == '答' and (因 := 每個數都用到.沒用到(q, r, _解一題, 描述入口.解)):
        r = 擋下.擋(r, 因, '規則守門', '每個數都用到')
    取 = 答案規格.照題目取(q, r)
    return 擋下.標態(r if 取 is r else 答題顯示.加顯示(q, 取), 平常)

def _擋下的(r: dict) -> bool:
    因 = f"{r.get('因') or ''}{(r.get('新路') or {}).get('因') or ''}"
    return '原答' in 因 or r.get('類') in ('規則守門', '新舊不同') or str(r.get('來源') or '').startswith('出口')

def _解一題(q: str) -> dict:
    from 概念 import 閒話
    if (少 := 閒話.不看名字句(q)) != q:
        r = _解一題(少)
        return dict(r, 過程=閒話.記放旁邊的(q, r.get('過程') or {}))
    q = 文法還原.最多幾個(q)
    q = 文法還原.大小說出來(q)
    看得動 = 七格.讀得動(q)
    r = 走新入口.選(q, lambda: _舊答(q))
    if 看得動 and r.get('判') == '答' and (因 := 七格.沒說過(q)):
        return 擋下.擋(r, f'【規則守門】七格·{因}', 來源='七格')
    if r.get('判') == '答' and (因 := 出口檢查.花了錢卻沒人買(q)):
        return 擋下.擋(r, 因, '規則守門', '出口檢查·沒人買')
    if r.get('判') == '答' and (因 := 出口檢查.除外的沒算(q, r)):
        return 擋下.擋(r, 因, '規則守門', '出口檢查·除外')
    return r

def _舊答(q: str) -> dict:
    return copy.deepcopy(一題內記住.取('舊答', q, lambda: _舊答一次(q)))

def _舊答一次(q: str) -> dict:
    舊 = 走舊路(q)
    if 舊.get('判') == '答' and (因 := 概念_相距.不能直接加(q, 舊.get('答'))):
        return 拒答(因, '規則守門', '概念·相距')
    if 舊.get('判') == '答' and (因 := 放在別處.舊路分不出(q, 舊.get('答'))):
        return 拒答(因, '規則守門', '放在別處')
    return 拒答(因, '規則守門', '出口檢查·只圍幾邊') if 舊.get('判') == '答' and (因 := 出口檢查.只圍幾邊(q)) else 舊

def 走舊路(q: str) -> dict:
    if (因 := 編號.問幾個對不上(q)):
        return 拒答(因, '規則守門', '守門')
    r = 約略量.答(編號.去(q), 解一本)
    if r.get('判') != '答' and 補成整句.照題(q) != q:
        with 補成整句.先不補():
            原 = 約略量.答(編號.去(q), 解一本)
        if 原.get('判') == '答':
            return 原
    return r

def 解一本(q: str) -> dict:
    每句出事實.讀跡表.clear()
    正題, 數量來源, 拒因, 步驟 = 把題說完整(q)
    if 拒因:
        末各源.clear()
        末路.clear()
        r = 拒答(拒因, '規則守門', '題給量守門')
    elif (份 := 每份進出.答(正題)):
        r = 份
    elif (名目 := 共用線_名目.加減(正題, 讀題)):
        r = 名目
    elif (混 := 混合物.接(q)):
        r = 混
    elif (前後 := 前後帳.接(q)):
        r = 前後
    elif (圖 := (尺寸圖.接(q) or 尺寸圖.接(正題))):
        r = 圖
    elif (滿 := (盡量裝滿.接(正題, 讀題) or 盡量裝滿.接(q, 讀題))):
        r = 滿
    elif (成 := 量少幾成.先看(正題, 讀題)):
        r = 成
    elif (認 := (加入哪裡.接(正題) or 賺幾成.接(正題))):
        r = 認
    elif (每 := 每天重複.接(正題, 走舊路)):
        r = 每
    else:
        r = 備援.分份的題聽分份的(正題, 讀題(正題))
        if r.get('判') == '答' or str(r.get('因') or '').startswith('【規則守門】'):
            r = 共用線_還差.接(正題) or r
        if r.get('判') != '答':
            r = 往回多問一步(q, 正題, r, dict(步驟)['成組和期間']) or r
    if r.get('判') == '答' and (因 := 問誰答誰.查(正題, r.get('表'))):
        r = 擋下.擋(r, 因, '漏讀', '出口檢查·問誰答誰')
    r = 量少幾成.漏了幾成(正題, r) or r
    if r.get('判') == '答' and (因 := 量少幾成.查(正題, r, 讀題)):
        r = 擋下.擋(r, 因, '關係讀錯', '出口檢查·別的在變')
    if r.get('判') == '答' and (漏 := 出口檢查.問句沒用到(正題, r.get('表') or '')):
        r = 擋下.擋(r, f'【漏讀】問句的「{漏}」沒有用到', '漏讀', '出口覆蓋·問句')
    r = 寫了沒讀進去.交卷前(dict(步驟)['數字'], r)
    末改寫[:] = 步驟
    return 標上怎麼答的(q, 正題, 數量來源, r)

def 把題說完整(q: str, 給新版=False) -> tuple:
    步驟 = []

    def 記(名, 文):
        步驟.append((名, 文))
        return 文
    正題, 數量來源, 拒因 = 數量正規.正規(q)
    記('數字', 正題)
    if 拒因:
        return (正題, 數量來源, 拒因, 步驟)
    正題 = 記('沒有名字', 沒有名字.照題(正題))
    正題 = 記('成組和期間', 成組期間.正規(正題)[0])
    正題 = 記('收的幾個人', 文法還原.收的幾個人(正題))
    正題 = 記('分詞問', 文法還原.分詞問(正題))
    正題 = 記('錢的說法', 錢的說法.照題(正題))
    正題 = 記('價錢說法', 價錢說法.照題(正題))
    正題 = 記('平均說法', 平均說法.照題(正題))
    正題 = 記('戶頭說法', 戶頭說法.換個地方放(正題))
    正題 = 記('找錢說法', 找錢說法.照題(正題))
    正題 = 記('換算說法', 換算說法.照題(正題))
    正題 = 記('年齡的說法', 年齡的說法.照題(正題))
    正題 = 記('量的說法', 量的說法.照題(正題))
    正題 = 記('原來在前', 原來在前.排回(正題))
    正題 = 記('補成整句', 補成整句.照題(正題))
    正題 = 記('還回去', 還回去.照題(正題))
    正題 = 記('除外說法', 換寫.除外說法一致(正題))
    正題 = 記('那段幾天', 那段幾天.照題(正題))
    正題 = 記('休息日', 休息日.照題(正題)[0])
    正題 = 記('高低位置', 高低位置.照題(正題))
    正題 = 記('問到哪一刻', 正題 if 給新版 else 問到哪一刻.照題(正題))
    正題 = 記('自己翻倍', 自己翻倍.照題(正題))
    正題 = 記('字義', 字義.照題(正題))
    正題, 拒因 = 吸附_發生.照問句(正題)
    記('有沒有發生', 正題)
    if 拒因:
        return (正題, 數量來源, 拒因, 步驟)
    正題 = 記('讀說法', 讀說法.照題(正題))
    正題 = 記('指回那群', 指回那群.照題(正題)[0])
    正題 = 記('倒進去', 倒進去.照題(正題))
    正題 = 記('標準說法', 標準說法.照題(正題))
    正題 = 記('文法還原', 文法還原.還原(正題)[0])
    正題 = 記('那些東西', 那些東西.照題(正題))
    正題 = 記('問什麼', 問什麼.照題(正題))
    正題 = 記('被動問法', 被動問法.照題(正題))
    正題 = 記('問句說法', 問句說法.照題(問句說法二.照題(正題)))
    正題 = 記('指回前面那個', 大類小類.指回(正題))
    正題 = 記('機構和它的人', 機構主人.照題(正題)[0])
    正題 = 記('不動的事', 不動句.照題(正題)[0])
    正題, _, 拒因 = 大類小類.照題(正題)
    記('大類小類', 正題)
    if 拒因:
        return (正題, 數量來源, 拒因, 步驟)
    正題 = 記('補完整', 句法解壓.補完整(正題)[0])
    正題 = 記('一樣多／幾倍', 題面改寫.問多幾元說法一致(正題, 一樣多幾倍.照題(正題)))
    正題 = 記('分裝／比例', 分裝比例.照題(正題))
    正題 = 記('講第二次', 題文正規.重提正規(正題))
    return (正題, 數量來源, None, 步驟)

def 往回多問一步(q: str, 正題: str, r: dict, 全題: str) -> dict | None:
    原跡 = dict(每句出事實.讀跡表)
    接 = 共用線.接(正題, str(r.get('因') or '')) or (共用線_還差.接(全題) if 全題 != 正題 else None) or 分裝比例.兩頭問(正題, 讀題, q) or 時刻起訖.接(正題, 讀題) or 短稱.接(正題, 讀題, str(r.get('因') or '')) or 量少幾成.接(正題, 讀題, str(r.get('因') or ''))
    if not 接:
        每句出事實.讀跡表.clear()
        每句出事實.讀跡表.update(原跡)
    return 接

def 標上怎麼答的(q: str, 正題: str, 數量來源, r: dict) -> dict:
    if 數量來源:
        r['數量來源'] = 數量來源
    if r.get('判') != '答':
        r['逐句拒因'], r['逐句拒因細'] = 拒因白話.列出哪句沒懂(r.get('因'), 正題)
    r['答者'] = 答案整理.哪條路答的(r)
    r['教材'], r['教材候選'] = 教材.標(r, q)
    題 = 題面改寫.題文空白縮成一個(q)
    r = 答題顯示.加顯示(題, r)
    換 = 答案整理.換成問句要的單位(r)
    return r if 換 is r else 答題顯示.加顯示(題, 換)

def 讀題(q: str) -> dict:
    q = 題面改寫.題文空白縮成一個(q)
    if (只算問的 := (共用線_買賣.答(q, 讀題) or 分段時薪.答(q, 讀題))):
        return 只算問的
    q = 問句讀法.假設子句入身(q)
    if (因 := 開題守門.題給量擋下(q)):
        return 拒答(因, '規則守門', '題給量守門')
    if (因 := 開題守門.問法跟題身對不上(q)):
        return 切到問的時點再讀(q, 因) or 拒答(因, '關係讀錯', '率主限')
    if (因 := 開題守門.有一份沒寫數量(q)):
        r = 缺量交模擬判(題面改寫.題面正規化(q), 因, 題面改寫.題面正規化(q, 事實表改寫=False))
        return 出口檢查.沒把題目用完就改拒(q, 答案整理.多個答照問句順序排(q, r))
    r = 備援.拒答後換題面重讀(q, 讀一遍拒了問樹讀者)
    r = 答案整理.多個答照問句順序排(q, r)
    r = 出口檢查.沒把題目用完就改拒(q, r)
    r = 答案整理.分鐘換回鐘面(r)
    return 題文正規_擴充.後置止血守門(q, r)

def 切到問的時點再讀(q: str, 因: str) -> dict | None:
    if 因 != 問句讀法.問後事件非末(q) or not (切們 := 問句讀法.問後事件切題(q)):
        return None
    答們 = [讀題(x) for x in 切們]
    if all((r.get('判') == '答' for r in 答們)) and len({r.get('答') for r in 答們}) == 1:
        return dict(答們[-1], 來源=f'after 切題（{len(切們)} 處）｜' + str(答們[-1].get('來源')))
    return None

def 讀一遍拒了問樹讀者(q: str) -> dict:
    r = 讀一遍(q)
    接到 = r.get('判') == '答' and re.search('(?m)^量 (?:內|剩外箱)\\d+ = ', str(r.get('表') or ''))
    if not 接到 and (整 := 開題守門.整箱移出沒扣(q)):
        return 拒答(f"【規則守門】{整}：{(r.get('因') or '')[:80]}", '規則守門', r.get('來源'), r.get('表') or '')
    if r.get('判') == '答':
        if (漏數 := 題文正規_擴充.容器單量漏進表(q, str(r.get('表') or ''))):
            return 拒答(f'【規則守門】容器單量句（Each … {漏數}）未進事實表，拒答以防漏算', '規則守門', r.get('來源'), r.get('表') or '')
        return r
    if r.get('類') == '規則守門':
        return r
    r = 備援.問樹讀者(q, r)
    if r.get('判') == '答':
        末各源.append(('樹讀者', {'判': '答', '值': r['答']}))
        末路[:] = ['樹讀者']
    return r

def 讀一遍(q: str) -> dict:
    末各源.clear()
    末路.clear()
    if (借還 := 開題守門.問擁有卻只寫借還(q)):
        return 拿掉借還句再讀(*借還)
    基本題面 = 題面改寫.題面正規化(q, 事實表改寫=False)
    題面 = 題面改寫.題面正規化(q)
    if (因 := 開題守門.得失沒寫數(題面)):
        return 缺量交模擬判(題面, 因, 基本題面)
    if (因 := 開題守門.每人一份沒寫人數(題面)):
        return 拒答(因, '規則守門', '守門')
    if (r := 開題守門.合作完工守門(題面)):
        return r
    簿, 因 = 派句讀(題面, 基本題面)
    if 簿 is None and str(因 or '').startswith('【規則守門】'):
        return 拒答(因, '規則守門', '每句出事實')
    逐句表 = []
    if 簿 is not None:
        源, 表, r = 收事實交模擬(題面, 簿)
        沒給 = '圖形的關係' if getattr(簿, '整題讀', None) == '圖形關係' else getattr(簿, '讀懂沒給量', None)
        if 源 == '每句出事實' and r.get('判') != '答' and 沒給:
            return 拒答(f"【規則守門】都讀懂了，條件不夠（{沒給}）：{r.get('拒因') or ''}", '規則守門', '每句出事實', 表)
        逐句表 = [(源, 表, r)]
        末各源[:] = [(源, r)]
        答 = 合成一個答(題面, 逐句表, 簿, None)
        if 答['判'] == '答':
            return 答
    表們, 讀因, 拒 = 備援.問整題讀者(基本題面)
    if 拒:
        return 拒
    表們 += 逐句表
    末各源[:] = [(源, r) for 源, _, r in 表們]
    return 合成一個答(題面, 表們, 簿, 讀因 or (因 if 簿 is None else None))

def 拿掉借還句再讀(剩題: str | None, 拿掉幾句: int) -> dict:
    if 剩題 is None:
        return 拒答('【規則守門】問擁有（own／belong），題身只有借出／借入（保管）事件，擁有與保管分不清', '規則守門', '守門')
    r = 讀一遍(剩題)
    return dict(r, 來源=f"保管格（拿掉保管句 {拿掉幾句}）＋{r.get('來源')}") if r.get('判') == '答' else r

def 派句讀(題面: str, 基本題面: str) -> tuple:
    簿, 因 = 每句出事實.讀(題面)
    if 簿 is None and (not str(因 or '').startswith('【規則守門】')):
        簿, _ = 每句出事實.讀缺量(題面, 基本題面)
    if (不清 := 誰的那堆.歸帳(簿, 題面)):
        return (None, 不清)
    return (簿, 因)

def 收事實交模擬(題面: str, 簿) -> tuple:
    if getattr(簿, '候選組們', None):
        return 逐組試算候選配法(簿)
    表 = 簿.輸出(None)[1]
    r = 算一張表(表)
    if (r.get('判') == '未定' or str(r.get('拒因')).startswith('整除 的總定不了')) and getattr(簿, '整題讀', None) != '圖形關係' and (not 開題守門.誰持有不定量(題面)):
        if (補 := 起始沒提到補零再算(題面, 簿)):
            return ('每句出事實（起始預設0）', *補)
    return ('每句出事實', 表, r)

def 合成一個答(題面: str, 表們: list, 簿, 讀因) -> dict:
    末缺數源[:] = 出口檢查.單獨答卻有數沒進表的來源(題面, 表們)
    表們 = 出口檢查.拿掉漏讀的表(題面, 表們, 簿)
    答們 = []
    for 源, 表, r in 表們:
        if r.get('判') == '拒':
            return 拒答(f"【表對但解不出】{源} 因果模擬判拒：{r.get('拒因') or ''}", '表對但解不出', 源, 表)
        值 = r.get('值') if r.get('多值') else 轉成分數(r.get('值'))
        if r.get('判') == '答' and 值 is not None:
            答們.append((源, 表, 值))
    if os.environ.get('指揮前置_逐句改寫', '1') != '0' and (接 := 逐句接力(題面, 表們)):
        末路[:] = [接.pop('路')]
        return 接
    末路[:] = ['②多源比對']
    if (破 := 出口檢查.物名被切斷的表(答們)):
        答們 = [x for x in 答們 if x not in 破]
        if not 答們:
            return 拒答('【漏讀】這句有數，沒有句型對上：分數或數字被切斷，讀成了別的東西', '漏讀', 破[0][0], 破[0][1])
    if 答們 and os.environ.get('指揮前置_出口覆蓋', '1') != '0':
        有逐句讀的 = any((源.startswith(('每句出事實', '世界事實')) for 源, _, _ in 答們))
        沒讀 = 出口檢查.沒人讀的句(題面, [表 for _, 表, _ in 答們], 登記過的數(簿) if 有逐句讀的 else set())
        if 沒讀:
            return 拒答(f'【漏讀】這句沒人讀懂、寫出的數沒進任何表：{沒讀[:60]}', '漏讀', '出口覆蓋', 答們[0][1])
    if len({值 for _, _, 值 in 答們}) > 1:
        return 拒答('【關係讀錯】工具交的事實互相衝突：' + '；'.join((f'{源}={值}' for 源, _, 值 in 答們)), '關係讀錯', '衝突', 答們[0][1])
    if 答們:
        return {'判': '答', '答': 答們[0][2], '因': '', '表': 答們[0][1], '類': '答', '來源': '＋'.join((源 for 源, _, _ in 答們))}
    if 表們:
        源, 表, r = 表們[0]
        return 拒答(f"【表對但解不出】{源} 因果模擬{r.get('判')}：{r.get('拒因') or ''}", '表對但解不出', 源, 表)
    類 = 讀因[1:讀因.index('】')] if 讀因 and 讀因.startswith('【') and ('】' in 讀因) else '漏讀'
    return 拒答(讀因 or '【漏讀】沒有工具讀得出', 類, '')

def 登記過的數(簿) -> set:
    if 簿 is None:
        return set()
    已登 = set(getattr(簿, '數格', {}) or {})
    for 組 in getattr(簿, '候選組們', None) or ():
        已登 |= set(getattr(組, '數格', {}) or {}) if not isinstance(組, (list, tuple, dict)) else set()
    return 已登

def 逐句接力(題面: str, 表們: list) -> dict | None:
    import 事實行說話
    句們 = 每句出事實._句們(題面)
    if len(句們) < 2:
        return None
    主 = next(((源, 表, r) for 源, 表, r in 表們 if 源.startswith('每句出事實') and isinstance(表, str)), None)
    他 = [(源, 表) for 源, 表, _ in 表們 if not 源.startswith('每句出事實') and isinstance(表, str) and 表]
    if 主 is not None:
        改 = 事實行說話.逐句改寫(句們, [('每句出事實', 主[1])] + 他, set())
        if 改['衝突']:
            return dict(拒答(f"【關係讀錯】同一句兩條線讀成不同意思：{改['衝突']}", '關係讀錯', '逐句衝突', 主[1]), 路='①衝突')
        if 主[2].get('判') == '答' and (值 := 轉成分數(主[2].get('值'))) is not None:
            return {'判': '答', '答': 值, '因': '', '表': 主[1], '類': '答', '來源': 主[0] + '（逐句①）', '路': '①'}
        return None
    壞 = {句們.index(s) for s, _ in 每句出事實.讀不出的句(題面) if s in 句們[:-1]}
    if not 壞 or not 他:
        return None
    改 = 事實行說話.逐句改寫(句們, 他, 壞)
    if 改['衝突']:
        return dict(拒答(f"【關係讀錯】同一句兩條線讀成不同意思：{改['衝突']}", '關係讀錯', '逐句衝突'), 路='①衝突')
    if not 改['題'] or 壞 - {i for k, _, _ in 改['改'] for i in k}:
        return None
    if 題給數(每句出事實._句們(改['題'])) != 題給數(句們):
        return None
    簿, _ = 每句出事實.讀(改['題'])
    if 簿 is None or getattr(簿, '候選組們', None):
        return None
    表 = 簿.輸出(None)[1]
    r = 算一張表(表)
    if r.get('判') != '答' or (值 := 轉成分數(r.get('值'))) is None:
        return None
    說明 = '；'.join((f"句{k}［{源}］→ {' '.join(新)}" for k, 源, 新 in 改['改']))
    return {'判': '答', '答': 值, '因': f"（逐句改寫）{說明}｜改寫後題面：{改['題']}", '表': 表, '類': '答', '來源': '每句出事實（逐句改寫①）', '路': '①改寫'}

def 題給數(句們: list) -> list:
    return sorted((x[2] for s in 句們[:-1] for x in 每句出事實._數們(s) if x[2] is not None))

def 缺量交模擬判(題面: str, 因: str, 基本題面: str | None=None) -> dict:
    簿, _ = 每句出事實.讀缺量(題面, 基本題面)
    if 簿 is None:
        return 拒答(因, '規則守門', '缺量格')
    表 = 簿.輸出(None)[1]
    r = 算一張表(表)
    if r.get('判') == '答' and (值 := 轉成分數(r.get('值'))) is not None:
        return {'判': '答', '答': 值, '因': '', '表': 表, '類': '答', '來源': '每句出事實（缺量格）'}
    return 拒答(f"{因}（缺量格在求解鏈上：{r.get('拒因') or r.get('判')}）", '規則守門', '缺量格', 表)
