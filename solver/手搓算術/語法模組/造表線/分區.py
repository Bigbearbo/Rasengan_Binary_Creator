# -*- coding: utf-8 -*-
import re
from pathlib import Path as _語法模組路
import sys as _語法模組sys
if str(_語法模組路(__file__).resolve().parents[1]) not in _語法模組sys.path:
    _語法模組sys.path.append(str(_語法模組路(__file__).resolve().parents[1]))
import 題文正規
區表 = [('速率時間', '率幹.py；造表2 的 率／每當事件／換算（per、each、every 帶時間單位）', '每小時幾個、幾小時、問總量／問多久；分段（上午下午）'), ('每份幾個', '造表2 的 換算（每 A 有 N 個 B、做得出幾個、最少要幾個）、平分幹', 'each／every 不帶時間；平分、取整、餘數'), ('比較說法', '造表2 的 比較、省略還原.補倍數', 'more than／fewer than／times as many／twice／half as many'), ('上位總稱', '造表2 的 _找上位、_核問總稱、_整體補和、部分', '問 fruit／animals／insects；整體和部分；其餘'), ('場所放置', '造表2 的 _寫場所搬、處屬、守1／守3', '東西在哪裡、放進／拿出／搬到另一處'), ('給與還', '造表2 的 事件（移轉）、省略還原 的 給／還 改寫、守5／守6', 'gave／lent／returned／received；誰的帳'), ('分數百分', '造表2 的 分數事件、部分佔整體', 'three fifths of、20 percent、half of them'), ('價錢交易', '造表2 的 交易（單價、買賣、找零）', 'costs、$、each 帶錢、change'), ('形狀', '形幹.py', '長方形／正方形 面積、周長'), ('平均', '造表2 的 _問均', 'average／mean'), ('問句', '造表2 的 _問2、省略還原.問句還原', '題身讀得懂、問法不認'), ('句型還原', '省略還原（代名詞、省略、被動、分詞、句首副詞）、子句拆', '句子太長、被動、倒裝、代名詞指誰不明')]
_幹區 = {'率': '速率時間', '時間': '速率時間', '換算': '每份幾個', '平分': '每份幾個', '比較': '比較說法', '部分': '上位總稱', '存量': '場所放置', '分數事件': '分數百分', '交易': '價錢交易', '形': '形狀', '屬性': '每份幾個', '事件': '給與還', '態': '給與還'}
_序 = [r[0] for r in 區表]
_拒因區 = [('率|時段|每當|per |每…|「每', '速率時間'), ('each|every|平分|整除|不是整數|除不盡', '每份幾個'), ('比較|倍|more|fewer|問差', '比較說法'), ('上位|總稱|整體|其餘|清單', '上位總稱'), ('場所|那裡|搬|放進|處', '場所放置'), ('給|還|方向不知|持有者|起始|未知起始|沒有這個物的帳', '給與還'), ('分數|百分|percent', '分數百分'), ('價|找零|付款|\\$', '價錢交易'), ('平均|average', '平均'), ('問句|問的', '問句'), ('主詞|代名詞|he／she|記號沒被|讀不出|子句|被動', '句型還原')]
_文區 = [('\\bper (?:hour|minute|day|week|second)\\b|\\b(?:each|every) (?:hour|minute|day|week)\\b|\\bspeed\\b|\\brate\\b', '速率時間'), ('\\bpercent\\b|%|\\b(?:half|third|quarter|fifths?|sixths?|sevenths?|eighths?|tenths?) of\\b', '分數百分'), ('\\$|\\bdollars?\\b|\\bcents?\\b|\\bcosts?\\b|\\bprice\\b', '價錢交易'), ('\\brectang|\\bsquare\\b|\\bperimeter\\b|\\barea\\b', '形狀'), ('\\baverage\\b|\\bmean\\b', '平均'), ('\\b(?:more|fewer|less) [a-z ]*than\\b|\\btimes as\\b|\\btwice\\b|\\bhalf as\\b', '比較說法'), ('\\b(?:each|every|equally|evenly)\\b', '每份幾個'), ('\\b(?:puts?|moves?|takes?|removes?|pours?) [^.]*\\b(?:into|out of|from|onto)\\b', '場所放置'), ('\\b(?:gave|gives|lent|lends|returned|returns|received|receives|borrowed)\\b', '給與還'), ('\\b(?:fruit|animals?|insects?|vehicles?|toys|pets|vegetables|flowers|instruments) (?:in all|altogether|in total)\\b|\\bpieces of fruit\\b', '上位總稱')]
_總稱 = '\\b(?:fruits?|animals|insects|pets|vehicles|toys|tools|vegetables|flowers|birds|instruments|creatures|clothes|drinks|snacks|bugs|plants|shapes|coins|utensils|furniture)\\b'

def 判(q):
    import 造表2 as Z
    try:
        v, t = Z.解(q)
    except Exception as e:
        v, t = (None, '例外 ' + repr(e)[:60])
    if v is not None:
        幹們 = [a for a, _b in (tuple(x) for x in getattr(Z, '走過', []) or [])]
        區們 = [_幹區[a] for a in 幹們 if a in _幹區]
        if 區們:
            return {'區': max(區們, key=lambda r: -_序.index(r)), '樹': '答', '值': str(v), '拒因': '', '依': '枝'}
        for rx, 區 in _文區:
            if re.search(rx, q):
                return {'區': 區, '樹': '答', '值': str(v), '拒因': '', '依': '題文'}
        return {'區': '給與還' if re.search('移轉', str(t)) else '其他', '樹': '答', '值': str(v), '拒因': '', '依': '表'}
    因 = str(t).split('\n')[0][:80]
    問 = 題文正規.切句(q.strip(), '舊一格')[-1]
    if re.search(_總稱, 問) and (not re.search(_總稱, q[:len(q) - len(問)])):
        return {'區': '上位總稱', '樹': '拒', '值': None, '拒因': 因, '依': '題文（問句問總稱、題身沒有這個字）'}
    for rx, 區 in _文區:
        if re.search(rx, q):
            return {'區': 區, '樹': '拒', '值': None, '拒因': 因, '依': '題文'}
    for rx, 區 in _拒因區:
        if re.search(rx, 因):
            return {'區': 區, '樹': '拒', '值': None, '拒因': 因, '依': '拒因'}
    return {'區': '其他', '樹': '拒', '值': None, '拒因': 因, '依': ''}
