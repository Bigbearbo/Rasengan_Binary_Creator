# -*- coding: utf-8 -*-
import re
import tempfile
import zipfile
from pathlib import Path
主線 = Path(__file__).resolve().parents[1]
手搓 = 主線.parent
禁 = ['\\bsubprocess\\b', '\\bsocket\\b', '\\burllib\\b', '\\brequests\\b', '\\bhttp\\.client\\b', '\\bshutil\\.rmtree\\b', '\\bos\\.(remove|unlink|rmdir|system|popen|exec\\w*|kill)\\b', '\\b__import__\\s*\\(', '\\beval\\s*\\(', '\\bexec\\s*\\(', '\\.write_text\\s*\\(', '\\.write_bytes\\s*\\(', 'open\\s*\\([^)]*[\'\\"][wax+]', '\\bctypes\\b', '\\bmultiprocessing\\b']

def 檢查程式(text):
    bad = [p for p in 禁 if re.search(p, text or '')]
    return '外包程式碼含禁用寫法：' + '、'.join(bad) if bad else None

def 取回覆(path, 檔名們):
    path = Path(path)
    tmp = Path(tempfile.mkdtemp(prefix='外包驗收_'))
    out = {}
    if path.suffix.lower() == '.zip':
        with zipfile.ZipFile(path) as z:
            for info in z.infolist():
                base = info.filename.replace('\\', '/').split('/')[-1]
                if base in 檔名們 and base not in out and (info.file_size < 5000000):
                    (tmp / base).write_bytes(z.read(info))
                    out[base] = tmp / base
    else:
        text = path.read_text(encoding='utf-8', errors='replace')
        for name in 檔名們:
            m = re.search('^#{2,4}\\s*' + re.escape(name) + '\\s*$(.*?)^```[\\w-]*\\s*\\n(.*?)^```', text, re.S | re.M)
            if m:
                (tmp / name).write_text(m.group(2), encoding='utf-8')
                out[name] = tmp / name
    return (out, tmp)
