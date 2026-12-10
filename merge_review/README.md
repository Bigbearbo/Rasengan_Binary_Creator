# merge_review：造表線合併審查包

來源：主線私有倉 commit `9c5cb711e`，只取 git HEAD 的版本。註解和 docstring 已經去掉，程式行為不變。

- `造表線/`：視窗Claude（Fable）的造表2，正在跟主線英文讀解合併，目前是合併中的快照。
- 其他檔：主線英文讀解、事件框架、三線合併等，是要接進造表的那一端。
- 不含任何題庫、保留題、量測紀錄。

共 92 個檔。沒帶的：造表線/GPT外測試.py、造表線/GPT量保留.py、英文讀解_事件起點.py（HEAD 沒有）、讀解轉倉鼠_關係.py（HEAD 沒有）

## 全部檔案的 Raw 網址

GPT 12-10 03:15 回報：GitHub 的目錄頁讀不到，但 Raw 網址讀得到。所以這裡把每個檔的 Raw 網址都列出來。

- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E4%B8%89%E7%B7%9A_%E9%80%A0%E8%A1%A8%E7%B7%9A.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E4%B8%89%E7%B7%9A%E5%90%88%E4%BD%B5.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E4%BA%8B%E4%BB%B6%E6%89%80%E6%B1%82%E5%AE%88%E6%81%86.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E4%BA%8B%E4%BB%B6%E6%A1%86%E6%9E%B6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E5%9B%A0%E6%9E%9C%E6%A8%A1%E6%93%AC.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E5%BC%95%E6%93%8E.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E6%80%9D%E8%80%83%E8%BF%B4%E5%9C%88.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E8%8B%B1%E6%96%87%E6%A8%A3%E6%9D%BF_%E5%90%90%E8%A1%A8.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E8%8B%B1%E6%96%87%E8%AE%80%E8%A7%A3.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E8%8B%B1%E6%96%87%E8%AE%80%E8%A7%A3_%E4%B8%8D%E5%8B%95%E5%B8%B3.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E8%8B%B1%E6%96%87%E8%AE%80%E8%A7%A3_%E5%AF%A6%E7%8F%BE%E6%80%A7.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E8%8B%B1%E6%96%87%E8%AE%80%E8%A7%A3_%E7%9C%81%E7%95%A5%E9%82%84%E5%8E%9F.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/GPT%E9%87%8F.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/each%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E4%B8%BB%E5%88%87%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E4%B8%BB%E5%88%87%E8%A9%A6%E4%BA%8C.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E4%B8%BB%E7%B7%9A%E8%A3%9C%E7%89%A9%E6%AF%94.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E4%B8%BB%E8%A3%9C%E7%9C%8B.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E4%B8%BB%E8%A9%9E%E9%A1%9E.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E4%BA%8B%E5%AF%A6%E8%A1%A8.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E4%BA%8B%E5%AF%A6%E9%87%8F.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E4%BA%A4%E6%98%93%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%80%8D%E6%95%B8%E9%87%8F.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%85%A5%E5%8F%A3.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%85%A8%E9%87%8F.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%8B%95%E5%90%91%E5%AD%97%E5%85%B8.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%8F%8D%E4%BE%8B%E5%85%A8.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%8F%8D%E4%BE%8B%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%90%8C%E5%88%97%E5%9E%8B.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%90%8D%E8%A9%9E%E7%89%87%E8%AA%9E.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%95%8F%E5%8F%A5%E6%8F%90%E9%87%8F.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%9B%9E%E6%AD%B8%E5%8D%A1%E6%A8%B9.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%A4%A7%E5%AF%AB%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%AD%90%E5%8F%A5%E6%8B%86.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%AE%88%E5%B8%B3.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%AE%B9%E5%99%A8%E6%B5%81%E5%8B%95%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%B0%8F%E9%8C%AF%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%B0%8F%E9%8C%AF%E8%A9%A6%E4%BA%8C.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%B1%AC%E6%80%A7%E6%AF%94%E8%BC%83%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%B1%AC%E6%80%A7%E7%9B%B2%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%B1%AC%E6%80%A7%E7%9B%B2%E8%A9%A62.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%B1%AC%E6%80%A7%E7%9B%B2%E8%A9%A63.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%B1%AC%E6%80%A7%E7%9B%B2%E8%A9%A64.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%B1%AC%E6%80%A7%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%B7%AE%E4%B8%80%E6%AD%A5.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%B7%AE%E6%AF%94%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E5%B9%B9%E6%9E%9D%E5%B8%B3.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E6%89%80%E6%9C%89%E6%A0%BC%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E6%89%80%E6%9C%89%E6%A0%BC%E9%87%8F.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E6%8B%86%E9%87%8F.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E6%8E%9B%E6%8E%A5%E5%B0%8D%E7%85%A7.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E6%8F%9B%E5%95%8F%E5%8F%A5%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E6%8F%9B%E7%AE%97%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E6%99%82%E9%96%93%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E6%9C%AA%E5%AF%A6%E7%8F%BE%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E6%9C%AA%E7%9F%A5%E9%87%8F%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E6%A1%86%E6%9E%B6%E9%87%8F.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E6%A8%B9%E5%9B%9E%E6%AD%B8.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E6%AD%B8%E9%A1%9E.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E6%AF%94%E5%9B%9E%E6%AD%B8.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E7%8E%87%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E7%9B%B2%E8%A9%A610.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E7%9B%B2%E8%A9%A611.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E7%9B%B2%E8%A9%A612.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E7%9B%B2%E8%A9%A613.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E7%9B%B2%E8%A9%A614.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E7%9B%B2%E8%A9%A615.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E7%9B%B2%E8%A9%A616.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E7%9B%B2%E8%A9%A617.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E7%9B%B2%E8%A9%A618.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E7%9B%B2%E8%A9%A65.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E7%9B%B2%E8%A9%A66.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E7%9B%B2%E8%A9%A67.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E7%9B%B2%E8%A9%A68.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E7%9B%B2%E8%A9%A69.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E7%9C%81%E7%95%A5%E9%82%84%E5%8E%9F.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E8%A3%9C%E4%B8%81_%E7%A9%BA%E6%AE%BC.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E8%A3%9C%E7%89%A9%E5%85%A9%E7%89%88%E8%A9%A6.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E8%A9%9E%E5%BD%A2%E9%80%9A%E7%94%A8.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E8%A9%9E%E6%80%A7%E8%A3%9C%E5%88%A4.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E8%AE%80%E6%A0%BC.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E8%B7%91.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E9%80%9A%E5%A0%B1%E9%87%8F.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E9%80%A0%E8%A1%A8.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E9%80%A0%E8%A1%A82.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E9%82%84%E5%8E%9F%E7%A8%BD%E6%A0%B8.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E9%8C%AF%E5%8D%81%E5%9B%9B.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E9%8F%A1%E9%A0%AD%E9%87%8F.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E9%9B%99%E5%AD%90%E5%8F%8D%E4%BE%8B.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E9%9B%99%E5%AD%90%E5%8F%8D%E4%BE%8B%E4%B8%89.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E9%9B%99%E5%AD%90%E5%8F%8D%E4%BE%8B%E5%9B%9B.py
- https://raw.githubusercontent.com/Bigbearbo/Rasengan_Binary_Creator/main/merge_review/%E9%80%A0%E8%A1%A8%E7%B7%9A/%E9%BB%9E%E5%90%8D%E5%9C%96.py
