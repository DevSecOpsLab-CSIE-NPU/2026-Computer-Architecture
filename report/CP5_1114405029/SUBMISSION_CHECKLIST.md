# CP5 提交候選驗收清單

依 [公開作業](evidence/ASSIGNMENT.md) 第 14–23、27–76、82–161、212–222 行核對。課程 README 指定課程平台公告為準；登入後的最新表單、檔案大小限制與截止時間未取得，須送件前核對。

| 官方面向 | 已驗收的技術證據 | 適用限制 |
|---|---|---|
| 功能正確（25） | 個人 Ripes TOP2_4 64/64；隔離 Web 基準與 MIN 各 64/64；原組 MIN PHP／HTTP 個人、邊界、重疊與 x0 回歸留存。 | Web 基準來源是同 ELF 迴圈移植，需教師確認指定檔案。 |
| 數值表（20） | Ripes 2696/1996；隔離 Web 2433/1991 與 2246/1838，列 CPI、IPC、結束界線、差值與加速比。 | 隔離上限 4096 未有書面核准；原版全程上限失敗紀錄已保留。 |
| 逐週期對照（20） | 新版 16 張原圖已檢視，兩版前十週期、完成、最終 W、設定及全部輸出可讀；原始 HTML 與 TSV 附錄可覆核。 | 4096 設定由來源差異及映像記錄證明。 |
| 差異分析（20） | Web 差值分解為少 153 條完成指令及少 34 個無 W 週期，並核對分支與 MIN 的 W。區分 Ripes 退出、初始化和量測界線。 | 個別無 W 週期的成因未逐項歸因。 |
| AI 揭露（15） | 報告開頭與獨立紀錄同步，含原生執行、診斷驗收及具體驗證。 | 舊 ChatGPT 紀錄依當時可見資訊與學生轉述標示。 |

## 還原 Release 附件與驗證

下載 `webrisc-v-app.tar`（179,524,096 bytes），放入 `report/CP5_1114405029/`，與 `SHA256SUMS.txt` 同層。TAR SHA-256 為 `11144b88b7a104ce04ea45ce052231ba19f4db87080714fb44ba76d83177aebb`。原始 Git checkout 在下載前有 569 個交付檔，放回附件後共有 570 個交付檔。於提交資料夾執行下列 PowerShell，可驗證全部 569 筆雜湊。

```powershell
$entries = Get-Content -LiteralPath SHA256SUMS.txt -Encoding UTF8
if ($entries.Count -ne 569) { throw "Unexpected manifest count" }
foreach ($entry in $entries) {
    $hash, $path = $entry -split "  ", 2
    if ((Get-FileHash -LiteralPath $path -Algorithm SHA256 -ErrorAction Stop).Hash -ine $hash) {
        throw "SHA-256 mismatch: $path"
    }
}
"PASS: 569 SHA-256 entries"
```

## 正式交付與重現索引

- [主報告](CP5_REPORT.md)（含 AI 揭露、輸出、實測表與證據連結）、[獨立 AI 紀錄](AI_USAGE_LOG.md)。
- [個人輸入](inputs/in_buf_1114405029.h)、[官方預期](inputs/expected_1114405029.txt)、[Ripes C](source/baseline.c)、[Ripes 實測 ELF](source/baseline-norelax.elf)、[Ripes 設定](evidence/ripes/ripes-config.png)、[Ripes 數值](evidence/ripes/ripes-metrics-full.png)、[前八筆](evidence/ripes/ripes-out-0-7.png)、[第 63 筆](evidence/ripes/ripes-out-63.png)。
- [Dockerfile](Dockerfile)、[functions.php](www/src/functions.php)、[Git diff](source/implementation.diff)、[原始 2000 週期映像 TAR（Release 附件）](https://github.com/d14405029-hub/2026-Computer-Architecture/releases/download/cp5-1114405029-docker/webrisc-v-app.tar)。
- [全程 Web 基準](evidence/diagnostic/full-baseline/program.s)、[全程 Web MIN](evidence/diagnostic/full-custom/program.s)、[量測及截圖索引](CP5_REPORT.md)、[隔離版精確差異](evidence/diagnostic/maxCycle.diff)、[隔離重現](evidence/diagnostic/REPRODUCE.md)。
- [精確檔案及 SHA-256 清單](SHA256SUMS.txt)，附錄包含補充 32 對 MIN、原版 2000 上限失敗、原始診斷與歸檔資料。全部診斷 HTML 中的大型流水線快照以 gzip 無損壓縮。日誌與佐證附錄並非獨立必交欄位。

技術候選可供審閱。仍待課程確認教師指定 Web 基準、允許的全程測量方式及 CP3 funct3=000 的例外。公開 MIN 為 010，原組 000 與公開 THRESHOLD 同碼。32 對 MIN 是補充證據，其配對未列為官方規格。
