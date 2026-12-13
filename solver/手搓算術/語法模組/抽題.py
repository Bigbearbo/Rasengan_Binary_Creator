# -*- coding: utf-8 -*-
import hashlib
import json
import os
import random
import re
import sys
import time
from pathlib import Path
G = Path(__file__).resolve().parent
卡夾 = G / '正版卡'
帳本檔 = 卡夾 / '題塊帳本.json'
指紋檔 = 卡夾 / 'test指紋.json'
題集 = G.parent / '題集'
GSM_TRAIN = G / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
SVAMP檔 = 題集 / 'SVAMP' / 'SVAMP.json'
SVAMP_SHA = '5be77703a6d891ae476d7c082787ad361392aa02453b132516cdd5f4e7934e3e'
MAWPS檔 = 題集 / 'MAWPS' / 'calc-mawps_original-splits.jsonl'
ASDIV檔 = 題集 / 'ASDiv' / 'ASDiv.xml'
BLIND500 = 題集 / 'GSM8K-train-blind500-20261125.json'
TEST檔 = Path('__internal__/test.jsonl')
N_GRAM = 6
相似門檻 = 0.3
用途們 = ('開發', '保留')
來源們 = ('gsm8k_train', 'svamp', 'mawps', 'asdiv')
必要欄 = ('來源', '題號', '種子', '時間', '用途', '人', '檔')

class 帳本錯誤(Exception):
    pass

def _雜湊(塊):
    return hashlib.sha256(json.dumps(塊, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()

def 載帳本(path=None):
    path = Path(path or 帳本檔)
    try:
        d = json.loads(path.read_text(encoding='utf-8'))
        塊 = d['塊']
        if d.get('版') != 1 or d.get('雜湊') != _雜湊(塊):
            raise 帳本錯誤('版本或雜湊對不上（有人手改過？）')
        seen = {}
        for 名, b in 塊.items():
            for k in 必要欄:
                if k not in b:
                    raise 帳本錯誤(f'{名} 缺欄 {k}')
            if b['用途'] not in 用途們 or b['來源'] not in 來源們:
                raise 帳本錯誤(f'{名} 用途／來源不合法')
            if len(set(b['題號'])) != len(b['題號']):
                raise 帳本錯誤(f'{名} 內題號重複')
            for t in b['題號']:
                if t in seen:
                    raise 帳本錯誤(f'題號 {t} 同時在 {seen[t]} 和 {名}')
                seen[t] = 名
        return d
    except 帳本錯誤:
        raise
    except Exception as e:
        raise 帳本錯誤(f'帳本讀不了（{path}）：{type(e).__name__}: {e}') from e

def _存帳本(d, path):
    path = Path(path)
    d['雜湊'] = _雜湊(d['塊'])
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
    os.replace(tmp, path)

class _鎖:

    def __init__(self, path):
        self.p = Path(str(path) + '.lock')

    def __enter__(self):
        for _ in range(50):
            try:
                self.fd = os.open(self.p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                return self
            except FileExistsError:
                time.sleep(0.2)
        raise 帳本錯誤(f'帳本鎖 {self.p} 一直被占用（上一次當掉？確認沒人在配題再刪）')

    def __exit__(self, *a):
        os.close(self.fd)
        os.unlink(self.p)
_用途表 = {}

def 題號用途(題號, 帳本=None):
    key = str(帳本 or 帳本檔)
    st = os.stat(key).st_mtime_ns if os.path.exists(key) else None
    c = _用途表.get(key)
    if c is None or c[0] != st:
        d = 載帳本(key)
        m = {t: b['用途'] for b in d['塊'].values() for t in b['題號']}
        c = _用途表[key] = (st, m)
    return c[1].get(題號)
切半檔 = G / '英文階梯' / '切半.json'
_切半快取 = {}

def 劃分(path=None):
    p = Path(path or 切半檔)
    st = p.stat().st_mtime_ns if p.exists() else None
    c = _切半快取.get(str(p))
    if c and c[0] == st:
        return c[1]
    try:
        d = json.loads(p.read_text(encoding='utf-8'))
        階 = d['階']
        r = {'驗收': {t for v in 階.values() for t in v['驗收']}, '開發': {t for v in 階.values() for t in v['開發']}, '永久排除': set(d.get('永久排除', [])), '近似驗收半': {x['題號'] for x in d.get('近似驗收半', [])}, '移回開發': {x['題號'] for x in d.get('移回開發', [])}}
        擋 = r['永久排除'] | r['近似驗收半']
        r['階原'] = {名: {'開發': set(v['開發']), '驗收': set(v['驗收'])} for 名, v in 階.items()}
        r['階'] = {名: {'開發': set(v['開發']) - 擋, '驗收': set(v['驗收'])} for 名, v in 階.items()}
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise 帳本錯誤(f'切半.json 讀不到或欄位壞了：{type(e).__name__}')
    if r['驗收'] & r['開發']:
        raise 帳本錯誤(f"切半.json 有 {len(r['驗收'] & r['開發'])} 題同時在開發與驗收")
    _切半快取[str(p)] = (st, r)
    return r

def _塊號(名):
    m = re.fullmatch('批次(\\d+)', 名)
    return int(m.group(1)) if m else 0

def _下個塊號(d, 卡夾_):
    ns = [_塊號(n) for n in d['塊']]
    for f in Path(卡夾_).glob('批次*_*.jsonl'):
        m = re.match('批次(\\d+)_', f.name)
        if m:
            ns.append(int(m.group(1)))
    return max(ns + [0]) + 1

def _卡內題號(卡夾_):
    out = set()
    for f in [Path(卡夾_) / '正版卡_共用.jsonl'] + sorted(Path(卡夾_).glob('批次*_寫手*.jsonl')) + sorted(Path(卡夾_).glob('批次*_題目.jsonl')):
        if f.exists():
            for l in f.read_text(encoding='utf-8').splitlines():
                if l.strip():
                    out.add(json.loads(l)['題號'])
    return out

def _正規(text):
    return re.sub('\\d+(?:[.,]\\d+)*', '#', text.lower())

def _詞(text):
    return re.findall('[a-z#]+', _正規(text))

def _片段(text):
    w = _詞(text)
    if len(w) < N_GRAM:
        return {' '.join(w)}
    return {' '.join(w[i:i + N_GRAM]) for i in range(len(w) - N_GRAM + 1)}

def _h(s):
    return hashlib.sha1(s.encode('utf-8')).hexdigest()[:16]

def 建指紋(test檔=TEST檔, 出=指紋檔):
    raw = Path(test檔).read_bytes()
    rows = [json.loads(l) for l in raw.decode('utf-8').splitlines() if l.strip()]
    d = {'版': 1, 'n': N_GRAM, '測試檔sha256': hashlib.sha256(raw).hexdigest(), '題數': len(rows), '整題': sorted({_h(' '.join(_詞(r['question']))) for r in rows}), '片段': [sorted((_h(s) for s in _片段(r['question']))) for r in rows]}
    Path(出).write_text(json.dumps(d), encoding='utf-8')
    return d['題數']

class 相似檢查:

    def __init__(self, path=指紋檔):
        try:
            d = json.loads(Path(path).read_text(encoding='utf-8'))
            assert d['版'] == 1 and d['n'] == N_GRAM and (d['題數'] >= 1300)
        except Exception as e:
            raise 帳本錯誤(f'test 指紋檔讀不了或對不上（{path}）：{e}；先跑 抽題.py 建指紋') from e
        self.整題 = set(d['整題'])
        self.倒 = {}
        for i, hs in enumerate(d['片段']):
            for x in hs:
                self.倒.setdefault(x, []).append(i)

    def 最大(self, text):
        if _h(' '.join(_詞(text))) in self.整題:
            return 1.0
        sh = [_h(s) for s in _片段(text)]
        cnt = {}
        for x in sh:
            for i in self.倒.get(x, ()):
                cnt[i] = cnt.get(i, 0) + 1
        return max(cnt.values()) / len(sh) if cnt else 0.0

    def 相似(self, text):
        return self.最大(text) >= 相似門檻

def _切句(q):
    return re.split('(?<=[.?!])\\s+', q.strip())

def _來源題(來源):
    if 來源 == 'gsm8k_train':
        out = []
        for i, l in enumerate(GSM_TRAIN.read_text(encoding='utf-8').splitlines()):
            if l.strip():
                d = json.loads(l)
                out.append((d.get('id') or f'train-{i}', d['question']))
        return out
    if 來源 == 'svamp':
        raw = SVAMP檔.read_bytes()
        if hashlib.sha256(raw).hexdigest() != SVAMP_SHA:
            raise 帳本錯誤('SVAMP.json 的 SHA 不是登記的官方版本，停')
        out = []
        for r in json.loads(raw.decode('utf-8')):
            b = ' '.join(r['Body'].split())
            if b and b[-1] not in '.?!':
                b += '.'
            out.append((f"svamp-{r['ID']}", f"{b} {' '.join(r['Question'].split())}".strip()))
        return out
    if 來源 == 'mawps':
        out, seen = ([], set())
        for l in MAWPS檔.read_text(encoding='utf-8').splitlines():
            if l.strip():
                r = json.loads(l)
                pid = 'mawps-' + r['id'].removeprefix('mawps__')
                if pid not in seen:
                    seen.add(pid)
                    out.append((pid, ' '.join(r['question'].split())))
        return out
    if 來源 == 'asdiv':
        out = []
        for pid, b, q, _, _ in _asdiv列():
            if b and b[-1] not in '.?!,;:':
                b += '.'
            out.append((f'asdiv-{pid}', f'{b} {q}'.strip()))
        return out
    raise ValueError(f'來源 {來源} 不認得；收 {來源們}')

def _asdiv列():
    import xml.etree.ElementTree as ET
    out = []
    for p in ET.parse(ASDIV檔).getroot().iter('Problem'):
        g = lambda t: ' '.join((p.findtext(t) or '').split())
        out.append((p.get('ID'), g('Body'), g('Question'), int(p.get('Grade')), g('Answer')))
    return out

def 來源年級(來源):
    return {f'asdiv-{i}': gr for i, _, _, gr, _ in _asdiv列()} if 來源 == 'asdiv' else {}

def 來源標答(來源):
    from fractions import Fraction
    out = {}
    if 來源 == 'mawps':
        for l in MAWPS檔.read_text(encoding='utf-8').splitlines():
            if l.strip():
                r = json.loads(l)
                out['mawps-' + r['id'].removeprefix('mawps__')] = Fraction(str(r['result']).replace(',', ''))
    elif 來源 == 'asdiv':
        for i, _, _, _, a in _asdiv列():
            m = re.fullmatch('\\s*(-?\\d[\\d,]*(?:\\.\\d+)?)(?:\\s*\\([^)]*\\))?\\s*', a)
            out[f'asdiv-{i}'] = Fraction(m.group(1).replace(',', '')) if m else None
    elif 來源 == 'svamp':
        for r in json.loads(SVAMP檔.read_text(encoding='utf-8')):
            out[f"svamp-{r['ID']}"] = Fraction(str(r['Answer']))
    else:
        raise ValueError(f'來源 {來源} 沒有標答表')
    return out

def _盲測500():
    d = json.loads(BLIND500.read_text(encoding='utf-8'))
    rows = d['rows']
    return ({r['id'] for r in rows if 'id' in r}, {r['question_sha256'] for r in rows if 'question_sha256' in r})

def _守門():
    sys.path.insert(0, str(G / '資訊句'))
    try:
        import 範圍守門
    finally:
        sys.path.pop(0)
    範圍守門.排除()
    return 範圍守門

def 候選(來源, 已用, 相似器, 守門=None, 盲=None):
    守門 = 守門 or _守門()
    盲ids, 盲h = 盲 or _盲測500()
    stat = {'範圍守門': 0, '盲測500': 0, '已配發': 0, '像test': 0}
    out = []
    for pid, text in _來源題(來源):
        th = hashlib.sha256(text.encode()).hexdigest()
        if pid in 已用:
            stat['已配發'] += 1
        elif pid.startswith('train-') and (not 守門.可用(pid, text)):
            stat['範圍守門'] += 1
        elif not pid.startswith('train-') and th in 守門.排除()[1]:
            stat['範圍守門'] += 1
        elif pid in 盲ids or th in 盲h:
            stat['盲測500'] += 1
        elif 相似器.相似(text):
            stat['像test'] += 1
        else:
            out.append((pid, text))
    return (out, stat)

def _自然序(pid):
    m = re.search('(\\d+)$', pid)
    return (pid.rsplit('-', 1)[0], int(m.group(1)) if m else 0)

def 配(來源, 數, 用途, 人, 種子=None, 乾跑=False, 帳本=None, 卡夾_=None, 相似器=None, 年級=None):
    帳本 = Path(帳本 or 帳本檔)
    卡夾_ = Path(卡夾_ or 卡夾)
    if 用途 not in 用途們:
        raise 帳本錯誤(f'用途要明寫 {用途們}')
    if not 人 or not str(人).strip():
        raise 帳本錯誤('--人 必填')
    if 數 < 1:
        raise 帳本錯誤('--數 要 >= 1')
    相似器 = 相似器 or 相似檢查()
    with _鎖(帳本):
        d = 載帳本(帳本)
        已用 = {t for b in d['塊'].values() for t in b['題號']} | _卡內題號(卡夾_)
        池, 擋 = 候選(來源, 已用, 相似器)
        年表 = 來源年級(來源)
        if 年級 is not None:
            if 來源 != 'asdiv':
                raise 帳本錯誤('--年級 只有 asdiv 能用')
            年級 = sorted({int(x) for x in 年級})
            池 = [(t, q) for t, q in 池 if 年表.get(t) in 年級]
        池.sort(key=lambda x: _自然序(x[0]))
        n = _下個塊號(d, 卡夾_)
        種子 = n if 種子 is None else 種子
        if len(池) < 數:
            raise 帳本錯誤(f'候選只有 {len(池)} 題，不夠 {數}（整批拒絕，帳本不動）；擋掉 {擋}')
        取 = sorted(random.Random(種子).sample(池, 數), key=lambda x: _自然序(x[0]))
        名 = f'批次{n}'
        檔 = f'{名}_題目.jsonl'
        結果 = {'塊名': 名, '檔': 檔, '題號': [t for t, _ in 取], '種子': 種子, '擋': 擋, '候選': len(池)}
        if 乾跑:
            return 結果
        目標 = 卡夾_ / 檔
        if 目標.exists():
            raise 帳本錯誤(f'{目標} 已存在，停')
        tmp = 目標.with_suffix('.tmp')
        tmp.write_text(''.join((json.dumps({'題號': t, 'sentences': _切句(q), 'question': q, '來源': 來源, **({'年級': 年表[t]} if 來源 == 'asdiv' else {})}, ensure_ascii=False) + '\n' for t, q in 取)), encoding='utf-8')
        d['塊'][名] = {'來源': 來源, '題號': 結果['題號'], '種子': 種子, '時間': time.strftime('%Y-%m-%d %H:%M:%S'), '用途': 用途, '人': 人, '檔': 檔, '擋': 擋, **({'年級': 年級} if 年級 is not None else {})}
        _存帳本(d, 帳本)
        os.replace(tmp, 目標)
        return 結果

def 登記舊塊(帳本=None, 卡夾_=None):
    帳本 = Path(帳本 or 帳本檔)
    卡夾_ = Path(卡夾_ or 卡夾)
    if 帳本.exists():
        raise 帳本錯誤('帳本已存在，不重登記（新塊走 配）')
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    塊 = {}
    ids = {}

    def 讀(f):
        return [json.loads(l)['題號'] for l in f.read_text(encoding='utf-8').splitlines() if l.strip()]
    for f in sorted(卡夾_.glob('批次*_*.jsonl')):
        m = re.match('批次(\\d+)_(題目|寫手.)\\.jsonl', f.name)
        if m:
            ids.setdefault(int(m.group(1)), set()).update(讀(f))
    保留號 = {2, *range(25, 33)}
    for n in sorted(ids):
        塊[f'批次{n}'] = {'來源': 'gsm8k_train', '題號': sorted(ids[n], key=_自然序), '種子': None, '時間': now, '用途': '保留' if n in 保留號 else '開發', '人': '舊塊（登記前沒記配發人）', '檔': f'批次{n}_題目.jsonl'}
    塊['共用'] = {'來源': 'gsm8k_train', '題號': sorted(讀(卡夾_ / '正版卡_共用.jsonl'), key=_自然序), '種子': None, '時間': now, '用途': '開發', '人': '舊塊（登記前沒記配發人）', '檔': '正版卡_共用.jsonl'}
    d = {'版': 1, '塊': 塊}
    _存帳本(d, 帳本)
    載帳本(帳本)
    return {k: len(v['題號']) for k, v in 塊.items()}

def _參(a, k, 預設=None):
    return a[a.index(k) + 1] if k in a else 預設

def _main(a):
    if not a:
        print(__doc__)
        return 0
    try:
        if a[0] == '狀態':
            d = 載帳本()
            tot = {'開發': 0, '保留': 0}
            for n, b in d['塊'].items():
                tot[b['用途']] += len(b['題號'])
                print(f"{n}\t{b['來源']}\t{len(b['題號'])}\t{b['用途']}\t種子={b['種子']}\t{b['人']}")
            print(f"合計：開發 {tot['開發']}、保留 {tot['保留']}")
        elif a[0] == '建指紋':
            print(f'指紋檔已建：{建指紋()} 題（只存雜湊）')
        elif a[0] == '登記舊塊':
            print(登記舊塊())
        elif a[0] == '配':
            r = 配(_參(a, '--來源'), int(_參(a, '--數', 0)), _參(a, '--用途'), _參(a, '--人'), 種子=int(_參(a, '--種子')) if '--種子' in a else None, 乾跑='--乾跑' in a, 年級=_參(a, '--年級').split(',') if '--年級' in a else None)
            print(f"{('（乾跑）' if '--乾跑' in a else '')}{r['塊名']} 配 {len(r['題號'])} 題，種子 {r['種子']}，候選 {r['候選']}，擋 {r['擋']} → {r['檔']}")
        else:
            print(__doc__)
            return 1
    except 帳本錯誤 as e:
        print(f'停：{e}')
        return 2
    return 0
if __name__ == '__main__':
    sys.exit(_main(sys.argv[1:]))
