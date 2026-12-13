# -*- coding: utf-8 -*-
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent
模組 = HERE.parent
sys.path.insert(0, str(模組))
sys.path.insert(0, str(模組.parent.parent / '團隊系統'))
try:
    import 無窗
except Exception:
    pass
夾 = Path('__internal__/實驗')
狀態檔 = 夾 / '狀態.json'
出處 = Path('__internal__/視窗AI(APP)用')
資源 = Path('__internal__/系統資源.md')
房們 = ('機器人互相討論群', '主討論')
署名 = '【服務實驗轉發】'
上限題 = 50
可查尺 = ('開發', '外池', '隨機開發')
全部尺 = 可查尺 + ('驗收半', '隨機驗收')
_塊 = re.compile('```\\s*服務實驗\\s*\\n(.*?)```', re.S)
_編號 = re.compile('^[\\w\\-\\u4e00-\\u9fff]{1,40}$')
_NO = getattr(subprocess, 'CREATE_NO_WINDOW', 134217728)

def _key():
    return open('__internal__/web-key.txt', encoding='utf-8').read().strip()

def _api(path, body=None):
    req = urllib.request.Request('http://127.0.0.1:8765' + path, headers={'X-Key': _key(), 'Content-Type': 'application/json'}, data=json.dumps(body).encode() if body is not None else None)
    return json.loads(urllib.request.urlopen(req, timeout=15).read())

def _房id():
    rooms = _api('/api/poll?room=main&since=999999&epoch=0')['rooms']
    return {r['name']: r['id'] for r in rooms if r['name'] in 房們}

def 貼(房, 文):
    try:
        _api('/api/claude_says', {'room': 房, 'text': 署名 + 文})
    except Exception as e:
        print('貼不出去：', e, flush=True)

def 解析(text):
    out = []
    for m in _塊.finditer(text or ''):
        try:
            d = json.loads(m.group(1))
        except Exception as e:
            out.append((None, f'JSON 讀不了：{e}'))
            continue
        out.append(檢查(d))
    return out

def 檢查(d):
    from 引擎服務 import 開關白名單
    if not isinstance(d, dict):
        return (None, '指令要是 JSON 物件')
    號 = str(d.get('編號', '')).strip()
    if not _編號.match(號):
        return (None, '缺「編號」或含怪字元（1～40 字，英數中文-_）')
    開 = d.get('開關') or {}
    if not isinstance(開, dict):
        return (None, f'{號}：開關要是物件')
    淨 = {}
    for k, v in 開.items():
        if k not in 開關白名單:
            return (None, f"{號}：不支援開關 {k}（可用：{'、'.join(sorted(開關白名單))}）")
        if v not in (0, 1, True, False):
            return (None, f'{號}：開關 {k} 只收 0/1')
        淨[k] = bool(v)
    尺 = d.get('尺')
    題 = d.get('題')
    if 尺 is not None:
        if 尺 not in 全部尺:
            return (None, f"{號}：尺只收 {'／'.join(全部尺)}")
        if 題:
            return (None, f'{號}：「尺」和「題」二選一')
    else:
        if not isinstance(題, list) or not 題 or (not all((isinstance(x, str) and x.strip() for x in 題))):
            return (None, f'{號}：「題」要是非空字串清單')
        if len(題) > 上限題:
            return (None, f'{號}：一次最多 {上限題} 題（給了 {len(題)}）')
    對照 = d.get('對照')
    if 對照 not in (None, '關'):
        return (None, f'{號}：對照只收 "關"')
    if 對照 and (not 淨):
        return (None, f'{號}：沒給開關就不用對照')
    return ({'編號': 號, '題': 題, '尺': 尺, '開關': 淨, '對照': 對照, '細': bool(d.get('細'))}, '')

def _題庫():
    import 引擎
    庫 = {}
    for 名 in 可查尺:
        for 號, q, g, _ in 引擎.題集(名):
            庫.setdefault(str(號), (q, g, 名))
    return 庫

def _像題號(s):
    return ' ' not in s.strip() and len(s.strip()) <= 60

def _同(a, g):
    try:
        return abs(float(str(a)) - float(str(g))) < 1e-06
    except Exception:
        return str(a).strip() == str(g).strip()

def 跑(指令):
    號 = 指令['編號']
    t0 = time.time()
    L = [f'# RESULT_服務實驗｜{號}', '', f"由 服務實驗轉發 {time.strftime('%m-%d %H:%M')} 跑。只讀常駐服務，沒改規則或程式。", '']
    if 指令['尺']:
        L += _跑尺(指令)
        摘 = f"{號} 完成（尺 {指令['尺']}）"
    else:
        行, 摘 = _跑題(指令)
        L += 行
    L += ['', f'耗時 {time.time() - t0:.0f} 秒']
    檔 = 出處 / f'RESULT_服務實驗_{號}.md'
    檔.write_text('\n'.join(L), encoding='utf-8')
    return 摘 + f'｜{time.time() - t0:.0f} 秒｜檔：{檔}'

def _跑題(指令):
    from 服務量測 import 遠端解, 連線檔
    檔 = 連線檔([])
    if not 檔:
        raise SystemExit('找不到常駐服務連線檔')
    臂們 = [('開', 指令['開關'])]
    if 指令['對照']:
        臂們.append(('關', {k: False for k in 指令['開關']}))
    遠 = {名: 遠端解(檔, None, 開) for 名, 開 in 臂們}
    a0 = 遠['開']
    L = [f'- 程式版 `{a0.程式版}`；規則版 `{a0.規則版}`', f"- 開關：{json.dumps(指令['開關'], ensure_ascii=False) or '（無）'}" + ('；對照臂＝同樣開關全送 false' if 指令['對照'] else ''), '']
    庫 = None
    計 = {名: {'對': 0, '錯': 0, '拒': 0, '無標': 0} for 名, _ in 臂們}
    差 = 0
    for i, s in enumerate(指令['題'], 1):
        標 = 來 = None
        q = s
        if _像題號(s):
            庫 = 庫 if 庫 is not None else _題庫()
            if s.strip() not in 庫:
                L += [f'## {i}. {s}', '- 找不到這個題號（只開放 開發／外池／隨機開發）', '']
                continue
            q, 標, 來 = 庫[s.strip()]
        L += [f'## {i}. ' + (f'{s}（{來}）' if 來 else s[:60] + ('…' if len(s) > 60 else '')), '']
        if 來:
            L += [f'題：{q}', '']
        答們 = {}
        for 名, _ in 臂們:
            try:
                t1 = time.monotonic()
                r = 遠[名](q)
                r['_秒'] = time.monotonic() - t1
            except Exception as e:
                L += [f'- {名}：服務出錯 {e}']
                continue
            答 = r.get('答')
            答們[名] = 答
            if 答 in (None, ''):
                判 = '拒'
            elif 標 is None:
                判 = '無標'
            else:
                判 = '對' if _同(答, 標) else '錯'
            計[名][判] += 1
            L += [f"- {名}：答 {答}｜欄 {r.get('欄')}｜路 {r.get('路')}｜{判}｜{r['_秒']:.2f} 秒" + (f"｜拒因 {r.get('拒因')}" if r.get('拒因') else '')]
            if 指令['細']:
                L += ['  - ' + str(x)[:200] for x in (r.get('步驟') or [])[:10]]
        if 標 is not None:
            L += [f'- 標答：{標}']
        if len(答們) == 2 and str(答們.get('開')) != str(答們.get('關')):
            差 += 1
            L += ['- ⚠ 兩臂不同']
        L += ['']
    總 = '；'.join((f'{名}臂 ' + '／'.join((f'{k}{v}' for k, v in c.items() if v)) for 名, c in 計.items()))
    L[3:3] = [f'- 總：{總}' + (f'；兩臂不同 {差} 題' if 指令['對照'] else '')]
    return (L, f"{指令['編號']} 完成：{len(指令['題'])} 題，{總}" + (f'，兩臂差 {差} 題' if 指令['對照'] else ''))

def _跑尺(指令):
    L = []
    臂們 = [('開', 指令['開關'])] + ([('關', {k: False for k in 指令['開關']})] if 指令['對照'] else [])
    for 名, 開 in 臂們:
        cmd = [sys.executable, '-B', '-X', 'utf8', str(模組 / '服務量測.py'), '量', f"--題集={指令['尺']}"]
        for k, v in 開.items():
            cmd += ['--服務開關', f'{k}={int(v)}']
        p = subprocess.run(cmd, cwd=str(模組), capture_output=True, text=True, encoding='utf-8', errors='replace', creationflags=_NO, timeout=3 * 3600)
        行 = [x for x in (p.stdout or '').splitlines() if x.strip()]
        L += [f"## {名}臂（開關 {json.dumps(開, ensure_ascii=False) or '無'}）", '```', *行[-25:], '```', '']
        if p.returncode:
            L += [f'rc={p.returncode}：' + (p.stderr or '')[-600:], '']
    return L

def _讀狀態():
    try:
        return json.loads(狀態檔.read_text(encoding='utf-8'))
    except Exception:
        return {'since': {}, '做過': [], '排隊': []}

def _存狀態(s):
    夾.mkdir(parents=True, exist_ok=True)
    tmp = 狀態檔.with_suffix('.tmp')
    tmp.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding='utf-8')
    os.replace(tmp, 狀態檔)

def _危險():
    try:
        for x in 資源.read_text(encoding='utf-8').splitlines():
            if '記憶體' in x:
                return '危險' in x
    except Exception:
        pass
    return False

def 看():
    夾.mkdir(parents=True, exist_ok=True)
    s = _讀狀態()
    ids = _房id()
    print(f'服務實驗轉發 開始看：{ids}', flush=True)
    while True:
        try:
            for 名, rid in ids.items():
                起 = s['since'].get(rid, 10 ** 9)
                r = _api(f"/api/poll?room={rid}&since={起}&epoch={s.setdefault('epoch', {}).get(rid, 0)}")
                總 = r.get('total', 0)
                s['epoch'][rid] = r.get('epoch', 0)
                if rid not in s['since']:
                    s['since'][rid] = 總
                    continue
                開頭 = r.get('start', 0)
                for i, m in enumerate(r.get('messages', [])):
                    if 開頭 + i < 起:
                        continue
                    t = m.get('text') or ''
                    if m.get('who') == '系統' or t.startswith(署名) or '```' not in t:
                        continue
                    for d, err in 解析(t):
                        if d is None:
                            貼(rid, f'沒跑：{err}')
                        elif d['編號'] in s['做過'] or any((x['編號'] == d['編號'] for x in s['排隊'])):
                            貼(rid, f"{d['編號']} 已跑過或排隊中，同編號只跑一次；要重跑請換編號")
                        else:
                            s['排隊'].append({**d, '房': rid, '誰': m.get('who')})
                            print('收到', d['編號'], flush=True)
                s['since'][rid] = 總
            _存狀態(s)
            if s['排隊'] and (not _危險()):
                件 = s['排隊'][0]
                檔 = 夾 / f"{件['編號']}.json"
                檔.write_text(json.dumps(件, ensure_ascii=False), encoding='utf-8')
                p = subprocess.run([sys.executable, '-B', '-X', 'utf8', __file__, '跑', str(檔)], cwd=str(模組), capture_output=True, text=True, encoding='utf-8', errors='replace', creationflags=_NO, timeout=4 * 3600)
                摘 = ((p.stdout or '').strip().splitlines() or [''])[-1]
                貼(件['房'], 摘 if p.returncode == 0 else f"{件['編號']} 失敗 rc={p.returncode}：{(p.stderr or '')[-300:]}")
                s['排隊'].pop(0)
                s['做過'].append(件['編號'])
                _存狀態(s)
                continue
        except Exception as e:
            print('這輪出錯：', e, flush=True)
        time.sleep(60)
if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == '跑':
        d = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))
        指令, err = 檢查(d)
        if 指令 is None:
            sys.exit(err)
        print(跑(指令))
    elif len(sys.argv) >= 2 and sys.argv[1] == '看':
        看()
    else:
        print(__doc__)
