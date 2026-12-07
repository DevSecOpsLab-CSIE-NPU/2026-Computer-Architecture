# Checkpoint 5 報告：自訂 RISC-V 指令設計、實作與管線效能評估

**學號範例：** `1111410057`

**實驗環境：** Ripes (`RV32I` 5-Stage Processor) & Dockerized WebRISC-V (`RV32IM` 5-Stage Pipeline, Forwarding: Activated, Branch Hazard Handling: Flush Instruction)

## 1. 本次目標

1. **建立基準管線評估環境**：以學號 `1111410057` 作為測試範例，於 Ripes 模擬器（`RV32I` 五級管線）確認基準演算法的指令退休數（Instructions Retired）、總時脈週期（Cycles）與平均每指令週期（CPI）。

2. **設計與實作自訂 RISC-V 指令 (`abs rd, rs1`)**：針對資料處理中常見的絕對值計算（Absolute Value），設計一條 R-type 自訂指令 `abs`，將原本需要條件分支（`bge`）與減法（`sub`）的多指令組合，簡化為單一執行階段（EX Stage）完成的硬體指令。

3. **擴充 WebRISC-V 模擬器並容器化封裝**：修改 WebRISC-V 後端解碼器、控制單元與 ALU 運算邏輯（`www/src/functions.php`），並透過 Docker 整合 PHP `gmp` 32-bit 有號數運算擴充套件，建置可重現的執行環境（`webrisc-v-app.tar`）。

4. **量化管線效能與控制危障改善幅度**：在 WebRISC-V 中分別執行使用標準 RV32I 分支的 Baseline 版本與使用自訂 `abs` 指令的 Custom 版本，比較兩者的總時脈週期（Clock Cycles）、動態指令數、CPI 與整體加速比（Speedup）。

## 2. 設計內容

### 2.1 自訂指令編碼規格（R-type `abs rd, rs1`）

為相容標準 RV32I/RV32IM 32-bit 指令編碼空間，本實驗選用 RISC-V 保留之 Custom-0 Opcode (`0x0B`，二進位 `0001011`) 實作單運算元絕對值指令 `abs rd, rs1`（組譯時自動將未使用的 `rs2` 欄位補齊為 `x0`）：

| 指令語法 | 指令格式 | `funct7` `[31:25]` | `rs2` `[24:20]` | `rs1` `[19:15]` | `funct3` `[14:12]` | `rd` `[11:7]` | `opcode` `[6:0]` | ALU 控制碼 | 
| ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- | 
| **`abs rd, rs1`** | R-type | `0000000` (`0x00`) | `00000` (`x0`) | `rs1` | `000` (`0x0`) | `rd` | `0001011` (`0x0B`) | `11111` | 

* **暫存器轉移階層（RTL）語意**：
  

  $$
  \text{Reg}[rd] \leftarrow \begin{cases} -\text{Reg}[rs1], & \text{if } \text{Reg}[rs1] < 0 \text{ (32-bit signed)} \\ \text{Reg}[rs1], & \text{otherwise} \end{cases}
  $$

### 2.2 WebRISC-V 微架構與後端模組修改

本實驗於 `www/src/functions.php` 完成以下六大核心函式的擴充，並更新 `Dockerfile` 安裝 `php-gmp` 模組：

1. **指令識別與反組譯（`instrType`、`instrName`）**：註冊 `opcode = 0x0B` 為 R-type 指令，並於反組譯器回傳指令名稱 `abs`，使左側 `Instruction Memory` 面板能正確解析機器碼欄位。

2. **指令組譯與參數解析（`decInstr`）**：新增 `case "abs":`，設定 `$tipo = 'R'`、`$op = hexdec('0B')`、`$funct3 = 0`、`$funct7 = 0`，並將 2 參數字串 `$a` 補上 `", x0"` 後存入暫存變數傳入 `decTypeR()`，生成標準 32-bit 機器碼。

3. **主控制單元與 ALU 控制單元（`ctrlUnit`、`ctrlAlu`）**：當偵測到 `opcode = 0x0B` 時，主控制單元設定 `RegWrite = 1`、`ALUSrc = 0`、`MemRead = 0`、`MemWrite = 0`、`Branch = 0`；ALU 控制單元則輸出自訂控制訊號 `11111`。

4. **32-bit 有號數 ALU 運算（`ALU`）**：新增 `11111` 運算分支，透過 PHP `gmp` 函式庫進行精確的 32-bit 二補數有號數正負判斷與取負運算，確保負數轉正數與邊界值計算無誤。

### 2.3 效能對比測試程式設計（學號 `1111410057` 範例）

為驗證功能正確性並測量管線效能，測試程式於資料記憶體合法可寫入區間（起始位址 `1024` 至 `1056`）存入 8 筆正負混合之 32-bit 整數 `[-12, 7, -25, 19, -3, 0, -40, 14]`，並以迴圈累加所有元素的絕對值總和（預期結果存入 `a0` / `x10` 為 `120`）：

* **Baseline 版迴圈核心（使用標準 RV32I 分支）**：

```
loop_base:
lw x11, 0(x5)
bge x11, x0, skip_neg
sub x11, x0, x11
skip_neg:
add x7, x7, x11
addi x5, x5, 4
blt x5, x6, loop_base
```

* **Custom `abs` 版迴圈核心（使用自訂指令）**：

```
loop_abs:
lw x11, 0(x5)
abs x11, x11
add x7, x7, x11
addi x5, x5, 4
blt x5, x6, loop_abs
```

## 3. 結果與分析

### 3.1 Ripes 基準模擬驗證（學號 `1111410057` 範例）

![Ripes 5-Stage Processor 初始配置圖](figures/cp5_ripes_config.png)

* **環境配置**：如上圖所示，處理器設定為 `5-stage processor`、`ISA: RV32I`，初始程式計數器 `PC = 0x0`、`Cycles = 0`、`Instrs. retired = 0`。

![Ripes 5-Stage Processor 基準執行結果圖](figures/cp5_ripes_result.png)

* **執行結果**：如上圖所示，程式正常結束並回傳 `Program exited with code: 0`，總執行週期 **`Cycles = 18002`**、完成指令數 **`Instrs. retired = 13902`**、平均每指令週期 **`CPI = 1.29`**（`IPC = 0.772`）；暫存器最終狀態為 `a1 = 0x00000025`、`a3 = 0x00005f65`、`a4 = 0x00000040`、`a5 = 0x0000003f`、`a7 = 0x0000005d`，確認基準演算法於五級管線驗證無誤。

### 3.2 WebRISC-V 效能對比數據（Baseline vs. Custom `abs`）

於 WebRISC-V（`RV32IM`、`Forwarding: Activated`、`Flush Instruction`）執行上述 8 筆正負混合資料之絕對值加總程式，實驗結果如下表所示：

| 評估指標 | Baseline 版（`bge` + `sub`） | Custom 版（自訂 `abs` 指令） | 效能改善幅度 / 差異 | 
| ----- | ----- | ----- | ----- | 
| **實驗範例學號** | `1111410057` | `1111410057` | 相同資料集與初始配置 | 
| **計算結果驗證 (`a0` / `x10`)** | **`120`** (`0b01111000`) | **`120`** (`0b01111000`) | 結果 100% 一致，功能正確 | 
| **總時脈週期 (Clock Cycles)** | **`103` Cycles** | **`87` Cycles** | **減少 `16` Cycles（降低 `15.53%`）** | 
| **動態執行指令數 (Dynamic Instrs.)** | **`65` Instructions** | **`60` Instructions** | **減少 `5` Instructions（降低 `7.69%`）** | 
| **平均每指令週期 (CPI)** | **`1.585`** ($\frac{103}{65}$) | **`1.450`** ($\frac{87}{60}$) | **CPI 降低 `0.135`（提升 `8.52%`）** | 
| **整體執行加速比 (Speedup)** | $1.00\times$ (基準) | **`1.184x`** ($\frac{103}{87}$) | **整體執行速度提升 `18.4%`** | 

### 3.3 管線微架構效能分析

![WebRISC-V Baseline 版執行結果圖](figures/cp5_WebRISC-V_Baseline-ABS.png)

1. **消除控制危障與管線沖刷（Control Hazard & Pipeline Flush）**：
   * 如上圖 Baseline 版執行結果所示，總時脈週期為 **`103` Cycles**，最終 `a0`（`x10`）與 `t2`（`x7`）皆計算出 `120`。迴圈中每次迭代皆需執行 `bge x11, x0, skip_neg`：當元素為非負數（`7, 19, 0, 14` 共 4 筆）時，條件分支發生跳躍（Branch Taken），在 Flush Instruction 策略下迫使管線沖刷已進入 IF 階段的指令；而當元素為負數（`-12, -25, -3, -40` 共 4 筆）時，雖未跳躍但必須額外執行 `sub x11, x0, x11`。

![WebRISC-V Custom ABS 版執行結果圖](figures/cp5_WebRISC-V_Custom-ABS.png)

2. **指令級平行度與吞吐量提升**：
   * 如上圖 Custom `abs` 版執行結果所示，總時脈週期大幅下降至 **`87` Cycles**，且 `a0`（`x10`）同樣維持 `120`。`abs x11, x11` 直接於 EX 階段透過 ALU 內部組合邏輯完成符號判斷與取負，並透過 Forwarding Unit 將結果直接轉送給下一條 `add x7, x7, x11`。迴圈內部完全沒有條件分支，消除了所有分支跳躍懲罰，展現出客製化指令對管線效率的顯著助益。

## 4. 遭遇的問題與解法

| 問題現象 | 根本原因分析 | 解決方案 | 
| ----- | ----- | ----- | 
| **1. 貼入組合語言後，左側 `Instruction Memory` 顯示 `EMPTY` 且無法載入** | WebRISC-V 的線上組譯器（`assembler.php`）在網頁編輯器模式中不支援 `.text`、`.data` 等組譯器指引（Directives），導致解析直接中斷並靜默返回。 | 移除測試程式碼開頭的 `.text` 標頭，直接以純指令撰寫，並改用立即值載入測試資料至記憶體。 | 
| **2. 載入 `abs` 指令時出現 `Fatal error: decTypeR(): Argument #1 ($a) cannot be passed by reference`** | PHP 8 嚴格限制「傳址呼叫（Pass-by-reference）」只能傳入變數，不可直接傳入字串拼接表達式（如 `$a . ", x0"`）；同時初始實作時誤將變數命名為 `$opcode` 而非 `decInstr` 預期的 `$op` 與 `$tipo='R'`。 | 先將補齊後的字串存入暫存變數 `$tmp_a = $a . ", x0";` 再傳入 `decTypeR($tmp_a, ...)`，並統一設定 `$tipo = 'R'` 與 `$op = hexdec('0B')`。 | 
| **3. 執行測試程式時畫面跳出紅色錯誤 `OUT OF WRITABLE MEMORY RANGE => [5120 - 1024]!`** | WebRISC-V 為保護指令段，將可寫入的資料記憶體（Data Memory）範圍限制在位址 `1024`（`gp`）至 `5120`（`sp`）之間，原程式從位址 `0` 寫入觸發邊界保護。 | 將陣列基底位址從 `0` 修改為 `1024`（`addi x5, x0, 1024`），使所有 `sw` 與 `lw` 存取皆落於合法區間內。 | 
| **4. Docker 容器重建時出現 `port is already allocated` 衝突** | 舊版 WebRISC-V 容器仍佔用本機通訊埠，且重新建置映像檔後需同步更新繳交用的 `.tar` 壓縮檔。 | 先執行 `docker rm -f` 移除舊容器，重新啟動映射至 `8080:80` 的新容器，並執行 `docker save -o webrisc-v-app.tar webrisc-v-app:latest` 更新映像檔封裝。 | 

## 5. 白話說明

如果把原本的 RISC-V 處理器想像成一條 5 個工作站的生產線，在沒有 `abs` 指令之前，每次要算一個數字的絕對值，生產線都必須先停下來做「正負號安檢（`bge` 分支判斷）」：遇到正數要跳過減法站，導致剛放上輸送帶的下一個零件必須整批清掉重來（管線沖刷）；遇到負數則要多花一道手續去減法站翻轉正負號。

這次我們幫處理器的核心計算機（ALU）加裝了一個專屬的「自動絕對值按鈕（`abs` 指令）」。只要零件一送到計算機面前，不管原本是正還是負，一個動作直接變成正數送出，完全不需要中途設安檢站、也不用清掉輸送帶。結果原本需要花 **103 個時脈週期**才能算完的工作，現在只要 **87 個時脈週期**就全部搞定，計算結果一模一樣，整體速度直接快了 **18.4%**。

## 6. AI 使用說明

* **使用工具**：Google Gemini

* **輔助環節與用途**：

  1. **架構規格與控制訊號設計**：協助確認 RV32I/RV32IM R-type 自訂指令的保留 Opcode（`0x0B`）欄位配置，以及 `functions.php` 中 `decInstr`、`ctrlUnit`、`ctrlAlu` 與 `ALU` 六個函式的修改對應關係。

  2. **除錯與環境排查**：協助診斷 PHP 8 傳址呼叫（Pass-by-reference）致命錯誤、WebRISC-V 編輯器無 `.text` 語法限制，以及資料記憶體 `[1024 - 5120]` 可寫入位址邊界問題。

  3. **測試程式撰寫與數據整理**：協助撰寫不含虛擬指引的 Baseline 與 Custom `abs` 對照組組合語言測試程式，並依據模擬器截圖數據（學號 `1111410057` 範例）計算 CPI 與加速比，整理為標準 Markdown 報告格式。

* **人工驗證與確認**：所有程式碼修改、Docker 映像檔建置（`webrisc-v-app.tar`）、Ripes 基準測試以及 WebRISC-V 雙版本管線執行截圖皆由本人於本機實際操作並逐一核對暫存器數值與時脈週期後確認無誤。