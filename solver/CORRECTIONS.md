# 訂正說明 · How to teach it (corrections)

> **線上版支援暫時訂正：只在這次有效，不會變成規則；要變成規則請用本機版。**
> **This Space supports temporary corrections: they apply to this request only and never become rules. To turn a correction into a rule, use the local version.**

## 為什麼要訂正 · Why
程式讀不懂一句話就會**拒答**，並指出卡在哪一句、哪個詞。這時你可以用它**已經會的說法**告訴它那句的意思。
When the program cannot read a sentence it refuses and points to the sentence or word it got stuck on. You can then restate that sentence in wording it already knows.

## 兩種寫法 · Two forms
在題目下面加一行 `訂正:`（可以加很多行）：
Add one or more `訂正:` lines under the problem:

| 寫法 Form | 例 Example | 意思 Meaning |
|---|---|---|
| 詞換詞 word → word | `訂正: leased = occupied` | 把它不懂的說法換成它會的說法 / replace an unknown phrase with a known one |
| 整句換 sentence → sentence | `訂正: 第3句 = Tom has 5 apples.` | 第 3 句改用這個說法 / restate sentence 3 |

```
The hotel has 40 rooms. 25 rooms are leased. How many rooms are free?
Answer: 15
訂正: leased = occupied
```

## 程式怎麼處理 · What happens
1. **訂正前 Before**：先照原樣解一次。/ Solve as-is first.
2. **吸收 Absorb**：一條一條吸收訂正，告訴你哪條吃進去、哪條看不懂（看不懂會提示格式）。/ Apply each correction and report which ones it understood (with the expected format if it could not parse one).
3. **訂正後 After**：重解，顯示訂正後的答案、欄位、對錯。/ Solve again and show the new answer, column and right/wrong.
4. **驗證 Verify**：訂正要先通過小測試（換說法、換數字的變形題），才會在這題生效。/ A correction is applied only after a small test (paraphrase and number-swap variants) passes.

這幾段（訂正前／每條訂正／訂正後）和解題結果在同一個「完整結果」區塊，按一次複製就能整段帶走。/ These parts (before / each correction / after) are in the same "full result" block as the answer, so one copy button takes it all.

## 線上版和本機版的差別 · This Space vs. the local version
- **線上版（這個 Space）**：訂正只活在這次請求的記憶體裡，算完就丟，不會寫回規則庫，也不會影響其他人的下一題。/ On this Space a correction lives only in the memory of your request; nothing is written to the shared rule store and the next request (yours or anyone's) does not see it.
- **小測試比較寬**：線上版的小測試只跑原題＋換數字／換人物的變形題；本機版還會跑內部的變形卡（沒有公開），也會用變形卡找「整句換」對應的已知句。所以有些訂正線上版收、本機版會擋（例如 `reserved = occupied`：本機的卡片裡有「座位被預訂≠被佔用」的反例），有些整句換只有本機版推得出來。/ The small test here only uses the original problem plus number/name-swap variants; locally it also runs internal variant cards (not published), which are also used to map sentence rewrites. So a few corrections accepted here would be held back locally, and some sentence rewrites only work locally.
- **本機版**：訂正會寫進規則候選區，之後別的題也能用；還會做舊題不退步檢查、「測試中」累計證據（不同題答對 3 次且沒錯才轉正，錯一次就退回並記原因）。/ Locally a correction is stored as a candidate rule that later problems can use, with no-regression checks on existing problems and an on-probation stage (promoted after 3 correct uses on different problems with 0 errors, sent back after one error).

## 句型卡 · Pattern cards
進一步可以寫「句型卡」，教它把一整種寫法拆成它會的短句。卡片也要通過三道門才會上線：換說法換數字、反例、舊題不退步。**句型卡目前只能在本機版用**，線上版會略過並提示。
For a whole family of phrasings you can write a pattern card. A card goes live only after three gates: variants, counter-examples, no regression. **Pattern cards are local-only for now**; this Space skips them with a notice.

[← 回解題頁 Back to the solver](https://huggingface.co/spaces/Bigbearbo/speaking-python)
