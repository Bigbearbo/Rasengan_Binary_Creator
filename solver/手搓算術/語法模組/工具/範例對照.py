# -*- coding: utf-8 -*-
import json
import os
import re
import sys
MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
範例檔 = os.path.join(MOD, '分層', '使用者範例運算', '範例.jsonl')
角色對應 = {'人物集合': ['人物集合', '成員', '集合'], '擁有': ['擁有', '有', '起點'], '數量': ['數量', 'n', '量'], '描述詞': ['描述', '總共', '合計'], '比例': ['比例', '比 ', '比：'], '移轉': ['移轉', '失', '得', 'gave', '變化'], '事件': ['前帳', '@', '變化', '事件', '時點'], '所求': ['所求'], '差距': ['差', '|'], '對象': ['所有格量', '的'], '時間點': ['現在', 'now', '@', '時點']}

def _規(s):
    return re.sub('\\s+', ' ', s.replace('’', "'").replace('‘', "'")).strip().lower()

def 引擎過程(題文, 開關):
    os.environ.update({'結果沿用': '0', '引擎後備秒': '0', **開關})
    sys.path.insert(0, MOD)
    os.chdir(MOD)
    import 引擎
    r = 引擎.解(題文)
    return (r, [str(x) for x in r.get('步驟') or r.get('過程') or []])

def 分句(步們, 原句):
    k = _規(原句)
    for s in 步們:
        m = re.match('【網】句：(.*?)｜(.*)', s)
        if m and _規(m.group(1)) == k:
            return m.group(2)
    if 原句.strip().endswith('?'):
        return ' ／ '.join((s for s in 步們 if s.startswith('所求')))
    return ''

def 比一句(句, 片):
    缺 = []
    for 角 in 句.get('積木角色') or []:
        頭 = re.split('[（(]', 角)[0]
        鍵 = next((k for k in 角色對應 if k in 頭), None)
        if 鍵 and (not any((w in 片 for w in 角色對應[鍵]))):
            缺.append(頭)
    return 缺

def 對照(例, 開關):
    print('=' * 70)
    print(f"{例['題號']}｜{例['題文']}")
    r, 步們 = 引擎過程(例['題文'], 開關)
    答, 欄 = (r.get('答'), r.get('欄'))
    全像 = True
    for i, 句 in enumerate(例['句們'], 1):
        片 = 分句(步們, 句['原句'])
        缺 = 比一句(句, 片) if 片 else ['（引擎過程找不到這句）']
        全像 = 全像 and (not 缺)
        print(f"\n句{i}：{句['原句']}")
        print(f"  使用者：{'、'.join(句.get('積木角色') or [])}  ⇒  {'；'.join(句.get('命名量與關係') or [])}")
        print(f"  引擎\u3000：{(片 or '—')[:260]}")
        print(f"  判\u3000\u3000：{('像' if not 缺 else '不像（缺 ' + '、'.join(缺) + '）')}")
    print(f"\n解步（使用者）：{' → '.join(例.get('解步') or [])}")
    對 = str(答) == str(例.get('標答'))
    print(f"引擎答：{答}（{欄}，路 {r.get('路')}）；標答 {例.get('標答')}")
    print('整題：' + ('像（答對且每句都像）' if 對 and 全像 else '答對但過程不像' if 對 else '答錯／未答'))

def main(a):
    if not a or a[0] in ('-h', '--help'):
        print(__doc__)
        return
    開關 = {}
    if '--開關' in a:
        for x in a[a.index('--開關') + 1:]:
            if x.startswith('--'):
                break
            k, _, v = x.partition('=')
            開關[k] = v
    例們 = [json.loads(l) for l in open(範例檔, encoding='utf-8') if l.strip()]
    if a[0] == '全部':
        挑 = [e for e in 例們 if e.get('題文') and e.get('標答')]
    else:
        挑 = [e for e in 例們 if e['題號'] == a[0]]
    if not 挑:
        print('找不到題號（或該題沒有題文／標答）：', a[0])
        return
    for e in 挑:
        對照(e, 開關)
if __name__ == '__main__':
    main(sys.argv[1:])
