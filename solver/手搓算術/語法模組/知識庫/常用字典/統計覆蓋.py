# -*- coding: utf-8 -*-
import collections, json, os, subprocess, sys, tempfile
本 = os.path.dirname(os.path.abspath(__file__))
語 = os.path.dirname(os.path.dirname(本))
sys.path.insert(0, 本)
import 常用字典 as D

def 題們():
    tmp = os.path.join(tempfile.gettempdir(), 'cy_gpt_dev.jsonl')
    subprocess.run([sys.executable, '-B', '-X', 'utf8', os.path.join(語, '工具', '抽樣.py'), '抽', '--數', '5000', '--種子', '1', '--池', 'GPT', '--出', tmp], check=True, capture_output=True, creationflags=134217728)
    gpt = [json.loads(l)['文'] for l in open(tmp, encoding='utf-8') if l.strip()]
    組 = [json.loads(l)['題'] for l in open(os.path.join(語, '分層', '變形卡', '使用者組合測_1212.jsonl'), encoding='utf-8') if l.strip()]
    return {'GPT開發池': gpt, '使用者組合測_1212': 組}

def 算(題):
    import spacy
    nlp = spacy.load('en_core_web_sm')
    詞次, 型 = (collections.Counter(), {})
    for doc in nlp.pipe(題, batch_size=64):
        for tk in doc:
            if not tk.is_alpha or tk.pos_ in ('PROPN', 'NUM', 'PUNCT', 'SYM', 'X') or tk.ent_type_ in ('PERSON', 'GPE', 'ORG', 'NORP', 'LOC', 'FAC'):
                continue
            a, b = (D.查(tk.text), D.查(tk.lemma_.lower()))
            lv = min([x['程度'] for x in (a, b) if x] or [None]) if a or b else None
            詞次[lv] += 1
            型.setdefault(tk.lemma_.lower(), lv)
    return (詞次, collections.Counter(型.values()))

def main():
    for 名, 題 in 題們().items():
        詞次, 型 = 算(題)
        n, m = (sum(詞次.values()), sum(型.values()))

        def 列(c, t):
            return '｜'.join((f"{('無' if k is None else k)}:{c[k] / t * 100:.1f}%" for k in [1, 2, 3, 4, 5, None]))
        小 = sum((詞次[k] for k in (1, 2))) / n * 100
        print(f'{名}（{len(題)} 題）詞次 {n}：{列(詞次, n)}｜程度≤2 合計 {小:.1f}%')
        print(f"{'':>{len(名)}}不同字 {m}：{列(型, m)}")
if __name__ == '__main__':
    main()
