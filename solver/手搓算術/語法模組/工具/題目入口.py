# -*- coding: utf-8 -*-
import os, re, sys, time
from fractions import Fraction
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MOD))
夾 = Path('__internal__/解題入口')
預設入 = 夾 / '題目.txt'
預設出 = 夾 / '結果.txt'
範例 = '# 題目檔：題和題之間空一行（或一行 ---）。可加「答案: N」讓程式幫你對。# 開頭是註解。\n\nNatalia sold clips to 48 of her friends in April, and then she sold half as many clips in May. How many clips did Natalia sell altogether in April and May?\n答案: 72\n\nA crate holds 24 oranges. Noah adds 15 more oranges to the crate. How many oranges are in the crate now?\n答案: 39\n'

def 切題(文):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import 題目格式
    文 = 題目格式.整理(文)
    題們 = []
    for 塊 in re.split('\\n\\s*(?:-{3,}\\s*)?\\n|\\n-{3,}\\s*\\n', 文.replace('\r\n', '\n')):
        行們 = [l.strip() for l in 塊.split('\n') if l.strip() and (not l.strip().startswith('#'))]
        if not 行們:
            continue
        答 = None
        正文 = []
        訂 = []
        卡行 = []
        for l in 行們:
            if re.match('^(?:名|當|則|例|反例|拆|句型|意思|除外)\\s*[:：]', l) or (卡行 and re.match('^[A-Z][A-Za-z0-9_]*\\s*=\\s*\\S', l)):
                卡行.append(l)
                continue
            m = re.match('^(?:答案|標答|answer)\\s*[:：]\\s*(.+)$', l, re.I)
            if m:
                答 = m.group(1).strip()
            elif re.match('^訂正\\s*[:：]', l):
                訂.append(l)
            elif re.fullmatch('-{3,}', l):
                continue
            else:
                正文.append(l)
        if 正文:
            題們.append({'題': ' '.join(正文), '答': 答, '訂正': 訂, '卡': 卡行})
    return 題們

def _同(a, g):
    try:
        return Fraction(str(a)) == Fraction(str(g).replace(',', '').replace('$', ''))
    except Exception:
        return str(a).strip() == str(g).strip()

def _數(v):
    try:
        f = Fraction(str(v))
        return str(f.numerator) if f.denominator == 1 else f'{f}（≈{float(f):.4g}）'
    except Exception:
        return str(v)

def _卡流程(x, i):
    import 句型卡 as K
    報 = x.setdefault('卡報', [])
    r3 = None
    for 卡 in K.解析卡們(x['卡']):
        c, 錯 = K.編譯(卡)
        if 錯:
            報.append(f"卡「{卡.get('名')}」編不出：" + '；'.join(錯))
            continue
        print(f"  第 {i} 題：套句型卡「{c['名']}」…", flush=True)
        報 += K.編譯說明(c)
        報 += ['  述詞：' + s for s in K.述詞回報(c, K.切句(x['題']))]
        新, 鏈 = K.拆解鏈(x['題'], [c])
        if 鏈:
            for s in 鏈:
                報 += [f"  拆解鏈：{s['卡']}｜" + ('；'.join(s.get('改') or []) or s.get('錯', ''))]
        if 新 != x['題']:
            報.append(f'  改寫後：{新}')
            r3 = K.解改寫(新)
            報.append('  卡後重解：' + (f"答 {r3.get('答')}" if r3.get('欄') == '主' else f"拒（{r3.get('拒因') or ''}）"))
        else:
            報.append('  這題沒套上（看上面哪個述詞不成立）')
        驗 = K.驗例(c)
        過 = [v for v in 驗 if v[4]]
        報 += [f"  {種}：{('✅' if ok else '❌' if ok is False else '—')} 期望 {期}／實答 {(答 if 答 is not None else '拒')}｜{題[:70]}" for 種, 題, 期, 答, ok in 驗]
        print(f"  第 {i} 題：句型卡「{c['名']}」跑三道門（換說法換數字／反例／舊尺不退）…", flush=True)
        門 = K.三道門(c)
        報 += 門['回條']
        狀態 = 門['狀態'] if 驗 and len(過) == len(驗) and any((v[0] == '例' for v in 驗)) else '待審'
        K.存卡(c, 狀態, 驗)
        報.append(f"  例／反例 {len(過)}/{len(驗)} 過；三道門 救 {門['救']}、害 {門['害']} → 卡{狀態}（{K.卡檔.name}）")
    return r3

def 跑一題(q):
    import 引擎
    import 英文讀解 as E
    t0 = time.time()
    try:
        r = 引擎.解(q)
    except Exception as ex:
        r = {'答': None, '欄': '拒', '拒因': f'引擎例外 {type(ex).__name__}: {ex}'}
    t1 = time.time()
    try:
        e = E.解(q)
    except Exception as ex:
        e = {'過程': [f'英文讀解例外 {type(ex).__name__}: {ex}'], '拒因': None}
    return (r, e, t1 - t0)

def 我讀到(q, r, e):
    說, 問 = ([], None)
    for s in e.get('過程') or []:
        s = str(s)
        if s.startswith('短句：') and len(說) < 3:
            說.append('我讀到：' + s[3:])
        elif s.startswith('所求：'):
            說.append('要算的是：' + s[3:])
    from 共用前處理 import sentences
    句們 = sentences(q)
    for s in e.get('過程') or []:
        m = re.search('【丟失】第 (\\d+) 句讀不出.*?：(.+)$', str(s))
        if m and (not 問):
            k, 句 = (int(m.group(1)), m.group(2).strip())
            if 0 < k <= len(句們):
                句 = 句們[k - 1]
            詞 = _關鍵詞(句)
            if 詞 and _認得(詞):
                問 = f'第 {k} 句「{句}」我讀不懂：「{詞}」我認得，但這句的句子形狀還沒對上我會的句型。可以加一行「訂正: 第{k}句 = 換成我會的說法」教我，或交給讀英文線補這種句型。'
            else:
                問 = f'第 {k} 句「{句}」我讀不懂' + (f'；裡面的「{詞}」是什麼意思？' if 詞 else '。') + (f'可以加一行「訂正: {詞} = 我已經會的說法」教我（例：訂正: {詞} = occupied），或「訂正: 第{k}句 = 這句的意思」。' if 詞 else f'可以加一行「訂正: 第{k}句 = 這句的意思」。')
    拒因 = str(e.get('拒因') or r.get('拒因') or '')
    if not 問 and '問句' in 拒因 and 句們:
        qs = 句們[-1]
        詞 = _關鍵詞(qs, 問句=True)
        if 詞 and _認得(詞):
            問 = f'問句「{qs}」我不知道在問什麼：「{詞}」我認得，但前面的句子沒讀進帳、或問句形狀還沒對上，所以找不到要算的量。'
        else:
            問 = f'問句「{qs}」我不知道在問什麼' + (f'；「{詞}」是指什麼？可以加一行「訂正: {詞} = …」教我。' if 詞 else '。')
    自 = [str(s)[6:-1] for s in e.get('過程') or [] if str(s).startswith('（訂正吸收：')]
    if 自:
        說.append('（我用了自學規則：' + '、'.join(自) + '）')
    if 問:
        說.append('❓ ' + 問)
    return 說[:6]
_常見 = set('a an the is are was were be been has have had of in on at to for with and or but each every how many much what more than less there their they them he she it his her its this that these those then now now? does do did will would can could by from into left total all some any one two three four five six seven eight nine ten per'.split())
_認得源 = []

def _認得(詞):
    if not _認得源:
        字 = set()
        for p in [MOD / '英文讀解.py', *sorted(MOD.glob('英文樣板_*.py')), MOD / '英文階梯' / '說法表.jsonl']:
            try:
                字 |= set(re.findall('[a-z]+', p.read_text(encoding='utf-8').lower()))
            except OSError:
                pass
        _認得源.append(字)
    return 詞.lower() in _認得源[0] and len(詞) > 3

def _關鍵詞(句, 問句=False):
    w = re.findall("[A-Za-z][a-z'\\-]*", 句)
    m = re.search('\\b(?:is|are|was|were|be|been|get|got)\\s+([a-z][a-z\\-]+)', 句)
    if m and m.group(1).lower() not in _常見:
        return m.group(1).lower()
    for x in w:
        if x.lower().endswith('ed') and x.lower() not in _常見 and (len(x) > 4):
            return x.lower()
    cand = [x.lower() for x in w if x.lower() not in _常見 and (not x[0].isupper())]
    return max(cand, key=len) if cand else None

def 寫一題(行, i, x, r, e, 秒):
    答 = r.get('答')
    主 = r.get('欄') == '主' and 答 is not None
    if 主:
        狀 = f'答 {_數(答)}' + (f" {r['單位']}" if r.get('單位') else '')
        if x['答'] is not None:
            狀 += '\u3000✅ 對' if _同(答, x['答']) else f"\u3000❌ 錯（你給的答案 {x['答']}）"
            try:
                import 答案單位 as U
                j = U.判(x['題'], r, '對' if _同(答, x['答']) else '錯')
                if j in ('錯', '漏寫'):
                    狀 += f"（單位{j}：問句要的是 {U.問句單位(x['題'])['單位']}）"
            except Exception:
                pass
    else:
        狀 = '拒答' + (f"（你給的答案 {x['答']}）" if x['答'] is not None else '')
    行.append('=' * 60)
    行.append(f"第 {i} 題｜{狀}｜走 {r.get('路') or '—'}｜{秒 * 1000:.0f} 毫秒")
    行.append('-' * 60)
    行.append(f"題目：{x['題']}\n")
    if r.get('額外'):
        行.append(f"額外回答：{r['額外']}（主答 {_數(答)} 已捨去餘數）\n")
    說 = 我讀到(x['題'], r, e)
    if 說:
        行.append('我讀到（白話）：')
        行 += [f'  {s}' for s in 說]
        行.append('')
    if x.get('卡報'):
        行.append('句型卡：')
        行 += [f'  {s}' for s in x['卡報']]
        行.append('')
    if x.get('學'):
        行.append('訂正：')
        行 += [f'  {s}' for s in x['學']]
        if x.get('訂後') is not None:
            行.append(f"  訂正後重解：{x['訂後']}")
        行.append('')
    行.append('逐句過程（英文讀解）：')
    import 思考迴圈
    for mark, s in 思考迴圈.逐句標示(x['題'], r, (e.get('過程') or [])[:40]):
        行.append(f'- {mark} {s[:400]}')
    for s in e.get('通報') or []:
        s = str(s)
        行.append(f"- {('🔎' if s.startswith('【可讀】') else '📣')} {s[:400]}")
    因 = e.get('拒因') or r.get('拒因')
    if not 主 and 因:
        行.append(f'\n卡點（拒因）：{str(因)[:400]}')
    if not 主 and '【後備逾時】' in (r.get('標記') or []):
        行.append(f"⏱ 英文讀解拒答後，舊程式的後備路超過總時限沒做完，當拒答（{r.get('拒因', '')[-60:]}；時限＝團隊參數 後備總時限秒）")
    if 主 and r.get('路') and (r.get('路') != '英文讀解'):
        行.append(f"\n（答案來自「{r.get('路')}」這條路；上面的逐句過程是英文讀解自己的讀法，僅供參考）")
    行.append('')

def 吸收訂正(x, i, 排程=True, 解=None):
    import 訂正吸收 as 訂
    x['學'] = []
    for l in x['訂正']:
        t = 訂.解析(l)
        if not t:
            x['學'].append(f'（看不懂這行訂正：{l}；格式：訂正: 說法 = 已會的說法）')
            continue
        print(f'  第 {i} 題：吸收訂正 {l[3:].strip()} …', flush=True)
        x['學'] += 訂.學(x['題'], x['答'], t, 排程=排程)
    if 解 is not None:
        r2 = 解(x['題'])
        rr = r2.get('raw', r2) if isinstance(r2, dict) else {}
    else:
        r2, _e2, _s2 = 跑一題(x['題'])
        rr = r2
    if rr.get('欄') == '主' and rr.get('答') is not None:
        x['訂後'] = f"答 {_數(rr['答'])}" + ('（' + ('✅ 對' if _同(rr['答'], x['答']) else '❌ 錯') + '）' if x['答'] is not None else '')
    else:
        x['訂後'] = '還是拒答'
    return r2

def 暫時訂正(x, i=1, 解=None):
    import 訂正吸收 as 訂
    with 訂.暫時():
        r2 = 吸收訂正(x, i, 排程=False, 解=解)
        if x['答'] is not None:
            try:
                衝 = 訂.判衝突(x['題'], x['答'])
                if 衝:
                    x.setdefault('學', []).extend(衝)
            except Exception:
                pass
    return (r2, x)

def 主(入=預設入, 出=預設出):
    if Path(入) == Path(預設入) or Path(出) == Path(預設出):
        夾.mkdir(parents=True, exist_ok=True)
    Path(出).parent.mkdir(parents=True, exist_ok=True)
    if not Path(入).exists():
        Path(入).write_text(範例, encoding='utf-8')
        print(f'還沒有題目檔，已放一個範例到 {入}，改好再執行一次。')
    題們 = 切題(Path(入).read_text(encoding='utf-8-sig'))
    if not 題們:
        print('題目檔裡沒有題目。')
        return 1
    if os.name == 'nt':
        sys.path.insert(0, str(MOD.parent.parent / '團隊系統'))
        from 排程守門 import 直跑守門
        直跑守門('題目入口', f'解題 {len(題們)} 題', mb=700, 分=5, 優先='高')
    print(f'讀到 {len(題們)} 題，載入引擎中（第一次約 10～30 秒）…', flush=True)
    行 = [f"解題結果（{time.strftime('%Y-%m-%d %H:%M')}；{len(題們)} 題；不呼叫模型）\n"]
    統 = {'對': 0, '錯': 0, '答': 0, '拒': 0}
    內容 = []
    學到 = []
    for i, x in enumerate(題們, 1):
        r, e, 秒 = 跑一題(x['題'])
        r2 = None
        if x.get('訂正'):
            r2 = 吸收訂正(x, i, 排程='--不排程' not in sys.argv)
            學到.append(f'第 {i} 題：' + '｜'.join((s.strip() for s in x['學'] if s.lstrip().startswith(('📘', '🔁', '⚔', '🧪', '🧩', '❓', '📝', '✅', '📍', '我把它放在', '小測試')))))
        elif x['答'] is not None and (not (r.get('欄') == '主' and _同(r.get('答'), x['答']))):
            try:
                import 訂正吸收 as 訂
                print(f'  第 {i} 題：答案回推 …', flush=True)
                x['學'] = 訂.回推(x['題'], x['答'])['行']
            except Exception as ex:
                x['學'] = [f'（答案回推出錯：{type(ex).__name__}: {str(ex)[:80]}）']
            if x['學']:
                學到.append(f'第 {i} 題：' + '｜'.join((s.strip() for s in x['學'] if s.lstrip().startswith(('💡', '🧪', '❔', '✅')))))
        if x.get('卡'):
            r3 = _卡流程(x, i)
            if r3 is not None:
                r2 = r3
        try:
            import 訂正吸收 as 訂
            用 = [s for s in e.get('過程') or [] if str(s).startswith('（訂正吸收：')]
            if 用 and x['答'] is not None:
                主答0 = r.get('欄') == '主' and r.get('答') is not None
                訂.記帳([u for s in 用 for u in str(s)[6:-1].split('、')], ('對' if _同(r['答'], x['答']) else '錯') if 主答0 else '拒')
            if x['答'] is not None:
                衝 = 訂.判衝突(x['題'], x['答'])
                if 衝:
                    x.setdefault('學', []).extend(衝)
        except Exception:
            pass
        主答0 = r.get('欄') == '主' and r.get('答') is not None
        終 = r
        if r2 is not None and r2.get('欄') == '主' and (r2.get('答') is not None):
            終 = r2
        主答 = 終.get('欄') == '主' and 終.get('答') is not None
        if 主答:
            統['答'] += 1
            if x['答'] is not None:
                對 = _同(終['答'], x['答'])
                統['對' if 對 else '錯'] += 1
                靠自學 = any((str(s).startswith('（訂正吸收：') for s in e.get('過程') or [])) or (終 is not r and (not (主答0 and _同(r['答'], x['答']))))
                if 對 and 靠自學:
                    統['訂正對'] = 統.get('訂正對', 0) + 1
        else:
            統['拒'] += 1
        寫一題(內容, i, x, r, e, 秒)
        print(f"  第 {i} 題：{('答 ' + _數(r.get('答')) if 主答 else '拒答')}", flush=True)
    摘 = f"總結：作答 {統['答']} 題、拒答 {統['拒']} 題"
    if 統['對'] or 統['錯']:
        摘 += f"；有給答案的題 對 {統['對']}（含訂正）、錯 {統['錯']}"
        摘 += f"\n\u3000\u3000其中靠訂正（自學規則）答對：{統.get('訂正對', 0)} 題"
    行 += [摘, '', '圖例：✅ 讀懂\u3000❌ 卡住\u3000⚠️ 推測／缺常識\u3000🔎 卡住的句子裡其實讀得到的部分\u3000📣 其他通報', ''] + 內容
    if 學到:
        行 += ['=' * 60, '這次學到（訂正吸收器；候選與驗收紀錄在 英文階梯\\訂正候選.jsonl）', '-' * 60] + 學到 + ['']
    Path(出).write_text('\r\n'.join(行).replace('\n', '\r\n').replace('\r\r\n', '\r\n'), encoding='utf-8-sig')
    print(f'完成 → {出}')
    return 0
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a) < 2 and '--預設檔' not in sys.argv[1:]:
        print('用法：python -B -X utf8 工具\\題目入口.py <題檔> <出檔> [--不排程]\n（不帶兩個參數不跑，避免覆寫使用者的 解題入口\\結果.txt；真要跑預設檔加 --預設檔）')
        sys.exit(2)
    sys.exit(主(a[0] if a else 預設入, a[1] if len(a) > 1 else 預設出))
