# -*- coding: utf-8 -*-
import json
import os
import re
_殼快取 = None

def 載(路徑=None):
    global _殼快取
    if 路徑 is None and _殼快取 is not None:
        return _殼快取
    預設路 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '問句殼.json')
    實路 = 路徑 or 預設路
    with open(實路, 'r', encoding='utf-8') as f:
        資 = json.load(f)
    殼編 = []
    for 條 in 資.get('殼們', []):
        殼編.append({**條, '_式': re.compile(條['樣式'])})
    資['_殼編'] = 殼編
    if 路徑 is None:
        _殼快取 = 資
    return 資

def _剝前綴後綴(文, 殼資):
    s = 文.strip().rstrip('？?。．.')
    尾虛詞 = set(殼資.get('虛詞', []))
    改 = True
    while 改 and s:
        改 = False
        for w in 殼資.get('前綴詞', []):
            if s.startswith(w):
                s = s[len(w):].lstrip('，,：: ')
                改 = True
                break
        for w in 尾虛詞:
            if len(s) > len(w) and s.endswith(w):
                if w in ('呢', '嗎', '呀', '啊'):
                    s = s[:-len(w)].strip()
                    改 = True
                    break
    return s

def 拆殼(問句, *, 殼資=None):
    資 = 殼資 or 載()
    原 = _剝前綴後綴(問句, 資)
    for 條 in 資['_殼編']:
        m = 條['_式'].match(原)
        if not m:
            continue
        群 = m.groupdict()
        尾 = (群.get('尾') or '').strip()
        量詞提示 = ''
        for u in 資.get('量詞', []):
            if 尾.endswith(u):
                量詞提示 = u
                break
        if 條['運算'] == '差' and '甲' in 群 and ('乙' in 群):
            甲段 = (群.get('甲') or '').strip()
            乙段 = (群.get('乙') or '').strip()
            物前 = (群.get('物_前') or '').strip()
            物後 = (群.get('物') or '').strip()
            描述 = ' '.join((x for x in (甲段, 乙段, 物前, 物後) if x))
            return {'殼': 條['殼'], '運算': '差', '方向': 條.get('方向', '甲減乙'), '依': '', '甲': 甲段, '乙': 乙段, '描述': 描述, '物段': 物後 or 物前, '量詞提示': 量詞提示, '原文': 原}
        前段 = (群.get('前') or '').strip()
        物段 = (群.get('物') or '').strip()
        return {'殼': 條['殼'], '運算': 條['運算'], '方向': 條.get('方向', ''), '依': 條.get('依', ''), '甲': '', '乙': '', '描述': f'{前段} {物段}'.strip(), '前段': 前段, '物段': 物段, '量詞提示': 量詞提示, '原文': 原}
    return None

def _正規物名(字, 殼資):
    s = (字 or '').strip()
    for 虛 in ('的', '色', '種', '類'):
        s = s.replace(虛, '')
    同義 = 殼資.get('同義頭', {})
    for 鍵 in sorted(同義.keys(), key=len, reverse=True):
        if s.endswith(鍵):
            return s[:len(s) - len(鍵)] + 同義[鍵]
    return s

def _取頭詞(物, 殼資):
    同義 = 殼資.get('同義頭', {})
    for 鍵 in sorted(同義.keys(), key=len, reverse=True):
        if 物.endswith(鍵):
            return 同義[鍵]
    for 泛 in sorted(殼資.get('泛詞', []), key=len, reverse=True):
        if 物.endswith(泛):
            return 同義.get(泛, 泛)
    return 同義.get(物, 物)

def 讀描述(片段, *, 已知人=(), 已知物=(), 殼資=None, 時點預設=None):
    資 = 殼資 or 載()
    文 = (片段 or '').strip()
    時點 = 時點預設
    for c in 資.get('起詞', []):
        if c in 文:
            時點 = '初'
            文 = 文.replace(c, ' ')
            break
    if 時點 is None:
        for c in 資.get('末詞', []):
            if c in 文:
                時點 = '末'
                文 = 文.replace(c, ' ')
                break
    合計示 = any((w in 文 for w in 資.get('合計詞', [])))
    剩示 = any((w in 文 for w in 資.get('剩詞', [])))
    誰們 = []
    for p in sorted(已知人, key=len, reverse=True):
        if p and p != '整體' and (p in 文):
            if p not in 誰們:
                誰們.append(p)
            文 = 文.replace(p, ' ')
    誰們.sort(key=lambda p: (片段 or '').find(p))
    清 = 文
    for w in sorted(資.get('前綴詞', []) + 資.get('合計詞', []) + 資.get('剩詞', []) + 資.get('集合連詞', []), key=len, reverse=True):
        清 = 清.replace(w, ' ')
    for 殘 in ('平均', '每人', '每個人', '每位', '每名', '他們', '她們', '兩人', '兩個人', '三人', '大家', '各', '分到', '分得', '分給', '可以', '可', '能', '有', '剩下', '剩餘', '還有', '總數', '一共有', '共有'):
        清 = 清.replace(殘, ' ')
    字塊 = [b.strip() for b in 清.split() if b.strip()]
    過濾塊 = []
    虛詞集 = set(資.get('虛詞', []))
    for b in 字塊:
        t = b
        while t and t[0] in 虛詞集:
            t = t[1:]
        while t and t[-1] in 虛詞集:
            t = t[:-1]
        if t and t not in 資.get('量詞', []):
            過濾塊.append(t)
    物詞 = ''.join(過濾塊)
    return {'誰們': 誰們, '時點': 時點 or '末', '合計示': 合計示, '剩示': 剩示, '物詞': 物詞, '原始描述': 片段}

def _物相容(問物詞, 實物, *, 殼資, 量詞提示='', 實單位=''):
    if not 問物詞:
        if 量詞提示 and 實單位 and (量詞提示 != 實單位):
            return False
        return True
    規問 = _正規物名(問物詞, 殼資)
    規實 = _正規物名(實物, 殼資)
    if not 規問:
        return True
    if 規問 == 規實:
        return True
    問頭 = _取頭詞(規問, 殼資)
    實頭 = _取頭詞(規實, 殼資)
    if 規問 == 問頭 and (問頭 == 實頭 or 規實.endswith(問頭) or 實頭 == 問頭):
        return True
    if len(規問) > len(問頭) and 規問.endswith(問頭):
        問修 = 規問[:-len(問頭)]
        if 問頭 == 實頭 and 問修 and 規實.startswith(問修):
            return True
    if 規問 in ('錢', '金額', '元', '零用錢') and (實單位 == '元' or 實物 == '錢'):
        return True
    return False

def 鎖定並比對事實(問句, *, 帳條目, 人物簿, 子類頭表=None, 讀取查表群=None, 讀取查表人物=None, 殼資=None):
    資 = 殼資 or 載()
    殼果 = 拆殼(問句, 殼資=資)
    if not 殼果:
        return None
    子類頭 = 子類頭表 or {}
    已知人 = [p for p in 人物簿.keys() if p not in ('整體', '他', '她', '他們', '她們')]
    實條 = [t for t in 帳條目 if t.get('種類') != '子類合計']
    總條 = [t for t in 帳條目 if t.get('種類') == '子類合計']
    已知物 = []
    見物 = set()
    for t in 帳條目:
        w = t.get('物', '')
        if w and w not in 見物:
            見物.add(w)
            已知物.append(w)
    運 = 殼果['運算']
    量詞提示 = 殼果.get('量詞提示', '')
    預設時點 = '初' if 運 == '起初' else None
    if 運 == '差' and 殼果.get('甲') and 殼果.get('乙'):
        甲描 = 讀描述(殼果['甲'], 已知人=已知人, 已知物=已知物, 殼資=資, 時點預設='末')
        乙描 = 讀描述(殼果['乙'], 已知人=已知人, 已知物=已知物, 殼資=資, 時點預設='末')
        if 讀取查表人物:
            for 子描, 原段 in ((甲描, 殼果['甲']), (乙描, 殼果['乙'])):
                if not 子描['誰們']:
                    for 代 in ('他', '她'):
                        if 代 in 原段:
                            真名, _ = 讀取查表人物(代, 原段)
                            子描['誰們'] = [真名]
                            break
        尾描 = 讀描述(殼果.get('物段', ''), 已知人=已知人, 已知物=已知物, 殼資=資, 時點預設='末')
        問物 = 尾描['物詞'] or 甲描['物詞'] or 乙描['物詞']
        if 甲描['誰們'] and 乙描['誰們']:
            甲人, 乙人 = (甲描['誰們'][0], 乙描['誰們'][0])
            甲槽們, _ = _鎖單造(甲人, 問物, 實條, 總條, 資, 量詞提示, '末', 子類頭, 問句)
            乙槽們, _ = _鎖單造(乙人, 問物, 實條, 總條, 資, 量詞提示, '末', 子類頭, 問句)
            return {'運算': '差', '方向': 殼果['方向'], '甲槽': 甲槽們, '乙槽': 乙槽們, '問物': 問物, '殼': 殼果['殼']}
        甲物詞 = 甲描['物詞']
        乙物詞 = 乙描['物詞']
        if 甲物詞 and 乙物詞:
            所有人 = 甲描['誰們'] or 乙描['誰們'] or (已知人 if len(已知人) == 1 else ['整體'] if any((t['人'] == '整體' for t in 實條)) else [])
            if not 所有人 and len(已知人) > 1:
                候 = '、'.join(已知人)
                raise ValueError(f'資訊不足：問句「{問句}」未指明人物，候選：{候}')
            人 = 所有人[0] if 所有人 else '整體'
            甲槽, _ = _鎖單造(人, 甲物詞, 實條, 總條, 資, 量詞提示, '末', 子類頭, 問句)
            乙槽, _ = _鎖單造(人, 乙物詞, 實條, 總條, 資, 量詞提示, '末', 子類頭, 問句)
            return {'運算': '差', '方向': 殼果['方向'], '甲槽': 甲槽, '乙槽': 乙槽, '問物': 甲物詞, '殼': 殼果['殼']}
    描 = 讀描述(殼果['描述'], 已知人=已知人, 已知物=已知物, 殼資=資, 時點預設=預設時點)
    if not 描['誰們'] and 讀取查表群:
        for 群關鍵 in ('兩個人', '兩人', '三人', '他們', '她們'):
            if 群關鍵 in 問句:
                果 = 讀取查表群(群關鍵, 問句)
                if 果:
                    人組, 據 = 果
                    描['誰們'] = list(人組)
                    描['查表依據'] = 據
                    break
    if not 描['誰們'] and 讀取查表人物:
        for 代 in ('他', '她'):
            if 代 in 問句:
                果 = 讀取查表人物(代, 問句)
                if 果:
                    真名, 據 = 果
                    描['誰們'] = [真名]
                    描['查表依據'] = 據
                    break
    問物 = 描['物詞']
    時點 = '初' if 運 == '起初' else 描['時點']
    if 運 == '差':
        目標人 = 描['誰們'] or 已知人
        if len(目標人) < 2:
            raise ValueError(f"資訊不足：問句「{問句}」要求兩造差值，但已寫事實人物不足（既有：{', '.join(目標人) or '無'}）")
        if len(目標人) > 2:
            raise ValueError(f"資訊不足：問句「{問句}」未指明是哪兩人比差值，候選：{'、'.join(目標人)}")
        甲人, 乙人 = (目標人[0], 目標人[1])
        甲槽, _ = _鎖單造(甲人, 問物, 實條, 總條, 資, 量詞提示, '末', 子類頭, 問句)
        乙槽, _ = _鎖單造(乙人, 問物, 實條, 總條, 資, 量詞提示, '末', 子類頭, 問句)
        return {'運算': '差', '方向': 殼果.get('方向', '兩造絕對'), '甲槽': 甲槽, '乙槽': 乙槽, '問物': 問物, '殼': 殼果['殼']}
    明細匹配, 去重總匹配 = _篩選並去重槽(誰們=描['誰們'], 問物=問物, 量詞提示=量詞提示, 實條=實條, 總條=總條, 殼資=資, 子類頭=子類頭)
    if not 明細匹配 and (not 去重總匹配):
        已有人文 = '、'.join(已知人) or '無'
        已有物文 = '、'.join(已知物) or '無'
        raise ValueError(f'資訊不足：問句「{問句}」在已寫事實中鎖不到對應項目（已寫人物：{已有人文}；已寫物品：{已有物文}）')
    使用槽 = 明細匹配 if 明細匹配 else 去重總匹配
    實人集 = []
    for t in 使用槽:
        if t['人'] not in 實人集:
            實人集.append(t['人'])
    if 運 in ('量', '剩', '起初') and (not 描['合計示']) and (not 描['誰們']) and (len([p for p in 實人集 if p != '整體']) > 1):
        候選人 = '、'.join((f"{p}（{t['依據']}）" for p in 實人集 for t in [next((x for x in 使用槽 if x['人'] == p))]))
        raise ValueError(f'資訊不足：問句「{問句}」未指明是誰的，已寫事實中有多個候選人物：{候選人}')
    實頭集 = []
    for t in 使用槽:
        h = 子類頭.get(t['物'], (t['物'], ''))[0] if t['物'] in 子類頭 else _取頭詞(_正規物名(t['物'], 資), 資)
        鍵 = h or t['物']
        if 鍵 not in 實頭集:
            實頭集.append(鍵)
    if not 問物 and len(實頭集) > 1:
        候選物 = '、'.join((f"{t['物']}（{t['依據']}）" for t in 使用槽))
        raise ValueError(f'資訊不足：問句「{問句}」未指明所問物品，已寫事實中有多個候選：{候選物}')
    if 運 in ('量', '剩', '起初') and (not 描['合計示']) and (len(實頭集) > 1):
        候選物 = '、'.join((f"{t['物']}（{t['依據']}）" for t in 使用槽))
        raise ValueError(f'資訊不足：問句「{問句}」對應到多種不同物品，請指明或使用合計問法（候選：{候選物}）')
    if 運 == '每份':
        人數 = len(描['誰們']) if len(描['誰們']) >= 2 else None
        if 人數 is None and 殼果.get('依') == '人':
            具名人 = [p for p in 已知人 if p != '整體']
            if len(具名人) >= 2:
                人數 = len(具名人)
        return {'運算': '每份', '槽們': 使用槽, '時點': 時點, '除數人名們': 描['誰們'] or [p for p in 已知人 if p != '整體'], '人數': 人數, '問物': 問物 or 使用槽[0]['物'], '殼': 殼果['殼'], '查表依據': 描.get('查表依據', '')}
    return {'運算': 運, '槽們': 使用槽, '時點': 時點, '問物': 問物 or 使用槽[0]['物'], '殼': 殼果['殼'], '已去重總計': bool(明細匹配 and 去重總匹配), '查表依據': 描.get('查表依據', '')}

def _篩選並去重槽(*, 誰們, 問物, 量詞提示, 實條, 總條, 殼資, 子類頭):
    明細匹配 = []
    見鍵 = set()
    for t in 實條:
        if 誰們 and t['人'] not in 誰們:
            continue
        if not _物相容(問物, t['物'], 殼資=殼資, 量詞提示=量詞提示, 實單位=t.get('單位', '')):
            continue
        鍵 = (t['人'], t['物'])
        if 鍵 not in 見鍵:
            見鍵.add(鍵)
            明細匹配.append(t)
    明細頭集 = set()
    for t in 明細匹配:
        h = 子類頭.get(t['物'], (t['物'], ''))[0] if t['物'] in 子類頭 else _取頭詞(_正規物名(t['物'], 殼資), 殼資)
        明細頭集.add((t['人'], h))
    去重總匹配 = []
    for t in 總條:
        if 誰們 and t['人'] not in 誰們:
            continue
        if not _物相容(問物, t['物'], 殼資=殼資, 量詞提示=量詞提示, 實單位=t.get('單位', '')):
            continue
        h = 子類頭.get(t['物'], (t['物'], ''))[0] if t['物'] in 子類頭 else _取頭詞(_正規物名(t['物'], 殼資), 殼資)
        if (t['人'], h) in 明細頭集 or any((m_h == h for _, m_h in 明細頭集 if t['人'] == '整體')):
            continue
        鍵 = (t['人'], t['物'])
        if 鍵 not in 見鍵:
            見鍵.add(鍵)
            去重總匹配.append(t)
    return (明細匹配, 去重總匹配)

def _鎖單造(人名, 問物, 實條, 總條, 殼資, 量詞提示, 時點, 子類頭, 問句):
    明細, 總 = _篩選並去重槽(誰們=[人名] if 人名 else [], 問物=問物, 量詞提示=量詞提示, 實條=實條, 總條=總條, 殼資=殼資, 子類頭=子類頭)
    用 = 明細 or 總
    if not 用:
        人有 = [t for t in 實條 if t['人'] == 人名]
        if not 人有:
            raise ValueError(f'資訊不足：問句「{問句}」中找不到「{人名}」的事實紀錄')
        候 = '、'.join((f"{t['物']}（{t['依據']}）" for t in 人有))
        raise ValueError(f'資訊不足：問句「{問句}」中「{人名}」沒有「{問物}」的事實（{人名}現有：{候}）')
    if not 問物 and len({t['物'] for t in 用}) > 1:
        頭們 = {子類頭.get(t['物'], (t['物'], ''))[0] if t['物'] in 子類頭 else _取頭詞(_正規物名(t['物'], 殼資), 殼資) for t in 用}
        if len(頭們) > 1:
            候 = '、'.join((f"{t['物']}（{t['依據']}）" for t in 用))
            raise ValueError(f'資訊不足：問句「{問句}」中「{人名}」持有不只一種物品，無法確定所求（候選：{候}）')
    return (用, 總)
