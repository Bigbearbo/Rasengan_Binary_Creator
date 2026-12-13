# -*- coding: utf-8 -*-
from fractions import Fraction
from ..介面 import 候選, 積木, 證書, 不知道

class 分層核心(積木):
    名 = '分層核心'
    說明 = '平資訊句 → 領域層概念（買賣／行程／產出）→ 單一底層解；只在程式腦拒答時出候選'
    擁有者 = '視窗Claude（Fable）／讀題統合v2'
    版本 = '0.71'
    寬 = False
    層 = 1
    比例份 = False

    def 適用(self, 題, 基底):
        return 基底.get('status') != 'ok'

    def 解(self, 題, 環境):
        from 分層 import 轉換層
        守 = 轉換層.腦行守門(環境.B, 題.資訊句) if 環境 is not None and getattr(環境, 'B', None) is not None else None
        守 = 轉換層.疊(守, 轉換層.層守門(題.資訊句))
        r = 轉換層.答(題.資訊句, 比例份=self.比例份, 開=轉換層.寬 if self.寬 else None, 行守門=守, 題文=getattr(題, '原題', None) or None)
        if r['status'] != 'ok':
            return 不知道(r['reason'])
        if not r['式'] or not r['用了行']:
            return 不知道('沒有式或沒有用到的行（證書不完整）')
        try:
            if 轉換層.算式(r['式']) != Fraction(r['value']):
                return 不知道('式算回去和答案不一致')
        except Exception as e:
            return 不知道(f'式算不回去：{type(e).__name__}')
        呼 = '、'.join((f'{k}×{n}' for k, n in sorted(r['概念呼叫'].items()))) or '只用底層'
        註 = [f"分層核心：資訊句概念 {r['概念']}"]
        if r['待決乘積']:
            註.append(f"分層核心：有 {r['待決乘積']} 個和所求相連的乘積沒定（所求已由一次式唯一決定）")
        return 候選(值=r['value'], 證書=證書(積木=self.名, 關係=f'分層底層解出唯一值；領域概念：{呼}', 用了行=r['用了行'], 式=r['式'], 註記=註))

class 分層核心_比例份(分層核心):
    名 = '分層核心_比例份'
    說明 = '分層核心＋式子裡的 比例份(現在／起, ？, f)（其中幾成是照現在的量算）；錯的多半是每天／每年重複沒讀出來'
    比例份 = True

class 分層核心_寬(分層核心):
    名 = '分層核心_寬'
    說明 = '分層核心＋寬模式（方程、起始與現在之間的隱含變化、換算、目標／預設值）；給正版讀題卡用'
    寬 = True

class 分層核心_標準句(分層核心):
    名 = '分層核心_標準句'
    說明 = '題目句子全是標準句（標準說法表）時，分層自己讀、自己算；有一句讀不懂就不知道'
    寬 = True

    def 解(self, 題, 環境):
        from 分層 import 正規句, 轉換層
        句 = [x for x in getattr(題, '句', None) or [] if isinstance(x, str) and x.strip()]
        if len(句) < 2 or not 句[-1].strip().endswith('?'):
            return 不知道('沒有整題句子，或最後一句不是問句')
        卡 = 正規句.讀(句)
        未 = [s['參數'][0] for s in 卡 if s['概念'] == '未讀']
        if 未:
            return 不知道(f'不是標準句：{未[0][:60]}')
        r = 轉換層.答(卡, 開=轉換層.寬, 行守門=轉換層.層守門(卡))
        if r['status'] != 'ok':
            return 不知道(r['reason'])
        if not r['式'] or not r['用了行']:
            return 不知道('沒有式或沒有用到的行（證書不完整）')
        try:
            if 轉換層.算式(r['式']) != Fraction(r['value']):
                return 不知道('式算回去和答案不一致')
        except Exception as e:
            return 不知道(f'式算不回去：{type(e).__name__}')
        return 候選(值=r['value'], 證書=證書(積木=self.名, 關係='標準句由分層讀成卡、底層解出唯一值', 用了行=r['用了行'], 式=r['式'], 註記=[f"分層核心_標準句：概念 {r['概念']}"]))
積木們 = [分層核心(), 分層核心_比例份(), 分層核心_寬(), 分層核心_標準句()]
