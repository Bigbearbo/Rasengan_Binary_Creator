# solver/ — math word problems read by rules (no LLM, no API)

Updated 2027-01-01 · development commit `dac1f092bd02ce1ff56ac7871f0b90f09a10539a` · this is the version the team is working on right now (newer than the online demo).

**Reading this as an AI (GPT, Claude, Gemini …)? Read this page first, then the 5 files under "Start here".
Do not start from `英文讀解.py`: it is the frozen legacy route.**
給 AI 看：先看完這頁，再看「Start here」那 5 個檔。**不要從 `英文讀解.py` 開始，那是已經凍結的舊路。**

## Try it

```
cd solver
pip install -r requirements.txt
python -m spacy download en_core_web_sm
python -c "import nltk; nltk.download('wordnet')"
python solve.py "Ann has 4 boxes. Each box holds 6 pens. She gives 5 pens to Ben. How many pens does Ann have left?"
```

`solve.py` prints how every sentence was read and the finished fact table. Shortened real output:

```
S0  (量 人集合A 容器A 4)                 Ann has 4 boxes
S1  (率 空1 容器A 物品A 6)               each box holds 6 pens; 空1 = "which boxes?" is left blank
    填 空1 = k1                          the conductor fills the blank (total pens still unknown)
S2  (移轉 空2 人集合B 物品A 5)           空2 = "She"
    填 空2 = 人集合A                     the conductor resolves She = Ann
S3  (量 人集合A 物品A x)                 the question, written as a statement
answer : 19
```

## How a problem travels (current route)

| Step | What happens | File |
|---|---|---|
| 1 | Entry for one problem | `指揮.py` `解題` |
| 2 | Chooses the route; falls back to the legacy route only if the new one cannot answer | `走新入口.py` |
| 3 | **The conductor** (指揮): splits sentences, hands each one out, fills blanks (pronouns, omitted words, unknown amounts), assembles the table, decides whether to answer | `描述入口.py`, lists in `描述入口.json` |
| 4 | Base reader: each sentence is parsed once into base rows (words, numbers, roles, verbs) | `基本/`, `接基本行.py` |
| 5 | Concept parts: turn base rows into fact rows (each/per, transfer, comparison, fractions, price, time …) | `概念/`, registered in `部件登記.json` |
| 5b | **Tidying** (整理): reads finished rows and adds derived rows (e.g. the unit price of an earlier purchase, used by "at the same price"). It never sees the question, and every added row names the rows it came from | `整理.py`, `整理_*.py` |
| 6 | Facts and how each kind changes the table; solving | `事實種類.py`, `事實_*.py`, `看表.py` |
| 7 | Checks before the answer leaves: unused numbers, something asked that was never said | `每個數都用到.py`, `問的跟算的.py` |

Parts do not call each other and do not see the whole table. They exchange **rows** (one line of text, fields separated by `｜`).
Every kind of row and its fields: `螺旋語版本表.json` (parser: `螺旋語.py`).

## Start here (5 files, in this order)

1. `手搓算術/語法模組/螺旋語版本表.json` — the row format
2. `手搓算術/語法模組/描述入口.py` — the conductor
3. `手搓算術/語法模組/接基本行.py` — what a sentence looks like after the base reader
4. `手搓算術/語法模組/概念/傳行.py` — how rows are passed between concept parts
5. `手搓算術/語法模組/概念/行成事實.py` — how rows become facts

Raw links to every file: [`RAW索引.md`](RAW索引.md). What changed recently: [`更新說明.md`](更新說明.md).

## Legacy (frozen since 2026-12-25, do not study or patch)

`英文讀解.py`, `英文樣板_*.py`, `每句出事實.py`, `吸附.py`, `世界事實.py`, `三線*.py`, `引擎.py`, and the script `run.py` that starts them.
They answer only when the new route cannot. An answer whose `route` starts with `舊` came from here.

## Words used in the code

| Word | Meaning |
|---|---|
| 指揮 | conductor: the only one who sees the whole problem |
| 零件／讀者 | part / reader: reads one sentence at a time |
| 整理 | tidying layer: rows in, rows out |
| 空、填 | a blank a part leaves, and the conductor's filling of it |
| 率 | "each box holds 6" |
| 移轉 | something moves from one owner to another (外 = outside the story) |
| 拒答 vs 不會 | refuses because the problem does not say, vs cannot read it yet |

Two rules for any change: parts pass **rows** to each other, never rewritten English; and the facts read from a description must be the same whatever the question is (rows may be added, never removed or edited). Set on 2026-12-31; older parts that still break a rule are being replaced one by one, so follow the rule, not those parts.

## Chinese problems

`python run_auto.py "小明有8顆糖果。小華給了小明5顆糖果。小明現在有幾顆糖果？"` uses the early Chinese reader `中文/位置.py`.

## Not in this repository

Held-out test questions, measurement logs, keys. Comments in `手搓算術/` are stripped when packing; behaviour is unchanged.
