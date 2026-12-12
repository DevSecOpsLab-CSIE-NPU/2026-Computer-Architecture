# CP5：CLZ cycles 與 CPI 比較

## 1. AI 使用揭露

| 日期 | 工具 | 用途 | 提問內容摘要 | 採用的部分與你如何驗證 |
|---|---|---|---|---|
| 2026-12-13 | Copilot SDK in VS Code | 協助完成 CP5 測資、CLZ 自訂指令、量測與報告 | 依作業規格延續 CP1–CP4，量測 Ripes baseline 並比較 WebRISC-V baseline/custom CLZ | 採用測資、指令實作與 CPI 分析；以 generator 單元測試 3 項、PHP 語法檢查及 5 個 CLZ 邊界值測試，並逐筆比對 Ripes 64 筆、WebRISC-V 兩版各 32 筆輸出與 expected 驗證 |

## 2. 設計與一致性

本次沿用 CP1–CP4 的自訂 CLZ 指令，不採用課程的 TOP2_4 示範指令。CLZ 語意為
`rd = CLZ(rs1)`，零輸入回傳 32。指令採 CP3 編碼：custom-0 opcode `0x0B`、
`funct3=101`、`funct7=0`、`rs2=x0`；`clz a0, a1` 機器碼為 `0x0005D50B`。

> CP4 草稿把 `funct3` 寫成 `000`，與 CP3 規格、編碼範例不符。本次實作以
> CP3 的 `funct3=101` 為準；CP4 文件需同步更正。

baseline 沿用 CP2 的 16/8/4/2/1 位元分段 CLZ 演算法，零輸入回傳 32。此軟體
演算法含資料相依分支，因此不同輸入可能有不同的動態指令數與 cycles；本報告
固定使用相同個人資料集，不把「cycle 數不受輸入影響」套用到 CLZ baseline。
加速版只將 CLZ 計算區塊替換成一條 `clz`；資料、迴圈、load/store 與結束方式不變。

## 3. 個人輸入與正確性

- 學號：1114405054
- 輸入生成：`python gen_input.py 1114405054`
- 輸入檔：`cp5/in_buf_1114405054.h`
- 預期輸出：`cp5/expected_1114405054.txt`
- WebRISC-V 程式：`cp5/baseline_webriscv_1114405054.txt`、
  `cp5/accelerated_webriscv_1114405054.txt`
- Ripes assembly：`cp5/baseline_ripes_1114405054.s`
- 產生 64 個 32-bit 個人輸入值及 64 筆 expected。Ripes 使用全部 64 筆，以符合
  `out_buf[63]` 截圖要求；WebRISC-V 受 2000-cycle 上限限制，兩版程式使用相同資料
  的前 32 筆。兩邊皆逐筆核對各自執行的全部輸出。

| index | 輸入 | expected | Ripes (64) | Web baseline (32) | custom (32) | 結果 |
|---:|---:|---:|---:|---:|---:|---|
| 0 | `0x612019F0` | 1 | 1 | 1 | 1 | 通過 |
| 1 | `0x5F9F6BA6` | 1 | 1 | 1 | 1 | 通過 |
| 2 | `0xFE911EAC` | 0 | 0 | 0 | 0 | 通過 |
| 3 | `0xA43D91F4` | 0 | 0 | 0 | 0 | 通過 |
| 4 | `0xC345CC12` | 0 | 0 | 0 | 0 | 通過 |
| 5 | `0x1F037141` | 3 | 3 | 3 | 3 | 通過 |
| 6 | `0x1AA3F04C` | 3 | 3 | 3 | 3 | 通過 |
| 7 | `0xA23664E9` | 0 | 0 | 0 | 0 | 通過 |
| 63 | `0xE269298B` | 0 | 0 | — | — | Ripes 通過 |

表中 0–7 與 63 是截圖可見的抽查列；此外，兩個 WebRISC-V 版本各自實際執行後，
將 data-memory 的 `out_buf` 地址 1152–1276 依序讀出，32 個值逐筆比對 expected
前 32 筆，均相符；Ripes 也將 64 個輸出逐筆比對完整 expected，無 mismatch。
Ripes `out_buf[0..7]` 為 `1, 1, 0, 0, 0, 3, 3, 0`，`out_buf[63]` 為 `0`。
WebRISC-V 前 10 週期流水線證據：
[baseline](../cp5/baseline_first_10_cycles.png)、
[custom CLZ](../cp5/custom_first_10_cycles.png)。
Ripes 的結果、`out_buf[0..7]`、`out_buf[63]` 與前 10 週期證據：
[cycles / retired](../cp5/ripes_baseline_results.png)、
[輸出記憶體 0–7](../cp5/ripes_baseline_out_buf.png)、
[輸出記憶體 63](../cp5/ripes_baseline_out_buf_63.png)、
[pipeline table](../cp5/ripes_baseline_first_10_cycles.png)、
[處理器設定](../cp5/ripes_baseline_settings.png)。
WebRISC-V 完成週期與輸出證據：
[baseline 完成](../cp5/webriscv_baseline_completion.png)、
[baseline 輸出](../cp5/webriscv_baseline_out_buf.png)、
[baseline 最後指令 W-stage](../cp5/webriscv_baseline_last_w.png)、
[custom 完成](../cp5/webriscv_custom_completion.png)、
[custom 輸出](../cp5/webriscv_custom_out_buf.png)、
[custom 前 10 週期](../cp5/custom_first_10_cycles.png)、
[custom 最後指令 W-stage](../cp5/webriscv_custom_last_w.png)。

## 4. Ripes：RV32I baseline

- ISA：RV32I（Ripes 中 M、C extensions 均關閉）
- Pipeline：5-stage processor
- Forwarding：啟用；選用的 5-stage model 說明含 hazard detection/elimination 與 forwarding
- Branch handling：控制相依以 pipeline flush 處理；前 10 週期表可見分支後的停頓
- 結束：`ecall`（`a7=93`）
- 執行方式：在 Ripes 網頁版編輯器執行
  [`baseline_ripes_1114405054.s`](../cp5/baseline_ripes_1114405054.s)；
  使用 64 筆個人資料與 CP2 baseline CLZ 計算區塊，結束時執行 exit `ecall`。

| 測資筆數 | cycles | `instrs.retired` | cycles − retired | CPI | IPC |
|---:|---:|---:|---:|---:|---:|
| 64 | 2229 | 1345 | 884 | 1.657 | 0.603 |

Ripes 執行資訊面板顯示 2229 cycles、1345 retired、CPI 1.66、IPC 0.603。
`cycles − retired` 是沒有指令在該 cycle 退休的 cycle 數，含 pipeline fill、
hazard/flush 等待；它不是所有 stage 空格的總數。Memory view 顯示 `out_buf` 位址與數值，
已核對 index 0–7 及 index 63。

## 5. WebRISC-V：baseline 與 custom CLZ

WebRISC-V 的兩份程式皆不含 `ecall`，執行至最後一條指令自然結束。完成後比對
面板完成週期與最後一條指令的 `W` 欄位。兩份程式皆有前 10 週期流水線表；
baseline 最後動態指令 `bne s2, x0, -232` 的 `W` stage 位於 cycle 1135；
custom CLZ 最後動態指令 `bne s2, x0, -48` 的 `W` stage 位於 cycle 328。
WebRISC-V 選擇 RV32IM 模型（程式只使用 RV32I 指令），forwarding 啟用，
branch hazard 選擇 Flush Instruction。

| 版本 | 測資筆數 | cycles | `instrs.retired` | cycles − retired | CPI | IPC |
|---|---:|---:|---:|---:|---:|---:|
| RV32I baseline | 32 | 1135 | 667 | 468 | 1.702 | 0.588 |
| custom CLZ | 32 | 328 | 229 | 99 | 1.432 | 0.698 |

`cycles` 取自 WebRISC-V 完成計數；`instrs.retired` 以完整 pipeline table 中到達
`W` stage 的動態指令數計數。兩者不是以原始碼行數估算。

### CPI 來源與前 10 週期對照

在單發射 pipeline 中，每個 cycle 最多有一條指令退休，因此 `cycles − retired`
是沒有 `W` stage retirement 的 cycle 數。兩組執行都需 4 個 cycle 填滿 5-stage
pipeline；扣除共同 fill 後，baseline 有 464 個、custom 有 95 個非退休 cycle，
主要來自分支 flush 與資料相依造成的 bubble / stall（此數字不是各 stage 空格總數）。
因此，baseline 的 468 個非退休 cycle 降至 custom 的 99 個，少 369 個；同時動態
退休指令由 667 降至 229，少 438 條。總 cycle 減少量可分解為
`807 = 438 fewer retired instructions + 369 fewer non-retirement cycles`，也就是
cycles 減少 71.1%、retired 指令減少 65.7%。

公式 `CPI = cycles / instrs.retired = 1 + (cycles − retired) / retired`：
baseline `1135 / 667 = 1.702`，custom `328 / 229 = 1.432`；相應 IPC 從
`0.588` 升至 `0.698`。custom 將軟體 16/8/4/2/1 分段判斷替換成一條 `clz`，
減少迴圈內的動態指令，也減少分段條件分支造成的非退休 cycle。

前 10 週期表與完整執行統計是不同範圍：表中 cycle 1–10（Ripes 圖另含 cycle 0）
展示開機填管線、第一筆 load 與 CLZ 的局部行為；統計表則是整個 32 或 64 筆程式。
兩個 WebRISC-V 表在 cycle 1–5 的 setup 階段相同。cycle 6 都 fetch 第一個 `lw`；
cycle 7 baseline fetch `beq`，custom fetch `clz`。兩張表都可見 load-use 停頓的 `-`
bubble；custom 的 `clz` 在 cycle 10 到達 X stage，而 baseline 此時分支位於 MEM
stage、軟體 CLZ 計算仍在繼續。這與 custom 減少動態指令數及非退休 cycle 的完整
執行結果一致。

### 模擬器差異

Ripes 使用 RV32I 5-stage processor，統計面板直接提供 `instrs.retired`；程式以
三條指令的 exit 序列（`addi a7, ...`、`addi a0, ...`、`ecall`）結束，這三條也
包含在 Ripes retired 數中。WebRISC-V 選擇 RV32IM 模型（測試程式只用 RV32I 指令），
forwarding 啟用並選擇 Flush Instruction；程式不含 `ecall`，自然跑完，retired
則依完整 pipeline table 中到達 `W` 的指令計數。Ripes 的 pipeline 圖從 cycle 0
顯示，WebRISC-V 的表從 cycle 1 顯示，結束計數也受停止方式影響。

Ripes 使用 64 筆，WebRISC-V 使用 32 筆，且結束序列不同，因此不將兩者 cycles
或 retired 直接相減。作業提到某些分支情況可能相差 1 cycle；本次未以相同樣本數、
相同停止方式做配對，故不宣稱量得該 1-cycle 差異。

## 6. WebRISC-V 建置與驗證

- 上游版本：WebRISC-V commit `ea0d51f`，分支 `my-custom-isa`。
- 交付建置檔：[Dockerfile](../cp5/Dockerfile)；修改檔差異：
  [functions.php.diff](../cp5/functions.php.diff)。
- 自訂指令修改：`www/src/functions.php`，包含 decode、ALU control、ALU、
  instruction type/name、assembler。
- 建置與匯出：在 WebRISC-V 根目錄執行 `docker build -t webrisc-v-app:latest .`
  與 `docker save -o webrisc-v-app.tar webrisc-v-app:latest`。
- CLI 驗證：`php -l www/src/functions.php` 並執行 `test_clz_custom.php`。
- 測試：`php -l www/src/functions.php`、`php test_clz_custom.php` 與
  `python -m unittest -v test_gen_input.py` 均通過。
- WebRISC-V 兩版各執行前 32 筆，baseline 為 1135 cycles / 667 retired，
  custom CLZ 為 328 cycles / 229 retired；兩版 32 個輸出均與預期一致。
- Docker image 建置成功；已匯出 `WebRISC-V/webrisc-v-app.tar`（約 180 MB），
  再以 `docker load` 載入並啟動新容器，首頁回應 HTTP 200。

## 7. 限制與證據範圍

Ripes 使用 `https://ripes.dk/` 網頁版；cycles、retired、pipeline 設定與截圖
均由實際執行取得，沒有以指令數模型代填。Ripes 使用 64 筆，WebRISC-V 因
2000-cycle 上限使用相同資料的前 32 筆；跨模擬器的 cycles 不直接比較。輸出值
完整核對方式是 Ripes 64 筆及 WebRISC-V 兩版各 32 筆分別與 expected 比對。
RISC-V GNU 工具鏈另以暫時 Docker 容器編譯 baseline 與 accelerated ELF。
