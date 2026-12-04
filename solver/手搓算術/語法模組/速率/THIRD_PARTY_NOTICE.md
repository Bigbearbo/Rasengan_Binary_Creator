# 外部概念及來源聲明（非原始碼直接移植）

參考作品：Roy, Subhro and Roth, Dan. *Unit Dependency Graph and its Application to Arithmetic Word Problem Solving*，AAAI 2017。公開實作為 CogComp/arithmetic，https://github.com/CogComp/arithmetic ，MIT License，Copyright (c) 2022 CogComp。

來源固定 commit：`9c8b5855e9d25dc312f25569fccb740cab6ab61e`。

查閱：`src/main/java/run/RunDriver.java`（來源 blob SHA `a327eb668073fe6e8637a812fa9751b10ca11e30`）、`src/main/java/rate/RateDriver.java`（`11bf3a7d13afd308488d3c6abb662cba0740d0d2`）、`src/main/java/constraints/ConsInfSolver.java`（`dbc2ca2b827d0b1d122938d8a1bda809e2bd1c97`），以及根目錄 `LICENSE`（`b5e1298365a9931569b6f6e812da44ec65cdda40`）。

本包自行設計的 Python 依存守門與對照測試只吸收「rate 標籤／同單位關係／路徑限制」等觀念；沒有複製上述 Java 原始碼，也沒有攜帶 `data/questions.json`、作者模型權重或任何外部原題。若接件者後續改為直接移植 Java 實作，請先保存 MIT LICENSE 原文，逐一核對其他依賴／資料之授權。

MIT LICENSE 原文： https://github.com/CogComp/arithmetic/blob/9c8b5855e9d25dc312f25569fccb740cab6ab61e/LICENSE 。
