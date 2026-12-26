# -*- coding: utf-8 -*-
import collections
import json
import os
import re
from pathlib import Path as _語法模組路
import sys as _語法模組sys
if str(_語法模組路(__file__).resolve().parents[1]) not in _語法模組sys.path:
    _語法模組sys.path.append(str(_語法模組路(__file__).resolve().parents[1]))
import 題文正規
import sys
from fractions import Fraction
MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
題欄 = ('題', '題目', 'question', 'problem', 'text', 'Problem', 'Question', '文', '題文')
答欄 = ('標答', 'answer', 'label', 'gold', '期望', 'Answer', '標')
類欄 = ('類', '說法類型', 'type', 'category', 'Type')
題欄別名 = ('question_text', 'problem_text', 'word_problem', 'prompt', 'input', '應用題')
答欄別名 = ('expected_answer', 'correct_answer', 'final_answer', 'ground_truth', 'expected', 'target', 'output', '答案', '正解')

def _平(k):
    return re.sub('[\\s_\\-]+', '', str(k)).lower()

def _取(d, 欄, 別名=()):
    有 = next((d[k] for k in 欄 if d.get(k) not in (None, '')), None)
    if 有 is None:
        平 = {_平(k): v for k, v in d.items() if v not in (None, '')}
        有 = next((平[_平(k)] for k in (*欄, *別名) if _平(k) in 平), None)
    return 有

def 開檔(p):
    b = open(p, 'rb').read()
    if b[:4] == b'PK\x03\x04':
        import html
        import zipfile
        with zipfile.ZipFile(p) as z:
            if 'word/document.xml' not in z.namelist():
                raise ValueError('Excel or zip: please save it as .csv, .txt or .jsonl / 這是 Excel 或壓縮檔，請另存成 csv、txt 或 jsonl')
            x = z.read('word/document.xml').decode('utf-8')
        return '\n'.join((html.unescape(''.join(('\n' if t.startswith('<w:br') else re.sub('<[^>]+>', '', t) for t in re.findall('<w:t(?:\\s[^>]*)?>[^<]*</w:t>|<w:br[^>]*>', 段)))) for 段 in re.split('</w:p>', x)))
    if b[:5] == b'%PDF-':
        raise ValueError('PDF: please copy the text into a .txt file / 這是 PDF，請把文字貼到 txt 再傳')
    if b[:2] in (b'\xff\xfe', b'\xfe\xff'):
        return b.decode('utf-16')
    for 碼 in ('utf-8-sig', 'cp950', 'gb18030'):
        try:
            文 = b.decode(碼)
        except UnicodeDecodeError:
            continue
        if '\x00' not in 文:
            return 文
    return b.decode('utf-16-le' if b[1:2] == b'\x00' else 'utf-16-be')

def _表格(原):
    import csv
    import io
    首 = 原.lstrip().split('\n', 1)[0]
    for 隔 in ('\t', ',', ';'):
        欄 = [_平(x) for x in next(csv.reader([首], delimiter=隔), [])]
        if len(欄) > 1 and any((_平(k) in 欄 for k in (*題欄, *題欄別名))):
            return [{k: v for k, v in 列.items() if k} for 列 in csv.DictReader(io.StringIO(原.lstrip()), delimiter=隔)]
    return []

def _題們(物):
    if isinstance(物, dict) and _取(物, 題欄, 題欄別名) is None and ('Body' not in 物):
        單 = [v for v in 物.values() if isinstance(v, list) and v]
        物 = max(單, key=len) if 單 else 物
    return 物 if isinstance(物, list) else [物]

def _參(a, 名, 預設=None):
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預設

def 讀檔(p):
    out = []
    原 = 開檔(p).replace('\r\n', '\n')
    if re.match('\\s*```', 原):
        原 = '\n'.join((l for l in 原.split('\n') if not l.strip().startswith('```')))
    表 = [] if re.match('\\s*[\\[{]', 原) else _表格(原)
    if 表 or p.lower().endswith(('.jsonl', '.json')) or re.match('\\s*(?:\\[\\s*)?\\{\\s*\\"', 原):
        try:
            物們 = 表 or _題們(json.loads(原))
        except ValueError:
            物們 = [json.loads(l) for l in 原.splitlines() if l.strip()]
        for i, d in enumerate(物們, 1):
            if not isinstance(d, dict):
                d = {'題': str(d)}
            if 'Body' in d and 'Question' in d:
                文 = f"{d['Body']} {d['Question']}"
            else:
                文 = _取(d, 題欄, 題欄別名)
            答 = _取(d, 答欄, 答欄別名)
            if isinstance(答, str) and '####' in 答:
                答 = 答.split('####')[-1].strip()
            out.append({'號': d.get('題號') or d.get('id') or d.get('ID') or d.get('k') or i, '文': 文, '標': 答, '類': next((d[k] for k in 類欄 if d.get(k)), ''), '應拒': bool(d.get('應拒'))})
    else:
        工具夾 = os.path.dirname(os.path.abspath(__file__))
        if 工具夾 not in sys.path:
            sys.path.insert(0, 工具夾)
        import 題目入口
        for i, x in enumerate(題目入口.切題(原), 1):
            out.append({'號': i, '文': x['題'], '標': x['答'], '類': ''})
    return [t for t in out if t['文']]

def 路分類(r):
    if r.get('欄') != '主':
        return ''
    if r.get('路') == '造表線':
        return '樹'
    步 = '\n'.join((str(x) for x in r.get('步驟') or []))
    m = re.search('大修 概念觸發·整題解：([^）\\n]+)）', 步)
    if m:
        return '概念:' + m.group(1).split('（')[0]
    m = re.search('［拆解第 8 步·樣板量寫成短句', 步)
    if m:
        return '拆解8:樣板回寫'
    m = re.findall('（拆解第 8 步(?:·([^）\\n]+))?）', 步)
    if m:
        return '拆解8:' + (next((x for x in m if x), '') or '短句')
    if '【網】解' in 步:
        return '關係網'
    樣 = re.findall('（([^（）\\n]{1,60}?樣板)）', 步)
    if 樣:
        return '樣板:' + 樣[-1]
    return '其他:' + str(r.get('路') or '')

def _同(a, b):
    s = str(b).strip()
    if '&' in s:
        return any((_同(a, x) for x in s.split('&')))
    if s == '爭議' or s.startswith('爭議:'):
        return s == '爭議' or any((_同(a, x) for x in s.split(':', 1)[1].split('|')))
    from 工具.對答案 import 同
    return 同(a, b)
_當掉字 = re.compile('^例外(?![一-鿿])|程式出錯|例外\\s*[：:]?\\s*[A-Za-z_.]*(?:Error|Exception|Interrupt|Iteration|Exit|Expired)\\b')

def 判分(判, 答, 標, *, 答們=None, 收據=None, 比=_同):
    r = 收據 or {}
    原因 = [str(r.get(k) or '') for k in ('拒因', '因', 'reason', '說明')]
    if 判 != '答':
        原因.extend((str(v.get('拒因') or v.get('因') or '') for v in (r.get('各路') or {}).values() if isinstance(v, dict)))
    if 判 in ('逾時', '未送', '未驗', '超時') or any((x.startswith(('【逾時】', '【工人掛掉】')) for x in 原因)):
        return '未驗'
    if 判 in ('例外', '當掉') or r.get('verdict') in ('例外', '當掉') or r.get('例外') or r.get('出錯') or (判 != '答' and any((_當掉字.search(x) for x in 原因))):
        return '例外'
    if 判 not in ('答', '拒') or (判 == '答' and (答 is None or not str(答).strip())):
        return '未驗'
    if 標 is None:
        return '不判'
    s = str(標).strip()
    有答 = 判 == '答' and 答 is not None
    if s == '爭議' or s.startswith('爭議:'):
        return '爭議答' if 有答 else '爭議拒'
    if '、' in s:
        if not 有答:
            return '拒'
        要 = s.split('、')
        return '對' if isinstance(答們, (tuple, list)) and len(答們) == len(要) and all((比(x, y) for x, y in zip(答們, 要))) else '錯'
    from 工具.對答案 import 該拒
    選項 = ['拒' if 該拒(x) else x.strip() for x in s.split('&') if x.strip()]
    if not 有答:
        return '該拒對' if any((x.startswith('拒') for x in 選項)) else '拒'
    if '&' in str(答) and '&' in s:
        return '錯'
    return '對' if any((比(答, x) for x in 選項 if not x.startswith('拒'))) else '錯'

def 判主欄(r, 標, 應拒=False):
    欄, 答 = (r.get('欄'), r.get('答'))
    判 = r.get('判') or {'主': '答', '通報': '拒', '拒答': '拒'}.get(欄, 欄)
    果 = 判分(判, 答, '拒' if 標 is None and 應拒 else 標, 答們=r.get('答們'), 收據=r)
    return 判 if 果 == '不判' else 果

def main(a):
    if not a or a[0] in ('-h', '--help'):
        print(__doc__)
        return
    檔 = a[0]
    開 = {}
    if '--開關' in a:
        for x in a[a.index('--開關') + 1:]:
            if x.startswith('--'):
                break
            k, _, v = x.partition('=')
            開[k] = v
    os.environ.update({'結果沿用': '0', '引擎後備秒': '0', **開})
    sys.path.insert(0, MOD)
    os.chdir(MOD)
    import 引擎
    題們 = 讀檔(os.path.abspath(os.path.join(os.environ.get('PWD_原', os.getcwd()), 檔)) if not os.path.isabs(檔) else 檔)
    if _參(a, '--前'):
        題們 = 題們[:int(_參(a, '--前'))]
    計, 類計, 錯例, 出 = (collections.Counter(), collections.defaultdict(collections.Counter), [], [])
    拒因計 = collections.Counter()
    for t in 題們:
        try:
            r = 引擎.解(t['文'])
            欄, 答 = (r.get('欄'), r.get('答'))
            因 = str(r.get('拒因') or '')
        except Exception as e:
            欄, 答, 因 = ('例外', None, type(e).__name__)
            r = {'欄': 欄, '拒因': 因}
        路 = 路分類(r)
        判 = 判主欄(r, t['標'], t.get('應拒'))
        計[判] += 1
        類計[t['類']][判] += 1
        if 判 == '拒':
            拒因計[re.split('[：:（(，,；;\\n]', 因.strip())[0][:24] or '（沒寫拒因）'] += 1
        if 判 == '錯':
            錯例.append((t['號'], t['文'][:120], 答, t['標']))
        句數 = max(1, len([s for s in 題文正規.切句(t['文']) if s]))
        m句 = re.search('第\\s*(\\d+)\\s*句讀不出', 因)
        讀到 = 句數 if 欄 in ('主', '通報') else int(m句.group(1)) - 1 if m句 else None
        出.append({'號': t['號'], '類': t['類'], '判': 判, '答': None if 答 is None else str(答), '標': t['標'], '欄': 欄, '拒因': 因[:160] + ''.join(('；' + x for x in re.findall('思考迴圈·[^；]{0,100}', 因[160:]))), '句數': 句數, '讀到句': 讀到, '路': 路, '標註': [[k['句'], k['子'], k['概念們']] for k in (r.get('概念標註') or {}).get('子句們', [])], '主路': r.get('路'), '各路': {名: {'判': v.get('判'), '答': None if v.get('答') is None else str(v.get('答')), '通報答': None if v.get('通報答') is None else str(v.get('通報答')), '拒因': str(v.get('拒因') or '')[:80]} for 名, v in (r.get('各路') or {}).items() if isinstance(v, dict)}, '指紋': __import__('hashlib').sha1(f"{t['文']}\x00{t['標']}".encode('utf-8')).hexdigest()[:12]})
    print(f'{os.path.basename(檔)}：{len(題們)} 題 {dict(計)}' + (f'｜開關 {開}' if 開 else ''))
    if len(類計) > 1:
        for k, c in sorted(類計.items()):
            print(f"  {k or '（無類）'}: {dict(c)}")
    對路 = collections.Counter((x['路'].split(':')[0] for x in 出 if x['判'] == '對'))
    if 對路:
        print(f"  概念化：對題中走概念層 {對路['概念']}/{sum(對路.values())}（{100 * 對路['概念'] / sum(對路.values()):.1f}%）｜" + '、'.join((f'{k} {v}' for k, v in 對路.most_common())))
    子們 = [k for x in 出 for k in x['標註']]
    if 子們:
        必定 = ('字積木', '時點', '所求')
        有 = sum((1 for _i, _j, cs in 子們 if any((c.split('·')[0] not in 必定 for c in cs))))
        觸 = collections.Counter((c if not c.startswith('字積木') else '字積木' for _i, _j, cs in 子們 for c in cs))
        print(f'  概念標註：子句 {len(子們)}、被概念標到 {有}（{100 * 有 / len(子們):.1f}%）｜' + '、'.join((f'{k} {v}' for k, v in 觸.most_common(14))))
    if 拒因計:
        print('  拒因前幾名：' + '；'.join((f'{k} {v}' for k, v in 拒因計.most_common(8))))
    for x in 錯例[:int(_參(a, '--印錯', 0) or 0)]:
        print('  錯', x)
    if _參(a, '--出'):
        open(_參(a, '--出'), 'w', encoding='utf-8').write('\n'.join((json.dumps(x, ensure_ascii=False) for x in 出)) + '\n')
if __name__ == '__main__':
    os.environ.setdefault('PWD_原', os.getcwd())
    main(sys.argv[1:])
