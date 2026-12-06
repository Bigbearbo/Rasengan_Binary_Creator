# 舊工作流紀念

`cmake-single-platform_初版_20261031.yml` 是 2026-10-31 加的第一個 GitHub Actions：照 GitHub 的 CMake 範本做的。
這個專案沒有 `CMakeLists.txt`，所以每次推到 main，它都在「Configure CMake」那一步失敗。

2026-12-06 起把它搬到這裡留作紀念（放在 `workflows/` 外面就不會再跑），
換成 `.github/workflows/解題入口檢查.yml`：跟團隊的解題入口一樣，把範例題丟進公開解題器，
看它讀到什麼、答幾題、有沒有答錯，結果直接顯示在 Actions 頁面的摘要。
