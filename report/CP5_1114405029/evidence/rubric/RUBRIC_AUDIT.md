# CP5 作業規格與逐週期驗證

此檔記錄 2000 週期原版及先前補充實驗。4096 隔離全程診斷與本次規格驗收請見 [最終報告](../../CP5_REPORT.md) 和 [提交清單](../../SUBMISSION_CHECKLIST.md)。

## 2,000 週期上限

課程來源 HEAD 46c099c29b5bc51fe7b33edc4db2b33c392ac9b1，Web 上游 ea0d51f9142775d56925bd46160734771f7aadc9。課程 top2_4_demo/webriscv/www/src 與本機 WebRISC-V/www/src 下列六個檔案逐檔 SHA-256 相同，工作樹的 www 差異只有 functions.php：

- init.php:13 將 maxCycle 固定為 2000。engine.php:16–30 先檢查，再顯示上限、重設 session 並結束。engine.php:36–44 才分派 forward、back、refresh 或 new。
- executeAll.php:12–14 反覆呼叫 engine.php。executeStep.php:12 呼叫同一引擎。header.php:152、172、184、196 為新視窗、Execute ALL、Step Forward、Step Back 入口。editor.php:58 顯示固定週期限制。header.php:26–43、282–307 的執行設定只提供分支方式、forwarding 和架構，未提供週期上限調整。
- 課程 ASSIGNMENT.md:66 指定教師 Web 版 baseline。Git tree 與文字查到 ripes/baseline.c、baseline.elf，以及 calib_webriscv.txt、bne_nt_hazard_webriscv.txt、bne_nt_nohazard_webriscv.txt 等校準或分支實驗。webriscv/README.md:3 記載該目錄僅提供乾淨 PHP。此固定提交未找到獨立的教師 Web TOP2_4 baseline。

未找到符合原提交映像的全程執行入口。Step Forward、Step Back 與新視窗均受相同前置檢查。實際的 64 筆回應已保存。正式解法需課程提供指定 Web 基準，或核准同一 ELF 迴圈移植並指定如何在受支援的環境量完整 64 筆；兩段的週期和維持診斷性質。 [實際上限訊息](../cross-sim/top2-web-64-execute.html)

## MIN 跨模擬器對齊

Web 組譯載入頁的 11 個 32-bit 指令字與 Ripes text 逐位元相同，包含兩個分支的實際機器碼。Web 表格分支位移顯示是 Ripes 反組譯顯示的兩倍，對齊表保留 Web 字串及共同 PC。由獨立 signed 比較重播 32 組輸入所決定的 243 個 PC／指令序列，逐列與完整 Web W 表吻合。Ripes CLI trace 提供第 0–100 欄，其中 66 個 WB 與序列相符；其餘 177 條由相同指令字、相同輸入、Ripes 243 條主體實測及 32/32 輸出交叉驗證。其逐條 Ripes WB 週期欄留空。 [機器字](static-binary-equivalence.tsv) · [對齊](min-alignment.tsv)

| 觀測點 | Ripes WB 週期 | Web W 週期 | 差 |
|---|---:|---:|---:|
| 第一條初始化 addi | 5 | 5 | 0 |
| 第 1 輪 blt | 11 | 12 | −1 |
| 第 1 輪 sw | 14 | 14 | 0 |
| 第 1 輪 bne | 17 | 17 | 0 |
| 第 2 輪第一條 lw | 20 | 19 | +1 |
| 第 2 輪 blt | 23 | 23 | 0 |
| 第 4 輪 sw | 48 | 47 | +1 |
| 第 8 輪 bne | 96 | 94 | +2 |
| 第 32 輪主體退休界線 | 373 | 358 | +15 |

Ripes 0 起算的欄位已換成 1 起算比較。第 8 輪可直接定位淨差 2。主體末端的淨差為 15，兩個觀測點的淨差相差 13 週期。重做 1 至 32 輪的獨立 Ripes 前綴診斷，只改迴圈終點，每次均核對 body 退休數加三條退出。前綴「含退出週期減 Web 全程對應 bne 的 W」在首輪為 5，於第 4、5、9、11、12、15、17、18、19、21、23、24、27、28、31 輪各增加 1，末值 20。15 個增量都出現在 blt 跳過搬移的輪次。前綴的最後 bne 會落空，且有退出尾段。這個關聯協助定位差異，無法替代原始全程 177 條未匯出的 Ripes 逐欄紀錄。以原 ELF 正向逐步確認主體第 243 條在 cycle 373，含退出則為 378／246。主體差 15 由相同退休界線的實測值相減。 [前綴診斷](min-prefix-boundaries.tsv) · [主體界線原圖](../cross-sim/min-ripes-cycle-373.jpg) · [更正與證據](../cross-sim/RIPES_BOUNDARY_CORRECTION.md)

## Web MIN 週期與 CPI

| 指標 | 基準 | 自訂 | 變化 |
|---|---:|---:|---:|
| 完成指令 | 243 | 227 | −16（6.58%） |
| 總週期 | 358 | 294 | −64（17.88%） |
| cycles − W | 115 | 67 | −48 |
| CPI | 1.473251 | 1.295154 | −0.178097（12.09%） |
| IPC | 0.678771 | 0.772109 | +0.093338（13.75%） |
| 週期加速比 | — | — | 1.217687× |

兩版首次 W 皆為 cycle 5，故前四個週期均無退休。首次到最後 W 之間的無 W 週期分別 111 與 63。最後 fetch 位於 354／290，最後 W 在 358／294，中間四週期屬尾端在途指令，已含在總週期內。基準最後 bne 的連續間隔全為 11，自訂全為 9，第一輪 bne 已分別在 17／15。基準 trace 有 16 列 addi 僅標 F，皆是在 blt 跳轉時抓到的條件搬移，未到 W；該 16 個 F 又都與其他指令的 W 同週期。這證明沖刷列數無法直接等同沒有退休的週期。兩版尾端 bne 仍保留。64 週期減少可直接拆成 16 條退休與 48 個區間內無退休週期，細部機制留待 CP6。 [統計](pipeline-summary.json) · [逐項觀測](observations.log)

## 官方評量項目與規格符合性

| 官方項目 | 實證與核對方式 | 驗證限制與待確認事項 |
|---|---|---|
| 功能正確 25 | Ripes TOP2_4 64/64。MIN 兩模擬器 32/32，Docker 重載的兩組邊界各 64/64。以逐字 TSV、獨立 signed model 與實測讀回對照。[Ripes](../ripes/out_buf_verification.tsv) · [MIN](../cross-sim/min-ripes-outputs.tsv) · [跨平台](../cross-sim/cross-output-verification.log) | 官方 Web TOP2_4 全程未完成，小組編碼與公開配置衝突。取得指定基準、全程測法及書面編碼例外。 |
| 數值表 20 | Ripes TOP2_4、共同 MIN、Web MIN 加速分別報告；從 W 欄重算，並保存 GUI 計數界線。[跨平台表](../cross-sim/CROSS_SIM_REPORT.md) · [Web 原始數據](../web/measurements.json) | 全程 Web TOP2_4 缺正式數值。依教師指示補單次運行，單次全程與分段診斷分開列示。 |
| 逐週期對照 20 | 原圖核對兩個 Web MIN 的第 1–10 週期、最後 W 與完成數字，另有 66 次跨平台直接對齊。[基準首十](../web/baseline-first-ten.png) · [MIN 首十](../web/custom-first-ten.jpg) · [基準末 W](../web/baseline-final-w.jpg) · [MIN 末 W](../web/custom-final-w.jpg) | TOP2_4 Web 診斷 GUI 已補齊並驗收，完整正式版仍待教師指定。[11 張診斷原圖](../cross-sim/TOP2_WEB_GUI_ACCEPTANCE.md) |
| 差異分析 20 | 主體界線 15 週期差、前 66 次直接 WB、32 次前綴、Web 64 週期分解及 CPI／IPC 記錄於本頁。[對齊](min-alignment.tsv) · [前綴](min-prefix-boundaries.tsv) · [分解](pipeline-summary.json) | Ripes 逐週期匯出有限，正式 TOP2_4 全程比較缺資料。保留已驗證範圍並遵循課程流程補完。 |
| AI 揭露 15 | 主報告開頭表列 ChatGPT／Codex 與使用者本機操作，包含驗證方法及登記日期說明。已用 Markdown 渲染器檢查。[報告](../../CP5_REPORT.md) · [揭露紀錄](../../AI_USAGE_LOG.md) | 個別 ChatGPT 原始逐字對話與時間未保存，已明確註記。可補存原對話若課程要求。 |

TOP2_4 Web 診斷已驗收 11 張原始 PNG，上限畫面吻合原始 HTTP，兩段前十週期及完成與 64 筆記憶體畫面均可讀。正式全程量測仍待教師指示，暫定 MIN 配對與編碼例外仍待確認。
