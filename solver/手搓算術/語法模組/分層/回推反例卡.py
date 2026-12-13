# -*- coding: utf-8 -*-
import json
import os
import sys
import time
MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (MOD, os.path.join(MOD, '工具')):
    if p not in sys.path:
        sys.path.insert(0, p)
import 訂正吸收 as 訂
卡檔 = os.path.join(MOD, '英文階梯', '回推反例卡.jsonl')

def 跑卡(c):
    with 訂.暫時():
        if c.get('先'):
            r0 = 訂.回推(c['先']['題'], c['先']['標答'])
            舊 = next((d for d in 訂.讀候選() if d.get('id') == r0.get('id')), {})
        r = 訂.回推(c['題'], c.get('標答'))
        d = next((x for x in 訂.讀候選() if x.get('id') == r.get('id')), {})
        態 = r.get('狀態')
        說 = f'狀態 {態}' + (f"｜學 {d.get('左')}→{d.get('右英')} v{d.get('版本')}" if d else '')
        查 = c.get('查')
        if c.get('不准進測試中') and 態 == '測試中':
            return (False, 說 + '｜✗ 進了測試中')
        if c.get('不准單選辨別題') and 態 == '辨別題' and (len((r.get('辨別題') or {}).get('各假設答', {})) < 2):
            return (False, 說 + '｜✗ 單選項辨別題')
        if c.get('要辨別題') and 態 != '辨別題':
            return (False, 說 + '｜✗ 沒出辨別題')
        if 查 == '升版本':
            if 態 == '測試中' and 舊 and (舊.get('id') == d.get('id')) and (舊.get('右英') != d.get('右英')) and (d.get('版本', 1) <= 舊.get('版本', 1)):
                return (False, 說 + f"｜✗ 右邊換了（{舊.get('右英')}→{d.get('右英')}）版本沒升")
        if 查 == '回推轉正門檻' and 態 == '測試中':
            if not d.get('轉正要骨架'):
                return (False, 說 + '｜✗ 回推規則沒標 轉正要骨架（同模板換數字 3 題就會轉正）')
        if 查 == '只認主答欄':
            import inspect
            src = inspect.getsource(訂.假設們) + inspect.getsource(訂._引擎答)
            if '"通報")' in src:
                return (False, 說 + '｜✗ 假設們／_引擎答 還收通報欄')
        if 查 == '換人物不換星期':
            t, 因 = 訂.換人物(c['題'])
            if t and 'Monday' not in t:
                return (False, f'換人物：{因} ✗ 把星期換掉了')
            說 += f'｜換人物：{因}'
        return (True, 說 + '｜' + ' / '.join((x.strip()[:90] for x in r.get('行', [])[:2])))

def main():
    只 = None
    if '--只' in sys.argv:
        只 = set(sys.argv[sys.argv.index('--只') + 1].split(','))
    卡 = [json.loads(l) for l in open(卡檔, encoding='utf-8') if l.strip()]
    卡 = [c for c in 卡 if not 只 or c['id'] in 只]
    過 = 0
    for c in 卡:
        t = time.time()
        try:
            ok, 說 = 跑卡(c)
        except Exception as e:
            ok, 說 = (False, f'例外 {type(e).__name__}: {e}')
        過 += ok
        print(f"{('✓' if ok else '✗')} {c['id']}（{c['說明'][:30]}）{time.time() - t:.0f}s｜{說}", flush=True)
    print(f'反例卡 {過}/{len(卡)} 過')
    return 0 if 過 == len(卡) else 1
if __name__ == '__main__':
    sys.exit(main())
