# -*- coding: utf-8 -*-
import collections
import contextlib
import importlib
import itertools
import json
import os
import re
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path
HERE = Path(__file__).resolve().parent
G = HERE.parent
TEAM = '__internal__/團隊系統'
if TEAM not in sys.path:
    sys.path.insert(0, TEAM)
誰 = 'Claude子代理-重疊表'
動作 = {'相加': ['方言暫7', '方言暫12', '方言暫13', '問句合計', '合計子類', '子類合計', '家族合計'], '整體減部分': ['方言暫14', '方言rest', '剩餘子類', '其餘', '進度其餘', '百分比補集'], '補等式': ['方言暫9', '群體合計方程'], '相減': ['方言暫8', '問句差多', '差額']}

def _值(v):
    try:
        return F(str(v))
    except Exception:
        return None

def 量():
    import 鎖版跑
    鎖版跑.自動鎖(__file__)
    from 排程守門 import 守門
    守門(誰, '重疊表 開發卡 四種動作各實作', mb=700, 分=8)
    if str(G) not in sys.path:
        sys.path.insert(0, str(G))
    from 取題 import 開發題, 是保留
    開發題號 = {d['題號'] for d in 開發題()}
    if not 開發題號:
        raise SystemExit('沒有可量的開發題')
    sha = os.environ.get('鎖版跑')
    量檔 = G / '分層' / '量_正版卡全部.py'
    rel = '專案/手搓算術/語法模組/分層/量_正版卡全部.py'
    if sha:
        s = subprocess.run(['git', 'show', f'{sha}:{rel}'], cwd=str(G), capture_output=True).stdout.decode('utf-8')
    else:
        s = 量檔.read_text(encoding='utf-8')
    s, n = re.subn('\\((?:Path\\(__file__\\)\\.resolve\\(\\)\\.parent|_出夾\\(\\)) / \\("result_', '(Path(__重疊出) / ("result_', s)
    if n != 1:
        raise SystemExit(f'量檔出檔改不動（{n}）')
    出夾 = Path(os.environ.get('TEMP', str(HERE))) / '重疊表_量'
    出夾.mkdir(exist_ok=True)
    os.chdir(G)
    sys.argv = [str(量檔), '--只問未知', '--方言', '--只題=' + ','.join(sorted(開發題號))]
    g = {'__name__': '__main__', '__file__': str(量檔), '__快驗題': None, '__重疊出': str(出夾)}
    with open(出夾 / 'log.txt', 'w', encoding='utf-8') as lf, contextlib.redirect_stdout(lf):
        exec(compile(s, str(量檔), 'exec'), g)
    print('主鏈跑完', flush=True)
    R, 跑, 取, 用方言, out = (g['R'], g['跑'], g['取'], g['用方言'], g['out'])
    拆狀題, 試們, gold = (g['拆狀題'], g.get('_試們', []), g['標答表']())
    M = {n: importlib.import_module('分層.' + n) for n in ('問句合計', '問句差多', '兩層組式', '合計子類', '剩餘子類', '子類合計', '其餘', '進度其餘', '百分比補集', '反解一次', '群體合計方程', '差額')}
    串 = []
    for n in ('收入扣項', '比例倒推', '進度其餘', '等速累積', '網花費比', '子類合計', '時點帳'):
        try:
            串.append(importlib.import_module('分層.' + n))
        except Exception:
            pass

    def 其餘本身(ls):
        舊 = [(m, getattr(m, '開', True)) for m in 串]
        for m, _ in 舊:
            m.開 = False
        try:
            return M['其餘'].答(ls)
        finally:
            for m, v in 舊:
                m.開 = v
    旗 = [False]
    原補 = M['群體合計方程'].補行

    def 包補(lines):
        r = 原補(lines)
        if r is not None:
            旗[0] = True
        return r
    M['群體合計方程'].補行 = 包補

    def 群(ls):
        旗[0] = False
        r = M['反解一次'].答(ls, 試們)
        return r if 旗[0] else {'status': '未觸發', 'reason': '群體合計方程.補行 沒補行'}
    積木 = {'問句合計': (M['問句合計'].答, '帳'), '合計子類': (M['合計子類'].解, '帳'), '子類合計': (M['子類合計'].答, '帳'), '家族合計': (M['兩層組式'].答, '帳'), '剩餘子類': (M['剩餘子類'].解, '帳'), '其餘': (其餘本身, '帳'), '進度其餘': (M['進度其餘'].答, '帳'), '百分比補集': (M['百分比補集'].答, '帳'), '群體合計方程': (群, '帳'), '問句差多': (M['問句差多'].答, '帳'), '差額': (M['差額'].答, '動')}
    方規 = {'方言暫7': '暫7', '方言暫8': '暫8', '方言暫9': '暫9', '方言暫12': '暫12', '方言暫13': '暫13', '方言暫14': '暫14'}
    逐 = {}
    開發 = [k for k in R if k in 開發題號 and (not 是保留(k))]
    for i, k in enumerate(開發):
        x = R[k]
        if 拆狀題.get(k) == '拆不了':
            逐[k] = {'拆不了': True}
            continue
        e = {}
        全 = out['全功能'][k]
        ps = 取(x, '主') if 用方言.get(k) else None
        暫 = {u.get('編號') for u in (ps or [{}])[0].get('方言暫定') or []} if ps else set()
        for 名, 號 in 方規.items():
            if 號 in 暫:
                e[名] = {'觸發': True, '亮': 全.get('status') == 'ok', '值': 全.get('value'), '狀': 全.get('status'), '因': str(全.get('reason', ''))[:80]}
        if 用方言.get(k) and any((re.match('\\s*rest\\(', str(l)) for l in x['卡'])):
            e['方言rest'] = {'觸發': True, '亮': 全.get('status') == 'ok', '值': 全.get('value'), '狀': 全.get('status'), '因': str(全.get('reason', ''))[:80]}
        for 名, (f, 欄) in 積木.items():
            r = 跑(f, x, 欄, 名)
            if r.get('status') == 'ok':
                e[名] = {'觸發': True, '亮': True, '值': r.get('value'), '式': str(r.get('式', ''))[:120]}
        逐[k] = {'標': gold.get(k), '走方言': bool(用方言.get(k)), '各': e}
        if i % 200 == 0:
            print('卡', i, len(開發), flush=True)
    return (逐, 鎖版跑.版資訊(__file__))

def 統計(逐):
    結 = {}
    for 動, 們 in 動作.items():
        亮 = {n: {} for n in 們}
        觸發未亮 = collections.Counter()
        for k, e in 逐.items():
            if e.get('拆不了'):
                continue
            for n in 們:
                s = e['各'].get(n)
                if s and s.get('亮'):
                    亮[n][k] = _值(s.get('值'))
                elif s and s.get('觸發'):
                    觸發未亮[n] += 1
        對錯 = {}
        for n in 們:
            c = collections.Counter()
            for k, v in 亮[n].items():
                g = _值(逐[k]['標'])
                c['對' if g is not None and v == g else '錯'] += 1
            對錯[n] = dict(c)
        兩兩 = []
        for a, b in itertools.combinations(們, 2):
            重 = sorted(set(亮[a]) & set(亮[b]))
            不同 = [k for k in 重 if 亮[a][k] != 亮[b][k]]
            兩兩.append({'甲': a, '乙': b, '重疊': len(重), '同': len(重) - len(不同), '不同': len(不同), '不同題號': [{'題': k, a: str(亮[a][k]), b: str(亮[b][k]), '標': 逐[k]['標']} for k in 不同]})
        獨 = {n: sorted((k for k in 亮[n] if not any((k in 亮[m] for m in 們 if m != n)))) for n in 們}
        聯 = set().union(*[set(亮[n]) for n in 們])
        結[動] = {'實作': 們, '亮卡數': {n: len(亮[n]) for n in 們}, '觸發但拒': dict(觸發未亮), '對錯': 對錯, '兩兩': 兩兩, '獨有卡數': {n: len(獨[n]) for n in 們}, '獨有題號': 獨, '聯集卡數': len(聯)}
    return 結
if __name__ == '__main__':
    逐, 版 = 量()
    結 = 統計(逐)
    n算 = sum((1 for e in 逐.values() if not e.get('拆不了')))
    out = {'說明': '開發卡每張、每份實作各跑一次（只量測不改積木）；做法見 說式\\重疊表.py 開頭', '版': 版, '誰': 誰, '開發卡': len(逐), '拆不了不算': len(逐) - n算, '動作': 結, '逐題（只列有亮的）': {k: e for k, e in 逐.items() if e.get('各')}}
    (HERE / '重疊表.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({d: {'亮': v['亮卡數'], '獨有': v['獨有卡數'], '兩兩': [(p['甲'], p['乙'], p['重疊'], p['不同']) for p in v['兩兩'] if p['重疊']]} for d, v in 結.items()}, ensure_ascii=False, indent=1))
