# CP5 — BITREV 客製化指令的 cycles 與 CPI 比較

## AI 使用揭露

| 日期 | 工具 | 用途 | 提問內容摘要 | 採用的部分與你如何驗證 |
|---|---|---|---|---|
| 2026-12-06 | OpenCode AI | 解釋 CP5 流程與計數規則 | 詢問 CP5 要做什麼、需要哪些資料及要交哪些項目 | 採用 cycles、退休指令數、CPI／IPC 的計數方式；以 Ripes telemetry `cycles=2008`、`instrs.retired=1876`，及 WebRISC-V 完成訊息與最後 `W` 欄位 `1941/1941`、`533/533` 核對。 |
| 2026-12-06 | OpenCode AI | 查閱課程 repo 與 BITREV CP1–CP3 | 提供課程網址、PR #7/#24/#33、學號 `1114405042`，要求只讀檢視並依本組題目規劃 CP5 | 依 PR #24/#33 找到 BITREV 的 11 組既有 CP1 測資與五段遮罩演算法；對照課程 encoding plan，確認 CP3 的 `funct7/funct3=0/0` 與現行表 `1/1` 不一致。 |
| 2026-12-06 | OpenCode AI | 產生 64 筆 BITREV 個人測資 | 補充作業要求需有 `out_buf[63]`，要求檢查 CP5 是否合規 | 以完整學號 seed 產生 64 筆資料；驗證輸入與四份組合語言資料區一致，C baseline 對逐位元 reference 為 `64/64 PASS`，Ripes harness `t5/x30=64` 且 exit code 0。 |
| 2026-12-06 | OpenCode AI | 實作 WebRISC-V BITREV、baseline／加速版及容器 | 要求依 BITREV 題目做 CP5、完成後不開 PR 供本人檢查 | `php -l www/src/functions.php` 無語法錯誤；PHP CLI 的 ALU 六筆向量、`decInstr` 兩種暫存器組合、名稱／型別測試通過；從 tar 載入 image 後跑 baseline 與加速版，均 `64/64 PASS`，cycles／最後 `W` 分別為 `1941/1941`、`533/533`。 |
| 2026-12-06 | OpenCode AI | 引導 Ripes 操作與畫面辨識 | 協助從 Editor 載入 ELF、執行 baseline、找 Memory viewer 與處理器選擇 | 使用者提供的 Processor 截圖顯示 5-stage、RV32I、exit code 0、cycles 2008、retired 1876、CPI 1.07、IPC 0.934；Select Processor 視窗顯示 forwarding/hazard 模型說明及 M/C 未勾選，另有 datapath 圖。兩張 Memory 截圖分別顯示 `out_buf[0..7]` 位址和值，以及 `out_buf[63]` 位址 `0x12C0`、值 `0x0F1C657C`，均與 golden output 相符。 |
| 2026-12-06 | OpenCode AI | 逐項稽核 CP5 繳交標準 | 重新提供截圖、數值、測資、Docker 等明確要求，請檢查目前成品 | 對照報告與實測資料確認 64 筆輸出、數值表、Docker tar 與 diff；比對使用者提供的 Ripes 截圖，確認統計數字可見，但 forwarding／branch handling 設定截圖、Ripes out_buf 位址截圖及 Web GUI 截圖尚未完成。 |
| 2026-12-07 | OpenCode AI | 核對 BITREV 教師編碼分配 | 要求確認 CP3 欄位圖與 CP5 custom instruction 是否一致 | 查核教師現行 `custom0_encoding_plan.csv` 確認 BITREV 為 `funct7=0000001, funct3=001`；更新 CP3-B 編碼說明、組譯向量與欄位圖，並以 GNU as／objdump 驗證三個機器碼。 |
| 2026-12-07 | OpenCode AI | 依 CP5 最新繳交規格逐項核對 | 提供完整 CP5 計數規則、Ripes/WebRISC-V 交付與 Docker 指引，要求確認符合度 | 以 `random.Random(1114405042)` 重算並比對 64 筆輸入／golden；C reference `64/64 PASS`；Ripes baseline `2008/1876`、correctness harness exit 0 且 `x30=64`；source checker 確認 Ripes／Web baseline loop 相同；Web HTTP 兩版 `64/64 PASS`，cycles/最後 W 為 `1941/1941`、`533/533`；php -l/PHP CLI、tar load、映像 ID 與 HTTP 200 均驗證。 |

## 1. 本次目標

量測 BITREV 的 RV32I baseline 與 WebRISC-V 客製化 BITREV 版本，對照 cycles、動態指令數、CPI、IPC 與輸出正確性。

計算方式：`CPI = cycles / instrs.retired`，`IPC = instrs.retired / cycles`；不比較 clock rate。

## 2. 設計與測試資料

BITREV 定義為 `rd[i] = rs1[31-i]`（`i=0…31`）。本次個人資料由 `gen_cp5_input.py 1114405042` 以完整學號作為 Python PRNG seed，產生 64 個 32-bit 輸入；輸入生成方式與課程 `gen_input.py` 相同（`random.Random(int(student_id)).getrandbits(32)`），`expected_1114405042.txt` 則改以 BITREV 逐位元參考函式產生 golden output。完整 64 筆資料見同目錄的 header 與 expected 檔；下表列出需截圖核對的 `out_buf[0..7]` 與 `out_buf[63]`。

| 序號 | Ripes `out_buf` 位址 | 輸入 | 預期輸出 | Ripes correctness harness 實際輸出 | 結果 |
|---:|---:|---:|---:|---:|:---:|
| 0 | `0x11C4` | `0xC0389B09` | `0x90D91C03` | `0x90D91C03` | PASS |
| 1 | `0x11C8` | `0x389D974A` | `0x52E9B91C` | `0x52E9B91C` | PASS |
| 2 | `0x11CC` | `0xB8EB4F52` | `0x4AF2D71D` | `0x4AF2D71D` | PASS |
| 3 | `0x11D0` | `0x883F7998` | `0x199EFC11` | `0x199EFC11` | PASS |
| 4 | `0x11D4` | `0xD0F2CAC0` | `0x03534F0B` | `0x03534F0B` | PASS |
| 5 | `0x11D8` | `0xF8AF7572` | `0x4EAEF51F` | `0x4EAEF51F` | PASS |
| 6 | `0x11DC` | `0x0BFFF75B` | `0xDAEFFFD0` | `0xDAEFFFD0` | PASS |
| 7 | `0x11E0` | `0xC3F6025A` | `0x5A406FC3` | `0x5A406FC3` | PASS |
| 63 | `0x12C0` | `0x3EA638F0` | `0x0F1C657C` | `0x0F1C657C` | PASS |

Ripes correctness-only harness 逐筆將 `a0`（與量測 baseline 相同的 RV32I 計算）存入 `out_buf`，再與 `expected_buf` 比較；任一筆不符即走 `verify_fail`。本次 CLI 執行 exit code 0 且 `t5/x30=64`，因此表列各位址的實際值均通過比對。完整個人測資與 golden output 分別附於 `in_buf_1114405042.h`、`expected_1114405042.txt`。

RV32I baseline 在迴圈外預載四組遮罩，迴圈內以五段遮罩交換完成 BITREV，計算區 23 條指令。baseline 與加速版共同保留相同遮罩初始化；Web 加速版只將迴圈內計算區替換為一條 `bitrev a0, a0`。外層迴圈、資料、load/store、計數器更新、指標與 branch 均相同。Web 兩版都以最後一條 `nop` 自然結束，不使用 `ecall`。

**編碼來源與文件同步**：教師現行 [`custom0_encoding_plan.csv`](https://github.com/DevSecOpsLab-CSIE-NPU/2026-Computer-Architecture/blob/main/before-mid-term/custom0_encoding_plan.csv) 將 BITREV 分配為 `funct7=0000001, funct3=001`。本機 CP3-B 的編碼說明、組譯測試與欄位圖已依此更新，CP5 WebRISC-V 亦採用相同分配。`report/CP3.md` 仍待負責組員整合 CP3-B 段落。

## 3. 結果與分析

### Ripes RV32I baseline

以 Ripes v2.3.0 CLI、處理器 `RV32_5S`、ISA extensions 空（RV32I）執行 `ripes_baseline.elf`；計數在 `ecall` 結束時讀取。由於 linker relaxation 會把 `la` 對 `out_buf` 縮成依賴未初始化 `gp` 的位址，本次 ELF 使用 `-Wl,--no-relax`；反組譯確認 input/output 指標均為 PC-relative `auipc/addi`。

**來源格式注意**：此 Ripes ELF 由本組的 `ripes_baseline.S` 組譯，沒有直接由指南範例 `top2_4_demo/ripes/baseline.c` 編譯。手寫 RV32I loop 是為了與 Web baseline 的計算主體逐指令對齊；若評分要求嚴格使用 C 編譯流程，這項來源格式差異仍需向助教確認。

| cycles | instrs.retired | CPI | IPC |
|---:|---:|---:|---:|
| 2008 | 1876 | 1.070362 | 0.934263 |

資料正確性另用 `ripes_verify.S`（此 harness 加入 expected 比對，不納入量測）執行；Ripes 回報 exit code 0，`t5/x30=64`，即 64 筆全部相等。C baseline 與獨立逐位元 reference 也為 64/64 PASS。`ripes_baseline_telemetry.json` 保存 CLI 數值與處理器資訊。

本 ELF 的 `out_buf[0]` 位址為 `0x11C4`，`out_buf[7]` 位址為 `0x11E0`，`out_buf[63]` 位址為 `0x12C0`。上表列出 9 個實際／預期值與 Ripes 比對結果，符合規格所允許的數值輸出檢查方式。

Ripes 設定截圖 [`cp5_ripes_processor_settings.png`](figures/cp5_ripes_processor_settings.png) 顯示 5-stage processor、RV32I，以及該模型內建 hazard detection／forwarding。此 Ripes 模型沒有獨立的 branch-policy 選項；本報告記錄其預設 not-taken 預測與 EX 階段分支判定方式。輸出值以本節的數值表及 correctness harness 驗證。

### WebRISC-V baseline 與加速版

使用 WebRISC-V 指定 commit `ea0d51f` 的本機 checkout（分支 `my-custom-isa`），設定 RV32IM 模式中的 32-bit 架構、forwarding active、branch flush。程式本身只使用 RV32I 指令及 custom-0 BITREV。cycles 依左側完成訊息讀取；退休指令數為流水線表中出現 `W` 的動態指令列數。

| Web 版本 | cycles | instrs.retired | CPI | IPC | 最後指令 `W` 欄位 |
|---|---:|---:|---:|---:|---:|
| baseline | 1941 | 1874 | 1.035752 | 0.965482 | 1941 |
| BITREV 加速版 | 533 | 466 | 1.143777 | 0.874297 | 533 |

兩版最後一條指令的 `W` 週期分別與 `EXECUTION COMPLETED IN` 的 1941、533 一致。兩版 WebRISC-V Data Memory 中的 `out_buf` 都與個人 golden output **64/64 相同**。WebRISC-V 1.8.6 的 `.align 2` 將 `.data` 起點由 1024 推進到 1028；本程式的 `out_buf[0]` 位址為 1284，`out_buf[63]` 位址為 1536。

動態指令數可由程式展開路徑核對：Web 共同 setup 17 條、baseline 每輪 `1 lw + 1 count update + 23 BITREV + 1 sw + 2 pointer update + 1 bne = 29` 條，另有最後 `nop`，所以 `17 + 64×29 + 1 = 1874`。加速版每輪 7 條，故 `17 + 64×7 + 1 = 466`。Ripes 結尾有 3 條（`li a0,0; li a7,93; ecall`），故 baseline 為 `17 + 64×29 + 3 = 1876`。

在相同 Web workload 下，加速版退休指令數減少 1408 條（75.13%），cycles 減少 1408（72.54%，約 3.64 倍 cycles 比值）。加速版 CPI 反而較高（1.143777 對 1.035752），因為 BITREV 計算縮短後，迴圈初始化、每輪 load/store、指標／計數更新及 branch 這些固定指令與流水線填充／排空週期占比變大；CPI 是平均每條退休指令的週期，不等同完成固定工作所需的總 cycles。此處只描述數值現象，hazard／stall 成因留至 CP6。

流水線表的指令文字把 baseline 的 `slli/srli ..., 16` 顯示成 `..., -16`；WebRISC-V 的 RV32 disassembler 將 5-bit shamt 以 signed 數字格式顯示。兩版實際 `out_buf` 均 64/64 對上 golden，故此處是顯示文字，不是輸出錯誤。

### Ripes 與 WebRISC-V baseline 對照

| 比較 | Ripes | WebRISC-V | 差距 |
|---|---:|---:|---:|
| baseline cycles | 2008 | 1941 | Ripes 多 67 cycles |
| baseline retired | 1876 | 1874 | Ripes 多 2 條 |
| baseline CPI | 1.070362 | 1.035752 | Ripes 高 0.034610 |

兩個 baseline 的迴圈主體相同；結尾不同：Ripes 使用 `li a0,0; li a7,93; ecall`，Web 使用一條 `nop` 自然結束，因此退休指令數相差 2 條。此 64 筆 workload 的 cycles 總差為 67；程式含 63 次 taken 的 `bne` 迴圈分支，差距出現在兩個模擬器的分支週期模型與結束流程對照中。這是本次觀察到的總差距，不當成單一分支只差 1 cycle；它不改變 Web baseline 到 Web 加速版的比較結論（1941→533 cycles）。hazard／stall 原因留至 CP6。

### 功能與 PHP 驗證

- 個人 C baseline 對獨立逐位元 reference：64/64 PASS。
- `verify_cp5_sources.py` 確認 Ripes／Web baseline loop body 相同；Web baseline／加速版的 setup、loop 周邊、load/store、計數器、branch、data 段完全相同，僅 calculation 區由 23 條 RV32I 指令換成 1 條 BITREV。
- Ripes RV32I verification harness：exit code 0、`t5/x30=64`。
- WebRISC-V baseline：out_buf 對 golden output 64/64 PASS。
- WebRISC-V BITREV：out_buf 對 golden output 64/64 PASS。
- PHP 8.0：`php -l www/src/functions.php` 顯示無語法錯誤。
- PHP CLI：ALU 測試 6/6 PASS；`decInstr` 對 `bitrev a0,a1`、`bitrev a0,a0` 得 `0x0205950B`、`0x0205150B`；指令型別／名稱測試 PASS。
- Docker image 已建置，HTTP 首頁回應 200；tar 在不同工作目錄重新載入後，baseline 與 BITREV 兩個程式也各自 64/64 PASS，且 cycles、最後 W、CPI／IPC 與建置映像一致。

### 截圖與交付檢查

數值與功能已由 Ripes CLI／WebRISC-V 執行驗證。既有 Ripes 截圖與重新執行 WebRISC-V 後擷取的畫面已整理至 `report/figures/`：

| 截圖 | 內容 | 狀態 |
|---|---|---|
| [`cp5_ripes_statistics.png`](figures/cp5_ripes_statistics.png) | Ripes cycles、instrs.retired、CPI、IPC | 可交 |
| [`cp5_ripes_processor_settings.png`](figures/cp5_ripes_processor_settings.png) | Ripes Select Processor：5-stage、RV32I、hazard/forwarding 模型 | 可交 |
| [`cp5_ripes_datapath.png`](figures/cp5_ripes_datapath.png) | Ripes 5-stage datapath 圖 | 補充佐證 |
| [`cp5_web_baseline_pipeline_first10.png`](figures/cp5_web_baseline_pipeline_first10.png) | Web baseline 執行表，含前 10 週期 | 可交 |
| [`cp5_web_baseline_completion_1941.png`](figures/cp5_web_baseline_completion_1941.png) | Web baseline 完成訊息、1941 cycles 與執行設定 | 可交 |
| [`cp5_web_baseline_final_w_1941.png`](figures/cp5_web_baseline_final_w_1941.png) | Web baseline 最後 10 週期；最後指令 `W` 位於 cycle 1941 | 可交 |
| [`cp5_web_baseline_pipeline_last50_w_1941.png`](figures/cp5_web_baseline_pipeline_last50_w_1941.png) | Web baseline 原始瀏覽器畫面，顯示 1891–1941 週期與最後 `W` | 可交 |
| [`cp5_web_baseline_output_memory.png`](figures/cp5_web_baseline_output_memory.png) | Web baseline Data Memory，涵蓋 out_buf 位址 1284–1536 | 可交 |
| [`cp5_web_bitrev_pipeline_first10.png`](figures/cp5_web_bitrev_pipeline_first10.png) | Web BITREV 前 10 週期流水線 | 可交 |
| [`cp5_web_bitrev_pipeline_final_w_533.png`](figures/cp5_web_bitrev_pipeline_final_w_533.png) | Web BITREV 最後 10 週期；最後指令 `W` 位於 cycle 533 | 可交 |
| [`cp5_web_bitrev_completion_533.png`](figures/cp5_web_bitrev_completion_533.png) | Web BITREV 完成訊息、533 cycles 與執行設定 | 可交 |
| [`cp5_web_bitrev_output_memory.png`](figures/cp5_web_bitrev_output_memory.png) | Web BITREV Data Memory，涵蓋 out_buf 位址 1284–1536 | 可交 |
Web baseline／BITREV 的前 10 週期、完成訊息、最後 `W` 與 Data Memory 畫面均已補齊；兩版輸出由 HTTP 測試驗證為 64/64 PASS。Ripes 輸出檢查以本節列出的實際／預期數值及 64 筆 correctness harness 比對結果呈現。工作資料夾中的兩張不完整 Web baseline 草稿圖未納入此提交；其餘重複、未載入程式、編譯器錯誤或與 CP5 無關的截圖也未列入交付資料夾。

### WebRISC-V 差異與容器

WebRISC-V 來源快照固定於 commit `ea0d51f9142775d56925bd46160734771f7aadc9`、分支 `my-custom-isa`，位於 [`../src/cp5/WebRISC-V/`](../src/cp5/WebRISC-V/)。`functions.php` 修改 ALU、ctrlUnit、ctrlAlu、decInstr、instrName、instrType，差異摘要在 [`../src/cp5/functions.php.diff`](../src/cp5/functions.php.diff)，完整修改檔位於 `../src/cp5/WebRISC-V/www/src/functions.php`。交付使用含 `COPY www/ /var/www/html/` 的 [`../src/cp5/WebRISC-V/Dockerfile`](../src/cp5/WebRISC-V/Dockerfile) 與 tar 映像；上游的 bind-mount `docker-compose.yml` 不列為交付方式。

Docker tar 交付檔為 `webrisc-v-app.tar`（165 MB；SHA-256 `faae00e82aafd5c7ec470d8f59f5fe7c7d779c1e632bef53fa5f46d661ded747`），另行附檔，不放入 Git repository。

## 4. 遭遇的問題與解法

Ripes linker relaxation 曾可能把 `la` 對輸出區的位址載入轉成依賴未初始化 `gp` 的相對載入；因此量測 ELF 使用 `-Wl,--no-relax`，並以反組譯確認指標載入為 PC-relative `auipc/addi`。WebRISC-V 的執行上限為 2000 cycles，故 baseline 與加速版都把四組遮罩常數放在迴圈外初始化，避免 baseline 超限，同時維持兩版只在計算區不同。Web 程式自然以 `nop` 結束，不用 `ecall`。BITREV 的欄位碼曾與舊 CP3-B 文件不同；已依教師現行分配表 `funct7=0000001, funct3=001` 同步 CP3-B 圖、文件與組譯測試。分支 hazard／stall 成因留至 CP6，不在本次推論。

## 5. 白話說明

兩份程式處理相同的 64 個 32-bit 數字。一般版要用多次遮罩、移位和組合，把每個數字的位元順序反過來；加速版則用一條 BITREV 指令完成同一件事。我們比較完成所需的 cycles、退休指令數，以及由兩者計算出的 CPI 和 IPC；不拿不同模擬器的 clock rate 相比。

## 6. AI 使用說明

依本次 CP5 規格，AI 使用揭露表置於報告開頭。表格逐項記錄日期、工具、用途、提問摘要、採用內容與具體驗證；Ripes CLI、WebRISC-V HTTP 測試、GNU as／objdump 結果均列為驗證依據。
