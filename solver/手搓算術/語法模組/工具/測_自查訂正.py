# -*- coding: utf-8 -*-
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
sys.stdout.reconfigure(encoding='utf-8')
import 訂正吸收 as T
import 語法查詢庫 as G
學原 = T.學
壞 = []

def 驗(名, 條件, 說=''):
    print(('✓ ' if 條件 else '✗ ') + 名 + (f'：{說}' if 說 else ''))
    if not 條件:
        壞.append(名)
驗('變形 lose VBD', T._變形('lose', 'VBD') == 'lost')
驗('變形 give VBZ', T._變形('give', 'VBZ') == 'gives')
驗('變形 eat VBG', T._變形('eat', 'VBG') == 'eating')
驗('變形 collect VBN', T._變形('collect', 'VBN') == 'collected')
fn = T.框架補詞('misplace', 'VBD')
驗('FrameNet misplace → lost', any((r == 'lost' for r, _ in fn)), str(fn))
驗('FrameNet count 不在白名單', T.框架補詞('count', 'VBD') == [])
q, a = ('Tom had 12 apples. He misplaced 5 apples. How many apples does Tom have left?', '7')
變, 因 = T.拆巧合換數字(q, a)
驗('拆巧合換數字 造得出', bool(變), 因 or str(變))
if 變:
    t, g = 變
    nums = [int(x) for x in __import__('re').findall('\\d+', t)]
    驗('拆巧合 標答跟著算式', int(g) == nums[0] - nums[1], f'{t} → {g}')
    反, 說 = T.換所求(t)
    驗('反例 只換所求', bool(反) and 反 != t, f'{說}｜{反}')
反, 說 = T.換所求('Zach scored 42 points. Ben scored 21 points. How many points did Zach score?')
驗('反例 換人', 反 is not None and 'did Ben score' in 反, 說)
tok = G.剖(['He misplaced 5 apples.'])[0]
跨 = G.說法跨(tok)
驗('說法跨 找到動詞', any((tok[i][0] == 'misplaced' for i, _j in 跨)), str(跨))
i, j = next(((i, j) for i, j in 跨 if tok[i][0] == 'misplaced'))
k1 = G.骨架(tok, i, j)
tok2 = G.剖(['She lost 3 pencils.'])[0]
i2, j2 = next(((i, j) for i, j in G.說法跨(tok2) if tok2[i][0] == 'lost'))
驗('骨架相同（只差一個說法）', k1 == G.骨架(tok2, i2, j2), f'{k1}')
import json, os, re, tempfile
q1 = 'While playing basketball Team A scored 18 points. If each person scored 2 points, how many people were playing?'
q2 = 'Zach scored 42 points. Ben scored 21 points. How many points did Zach score?'
條 = {'主詞': ['team', 'person'], '受詞': ['points']}
位 = [m.start() for m in re.finditer('scored', q1)]
驗('合條件 主詞是隊伍＋後面有 points', T.合條件(q1, 位[0], 位[0] + 6, 條))
驗('合條件 each person 也算主詞', T.合條件(q1, 位[1], 位[1] + 6, 條))
p = q2.index('scored')
驗('合條件 主詞是人名 → 不套', not T.合條件(q2, p, p + 6, 條))
p3 = q2.rindex('score')
驗('合條件 限陳述句：問句不套', not T.合條件(q2, p3, p3 + 5, {'句型': '陳述句'}))
驗('合條件 後接數字', T.合條件(q2, p, p + 6, {'後接數字': True}) and (not T.合條件(q2, p, p + 6, {'後接數字': False})))
驗('合條件 句不含 片語', not T.合條件(q1, 位[1], 位[1] + 6, {'句不含': ['each person']}) and T.合條件(q1, 位[0], 位[0] + 6, {'句不含': ['each person']}))
驗('合條件 空條件＝全套', T.合條件(q2, p, p + 6, {}))
驗('條件說', '主詞是 team/person' in T.條件說(條) and '後面有 points' in T.條件說(條), T.條件說(條))
c, 改, 理 = T.解析條件('好的 {"subject_any": ["Team", "12 kids"], "object_any": ["points"], "next_is_number": true, "sentence_type": "statement", "sentence_not": [], "why": "team totals"} 完')
驗('解析條件 收字、丟數字', c == {'主詞': ['team'], '受詞': ['points'], '後接數字': True, '句型': '陳述句'} and 改 is None, str(c))
c, 改, 理 = T.解析條件('{"subject_any": [], "object_any": [], "why": "cannot separate"}')
驗('解析條件 沒給條件 → None', c is None and '找不到' in 理, 理)
c, 改, 理 = T.解析條件('{"rewrite": {"from": "pays a delivery charge of", "to": "pays"}, "why": "fee"}')
驗('解析條件 只給改寫', c == {} and 改 == ('pays a delivery charge of', 'pays'), str((c, 改)))
驗('解析條件 沒 JSON', T.解析條件('I think team')[0] is None)
過例 = [{'來': '外池', '題': q1, '前': '拒', '後': '對', '標': '9'}]
沒例 = [{'來': '外池', '題': q2, '前': '對', '後': '錯', '標': '42'}]
題 = T.追問題('scored', 'got', 過例, 沒例, None, 2)
驗('追問題 問條件不問答案', 'Do NOT solve' in 題 and 'round 2' in 題 and ('F1.' in 題) and ('P1.' in 題) and ('"42"' not in 題) and ('標' not in 題))
驗('追問題 沒有改寫欄（來源題讀得出時）', '"rewrite"' not in 題)
驗('追問題 可換時給改寫欄', '"rewrite"' in T.追問題('pays a delivery charge of', 'pays a delivery fee of', [], 沒例, 前因='x', 可換=True))
題改 = T.追問題('pays a delivery charge of', 'pays a delivery fee of', [], 沒例, 前因='問句讀不出所求', 可換=True, 只改寫=True)
驗('追問題 只改寫模式：不問條件、只要改寫、拒因翻英文', '"rewrite"' in 題改 and 'subject_any' not in 題改 and ('what the question asks' in 題改) and ('Do NOT solve' in 題改))
新, 丟 = T.去專名({'主詞': ['team', 'chuck', 'blue'], '非主詞': ['ashford']}, ['Chuck, the captain of the Blue Team, lives in Ashford.', 'Team A scored 18 points.'])
驗('去專名 丟 Chuck／Blue／Ashford、留 team', 新 == {'主詞': ['team']} and sorted(丟) == ['ashford', 'blue', 'chuck'], f'{新} {丟}')
tmp = Path(tempfile.mkdtemp())
原CAND, 原事件, 原追問 = (T.CAND, T.事件檔, T.追問檔)
T.CAND, T.事件檔, T.追問檔 = (tmp / '候選.jsonl', tmp / '事件.jsonl', tmp / '追問.jsonl')
T.寫候選([{'id': 't393a', '層': '詞', '左': 'scored', '右英': 'got', '狀態': '自學', '來源': '追問:假', '版本': 1, '條件': 條, '來源題': q1}])
os.environ.pop('訂正候選試', None)
n1, _u1 = T.正規化(q1)
n2, _u2 = T.正規化(q2)
驗('正規化 條件內才換', n1.count('got') == 2 and n2 == q2, f'{n1}｜{n2}')
T.寫候選([{'id': 't393b', '層': '詞', '左': 'scored', '右英': 'got', '右': 'got', '狀態': '待驗', '來源': '自查', '版本': 1, '來源題': q1, '答': '9'}])
次 = {'學': 0, '問': []}
T.追問例 = lambda d, 細=None: (過例, 沒例 * 3, [q1])
T._本小時模型條數 = lambda: 0
T.time.sleep = lambda s: None

def 假模型(p):
    次['問'].append(p)
    return ('假', '{"subject_any": ["team", "person"], "object_any": ["points"], "why": "only team or per-person scores"}')

def 假學(題文, 答, 訂正, 排程=True, 來源='使用者', 依據=None, 狀態們=None):
    次['學'] += 1
    列 = [x for x in T.讀候選() if x.get('id') != 't393n']
    列.append({'id': 't393n', '層': '詞', '左': 訂正['左'], '右英': 訂正['右'], '來源': 來源, '條件': 訂正.get('條件'), '狀態': 假學.狀態們[min(次['學'], len(假學.狀態們)) - 1], '來源題': 題文, '答': 答, '版本': 次['學']})
    T.寫候選(列)
    return [f"⏳ 假門檻 第{次['學']}次 ✗"]
T._叫模型 = 假模型
T.學 = 假學
假學.狀態們 = ['待驗', '自學']
結, 紀 = T.追問('t393b', 3, 印=lambda s: None)
驗('追問 第二輪生效', 結 == '生效' and len(紀) == 2 and (次['學'] == 2), f'{結} {len(紀)}')
驗('追問 第二輪提問帶 round 2', len(次['問']) == 2 and 'round 2' in 次['問'][1])
驗('追問 窄化條件傳進 學()', next((x for x in T.讀候選() if x['id'] == 't393n'))['條件'] == 條)
T.寫候選([{'id': 't393c', '層': '詞', '左': 'scored', '右英': 'got', '右': 'got', '狀態': '待驗', '來源': '自查', '版本': 1, '來源題': q1, '答': '9'}])
次.update(學=0, 問=[])
假學.狀態們 = ['待驗']
結, 紀 = T.追問('t393c', 3, 印=lambda s: None)
放 = {x['id']: x for x in T.讀候選()}
驗('追問 三輪不過 → 放棄＋寫卡在哪', 結 == '放棄' and len(紀) == 3 and (放['t393c']['狀態'] == '放棄') and ('卡在' in 放['t393c'].get('放棄因', '')), 放['t393c'].get('放棄因', ''))
T._叫模型 = lambda p: ('假', '{"subject_any": ["coach"], "why": "x"}')
T.寫候選([{'id': 't393d', '層': '詞', '左': 'scored', '右英': 'got', '右': 'got', '狀態': '待驗', '來源': '自查', '版本': 1, '來源題': q1, '答': '9'}])
次.update(學=0)
結, 紀 = T.追問('t393d', 1, 印=lambda s: None)
驗('追問 窄過頭（要救的題套不到）不送 學()', 次['學'] == 0 and '窄過頭' in 紀[0]['結果'], 紀[0].get('結果', ''))
驗('追問紀錄寫進追問檔', T.追問檔.exists() and len(T.追問檔.read_text(encoding='utf-8').splitlines()) >= 5)
原卡們, 原學, 原碼序 = (T._卡們, T._學, T._碼序)
T._碼序 = lambda ws: [n for _, n in ws]
q16 = "A box contains 3 of Ana's 15 cards. How many of Ana's cards are in the box?"
壞卡, 好卡 = ("A box contains 3 of Ana's 15 pencils.", "A box holds 3 of Ana's 15 cards.")

def 攔學(送):
    return lambda q, a, d, s=True, o='', 依據=None: (送.append(d), ['📘 攔截'])[1]

def 句層跑(卡, 師句):
    T.寫候選([])
    T._已知句 = None
    T._卡們 = lambda: [('測', str(i), s, '3') for i, s in enumerate(卡)]
    送 = []
    T._學 = 攔學(送)
    行 = 學原(q16, '3', {'層': '句', '句號': 1, '左': '第1句', '右': 師句}, False, '測教師')
    return (送, [x for x in T.讀候選() if x.get('層') == '句'], 行)
送, 句, 行 = 句層跑([壞卡], 好卡)
驗('句層 教師改 holds、只有 pencils 卡 → cards=pencils 被擋、留待學', not 送 and 句 and (句[0]['狀態'] == '待學') and any((x['右'] == 'pencils' and 'pencils' in x['差異'] for x in 句[0]['推測候選'])), 行[0])
送, 句, 行 = 句層跑([壞卡], "Three of Ana's 15 cards are inside a box.")
驗('句層 教師改 inside（結構改寫）→ cards=pencils 也被擋、留原句', not 送 and 句 and (句[0]['狀態'] == '待學') and 句[0].get('原句'), 行[0])
送, 句, 行 = 句層跑([壞卡, 好卡], 好卡)
驗('句層 有相合卡 → 改選 contains=holds、來源 教師直接訂正', len(送) == 1 and (送[0]['左'], 送[0]['右'], 送[0].get('候選來源')) == ('contains', 'holds', '教師直接訂正'), str(送))
送, 句, 行 = 句層跑([好卡], "A box holds 4 of Ana's 15 cards.")
驗('句層 教師句改了數字 → 不當同義詞學、待學', not 送 and 句 and (句[0]['狀態'] == '待學') and ('數字' in 句[0]['推測候選'][0]['差異']), 行[0])
S16 = T._詞們('A box contains 3 cards.')
驗('相合 同詞根算數（holding ↔ holds）、不相干的擋', T._右不合(S16, 'A box is holding 3 cards.', 'contains', 'holds') is None and T._右不合(S16, 'A box holds 3 cards.', 'contains', 'pencils') is not None)
送 = []
T._學 = 攔學(送)
學原(q16, '3', {'層': '詞', '左': 'contains', '右': 'holds'}, False, '測教師')
驗('詞層 教師直接訂正照常送 _學（不受相合檢查影響）', len(送) == 1 and (送[0]['左'], 送[0]['右']) == ('contains', 'holds'))
T._卡們, T._學, T._碼序 = (原卡們, 原學, 原碼序)
T._已知句 = None
T.CAND, T.事件檔, T.追問檔 = (原CAND, 原事件, 原追問)
print(f"\n{('全過' if not 壞 else '沒過：' + '、'.join(壞))}")
sys.exit(1 if 壞 else 0)
