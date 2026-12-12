# AI 使用紀錄

學號 1114405054，CP5 CLZ。以下紀錄可併入正式報告附錄或交付目錄。

| 日期 | 工具 | 用途 | 提問摘要 | 採用內容與驗證方法 |
|---|---|---|---|---|
| 2026-12-13（Asia/Taipei） | Copilot SDK in VS Code | 協助完成 CP5 測資、CLZ 自訂指令、量測、報告及交付整理 | 延續 CP1–CP4，核對並修正 CP3/CP4 編碼差異；生成個人資料；實作 baseline 與 accelerated 程式；量測 Ripes/WebRISC-V；整理報告與提交檔案 | 採用個人測資生成方式、CP3 的 custom-0、funct3=101、funct7=0 編碼與零輸入回傳 32 的 CLZ 語意。以 generator 單元測試、PHP 語法檢查及 5 個 CLZ 邊界值測試驗證程式；逐筆比對 Ripes 64 筆與 WebRISC-V 兩版各 32 筆輸出；核對實際 cycle、retired、CPI、IPC 與截圖證據。AI 使用紀錄另存於本檔案，不重複列入正式報告正文。 |
