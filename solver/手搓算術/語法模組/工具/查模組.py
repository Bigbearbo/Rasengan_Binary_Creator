# -*- coding: utf-8 -*-
import ast
import contextlib
import io
import json
import os
import re
import sys
import time
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
登記, 實測 = (MOD / '工具' / '模組能力.json', MOD / '工具' / '模組能力_實測.json')
載 = lambda p: json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}

def 狀態(列):
    判們 = [x['判'] for x in 列]
    if not 判們:
        return '沒測'
    if '錯' in 判們:
        return '有答錯'
    if set(判們) == {'對'} and all((x.get('後備') for x in 列)):
        return '會（靠後備）'
    return '會' if set(判們) == {'對'} else '部分會' if '對' in 判們 else '還不會'

def 驗():
    sys.path[:0] = [str(MOD / '工具'), str(MOD)]
    import os
    os.chdir(MOD)
    import 一題
    import 指揮前置 as Z
    出 = {'時': time.strftime('%Y-%m-%d %H:%M'), '能力': {}}
    for c in 載(登記)['能力']:
        列 = []
        for e in c['例']:
            with contextlib.redirect_stdout(io.StringIO()):
                try:
                    r = Z.事實表答(e['題'])
                except Exception as x:
                    r = {'判': '拒', '因': f'【例外】{x!r}'}
            應拒 = e['標'] == '拒'
            列.append({'判': 一題._判(r, {'應拒': 應拒, '標': None if 應拒 else e['標']}), '答': None if r.get('判') != '答' else str(r.get('答')), '答者': r.get('答者') or '', '後備': (r.get('答者') or '') in Z.舊路答者, '因': '' if r.get('判') == '答' else str(r.get('因') or '')[:120]})
        出['能力'][c['能力']] = 列
        print(狀態(列), c['能力'], [x['判'] for x in 列])
    實測.write_text(json.dumps(出, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

def 表(出檔=None):
    D, T = (載(登記), 載(實測))
    測 = T.get('能力') or {}
    L = ['摘要：要寫新功能前先查這張：哪種題現在會不會、誰負責、共用零件叫哪支、新東西該放哪。', '', '# 模組能力表（寫功能前先查）', '', f"自動產生，不要手改。登記檔 `語法模組\\工具\\模組能力.json`；例題實測 {T.get('時', '沒測')}（主路 `指揮前置.事實表答`）。", '', '**查得更快**：`python -B -X utf8 工具\\查模組.py 打折`。路徑都從 `專案\\手搓算術\\語法模組\\` 算。', '', '「會」只代表表裡的例題答對，換個說法可能就不會；「還不會」也可能只是這幾個說法不會。要動手前請自己多試幾句。', '', '「靠後備」＝事實表讀不出，是樹讀者、思考迴圈或舊的吸附卡答的。', '', '## 一、新東西該放哪', '', '| 要加的 | 放哪 | 注意 |', '|---|---|---|']
    L += ['| ' + ' | '.join(x) + ' |' for x in D['加功能放哪']]
    L += ['', '## 二、一題怎麼走（現在的主路）', '', '| 步 | 做什麼 | 模組 | 說明 |', '|---|---|---|---|']
    L += ['| ' + ' | '.join(x) + ' |' for x in D['一題怎麼走']]
    計 = {}
    for c in D['能力']:
        s = 狀態(測.get(c['能力'], []))
        計[s] = 計.get(s, 0) + 1
    L += ['', '## 三、會什麼、誰負責', '', '、'.join((f'{k} {v} 項' for k, v in 計.items())), '']
    類 = None
    for c in D['能力']:
        if c['類'] != 類:
            類 = c['類']
            L += ['', f'### {類}', '', '| 能力 | 現況 | 負責的模組 | 例題 | 答不出的說法 |', '|---|---|---|---|---|']
        列 = 測.get(c['能力'], [])
        對 = next((e for e, x in zip(c['例'], 列) if x['判'] == '對'), c['例'][0])
        壞 = [f"{e['題']}（{('答成 ' + str(x['答']) if x['判'] == '錯' else '拒')}）" for e, x in zip(c['例'], 列) if x['判'] != '對' and e is not 對]
        L.append(f"| {c['能力']} | {狀態(列)} | {'、'.join(c['模組']) or '沒有'} | {對['題']} → {對['標']} | {'<br>'.join(壞)} |")
    for 題, 鍵, 頭 in (('## 四、共用零件（直接叫，不要自己再寫一份）', '共用零件', '| 要做的事 | 叫誰 | 說明 |'), ('## 五、量測和找東西的工具', '工具', '| 要做的事 | 用什麼 | 說明 |')):
        L += ['', 題, '', 頭, '|---|---|---|'] + ['| ' + ' | '.join(x) + ' |' for x in D[鍵]]
    L += ['', '## 六、舊的部分（看得到，但新功能不要加在這裡）', '', '| 哪裡 | 說明 |', '|---|---|'] + ['| ' + ' | '.join(x) + ' |' for x in D['舊路']]
    L += ['', '每支檔的詳細歷史看 `程式地圖.md`；這張只管「現在找誰」。', '']
    p = Path(出檔) if 出檔 else MOD.parents[2] / '白板' / '模組能力表.md'
    p.write_text('\n'.join(L), encoding='utf-8')
    print('寫好', p)

def _檔(m):
    return re.sub('（.*$', '', m).strip()

def 漏():
    D = 載(登記)
    用 = {_檔(m) for c in D['能力'] for m in c['模組']}
    缺 = sorted((m for m in 用 if not (MOD / m).exists()))
    print('登記了但檔不在：', 缺 or '沒有')
    上 = [k for k, v in 載(MOD / '教材' / '上線.json').items() if v.get('過')]
    沒 = [k for k in 上 if not any((m.endswith('/' + k) for m in 用))]
    print('上線的教材沒登記：', 沒 or '沒有')
    return 1 if 缺 else 0
舊版的 = ('英文讀解', '思考迴圈', '世界事實', '事件框架', '份與整體', '共用線', '樹讀者', '因果模擬')

def _新版的() -> set:
    進門 = 載(MOD / '描述入口.json')['進門換說法']
    等 = [MOD / '描述入口.py', *(MOD / (名.split(':')[0].replace('.', '/') + '.py') for 名 in 進門), *MOD.glob('事實_*.py'), *(MOD / '概念').glob('*.py'), *(MOD / '基本').glob('*.py')]
    看過 = set()
    while 等:
        p = 等.pop()
        if p in 看過 or not p.exists() or p.stem.startswith(舊版的):
            continue
        看過.add(p)
        文 = p.read_text(encoding='utf-8')
        for 名 in re.findall('^\\s*(?:from|import)\\s+([\\w.]+)', 文, flags=re.M) + re.findall('模組\\(\\s*[\\"\']([\\w.]+)[\\"\']', 文):
            等 += [MOD / (名.replace('.', '/') + '.py'), p.parent / (名.split('.')[-1] + '.py')]
    return {p.relative_to(MOD).as_posix() for p in 看過}

def _像誰(字: str, 向: dict) -> tuple:
    from collections import Counter
    from 詞網帳 import wn
    義 = wn.synsets(字.replace(' ', '_'), 'v')[:3]
    for 上 in (False, True):
        票, 憑 = (Counter(), Counter())
        for i, s in enumerate(義):
            for l in (x.replace('_', ' ').lower() for g in [s, *(s.hypernyms() if 上 else [])] for x in g.lemma_names()):
                if l != 字 and l in 向:
                    票[向[l]] += 3 - i
                    憑[l] += 3 - i
        if 票:
            前 = 票.most_common(2)
            return (前[0][0] if len(前) == 1 or 前[0][1] >= 2 * 前[1][1] else None, [x for x, _ in 憑.most_common(4)])
    return (None, [])

def _向表() -> dict:
    sys.path.insert(0, str(MOD))
    import 文法部件
    return {k: v for k, v in 文法部件._主線的動向().items() if k.isascii()}

def 查動詞(原: str) -> None:
    向 = _向表()
    import 文法部件
    頭, *小 = 原.lower().split()
    字 = ' '.join([文法部件._原(頭), *小])
    類, 依 = 文法部件.動型(字.split()[0], 小詞=tuple(小))
    print(f"【動作字】{原} → {字}\n  共用表：{向.get(字, '沒有這個字（補在 英文階梯/概念表_分/移轉_得失.jsonl，找 視窗opus6號，不要自己另開一張）')}\n  現在標成：{類}（{依}）")
    if 字 not in 向:
        去, 們 = _像誰(字, 向)
        print(f"  像：{'、'.join(們) or '找不到'}" + (f' → 可能是「{去}」，自己看過才算' if 去 else ''))
    總 = next((p / '白板' / '說法總表.md' for p in MOD.parents if (p / '白板' / '說法總表.md').exists()), None)
    for l in ([x for x in 總.read_text(encoding='utf-8').splitlines() if re.match('\\| `[^`]*\\b' + re.escape(字) + '\\b[^`]*`', x)] if 總 else [])[:4]:
        格 = [x.strip() for x in l.strip('|').split('|')]
        print(f"  說法總表：{格[0]} 會 {格[2]}，{'｜'.join(格[3:-1])}；例：{格[-1][:80]}")

def 查句(題: str) -> None:
    os.environ.setdefault('詞類帳寫', '0')
    sys.path.insert(0, str(MOD))
    import 描述入口
    import 英文拆接
    q, 有 = (英文拆接.大數字(題), False)
    print('【已經會換它說法的】')
    for 名 in 描述入口.字表()['進門換說法']:
        if (新 := 描述入口._函式(名)(q)) != q:
            print(f'  {名} → {新}')
            q, 有 = (新, True)
    if not 有:
        print('  沒有。先查 白板/說法總表.md 這種說法歸誰')
    r = 描述入口.解(題)
    print(f"【新版現在】答 {r.get('答')}" + (f"；{r['因']}" if r.get('因') else ''))

def 考動詞() -> None:
    向 = _向表()
    猜 = [(k, v, 去) for k, v in 向.items() if v != '看情況' and (去 := _像誰(k, 向)[0]) and (去 != '看情況')]
    print(f"{sum((v != '看情況' for v in 向.values()))} 個字，猜了 {len(猜)}，對 {sum((v == 去 for _, v, 去 in 猜))}")

def 查(詞們):
    D, 測 = (載(登記), 載(實測).get('能力') or {})
    詞們 = [w.lower() for w in 詞們]
    分 = lambda s: sum((w in s.lower() for w in 詞們))
    中 = sorted(((分(c['類'] + c['能力'] + ''.join(c['模組']) + ''.join((e['題'] for e in c['例']))), i) for i, c in enumerate(D['能力'])), key=lambda x: (-x[0], x[1]))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    if (共用 := __import__('誰自己認').共用讀法(詞們)):
        print('【共用讀法】（先用這個，不要自己在句子裡找字）', *共用, sep='\n')
    print('【能力】')
    for n, i in [x for x in 中 if x[0]][:8]:
        c = D['能力'][i]
        print(f"  {狀態(測.get(c['能力'], []))}｜{c['能力']}｜{'、'.join(c['模組']) or '沒有模組'}")
        for e, x in zip(c['例'], 測.get(c['能力'], [{'判': '沒測'}] * 9)):
            print(f"      {x['判']}  {e['題']} → {e['標']}")
    for 鍵 in ('共用零件', '加功能放哪', '工具', '舊路'):
        行 = [x for x in D[鍵] if 分(''.join(x))]
        if 行:
            print(f'【{鍵}】')
            for x in 行[:8]:
                print('  ' + '｜'.join(x))
    行 = []
    for p in sorted((MOD / '教材').glob('*/*/觸發.json')):
        d = 載(p)
        s = str(d.get('名')) + str(d.get('說明'))
        if 分(s):
            行.append(f"  {p.parent.relative_to(MOD).as_posix()}｜{str(d.get('說明'))[:90]}")
    if 行:
        print('【教材】', *行[:8], sep='\n')
    行 = []
    新版 = _新版的()
    for p in sorted([*MOD.glob('*.py'), *(MOD / '概念').glob('*.py'), *(MOD / '基本').glob('*.py'), *(MOD / '工具').glob('*.py'), *(MOD / '常識').glob('*.py'), *(MOD / '介面').glob('*.py')]):
        if p.name.startswith('測試_'):
            continue
        try:
            文 = ' '.join((ast.get_docstring(ast.parse(p.read_text(encoding='utf-8'))) or '').split())
        except (SyntaxError, ValueError):
            continue
        n = 分(p.name) * 3 + 分(文)
        if n:
            路 = p.relative_to(MOD).as_posix()
            新 = 路 in 新版
            行.append((not 新, -n, f"  【{('工具' if 路.startswith('工具/') else '新' if 新 else '舊')}】{路}｜{文[:90]}"))
    if 行:
        print('【檔頭說明有提到的程式】（只接【新】的）', *[x for _, _, x in sorted(行)[:12]], sep='\n')
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        print(__doc__)
    elif a[0] == '驗':
        驗()
    elif a[0] == '表':
        表(*a[1:2])
    elif a[0] == '漏':
        sys.exit(漏())
    elif a[0] == '考動詞':
        考動詞()
    elif a[0].isascii() and (len(a[0].split()) > 3 or a[0].rstrip().endswith('?')):
        查句(a[0])
    elif a[0].isascii() and a[0].replace(' ', '').replace('-', '').isalpha():
        查動詞(a[0])
        查(a)
    else:
        查(a)
