# 團隊分工（公開版）/ How the team works (public version)

2026-12-05。這份說明 HandWired-LeftBrain-1（手搓左腦1號）解題程式背後是誰在做、怎麼分工、怎麼一起工作。內容只寫角色，不寫人名；不含金鑰、本機路徑或未公開的成績。
This page explains who builds the HandWired-LeftBrain-1 word-problem solver, how the work is divided, and how the team works together. It names roles, not people, and contains no keys, local paths or unpublished scores.

---

## 0. 老實說：這個專案實際上怎麼運作 / Honestly: how this project actually runs

**中文**

這個解題程式不是一個人寫的，也不是一個 AI 寫的。實際情形是：

- **使用者主持並裁定。** 他出題、示範怎麼拆題、決定方向；規則有爭議時由他做最後裁定。他沒講到的事，總指揮照他以前說過的話判，並寫下依據。
- **終端機 Claude 是總指揮。** 派工、合併、巡檢、裁定，盯資源和用量。它自己很少直接寫解題規則。
- **Claude 子代理線長一任接一任。** 每條線（讀英文、A1 主鏈、使用者規則、X 基礎線……）由一位子代理做一段工作，交件時寫交接段，下一任讀完接著做。到 12-05 為止，像 A1 主鏈線已經接到第六十任。
- **電腦 Codex** 做解題線、數學課程線、寫補丁，也負責核對別線的成果；很多真錯是它抓到的。
- **視窗 ChatGPT** 出教師訂正包（錯題該怎麼讀）和量測報告。
- **視窗 Claude、Gemini** 給意見、看程式、在討論房提出看法。
- **免費模型** 負責出題（出題工廠）、當模型老師（提訂正候選，要過小測試才生效）、盲算（不看程式答案自己算一遍來核對）。

AI 會犯錯，這個團隊也一樣。下面第 3、4 節是兩件真實的失誤，寫出它們怎麼被抓到、怎麼修。

**English**

This solver was not written by one person or by one AI. In practice:

- **The user leads and makes the final calls.** He writes problems, demonstrates how to break them down, and sets direction; disputes over rules end with his ruling. Where he has not spoken, the coordinator rules by what he has said before and writes down why.
- **Terminal Claude is the coordinator.** It dispatches, merges, patrols and rules, and watches resources and usage. It rarely writes solver rules itself.
- **Claude sub-agent line leads work in relays.** Each line (English reading, A1 main chain, user-rules, X base line, …) is worked by one sub-agent for one stretch, which writes a hand-off and passes it on. By 2026-12-05 the A1 main-chain line had reached its 60th term.
- **Desktop Codex** runs solver lines and a math-curriculum line, writes patches, and cross-checks other lines; many real errors are caught by it.
- **ChatGPT (window)** produces teacher-correction packs and measurement reports.
- **Claude (window) and Gemini** give opinions and code review in the discussion room.
- **Free models** generate problems (problem factory), act as model teacher (proposing corrections that must pass a small test), and blind-solve problems as a cross-check.

AIs make mistakes, and so does this team. Sections 3 and 4 below are two real mistakes, how they were caught and how they were fixed.

---

## 1. 角色 / Roles

**中文**

| 角色 | 做什麼 |
|---|---|
| 使用者（專案主持人） | 主持專案；出題、示範怎麼拆題；對規則和爭議做最後裁定。他說過的話就是規格。 |
| 終端機 Claude（總指揮） | 派工、裁定、合併成果、巡檢。每次裁定都寫進判斷紀錄；派工前先查小弟名冊，不重複開線。 |
| Claude 子代理線長 | 每條線一位線長，例如讀英文線、A1 主鏈線、使用者規則線、X 基礎線（量測與工具）。一任接一任：每任只做一段，交件時寫交接段，下一任接著做。 |
| 電腦 Codex | 解題線、數學課程線；寫補丁、核對別人的成果（常常是它抓到真錯）。 |
| 視窗 ChatGPT | 做教師訂正包（整理錯題該怎麼讀）和量測報告。 |
| 視窗 Claude、Gemini | 給程式意見，在討論房旁聽、提出看法。 |
| 免費模型 | 出題工廠（產新題，程式解完再對答案）、模型老師（提訂正候選，要通過小測試才生效）、盲算（不看程式答案自己算一遍，用來核對）。 |

**English**

| Role | What it does |
|---|---|
| The user (project lead) | Runs the project; writes problems and demonstrates how to break them down; makes the final call on rules and disputes. What the lead has said is treated as the spec. |
| Terminal Claude (coordinator) | Dispatches work, makes rulings, merges results, patrols the lines. Every ruling goes into a decision log; before opening a new line it checks the roster of existing helpers. |
| Claude sub-agent line leads | One lead per line — English reading, A1 main chain, user-rules, X base line (measurement and tooling), and others. Leads work in relays: each term does one piece of work, writes a hand-off section, and the next term picks it up. |
| Desktop Codex | Solver lines and a math-curriculum line; writes patches and cross-checks other lines' work (it often catches the real errors). |
| ChatGPT (window) | Prepares teacher-correction packs (how a missed problem should be read) and measurement reports. |
| Claude (window), Gemini | Give code review and opinions; listen in on the discussion room. |
| Free models | Problem factory (generates new problems; the program solves them and answers are checked), model teacher (proposes correction candidates that must pass a small test before they go live), blind solver (solves independently, used as a cross-check). |

---

## 2. 協作方式 / How we work together

**中文**

- **工單**：每件事開一張單，記開單人和討論概要；誰接、做到哪都看得到。
- **交接段**：線長收工前寫交接：做了什麼、數字、開關名、下一任先做什麼。下一任先讀交接再開工。
- **提交前檢查**：所有提交都走同一支檢查程式，帶身分。它會擋下做錯的提交，例如：
  - R10：要提交的檔已被別的身分認領 → 擋。
  - R15：程式 import 了一個只在工作區、還沒進版本庫的模組 → 擋（避免把別人沒完成的東西帶上線）。
- **判斷紀錄**：總指揮每次裁定都寫下依據；使用者沒給建議的事，照他說過的話判。
- **鎖版跑與資料快照**：量測鎖定某個提交版本，資料也先拍快照，量測期間別人改檔不會混進結果。
- **兩臂量測**：每個改動都跑「關／開」兩臂比較。對→錯、對→拒、拒→錯都必須是 0。
- **「錯 ≤ 救的 1/10」**：一條新規則救回的題目，至少要是它新增錯題的 10 倍，才放進主答欄；不到就只放通報欄。
- **拒答優先**：寧可不答，也不亂答。題目缺資訊、或答案靠不住，就拒答並指出卡在哪一句。
- **爭議題標記跳過**：同一題有兩種合理讀法時，兩個答案都算對；這種題只標記、跳過，不拿來學規則。
- **錯靠設計擋**：同樣的錯出現第二次，就改工具讓它做不出來，不靠口頭叮嚀。

**English**

- **Tickets**: every task gets a ticket with who opened it and a summary of the discussion; anyone can see who took it and how far it got.
- **Hand-off sections**: before a line lead stops, it writes what it did, the numbers, switch names, and what the next term should do first. The next lead reads it before starting.
- **Pre-commit check**: every commit goes through one checker, signed with the committer's role. It blocks mistakes, for example:
  - R10: a file being committed is claimed by another role → blocked.
  - R15: code imports a module that exists only in the working tree and is not in version control → blocked (so nobody ships someone else's unfinished work).
- **Decision log**: every ruling by the coordinator is written down with its reason. Where the lead gave no instruction, the ruling follows what the lead has said before.
- **Locked-version runs and data snapshots**: measurements run against a fixed commit and a frozen copy of the data, so edits by other lines during the run cannot leak into the result.
- **Two-arm measurement**: every change is measured off vs. on. Right→wrong, right→refused and refused→wrong must all be 0.
- **"Errors ≤ 1/10 of rescues"**: a new rule goes into the main answer column only if it rescues at least ten times as many problems as it breaks; otherwise its answers stay in the notice column.
- **Refusal first**: no answer is better than a wrong one. Missing information or an untrustworthy answer → refuse, and point to the sentence where it got stuck.
- **Disputed problems are flagged and skipped**: if a problem has two reasonable readings, both answers count as right; such problems are flagged and not used to learn rules.
- **Errors are blocked by design**: when the same mistake happens twice, the tooling is changed so it cannot happen again, instead of relying on reminders.

---

## 3. 一個實例 / A worked example (2026-12-05)

**中文**

1. **放寬**：A1 主鏈線第五十九任為了多答一些題，把「部分免費」這一族放寬：題目裡多出來、沒用到的數，就當干擾照答。
2. **核出真錯**：電腦 Codex 核對時發現真錯。一題「票價 $36，另付運費 $5」應該是 41，程式答 36；另一題「票價 $36，折扣 $3」應該是 33，也答 36。運費和折扣被當成干擾丟掉了。
3. **總指揮更正規則**：沒用到的數一律先記成【未用】。只有能在句子層級證明它跟所求無關時（例如年齡句裡的人沒出現在問句、或那句根本不是錢），才可以標【干擾】照答。錢的增減（運費、折扣、稅、小費）一律不能當干擾。裁定寫進判斷紀錄。
4. **收窄並做成反例卡**：A1 第六十任把放寬收回來，三題結果變成：41 那題改成拒答（不再答錯）、33 那題由別的路答對、年齡那題照樣答對。這三題寫成固定的反例卡，以後每次改動都要重跑、不能再錯。第六十任同時發現另一個不屬於 A1 的錯（「另付運費」那句被單獨加總），照規矩不改別線的檔，轉給讀英文線。

**English**

1. **Loosening**: the 59th term of the A1 main-chain line loosened the "partly free" family to answer more problems: an extra number that the solution did not use was treated as a distractor, and the problem was answered anyway.
2. **A real error is caught**: Desktop Codex cross-checked and found real errors. A ticket at $36 plus $5 delivery should be 41, but the program said 36; a $36 ticket with $3 off should be 33, also answered 36. Delivery and the discount had been dropped as "distractors".
3. **The coordinator corrects the rule**: an unused number is first recorded as [unused]. It may be labelled [distractor] and the problem answered only if the sentence itself proves it is irrelevant to the question (e.g., an age sentence about someone the question does not ask about, or a sentence with no money in it). Money changes (delivery, discounts, tax, tips) can never be distractors. The ruling goes into the decision log.
4. **Narrowed, with counter-example cards**: the 60th term rolled the loosening back. The 41 problem is now refused (no longer wrong), the 33 problem is answered correctly by another route, and the age problem stays correct. All three became fixed counter-example cards that every future change must pass. The 60th term also found an error outside A1's files (a "pays $5 for shipping" sentence summed on its own); following the rules, it did not edit another line's file and passed it to the English-reading line.

---

## 4. 第二個實例：提交帶進別線沒完成的程式 / A second example: a commit carried another line's unfinished code (2026-12-05)

**中文**

1. **出錯**：讀英文線第四十二任提交自己的改動時，同一個檔裡剛好有使用者規則線（第十五任）還沒提交的一段新守門，也被一起帶進版本庫。那段程式 import 了一個新模組，但這個模組還只在工作區、沒進版本庫。
2. **怎麼發現**：鎖版量測一跑，在那個版本上 import 失敗。原本的檢查只確認「暫存區和工作區一致」，擋不到「兩條線同時改同一個檔」。
3. **先止血**：回到前一個好的版本繼續量測。
4. **改工具，不只提醒**：X 基礎線在提交前檢查加了 **R15**：要提交的 .py 會被解析出所有 import，每個模組都必須已經在版本庫裡、或這次一起提交、或是標準庫／已安裝套件；只存在工作區的模組 → 擋下，並寫出檔名、行號、模組名，建議「一起提交它，或把那段改動留給原作者」。附 7 個測試例。從 12-05 起生效。

**English**

1. **The mistake**: when the 42nd term of the English-reading line committed its change, the same file also held an unfinished new guard written by the user-rules line (15th term), and it went into the repository too. That code imported a new module that existed only in the working tree.
2. **How it was found**: the locked-version measurement failed with an import error on that commit. The existing check only verified "staged = working tree", which cannot catch two lines editing the same file.
3. **Stop the bleeding**: measurements went back to the previous good commit.
4. **Fix the tool, not just remind people**: the X base line added **R15** to the pre-commit check: every import in a committed .py file must resolve to something already tracked, committed in the same commit, or in the standard library / installed packages; a module that exists only on disk → blocked, with file, line and module name, and the advice "commit it too, or leave that change to its author". It ships with 7 test cases and has been in force since 2026-12-05.

---

## 5. 主持人說過的方向 / Direction from the project lead

以下是使用者（專案主持人）說過、決定了整個專案方向的話。原話照錄（中文），附英文意譯；私人內容一律不收。
Below are things the project lead said that set the direction of the whole project. Quotes are verbatim in Chinese, with an English paraphrase; nothing private is included.

**原話 / Verbatim quotes**

- 「子代理弄錯了就想辦法在設計上讓他下次不會錯，通知他錯反而是最弱的，就像方言難改」（12-01）
  — When a sub-agent gets something wrong, change the design so it can't get it wrong next time; telling it about the mistake is the weakest fix, like trying to correct a dialect. *(This is where "errors are blocked by design" comes from.)*
- 「有爭議的題都標記，不急著學，還很多沒爭議的等著排隊學」（12-05）
  — Flag every disputed problem and don't rush to learn from it; there are plenty of undisputed ones waiting in line.
- 「題庫有點爭議很正常，沒必要硬解」（12-04）
  — It's normal for a problem set to have some disputed items; no need to force a solution.
- 「and很多時候是等價的主詞省略句子，這樣轉換就乾淨很多。Alvin had 57 marbles／Alvin played two games」（12-04）
  — "and" is often just a sentence with the subject left out; reading it that way makes the conversion much cleaner. ("Alvin had 57 marbles and played two games" → two short sentences.)
- 「讓訂正系統開始長大，這塊才是程式腦的核心」（12-04）
  — Let the correction system grow; that is the core of the program brain.
- 「讓他用工具強化自己和訂正」（12-05）
  — Let it use tools to strengthen itself and correct itself.
- 「跑的時候複製某個時間的版本去跑，然後留下紀錄，這樣大家就能繼續工作了」（12-05）
  — When you run a measurement, copy a snapshot from a point in time and keep a record, so everyone else can keep working. *(This became the locked-version runs.)*

**代述 / Paraphrased**

- 主持人要求：修理工具的人有權直接跑實驗，不用排隊等量測。
  The lead asked that whoever is fixing the tooling may run experiments directly instead of queueing.
- 主持人要求：程式從訂正學到的新規則，先自己跑小測試，通過才上線；規則可以再錯再改，要看長期。
  The lead asked that rules the program learns from corrections first pass a small self-test before going live; a rule may be wrong and be fixed again — judge it over the long run.
