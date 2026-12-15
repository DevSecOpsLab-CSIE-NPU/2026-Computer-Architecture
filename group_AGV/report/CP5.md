# CP5：客製化指令的 cycles 與 CPI 比較

> 請以實際模擬結果填寫所有 `[待填]` 欄位。不要以預估值代替量測值；截圖與輸入/輸出資料請一併提交。

## AI 使用揭露

| 日期 | 工具 | 用途 | 提問內容摘要 | 採用的部分與你如何驗證 |
|---|---|---|---|---|
| 2026/12/15 | GitHub Copilot（Copilot SDK in VS Code） | 整理 CP5 報告模板 | 依 CP5 規格建立報告架構，涵蓋 Ripes、WebRISC-V 量測、輸出檢查及比較 | 採用章節與記錄表格；逐項對照作業要求，確認包含 Ripes 數值與輸出檢查、WebRISC-V 兩版數值與前 10 週期證據，以及兩模擬器差異欄位。報告中的量測結果尚待本人實測填入。 |
| 2026/12/15 | GitHub Copilot（Copilot SDK in VS Code） | 產生個人測試資料 | 依提供的課程倉庫連結，使用 `gen_input.py` 和完整學號產生 TOP2_4 輸入與預期輸出 | 採用產生的 64 筆輸入與預期輸出；以獨立 TOP2_4 黃金計算重新檢查全部 64 筆，結果一致；前三筆預期值為 `0x0000FF0F`、`0x00004C7D`、`0x00007C7C`。 |

> 若另有 AI 協助，請在表格中逐次新增一列；若實際未使用 AI，應改為明確記載「未使用」。請依實際採用情形修正上列內容，並確實完成所述驗證。

## 1. 測試設定與程式

| 項目 | 設定 |
|---|---|
| 學號 | `1114405018` |
| 自訂指令 | `[待填：指令名稱與語意]` |
| 輸入資料產生方式 | `python3 gen_input.py 1114405018`（使用課程倉庫的 `top2_4_demo/ripes/gen_input.py`） |
| Ripes 版本 | `[待填]` |
| WebRISC-V 上游版本 | `ea0d51f` |
| WebRISC-V 自訂指令分支 | `my-custom-isa` |
| Ripes Pipeline / ISA | 5-stage / RV32I |
| Forwarding 設定 | 開啟；所選 5-stage processor 的描述為「with hazard detection/elimination and forwarding」 |
| 分支處理方式 | 分支在 EX 階段判斷；taken 時重導向 PC 並清除錯誤路徑上的指令 |

baseline 與加速版使用相同的程式主體及資料，只有迴圈內的計算部分不同。兩版皆執行相同次數的工作，並以輸出檢查確認運算正確。

**程式差異摘要：**

- baseline 迴圈計算：`[待填]`
- 加速版迴圈計算／自訂指令：`[待填]`
- 其他程式主體是否相同：`[是/否；若否，說明原因並修正後再量測]`
- 結束方式：Ripes `[ecall (a7=93) / 最後指令位址 breakpoint]`；WebRISC-V `[自然執行完畢，沒有 ecall]`

## 2. 計數方法

- **Ripes cycles**：讀取 `instrs.retired` 等於總指令數時的 cycles。
- **WebRISC-V cycles**：記錄 `EXECUTION COMPLETED IN N CLOCK CYCLES`，並以流水線表最後一條指令 `W` 所在欄位交叉確認。
- **CPI** = cycles / instrs.retired。
- **IPC** = instrs.retired / cycles。
- clock rate 不納入比較。

## 3. 第 1 段：Ripes RV32I baseline

### 3.1 數值

| 版本 | cycles | instrs.retired | CPI | IPC |
|---|---:|---:|---:|---:|
| RV32I baseline | `17356` | `13268` | `1.31` | `0.764` |

### 3.2 輸出正確性

輸入檔：`in_buf_[學號].h`；預期輸出檔：`expected_[學號].txt`。

| 索引/位址 | `out_buf` 實際值 | 預期值 | 相符 |
|---:|---:|---:|---|
| `0` / `0x130C` | `0x0000FF0F` | `0x0000FF0F` | 是 |
| `1` / `0x1310` | `0x00004C7D` | `0x00004C7D` | 是 |
| `2` / `0x1314` | `0x00007C7C` | `0x00007C7C` | 是 |

檢查結論：Ripes 記憶體中的 `out_buf` 前三筆均與 `expected_1114405018.txt` 相符。

### 3.3 證據

- Ripes 設定與執行截圖：`[待填：檔名/相對路徑]`
- 個人輸入資料：[in_buf_1114405018.h](in_buf_1114405018.h)
- 預期輸出資料：[expected_1114405018.txt](expected_1114405018.txt)

## 4. 第 2 段：WebRISC-V baseline 與加速版

### 4.1 數值

| WebRISC-V 版本 | cycles（完成訊息） | 最後指令 `W` 週期 | instrs.retired | CPI | IPC |
|---|---:|---:|---:|---:|---:|
| baseline | `[待填]` | `[待填]` | `[待填]` | `[cycles ÷ instrs.retired]` | `[instrs.retired ÷ cycles]` |
| 自訂指令加速版 | `[待填]` | `[待填]` | `[待填]` | `[cycles ÷ instrs.retired]` | `[instrs.retired ÷ cycles]` |

兩種讀值是否一致：baseline `[是/否；差值與原因待查]`；加速版 `[是/否；差值與原因待查]`。

### 4.2 輸出正確性

| 版本 | `out_buf` 與黃金模型是否一致 | 驗證方式/抽查值 |
|---|---|---|
| baseline | `[是/否]` | `[待填]` |
| 自訂指令加速版 | `[是/否]` | `[待填]` |

### 4.3 逐週期流水線證據

附上兩版本前 10 個週期的流水線表截圖，並確認截圖所用程式與本次數值相同。

- baseline：`[待填：截圖檔名/相對路徑]`
- 自訂指令加速版：`[待填：截圖檔名/相對路徑]`

## 5. Ripes 與 WebRISC-V 比較

### 5.1 cycles 差異

| 比較對象 | Ripes cycles | WebRISC-V cycles | 差值（WebRISC-V − Ripes） |
|---|---:|---:|---:|
| baseline | `[待填]` | `[待填]` | `[待填]` |
| 自訂指令加速版（若有可比的 Ripes 版本） | `[待填/不適用]` | `[待填]` | `[待填/不適用]` |

觀察到的差距是否為 1 cycle：`[待填]`。差距出現的指令或週期：`[待填：根據流水線表指出位置；此處描述觀察，不展開 CP6 的 hazard/stall 分析]`。

### 5.2 數值差異與現象

- WebRISC-V baseline 相較 Ripes baseline：`[待填：cycles、指令數、CPI/IPC 的差異]`
- WebRISC-V 加速版相較 baseline：`[待填：指令數及 cycles 如何改變，CPI/IPC 如何改變]`
- 比較結論：`[待填：是否達到加速；依據實測值說明]`
- 若兩模擬器存在 1 cycle 差距，是否改變加速版與 baseline 的比較結論：`[待填：說明]`
- 觀察到差異的位置（指令/週期）：`[待填]`

> 本檢查點只比較數值並描述現象；hazard、stall、forwarding 的成因分析留待 CP6。

## 6. WebRISC-V 自訂指令實作與交付

- 上游 commit：`ea0d51f`
- 自訂指令分支：`my-custom-isa`
- `www/src/functions.php` 修改摘要：`[待填：ctrlUnit、ctrlAlu、ALU、instrType、instrName、decInstr 的實作重點]`
- `php -l` 檢查：`[待填：執行檔案與結果]`
- PHP CLI `ALU()` 測試：`[待填：輸入、預期值、實際值]`
- PHP CLI `decInstr()` 測試：`[待填：組合語言、預期機器碼、實際機器碼]`
- `git diff` 檢查：`[待填：diff 檔案或附錄位置]`
- Docker 映像檔與 Dockerfile：`[待填：交付檔名/相對路徑]`
- 從匯出的 tar 載入並執行驗證：`[待填：操作及確認頁面/指令可執行的證據]`

## 7. 附件檢查清單

- [ ] Ripes 5-stage、RV32I、forwarding 與分支處理設定截圖
- [ ] Ripes cycles、`instrs.retired`、CPI、IPC
- [ ] 個人 `in_buf_[學號].h` 與 `expected_[學號].txt`（或前三筆值）
- [ ] 至少三個 `out_buf` 與預期值的對照結果
- [ ] WebRISC-V baseline 與加速版前 10 週期流水線表截圖
- [ ] WebRISC-V baseline 與加速版的 cycles、指令數、CPI、IPC
- [ ] 最後一條指令的 `W` 週期與完成週期訊息對照
- [ ] `webrisc-v-app.tar`、`Dockerfile`、修改後的 `www/src/functions.php`
- [ ] `www/src/functions.php` 的 `git diff`
- [ ] 完整 AI 使用揭露表
