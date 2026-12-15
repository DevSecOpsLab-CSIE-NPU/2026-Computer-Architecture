# CP5 報告：BITREV 客製化指令的 cycles 與 CPI 比較

學號：1114405020　組別：BITREV（指令 #17）

## 0. AI 使用揭露

| 日期 | 工具 | 用途 | 提問內容摘要 | 採用的部分與你如何驗證 |
|---|---|---|---|---|
| 2026-12-06 | OpenCode（GLM 模型） | 產生個人輸入/expected、撰寫 WebRISC-V 版組語、規劃 `functions.php` 補丁位置 | 請依 `top2_4_demo` 流程為 BITREV 產生學號 1114405020 的輸入與預期輸出，並在 WebRISC-V 加入自訂指令 | 輸入與 `gen_input.py` 官方種子逐字比對一致；expected 用 `verify_expected.py` 與 C 參考模型比對全對；組譯後執行 `out_buf` 與 expected 一致 |
| 2026-12-07 | OpenCode（GLM 模型） | WebRISC-V 補丁除錯（`-1` 輸出、2000 cycles 上限、ALU 碼衝突） | 加速版 `out_buf` 全為 -1、baseline 被中斷於 2000 cycles，如何修正 | 實測驗證：以 curl 逐一重跑 assembler/executeAll，Data Memory 1280~1532 與 expected 64 筆全對；上限改在 `init.php`（`$_SESSION['maxCycle']=50000`） |
| 2026-12-07 | ChatGPT（請本人確認是否為實際使用工具） | 對 `-1` 輸出提供診斷 | 診斷 `BinToGMP` signed 旗標造成 -1，建議改用 `gmp_init(bin,2)` | **未採用**：查證 `functions.php` 原始碼後確認其診斷錯誤（`BinToGMP(...,0)` 的有號轉換本來就是正確行為）；真正根因為架構預設 RV64IM（XLEN=64）使結果超過 2^32，`sw` 時觸發 `GMPToBin` 的 overflow 保護寫成全 1 |
| 2026-12-08 | OpenCode（GLM 模型） | 自動化操作與截圖、發現並避開上游 SRL-by-0 bug、撰寫本報告 | 請自動於本機 WebRISC-V（RV32IM、Forwarding Activated）執行兩個程式並截圖、驗證輸出 | 以 Playwright 驅動瀏覽器操作，逐筆讀取 Data Memory 表格 DOM，`out_buf[0..7,63]` 與 expected 完全一致；baseline 迴圈因此改寫為固定右移 31（見 5.2） |
| 2026-12-09 | OpenCode（GLM 模型） | Ripes 端到端重跑與重拍、修正 baseline ELF 的 gp-relative 定址問題 | 請在 Ripes v2.2.6 載入 baseline ELF 執行並截圖；記憶體檢視 out_buf 全 0，請診斷 | 反組譯（`riscv64-unknown-elf-objdump`）發現 `-O2` 觸發 gp-relax 而 `_start` 未設 gp；改以課程指定參數重編後，Memory 檢視 0x11F8~0x12F4 與 expected 逐字一致（`ripes_outbuf.png`／`ripes_outbuf_end.png`），統計 52436/37260/1.41/0.711 以 OCR 與 CPI×IPC 交叉驗證 |
| 2026-12-15 | OpenCode（gpt-6-luna） | 核對課程編碼表、修正 BITREV 欄位並重跑 WebRISC-V | 比對作業資料夾的 `funct3/funct7` 與課程最新編碼表，修正後驗證組譯、ALU 與兩支程式 | `php -l` 通過；`decInstr("bitrev a1, a0",32)` 得 `0x0205158B`，`ctrlAlu` 得 `11100`；RV32IM/Forwarding 開啟下兩程式各執行 64 筆輸出並全數比對 expected。紀錄見 [`webriscv-validation.txt`](cp5/webriscv-validation.txt) |

## 1. 作業資訊與指令規格

- 指令：`BITREV`（32-bit 位元反轉）
- 語意：`rd[i] = rs1[31-i]，i = 0..31`
- 編碼：R-type，`opcode=0001011`（custom-0）、`funct3=001`、`funct7=0000001`、`rs2=x0`（依課程最新編碼表）
- 範例機器碼：`bitrev a1, a0` = `0x0205158B`（rs1=a0=x10、rd=a1=x11）
- 個人輸入：[`in_buf_1114405020.h`](cp5/input/in_buf_1114405020.h)（64 個 32-bit 字組，種子=學號，與官方 `gen_input.py` 種子一致）
- 預期輸出：[`expected_1114405020.txt`](cp5/input/expected_1114405020.txt)（BITREV 黃金模型；課程 demo 的 `top2_4` 黃金模型僅供教師示範題使用，本組以自己組的指令語意產生）

## 2. 第 1 段：Ripes baseline（RV32I）

### 2.1 設定

- Ripes 版本：v2.2.6（Windows x86_64）
- Pipeline：5-stage processor（處理器型號「5-stage processor with hazard detection/elimination and forwarding」，見 `figures/cp5/ripes_settings.png`）
- ISA：RV32I
- Forwarding：啟用（型號內建 forwarding）
- Branch handling：hazard unit 偵測，taken branch 時 flush 錯誤路徑（無延遲槽）
- 結束方式：Ripes 版以 `ecall` 結束，`--reginit 17=93` 設定 `a7=93`；以 Ripes CLI 取得 cycles / instructions / CPI / IPC
- baseline 來源：與 WebRISC-V 相同的 RV32I baseline 迴圈主體；Ripes 相容版見 [`ripes_baseline_bitrev_1114405020.s`](../src/cp5/ripes_baseline_bitrev_1114405020.s)，結尾以 `ecall` 取代 Web 版 nop，並以 64 個 `.word 0` 表示輸出緩衝區

### 2.2 數值（Ripes 實測）

| 平台 | 程式 | cycles | instrs.retired | CPI | IPC |
|---|---|---:|---:|---:|---:|
| Ripes | RV32I baseline（與 WebRISC-V 相同迴圈主體） | 21065 | 16966 | 1.24 | 0.805 |

Ripes CLI 原始統計見 [`ripes-baseline-same-source.txt`](cp5/ripes-baseline-same-source.txt)，重現指令見 [`ripes-baseline-command.txt`](cp5/ripes-baseline-command.txt)。處理器設定見 [`ripes_settings.png`](figures/cp5/ripes_settings.png)。`ripes_outbuf.png` 與 [`ripes_outbuf_end.png`](figures/cp5/ripes_outbuf_end.png) 是較早 C-ELF baseline 的輸出截圖；`ripes_stats.png` 是該次 C-ELF 的舊統計，不作為本表證據。

### 2.3 輸出檢查

下列 Ripes 記憶體截圖屬於較早的 C-ELF baseline run。修正後同一迴圈主體的 Ripes CLI 用來量測統計值；CLI 不匯出記憶體表格。修正後兩個 WebRISC-V 程式的完整 64 筆輸出均逐筆比對 expected，記錄見 [`webriscv-validation.txt`](cp5/webriscv-validation.txt)。

`out_buf` 位於 `0x11F8`（`out_buf[i]` = `0x11F8 + 4i`，`out_buf[63]` = `0x12F4`）。抽查值：

| index | 位址 | hex | signed 顯示 |
|---|---|---|---:|
| out_buf[0] | 0x11F8 | 0x9FBE3A3F | -1614923201 |
| out_buf[1] | 0x11FC | 0x3425A6AA | 874882730 |
| out_buf[2] | 0x1200 | 0x9F32FB55 | -1624048811 |
| out_buf[3] | 0x1204 | 0x872E8A5A | -2026993062 |
| out_buf[4] | 0x1208 | 0xAD20B5BA | -1390365254 |
| out_buf[5] | 0x120C | 0x8A819032 | -1971220430 |
| out_buf[6] | 0x1210 | 0xF62AA56A | -164977302 |
| out_buf[7] | 0x1214 | 0x91262AD0 | -1859769648 |
| out_buf[63] | 0x12F4 | 0x36154E87 | 907366023 |

與 [`expected_1114405020.txt`](cp5/input/expected_1114405020.txt) 完全一致。

## 3. 第 2 段：WebRISC-V（自建映像檔）

### 3.1 環境

- 上游：`Mariotti94/WebRISC-V`，commit `ea0d51f`，修正版本分支 `cp5-bitrev-1114405020`
- 修改檔案：`www/src/functions.php`（git diff 見 [`functions.php.diff`](cp5/web_patch/functions.php.diff)；其餘變更見 [`修改說明.md`](cp5/web_patch/修改說明.md)）、`www/src/init.php`（`maxCycle` 2000→50000）、[`Dockerfile`](cp5/web_patch/Dockerfile)
- 映像檔：修正編碼後以 `ea0d51f` 重建並完成測試；172 MiB tar 分成 [`part-00`](cp5/web_patch/webrisc-v-app.tar.part-00) 與 [`part-01`](cp5/web_patch/webrisc-v-app.tar.part-01)，還原方式與 SHA-256 見 [`README_image.md`](cp5/web_patch/README_image.md)
- 執行設定：Architecture = **RV32IM**、Forwarding = **Activated**（WebRISC-V 預設為 RV64IM 且 Forwarding 關閉，必須手動切換，見 5.1）
- 修改位置一覽（`functions.php`，6 個 hunk）：

| 函式 | 修改內容 |
|---|---|
| `ALU()` | 新增控制碼 `11100`：取 rs1 低 32-bit 反轉後以有號值寫回 |
| `ctrlAlu()` | `opcode 0x0B` + `funct3=1` + `funct7=1` → 指派 `11100`（避開與 SUBW 的 `10110` 衝突） |
| `ctrlUnit()` | `0x0B` 的 EX/MEM/WB 控制碼，同 R-type（`100000/00000/10`） |
| `instrType()` | `0x0B` → R-type |
| `instrName()` | 顯示名稱 `bitrev` |
| `decInstr()` 組譯器 | 支援 `bitrev rd, rs1`（rs2=x0） |

### 3.2 數值（本機自建映像檔實測）

| 平台 | 程式 | cycles | instrs（動態） | CPI | IPC |
|---|---|---:|---:|---:|---:|
| WebRISC-V | RV32I baseline（.s） | **21129** | 16966 | 1.25 | 0.803 |
| WebRISC-V | BITREV 加速版 | **649** | 454 | 1.43 | 0.700 |
| Ripes | RV32I baseline（相同迴圈主體，Ripes 以 `ecall` 結束） | 21065 | 16966 | 1.24 | 0.805 |

- 動態指令數說明：baseline = 5（`la`×2=auipc+addi×2、`addi t2`）+ 64×265（內迴圈 8 指令×32 + 外層 5 指令 + `lw` 等）+ 1（結尾 nop）= 16966；加速版 = 5 + 64×7 + 1 = 454。兩份原始程式見 [`baseline_bitrev_1114405020.s`](../src/cp5/baseline_bitrev_1114405020.s) 與 [`accel_bitrev_1114405020.s`](../src/cp5/accel_bitrev_1114405020.s)。
- WebRISC-V cycles 來源：`EXECUTION COMPLETED IN N CLOCK CYCLES`（N = 21129 / 649），並與流水線表最後一條指令 `addi x0, x0, 0` 的 `W` 欄位一致（見 `*_finaltable.png`）。修正編碼後重跑仍得到 21129 / 649；完整輸出比對紀錄見 [`webriscv-validation.txt`](cp5/webriscv-validation.txt)。
- 對照（Forwarding Deactivated 時 baseline 更高）：加速版在 Forwarding 關閉時為 909 cycles，僅供印證 forwarding 的效果，非正式數值。

### 3.3 截圖清單

| 檔案 | 內容 |
|---|---|
| [`ripes_settings.png`](figures/cp5/ripes_settings.png) | Ripes 處理器設定（5-stage w/ hazard detection & forwarding、RV32I） |
| [`ripes_stats.png`](figures/cp5/ripes_stats.png) | Ripes 統計四值同畫面：Cycles 52436、Instrs. retired 37260、CPI 1.41、IPC 0.711（`Program exited with code: 0`） |
| [`ripes_outbuf.png`](figures/cp5/ripes_outbuf.png) | Ripes Memory 檢視：位址 0x11F8~0x1214（out_buf[0..7]）＋數值（亦含 in_buf 尾端） |
| [`ripes_outbuf_end.png`](figures/cp5/ripes_outbuf_end.png) | Ripes Memory 檢視：位址 0x12F4（out_buf[63]＝0x36154e87）＋前後字組 |
| [`webriscv_baseline_first10.png`](figures/cp5/webriscv_baseline_first10.png) / [`webriscv_accel_first10.png`](figures/cp5/webriscv_accel_first10.png) | 前 10 週期流水線表（EXECUTION TABLE），紅框標示表內最後出現 W 的欄位（第 10 週期，`lw a0, 0(t0)` 的 W） |
| [`webriscv_baseline_completed.png`](figures/cp5/webriscv_baseline_completed.png) / [`webriscv_accel_completed.png`](figures/cp5/webriscv_accel_completed.png) | `EXECUTION COMPLETED IN 21129/649 CLOCK CYCLES`，畫面可見 Architecture=RV32IM、Forwarding=Activated |
| [`webriscv_baseline_finaltable.png`](figures/cp5/webriscv_baseline_finaltable.png) / [`webriscv_accel_finaltable.png`](figures/cp5/webriscv_accel_finaltable.png) | 修正編碼前拍攝的完成後流水線表；僅供週期位置參考，不作為目前編碼的執行證據 |
| [`webriscv_baseline_output.png`](figures/cp5/webriscv_baseline_output.png) / [`webriscv_accel_output.png`](figures/cp5/webriscv_accel_output.png) | Data Memory：位址 1280 起（out_buf[0..7]）與數值 |
| [`webriscv_baseline_output_end.png`](figures/cp5/webriscv_baseline_output_end.png) / [`webriscv_accel_output_end.png`](figures/cp5/webriscv_accel_output_end.png) | Data Memory：位址 1532（out_buf[63]）與數值 |
| `webriscv_*_output_full.png` | 修正前的 Data Memory 全頁備份 |

### 3.4 輸出檢查（Data Memory，`out_buf[i]` = `1280 + 4i`）

| index | 位址 | hex | 顯示值 |
|---|---|---|---:|
| out_buf[0] | 1280 | 0x9FBE3A3F | -1614923201 |
| out_buf[1] | 1284 | 0x3425A6AA | 874882730 |
| out_buf[2] | 1288 | 0x9F32FB55 | -1624048811 |
| out_buf[3] | 1292 | 0x872E8A5A | -2026993062 |
| out_buf[4] | 1296 | 0xAD20B5BA | -1390365254 |
| out_buf[5] | 1300 | 0x8A819032 | -1971220430 |
| out_buf[6] | 1304 | 0xF62AA56A | -164977302 |
| out_buf[7] | 1308 | 0x91262AD0 | -1859769648 |
| out_buf[63] | 1532 | 0x36154E87 | 907366023 |

修正編碼後的 WebRISC-V 映像重新執行 baseline 與加速版，兩者各 64 筆輸出均與 [`expected_1114405020.txt`](cp5/input/expected_1114405020.txt) 完全一致；逐字比對紀錄見 [`webriscv-validation.txt`](cp5/webriscv-validation.txt)。修正後的前 10 週期、完成週期與輸出截圖均已重拍；最終流水線表截圖仍是修正前版本，僅供週期位置參考。WebRISC-V 記憶體檢視以 10 進位顯示，負值為 32-bit 有號解釋，與 hex 對照相符。

## 4. 差異分析

1. **加速版週期數 21129 → 649（約 32.6×）**：主因是動態指令數 16966 → 454（約 37.4×）——`bitrev` 一條指令取代內迴圈 8 條指令×32 次的重排計算。
2. **CPI 反而上升（1.25 → 1.43）**：加速版每輪僅 7 條指令，但每輪仍有固定停頓——`lw`→`bitrev` 的 load-use 依賴（forwarding 無法完全消除，1 cycle）與 `bne` 被拿 63 次的分支代價（每次約 2 cycles），氣泡佔指令數比例升高；baseline 的長內迴圈把分支代價攤薄（總氣泡 4163 / 16966 ≈ 0.245）。此現象說明：**單一指令整合大幅減少指令數與總週期，但 CPI 取決於氣泡／指令比例**。
3. **Ripes vs WebRISC-V baseline（21065 vs 21129）**：兩邊使用相同迴圈主體，動態指令數同為 16966，WebRISC-V 多 64 cycles（約 0.3%）。Ripes 版以允許的 `ecall` 取代末尾 nop；WebRISC-V 以程式自然結束。週期差反映兩模擬器對分支／結束週期的處理差異，不影響在同一 WebRISC-V 設定下 baseline 與加速版的比較結論。
4. **Forwarding 的影響**：關閉 forwarding 時加速版為 909 cycles（+260），全來自資料危障氣泡，印證 forwarding 對短迴圈影響更大。hazard 與 forwarding 的細部分析留待 CP6。

## 5. 實作注意事項（除錯紀錄）

### 5.1 `-1` 輸出的根因（已解決）

WebRISC-V `www/index.php` 預設 `XLEN=64`（Architecture 下拉預設 RV64IM）。若未切到 RV32IM，`bitrev` 會做 64-bit 反轉，結果超過 2^32，`sw` 存回時觸發 `GMPToBin` 的 overflow 保護（`str_repeat('1',$lunghezza)`），每個字組都寫成 `0xFFFFFFFF`，畫面顯示 -1。本報告所有量測均在 Architecture=RV32IM 下進行。補丁亦將 ALU 實作加固為「先取 rs1 低 32-bit 再反轉」，即使誤選 RV64IM 也能得到正確的 32-bit 語意。

### 5.2 上游 WebRISC-V 的 SRL-by-0 邊界情況

`ALU()` 的 SRL 實作為 `str_repeat('0',$dato2).substr($risultato,0,-$dato2)`；當位移量為 0 時 `-0 == 0`，`substr(...,0,0)` 回傳空字串，結果錯誤地變成 0。原 baseline 內迴圈在 `i=31` 時需要 `srl a0, 0`，會固定丟失結果的 bit31（實測：`out_buf` 低 31 bit 全對、bit31 恆為 0）。本組將抽取位元的寫法改為「`sll a0<<i` 後固定 `srl 31`」，避開位移 0 的情況，指令數與週期數維持不變（21129），輸出全對。此為上游模擬器的實作邊界，非本組指令的問題（加速版使用自訂 ALU 路徑，不受影響）。

### 5.3 其他修正

- `www/src/init.php`：`$_SESSION['maxCycle']` 2000 → 50000（baseline 需要 21129 cycles，原上限會中斷並顯示 `OVER 2000 CLOCK CYCLES`）。
- BITREV 的 ALU 控制碼使用 `11100`，避免與上游 SUBW 的 `10110` 衝突。
- `Dockerfile` 加入 `memory_limit=1024M`、`max_execution_time=300`（跑完 21129 cycles 的一次性請求所需）。
- 組譯器 `is_numeric()` 不接受 `0x...` 十六進位字面值，`.word` 資料一律以十進位撰寫。

### 5.4 先前 Ripes C-ELF baseline 的 ELF 定址問題（歷史紀錄）

最初的 baseline ELF 以 `-O2` 額外編譯；在此設定下 linker 會把全域變數存取「relax」成 gp-relative（反組譯可見 `addi a7,gp,-1792`），但 `-nostdlib` 的 `_start` 並未初始化 `gp`（Ripes 預設 gp=0x10000000），導致 `out_buf` 的寫入全落到 0x0FFFF900，記憶體檢視中的 `out_buf` 恆為 0（當時只靠暫存器 a3＝0x36154e87 間接佐證）。**改用課程指定的編譯指令（不帶 `-O2`）後**，定址為 `lui/addi` 絕對形式，`out_buf` 實際寫入，記憶體檢視 0x11F8~0x12F4 與 `expected_1114405020.txt` 完全一致。此修正同時變動了第 1 段的 cycles／instrs.retired（18893→52436、14793→37260），以修正後、可驗證的版本為準。

## 6. 繳交檢查表

- [x] 報告（含 AI 揭露表）
- [x] `in_buf_1114405020.h`、`expected_1114405020.txt`
- [x] 數值表（[`數值表_1114405020.csv`](cp5/數值表_1114405020.csv)＋本報告 2.2／3.2）
- [x] `functions.php` git diff（`functions.php.diff`；其餘變更見 `修改說明.md`）
- [x] `Dockerfile`
- [x] 修正 funct 欄位後的 `webrisc-v-app.tar`（GitHub 附件大小限制下以兩個 part 保存，重建方式見 `README_image.md`）
- [x] Ripes 設定截圖、CLI 統計紀錄與既有 out_buf 檢視截圖（舊 stats 圖不作為本表證據）
- [x] WebRISC-V 前 10 週期、完成週期與輸出截圖已以修正後映像重拍
