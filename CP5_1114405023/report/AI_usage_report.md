# AI Usage Disclosure｜AI 使用揭露

以下依 CP5 目前可見對話及實驗截圖逐次整理，共 85 筆。日期依實驗日期及截圖時間歸類（2026 年）；較早對話有部分省略，當次完整回覆不可見時僅記錄後續可觀察證據。本表不代表完整聊天匯出；若另有未保留的 AI 使用，須依原紀錄補列。

| 日期 / Date | 工具 / Tool | 用途 / Purpose | 提問內容摘要 / Prompt summary | 採用的部分與驗證 / Adoption and verification |
|---|---|---|---|---|
| 2026/12/01 | ChatGPT | 編譯除錯 | 01. 貼出 baseline.c 找不到的錯誤 | 辨識檔名與目錄問題；後續以 min.c 編譯紀錄確認。 |
| 2026/12/01 | ChatGPT | 編譯操作 | 02. 要求自行編譯 | 自行於終端機操作；後續產生 min.o。 |
| 2026/12/01 | ChatGPT | 標頭檔除錯 | 03. 貼出 stdint.h 找不到的錯誤 | 後續成功產生 min.o；當次完整修正指令未保留。 |
| 2026/12/01 | ChatGPT | 物件檔辨識 | 04. min.o 無法以文字編輯器顯示 | 以 objdump、readelf 讀取二進位物件檔。 |
| 2026/12/01 | ChatGPT | 反組譯驗證 | 05. 提供 min.o 的 objdump 與 readelf | 確認 ELF32、RISC-V、REL，及 min_s32 的指令。 |
| 2026/12/01 | ChatGPT | 連結除錯 | 06. start.S、benchmark.c 找不到 | 後續切換至 c_baseline 後成功連結。 |
| 2026/12/01 | ChatGPT | 連結除錯 | 07. 再次回報相同找不到檔案錯誤 | 後續終端機顯示正確工作目錄及 ELF。 |
| 2026/12/01 | ChatGPT | 檔案定位 | 08. 詢問檔案在哪裡 | 切換至 c_baseline，確認 start.S、benchmark.c 可用。 |
| 2026/12/01 | ChatGPT | 編譯確認 | 09. 貼出成功連結的終端機畫面 | 確認 baseline.elf 已產生。 |
| 2026/12/01 | ChatGPT | ELF 驗證 | 10. 貼出 readelf 的 ELF header | 確認 ELF32、EXEC、RISC-V、入口 0x0。 |
| 2026/12/01 | ChatGPT | Ripes 測試 | 11. 貼出 out_buf 符號及執行畫面 | 初期 MIN baseline：324 cycles、212 retired；不當作 CP5 TOP2_4 數據。 |
| 2026/12/01 | ChatGPT | 記憶體檢視 | 12. 貼出 Ripes memory map | 辨識 .text、.rodata、.bss 與輸出位址。 |
| 2026/12/01 | ChatGPT | 記憶體定位 | 13. 提供低位址記憶體多張截圖 | 辨識畫面尚非 out_buf，後續定位 0x10000070。 |
| 2026/12/01 | ChatGPT | 輸出檢視 | 14. 貼出初期 MIN 輸出片段 | 以有號 32-bit 值解讀輸出。 |
| 2026/12/01 | ChatGPT | 輸出檢視 | 15. 補貼包含 0x10000070 的畫面 | 取得初期測試的輸出起始資料。 |
| 2026/12/01 | ChatGPT | 處理器設定 | 16. 詢問 Ripes 怎麼設定 | 後續選擇標準 5-stage processor。 |
| 2026/12/01 | ChatGPT | 處理器設定 | 17. 提供處理器選單 | 確認選用具 forwarding 的五階段模型。 |
| 2026/12/01 | ChatGPT | ISA 設定 | 18. 提供 RV32I、M/C 未勾選畫面 | 確認 RV32I 設定。 |
| 2026/12/01 | ChatGPT | 量測確認 | 19. 提供 RV32I 執行截圖 | 初期 MIN baseline 324 cycles、212 retired；與 TOP2_4 區分。 |
| 2026/12/12 | ChatGPT | 作業測資 | 20. 詢問是否有 gen_input.py | 後續取得腳本及個人化 header、expected 檔。 |
| 2026/12/12 | ChatGPT | 作業理解 | 21. 詢問是否直接採用指定測試資料 | 使用學號生成的 64 筆資料；以 expected 輸出檢查。 |
| 2026/12/12 | ChatGPT | 實驗設計 | 22. 詢問用自己的 baseline 與 Web 自訂指令跑同一測資 | 後續以同一組 TOP2_4 資料完成比較。 |
| 2026/12/12 | ChatGPT | 工作負載 | 23. 詢問做 TOP2_4 還是自己的指令 | 選擇 TOP2_4 作為工作負載、MIN 作為加速指令。 |
| 2026/12/12 | ChatGPT | 最佳化構想 | 24. 詢問 TOP2_4 能否用 MIN 加速 | 後續以三組 signed MIN 替換並驗證 64 筆結果。 |
| 2026/12/12 | ChatGPT | 操作指引 | 25. 要求一步步引導 | 依序完成測資、Ripes、Web、MIN 及匯出。 |
| 2026/12/12 | ChatGPT | 版本管理 | 26. 詢問是否須在自己的分支修改 | 後續以個人分支及 git status 確認。 |
| 2026/12/12 | ChatGPT | 分支檢查 | 27. 貼出 VS Code 專案與 dev 分支畫面 | 確認畫面為個人分支；未據此宣稱已 push。 |
| 2026/12/12 | ChatGPT | 檔案準備 | 28. 回報已下載 | 後續提供 baseline.c、header、gen_input.py、expected 檔案清單。 |
| 2026/12/12 | ChatGPT | 測資檔案 | 29. 貼出 ripes 資料夾清單 | 確認所需檔名存在。 |
| 2026/12/12 | ChatGPT | Shell 除錯 | 30. 貼出 C 陣列在 zsh 的 parse error | 辨識 C 程式碼應放在原始檔而非 shell。 |
| 2026/12/12 | ChatGPT | Shell 除錯 | 31. 貼出 #define、#include、out_buf 的 zsh 錯誤 | 後續改以 baseline.c 編譯。 |
| 2026/12/12 | ChatGPT | C 原始碼 | 32. 貼出 baseline.c 開頭及 top2_4_ref | 確認 N=64、signed char 拆解及 min/max 運算。 |
| 2026/12/12 | ChatGPT | ELF 檢查 | 33. 貼出 ELF header 及 out_buf 位址 0x11AC | 確認 ELF32、EXEC；後續重新編譯的位址改為 0x11B0。 |
| 2026/12/12 | ChatGPT | Ripes 初次量測 | 34. 貼出 2680 cycles、2010 retired 及記憶體畫面 | 保留初次量測，正式版本採後續 2681/2011。 |
| 2026/12/12 | ChatGPT | 反組譯分析 | 35. 貼出 baseline.elf 完整反組譯 | 確認 44 條靜態指令含終止段、迴圈分支及 out_buf=0x11B0。 |
| 2026/12/12 | ChatGPT | Ripes 正式量測 | 36. 貼出 2681 cycles、2011 retired 與 memory map | 以截圖確認 CPI 1.33、IPC 0.75 及 exit code 0。 |
| 2026/12/12 | ChatGPT | 輸出檢查 | 37. 提供 Ripes out_buf 起始值截圖 | 與 expected 的起始值核對。 |
| 2026/12/12 | ChatGPT | 匯出方式 | 38. 詢問能否直接匯出記憶體 | 最終以截圖保存輸出；未確認 GUI 匯出功能。 |
| 2026/12/12 | ChatGPT | 輸出檢查 | 39. 補貼多張 Ripes 輸出截圖 | 取得中段及末端資料；正式報告以可見位址抽查。 |
| 2026/12/12 | ChatGPT | 輸出檢查 | 40. 補貼缺少的 Ripes 中段資料 | 與先前截圖拼接核對位址連續性。 |
| 2026/12/12 | ChatGPT | 版本確認 | 41. 貼出 ea0d51f、個人分支、working tree clean | 確認 WebRISC-V 固定版本與分支。 |
| 2026/12/12 | ChatGPT | 部署方式 | 42. 詢問能否直接使用作業提供的連結 | 實際採本機 clone 並修改的方式。 |
| 2026/12/12 | ChatGPT | Docker 安裝 | 43. 詢問是否需 Docker Desktop | 後續以 docker version、hello-world 驗證環境。 |
| 2026/12/12 | ChatGPT | Docker 檢查 | 44. 提供 Docker 版本輸出 | 確認 CLI 可執行。 |
| 2026/12/12 | ChatGPT | Docker 檢查 | 45. 提供 Hello from Docker! | 確認 daemon、映像下載及容器執行。 |
| 2026/12/12 | ChatGPT | 專案定位 | 46. 提供 WebRISC-V VS Code 根目錄 | 確認 Dockerfile 與 www 位置。 |
| 2026/12/12 | ChatGPT | Docker 建置 | 47. 提供 COPY 修改及 build 完成畫面 | 確認映像成功建置且含 www 原始碼。 |
| 2026/12/12 | ChatGPT | 部署驗證 | 48. 提供 localhost 初始畫面 | 確認 WebRISC-V 1.8.6 可開啟。 |
| 2026/12/12 | ChatGPT | Web 設定 | 49. 提供 RV32IM 組語編輯器畫面 | 設定相同 ISA、forwarding、flush 模式。 |
| 2026/12/12 | ChatGPT | 重新建置 | 50. 貼出 docker build 成功及容器 ID | 確認容器已建立；具體建置命令依實際紀錄。 |
| 2026/12/12 | ChatGPT | 週期上限 | 51. 提供顯示 5000 cycles 的編輯器畫面 | 後續以 init.php diff 確認由 2000 改為 5000。 |
| 2026/12/12 | ChatGPT | 組語轉換 | 52. 貼出 64 筆資料及 Web baseline 組語 | 調整地址至 0x400/0x500 並自然終止；保留計算主體，教師原始 baseline 等效性待確認。 |
| 2026/12/12 | ChatGPT | 載入程式 | 53. 提供已貼入組語的編輯器 | 後續流水線第 10 週期證明載入成功。 |
| 2026/12/12 | ChatGPT | 操作定位 | 54. 詢問 Step Forward 在哪裡 | 後續執行至第 10 週期。 |
| 2026/12/12 | ChatGPT | Web 除錯 | 55. 回報按了沒反應 | 後續提供頁面、logs 及執行畫面；當次修正細節未完整保留。 |
| 2026/12/12 | ChatGPT | Web 除錯 | 56. 貼出執行區空白但按鈕存在 | 檢查程式載入狀態；後續恢復正常。 |
| 2026/12/12 | ChatGPT | Web 除錯 | 57. 貼出 not loaded、EMPTY 畫面 | 確認須載入程式；後續第 10 週期畫面正常。 |
| 2026/12/12 | ChatGPT | 流水線觀察 | 58. 提供 current cycle:10 畫面 | 確認執行進度並開啟 Execution Table。 |
| 2026/12/12 | ChatGPT | 前十週期 | 59. 貼出 baseline 1–10 週期表 | 核對第一條 W=5、lw W=10、cycle 8 停滯；移位量負號為待驗證顯示問題。 |
| 2026/12/12 | ChatGPT | Baseline 量測 | 60. 貼出完成 2439 cycles | 以完成畫面記錄 Web baseline 週期。 |
| 2026/12/12 | ChatGPT | 最後 W | 61. 貼出缺少欄標的流水線末端 | 建議縮小頁面補上週期與指令名稱；當時尚未確認 W 編號。 |
| 2026/12/12 | ChatGPT | 最後 W | 62. 補貼 2389–2439 的完整表頭 | 確認最後 bne 的 W=2439。 |
| 2026/12/12 | ChatGPT | 記憶體範圍 | 63. 貼出 Data Memory 查詢選單 | 將範圍設為 1280–1532，覆蓋 64 words。 |
| 2026/12/12 | ChatGPT | Baseline 正確性 | 64. 貼出 Web baseline 全部 64 筆 | 與預期模型比對；後續取得教師 expected 文字再確認。 |
| 2026/12/12 | ChatGPT | PHP 實作 | 65. 貼出 functions.php 函式清單 | AI 提供六函式修改腳本，內部 ALU control 選 00111；初版 funct3 錯誤，後續修正。 |
| 2026/12/12 | ChatGPT | 編碼更正 | 66. 提供教師分配表 010、0000000、0001011 | 拒用初版 000，修正 ctrlAlu、decInstr、instrName；機器碼 0x00B5250B。 |
| 2026/12/12 | ChatGPT | 語法檢查 | 67. 回報 No syntax errors detected | 確認語法通過；AI 提供 PHP CLI 單元測試。 |
| 2026/12/12 | ChatGPT | 單元測試 | 68. 貼出 ALL TESTS PASSED | 10/10 通過，含極值；採用重建 Docker 與七指令整合測試。 |
| 2026/12/12 | ChatGPT | 組譯驗證 | 69. 貼出 MIN 指令載入畫面 | 核對 min a2,a0,a1 的 R-type 欄位及 0x00B5260B。 |
| 2026/12/12 | ChatGPT | 時序驗證 | 70. 貼出七指令 11 週期表 | 確認四條 MIN 均到 W，無額外停滯。 |
| 2026/12/12 | ChatGPT | 操作範圍 | 71. 詢問暫存器查詢範圍 | 指定 x10–x16；後續以 Registers 畫面驗證。 |
| 2026/12/12 | ChatGPT | 介面定位 | 72. 貼出 Data Memory 畫面 | 更正應點 Registers，而非設定資料記憶體範圍。 |
| 2026/12/12 | ChatGPT | 整合測試 | 73. 貼出 x10–x16 數值 | 七個值全符預期；AI 提供三處 MIN 替換程式。 |
| 2026/12/12 | ChatGPT | 最佳化檢查 | 74. 貼出 baseline_web.s 與 min_web.s diff | 確認 7 條靜態指令替換為 3 條，計算主體保留。 |
| 2026/12/12 | ChatGPT | 前十週期 | 75. 貼出 MIN 版 1–10 週期表 | 確認與 baseline 初始化及載入時序相同。 |
| 2026/12/12 | ChatGPT | 效能量測 | 76. 貼出 2248 cycles 及最後 W 表 | 確認兩者均為 2248，與 2439 比較節省 191 cycles。 |
| 2026/12/12 | ChatGPT | MIN 正確性 | 77. 貼出三張共 64 筆輸出畫面 | 逐筆核對；後續教師 expected 文字提供正式比對依據。 |
| 2026/12/12 | ChatGPT | 進度確認 | 80. 詢問是否只剩報告 | 列出尚待 expected 及 TAR 重新載入驗證，不把未完成事項當成已完成。 |
| 2026/12/12 | ChatGPT | 後續流程 | 84. 詢問接下來如何做 | 要求提供 expected 並驗證 TAR，後續確實提供 expected 及 8080 測試。 |
| 2026/12/12 | ChatGPT | 黃金模型 | 85. 貼出 expected 的 index 0–63 | 與 Web baseline、MIN 實際輸出核對；Ripes 以可見位址抽查。 |
| 2026/12/12 | ChatGPT | 差異檔用途 | 86. 詢問組語 diff 是否正確 | 確認三處替換，並區分組語 diff 與 functions.php Git diff。 |
| 2026/12/12 | ChatGPT | 載入除錯 | 87. 貼出把 diff 放進組語編輯器的畫面 | 更正須貼七指令測試程式並切 RV32IM。 |
| 2026/12/12 | ChatGPT | TAR 驗證 | 88. 貼出 not loaded 的驗證頁面 | 引導載入七指令；當時網址連接埠仍待確認。 |
| 2026/12/12 | ChatGPT | TAR 執行 | 89. 貼出 localhost:8080、11 cycles | 確認獨立驗證環境的執行；仍須檢查暫存器。 |
| 2026/12/12 | ChatGPT | TAR 功能 | 90. 貼出 11 cycles 與完整暫存器 | x10–x16 全部符合；docker load 終端紀錄仍未提供。 |

