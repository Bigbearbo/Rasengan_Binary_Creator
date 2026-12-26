# solver/ — Speaking Python solver (English main line + early Chinese reader)

Updated: 2026-12-26 (auto-synced every 12 h by `GitHub同步.py`; first sync 2026-12-14)
Version: development repo HEAD `7b649385cf2641fc48e2b17384dc637275c5bc59` (also in `FROZEN_COMMIT.txt`).
Previous snapshot (v1.0, 2026-12-05): tag `archive/solver-v1.0-20261205`.

Same package as the Hugging Face Space *speaking-python*: rule-based Python, no LLM / API calls.
Comments and docstrings in `手搓算術/` were stripped by the packer (behaviour unchanged).
Not included: held-out / blind test material, measurement logs, keys, and `nltk_data` (see below).

## Run

```
pip install -r requirements.txt
python -m spacy download en_core_web_sm
python -c "import nltk; nltk.download('wordnet')"     # run.py also tries this itself
cd solver
python run.py "Tom has 5 apples. He buys 3 more. How many apples does he have now?"      # English only
python run_auto.py "小明有8顆糖果。小華給了小明5顆糖果。小明現在有幾顆糖果？"            # auto: Chinese or English
python 中文/位置.py "小明有8顆糖果。小華給了小明5顆糖果。小明現在有幾顆糖果？"           # Chinese reader directly
```

From Python: `from run import solve_one` (English, returns a dict) or `from run_auto import solve` (either language).

## Chinese detection rule

`run_auto.py` (and the Space `app.py`) send a problem to the Chinese reader when it contains any CJK character
U+4E00..U+9FFF; otherwise to the English solver. Before reading, spaces between Chinese characters / digits are removed.
The Chinese reader is an early version (`中文/位置.py` + its dictionary `中文/字典補充.json`; relay notes in `中文/接力.md`).
When it cannot read a sentence it refuses with the reason; it does not fall back to English.

## Files

- `run.py` English entry · `run_auto.py` both languages · `中文/` Chinese reader
- `手搓算術/語法模組/` the English engine (`引擎.py`, `英文讀解.py`, …)
- `團隊參數.py` + `團隊參數_公開.json` parameter shim · `app.py` the Space UI (on the Space it sits one level above `solver/`)
- `CORRECTIONS.md` the temporary-correction format used by the Space
- `RAW索引.md` raw.githubusercontent.com links to every code / data file (entry points first)
- `更新說明.md` changelog: what changed per commit batch, with one small example each, plus progress numbers
