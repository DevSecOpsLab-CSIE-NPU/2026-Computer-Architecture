# CP5：客製化指令 `ROTL` 的 cycles 與 CPI 比較

- **學號 / 姓名**：1114405019 洪翊滕（共同協作與審查：1114405055 解昱齊）
- **自訂指令**：`ROTL`（`15_ROTL`，32-bit 循環左移）
- **對應檢查點**：CP5（Pipeline 基礎，W13；hazard 與 forwarding 細部機制分析留待 CP6）

---

## AI 使用揭露

| 日期 | 工具 | 用途 | 提問內容摘要 | 採用的部分與你如何驗證 |
|---|---|---|---|---|
| 2026-12-13 | Antigravity (Gemini) | 盤點 CP5 規範與他組 PR 結構 | 查詢課程 repo 的 `ASSIGNMENT.md`、`CALIBRATION.md`、編碼表與既有 CP5 PR 交付項目 | 採用作業檢核清單與上游 `custom0_encoding_plan.csv` 權威編碼（`ROTL` `funct3=101`）。以 `gh api` 直接核對 `top2_4_demo/ripes/ASSIGNMENT.md`、`README.md` 與 `before-mid-term/custom0_encoding_plan.csv` 原文，並執行 `make test` 與 `make encode` 確認 22 項單元測試全數通過且 `rotl a0, a1, a2` 機器碼為 `0x00C5D50B`。 |
| 2026-12-13 | Antigravity (Gemini) | 產生個人測資腳本與 Ripes / WebRISC-V 測試組語 | 依 `gen_input.py 1114405019` 產生 64 筆個人輸入，設計 Ripes 與 WebRISC-V 共用迴圈主體的 ROTL baseline 與 custom 組語 | 採用 [`gen_cp5_rotl.py`](../cp5/gen_cp5_rotl.py) 與 `rotl_branch` 無零移位錯誤的 RV32I baseline。驗證方式：程式內建 `assert` 核對 `in_buf_1114405019.h` 與官方 `top2_4_demo/ripes/gen_input.py 1114405019` 位元完全一致；以 `riscv64-elf-gcc` 編譯並 `objdump -d` 逐條確認指令序列；在 Ripes (`https://ripes.dk/`) 實測執行至 `exit code 0`，於 Memory 檢視逐筆核對 `out_buf[0..7]`（`0x10000100–0x1000011C`）與 `out_buf[63]`（`0x100001FC`）皆與 `expected_1114405019.txt` 相符。 |
| 2026-12-13 | Antigravity (Gemini) | 實作 WebRISC-V `functions.php` 與 `Dockerfile` | 固定上游 `Mariotti94/WebRISC-V` 於 `ea0d51f`，在 `www/src/functions.php` 六處加入 `rotl`，撰寫含 `gmp` 與 `COPY www/` 的 `Dockerfile` | 採用六個函式修改與 `Dockerfile`。驗證方式：以 `diff -r` 確認修改前與 `top2_4_demo/webriscv/www/src` 無差異；在容器內執行 `php -l /var/www/html/src/functions.php` 無語法錯誤；以 PHP CLI 測試 `decInstr("rotl a0, a1, a2", 32) == 0x00C5D50B`、`encInstr()` 反組譯、`ctrlUnit()` / `ctrlAlu()` 回傳值，以及 9 組邊界向量（含 `n=0`、`n=32`、`n=33`、負數移位量）全數通過；於本機 `http://localhost/` 實際跑完 64 筆並逐筆驗證 64/64 `out_buf` 一致，亦以 `calib_webriscv.txt` 確認 `56 cycles / 33 retired` 未影響原版時序，最後以 `docker load -i webrisc-v-app.tar` 驗證匯出映像檔可正常載入。 |
| 2026-12-13 | Antigravity (Gemini) | 數據整理、週期拆解與報告撰寫 | 整理 Ripes 與 WebRISC-V 實測數值、拆解前 10 週期與非退休週期來源，並對照兩模擬器分支週期差距 | 採用報告架構與公式拆解。驗證方式：逐項對照 12 張實測截圖（Ripes 4 張、WebRISC-V 8 張）之 `Cycles`、`Instrs. retired`、`EXECUTION COMPLETED IN N CLOCK CYCLES`、流水線表前 10 週期及最後一列 `W` 欄位編號（`1023` 與 `647`），確認文字敘述與截圖數字完全吻合。 |

---

## 1. 自訂指令規格、編碼對齊與計數規則

### 1.1 `ROTL` 指令語意與編碼對齊
- **語意**：`rotl rd, rs1, rs2` 計算 32-bit 無號循環左移，移位量取 `rs2` 低 5 位元 `n = rs2 & 31`：
  $$\text{rd} = \begin{cases} \text{rs1}, & n = 0 \\ (\text{rs1} \ll n) \mid (\text{rs1} \gg_u (32 - n)), & 1 \le n \le 31 \end{cases}$$
- **編碼對齊說明**：CP3 初期 [`spec/rotl_isa.h`](../spec/rotl_isa.h) 原採 `funct3 = 000`（`0x00C5850B`）。課程上游在 PR #46 更新的 `before-mid-term/custom0_encoding_plan.csv` 與根目錄 `README.md` 權威編碼表中，已將 `ROTL` 統一配置為 **`funct3 = 101`**。本次 CP5 已將 `spec/rotl_isa.h` 與 WebRISC-V 實作同步對齊上游權威編碼，並通過全部 22 項既有測試：

| 格式 | `funct7` `[31:25]` | `rs2` `[24:20]` | `rs1` `[19:15]` | `funct3` `[14:12]` | `rd` `[11:7]` | `opcode` `[6:0]` | ALU 控制碼（WebRISC-V） | 範例機器碼（`rotl a0, a1, a2`） |
|---|---|---|---|---|---|---|---|---|
| R-type | `0000000` (`0x00`) | `rs2` | `rs1` | `101` (`0x5`) | `rd` | `0001011` (`0x0B`) | `01100` | `0x00C5D50B` |

### 1.2 實驗程式主體與計數規則
本實驗沿用課程 `top2_4_demo/ripes/gen_input.py 1114405019` 產生的 **64 筆 32-bit 個人輸入陣列** `in_buf[0..63]`，對每個索引 $i \in [0, 63]$ 計算：
$$\text{out\_buf}[i] = \text{rotl32}(\text{in\_buf}[i],\ i)$$
以迴圈索引 $i$ 作為 `rs2`，可一次驗證三類關鍵情境：
1. $n = 0$ 邊界（$i = 0$ 與 $i = 32$）；
2. 所有非零移位量 $n \in [1, 31]$（各測兩次）；
3. `rs2 >= 32` 的低 5 位元遮罩行為（$i = 32..63$）。

同時，由於 `WebRISC-V` 原版 `www/src/functions.php` 的 `SRL` 在 `$dato2 == 0` 時 `substr($s, 0, -0)` 會回傳空字串（導致結果為 0），且負數移位量會觸發 `str_repeat` 錯誤，因此 RV32I baseline 採用我們於 CP2 實作的 **版本 A（`rotl_branch`）**：先以 `andi t1, s2, 31` 遮罩，若 `t1 == 0` 則跳過移位，保證 `sll` / `srl` 移位量恆落在 `[1, 31]`，使 Ripes 與 WebRISC-V 執行**完全相同的 64 筆迴圈主體**且全數落在 WebRISC-V 2000-cycle 上限內（無須裁切資料筆數或修改 `maxCycle`）。

- **RV32I Baseline 迴圈核心**（7 條計算指令 + 6 條迴圈/存取指令）：
  ```asm
  loop:
      lw   t0, 0(s0)
      andi t1, s2, 31
      beq  t1, x0, skip_rot
      addi t2, x0, 32
      sub  t2, t2, t1
      sll  t3, t0, t1
      srl  t4, t0, t2
      or   t0, t3, t4
  skip_rot:
      sw   t0, 0(s1)
      addi s0, s0, 4
      addi s1, s1, 4
      addi s2, s2, 1
      bne  s2, s3, loop
  ```
- **Custom `ROTL` 迴圈核心**（僅將上述 7 條計算指令替換為 1 條 `rotl t0, t0, s2`，其餘完全不變）：
  ```asm
  loop:
      lw   t0, 0(s0)
      rotl t0, t0, s2
      sw   t0, 0(s1)
      addi s0, s0, 4
      addi s1, s1, 4
      addi s2, s2, 1
      bne  s2, s3, loop
  ```

計數規則：
- **Ripes**：讀取 `ecall`（`a7 = 93, a0 = 0`）正常結束時介面顯示的 `Cycles`、`Instrs. retired`、`CPI`、`IPC`。
- **WebRISC-V**：不使用 `ecall`，讓程式自然執行至流水線排空；讀取左側 `EXECUTION COMPLETED IN N CLOCK CYCLES` 並與 `EXECUTION TABLE` 最後一條指令之 `W` 欄編號核對，`instrs.retired` 以到達 `W` 階段的動態指令總數計數。
- $\text{CPI} = \text{cycles} / \text{instrs.retired}$，$\text{IPC} = \text{instrs.retired} / \text{cycles}$；不比較 clock rate。

---

## 2. 個人輸入資料（`1114405019`）與輸出正確性驗證

- 個人輸入檔：[`in_buf_1114405019.h`](../cp5/in_buf_1114405019.h)（與 `python3 top2_4_demo/ripes/gen_input.py 1114405019` 位元完全一致）
- ROTL 預期輸出檔：[`expected_1114405019.txt`](../cp5/expected_1114405019.txt)（另保留原始 `TOP2_4` 輸出檔 [`expected_top2_4_1114405019.txt`](../cp5/expected_top2_4_1114405019.txt) 供對照）
- 測試程式：[`baseline_ripes_web_1114405019.s`](../cp5/baseline_ripes_web_1114405019.s)、[`baseline_ripes_1114405019.S`](../cp5/baseline_ripes_1114405019.S)、[`baseline_webriscv_1114405019.txt`](../cp5/baseline_webriscv_1114405019.txt)、[`custom_webriscv_1114405019.txt`](../cp5/custom_webriscv_1114405019.txt)

下表列出 `out_buf[0..7]` 與 `out_buf[63]` 的抽查對照（WebRISC-V Data Memory 同時顯示 32-bit 有號十進位與 4 個位元組二進位）；此外我們已透過腳本逐筆比對全部 64 個位址，Ripes、WebRISC-V baseline 與 WebRISC-V custom `ROTL` 皆達 **64/64 完全一致**：

| index | `in_buf[i]` (Hex) | `n = i & 31` | 預期 `out_buf[i]` (Hex) | 預期 32-bit Signed Dec | Ripes (`0x10000100+4i`) | WebRISC-V Baseline (`1280+4i`) | WebRISC-V Custom `ROTL` (`1280+4i`) | 結果 |
|---:|---|---:|---|---:|---|---|---|:-:|
| 0 | `0x5B4AA6D3` | 0 | `0x5B4AA6D3` | `1531619027` | `0x5b4aa6d3` | `1531619027` | `1531619027` | PASS |
| 1 | `0xD8FCCEEE` | 1 | `0xB1F99DDD` | `-1309041187` | `0xb1f99ddd` | `-1309041187` | `-1309041187` | PASS |
| 2 | `0xDC6FFE35` | 2 | `0x71BFF8D7` | `1908406487` | `0x71bff8d7` | `1908406487` | `1908406487` | PASS |
| 3 | `0x79FB7C24` | 3 | `0xCFDBE123` | `-807673565` | `0xcfdbe123` | `-807673565` | `-807673565` | PASS |
| 4 | `0xB8E6DDEC` | 4 | `0x8E6DDECB` | `-1905402165` | `0x8e6ddecb` | `-1905402165` | `-1905402165` | PASS |
| 5 | `0xA6B93E3E` | 5 | `0xD727C7D4` | `-685258796` | `0xd727c7d4` | `-685258796` | `-685258796` | PASS |
| 6 | `0x7E0B5456` | 6 | `0x82D5159F` | `-2099964513` | `0x82d5159f` | `-2099964513` | `-2099964513` | PASS |
| 7 | `0x12AC08C3` | 7 | `0x56046189` | `1443127689` | `0x56046189` | `1443127689` | `1443127689` | PASS |
| 63 | `0x45C619D7` | 31 | `0xA2E30CEB` | `-1562178325` | `0xa2e30ceb` | `-1562178325`（亦見 `t0`） | `-1562178325`（亦見 `t0`） | PASS |

---

## 3. 第 1 段：Ripes RV32I Baseline 量測

### 3.1 Ripes 處理器設定
- **模擬平台**：官方 Ripes Web（`https://ripes.dk/`）
- **處理器模型**：`5-stage processor`（5-stage in-order processor with hazard detection/elimination and forwarding）
- **ISA**：`RV32I`（`M`、`C` 擴充皆關閉）
- **分支處理**：分支於 EX 階段判定，若發生跳轉（taken）則沖刷 IF/ID 與 ID/EX 中已預取的 2 條指令（2-cycle penalty）；不跳轉（not-taken）不產生 stall。
- **結束方式**：`addi a7, x0, 93; addi a0, x0, 0; ecall`（正常結束 `Program exited with code: 0`）。

![Ripes 5-stage RV32I 處理器設定](../cp5/figures/ripes_baseline_settings.png)

### 3.2 Ripes 實測數據與記憶體輸出截圖
- **Cycles**：`967`
- **Instrs. retired**：`831`（6 條初始化：`la` 各展開為 `auipc + addi` 共 4 條 + 2 條 `addi`；64 輪迴圈共 `2 × 8 + 62 × 13 = 822` 條；3 條退出指令：`addi a7`、`addi a0`、`ecall`；合計 `6 + 822 + 3 = 831` 條，與介面完全一致）
- **CPI**：`967 / 831 = 1.163658`（介面四捨五入顯示 `1.16`）
- **IPC**：`831 / 967 = 0.859359`（介面顯示 `0.859`）

![Ripes RV32I Baseline 執行統計（Cycles=967, Instrs. retired=831, CPI=1.16, IPC=0.859）](../cp5/figures/ripes_baseline_results.png)

![Ripes Memory View：out_buf[0..7]（0x10000100–0x1000011C）](../cp5/figures/ripes_baseline_out_buf_0_7.png)

![Ripes Memory View：out_buf[63]（0x100001FC）](../cp5/figures/ripes_baseline_out_buf_63.png)

---

## 4. 第 2 段：WebRISC-V Baseline 與 Custom `ROTL` 量測

### 4.1 WebRISC-V 建置與修改摘要
1. 自 `https://github.com/Mariotti94/WebRISC-V.git` 取得 commit `ea0d51f9142775d56925bd46160734771f7aadc9` 並建立個人分支 `my-custom-isa`，以 `diff -r` 核對與課程 `top2_4_demo/webriscv/www/src/` 無任何差異。
2. 僅修改 `www/src/functions.php` 六處函式（完整 diff 見附錄與 [`functions.php.diff`](../cp5/functions.php.diff)）：
   - `ALU()`：新增控制碼 `"01100"` 實作 32-bit 循環左移（以 `GMPToBin(..., 32, 0)` 取低 5 位元 `n = rs2[4:0]`，妥善處理 `n = 0` 與負數 `rs2`）。
   - `ctrlUnit()`：新增 `case hexdec('0B')`（R-type：`ex="100000"`, `mem="00000"`, `wb="10"`）。
   - `ctrlAlu()`：當 `op == 0x0B`、`funct3 == 5`、`funct7 == 0` 時輸出 ALU 控制碼 `"01100"`。
   - `decInstr()`：新增 `case 'rotl'` 呼叫 `decTypeR()` 產生 32-bit 機器碼。
   - `instrName()`：反組譯 `op == 0x0B, funct3 == 5, funct7 == 0` 為 `'rotl'`。
   - `instrType()`：將 `hexdec('0B')` 加入 `'R'` 型別判斷。
3. 透過 [`Dockerfile`](../cp5/Dockerfile) 建置 `webrisc-v-app:latest` 並匯出本機 `webrisc-v-app.tar`（SHA-256：`68063d18ddbd3822b23a8e1e5d2eddaeefc2d5fac328a93e2caadb12828a52ae`，已以 `docker load -i webrisc-v-app.tar` 驗證可載入；依課程規定映像檔不納入 Git repo）。
4. 模擬器設定：32-bit `RV32IM`（Registers 欄位顯示 `Binary Value (32 bit)`；程式僅使用 RV32I + 自訂 `rotl`）、`Forwarding: Activated`、`Branch Hazard Handling: Flush Instruction`，無 `ecall` 自然結束。
   - （備註：WebRISC-V 1.8.6 網頁上方下拉選單在部分頁面切換後視覺上會顯示預設文字 `RV64IM`，但實際 session 狀態可由左側暫存器表標頭 `Binary Value (32 bit)` 確認為 32-bit 模式。）

### 4.2 完整數值對照表

| 模擬器 / 版本 | 測資筆數 | Cycles | `instrs.retired` | `Cycles − retired` | CPI | IPC | 最後 `W` 欄 | 輸出核對 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ripes 5-stage RV32I Baseline（含 `la` 與 `ecall`） | 64 | **967** | **831** | 136 | 1.163658（顯示 1.16） | 0.859359（顯示 0.859） | — | 64/64 |
| WebRISC-V Baseline（RV32I，自然結束） | 64 | **1023** | **826** | 197 | **1.238499** | **0.807429** | **1023**（`bne s2, s3, -96`） | 64/64 |
| WebRISC-V Custom `ROTL`（自然結束） | 64 | **647** | **452** | 195 | **1.431416** | **0.698609** | **647**（`bne s2, s3, -48`） | 64/64 |
| 校準程式 `calib`（WebRISC-V vs Ripes body-only） | 10 輪 | **56** vs **55** | **33** vs **33** | 23 vs 22 | 1.697 vs 1.667 | 0.589 vs 0.600 | 56 vs 55 | `a0=10, a2=15` |

- **WebRISC-V 內比較（相同 64 筆主體）**：
  - 總週期：`1023 → 647`，減少 **376 cycles（`-36.75%`）**，加速比 **`1023 / 647 = 1.5811×`**。
  - 動態退休指令數：`826 → 452`，減少 **374 條（`-45.28%`）**。
  - 兩版 `EXECUTION COMPLETED IN N CLOCK CYCLES`（`1023`、`647`）皆與 `EXECUTION TABLE` 最後一條 `bne` 的 `W` 欄編號完全一致。
- **跨模擬器對照提醒**：Ripes 的 `831` 條包含 `la` 展開（+2 條）與 `ecall` 結束序列（+3 條），不能直接與 WebRISC-V 的 `826` 條相減比較；扣除起訖界線後的純 64 輪主體（826 條指令）與分支 1-cycle 差異詳見第 5.3 節。

### 4.3 WebRISC-V Baseline 截圖（1023 cycles）

![WebRISC-V Baseline 前 10 週期流水線表](../cp5/figures/webriscv_baseline_first10.png)

![WebRISC-V Baseline 最後指令 W 欄（Cycle 1023）](../cp5/figures/webriscv_baseline_last_w.png)

![WebRISC-V Baseline 完成週期與暫存器畫面](../cp5/figures/webriscv_baseline_completion.png)

![WebRISC-V Baseline Data Memory（out_buf 起始位址 1280）](../cp5/figures/webriscv_baseline_out_buf.png)

### 4.4 WebRISC-V Custom `ROTL` 截圖（647 cycles）

![WebRISC-V Custom ROTL 前 10 週期流水線表](../cp5/figures/webriscv_custom_first10.png)

![WebRISC-V Custom ROTL 最後指令 W 欄（Cycle 647）](../cp5/figures/webriscv_custom_last_w.png)

![WebRISC-V Custom ROTL 完成週期與暫存器畫面](../cp5/figures/webriscv_custom_completion.png)

![WebRISC-V Custom ROTL Data Memory（out_buf 起始位址 1280）](../cp5/figures/webriscv_custom_out_buf.png)

---

## 5. 逐週期對照與差異分析

### 5.1 前 10 個週期逐週期對照（WebRISC-V）

兩版在第 1–5 週期的 4 條初始化指令（`addi s0/s1/s2/s3`）與第 5 週期取入第一條 `lw t0, 0(s0)` 完全相同；差異從第 6 週期開始出現：

| Cycle | WebRISC-V Baseline 關鍵事件 | WebRISC-V Custom `ROTL` 關鍵事件 |
|---:|---|---|
| 1–5 | 依序取入 4 條 `addi` 與第 1 輪 `lw t0, 0(s0)`；Cycle 5 第一條 `addi s0, x0, 1024` 到達 `W` | 與 Baseline 完全相同 |
| 6 | `F`: `andi t1, s2, 31`；`D`: `lw t0, 0(s0)`（兩者無資料相依，無 load-use stall） | `F`: **`rotl t0, t0, s2`**；`D`: `lw t0, 0(s0)` |
| 7 | `F`: `beq t1, x0, 48`；`D`: `andi t1, s2, 31` | **`rotl t0, t0, s2` 出現 1 週期 `-` stall**（因緊接在 `lw t0, 0(s0)` 後立即讀取 `t0`） |
| 8 | **`beq t1, x0, 48` 出現 1 週期 `-` stall**（因讀取剛由 `andi` 寫入的 `t1`，暫停取入下一條指令） | `rotl` 進入 `D`；`F`: `sw t0, 0(s1)` |
| 9 | `beq` 進入 `D`；`F`: 預取 `addi t2, x0, 32`（第 0 輪 `n=0` 分支成立，下一週期遭 flush） | `rotl` 進入 `X` 完成循環左移；`D`: `sw`；`F`: `addi s0, s0, 4` |
| 10 | `beq` 在 `X` 成立跳轉至 `skip_rot`，沖刷僅 1 條預取指令 `addi t2`，`F`: `sw t0, 0(s1)`（合計 **stall 1 + flush 1 = 2 週期**，非 3 週期） | `rotl` 進入 `M`；`sw` 進入 `X`；`D`: `addi s0`；`F`: `addi s1, s1, 4` |

可見在第 10 週期結束時，Baseline 才剛把 `sw t0, 0(s1)` 送進 `F`（`beq` 於 Cycle 7 取入、`sw` 於 Cycle 10 取入，中間隔 2 個額外週期 = Cycle 8 的 RAW stall 1 週期 + Cycle 9 預取 `addi t2` 於 Cycle 10 被沖刷 1 週期；與課程 `CALIBRATION.md` 所記 `WebRISC-V 跳轉代價 = stall 1 + flush 1 = 2` 完全一致）。而 Custom `ROTL` 的 `sw` 已推進到 `X`、連兩個指標遞增 `addi s0` 與 `addi s1` 也都進入流水線；從第 1 輪（`n=1..31`）起，Baseline 還需額外執行 `addi 32 / sub / sll / srl / or` 共 5 條指令，差距迅速拉大。

### 5.2 CPI 變化來源拆解（為何 CPI 上升但總週期大降 36.75%）
在單發射 5 級流水線中，每個週期最多退休 1 條指令，因此：
$$\text{Cycles} = \text{instrs.retired} + (\text{Cycles} - \text{instrs.retired}), \quad \text{CPI} = 1 + \frac{\text{Cycles} - \text{instrs.retired}}{\text{instrs.retired}}$$

將 WebRISC-V 兩版的「非退休週期（`Cycles − instrs.retired`）」精確拆解：
- **Baseline（`1023 = 826 + 197`）**：
  - 流水線初始填滿（Pipeline Fill）：`4` cycles
  - `beq t1, x0, skip_rot` 成立（$i = 0, 32$ 共 2 次，每次 `stall 1 + flush 1 = 2` 週期代價）：`2 × 2 = 4` cycles
  - `beq t1, x0, skip_rot` 不成立但緊接 `andi t1, s2, 31`（62 次，WebRISC-V 每次 stall 1 週期）：`62 × 1 = 62` cycles
  - 迴圈尾端 `bne s2, s3, loop` 成立（63 次，每次 `stall 1 + flush 1 = 2` 週期代價）：`63 × 2 = 126` cycles
  - 最後一次 `bne s2, s3, loop` 不成立但緊接 `addi s2, s2, 1`（1 次，WebRISC-V stall 1 週期）：`1` cycle
  - 合計：`4 + 4 + 62 + 126 + 1 = 197` 非退休週期（`CPI = 1 + 197/826 = 1.2385`）。
- **Custom `ROTL`（`647 = 452 + 195`）**：
  - 流水線初始填滿：`4` cycles
  - 每輪 `lw t0, 0(s0)` → `rotl t0, t0, s2` 之 1 週期停頓（64 輪）：`64 × 1 = 64` cycles
  - 迴圈尾端 `bne s2, s3, loop` 成立（63 次，每次 `stall 1 + flush 1 = 2` 週期代價）：`63 × 2 = 126` cycles
  - 最後一次 `bne` 不成立（1 次）：`1` cycle
  - 合計：`4 + 64 + 126 + 1 = 195` 非退休週期（`CPI = 1 + 195/452 = 1.4314`）。

**現象歸納**：加入 `rotl` 後，總週期減少量可精確分解為 **`376 = 374（減少的動態指令數） + 2（減少的非退休週期）`**。雖然非退休週期幾乎持平（`197 → 195`，因省下 66 個 `beq` 相關週期，但 `lw` 後緊接 `rotl` 帶來 64 個 load-use 停頓週期），導致在分母 `instrs.retired` 大減 45.28% 後 **CPI 反而從 1.2385 升至 1.4314**；但依處理器效能公式 $\text{Cycles} = \text{IC} \times \text{CPI}$，指令數縮減幅度遠大於 CPI 增幅，因此整體執行時間仍大幅縮短 **36.75%（1.58× 加速）**。（若於 CP6 進一步將 `addi s0, s0, 4` 排程至 `lw` 與 `rotl` 之間，還可再消除這 64 個 load-use 週期。）

### 5.3 Ripes 與 WebRISC-V 數值差異（含 1 週期分支差距）
1. **官方校準基準（`calib`）驗證**：在我們自行建置的 WebRISC-V 容器中執行 `top2_4_demo/ripes/calib_webriscv.txt`，測得 **`56 cycles / 33 retired`**，與課程 `CALIBRATION.md` 紀錄的 Ripes body-only **`55 cycles / 33 retired`** 精確相差 **1 週期**。該 1 週期差距出現在最後一次不跳轉且讀取前一條 ALU 指令結果的 `bne`（WebRISC-V 會插入 1 週期 `-`，Ripes 則為 0 週期）。
2. **本次 64 筆 ROTL Baseline 的跨模擬器差距**：
   - Ripes 測得 `967 cycles / 831 retired`；WebRISC-V 測得 `1023 cycles / 826 retired`，兩者相差 **`+56` cycles**（WebRISC-V 較高）。
   - 精確來源拆解：
     - **程式起訖界線差異（Ripes 多 7 cycles）**：Ripes 網頁版組語以 `la` 載入 `.data` 位址（比 WebRISC-V 的單條 `addi` 多 `2` 條指令）並包含 3 條 `ecall` 結束序列（多 `3` 條指令與 `2` 週期結束排空），故 Ripes 扣除起訖界線後的純 64 輪主體週期為 `967 − 7 = 960` cycles（`826 + 4 + 4 + 126 = 960`）。
     - **模擬器分支模型差異（WebRISC-V 多 63 cycles）**：上述「不跳轉 RAW 分支差 1 週期」的現象，在 64 筆迴圈中累計觸發了 **63 次**（62 次不跳轉的 `andi t1, s2, 31 → beq t1, x0, skip_rot`，加上最後 1 次不跳轉的 `addi s2, s2, 1 → bne s2, s3, loop`），使 WebRISC-V 成為 `960 + 63 = 1023` cycles；與 Ripes 總數相減恰好為 `1023 − 967 = +56` cycles。
3. **是否影響比較結論**：**不影響**。即使在與 Ripes 相同、不跳轉分支不 stall 的模型下，Baseline 純主體為 `960` cycles，而 Custom `ROTL` 僅少了最後 1 次不跳轉 `bne` 的 1 週期（`647 − 1 = 646` cycles），加速比仍高達 `960 / 646 = 1.486×`（減少 32.7% cycles），客製化 `ROTL` 的加速效益依然非常顯著。

---

## 6. 附錄：`functions.php` Git Diff 與 `Dockerfile`

### 6.1 `www/src/functions.php` 修改差異（相對上游 `ea0d51f`）
完整檔案見 [`cp5/functions.php.diff`](../cp5/functions.php.diff)：

```diff
diff --git a/www/src/functions.php b/www/src/functions.php
index baa2df0..0de9b0a 100644
--- a/www/src/functions.php
+++ b/www/src/functions.php
@@ -236,6 +236,19 @@ function ALU($controllo,$dato1,$dato2)
       $risultato=$HI_val;
       break;
 
+    case "01100": //ROTL (32-bit rotate left, n = rs2 & 31)
+      $val_bin=GMPToBin($dato1,32,0);
+      $sh_bin=GMPToBin($dato2,32,0);
+      $n=intval(BinToGMP(substr($sh_bin,27,5),1));
+      if ($n>0) {
+        $rot_bin=substr($val_bin,$n).substr($val_bin,0,$n);
+      }
+      else {
+        $rot_bin=$val_bin;
+      }
+      $risultato=BinToGMP($rot_bin,0);
+      break;
+
     case "01101": //SLL
       $risultato=GMPToBin($dato1,$_SESSION['XLEN'],0);
       $risultato=substr($risultato,$dato2).str_repeat('0',$dato2);
@@ -506,6 +519,11 @@ function ctrlUnit($instruction)
       $mem="00000";
       $wb="10";
       break;
+    case hexdec('0B'): //custom-0 (ROTL)
+      $ex="100000";
+      $mem="00000";
+      $wb="10";
+      break;
 
     //type I
     case hexdec(13):
@@ -709,6 +727,16 @@ function ctrlAlu($ctrl,$funct7,$funct3,$op)
             break;
         }
       }
+      else if ($op==hexdec('0B'))
+      {
+        switch($funct3)
+        {
+          case hexdec(5):
+            if ($funct7==hexdec(0)) //rotl
+              $function_ret="01100";
+            break;
+        }
+      }
       else if ($op==hexdec('3B'))
       {
         switch($funct3)
@@ -839,6 +867,14 @@ function decInstr($istr,$XLEN)
       decTypeR($a,$rd,$rs1,$rs2);
       break;
 
+    case 'rotl':
+      $tipo='R';
+      $op=hexdec('0B');
+      $funct3=hexdec(5);
+      $funct7=hexdec(0);
+      decTypeR($a,$rd,$rs1,$rs2);
+      break;
+
     case 'addw':
       if ($XLEN==64) {
         $tipo='R';
@@ -2477,6 +2513,20 @@ function instrName($op,$funct3,$funct7,$rs2)
         break;
     }
   }
+  else if ($op==hexdec('0B'))
+  {
+    switch ($funct3)
+    {
+      case hexdec(5):
+        if ($funct7==hexdec(0))
+          $function_ret='rotl';
+        break;
+
+      default:
+        $function_ret='';
+        break;
+    }
+  }
   else if ($op==hexdec('3B'))
   {
     switch ($funct3)
@@ -2704,7 +2754,7 @@ function instrType($op)
   $op=intval($op);
   $type='';
 
-  if (($op==hexdec(33))||($op==hexdec('3B')))
+  if (($op==hexdec(33))||($op==hexdec('3B'))||($op==hexdec('0B')))
   {
     $type='R';
   }
```

### 6.2 `Dockerfile`
完整檔案見 [`cp5/Dockerfile`](../cp5/Dockerfile)：

```dockerfile
FROM php:8.0-apache

RUN apt-get update && \
    apt-get -y install libgmp-dev && \
    docker-php-ext-install gmp

COPY www/ /var/www/html/
```
